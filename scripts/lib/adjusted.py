"""RQ3 的模型標準化組間差：固定室溫、其餘共變數保留原值，比較兩組的平均預測機率。

03（主分析，結果 = TSV ≥ +1）與 06（敏感度分析，換結果變數）共用。
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from patsy import build_design_matrices, dmatrices

from .schemes import Scheme
from .stats_utils import (B_DEFAULT, SEED, THRESHOLDS, ClusterOLS, Clusters, bootstrap_p, ci_allowed, expit,
                          fit_logit, judge, percentile_ci)

TARGET_TC = 1.0  # 26 °C − 25
MIN_GROUP_N = 50
NO_CI = "研究數 < 4，未報 CI"


def _counterfactual(design_info, frame: pd.DataFrame, group: str, target_tc: float) -> np.ndarray:
    return np.asarray(build_design_matrices([design_info], frame.assign(group=group, tc=target_tc))[0])


def adjusted_contrasts(data: pd.DataFrame, scheme: Scheme, scope: str, outcome: str = "warm", B: int = B_DEFAULT,
                       target_tc: float = TARGET_TC, with_tsv: bool = True) -> list[dict]:
    """data 需已經過 scheme.assign，含 tc（室溫 − 25）、outcome（0/1）、tsv 與共變數欄位。

    scope = "All" 時控制空調模式；"AC"、"NV" 等則只用該空調模式的樣本。
    回傳每個比較一列：調整後機率差（百分點）、研究層級 CI、逐一剔除研究範圍與判讀；
    with_tsv=True 時另附線性模型的調整後 TSV 差。
    """
    if scope != "All":
        data = data.loc[data.cooling.eq(scope)]
    data = data.dropna(subset=[outcome])
    sizes = data.group.value_counts()
    data = data.loc[data.group.isin(sizes[sizes >= MIN_GROUP_N].index)].reset_index(drop=True)
    pairs = [(g, r) for g, r in scheme.contrasts if g in set(data.group) and r in set(data.group)]
    if not pairs or data.group.nunique() < 2:
        return []
    formula = "tc + C(season) + C(building_type)" + (" + C(cooling)" if scope == "All" else "") + " + C(group)"
    y_tsv, X = dmatrices("tsv ~ " + formula, data, return_type="dataframe")
    design_info, X = X.design_info, X.to_numpy()
    y_tsv, y = y_tsv.to_numpy().ravel(), data[outcome].to_numpy(dtype=float)
    clusters = Clusters(data)
    studies = data.groupby("group").study.nunique()
    weights = clusters.weights(B, SEED)

    beta_logit = fit_logit(X, y)
    if with_tsv:
        ols = ClusterOLS(X, y_tsv, clusters.codes, clusters.n_clusters)
        beta_ols = ols.fit(np.ones(clusters.n_clusters))
        boot_ols = ols.fit(weights)
    boot_logit = np.full((B, X.shape[1]), np.nan)
    if any(ci_allowed(studies[g], studies[r]) for g, r in pairs):
        for b in range(B):
            boot_logit[b] = fit_logit(X, y, weights[b][clusters.codes], beta0=beta_logit)

    rows = []
    for g, r in pairs:
        union = data.group.isin([g, r]).to_numpy()
        frame = data.loc[union]
        Xg, Xr = (_counterfactual(design_info, frame, grp, target_tc) for grp in (g, r))
        diff_vector = Xg[0] - Xr[0]
        union_codes = clusters.codes[union]

        def delta_pp(beta, cluster_weights):
            w = cluster_weights[union_codes]
            return 100 * np.sum(w * (expit(Xg @ beta) - expit(Xr @ beta))) / np.sum(w)

        estimate = delta_pp(beta_logit, np.ones(clusters.n_clusters))
        allowed = ci_allowed(studies[g], studies[r])
        if allowed:
            draws = np.array([delta_pp(boot_logit[b], weights[b]) if np.isfinite(boot_logit[b]).all() else np.nan
                              for b in range(B)])
            low, high = percentile_ci(draws)
        else:
            draws, (low, high) = np.array([np.nan]), (np.nan, np.nan)
        loo = {}
        for study in np.unique(clusters.cluster_study[np.isin(clusters.cluster_group, [g, r])]):
            w = clusters.drop_study(study)
            if w[union_codes].sum() == 0 or len(np.unique(clusters.cluster_group[w > 0])) < data.group.nunique():
                continue  # 剔除後某組消失，無法比較
            beta = fit_logit(X, y, w[clusters.codes], beta0=beta_logit)
            loo[study] = delta_pp(beta, w)
        loo = pd.Series(loo, dtype=float).dropna()
        raw = frame.loc[frame.top.between(25, 27)].groupby("group")[outcome].mean()
        row = {"scheme": scheme.key, "scope": scope, "outcome": outcome, "group": g, "reference": r,
               "n_group": int((frame.group == g).sum()), "n_reference": int((frame.group == r).sum()),
               "studies_group": int(studies[g]), "studies_reference": int(studies[r]),
               "raw_pp_25_27": 100 * (raw.get(g, np.nan) - raw.get(r, np.nan)),
               "adjusted_pp": estimate, "ci_low": low, "ci_high": high,
               "p_boot": bootstrap_p(draws) if allowed else np.nan,
               "valid_draw_share": float(np.isfinite(draws).mean()) if allowed else np.nan,
               "loo_min": loo.min() if len(loo) else np.nan, "loo_max": loo.max() if len(loo) else np.nan,
               "most_influential_study": (loo - estimate).abs().idxmax() if len(loo) else "",
               "judgement_pp": judge(low, high, THRESHOLDS["pp"]) if allowed else NO_CI}
        if with_tsv:
            tsv_low, tsv_high = percentile_ci(boot_ols @ diff_vector) if allowed else (np.nan, np.nan)
            row.update(adjusted_tsv=diff_vector @ beta_ols, tsv_ci_low=tsv_low, tsv_ci_high=tsv_high,
                       judgement_tsv=judge(tsv_low, tsv_high, THRESHOLDS["tsv"]) if allowed else NO_CI)
        rows.append(row)
    return rows
