# 不同地區的人，覺得舒適的室內溫度一樣嗎？

### 以 ASHRAE 全球熱舒適資料庫檢驗國際舒適溫度標準（ASHRAE 55 適應性模型）的地域差異，並以中國實測資料做外部驗證

**Is Comfortable Indoor Temperature the Same Everywhere? Testing the Regional Validity of the ASHRAE 55 Adaptive Comfort Model with the ASHRAE Global Thermal Comfort Database II and External Validation from China**

數據分析之計算統計學 期末專題

---

## 這個專題在問什麼

建築界常用 **ASHRAE Standard 55 的適應性舒適模型**來決定自然通風建築的舒適室溫：

> **t_comf = 0.31 × t_pma + 17.8**
> t_pma：室外盛行平均溫度（prevailing mean outdoor temperature，取 7–30 日平均），適用範圍 10–33.5°C。
> 本研究兩庫都用 7 日 running mean（ASHRAE `t_mot_isd`、Chinese `t_rm7`），在標準允許範圍內。

這條公式由 RP-884 全球實測資料建立，原始資料以歐美澳為主（待查證）。RP-884 本身也收錄在 ASHRAE DB II 中，所以檢驗時要把它和 DB II 新增的資料分開（見前處理決定）。我們想知道：

> **這條「全球公式」在不同地區準不準？如果不準，是因為氣候不同，還是有氣候以外的地域因素？**

我們用 ASHRAE Global Thermal Comfort Database II 逐地區檢驗這個模型，再用未參與標準建立的 Chinese Thermal Comfort Dataset 做外部驗證，最後用 Scales Project 檢查「語言對量表的理解不同」這個反方解釋。

### 研究動機

1. 室內溫度設定同時影響舒適與能源。如果全球標準在某些地區有系統性偏差，冷氣可能被設得過冷或過熱。
2. ASHRAE DB II 收錄了比原始標準更多的國家與年份，讓我們能逐地區檢驗。
3. 台灣推廣冷氣設定在 26–28°C（出處待查證），台灣也屬濕潤亞熱帶。全球標準對亞洲濕熱地區準不準，關係到這類建議的合理性。

## 研究問題與故事線

| 段落 | 研究問題 | 主要方法 |
|---|---|---|
| ① 現象 | **RQ1** 各地區的熱感受（TSV）分布是否不同？相同室溫下，感覺偏暖（TSV ≥ 1）的機率是否不同？ | 描述統計、卡方獨立性檢定、兩比例 z 檢定、KS 檢定、Levene、條件機率與全機率標準化 |
| ② 量化 | **RQ2** 各地區的中性溫度與溫度敏感度為何？是否顯著不同？ | 簡單與多元迴歸（交互作用偏 F 檢定）、群聚 Bootstrap CI、Welch ANOVA 加 Games-Howell、Kruskal-Wallis |
| ③ 解釋 | **RQ3** 室外氣候能解釋多少地區差異？各地區的適應斜率、截距是否與 ASHRAE 55（0.31、17.8）一致？ | 兩階段迴歸（Griffiths 法 → 建築層級迴歸）、巢狀模型偏 F 檢定、t 檢定、Bootstrap、Copula、變異圖與 Kriging |
| ④ 驗證 | **RQ4** 用 ASHRAE 55 和我們從 ASHRAE DB II 擬合的模型預測中國資料，誤差是否顯著不為 0？ | 預測區間、覆蓋率二項檢定、殘差 t 檢定、KS 雙樣本、Bootstrap CI、RMSE |
| ⑤ 反方 | **RQ5** 地區差異有多少可能只是不同語言對 TSV 量表字詞的理解不同？ | 等距性單樣本 t、Welch t、Mann-Whitney U、KS、Levene、Bootstrap |
| ⑥ 延伸（選做） | **RQ6** 中性溫度有年代趨勢嗎？與冷氣普及率相關嗎？ | Mann-Kendall 趨勢檢定、Pearson／Spearman 加 Fisher z CI |

機器學習只放一小段補充：用 Random Forest 預測 TSV，與 PMV、適應性模型比較準確度。

完整的研究假設、公式、方法選擇理由與流程圖見 **[docs/methodology.md](docs/methodology.md)**（26 類統計方法：本課程 20 類、先修工程統計 6 類）。

### 預先寫下的結果解讀

這是為了避免看到結果之後才合理化。

- 控制室外溫度後地區效應**不顯著**：地區差異主要反映氣候，全球模型可以通用。
- 控制後**仍顯著**：存在氣候以外的地域因素，再用 RQ5 檢查語言量表能解釋多少。
- 中國資料殘差**顯著不為 0**：全球模型對中國有系統偏差，討論偏差的方向與幅度。
- 語言造成的偏差**不小於**地區殘差：地區差異可能是量表翻譯造成的假象。
- 「顯著」都要再對照實務門檻（例如中性溫度差 1°C）：CI 不含 0 但落在門檻內，視為實務上可忽略。

完整的解讀規範見 [docs/methodology.md](docs/methodology.md) 第 7 節。

## 資料

### 為什麼需要多個資料來源

單靠一個資料庫只能說「各地區的熱感受不同」，說不出**為什麼**不同。每個可能的解釋都需要另一份資料來檢驗：

```mermaid
flowchart LR
    A["ASHRAE DB II<br/>各地區感覺不同嗎？差多少？"] --> B{"為什麼不同？"}
    B -- "是氣候造成的？" --> C["室外氣象資料<br/>ASHRAE 內建＋ERA5"]
    B -- "公式在別處還準嗎？" --> D["Chinese Dataset<br/>未參與建模的獨立資料"]
    B -- "只是翻譯問題？" --> E["Scales Project<br/>各語言對量表的理解"]
    B -- "和冷氣習慣有關？" --> F["IEA<br/>家戶冷氣普及率"]
```

### 各資料集說明

#### 1. ASHRAE Global Thermal Comfort Database II（主資料）

| 項目 | 內容 |
|---|---|
| 是什麼 | 全球建築實測熱舒適資料庫，每一列是一位受訪者在某個時刻的熱感受投票，同時記錄當下的室內溫濕度、風速、衣著、代謝率 |
| 規模 | v2.1.0，109,033 筆，29 國、103 個城市，1982–2021 年 |
| 為什麼需要 | 這是全世界涵蓋最廣的熱舒適實測資料，也是唯一能逐地區檢驗 ASHRAE 55 的資料。標準所用的 RP-884 資料也收錄在其中 |
| 用在 | RQ1–RQ3（現象、量化、解釋），RQ6 的年代趨勢 |
| 怎麼用 | 排除中國樣本（與 Chinese dataset 重複收錄）；RQ3 只用自然通風建築；RP-884 的部分只用來驗證計算流程 |
| 來源與授權 | [GitHub](https://github.com/CenterForTheBuiltEnvironment/ashrae-db-II)／[Dryad](https://doi.org/10.6078/D1F671)，CC0 |

#### 2. Chinese Thermal Comfort Dataset（外部驗證）

| 項目 | 內容 |
|---|---|
| 是什麼 | 中國七所大學依統一格式整理的建築實測熱舒適資料，欄位與 ASHRAE 相近，也有室外 7 日 running mean |
| 規模 | 41,977 筆，48 個城市、五大氣候區，2001–2021 年 |
| 為什麼需要 | 檢驗一個模型，最有說服力的方式是拿**沒參與建模的資料**去測。ASHRAE 55 的建模資料中中國樣本極少，這份資料正好是獨立的檢驗對象。如果只用 ASHRAE 自己的資料，無法排除「模型只是剛好配合建模資料」的可能 |
| 用在 | RQ4（外部驗證），RQ1 對照 |
| 怎麼用 | 只用自然通風建築；沒有建築編號，以虛擬建築分析（82 棟）；不比較中國內部的氣候區 |
| 來源與授權 | [OSF](https://doi.org/10.17605/OSF.IO/D465N)，[論文](https://doi.org/10.1038/s41597-023-02568-3)（Yang et al., 2023, *Scientific Data*）；OSF 未標示授權，repo 須維持 private |

#### 3. 室外氣象資料（解釋氣候效應）

| 項目 | 內容 |
|---|---|
| 是什麼 | 室外 7 日 running mean 溫度：ASHRAE 的 `t_mot_isd`（取自最近的 ISD 氣象站）、Chinese 的 `t_rm7`；缺值用 ERA5 再分析資料補算 |
| 為什麼需要 | 適應性模型的自變數就是室外溫度。沒有它，就無法區分「地區差異」和「氣候差異」，RQ3 的核心問題也就無從回答 |
| 為什麼要補 ERA5 | 原始欄位缺很多：ASHRAE 有效樣本中 42% 沒有室外溫度。不補的話，美洲的自然通風建築只剩 4 棟可用，中國剩 47 棟 |
| 用在 | RQ3、RQ4 |
| 來源 | ERA5：[Copernicus Climate Data Store](https://cds.climate.copernicus.eu/)（課程 W12–W13 教過下載與 NetCDF 處理）；尚未下載，由 `03_outdoor_climate.py` 處理 |

#### 4. The Scales Project（反方檢驗）

| 項目 | 內容 |
|---|---|
| 是什麼 | 跨國量表調查：請受訪者把熱感受量表的七個字詞（cold…hot）放在一條 0–100 的連續線上，看他們心中這些字詞的位置 |
| 規模 | 8,225 人，30 國、57 個城市，21 種語言版本；包含中文、日文、韓文，也有 154 位台灣受訪者 |
| 為什麼需要 | 熱舒適問卷在各國是用不同語言作答的。如果某種語言的「slightly warm」比英文的意思更熱，那個地區的 TSV 就會系統性偏低，看起來像「比較耐熱」，其實只是翻譯差異。這是對本研究結論最直接的反方說法，需要資料來排除 |
| 用在 | RQ5 |
| 來源與授權 | [OSF](https://doi.org/10.17605/OSF.IO/9P2GQ)，[論文](https://doi.org/10.1038/s41597-019-0272-6)（Schweiker et al., 2019, *Scientific Data*），CC0 |

#### 5. IEA 家戶冷氣普及率（延伸討論）

| 項目 | 內容 |
|---|---|
| 是什麼 | 三份 IEA 資料：①2018 年 10 國家戶冷氣普及率；②三個區域依所得五分位的冷氣普及率；③Household Appliances Database（120 國、2000–2024 年） |
| 為什麼需要 | 控制氣候之後如果還有地區差異，「生活習慣」是最可能的解釋之一，而冷氣普及率是可以量化的習慣指標。長期待在冷氣房的人，是否對熱比較敏感？ |
| 限制 | 資料庫的普及率只涵蓋 56 國，以開發中國家為主，美、日、韓、中要改用 ① 的數值；兩個來源對印度的數值相差約 5 倍（5% vs 23.7%），分析時做敏感度分析 |
| 用在 | RQ6（選做） |
| 來源與授權 | ①② 為 IEA 圖表，CC BY 4.0；③ 適用 IEA 非 CC 條款，可能限制再散布，repo 須維持 private |

### 考慮過但沒有採用的資料

| 資料 | 不採用的原因 |
|---|---|
| Our World in Data 冷氣普及率 | 原始資料是 IEA 的，OWID 標示不可再散布，也不提供下載；改用 IEA 原始來源 |
| ASHRAE Global Occupant Behavior Database | 記錄開窗、開冷氣等行為，可以佐證行為適應，但格式分散、整理成本高 |
| 智慧手錶長期熱舒適資料（Cozie） | 以新加坡為主，對地區比較幫助有限 |
| ggACene 全球冷氣網格資料 | 約 20 GB，而且是模型推估值，不是調查值 |

盤點結果見 [reports/data_inventory.md](reports/data_inventory.md)，各檔案的讀檔注意事項與授權見 [data/README.md](data/README.md)。

### 前處理決定

| 項目 | 決定 | 理由 |
|---|---|---|
| 地區分組 | ASHRAE `region`：Asia、Europe、Americas、Oceania；Africa 只有 2 篇研究，不參與地區比較 | 確保每組有足夠的研究數 |
| RQ3 地區比較 | 以 **Asia 對 Europe** 為主（自然通風建築各 57、53 棟，各 14 篇研究）；Americas（5 篇）和 Oceania（2 篇）只報告估計值與 CI | 研究數太少，無法做正式的群聚推論 |
| 避免循環論證 | `database = 1`（RP-884，ASHRAE 55 的建模資料）只用來驗證計算流程；DB II 新增的資料（108 棟、27 篇）才用來檢驗標準 | 用建模資料檢驗自己的模型，結果必然有利 |
| 中國虛擬建築 | 以「貢獻單位 × 城市 × 年份 × 季節 × 建築類型 × 用途 × 運轉模式」定義，每棟 ≥ 20 筆，共 82 棟 | Chinese dataset 沒有建築編號，而且 `code` 不是唯一鍵 |
| 建築模式 | RQ3、RQ4 只用 naturally ventilated | ASHRAE 55 適應性模型只適用自然通風建築 |
| 溫度變數 | 以操作溫度 top 為主；缺值時用 (ta+tr)/2，再缺時用 ta，並保留來源旗標 | ASHRAE 的 top 只有 39.6% 有值；Chinese 的 top 完整，有效樣本以 top 判斷 |
| 衣著熱阻 clo | 主分析**不控制**，另做控制 clo 的敏感度分析 | clo 是「適應」的管道（中介變數），控制它會把要研究的效果一起扣掉 |
| 品質篩選 | 排除 ASHRAE `quality_assurance = fail`（798 筆）；異常值只標記，由 02 決定 | 盤點發現的問題見 [reports/data_inventory.md](reports/data_inventory.md) 第 4 節 |
| TSV 非整數 | 迴歸時當連續變數；卡方與比例分析時四捨五入 | 兩庫各有 6.6%、10.7% 非整數值 |
| 相依性 | 地區差異的推論以**研究層級群聚 Bootstrap**（B = 2,000）為準；卡方、z、F 檢定的 p 值只作參考 | 同一研究的受訪者不獨立，個體層級的 p 值會嚴重偏小 |
| 檢定方法 | 事先指定 Welch t／Welch ANOVA，不依前提檢定的 p 值臨時切換 | 依 p 值切換會讓最終 p 值失真 |
| 多重比較 | Welch ANOVA 後用 Games-Howell，其他兩兩比較用 Holm；α = 0.05 | |
| 實務顯著 | 結論以效應量和 CI 對照門檻（中性溫度差 1°C 等），不以 p 值為主 | 樣本近十萬筆，幾乎任何差異都會顯著 |

## 快速開始

```bash
# 1. 安裝套件（Python 3.10+）
pip install -r requirements.txt

# 2. 原始資料已在 repo 的 data/raw/；若要重新下載最新版：
#    python scripts/00_download_data.py --force

# 3. 資料盤點：產生 reports/data_inventory.md（結構、品質問題、可行性）
#    和 data/processed/chinese_clean.csv（解碼、統一欄名，未篩選）
python scripts/01_data_inventory.py
```

所有指令都在 `Final_project/` 根目錄執行。

## 專案結構

```
Final_project/
├── README.md
├── requirements.txt
├── data/
│   ├── README.md             # 資料來源、讀檔注意事項
│   ├── raw/                  # 原始資料（約 24 MB，請勿手動修改）
│   ├── raw/iea/              # IEA 冷氣普及率（手動下載）
│   └── processed/            # 由腳本產生，請勿手動修改
├── scripts/
│   ├── 00_download_data.py   # ✅ 下載原始資料
│   ├── 01_data_inventory.py  # ✅ 資料盤點與品質檢查（只描述，不篩選）
│   ├── 02_clean_merge.py     # ⬜ 篩選、去重、編碼統一、溫度變數、虛擬建築、NV 旗標
│   ├── 03_outdoor_climate.py # ⬜ ERA5 補 7 日 running mean，並與氣象站值交叉驗證
│   ├── 10_rq1_descriptive.py # ⬜
│   ├── 20_rq2_neutral_temp.py
│   ├── 30_rq3_adaptive.py
│   ├── 40_rq4_validation.py
│   ├── 50_rq5_scales.py
│   ├── 60_rq6_trend.py
│   └── lib/stats_utils.py    # ⬜ 共用統計函式（bin 迴歸、Griffiths、群聚 bootstrap）
├── figures/                  # 圖
├── reports/                  # 盤點報告、表格、期末報告
├── docs/methodology.md        # 統計方法規劃（假設、公式、流程圖）
└── docs/superpowers/specs/   # 設計規格
```

撰寫原則：每支分析腳本只讀 `data/processed/`，圖輸出到 `figures/`、表輸出到 `reports/tables/`，每支都可以單獨重跑。

## 進度

- [x] 確定主題與研究問題
- [x] 下載資料、完成盤點與品質檢查
- [x] 統計方法規劃（[docs/methodology.md](docs/methodology.md)）
- [ ] 02 資料清理與合併
- [ ] 03 室外溫度檢核
- [ ] RQ1–RQ5 分析
- [ ] RQ6 延伸（選做）
- [ ] 期末報告／簡報

### 待查證

- RP-884 原始建模資料的地區組成比例
- 台灣冷氣溫度建議（26–28°C）的官方出處
- 報告形式與截止日期

## 協作方式

- 每項工作開一個 branch（例如 `rq2-neutral-temp`），完成後發 Pull Request，至少一位組員看過再合併。
- 資料檔已放進 repo：**不要手動修改** `data/raw/`；`data/processed/` 只能由腳本重新產生，改了腳本就重跑並一起 commit。
- 單一檔案請保持在 50 MB 以下（GitHub 上限 100 MB）。
- 新增套件時記得更新 `requirements.txt`。

## 研究限制

- 地區以調查地點定義，不代表國籍或人種；不推論生理適應或因果關係。
- 部分地區研究數少：自然通風建築中，大洋洲只有 2 篇研究（且全部來自 RP-884）、美洲 5 篇，無法做正式的地區檢定。
- Chinese dataset 沒有建築編號，虛擬建築可能把不同建築合併；另有 407 筆日期為 1 月 1 日，疑似佔位值。
- ASHRAE 的室外溫度取自最近的氣象站，距離不一。
- 主題是在看過資料盤點後才確定的，所有檢定屬探索性分析。

## 參考資料

- Földváry Ličina, V. et al. (2018). Development of the ASHRAE Global Thermal Comfort Database II. *Building and Environment*, 142, 502–512.
- Yang, L. et al. (2023). The Chinese thermal comfort dataset. *Scientific Data*, 10. https://doi.org/10.1038/s41597-023-02568-3
- Schweiker, M. et al. (2019). The Scales Project, a cross-national dataset on the interpretation of thermal perception scales. *Scientific Data*, 6. https://doi.org/10.1038/s41597-019-0272-6
- de Dear, R. & Brager, G. (1998). Developing an adaptive model of thermal comfort and preference. *ASHRAE Transactions*, 104(1).
- ANSI/ASHRAE Standard 55 — Thermal Environmental Conditions for Human Occupancy.
- Griffiths, I. (1990). Thermal comfort studies in buildings with passive solar features. Report to the Commission of the European Communities.
- Falchetta, G., De Cian, E., Pavanello, F., & Sue Wing, I. (2024). Inequalities in global residential cooling energy use to 2050. *Nature Communications*. https://doi.org/10.1038/s41467-024-52028-8
- IEA (2018). Percentage of households equipped with AC in selected countries, 2018. Licence: CC BY 4.0.
- IEA. Household Appliances Database.
