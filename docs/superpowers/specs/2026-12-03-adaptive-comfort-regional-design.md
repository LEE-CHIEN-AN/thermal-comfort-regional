> ⚠ **已過時（2026-12-03）**：這是舊版題目（檢驗 ASHRAE 55 適應性模型）的設計規格，只保留作為紀錄。
> 與老師、助教討論後已改題為「冷氣該開幾度，全世界都一樣嗎？」，現行設計見 [README](../../../README.md) 與 [docs/methodology.md](../../methodology.md)。

# 設計規格：一套標準，適用全世界？

**One Standard for the World? Regional Differences in Adaptive Thermal Comfort Using ASHRAE Global Database II, with External Validation from China**

- 日期：2026-12-03
- 課程：數據分析之計算統計學 期末專題
- 狀態：待組員審閱

---

## 1. 研究動機

1. ASHRAE Standard 55 的適應性舒適模型（自然通風建築）以「室外月均溫（prevailing mean outdoor temperature, t_pma）」預測舒適溫度：
   **t_comf = 0.31 × t_pma + 17.8**（適用 t_pma 10–33.5°C）。全球許多建築以它決定可接受的室內溫度範圍。
2. 該模型源自 ASHRAE RP-884 全球資料庫（de Dear & Brager, 1998），**樣本來源以歐美澳為主**（待查證比例）。若模型在特定地區有系統性偏差，依此設定的室內溫度可能造成不舒適或能源浪費。
3. ASHRAE DB II 擴充了更多國家與年份，讓我們能逐地區檢驗模型；Chinese Thermal Comfort Dataset 則提供一份**未參與標準建立**的獨立資料，可作外部驗證。
4. 在地連結（待查證）：台灣推廣冷氣設定 26–28°C，台灣屬濕潤亞熱帶氣候；全球標準是否適用亞洲濕熱地區，關係到這類建議的合理性。

> 注意：題目在檢視資料盤點結果後才確定，所有檢定屬**探索性分析**，報告限制段需註明。

## 2. 研究問題

| RQ | 問題 | 故事角色 |
|---|---|---|
| RQ1 | 各地區 TSV 分布是否不同？在相同室溫區間下，偏暖感受（TSV ≥ 1）機率是否不同？ | ① 現象 |
| RQ2 | 各地區的中性溫度與溫度敏感度（TSV 對室溫斜率）為何？地區間是否顯著不同？ | ② 量化 |
| RQ3 | 室外氣候能解釋多少地區差異？各地區「中性溫度 vs 室外溫度」的適應斜率／截距是否與 ASHRAE 55（0.31、17.8）一致？ | ③ 解釋（核心） |
| RQ4 | 以 ASHRAE 55 及本研究由 ASHRAE DB II 擬合的模型預測中國資料，誤差是否顯著不為 0？ | ④ 外部驗證 |
| RQ5 | 地區差異有多少可能來自不同語言對 TSV 量表字詞的理解差異？ | ⑤ 反方檢驗 |
| RQ6（選做） | 中性溫度是否有年代趨勢？與冷氣普及率是否相關？ | ⑥ 延伸討論 |

## 3. 資料

| 角色 | 資料集 | 使用範圍 |
|---|---|---|
| 主資料 | ASHRAE DB II v2.1.0 | **排除 country = china**（避免與中國資料重複；盤點已確認長沙 2007、岳陽 2007 等批次重複） |
| 外部驗證 | Chinese Thermal Comfort Dataset | 僅用於 RQ4（及 RQ1 描述對照），**不做五大氣候區比較** |
| 室外氣候 | 兩庫內建 running-mean 室外溫度（ASHRAE `t_mot_isd`、Chinese `t_rm7`）；缺值以 ERA5 / NOAA GSOD 補齊並抽樣交叉驗證 | RQ3、RQ4 |
| 量表解讀 | Scales Project（30 國、21 語言、8,225 人） | RQ5 |
| 延伸 | IEA／各國統計之家戶冷氣普及率（手動整理，OWID 不提供下載） | RQ6 |

### 3.1 前處理決策（預設值，可於審閱時修改）

- **地區分組**：使用 ASHRAE `region` 欄位：Asia、Europe、Americas、Oceania；Africa 僅 2 篇研究，**排除於地區比較，只保留在全體描述**。描述統計另將 Asia 細分東亞／南亞／東南亞。
- **建築運轉模式**：RQ3、RQ4 只用 **naturally ventilated**（ASHRAE 55 適應性模型的適用範圍）；RQ1、RQ2 全部模式皆用，並以 cooling_type 分層或控制。
- **溫度變數**：以操作溫度 top 為主；ASHRAE top 缺值率高（僅 39.6%），缺值時以 (ta + tr)/2 補，tr 也缺時退回 ta，並保留「溫度來源」旗標做敏感度分析。
- **TSV 非整數值**（ASHRAE 6.6%、Chinese 10.7%）：主分析保留原值當連續變數；卡方與比例分析時四捨五入到整數級。
- **研究單位**：分析單位為「建築」（building_id）或「研究」（publication），處理受訪者不獨立的問題（見 4.2）。
- **品質篩選**：排除 ASHRAE `quality_assurance = fail`；TSV ∉ [−3, 3]、top ∉ [10, 40]°C 者剔除。

## 4. 分析設計

### 4.1 各段方法

| 段落 | 方法 | 課程週次 | 主要產出 |
|---|---|---|---|
| ① RQ1 | 描述統計（平均、中位數、SD、各級比例）；卡方獨立性檢定（地區 × TSV 級）；KS 檢定與 MLE 分布配適確認各地區室溫分布與共同範圍；條件機率 P(TSV≥1 \| top 區間, 地區) | W1、W2、W5、W8 | 摘要表、箱型圖、堆疊比例圖、溫度–偏暖機率曲線 |
| ② RQ2 | 0.5°C bin 加權迴歸 TSV = a + b·top；中性溫度 = −a/b；**群聚 Bootstrap（以研究為單位重抽）** 求 a、b、中性溫度 95% CI；多元迴歸含「地區 × top」交互作用檢定斜率差異；Kruskal-Wallis 檢定為無母數補強 | W7、W8、W9 | 各地區迴歸線圖、中性溫度森林圖 |
| ③ RQ3 | **兩階段法**：(1) 每棟 NV 建築各自求中性溫度（Griffiths 法，固定斜率 0.5，避免小樣本斜率不穩）；(2) 建築層級中性溫度對 t_pma 迴歸，分地區比較斜率／截距；對 0.31、17.8 做 t 檢定與 Bootstrap CI；比較「僅 t_pma」與「t_pma + 地區」模型的 R²／F 檢定，量化地區效應被氣候解釋的比例 | W7、W8、W9 | 適應性散布圖（各地區 + ASHRAE 55 線 + 80% 可接受帶） |
| ④ RQ4 | 以 ASHRAE 55 與本研究 ASHRAE 擬合模型預測中國 NV 建築的中性溫度；殘差 t 檢定／Wilcoxon；殘差 Bootstrap CI；RMSE 比較 | W7、W8 | 預測 vs 觀測圖、殘差分布 |
| ⑤ RQ5 | Scales Project：各語言把「slightly warm / warm / hot」等字詞放在 0–100 線上的位置；ANOVA／Kruskal-Wallis 比較語言間差異；檢驗等距假設 | W8 | 各語言量表位置圖 |
| ⑥ RQ6 | Mann-Kendall 趨勢檢定（建築中性溫度 vs 調查年份）；國家層級中性溫度與冷氣普及率的相關（Pearson／Spearman） | W6、W10 | 趨勢圖、散布圖 |
| ML 補充 | Random Forest 預測 TSV，與 PMV、適應性模型比較 MAE；僅一頁 | — | 比較表 |

### 4.2 相依性與檢定原則

- 受訪者在同一研究內不獨立：凡涉及「地區差異顯著性」的推論，以**研究層級群聚 Bootstrap**（B = 2,000）為主，個體層級 Welch t / ANOVA 結果只作參考並說明其高估顯著性的風險。
- α = 0.05；多重比較（地區兩兩）使用 Holm 校正。
- 報告效應量（平均差、°C 差），不只 p 值。

### 4.3 預期可能結果與解讀（預先寫下以防事後合理化）

- 若控制 t_pma 後地區效應不顯著 → 結論：地區差異主要反映氣候暴露，全球模型可通用。
- 若仍顯著 → 結論：存在氣候以外的地域因素（習慣、衣著、建築），並以 RQ5 排除「語言量表」解釋的程度。
- 若中國殘差顯著 ≠ 0 → 全球模型對中國有系統偏差，討論方向與幅度。

## 5. 程式結構

```
Final_project/
├── data/raw/            # 原始資料（不修改）
├── data/processed/      # 程式產生
├── scripts/
│   ├── 01_data_inventory.py     # 已完成
│   ├── 02_clean_merge.py        # 篩選、溫度變數、地區分組、NV 旗標
│   ├── 03_outdoor_climate.py    # t_pma 檢核與 ERA5/GSOD 補值
│   ├── 10_rq1_descriptive.py
│   ├── 20_rq2_neutral_temp.py
│   ├── 30_rq3_adaptive.py
│   ├── 40_rq4_validation.py
│   ├── 50_rq5_scales.py
│   ├── 60_rq6_trend.py
│   └── lib/stats_utils.py       # bin 迴歸、Griffiths、群聚 bootstrap 等共用函式
├── figures/
└── reports/
```

每支分析腳本只讀 `data/processed/`，輸出圖到 `figures/`、表到 `reports/tables/`，可獨立重跑。共用統計函式寫小型單元測試（用已知答案的模擬資料驗證 bin 迴歸、Griffiths、bootstrap）。

## 6. 研究限制（預定）

- 地區以調查地點定義，不代表國籍或人種；不推論生理適應或因果。
- 各地區研究數有限（大洋洲 6 篇、非洲 2 篇），推論以研究層級為準。
- ASHRAE 室外溫度來自最近氣象站，距離不一。
- 探索性分析，結果需以新資料確認。

## 7. 未決事項

- 報告形式（書面報告／簡報／兩者）與截止日期。
- 是否需要台灣資料作在地補充（目前無公開大型台灣熱舒適資料庫，僅 Scales Project 有 154 位台灣受訪者）。
- 動機段待查證：RP-884 地區組成比例、台灣冷氣溫度建議出處。
