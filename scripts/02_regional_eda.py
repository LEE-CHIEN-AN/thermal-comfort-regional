"""探索性分析：相近室溫下，不同地區的人熱感受是否不同？

執行：python scripts/02_regional_eda.py [--B 200]   （在 Final_project/ 底下）
輸出：
  reports/regional_eda.md        探索結果（給組員看，也作為正式分析的依據）
  reports/figures/eda_*.png      兩張探索圖
  data/processed/analysis_ashrae.csv / analysis_chinese.csv / analysis_scales.csv
                                 三套資料統一欄位後的分析檔

這支是「探索」：結果用來決定正式分析要聚焦哪些因子，不是最終推論。
正式推論（預先寫好的檢定、B=2000 bootstrap、Holm 校正）由之後的正式分析腳本（README「專案結構」的 10_ 之後）負責。
"""
import argparse
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
RAW, OUT, REP = ROOT / "data" / "raw", ROOT / "data" / "processed", ROOT / "reports"
FIG = REP / "figures"
REGIONS = ["asia", "europe", "americas", "oceania", "africa"]
REGION_ZH = {"asia": "亞洲", "europe": "歐洲", "americas": "美洲", "oceania": "大洋洲",
             "africa": "非洲", "china": "中國(CN)"}
TEMP_BINS = [16, 20, 22, 24, 26, 28, 30, 34]
SEED = 20261203
NONCONV = [0]  # logit 未收斂次數（含 bootstrap 重抽）
MIN_STUDIES_CI = 4  # 子樣本分析中，研究數少於此值的地區不報告研究層級 CI

# ---------------------------------------------------------------- report helpers
lines: list[str] = []
h = lambda t, lvl=2: lines.append(f"\n{'#' * lvl} {t}\n")  # noqa: E731
p = lambda t="": lines.append(str(t))  # noqa: E731


def tbl(df, index=True, floatfmt=".3f"):
    lines.append("")
    lines.append(df.to_markdown(index=index, floatfmt=floatfmt))
    lines.append("")


# ---------------------------------------------------------------- loaders
def season3(s: pd.Series) -> pd.Series:
    """把各資料庫的季節統一成 熱季 / 冷季 / 過渡季。

    規則：含 summer/hot → hot（ASHRAE 的 hot/wet 也歸 hot）；含 winter/cold 或 cool/dry → cold；
    其餘（spring、autumn，以及 Scales 熱帶地區的 wet、dry、monsoon、inter-monsoon）→ transition。
    熱帶的乾季／雨季無法對應溫帶的冷熱季，暫歸過渡季；RQ6 以季節標準化 Scales 時須做敏感度分析。
    """
    s = s.astype(str).str.lower()
    out = pd.Series("transition", index=s.index)
    out[s.str.contains("summer|hot")] = "hot"
    out[s.str.contains("winter|cool/dry|cold")] = "cold"
    out[s.isin(["nan", "none"])] = np.nan
    return out


def load_ashrae() -> pd.DataFrame:
    cols = ["building_id", "thermal_sensation", "top", "ta", "rh", "vel", "clo", "met",
            "season", "gender", "age", "t_mot_isd"]
    m = pd.read_csv(RAW / "ashrae" / "db_measurements_v2.1.0.csv.gz", usecols=cols,
                    low_memory=False)
    md = pd.read_csv(RAW / "ashrae" / "db_metadata.csv")
    d = m.merge(md, on="building_id", how="left", validate="many_to_one")
    d = d.rename(columns={"thermal_sensation": "tsv", "t_mot_isd": "t_rm"})
    n0 = len(d)
    d = d[d.quality_assurance != "fail"]
    n_qa = len(d)
    d = d[d.country != "china"]  # 與 Chinese dataset 重疊，見 README 前處理決定
    n_cn = len(d)
    d = d[d.tsv.notna() & d.top.notna() & d.region.notna()]
    d = d.assign(
        source="ASHRAE",
        season3=season3(d.season),
        cooling=d.cooling_type.map({"air conditioned": "AC", "mixed mode": "MM",
                                    "naturally ventilated": "NV"}),
        btype=d.building_type.replace({"multifamily housing": "residential",
                                       "senior center": "others"}),
        cluster="A" + d.building_id.astype(str),
        study=d.publication.fillna(d.contributor).astype(str),
    )
    d.attrs["flow"] = [("原始紀錄", n0), ("排除 QA fail", n_qa), ("排除 ASHRAE 中國樣本", n_cn),
                       ("TSV、top、region 皆非缺值", len(d))]
    return d


def load_chinese() -> pd.DataFrame:
    c = pd.read_csv(OUT / "chinese_clean.csv", low_memory=False)
    c = c[c.tsv.notna() & c.top.notna()].copy()
    c["cooling"] = c.op_mode.map(CN_COOLING)  # 未列出者（Others、Floor radiation + fan coil）為缺值
    fn = c.building_function.astype(str)
    c["btype"] = np.select([fn.eq("Office"), fn.isin(["Classroom", "Laboratory"]),
                            fn.isin(["Bedroom", "Living room", "Dormitory", "Study"])],
                           ["office", "classroom", "residential"], "others")
    c["season3"] = season3(c.season)
    keys = ["contributor", "city_short", "year", "season", "building_type", "building_function",
            "op_mode"]
    c["cluster"] = "C" + c.groupby(keys, dropna=False).ngroup().astype(str)  # 擬建築
    c["study"] = c.contributor.astype(str)
    c["region"], c["source"], c["country"] = "china", "Chinese", "china"
    return c


# Chinese 運轉模式 → 空調模式。「Floor radiation + fan coil」無法判斷冷/暖，與 Others 一起設為缺值。
CN_COOLING = {
    "Naturally Ventilated": "NV",
    "Convection cooling": "AC", "Radiant floor cooling": "AC", "Split air conditioner": "AC",
    "Cold radiation ceiling cooling": "AC", "Air conditioner + fan": "AC",
    "Radiator heating": "Heated", "Convection heating": "Heated",
    "Radiant floor heating": "Heated", "Air conditioning heating": "Heated",
    "Furnace heating": "Heated", "Ceiling capillary heating": "Heated", "self-heating": "Heated",
    "Small electric heater heating": "Heated",
}

SCALES_REGION = {
    "asia": ["Iran", "China", "India", "Malaysia", "Indonesia", "South Korea", "Jordan",
             "Japan", "Taiwan", "Oman", "United Arab Emirates", "Iraq", "Sri Lanka"],
    "europe": ["Germany", "United Kingdom", "Sverige", "The Netherlands", "Polska", "Spain",
               "France", "Italy", "Greece", "Danmark"],
    "americas": ["USA", "Ecuador", "Brasil", "Chile"],
    "oceania": ["Australia"],
    "africa": ["Nigeria", "Uganda"],
}


def load_scales() -> pd.DataFrame:
    s = pd.read_csv(RAW / "scales" / "FinalDataset_2019-04-30.csv", encoding="latin1",
                    low_memory=False)
    rmap = {c: r for r, cs in SCALES_REGION.items() for c in cs}
    s = s.assign(
        tsv=s.StateTSVF - 4,  # 1..7 → −3..+3
        top=s.TinOpSurv.fillna(s.Tin),  # 操作溫度缺時退用室內空氣溫度（Tin）
        top_is_air=s.TinOpSurv.isna() & s.Tin.notna(),
        region=s.SurvCountry.map(rmap),
        country=s.SurvCountry,
        cooling=s.StatusHVACcat.map({"Air conditioned": "AC", "Air cooled": "AC",
                                     "Natural Ventilated": "NV", "Mixed ventilation": "MM",
                                     "Heated": "Heated", "Mech ventilation": "MV"}),
        season3=season3(s.SeasonStr.fillna(s.Season).astype(str)),
        cluster="S" + s.SurvID.astype(str),
        study="S" + s.SurvCity.astype(str),
        source="Scales",
        year=pd.to_numeric(s.SurvDate.astype(str).str[:4], errors="coerce"),
    )
    return s[s.tsv.notna() & s.top.notna() & s.region.notna()]


# ---------------------------------------------------------------- analyses
def data_overview(a, c, s):
    h("1. 資料量與類型")
    rows = []
    for name, d in [("ASHRAE DB II（主）", a), ("Chinese dataset（對照）", c),
                    ("Scales Project（第三方驗證）", s)]:
        rows.append({"資料集": name, "紀錄數": len(d), "建築/調查單位": d.cluster.nunique(),
                     "研究來源": d.study.nunique(), "國家": d.country.nunique(),
                     "年份": f"{int(d.year.min())}–{int(d.year.max())}"})
    tbl(pd.DataFrame(rows), index=False, floatfmt=".0f")
    p("ASHRAE 篩選流程：")
    tbl(pd.DataFrame(a.attrs["flow"], columns=["步驟", "剩餘紀錄"]), index=False, floatfmt=".0f")
    p("ASHRAE 各地區 × 空調模式（紀錄數；空調模式缺值的 "
      f"{a.cooling.isna().sum():,} 筆不列入此表）：")
    tbl(pd.crosstab(a.region, a.cooling, margins=True), floatfmt=".0f")
    p("ASHRAE 各地區 × 季節（紀錄數）：")
    tbl(pd.crosstab(a.region, a.season3, margins=True), floatfmt=".0f")
    p("ASHRAE 各地區 × 年代（紀錄數）：")
    tbl(pd.crosstab(a.region, (a.year // 10 * 10).astype(int).astype(str) + "s", margins=True),
        floatfmt=".0f")
    p("> 注意：大洋洲包含夏威夷檀香山（RP-884，美國籍）3,544 筆；地理上屬大洋洲，"
      "正式分析會做「移到美洲」的敏感度分析。")


def distributions(d):
    h("2. 分布：熱感受與室溫")
    p("### 2.1 室溫分布（各地區的受訪者，本來就處在不同溫度）\n")
    g = d.groupby("region").top
    tbl(pd.DataFrame({"n": g.size().astype(str), "平均": g.mean(), "SD": g.std(), "P10": g.quantile(.1),
                      "中位數": g.median(), "P90": g.quantile(.9)}).rename(index=REGION_ZH),
        floatfmt=".2f")
    p("→ 室溫分布不同，所以直接比較各地區的平均 TSV 會混入「室溫本來就不同」的效果；"
      "這是後面要做條件化與標準化的原因。\n")
    p("### 2.2 TSV 七點分布（只取 24–27 °C，室溫相近）\n")
    p("非整數 TSV 四捨五入到最近整數（.5 依 numpy 規則取偶數）後歸類；"
      "所以 0.5 < TSV < 1 會顯示在 +1 欄，但不算進後面「偏暖」（TSV ≥ +1）的定義。\n")
    w = d[d.top.between(24, 27)]
    ct = pd.crosstab(w.region, w.tsv.round().clip(-3, 3).astype(int))
    tbl((ct.div(ct.sum(1), axis=0) * 100).rename(index=REGION_ZH), floatfmt=".1f")
    chi2, pv, dof, _ = stats.chi2_contingency(ct)
    n = ct.values.sum()
    v = np.sqrt(chi2 / (n * (min(ct.shape) - 1)))
    p(f"卡方同質性檢定：χ²({dof}) = {chi2:.1f}，p = {pv:.2g}，Cramér's V = {v:.3f}"
      "（紀錄非獨立，此 p 值只作描述；正式推論用 cluster bootstrap）。\n")
    p("### 2.3 各溫度區間的「覺得偏暖」比例 P(TSV ≥ +1 | 溫度區間, 地區)\n")
    d = d.assign(tbin=pd.cut(d.top, TEMP_BINS), warm=(d.tsv >= 1).astype(int))
    pv_ = d.pivot_table(index="tbin", columns="region", values="warm", aggfunc="mean",
                        observed=True)
    nn = d.pivot_table(index="tbin", columns="region", values="warm", aggfunc="size",
                       observed=True)
    tbl((pv_.where(nn >= 50) * 100).rename(columns=REGION_ZH), floatfmt=".1f")
    p("（n < 50 的格子留空。）\n")
    return d


def regression_block(d, B, rng):
    h("3. 調整季節、建築類型、空調模式後，地區差異還在嗎？")
    m = d.dropna(subset=["season3", "cooling", "btype"]).copy()
    m["region"] = pd.Categorical(m.region, REGIONS)
    ctrl = "C(season3) + C(cooling) + C(btype)"
    f_add = smf.ols(f"tsv ~ top + C(region) + {ctrl}", m).fit()
    f_int = smf.ols(f"tsv ~ top * C(region) + {ctrl}", m).fit()
    lg = smf.logit(f"warm ~ top + C(region) + {ctrl}", m).fit(disp=0)
    p(f"分析樣本 n = {len(m):,}（排除季節、空調模式或建築類型缺值者）。參考組：亞洲。\n")
    rows = {}
    slope = f_add.params["top"]
    for r in REGIONS[1:]:
        k = f"C(region)[T.{r}]"
        rows[REGION_ZH[r]] = {
            "ΔTSV（vs 亞洲）": f_add.params[k],
            "換算 °C（÷迴歸斜率）": f_add.params[k] / slope,
            "換算 °C（Griffiths G=0.5）": f_add.params[k] / 0.5,
            "偏暖勝算比 OR": np.exp(lg.params[k]),
            "斜率差（每°C）": f_int.params[f"top:C(region)[T.{r}]"],
        }
    tbl(pd.DataFrame(rows).T, floatfmt=".3f")
    p(f"亞洲的溫度斜率（每 1 °C 的 TSV 變化）= {f_int.params['top']:.3f}；"
      f"共同斜率 = {slope:.3f}。")
    p("「換算成溫度差」= 地區截距差 ÷ 斜率：例如 +2 代表該地區受訪者在同樣室溫下的感受，"
      "相當於亞洲受訪者在高 2 °C 的房間裡的感受。")
    p("⚠ 兩種換算各自依賴一個假設，不是嚴格的上下界：「÷迴歸斜率」假設田野斜率就是真實的敏感度"
      "（但斜率常被個別差異、量測誤差與行為調適稀釋，會使換算偏大）；「÷0.5」假設受訪者的真實"
      "敏感度是 Griffiths 常數 0.5/°C（文獻中 NV 與 AC 建築不同）。正式報告並列兩者，"
      "當作「不同假設下的範圍」。\n")
    F = f_int.compare_f_test(f_add)
    p(f"交互作用（各地區斜率是否相同）巢狀 F 檢定：F = {F[0]:.1f}，df = {int(F[2])}，"
      f"p = {F[1]:.2g}（紀錄非獨立，僅供探索）。\n")

    # 模型標準化（law of total probability）：讓每個地區「住進」同一個參考人群的室溫/季節/空調分布
    h("3.1 標準化偏暖機率（以全體 ASHRAE 樣本的條件分布為共同參考）", 3)

    def make_std(formula, temps=()):
        """模型標準化：每位受訪者都「假裝」成地區 r 的人，預測偏暖機率再平均。

        temps 不為空時，另外把室溫固定在 t（其餘共變數照原分布）算 π_r(t)。
        """
        def fn(df):
            regs = [r for r in REGIONS if (df.region == r).any()]
            df = df.assign(region=pd.Categorical(df.region.astype(str), regs))
            fit = smf.logit(formula, df).fit(disp=0, maxiter=100)
            NONCONV[0] += 0 if fit.mle_retvals["converged"] else 1
            out = {}
            for r in regs:
                dr = df.assign(region=pd.Categorical([r] * len(df), regs))
                out[r] = fit.predict(dr).mean()
                for t in temps:
                    out[f"{r}@{t}"] = fit.predict(dr.assign(top=float(t))).mean()
            return out
        return fn

    std_probs = make_std(f"warm ~ top + C(region) + {ctrl}")
    est = std_probs(m)
    main = stratified_cluster_bootstrap(m, "study", B, rng, std_probs)
    sens = stratified_cluster_bootstrap(m, "cluster", B, rng, std_probs)
    n_study = m.groupby("region", observed=True).study.nunique()
    n_bld = m.groupby("region", observed=True).cluster.nunique()

    p("不確定性的算法（見 methodology 4.3）：**主分析**以「研究」為重抽單位，"
      "依地區分層（每個地區內各自重抽研究，研究內的建築與受訪者整批帶入）；"
      "**敏感度分析**以「建築」為重抽單位。同一篇研究的建築共用研究團隊、城市、問卷與季節，"
      "彼此不獨立，所以研究層級才是最高一層的相依單位。\n")
    rows = {}
    for r in REGIONS:
        ok = n_study[r] >= 2
        rows[REGION_ZH[r]] = {
            "研究數": str(n_study[r]), "建築數": str(n_bld[r]), "標準化偏暖機率 %": est[r] * 100,
            "95% CI（研究層級）": f"[{main[r].quantile(.025) * 100:.1f}, "
            f"{main[r].quantile(.975) * 100:.1f}]" if ok else "—",
            "95% CI（建築層級）": f"[{sens[r].quantile(.025) * 100:.1f}, "
            f"{sens[r].quantile(.975) * 100:.1f}]",
        }
    tbl(pd.DataFrame(rows).T, floatfmt=".1f")
    p("（只有 1 篇研究的地區無法以研究層級重抽，CI 以「—」表示，只報告估計值。）\n")

    p("**各地區 − 亞洲**（百分點）：")
    drows = {}
    for r in REGIONS[1:]:
        dm, ds = (main[r] - main.asia) * 100, (sens[r] - sens.asia) * 100
        ok = n_study[r] >= 2
        drows[REGION_ZH[r]] = {
            "差異": (est[r] - est["asia"]) * 100,
            "95% CI（研究層級，主分析）": f"[{dm.quantile(.025):.1f}, {dm.quantile(.975):.1f}]"
            if ok else "—（僅 1 篇研究）",
            "95% CI（建築層級，敏感度）": f"[{ds.quantile(.025):.1f}, {ds.quantile(.975):.1f}]",
        }
    tbl(pd.DataFrame(drows).T, floatfmt=".1f")
    p(f"B = {B}（主分析 {len(main)} 次、敏感度 {len(sens)} 次全部保留；分層重抽保證每個地區都有樣本，"
      "不會因缺地區而跳過重抽）。實務門檻 5 個百分點。\n")

    def diff_table(est_, boot, regs, ref="asia"):
        out = {}
        for r in regs:
            if r == ref or r not in est_:
                continue
            ok = n_study.get(r, 0) >= 2
            dm = (boot[r] - boot[ref]) * 100
            out[REGION_ZH[r]] = {
                "差異": (est_[r] - est_[ref]) * 100,
                "95% CI（研究層級）": f"[{dm.quantile(.025):.1f}, {dm.quantile(.975):.1f}]"
                if ok else "—（僅 1 篇研究）"}
        return pd.DataFrame(out).T

    h("3.1b 敏感度：允許各地區溫度斜率不同（top × 地區交互作用）", 3)
    p("主模型假設各地區的溫度斜率相同（勝算比在各溫度一致）。第 3 節的個體層級 F 檢定拒絕「斜率相同」"
      "（忽略群聚，只作描述），斜率差只有歐洲超過 0.05 門檻；仍另用含交互作用的模型重做標準化，"
      "並在 24／26／28 °C 計算 π_r(t)。\n")
    std_int = make_std(f"warm ~ top * C(region) + {ctrl}", temps=(24, 26, 28))
    est_i = std_int(m)
    boot_i = stratified_cluster_bootstrap(m, "study", B, rng, std_int)
    tbl(diff_table(est_i, boot_i, REGIONS), floatfmt=".1f")
    prow = {}
    for r in REGIONS:
        prow[REGION_ZH[r]] = {f"{t} °C": est_i[f"{r}@{t}"] * 100 for t in (24, 26, 28)}
    p("π_r(t)：室溫固定在 t、其他條件照全體分布時的偏暖機率（%，交互作用模型）。"
      "標 * 者 t 落在該地區室溫 P10–P90 之外，屬外插：")
    q = m.groupby("region", observed=True).top.quantile([.1, .9]).unstack()
    ptab = pd.DataFrame(prow).T.map(lambda v: f"{v:.1f}")
    for r in REGIONS:
        for t in (24, 26, 28):
            if not q.loc[r, .1] <= t <= q.loc[r, .9]:
                ptab.loc[REGION_ZH[r], f"{t} °C"] += " *"
    tbl(ptab, floatfmt=".1f")
    eu = {}
    for t in (24, 26, 28):
        dm = (boot_i[f"europe@{t}"] - boot_i[f"asia@{t}"]) * 100
        eu[f"{t} °C"] = {"歐洲 − 亞洲": (est_i[f"europe@{t}"] - est_i[f"asia@{t}"]) * 100,
                         "95% CI（研究層級）": f"[{dm.quantile(.025):.1f}, {dm.quantile(.975):.1f}]"}
    tbl(pd.DataFrame(eu).T, floatfmt=".1f")

    h("3.1c 敏感度：只用自然通風（NV）建築", 3)
    nv = m[m.cooling == "NV"].copy()
    p("全體樣本標準化會把冷氣建築的比例套到每個地區，但歐洲 6,453 筆中只有 116 筆是冷氣建築、"
      "非洲 1,335 筆中只有 43 筆（共變數重疊不足，結果依賴模型外推）。只用 NV 建築重做，"
      f"控制季節與建築類型；n = {len(nv):,}，研究數："
      + "、".join(f"{REGION_ZH[r]} {nv[nv.region == r].study.nunique()}" for r in REGIONS)
      + "。\n")
    std_nv = make_std("warm ~ top + C(region) + C(season3) + C(btype)")
    est_nv = std_nv(nv)
    boot_nv = stratified_cluster_bootstrap(nv, "study", B, rng, std_nv)
    n_study_nv = nv.groupby("region", observed=True).study.nunique()
    t_nv = diff_table(est_nv, boot_nv, REGIONS)
    for r in t_nv.index:
        key = [k for k, v in REGION_ZH.items() if v == r][0]
        if n_study_nv.get(key, 0) < MIN_STUDIES_CI:
            t_nv.loc[r, "95% CI（研究層級）"] = f"—（{n_study_nv.get(key, 0)} 篇研究，不足）"
    tbl(t_nv, floatfmt=".1f")
    p(f"研究數少於 {MIN_STUDIES_CI} 篇的地區，分層重抽只有極少數不同組合，百分位數 CI 沒有意義，"
      "所以不報告。\n")
    p(f"所有 logit 擬合（含 bootstrap）中未收斂的次數：{NONCONV[0]}。\n")

    h("3.2 逐一剔除一篇研究（歐洲 − 亞洲）", 3)
    p("研究數少時，百分位數 Bootstrap 的區間可能偏窄，所以同時報告「拿掉任何一篇研究後，差異還剩多少」。\n")
    lo = []
    for s in m.study.unique():
        sub = m[m.study != s]
        if not {"europe", "asia"} <= set(sub.region.astype(str)):
            continue
        e = std_probs(sub)
        lo.append({"剔除的研究": str(s)[:60], "地區": REGION_ZH[str(m[m.study == s].region.iloc[0])],
                   "歐洲 − 亞洲": (e["europe"] - e["asia"]) * 100})
    full = (est["europe"] - est["asia"]) * 100
    lo = pd.DataFrame(lo)
    lo["與全樣本差"] = lo["歐洲 − 亞洲"] - full
    p(f"共 {len(lo)} 篇研究；剔除後的差異介於 {lo['歐洲 − 亞洲'].min():.1f} 到 "
      f"{lo['歐洲 − 亞洲'].max():.1f} 個百分點（全樣本 {full:.1f}）。"
      "影響最大的三篇（依 |與全樣本差| 排序）：")
    top3 = lo.reindex(lo["與全樣本差"].abs().sort_values(ascending=False).index).head(3)
    tbl(top3, index=False, floatfmt=".1f")
    p("剔除歐洲、亞洲以外的研究也會改變差異：標準化以全體樣本為參考人群，季節、空調、建築類型的係數"
      "也由所有地區共同估計，所以任何一篇研究都會影響參考分布與共用係數。\n")
    return m


def stratified_cluster_bootstrap(df, unit, B, rng, fn):
    """依地區分層的群聚 Bootstrap：在每個地區內，對 unit（研究或建築）有放回重抽。

    被抽中的 unit 整批帶入其下所有紀錄（階層資料對最上層單位重抽；文獻見 docs/literature_review.md [7.7b]）。
    分層讓每次重抽各地區的單位數固定，不會出現某地區沒有樣本的重抽。
    """
    key = df.region.astype(str) + "|" + df[unit].astype(str)  # 同一研究跨地區時，各地區分開算
    idx = df.groupby(key).indices
    by_region = {r: key[df.region == r].unique() for r in REGIONS if (df.region == r).any()}
    out = []
    for _ in range(B):  # noqa: B007
        pick = np.concatenate([rng.choice(u, len(u), replace=True) for u in by_region.values()])
        out.append(fn(df.iloc[np.concatenate([idx[k] for k in pick])]))
    return pd.DataFrame(out)


def importance(m):
    h("4. 哪些因子最影響熱感受？（drop-one ΔR²）")
    full = ["top", "C(region)", "C(season3)", "C(cooling)", "C(btype)", "rh", "vel", "clo",
            "met"]
    mm = m.dropna(subset=["rh", "vel", "clo", "met"])
    base = smf.ols("tsv ~ " + " + ".join(full), mm).fit()
    zh = {"top": "室內操作溫度", "C(region)": "地區", "C(season3)": "季節",
          "C(cooling)": "空調模式", "C(btype)": "建築類型", "rh": "相對濕度", "vel": "風速",
          "clo": "衣著量", "met": "代謝率"}
    rows = []
    for t in full:
        r = smf.ols("tsv ~ " + " + ".join(x for x in full if x != t), mm).fit()
        rows.append({"因子": zh[t], "ΔR²（拿掉後下降）": base.rsquared - r.rsquared})
    out = pd.DataFrame(rows).sort_values("ΔR²（拿掉後下降）", ascending=False)
    p(f"樣本 n = {len(mm):,}；完整模型 R² = {base.rsquared:.3f}。")
    tbl(out, index=False, floatfmt=".4f")
    p("→ 室溫是第一因子；地區是第二，大於風速、空調模式、建築類型與其他物理變數。"
      "季節在這個模型中幾乎沒有額外解釋力。ΔR² 只回答「拿掉後少解釋多少變異」，"
      "空調模式、季節、建築類型列為控制因子的理由是它們在各地區的組成差很多（第 1 節），"
      "不是因為 ΔR² 大。\n")
    return out


def time_block(d):
    h("5. 年份：同一國家在不同年代，感受分布有沒有改變？")
    sub = d[d.country.isin(["australia", "usa", "uk", "india", "singapore", "indonesia"])]
    sub = sub.assign(decade=(sub.year // 10 * 10).astype(int))
    rows = []
    for (cn, dec), g in sub.groupby(["country", "decade"]):
        if len(g) < 200:
            continue
        fit = smf.ols("tsv ~ top", g).fit()
        rows.append({"國家": cn, "年代": dec, "n": len(g), "平均室溫": g.top.mean(),
                     "平均 TSV": g.tsv.mean(), "斜率": fit.params["top"],
                     "TSV=0 的室溫": -fit.params["Intercept"] / fit.params["top"]})
    tbl(pd.DataFrame(rows), index=False, floatfmt=".2f")
    p("→ 年代與國家、研究者高度共線（同一國家常只有一兩次調查），年份只能做描述性比較，"
      "不能單獨解釋成「人變得比較怕熱」。\n")


def replication(a, c, s):
    h("6. 三套資料對照：相近室溫（24–27 °C）下的偏暖比例")
    rows = []
    for d in [a, c, s]:
        w = d[d.top.between(24, 27)]
        for r, g in w.groupby("region"):
            if len(g) < 30:
                continue
            rows.append({"資料": d.source.iloc[0], "地區": REGION_ZH[r], "n": len(g),
                         "平均 TSV": g.tsv.mean(), "偏暖%": (g.tsv >= 1).mean() * 100})
    tbl(pd.DataFrame(rows), index=False, floatfmt=".2f")
    p("→ 若三套獨立蒐集的資料都出現「亞洲（含中國）偏暖比例低於歐洲」，"
      "地區差異比較不像單一資料庫的抽樣偶然。\n")


def semantics(raw_scales):
    h("7. 另一種解釋：同一個字，不同語言的人理解不同？（Scales Project 語意題）")
    p("Q1 要受訪者把「slightly warm / warm」等標籤放到 0–100 的連續尺上；"
      "若某語言把「slightly warm」放得更靠近 hot 端，那個語言的人就較少勾「slightly warm」，"
      "觀察到的地區差異有一部分可能來自量尺語意，而不是生理感受。\n")
    s = raw_scales
    g = s.groupby("SurvLng").agg(
        n=("Index", "size"),
        neutral_position=("Q1NeutralUnadj", "median"),
        slightly_warm_position=("Q1SlWarmUnadj", "median"),
        warm_position=("Q1WarmUnadj", "median"),
    )
    g = g[g.n >= 100].sort_values("slightly_warm_position")
    tbl(g.rename(columns={"neutral_position": "中性位置", "slightly_warm_position": "微暖位置",
                          "warm_position": "暖位置"}), floatfmt=".1f")
    p("（語言代碼：en 英文、de 德文、zh 簡中、tw 繁中、fa 波斯文、ar 阿拉伯文、ja 日文等。"
      "理想等距位置：中性 50、微暖 66.7、暖 83.3。）\n")


def figures(d):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "Noto Sans CJK TC", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    FIG.mkdir(parents=True, exist_ok=True)
    colors = {"asia": "#d95f02", "europe": "#1b9e77", "americas": "#7570b3",
              "oceania": "#e7298a", "africa": "#66a61e", "china": "#a6761d"}
    centers = np.arange(19, 32)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for r, g in d.groupby("region"):
        g = g.assign(b=g.top.round())
        st = g.groupby("b").warm.agg(["mean", "size"]).reindex(centers)
        st = st[st["size"] >= 50]
        ax.plot(st.index, st["mean"] * 100, "-o", ms=4, color=colors[r], label=REGION_ZH[r])
    ax.set(xlabel="室內操作溫度（°C，四捨五入到整數）", ylabel="覺得偏暖的比例（%）",
           title="同樣的室溫，不同地區覺得偏暖的比例")
    ax.legend(frameon=False)
    ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(FIG / "eda_warm_prob_by_temp.png", dpi=150)
    plt.close(fig)

    w = d[d.top.between(24, 27)]
    ct = pd.crosstab(w.region, w.tsv.round().clip(-3, 3).astype(int), normalize="index")
    fig, ax = plt.subplots(figsize=(7, 4))
    left = np.zeros(len(ct))
    cmap = plt.get_cmap("RdBu_r", 7)
    for i, k in enumerate(range(-3, 4)):
        v = ct.get(k, pd.Series(0, index=ct.index)).values * 100
        ax.barh([REGION_ZH[r] for r in ct.index], v, left=left, color=cmap(i), label=f"{k:+d}")
        left += v
    ax.set(xlabel="%", title="室溫 24–27 °C 時的熱感受投票分布")
    ax.legend(ncol=7, loc="upper center", bbox_to_anchor=(.5, -.15), frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "eda_tsv_distribution_24_27.png", dpi=150)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--B", type=int, default=200, help="cluster bootstrap 次數（探索用）")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    rng = np.random.default_rng(SEED)

    a, c = load_ashrae(), load_chinese()
    raw_scales = pd.read_csv(RAW / "scales" / "FinalDataset_2019-04-30.csv", encoding="latin1",
                             low_memory=False)
    s = load_scales()

    p("# 探索性分析：相近室溫下，不同地區的熱感受")
    p(f"\n由 `scripts/02_regional_eda.py` 產生（seed = {SEED}，bootstrap B = {args.B}）。"
      "本報告是**探索**：用來決定正式分析的焦點，p 值僅供描述。")
    data_overview(a, c, s)
    ad = distributions(a)
    m = regression_block(ad, args.B, rng)
    importance(m)
    time_block(ad)
    replication(a, c, s)
    semantics(raw_scales)
    allr = pd.concat([ad, c.assign(warm=(c.tsv >= 1).astype(int))], ignore_index=True)
    figures(allr)
    p("![](figures/eda_warm_prob_by_temp.png)\n\n![](figures/eda_tsv_distribution_24_27.png)")

    keep = ["source", "region", "country", "cluster", "study", "year", "season3", "cooling",
            "btype", "tsv", "top", "top_is_air", "rh", "vel", "clo", "met"]
    for name, d in [("ashrae", a), ("chinese", c), ("scales", s)]:
        d.reindex(columns=keep).to_csv(OUT / f"analysis_{name}.csv", index=False)
    (REP / "regional_eda.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
