"""Study-level inference helpers shared by the RQ notebooks.

推論單位是「研究」（同一研究的建築與受訪者不獨立，methodology 4.3）。
重抽在每個組別內進行（分層），抽樣單位為「組別 × 研究」的區塊，區塊內觀測整批帶入。
同一研究若跨兩個組別，兩個區塊分別重抽；此簡化會略低估跨組相依，報告時註明。
"""
from __future__ import annotations

import numpy as np
import pandas as pd

MIN_STUDIES_FOR_CI = 4  # methodology 4.3：研究數少於 4 不報 CI
B_DEFAULT = 2000
SEED = 20261203
THRESHOLDS = {"pp": 5.0, "tsv": 0.25, "celsius": 1.0, "slope": 0.05}  # methodology 4.4


# ---------------------------------------------------------------- clusters
class Clusters:
    """以「組別 × 研究」編號觀測，並產生分層重抽權重。"""

    def __init__(self, frame: pd.DataFrame, group_col: str = "group", study_col: str = "study"):
        keys = frame[group_col].astype(str) + "||" + frame[study_col].astype(str)
        self.codes, uniques = pd.factorize(keys, sort=True)
        self.labels = pd.Index(uniques)
        self.cluster_group = np.array([u.split("||", 1)[0] for u in uniques])
        self.cluster_study = np.array([u.split("||", 1)[1] for u in uniques])
        self.n_clusters = len(uniques)

    def weights(self, B: int = B_DEFAULT, seed: int = SEED, method: str = "percentile") -> np.ndarray:
        """回傳 (B, 區塊數) 的權重。

        percentile：每組內以區塊為單位有放回抽出相同數量（多項分配計數）。
        dirichlet：課程「小樣本 Bootstrap」（Tutorial_Bootstrapping_SmallSamples）的
        均勻 Dirichlet 權重，乘上組內區塊數使權重平均為 1。
        """
        rng = np.random.default_rng(seed)
        out = np.zeros((B, self.n_clusters))
        for group in np.unique(self.cluster_group):
            idx = np.flatnonzero(self.cluster_group == group)
            k = len(idx)
            if method == "percentile":
                out[:, idx] = rng.multinomial(k, np.full(k, 1 / k), size=B)
            elif method == "dirichlet":
                out[:, idx] = rng.dirichlet(np.ones(k), size=B) * k
            else:
                raise ValueError(f"未知的重抽方法：{method}")
        return out

    def drop_study(self, study: str) -> np.ndarray:
        """逐一剔除研究：回傳去掉該研究全部區塊的權重向量。"""
        return (self.cluster_study != study).astype(float)


def study_counts(frame: pd.DataFrame, group_col: str = "group") -> pd.Series:
    return frame.groupby(group_col).study.nunique()


def ci_allowed(n_studies_a: int, n_studies_b: int | None = None) -> bool:
    counts = [n_studies_a] if n_studies_b is None else [n_studies_a, n_studies_b]
    return min(counts) >= MIN_STUDIES_FOR_CI


# ---------------------------------------------------------------- summaries
def percentile_ci(draws: np.ndarray, level: float = 0.95) -> tuple[float, float]:
    draws = np.asarray(draws, dtype=float)
    draws = draws[np.isfinite(draws)]
    if draws.size == 0:
        return (np.nan, np.nan)
    tail = (1 - level) / 2 * 100
    low, high = np.percentile(draws, [tail, 100 - tail])
    return float(low), float(high)


def bootstrap_p(draws: np.ndarray) -> float:
    """雙尾：p = 2 × min(P*(Δ ≤ 0), P*(Δ ≥ 0))（methodology 4.2）。"""
    draws = np.asarray(draws, dtype=float)
    draws = draws[np.isfinite(draws)]
    if draws.size == 0:
        return np.nan
    return float(min(1.0, 2 * min((draws <= 0).mean(), (draws >= 0).mean())))


def holm(pvalues) -> np.ndarray:
    """Holm 逐步校正；缺值保留缺值。"""
    p = np.asarray(pvalues, dtype=float)
    out = np.full_like(p, np.nan)
    ok = np.flatnonzero(np.isfinite(p))
    order = ok[np.argsort(p[ok])]
    m = len(order)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * p[i])
        out[i] = min(1.0, running)
    return out


def judge(low: float, high: float, threshold: float) -> str:
    """methodology 4.4 的四類判讀（雙向對稱）。"""
    if not (np.isfinite(low) and np.isfinite(high)):
        return "未報 CI"
    if -threshold < low and high < threshold:
        return "實務上等價"
    if low > threshold or high < -threshold:
        return "實務上重要"
    if low > 0 or high < 0:
        return "統計上不為 0，是否達實務門檻尚無法確定"
    return "資料不足以判斷"


# ---------------------------------------------------------------- regression engines
class ClusterOLS:
    """以區塊加總的 X'X、X'y 做加權 OLS，重抽時只需加權相加。"""

    def __init__(self, X: np.ndarray, y: np.ndarray, codes: np.ndarray, n_clusters: int):
        p = X.shape[1]
        self.XtX = np.zeros((n_clusters, p, p))
        self.Xty = np.zeros((n_clusters, p))
        for c in range(n_clusters):
            rows = codes == c
            Xc = X[rows]
            self.XtX[c] = Xc.T @ Xc
            self.Xty[c] = Xc.T @ y[rows]

    def fit(self, weights: np.ndarray) -> np.ndarray:
        """weights 可為 (區塊數,) 或 (B, 區塊數)。"""
        w = np.atleast_2d(weights)
        A = np.einsum("bc,cij->bij", w, self.XtX)
        b = np.einsum("bc,ci->bi", w, self.Xty)
        beta = np.full(b.shape, np.nan)
        for i in range(len(w)):
            beta[i] = np.linalg.lstsq(A[i], b[i], rcond=None)[0]
        return beta[0] if np.ndim(weights) == 1 else beta


def fit_logit(X: np.ndarray, y: np.ndarray, w: np.ndarray | None = None, beta0: np.ndarray | None = None,
              max_iter: int = 50, tol: float = 1e-8, ridge: float = 1e-4) -> np.ndarray:
    """加權邏輯斯迴歸（IRLS／Newton，MLE）。不收斂時回傳 NaN。

    ridge = 1e-4 只為穩定重抽樣本中的稀疏類別（未加時約 9% 的重抽不收斂）；
    對完整樣本係數的影響約 1e-6，可忽略。
    """
    w = np.ones(len(y)) if w is None else w
    keep = w > 0
    X, y, w = X[keep], y[keep], w[keep]
    beta = np.zeros(X.shape[1]) if beta0 is None else beta0.copy()
    for _ in range(max_iter):
        eta = np.clip(X @ beta, -30, 30)
        mu = 1 / (1 + np.exp(-eta))
        var = w * mu * (1 - mu)
        hessian = X.T @ (X * var[:, None]) + ridge * np.eye(X.shape[1])
        gradient = X.T @ (w * (y - mu)) - ridge * beta
        step = np.linalg.solve(hessian, gradient)
        beta = beta + step
        if np.max(np.abs(step)) < tol:
            return beta
    return np.full_like(beta, np.nan)


def expit(x):
    return 1 / (1 + np.exp(-np.clip(x, -30, 30)))
