"""資料盤點：ASHRAE DB II、Chinese Thermal Comfort Dataset、Scales Project、IEA。

執行：python scripts/01_data_inventory.py （在 Final_project/ 底下）
輸出：
  reports/data_inventory.md          盤點報告（結構、品質、可行性）
  data/processed/chinese_clean.csv   解碼並統一欄名後的 Chinese dataset（不篩選、不去重）

本腳本只「描述」資料，不做分析用的篩選。分析用的篩選與欄位統一由 02_regional_eda.py 負責。
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
REP = ROOT / "reports"
MIN_N_PER_BUILDING = 20  # 與 docs/methodology.md 4.7 一致

# 合理範圍：超出者只標記，不刪除（刪除規則在 02 決定）
PLAUSIBLE = {
    "tsv": (-3, 3), "ta": (5, 45), "top": (5, 45), "tr": (5, 50), "rh": (0, 100),
    "vel": (0, 5), "clo": (0, 3), "met": (0.7, 4), "age": (15, 100), "t_rm": (-30, 40),
}

# Chinese CSV 欄名有亂碼，依位置取欄；PREFIX 用來確認位置沒有錯
CN_COLS = {
    0: ("id", "ID"), 1: ("code", "A1."), 2: ("date", "A2."), 3: ("contributor", "A3."),
    4: ("season", "A4."), 5: ("city", "A5."), 6: ("climate_zone", "A6."),
    7: ("building_type", "B1."), 8: ("building_function", "B2."), 10: ("op_mode", "B4."),
    13: ("gender", "C1."), 14: ("age", "C2."), 17: ("living_years", "C5."),
    18: ("tsv", "D1.TSV"), 19: ("tcv", "D2.TCV"), 20: ("tav", "D3.TAV"),
    21: ("clo", "D5."), 22: ("met", "D6."), 24: ("ta", "E1."), 25: ("rh", "E2."),
    26: ("vel", "E3."), 27: ("tg", "E4."), 41: ("top", "F1."), 42: ("tr", "F2."),
    44: ("pmv", "F4.PMV"), 46: ("t_out", "G1."), 47: ("t_out_daily", "G2."),
    48: ("t_out_monthly", "G3."), 49: ("t_rm7", "G4.7-Day"), 50: ("t_rm15", "G4.15-Day"),
}
CN_TEXT = ["code", "contributor", "season", "city", "climate_zone", "building_type",
           "building_function", "op_mode", "gender"]

# ---------------------------------------------------------------- report helpers
lines: list[str] = []


def h(t, lvl=2):
    lines.append(f"\n{'#' * lvl} {t}\n")


def p(t=""):
    lines.append(str(t))


def tbl(df, index=True, floatfmt=".2f"):
    lines.append("")
    lines.append(df.to_markdown(index=index, floatfmt=floatfmt))
    lines.append("")


def completeness_grade(rate: float) -> str:
    """依非缺值比例分級（explore-data 框架）。"""
    if rate > 0.99:
        return "完整"
    if rate >= 0.95:
        return "大致完整"
    if rate >= 0.80:
        return "不完整"
    return "稀疏"


def numeric_profile(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    rows = {}
    for col in cols:
        x = df[col]
        lo, hi = PLAUSIBLE.get(col, (-np.inf, np.inf))
        rate = x.notna().mean()
        rows[col] = {
            "非缺值%": rate * 100, "分級": completeness_grade(rate),
            "min": x.min(), "p1": x.quantile(.01), "median": x.median(),
            "p99": x.quantile(.99), "max": x.max(),
            "超出合理範圍": int(((x < lo) | (x > hi)).sum()),
        }
    return pd.DataFrame(rows).T


# ---------------------------------------------------------------- loaders
def load_ashrae() -> pd.DataFrame:
    meas = pd.read_csv(RAW / "ashrae" / "db_measurements_v2.1.0.csv.gz", low_memory=False)
    meta = pd.read_csv(RAW / "ashrae" / "db_metadata.csv")
    assert meta["building_id"].is_unique, "metadata building_id 重複"
    assert meas["building_id"].isin(meta["building_id"]).all(), "measurements 有對不到 metadata 的 building_id"
    a = meas.merge(meta, on="building_id", how="left", validate="many_to_one")
    a = a.rename(columns={"thermal_sensation": "tsv", "t_mot_isd": "t_rm"})
    a["valid"] = a["tsv"].notna() & a["ta"].notna()
    return a


def load_chinese() -> pd.DataFrame:
    parts = []
    for cls in ["I", "II", "III"]:
        d = pd.read_csv(RAW / "chinese" / f"CN_Class{cls}.csv", header=1,
                        encoding="cp950", encoding_errors="replace", low_memory=False)
        for pos, (name, prefix) in CN_COLS.items():
            assert str(d.columns[pos]).startswith(prefix), \
                f"Class {cls} 第 {pos} 欄應為 {prefix}…，實際為 {d.columns[pos]!r}"
        d = d.iloc[:, list(CN_COLS)].copy()
        d.columns = [name for name, _ in CN_COLS.values()]
        d["cn_class"] = cls
        parts.append(d)
    c = pd.concat(parts, ignore_index=True)
    c = c[c["code"].notna()].copy()
    c["row_id"] = c["cn_class"] + "-" + c["id"].astype(str)  # code 不唯一，以類別＋列號為鍵

    for col in CN_TEXT:
        c[col] = c[col].astype("string").str.strip().str.replace(r"\s+", " ", regex=True)
    c["climate_zone"] = c["climate_zone"].str.replace("Sever cold", "Severe cold", regex=False)
    c["building_type"] = c["building_type"].str.replace("Educationnal", "Educational", regex=False)
    c["contributor"] = c["contributor"].str.replace(r"Xi.an", "Xi'an", regex=True)

    numeric = [name for name, _ in CN_COLS.values() if name not in CN_TEXT + ["id", "date"]]
    c[numeric] = c[numeric].apply(pd.to_numeric, errors="coerce")
    c["date"] = pd.to_datetime(c["date"], errors="coerce")
    c["year"] = c["date"].dt.year
    c["city_short"] = (c["city"].str.split(",").str[-1]
                       .str.replace(" City", "", regex=False).str.strip())
    c["study_prefix"] = c["code"].str.extract(r"^([A-Za-z]+\d*[a-z]*)")[0]
    c["t_rm"] = c["t_rm7"]
    # Chinese 的 ta 有缺值但 top 完整，有效樣本以 top 判斷
    c["valid"] = c["tsv"].notna() & c["top"].notna()
    c["nv"] = c["op_mode"].str.contains("Natural", case=False, na=False)
    return c


def load_scales() -> pd.DataFrame:
    return pd.read_csv(RAW / "scales" / "FinalDataset_2019-04-30.csv",
                       low_memory=False, encoding="latin1")


def load_iea() -> pd.DataFrame:
    d = pd.read_csv(RAW / "iea" / "iea_appliances_db_full_2026-12-03.csv", low_memory=False)
    return d[d["ENDUSE"] == "AC"]


# ---------------------------------------------------------------- sections
def section_overview(a, c, s):
    h("1. 總覽")
    tbl(pd.DataFrame({
        "資料集": ["ASHRAE DB II v2.1.0", "Chinese Thermal Comfort Dataset", "Scales Project"],
        "一列代表": ["一位受訪者的一次投票", "一位受訪者的一次投票", "一位受訪者的問卷"],
        "總筆數": [len(a), len(c), len(s)],
        "有效筆數（TSV 與室溫皆有值）": [int(a["valid"].sum()), int(c["valid"].sum()), "—"],
        "國家數": [a["country"].nunique(), 1, s["SurvCountry"].nunique()],
        "城市數": [a["city"].nunique(), c["city_short"].nunique(), s["SurvCity"].nunique()],
        "年份": [f"{int(a['year'].min())}–{int(a['year'].max())}",
                 f"{int(c['year'].min())}–{int(c['year'].max())}", "2017–2018"],
    }), index=False)


def section_ashrae(a):
    h("2. ASHRAE DB II")
    av = a[a["valid"]]
    p("各國有效樣本（前 25 名）：")
    tbl(av.groupby("country")
        .agg(n=("tsv", "size"), buildings=("building_id", "nunique"),
             publications=("publication", "nunique"), cities=("city", "nunique"),
             year_min=("year", "min"), year_max=("year", "max"),
             tsv_mean=("tsv", "mean"), ta_mean=("ta", "mean"))
        .sort_values("n", ascending=False).head(25))

    h("2.1 數值欄位概況（有效樣本）", 3)
    tbl(numeric_profile(av, ["tsv", "ta", "top", "tr", "rh", "vel", "clo", "met", "age", "t_rm"]))

    h("2.2 類別欄位的取值", 3)
    for col in ["region", "season", "cooling_type", "building_type", "gender", "database"]:
        p(f"- `{col}`：{av[col].value_counts(dropna=False).to_dict()}")
    p("")

    h("2.3 關鍵欄位缺值：依地區", 3)
    p("$T_{op}$ 缺值決定 ASHRAE 能用於地區比較的樣本（見 methodology 4.6）；"
      "$t_{rm}$（室外 7 日均溫）在新題目中不使用，只列出供參考：")
    tbl(av.groupby("region").agg(
        n=("tsv", "size"),
        top_pct=("top", lambda x: x.notna().mean() * 100),
        top_or_tatr_pct=("top", lambda x: (x.notna() | (av.loc[x.index, "tr"].notna())).mean() * 100),
        t_rm_pct=("t_rm", lambda x: x.notna().mean() * 100),
        clo_pct=("clo", lambda x: x.notna().mean() * 100)))

    h("2.4 TSV 量表", 3)
    p(f"TSV 非整數比例：{(av['tsv'] % 1 != 0).mean():.1%}")


def section_chinese(c):
    h("3. Chinese Thermal Comfort Dataset")
    cv = c[c["valid"]]
    p(f"Class I / II / III 筆數：{c['cn_class'].value_counts().sort_index().to_dict()}")
    p(f"TSV 非整數比例：{(cv['tsv'] % 1 != 0).mean():.1%}（部分研究使用連續量表）")
    p("")

    h("3.1 數值欄位概況（有效樣本）", 3)
    tbl(numeric_profile(cv, ["tsv", "ta", "top", "tr", "rh", "vel", "clo", "met", "age", "t_rm"]))

    h("3.2 類別欄位的取值", 3)
    for col in ["season", "building_type", "gender", "climate_zone"]:
        p(f"- `{col}`：{cv[col].value_counts(dropna=False).to_dict()}")
    p("")
    p("運轉模式：")
    tbl(cv["op_mode"].value_counts().rename("n").to_frame())
    p("貢獻單位與研究代碼：")
    tbl(cv.groupby(["contributor", "study_prefix"]).size().rename("n").reset_index(), index=False)

    h("3.3 各城市", 3)
    tbl(cv.groupby(["climate_zone", "city_short"])
        .agg(n=("tsv", "size"), year=("year", lambda x: f"{x.min():.0f}–{x.max():.0f}"),
             contributors=("contributor", "nunique"), top_mean=("top", "mean"), tsv_mean=("tsv", "mean"))
        .sort_values("n", ascending=False).reset_index(), index=False)


def section_quality(a, c):
    h("4. 資料品質問題")
    p("以下只標記問題，不刪除資料；篩選規則見 README「前處理決定」與 `02_regional_eda.py`。")
    p("")
    av, cv = a[a["valid"]], c[c["valid"]]

    dup_a = a.drop(columns=["index", "record_id"]).duplicated()
    jan1 = c["date"].dt.strftime("%m-%d").eq("01-01")
    issues = pd.DataFrame([
        ["ASHRAE", "主鍵 `record_id` 重複", int(a["record_id"].duplicated().sum()), "—"],
        ["ASHRAE", "整列內容完全相同（不含 index、record_id）", int(dup_a.sum()),
         "多為同一場次量測、多人投票相同（無 subject_id 可區分），可能是合法資料，保留"],
        ["ASHRAE", "metadata `quality_assurance = fail` 的紀錄",
         int((a["quality_assurance"] == "fail").sum()), "02 中排除"],
        ["ASHRAE", "`region` 缺值", int(av["region"].isna().sum()), "02 中直接排除（不補）"],
        ["Chinese", "`code` 重複（同一 code 對應不同紀錄）",
         int(c["code"].duplicated().sum()), "code 不是唯一鍵，改用 `row_id`（類別＋列號）"],
        ["Chinese", "整列內容完全相同（不含 id、類別）",
         int(c.drop(columns=["id", "cn_class", "row_id"]).duplicated().sum()), "—"],
        ["Chinese", "日期無法解析", int(c["date"].isna().sum()), "—"],
        ["Chinese", "日期為 1 月 1 日（疑似佔位值）", int(jan1.sum()),
         "季節與年份可能不可靠；目前分析不用室外溫度（t_rm），只影響季節欄位的可信度"],
        ["Chinese", "`ta` 缺值但 `top` 有值", int((c["ta"].isna() & c["top"].notna()).sum()),
         "有效樣本改以 top 判斷"],
        ["Chinese", "年齡 < 15 歲（最小 1 歲）", int((cv["age"] < 15).sum()), "1 歲不可能是受訪者，疑似輸入錯誤；年齡不進主分析"],
        ["兩庫", "季節編碼不同", "—",
         "ASHRAE：summer/winter/hot-wet/cool-dry/spring/autumn；Chinese：Summer/Winter/Transition Season，02 中統一"],
        ["兩庫", "運轉模式編碼不同", "—",
         "ASHRAE 三類（AC／MM／NV）；Chinese 16 類，02 中明確對應到 NV／AC／Heated，無法判斷冷暖者設為缺值"],
    ], columns=["資料集", "問題", "筆數", "處理方式"])
    tbl(issues, index=False)

    p("超出合理範圍的數值（範圍定義見腳本 `PLAUSIBLE`）：")
    rows = []
    for name, df in [("ASHRAE", av), ("Chinese", cv)]:
        for col, (lo, hi) in PLAUSIBLE.items():
            if col in df:
                bad = df[col][(df[col] < lo) | (df[col] > hi)]
                if len(bad):
                    rows.append([name, col, f"[{lo}, {hi}]", len(bad), f"{bad.min():.2f}–{bad.max():.2f}"])
    tbl(pd.DataFrame(rows, columns=["資料集", "欄位", "合理範圍", "筆數", "實際值範圍"]), index=False)
    cold = cv[cv["top"] < PLAUSIBLE["top"][0]]
    p(f"Chinese 室溫低於 {PLAUSIBLE['top'][0]}°C 的 {len(cold)} 筆來自："
      f"{cold.groupby(['city_short', 'season']).size().to_dict()}。"
      "都是冬季無集中供暖的地區，屬真實情況，**保留**。這些紀錄的室溫遠低於本題關心的 20–30 °C，"
      "在溫度分層與標準化中只占極少權重。")
    young = av[av["age"] < 15]
    p(f"ASHRAE 年齡 < 15 歲的 {len(young)} 筆，依建築類型：{young['building_type'].value_counts().to_dict()}；"
      f"依 `has_age`：{young['has_age'].value_counts().to_dict()}。"
      "辦公室出現 15 歲以下受訪者不合理，而 metadata 標示年齡為實際歲數，原因不明（疑似輸入錯誤）；"
      "年齡不進主分析，不影響結論。")


def section_overlap(a, c):
    h("5. 兩庫重複收錄")
    ac = a[a["valid"] & (a["country"] == "china")]
    cv = c[c["valid"]]
    p(f"ASHRAE 中國樣本 n = {len(ac)}，文獻 {ac['publication'].nunique()} 篇。")
    p("")
    key = lambda df: (df["ta"].round(1).astype(str) + "|" + df["tsv"].round(1).astype(str) + "|"
                      + df["rh"].round(0).astype(str) + "|" + df["clo"].round(2).astype(str))
    ak = key(ac.dropna(subset=["rh", "clo"]))
    ck = set(key(cv.dropna(subset=["ta", "rh", "clo"])))
    p(f"以 (Ta, TSV, RH, clo) 逐筆比對：ASHRAE 中國樣本有 {ak.isin(ck).sum()} / {len(ak)} 筆"
      f"（{ak.isin(ck).mean():.1%}）在 Chinese dataset 出現相同組合（近似指標）。")
    p("")
    p("城市 × 年份同時出現在兩庫者：")
    ac_cy = ac.assign(city=ac["city"].str.lower()).groupby(["city", "year"]).size().rename("ASHRAE_n")
    cv_cy = cv.assign(city=cv["city_short"].str.lower()).groupby(["city", "year"]).size().rename("Chinese_n")
    tbl(pd.concat([ac_cy, cv_cy], axis=1, join="inner").reset_index(), index=False)
    p("**決定**：ASHRAE 的中國樣本全部排除，中國資料只用 Chinese dataset（見 README「前處理決定」）。")


def section_feasibility(a, c):
    h("6. 研究設計可行性：群聚單位（建築）數量")
    p("樣本與 `02_regional_eda.py` 的 ASHRAE 分析樣本相同（TSV、操作溫度 top、region 皆有值，"
      "排除 QA fail 與中國樣本）。主分析的群聚 Bootstrap 以**研究**為重抽單位"
      "（研究 = publication，缺值時用 contributor），建築層級為敏感度分析；"
      "所以各地區的研究數與建築數決定能不能做正式比較。"
      f"下表的「建築（n ≥ {MIN_N_PER_BUILDING}）」只計每棟至少 {MIN_N_PER_BUILDING} 筆者，"
      "研究數則以全部建築計算，與 02 一致。")
    p("")
    v = a[a["tsv"].notna() & a["top"].notna() & a["region"].notna()
          & (a["quality_assurance"] != "fail") & (a["country"] != "china")]
    v = v.assign(study=v["publication"].fillna(v["contributor"]).astype(str))
    b = v.groupby("building_id").agg(
        n=("tsv", "size"), region=("region", "first"), cooling=("cooling_type", "first"),
        study=("study", "first"))
    b20 = b[b["n"] >= MIN_N_PER_BUILDING]
    p(f"ASHRAE：各地區 × 空調模式的建築數（n ≥ {MIN_N_PER_BUILDING}）")
    tbl(pd.crosstab(b20["region"], b20["cooling"].fillna("unknown"), margins=True))
    p("ASHRAE：各地區的研究數與建築數（研究數為主分析的重抽單位數）")
    tbl(pd.DataFrame({
        "研究": v.groupby("region")["study"].nunique(),
        "建築（全部）": b.groupby("region").size(),
        f"建築（n ≥ {MIN_N_PER_BUILDING}）": b20.groupby("region").size(),
        "研究（有 AC 建築）": v[v["cooling_type"] == "air conditioned"].groupby("region")["study"].nunique(),
    }).fillna(0).astype(int))
    p("→ 歐洲、非洲的冷氣（AC）建築幾乎沒有，所以 AC 內的地區比較只做亞洲、美洲、大洋洲"
      "（見 methodology 4.7）。")
    p("")

    cn = c[c["valid"]]
    keys = ["contributor", "city_short", "year", "season", "building_type", "building_function", "op_mode"]
    g = cn.groupby(keys, dropna=False).size()
    g_fine = cn.assign(month=cn["date"].dt.month).groupby(keys + ["month"], dropna=False).size()
    p("Chinese dataset 沒有建築編號，以「" + " × ".join(keys) + "」定義擬建築：")
    tbl(pd.DataFrame({
        "定義": ["主定義", "加入月份（敏感度分析）"],
        "擬建築數": [len(g), len(g_fine)],
        f"n ≥ {MIN_N_PER_BUILDING}": [int((g >= MIN_N_PER_BUILDING).sum()),
                                     int((g_fine >= MIN_N_PER_BUILDING).sum())],
    }), index=False)


def section_scales(s):
    h("7. Scales Project")
    p(f"n = {len(s)}，調查國家 {s['SurvCountry'].nunique()}，語言版本 {s['SurvLng'].nunique()}")
    tbl(s.groupby("SurvCountry").agg(n=("SurvID", "size"), cities=("SurvCity", "nunique"),
                                     languages=("SurvLng", lambda x: ", ".join(sorted(set(map(str, x))))))
        .sort_values("n", ascending=False))
    pos_cols = [col for col in s.columns if col.startswith("Q4a") and col.endswith("Unadj")]
    p("Q4a 七級字詞位置欄位（0–100 線上的位置）：")
    tbl(numeric_profile(s, pos_cols).drop(columns=["超出合理範圍"]))


def section_iea(iea):
    h("8. IEA 家戶冷氣")
    tbl(iea.groupby(["Metric", "Unit"]).agg(n=("OBS_VALUE", "size"), countries=("Country", "nunique")))
    p("普及率（PENETRATION）只涵蓋 56 國，以開發中國家為主；美、日、韓、中只有存量。"
      "已開發國家的普及率改用 `iea_ac_share_by_country_2018.csv`。")


# ---------------------------------------------------------------- main
def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    REP.mkdir(parents=True, exist_ok=True)

    a, c, s, iea = load_ashrae(), load_chinese(), load_scales(), load_iea()

    h("資料盤點報告（自動產生）", 1)
    p("產生腳本：`scripts/01_data_inventory.py`。本報告只描述資料；篩選與清理規則見 `docs/methodology.md`。")
    section_overview(a, c, s)
    section_ashrae(a)
    section_chinese(c)
    section_quality(a, c)
    section_overlap(a, c)
    section_feasibility(a, c)
    section_scales(s)
    section_iea(iea)

    c.to_csv(OUT / "chinese_clean.csv", index=False)
    stale = OUT / "merged_ashrae_chinese.csv"
    if stale.exists():
        stale.unlink()  # 舊版輸出：未排除重複的合併檔；分析用資料改由 02_regional_eda.py 產生
    p("")
    p("已匯出：`data/processed/chinese_clean.csv`（解碼、統一欄名，未篩選）。")

    (REP / "data_inventory.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"報告：{REP / 'data_inventory.md'}（{len(lines)} 段）")


if __name__ == "__main__":
    main()
