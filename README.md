# 冷氣該開幾度，全世界都一樣嗎？

## 本次分析入口

以 ASHRAE DB II v2.1.0 回答 RQ1–RQ4。同一問題用幾種**並列的分組方案**回答：洲別、緯度帶 × 地形、緯度帶、Köppen 氣候主類。各方案的定義、結果、限制與選用原則見 **[分析方案目錄 reports/README.md](reports/README.md)**。

在專案根目錄執行 `uv sync --locked`，並選擇專案 `.venv` 的 Python 作為 Jupyter kernel，再依下表順序執行（05 讀取 06、07 的結果，所以最後執行）。01–04 一次計算所有方案，結果表寫入 `reports/tables/<方案>/`，圖寫入 `reports/figures/<方案>/`。

| 順序 | Notebook | 讀取與產出 |
|---|---|---|
| 00 | [下載、盤點與清理](data/00_clean.ipynb) | 核對 `data/raw/ashrae/`，編定緯度帶、地形與洲別，產出 [分析用 CSV](data/processed/rq_analysis.csv) |
| 中國資料 | [獨立中國資料概述及同溫對照](data/01_china_profile.ipynb) | 讀取 Chinese Thermal Comfort Dataset 的 Class I–III，產出[各室溫區間的分子與分母](data/processed/china_profile.csv)，分開列示 ASHRAE 的中國樣本 |
| 01 | [RQ1 分布](notebooks/01_rq1_distributions.ipynb) | 比較室溫、同溫區間的 TSV，以及建築舒適溫度（Griffiths G = 0.5、0.33、0.25） |
| 02 | [RQ2 偏暖機率](notebooks/02_rq2_warm_probability.ipynb) | 24、26、28 °C 的偏暖比例；22–30 °C 直接標準化；研究層級 CI |
| 03 | [RQ3 調整後的地區差](notebooks/03_rq3_adjusted.ipynb) | 控制季節、建築用途及空調模式，26 °C 的模型標準化差距與研究層級 CI |
| 04 | [RQ4 溫度敏感度](notebooks/04_rq4_sensitivity.ipynb) | 斜率差與 CI；資料足夠時估計中性溫度 |
| 06 | [穩健性](notebooks/06_robustness.ipynb) | 換結果變數（TSV ≥ +2、想更涼）、研究隨機效果模型，與主分析的 Bootstrap 對照 |
| 07 | [課程方法](notebooks/07_course_methods.ipynb) | 建築舒適溫度的 KS、Welch t、MLE 配適與 AIC、簡單迴歸 CI／PI、與緯度及室外溫度的相關 |
| 05（最後） | [產生 Word 報告](notebooks/05_build_report.ipynb) | 只讀結果表與圖，產生 [Word 報告](reports/thermal_comfort_RQ1-RQ4.docx)；方案 A、B、B′ 各寫一章並列，`REPORT_SCHEMES` 決定收錄的方案與順序 |

- **推論規則**（[`scripts/lib/stats_utils.py`](scripts/lib/stats_utils.py)）：以研究為單位、依組分層的 Bootstrap（B = 2,000）；研究數少於 4 篇不報 CI；附逐一剔除研究的範圍，並依實務門檻判讀。
- **樣本**：105,417 筆、70 個研究（RQ3、RQ4 需完整共變數，103,807 筆）。原始操作溫度只有 41,966 筆，其餘以同義欄位補齊：(ta + tr)/2、黑球溫度、空氣溫度，來源記在 `top_source`；只用原始操作溫度的結果列為穩健性檢查。缺地形只在方案 B 排除。ASHRAE 的中國樣本（6,243 筆）與中國獨立資料部分重疊，兩庫不合併，同溫對照時 ASHRAE 一側排除中國。下方早期探索段落提到的「排除中國樣本、41,846 筆」是探索階段的設定。
- **Word 報告**：由 05 產生，不手動編輯。英文 Times New Roman、中文標楷體。

[地點編碼表](data/geography.csv) 保存各調查地點的座標與地形出處。絕對緯度 23.5° 及 66.5° 為分帶界線。地形取自全球地形圖層，描述城市周邊的區域地貌；沙漠屬乾燥環境，可與多種地形重疊。原有五個地名的 4,644 筆觀測已用[建築級查核表](data/geography_buildings.csv)補回。表內列有原研究、定位方法及地形圖徵。Darwin 採市域陸地地形推定。

以下為原研究背景與早期按洲別進行的探索紀錄（`scripts/02_regional_eda.py`，B = 200）；正式結果請使用上方 notebooks 與 [reports/README.md](reports/README.md)。

### 同樣的室溫，不同地區的人覺得熱的機率差多少？

**Should Air Conditioners Be Set the Same Everywhere? How Likely People in Different Regions Feel Warm at the Same Indoor Temperature**

數據分析之計算統計學 期末專題

> 2026-12-03 與老師、助教討論後改版。舊版題目（檢驗 ASHRAE 55 適應性模型）範圍太廣，因素太多；
> 新版聚焦在**四個因子**，並把資料、分布與結論的意義說清楚。舊版內容保留在 git 歷史中。

---

## 為什麼要問這個問題

### 真實需求：大家天天在為冷氣溫度爭執

- 辦公室、教室裡，常常有人喊熱、有人喊冷，冷氣溫度很難喬。
- 政府也在管：
  - 經濟部能源署要求營業場所冷氣不低於 26 °C，並建議冷氣設定 26–28 °C；理由是**每調高 1 °C 約省 6% 冷氣用電**。
  - **2026 年 3 月起，孟加拉、柬埔寨、馬來西亞、菲律賓、新加坡、斯里蘭卡相繼規定辦公室冷氣的最低溫度，各國訂在 24–26 °C 不等**（IEA, 2026）。各國訂的數字不同；我們沒有找到這些數字是依「當地使用者在幾度會覺得熱」的證據訂定的。
- 但「26 °C 夠不夠涼」要看人怎麼感覺。設定溫度通常參考國際舒適標準（ASHRAE 55、ISO 7730），而這些標準對全世界用的是**同一套公式**，公式裡沒有「地區」這個參數。
  - IEA (2026) 指出，冷氣設 26 °C 加電扇，舒適度可以和單開冷氣 24 °C 相同，用電約少 25%。IEA (2025) 也提到一項新加坡研究，受訪者在較高設定溫度加電扇時覺得一樣或更舒適（原研究尚未查證）。這提示亞洲使用者可能不需要那麼冷。
- 這件事會越來越重要，而且主要發生在亞洲：
  - IEA (2026) 指出，全球冷房用電自 2015 年成長 50%，達約 2,900 TWh，比整個歐盟的總用電還多。冷房約占年用電 10%，卻占尖峰用電 30%。報告該節的標題就是「冷氣銷量創新高，主要由**亞洲**普及率上升帶動」。
  - IEA (2025)：預計到 2050 年的冷房用電需求，超過 80% 會發生在新興與開發中經濟體；東南亞冷氣存量 2020–2040 年將增加 9 倍；印尼擁有冷氣的人口比例將從 2023 年的 14% 增加到 2050 年的 85%。
  - IEA《The Future of Cooling》(2018) 長期推估：**印度、中國、印尼三個亞洲國家，就占全球冷房用電成長的一半**（p. 11）。
  - 獨立的同儕審查研究也一致：Falchetta et al. (2024, *Nature Communications*) 推估全球有冷氣的家戶比例將從 27% 增加到 41%，**東南亞增加約 9,600 萬戶，是文中列出的地區裡最多的**。

### 研究缺口：「同樣溫度＝同樣感受」這個前提沒被好好檢查

國際標準的公式沒有地區參數，等於隱含一個前提：**只要室溫、濕度、衣著等條件相同，任何地方的人感覺都一樣。** 既有研究對這個前提有三個不足：

1. **一次只看一個因子**：比較地區時沒有同時控制季節、建築類型、冷氣或自然通風，看到的差異可能只是「樣本組成不同」。
2. **結果難以應用**：多半報告「中性溫度差幾度」，很少直接回答政策需要的問題：「設在 24 °C 或 26 °C 時，有多少比例的人會覺得熱？各地區一樣嗎？」
3. **沒排除翻譯問題**：熱感受問卷在各國用不同語言作答，「有點熱」在不同語言裡意思可能不同，差異也許只是翻譯造成的。

這三個缺口造成一個實際後果：亞洲各國政府訂的冷氣下限從 24 °C 到 26 °C 都有，但我們沒有找到一致的依據，說明「當地使用者在這些溫度下有多少人會覺得熱」。

### 我們要做的事

用三套公開的實測資料（全球、中國、跨國問卷，共約 9 萬筆），回答：

> **在同樣的室溫、季節、建築與冷氣使用條件下，不同地區的人覺得熱的機率差多少？差異換算成冷氣設定溫度是幾度？**

### 初步發現（探索性分析）

> 把人放進**同樣 24–27 °C** 的房間，歐洲受訪者有 **54%** 覺得偏暖，亞洲只有 **20%**，中國的獨立資料是 **23%**。
> 控制季節、建築、冷氣使用之後，歐洲仍比亞洲高約 **28 個百分點**（以研究為單位的 95% CI 7.6–50.5；拿掉任何一篇研究後仍有 18–44 個百分點）。
> 但非洲以外各地區只有 6–9 篇研究（非洲 1 篇），區間很寬；只用自然通風建築比較時差 21 個百分點，95% CI [−2.7, 45.0] 包含 0。方向一致，幅度還不確定。
> 如果這個差異是真的，全世界用同一個冷氣設定溫度就不合理：亞洲的冷氣可能開得太冷，浪費電。

對照政策常用的溫度區間（ASHRAE 資料，尚未控制其他因子）：

| 室溫 | 亞洲覺得偏暖 | 歐洲覺得偏暖 |
|---|---:|---:|
| 24–26 °C | 16% | 55% |
| 26–28 °C | 28% | 60% |

在台灣建議的 26–28 °C，亞洲受訪者 28% 覺得偏暖，歐洲則有 60%。

（數字來自 [reports/regional_eda.md](reports/regional_eda.md) 第 2.3 節，正式推論待完成。）

## 研究方向與聚焦的因子

**研究方向**：在相近室內溫度與建築條件下，不同地區的受訪者是否有不同的冷熱感受。

老師建議「題目不要太籠統，專注在幾個因子」，所以只看下面四個因子，其他變數（濕度、風速、衣著、代謝率）只作為敏感度分析的控制：

| 角色 | 因子 | 為什麼選它 |
|---|---|---|
| **主角** | 地區（亞洲、歐洲、美洲、大洋洲、非洲；中國為對照） | 研究問題本身 |
| **比較基準** | 室內操作溫度 top（°C） | 熱感受最主要的決定因素；探索分析中解釋力最高（ΔR² = 0.117） |
| **調節因子** | 空調模式（冷氣 AC／自然通風 NV／混合 MM） | 文獻指出 NV 使用者對溫度的敏感度約只有 AC 的一半，可能改變地區差異；各地區組成差很多（歐洲幾乎全是 NV） |
| 控制 | 季節（熱季／冷季／過渡季） | 同一個人夏天和冬天對同一溫度的感受不同；各地區的季節組成不同 |
| 控制 | 建築類型（辦公室／教室／住宅） | 各地區的建築類型組成很不平均，不控制會混淆 |

探索分析中，各因子的重要性排序（drop-one ΔR²）：**室溫 0.117 > 地區 0.027** > 風速 0.011 > 代謝率、空調模式、建築類型（約 0.003）> 濕度、衣著、季節。地區是除了室溫以外最重要的因子，支持本題的聚焦方式。

空調模式、季節、建築類型的 ΔR² 很小，選它們不是因為排序，而是因為它們在各地區的組成差很多，不控制的話地區差異可能只是樣本組成不同（混淆）。風速排第三但不列為主要因子：缺值多，而且開電扇是覺得熱時的調適行為，控制它會扣掉一部分地區差異；只放在敏感度分析。

## 研究目的與研究問題

| # | 研究目的（老師討論的版本） | 研究問題 | 主要方法 |
|---|---|---|---|
| RQ1 | 比較各地區的熱感受分布 | 室溫、TSV、建築「舒適溫度」三種分布在各地區有何不同？分布在不同季節、空調模式、年代下怎麼移動？ | 描述統計、直方圖／ECDF、卡方同質性檢定、KS 檢定、Levene、Welch ANOVA、Mann-Whitney、Mann-Kendall |
| RQ2 | 比較相近室溫下，覺得偏暖的機率 | 在同一溫度區間內，P(TSV ≥ +1) 是否因地區而不同？把各地區「搬到同一個室溫分布」後差多少？ | 條件機率、全機率定理標準化、群聚 Bootstrap CI；兩比例 z 檢定、Cochran-Mantel-Haenszel 檢定（個體層級，描述用） |
| RQ3 | 控制季節、建築用途與空調模式後，地區差異是否仍存在 | 地區效應在多元模型中是否仍顯著、是否超過實務門檻？在 AC 與 NV 建築中是否一樣？ | 多元線性迴歸、邏輯斯迴歸（MLE）、巢狀模型偏 F／概似比檢定、分層分析、交互作用 |
| RQ4 | 比較溫度敏感度；資料支持時，估計熱中性溫度 | 各地區 TSV 對室溫的斜率是否不同？差異是「整體平移」還是「斜率不同」？中性溫度差幾度？ | 地區 × 溫度交互作用、分組迴歸、斜率差 Bootstrap CI、中性溫度 −a/b、Griffiths 法 |
| RQ5 | 找出主要影響感受的變因 | 地區、空調模式、季節、建築類型各解釋多少熱感受變異？排序穩定嗎？ | 偏 R²／drop-one ΔR²、標準化係數、Bootstrap 排序穩定度 |
| RQ6 | 結論可信嗎？（穩健性） | 換一套資料、換一種解釋、換一個年代，結論還成立嗎？ | 中國資料與 Scales 資料重跑同一流程、外部預測（研究層級 Bootstrap 預測區間）、量表語意比較、逐研究剔除、年代比較、Mann-Kendall |

完整的研究假設、公式、方法選擇的理由與替代方法、流程圖見 **[docs/methodology.md](docs/methodology.md)**；文獻整理見 **[docs/literature_review.md](docs/literature_review.md)**。

### 故事線

```mermaid
flowchart LR
    A["① 現象<br/>同樣室溫<br/>偏暖比例差很多<br/>(RQ1, RQ2)"] --> B["② 是混淆嗎？<br/>控制季節、建築、空調<br/>差異還在嗎？(RQ3)"]
    B --> C["③ 怎麼不同？<br/>整體平移 or 敏感度不同<br/>差幾 °C？(RQ4)"]
    C --> D["④ 有多重要？<br/>和其他因子比<br/>(RQ5)"]
    D --> E["⑤ 可信嗎？<br/>中國、Scales、語意、年代<br/>(RQ6)"]
    E --> F["⑥ 意義<br/>冷氣設定溫度<br/>與節能"]
```

### 預先寫下的結果解讀

為了避免看到結果才合理化，先寫好：

- **控制後地區差異消失**：原本的差異是季節、建築、空調組成不同造成的（混淆），「同一套舒適溫度」可以通用。這也是有價值的結論。
- **控制後仍存在且超過實務門檻**（95% CI 下界超過門檻：偏暖機率差 5 個百分點，或等效溫度差 1 °C；判讀規則見 methodology 4.4）：同樣的溫度確實「感覺不同」，再看是平移還是斜率不同。
- **只出現在 TSV，但沒出現在熱偏好（想要更暖／更涼）**：比較像量表字詞的理解不同（測量問題），不是真的感覺不同。
- **三套資料方向一致**：地區差異不是單一資料庫的偶然；方向不一致時，如實報告並討論原因。
- 統計顯著不等於重要：樣本數萬筆，幾乎任何差異都會顯著，結論以效應量與 CI 對照門檻判斷。

### 結果的意義與貢獻

1. **方法上**：既有文獻（Wang et al. 2020；Parkinson et al. 2020）多半一次只看一個因子，或把 TSV 當連續變數反推中性溫度。本專題把地區、室溫、空調模式、季節、建築類型放在同一個模型裡，用**機率**（偏暖比例）表達結果，並以依地區分層、以研究為單位的群聚 Bootstrap 處理同一研究受訪者不獨立的問題。
2. **證據上**：用三套獨立蒐集的資料（ASHRAE、中國、Scales 跨國調查）檢查同一個結論，並正式檢驗「量表語意不同」這個反方解釋。
3. **應用上**：
   - 直接估計「冷氣設在 24 °C、26 °C、28 °C 時，各地區有多少比例的人會覺得熱」，給亞洲各國的冷氣下限（24–26 °C）與台灣的建議（26–28 °C）提供實證參考。
   - 把地區差異換算成「等效溫度差（°C）」，再換算節能幅度。可對照的數字有三個：
     - 能源署：每調高 1 °C 約省 6% 冷氣用電。
     - IEA (2026)：26 °C 加電扇與 24 °C 一樣舒適，用電約少 25%；IEA (2025)：新加坡隔熱良好建築 24 → 26 °C 約省 30%（工程估算）。
     - Hoyt et al. (2015)：22.2 → 25 °C 冷氣耗能約減少 29%。
   - Scales 資料中有 152 位有室溫紀錄的台灣受訪者，可以直接對照。

## 資料

### 為什麼要用三套資料

```mermaid
flowchart LR
    A["ASHRAE DB II（主）<br/>五大洲、40 年<br/>地區差異有多大？"] --> B{"這個差異可信嗎？"}
    B -- "換一群人、同樣方法？" --> C["Chinese Dataset<br/>中國 2001–2021<br/>獨立蒐集"]
    B -- "換一個年代、同一份問卷？" --> D["Scales Project<br/>25 國有室溫、2017–2018<br/>含台灣"]
    B -- "只是翻譯不同？" --> E["Scales 語意題<br/>各語言把 'slightly warm'<br/>放在量尺哪裡"]
```

### 資料量與類型

| 資料集 | 角色 | 分析用紀錄數 | 建築／調查單位 | 研究來源 | 國家 | 年份 |
|---|---|---:|---:|---:|---:|---|
| ASHRAE Global Thermal Comfort Database II v2.1 | 主資料 | 41,846 | 565 棟建築 | 31 個研究／貢獻者 | 16 | 1982–2021 |
| Chinese Thermal Comfort Dataset | 對照（同方法分析） | 41,977 | 343 棟擬建築 | 7 個貢獻單位 | 1（48 城市） | 2001–2021 |
| Scales Project | 第三方驗證、量表語意 | 5,003（有室溫者；問卷共 8,225） | 134 個調查場次 | 38 城市 | 25 | 2017–2018 |

（數字來自 [reports/regional_eda.md](reports/regional_eda.md) 第 1 節。）

**ASHRAE 篩選流程**：原始 109,033 筆 → 排除品質檢核失敗 → 排除中國樣本（與 Chinese dataset 重複收錄）→ 保留熱感受投票與操作溫度皆有值者，剩 **41,846 筆**。操作溫度缺值多，是篩掉最多筆的原因。

**ASHRAE 各地區的組成**（紀錄數）：

| 地區 | 冷氣 AC | 混合 MM | 自然通風 NV | 熱季 | 冷季 | 主要國家 |
|---|---:|---:|---:|---:|---:|---|
| 亞洲 | 3,086 | 1,157 | 7,459 | 7,523 | 4,539 | 巴基斯坦、印度、泰國、馬來西亞、伊朗、印尼、新加坡、日本 |
| 歐洲 | 116 | 121 | 6,216 | 5,376 | 1,077 | 英國、希臘、德國 |
| 美洲 | 3,165 | 2,480 | 4,727 | 4,087 | 4,937 | 美國、巴西、加拿大 |
| 大洋洲 | 6,010 | 2,172 | 3,342 | 6,758 | 4,677 | 澳洲（另含夏威夷 3,544 筆） |
| 非洲 | 43 | 0 | 1,292 | 892 | 443 | 突尼西亞 |

各地區的空調模式、季節、建築類型組成差很多（例如歐洲幾乎都是自然通風，大洋洲以冷氣辦公室為主），這正是 RQ3 必須控制這些因子的原因。

**年份**：1980 年代 7,580 筆、1990 年代 17,118 筆、2000 年代 3,878 筆、2010 年代 11,100 筆、2020 年代 2,170 筆。年份與國家、研究者高度重疊（同一國家常只有一兩次調查），所以年份只做描述性比較與敏感度分析，不單獨解釋成「人變了」。

### 各資料集說明

#### 1. ASHRAE Global Thermal Comfort Database II（主資料）

| 項目 | 內容 |
|---|---|
| 是什麼 | 全球建築實測熱舒適資料庫。每一列是一位受訪者在某個時刻的投票（熱感受 TSV −3～+3、熱偏好、可接受度），同時量測室內溫度、濕度、風速、衣著、代謝率，並記錄建築類型、空調模式、季節、城市、年份 |
| 規模 | v2.1.0 共 109,033 筆、約 29 國、1982–2021 年；分析用 41,846 筆 |
| 為什麼需要 | 全世界涵蓋地區最廣、欄位最完整的熱舒適實測資料，是唯一能做跨洲比較的來源 |
| 來源與授權 | [GitHub](https://github.com/CenterForTheBuiltEnvironment/ashrae-db-II)／[Dryad](https://doi.org/10.6078/D1F671)，CC0；論文 Földváry Ličina et al. (2018) |

#### 2. Chinese Thermal Comfort Dataset（對照）

| 項目 | 內容 |
|---|---|
| 是什麼 | 中國多所大學依統一格式整理的建築實測熱舒適資料，欄位與 ASHRAE 相近 |
| 規模 | 41,977 筆、48 個城市（論文稱 49）、2001–2021 年；冬季 15,992、夏季 13,465、過渡季 12,520 筆；自然通風 19,521 筆 |
| 為什麼需要 | ASHRAE 的中國樣本與它重複，我們把中國獨立出來，用**同一套方法**分析，看結果是否和 ASHRAE 的亞洲一致。這是「換一群人重做一次」的複製檢驗 |
| 怎麼用 | 沒有建築編號，以「貢獻單位 × 城市 × 年份 × 季節 × 建築類型 × 用途 × 運轉模式」定義擬建築作為群聚單位；不比較中國內部的氣候區 |
| 來源與授權 | [OSF](https://doi.org/10.17605/OSF.IO/D465N)，[論文](https://doi.org/10.1038/s41597-023-02568-3)（Yang et al., 2023, *Scientific Data*）；OSF 未標示授權，repo 須維持 private |

#### 3. The Scales Project（第三方驗證＋量表語意）

| 項目 | 內容 |
|---|---|
| 是什麼 | 2017–2018 年在 30 國、57 個城市（論文數字；資料中有 58 個不同城市值）、21 種語言做的同一份問卷：①當下的熱感受投票與室內溫度；②請受訪者把 cold…hot 七個字詞放到 0–100 的連續尺上 |
| 規模 | 8,225 人；約 61% 有室內溫度；含中、日、韓文版本與 154 位台灣受訪者 |
| 為什麼需要 | ① 補上「其他國家、較新年份」的獨立樣本，而且所有國家用同一份問卷；② 檢驗反方解釋：如果某種語言的「slightly warm」意思比較熱，那個地區勾偏暖的人自然較少，看起來像「比較不怕熱」，其實是翻譯差異 |
| 來源與授權 | [OSF](https://doi.org/10.17605/OSF.IO/9P2GQ)，[論文](https://doi.org/10.1038/s41597-019-0272-6)（Schweiker et al., 2019, *Scientific Data*），CC0 |

#### 4. IEA 家戶冷氣普及率（背景，只用於討論）

各國家戶冷氣普及率，在「意義與貢獻」段落說明地區差異對冷氣用電的影響。不進入統計模型。①②為 IEA 圖表（CC BY 4.0），③ Household Appliances Database 適用 IEA 非 CC 條款，repo 須維持 private。

### 待補：老師上課提到的其他國家資料

老師建議「可以加其他國家資料（老師上課提到的）」。目前 Scales Project 已補上 25 國（有室溫者）、含台灣的資料；**老師上課提到的是哪一份資料，請組員確認**後再評估是否加入（加入條件：要有熱感受投票＋室內溫度，最好有空調模式與季節）。

### 考慮過但沒有採用的資料

| 資料 | 不採用的原因 |
|---|---|
| ERA5 室外氣象再分析資料 | 舊版題目（適應性模型）需要；新題目聚焦室內條件，不再需要 |
| Our World in Data 冷氣普及率 | 原始資料是 IEA 的，OWID 標示不可再散布 |
| ASHRAE Global Occupant Behavior Database | 記錄開窗、開冷氣等行為，與熱感受投票無法逐筆對應 |
| 智慧手錶熱舒適資料（Cozie） | 以新加坡為主，對地區比較幫助有限 |

### 前處理決定

| 項目 | 決定 | 理由 |
|---|---|---|
| 地區 | ASHRAE `region` 五大洲；中國另列 | 非洲只有 1 個貢獻單位，只報告估計值，不做正式地區檢定 |
| 夏威夷 | 3,544 筆檀香山資料在 ASHRAE 標為大洋洲；主分析照原標籤，敏感度分析改列美洲 | 地理屬大洋洲、行政屬美國 |
| ASHRAE 中國樣本 | 全部排除 | 與 Chinese dataset 重複收錄（長沙、岳陽等） |
| 品質篩選 | 排除 `quality_assurance = fail` | 資料庫自己的檢核 |
| 溫度變數 | 操作溫度 top；Scales 缺 top 時改用室內空氣溫度並保留旗標 | top 同時反映空氣與輻射溫度 |
| 季節 | 統一成熱季（summer、hot/wet）／冷季（winter、cool/dry）／過渡季（其餘，包括 Scales 熱帶地區的 wet、dry、monsoon） | 三套資料的季節定義不同；熱帶的乾／雨季無法對應冷熱季，以 Scales 做季節標準化時另做敏感度分析 |
| 空調模式 | AC／MM／NV；中國的暖氣模式另列「Heated」，16 種運轉模式逐一對應，無法判斷冷暖者（如「地板輻射＋風機盤管」）設為缺值 | 中國冬季多為暖氣，與冷氣不同 |
| 偏暖 | TSV ≥ +1（slightly warm 以上） | 「覺得偏暖」最直覺的定義；TSV 非整數時直接比較 |
| 衣著 clo | 主模型不控制，敏感度分析才放 | 換衣服是人適應溫度的方式（中介），控制它會把季節效果一起扣掉 |
| 相依性 | 推論以**依地區分層、以研究為單位的群聚 Bootstrap**（正式 B = 2,000）為準，並報告逐一剔除研究的結果；建築層級 Bootstrap 作敏感度；個體層級的 p 值只作描述 | 同一篇研究的建築與受訪者不獨立（例如 294 棟印度建築來自同一篇研究，主分析樣本中為 234 棟），只以建築為單位會低估不確定性 |
| 實務門檻 | 偏暖機率差 5 個百分點；TSV 差 0.25；等效溫度差 1 °C | 樣本大，統計顯著不代表重要 |

## 快速開始

```bash
# 1. 依 .python-version 與 uv.lock 建立或同步專案環境
uv sync --locked

# 2. 原始資料已在 repo 的 data/raw/；若要重新下載：uv run --locked python scripts/00_download_data.py --force

# 3. 資料盤點（品質檢查），產生 data/processed/chinese_clean.csv
uv run --locked python scripts/01_data_inventory.py

# 4. 地區差異的探索性分析（B = 200 約 30–40 分鐘，bootstrap 次數可用 --B 調整）
uv run --locked python scripts/02_regional_eda.py --B 200
```

所有指令都在 `Final_project/` 根目錄執行。

## 專案結構

```
Final_project/
├── README.md
├── pyproject.toml                # 直接依賴與 Python 相容範圍
├── uv.lock                       # uv 鎖定版本
├── requirements.txt              # 由 uv.lock 匯出
├── data/
│   ├── README.md                 # 資料來源、讀檔注意事項
│   ├── raw/                      # 原始資料（請勿手動修改）
│   └── processed/                # 由腳本產生，請勿手動修改
├── scripts/
│   ├── 00_download_data.py       # ✅ 下載原始資料
│   ├── 01_data_inventory.py      # ✅ 資料盤點與品質檢查
│   ├── 02_regional_eda.py        # ✅ 探索性分析：三套資料統一欄位、分布、標準化、因子重要性
│   ├── 10_rq1_distribution.py    # ⬜ RQ1 分布比較
│   ├── 20_rq2_warm_prob.py       # ⬜ RQ2 條件機率與標準化
│   ├── 30_rq3_adjusted.py        # ⬜ RQ3 多元／邏輯斯迴歸
│   ├── 40_rq4_sensitivity.py     # ⬜ RQ4 斜率與中性溫度
│   ├── 50_rq5_importance.py      # ⬜ RQ5 因子重要性
│   ├── 60_rq6_robustness.py      # ⬜ RQ6 中國、Scales、語意、年代、逐研究剔除
│   └── lib/stats_utils.py        # ⬜ 共用函式（群聚 bootstrap、標準化）
├── reports/
│   ├── data_inventory.md         # 盤點報告
│   ├── regional_eda.md           # 探索性分析報告
│   └── figures/                  # 圖
└── docs/
    ├── methodology.md            # 統計方法規劃（假設、公式、流程圖、方法選擇理由）
    └── literature_review.md      # 文獻整理
```

## 進度

- [x] 確定主題與研究問題（2026-12-03 依老師建議改版）
- [x] 下載資料、完成盤點與品質檢查
- [x] 探索性分析（[reports/regional_eda.md](reports/regional_eda.md)）
- [x] 文獻整理（[docs/literature_review.md](docs/literature_review.md)）
- [x] 研究動機的數據查證：IEA 2018 報告（含 OECD 勘誤版比對）、IEA 2025／2026 評論、Falchetta et al. 2024
- [x] 統計方法規劃（[docs/methodology.md](docs/methodology.md)）
- [ ] RQ1–RQ6 正式分析
- [ ] 期末報告／簡報

### 待確認

- 老師上課提到的「其他國家資料」是哪一份
- 報告形式與截止日期
- IEA (2025) 引用的新加坡熱舒適研究，原始文獻是哪一篇（IEA 未列出）
- IEA *World Energy Outlook 2026* 的冷氣段落（目前只有媒體報導，不可引用）
- 其他標記【未查證】的項目（見 [docs/literature_review.md](docs/literature_review.md)）

## 協作方式

- 每項工作開一個 branch（例如 `rq2-warm-prob`），完成後發 Pull Request，至少一位組員看過再合併。
- **不要手動修改** `data/raw/`；`data/processed/` 只能由腳本重新產生，改了腳本就重跑並一起 commit。
- 單一檔案請保持在 50 MB 以下（GitHub 上限 100 MB）。新增依賴使用 `uv add 套件名稱`。更新相容版本時執行 `uv lock --upgrade`、`uv sync --locked`，再用 `uv export --locked --no-hashes --no-emit-project --output-file requirements.txt` 更新相容清單。

## 研究限制

- 地區以調查地點定義，不代表國籍或人種；本研究是觀察資料，不推論生理差異或因果關係。
- 地區和研究者、年份、建築類型高度重疊：例如非洲只有突尼西亞一位貢獻者、歐洲幾乎沒有冷氣建築。控制變數只能處理「有量到的」差異。
- 各地區只有 6–9 篇研究（非洲 1 篇），群聚 Bootstrap 以研究為單位，區間會較寬，這是誠實反映不確定性；非洲只報告估計值。
- Chinese dataset 沒有建築編號，擬建築可能把不同建築合併；Scales 的室溫多為空氣溫度，不是操作溫度。
- 主題是在看過資料後才聚焦的，所以 RQ 的檢定屬「事先寫好、但資料已被看過」的半驗證性分析，報告中會如實說明。

## 參考資料

完整清單與每篇的用途見 [docs/literature_review.md](docs/literature_review.md)。主要引用：

- Földváry Ličina, V. et al. (2018). Development of the ASHRAE Global Thermal Comfort Database II. *Building and Environment*, 142, 502–512.
- Yang, L. et al. (2023). The Chinese thermal comfort dataset. *Scientific Data*, 10, 662. https://doi.org/10.1038/s41597-023-02568-3
- Schweiker, M. et al. (2019). The Scales Project, a cross-national dataset on the interpretation of thermal perception scales. *Scientific Data*, 6, 289. https://doi.org/10.1038/s41597-019-0272-6
- Wang, Z. et al. (2020). Revisiting individual and group differences in thermal comfort based on ASHRAE database. *Energy and Buildings*, 219, 110017.
- Parkinson, T., de Dear, R., & Brager, G. (2020). Nudging the adaptive thermal comfort model. *Energy and Buildings*, 206, 109559.
- Hoyt, T., Arens, E., & Zhang, H. (2015). Extending air temperature setpoints: Simulated energy savings and design considerations for new and retrofit buildings. *Building and Environment*, 88, 89–96.
- IEA (2018). *The Future of Cooling: Opportunities for energy-efficient air conditioning*. OECD/IEA. https://doi.org/10.1787/9789264301993-en
- Voswinkel, F. et al. (2025, July 28). Staying cool without overheating the energy system. IEA Commentary.
- Vautrin, A. et al. (2026, July 10). Cooling a hotter world: El Niño meets strong growth in global electricity demand. IEA Commentary.
- Falchetta, G., De Cian, E., Pavanello, F., & Sue Wing, I. (2024). Inequalities in global residential cooling energy use to 2050. *Nature Communications*, 15, 7874. https://doi.org/10.1038/s41467-024-52028-8
- 經濟部能源署（2022-07-25）新聞澄清：九年前即開始輔導營業場所冷氣不低於 26 度（文中：每調高 1 °C 約省 6% 冷氣用電）；經濟部能源署〈省電 36 計〉（冷氣建議 26–28 °C）。
