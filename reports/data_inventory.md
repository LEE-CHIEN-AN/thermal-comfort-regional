
# 資料盤點報告（自動產生）

產生腳本：`scripts/01_data_inventory.py`。本報告只描述資料；篩選與清理規則見 `docs/methodology.md`。

## 1. 總覽


| 資料集                          | 一列代表             |   總筆數 | 有效筆數（TSV 與室溫皆有值）   |   國家數 |   城市數 | 年份      |
|:--------------------------------|:---------------------|---------:|:-------------------------------|---------:|---------:|:----------|
| ASHRAE DB II v2.1.0             | 一位受訪者的一次投票 |   109033 | 106171                         |       29 |      103 | 1982–2021 |
| Chinese Thermal Comfort Dataset | 一位受訪者的一次投票 |    41977 | 41977                          |        1 |       48 | 2001–2021 |
| Scales Project                  | 一位受訪者的問卷     |     8225 | —                              |       30 |       58 | 2017–2018 |


## 2. ASHRAE DB II

各國有效樣本（前 25 名）：

| country     |        n |   buildings |   publications |   cities |   year_min |   year_max |   tsv_mean |   ta_mean |
|:------------|---------:|------------:|---------------:|---------:|-----------:|-----------:|-----------:|----------:|
| uk          | 25350.00 |       47.00 |           7.00 |     6.00 |    1992.00 |    2015.00 |       0.29 |     22.90 |
| india       | 18639.00 |      355.00 |           7.00 |    13.00 |    2008.00 |    2021.00 |       0.04 |     26.55 |
| usa         | 12538.00 |       47.00 |           9.00 |    10.00 |    1986.00 |    2015.00 |      -0.01 |     23.88 |
| australia   |  7980.00 |      104.00 |           5.00 |     8.00 |    1982.00 |    2016.00 |       0.16 |     23.66 |
| brazil      |  7352.00 |       17.00 |           3.00 |     4.00 |    2000.00 |    2014.00 |       0.14 |     25.28 |
| china       |  6243.00 |       25.00 |           9.00 |     7.00 |    2001.00 |    2011.00 |       0.15 |     24.61 |
| pakistan    |  4149.00 |        9.00 |           1.00 |     5.00 |    1993.00 |    1994.00 |      -0.06 |     24.82 |
| canada      |  2711.00 |       27.00 |           2.00 |     2.00 |    1994.00 |    1995.00 |      -0.09 |     22.97 |
| malaysia    |  2298.00 |       19.00 |           3.00 |     8.00 |    2007.00 |    2018.00 |      -0.21 |     27.06 |
| iran        |  1971.00 |        4.00 |           1.00 |     2.00 |    1999.00 |    2014.00 |       0.18 |     25.57 |
| greece      |  1931.00 |       16.00 |           2.00 |     1.00 |    1993.00 |    1999.00 |       0.60 |     29.43 |
| tunisia     |  1581.00 |       29.00 |           1.00 |     5.00 |    1995.00 |    1997.00 |       0.30 |     22.73 |
| portugal    |  1558.00 |        6.00 |           1.00 |     2.00 |    1998.00 |    1998.00 |       0.15 |     22.85 |
| italy       |  1553.00 |       29.00 |           2.00 |     4.00 |    2008.00 |    2019.00 |       0.45 |     27.87 |
| mexico      |  1417.00 |        9.00 |           1.00 |     5.00 |    2006.00 |    2008.00 |       0.66 |     29.13 |
| japan       |  1272.00 |        9.00 |           4.00 |     4.00 |    2000.00 |    2015.00 |       0.15 |     25.46 |
| thailand    |  1151.00 |        5.00 |           1.00 |     1.00 |    1988.00 |    1988.00 |       0.37 |     26.05 |
| germany     |  1046.00 |        6.00 |           2.00 |     2.00 |    2005.00 |    2012.00 |       0.45 |     24.93 |
| singapore   |  1034.00 |        4.00 |           3.00 |     1.00 |    1986.00 |    2015.00 |       0.28 |     26.64 |
| indonesia   |   996.00 |       10.00 |           2.00 |     2.00 |    1993.00 |    2015.00 |       0.22 |     26.74 |
| sweden      |   939.00 |        8.00 |           1.00 |     3.00 |    1998.00 |    1998.00 |       0.02 |     22.90 |
| south korea |   530.00 |        3.00 |           2.00 |     1.00 |    2007.00 |    2009.00 |       0.48 |     25.94 |
| france      |   480.00 |        9.00 |           1.00 |     1.00 |    1998.00 |    1999.00 |       0.42 |     24.09 |
| slovakia    |   457.00 |        3.00 |           2.00 |     1.00 |    2011.00 |    2014.00 |       1.15 |     22.85 |
| nigeria     |   424.00 |        2.00 |           1.00 |     1.00 |    2009.00 |    2009.00 |       2.14 |     34.18 |


### 2.1 數值欄位概況（有效樣本）


|      |   非缺值% | 分級     |    min |     p1 |   median |   p99 |    max |   超出合理範圍 |
|:-----|----------:|:---------|-------:|-------:|---------:|------:|-------:|---------------:|
| tsv  |    100.00 | 完整     |  -3.00 |  -3.00 |     0.00 |  3.00 |   3.00 |              0 |
| ta   |    100.00 | 完整     |  10.10 |  15.10 |    24.10 | 34.60 |  39.80 |              0 |
| top  |     39.57 | 稀疏     |   8.85 |  13.20 |    24.07 | 33.40 |  40.57 |              0 |
| tr   |     66.73 | 稀疏     |   1.17 |  14.50 |    23.97 | 33.51 |  49.53 |              1 |
| rh   |     95.95 | 大致完整 |   2.00 |  16.20 |    48.30 | 83.24 | 100.00 |              0 |
| vel  |     87.77 | 不完整   |   0.00 |   0.00 |     0.10 |  1.38 |   3.97 |              0 |
| clo  |     95.86 | 大致完整 |   0.03 |   0.19 |     0.63 |  1.65 |   4.00 |              3 |
| met  |     88.61 | 不完整   |   0.65 |   0.80 |     1.20 |  2.00 |   4.00 |             18 |
| age  |     45.96 | 稀疏     |   6.00 |  14.00 |    30.00 | 80.00 |  95.00 |            946 |
| t_rm |     58.30 | 稀疏     | -25.30 | -18.00 |    23.30 | 34.30 |  36.80 |              0 |


### 2.2 類別欄位的取值

- `region`：{'asia': 38588, 'europe': 33567, 'americas': 20474, 'oceania': 11524, 'africa': 2005, nan: 13}
- `season`：{'summer': 48182, 'winter': 39363, 'hot/wet': 8645, 'cool/dry': 8016, 'autumn': 967, 'spring': 913, nan: 85}
- `cooling_type`：{'naturally ventilated': 46290, 'air conditioned': 32449, 'mixed mode': 25907, nan: 1525}
- `building_type`：{'office': 74553, 'multifamily housing': 13871, 'classroom': 11662, 'others': 5264, 'senior center': 821}
- `gender`：{'male': 36907, nan: 36166, 'female': 33097, 'undefined': 1}
- `database`：{2.0: 74567, 1.0: 25207, 2.1: 6397}


### 2.3 關鍵欄位缺值：依地區

$T_{op}$ 缺值決定 ASHRAE 能用於地區比較的樣本（見 methodology 4.6）；$t_{rm}$（室外 7 日均溫）在新題目中不使用，只列出供參考：

| region   |        n |   top_pct |   top_or_tatr_pct |   t_rm_pct |   clo_pct |
|:---------|---------:|----------:|------------------:|-----------:|----------:|
| africa   |  2005.00 |     66.58 |             66.58 |      78.85 |     77.06 |
| americas | 20474.00 |     50.66 |             52.02 |      61.52 |     93.00 |
| asia     | 38588.00 |     31.93 |             44.65 |      65.38 |     97.76 |
| europe   | 33567.00 |     19.22 |             89.68 |      37.81 |     95.21 |
| oceania  | 11524.00 |    100.00 |            100.00 |      85.01 |     99.79 |


### 2.4 TSV 量表

TSV 非整數比例：6.6%

## 3. Chinese Thermal Comfort Dataset

Class I / II / III 筆數：{'I': 7246, 'II': 26184, 'III': 8547}
TSV 非整數比例：10.5%（部分研究使用連續量表）


### 3.1 數值欄位概況（有效樣本）


|      |   非缺值% | 分級     |    min |     p1 |   median |   p99 |    max |   超出合理範圍 |
|:-----|----------:|:---------|-------:|-------:|---------:|------:|-------:|---------------:|
| tsv  |    100.00 | 完整     |  -3.00 |  -3.00 |     0.00 |  3.00 |   3.00 |              0 |
| ta   |     96.88 | 大致完整 |   0.60 |   9.80 |    24.00 | 34.40 |  42.20 |             60 |
| top  |    100.00 | 完整     |   0.60 |  10.00 |    24.10 | 34.72 |  43.80 |             60 |
| tr   |    100.00 | 完整     |   0.60 |   9.80 |    24.10 | 35.20 |  46.60 |             60 |
| rh   |    100.00 | 完整     |   5.00 |   8.00 |    52.00 | 91.00 | 100.00 |              0 |
| vel  |     81.99 | 不完整   |   0.00 |   0.00 |     0.06 |  1.50 |   2.98 |              0 |
| clo  |    100.00 | 完整     |   0.04 |   0.17 |     0.67 |  2.11 |   3.00 |              0 |
| met  |    100.00 | 完整     |   0.70 |   0.90 |     1.00 |  2.00 |   2.00 |              0 |
| age  |     67.68 | 稀疏     |   1.00 |  13.00 |    26.00 | 71.00 |  92.00 |            332 |
| t_rm |     63.72 | 稀疏     | -20.00 | -15.60 |    15.80 | 27.70 |  29.70 |              0 |


### 3.2 類別欄位的取值

- `season`：{'Winter Season': 15992, 'Summer Season': 13465, 'Transition Season': 12520}
- `building_type`：{'Office': 15713, 'Residential': 13842, 'Educational': 6903, 'Dormitory': 5461, 'Rural residence': 58}
- `gender`：{'Female': 18403, 'Male': 15403, <NA>: 8171}
- `climate_zone`：{'Cold zone': 14878, 'Hot summer and cold winter zone': 11787, 'Hot summer and warm winter zone': 9477, 'Severe cold zone': 4798, 'Mild zone': 1037}

運轉模式：

| op_mode                        |     n |
|:-------------------------------|------:|
| Naturally Ventilated           | 19521 |
| Convection cooling             |  7538 |
| Radiator heating               |  6888 |
| Convection heating             |  3364 |
| Radiant floor heating          |  1652 |
| Radiant floor cooling          |  1057 |
| Floor radiation + fan coil     |   837 |
| Air conditioning heating       |   296 |
| Furnace heating                |   270 |
| Split air conditioner          |   173 |
| Ceiling capillary heating      |   144 |
| self-heating                   |   125 |
| Cold radiation ceiling cooling |    68 |
| Small electric heater heating  |    24 |
| Others                         |    17 |
| Air conditioner + fan          |     2 |

貢獻單位與研究代碼：

| contributor                                     | study_prefix   |    n |
|:------------------------------------------------|:---------------|-----:|
| Dalian University of Technology                 | DLUT1st        |  910 |
| Dalian University of Technology                 | DLUT2nd        | 1578 |
| Dalian University of Technology                 | DLUT3rd        |  738 |
| Harbin Institute of Technology                  | HIT1st         |  927 |
| Harbin Institute of Technology                  | HIT2nd         | 1612 |
| Harbin Institute of Technology                  | HIT3rd         | 2597 |
| Shanghai Jiao Tong University                   | SJTU1st        |  605 |
| Shanghai Jiao Tong University                   | SJTU2nd        | 2384 |
| Shanghai Jiao Tong University                   | SJTU3rd        | 3628 |
| South China University of Technology            | SCUT2nd        | 8438 |
| Tongji University                               | TJU1st         | 2081 |
| Tongji University                               | TJU2nd         | 2128 |
| Tongji University                               | TJU3rd         | 1319 |
| Tsinghua University                             | QHU1st         |  617 |
| Tsinghua University                             | QHU2nd         | 2041 |
| Tsinghua University                             | QHU3rd         |  656 |
| Xi'an University of Architecture and Technology | XAUAT1st       | 2308 |
| Xi'an University of Architecture and Technology | XAUAT2nd       | 7410 |


### 3.3 各城市


| climate_zone                    | city_short              |    n | year      |   contributors |   top_mean |   tsv_mean |
|:--------------------------------|:------------------------|-----:|:----------|---------------:|-----------:|-----------:|
| Hot summer and warm winter zone | Guangzhou               | 6032 | 2008–2017 |              1 |      25.45 |      -0.08 |
| Hot summer and cold winter zone | Shanghai                | 5168 | 2003–2021 |              2 |      22.52 |      -0.10 |
| Cold zone                       | Xi'an                   | 3857 | 2012–2020 |              2 |      23.72 |       0.30 |
| Hot summer and cold winter zone | Wuhan                   | 3490 | 2006–2014 |              2 |      21.78 |      -0.29 |
| Severe cold zone                | Harbin                  | 2930 | 2001–2020 |              1 |      22.67 |       0.30 |
| Cold zone                       | Beijing                 | 2351 | 2007–2021 |              2 |      23.20 |      -0.02 |
| Hot summer and cold winter zone | Changsha                | 2253 | 2007–2011 |              1 |      21.11 |      -0.19 |
| Cold zone                       | Harbin                  | 2206 | 2009–2020 |              1 |      22.18 |       0.17 |
| Cold zone                       | Dalian                  | 2103 | 2009–2020 |              1 |      23.28 |       0.28 |
| Cold zone                       | Jiaozuo                 | 1708 | 2010–2010 |              1 |      22.30 |       0.10 |
| Mild zone                       | Kunming                 | 1037 | 2006–2021 |              3 |      19.26 |      -0.26 |
| Cold zone                       | Turpan                  |  997 | 2011–2016 |              1 |      27.94 |       0.52 |
| Hot summer and warm winter zone | Chaozhou                |  985 | 2010–2015 |              1 |      26.11 |       1.20 |
| Hot summer and warm winter zone | Guangxi Province Beihai |  863 | 2015–2016 |              1 |      24.53 |       0.27 |
| Severe cold zone                | Dalian                  |  693 | 2009–2018 |              1 |      26.37 |      -0.33 |
| Severe cold zone                | Baotou                  |  638 | 2010–2010 |              1 |      23.89 |       0.42 |
| Cold zone                       | Tianjin                 |  618 | 2019–2020 |              2 |      25.13 |       0.16 |
| Cold zone                       | Lhasa                   |  548 | 2006–2008 |              1 |      14.47 |      -0.85 |
| Severe cold zone                | Tianjin                 |  511 | 2017–2018 |              1 |      24.23 |       0.24 |
| Hot summer and warm winter zone | Jieyang                 |  383 | 2015–2015 |              1 |      29.89 |       2.16 |
| Hot summer and warm winter zone | Heyuan                  |  310 | 2015–2015 |              1 |      26.66 |       0.75 |
| Hot summer and warm winter zone | Shantou                 |  308 | 2010–2015 |              1 |      28.07 |       0.91 |
| Hot summer and warm winter zone | Lianzhou                |  257 | 2015–2015 |              1 |      25.09 |       0.25 |
| Hot summer and cold winter zone | Nanyang                 |  251 | 2006–2006 |              1 |      12.22 |      -0.41 |
| Cold zone                       | Zhengzhou               |  228 | 2019–2019 |              1 |      24.92 |       0.40 |
| Hot summer and cold winter zone | Hefei                   |  198 | 2015–2015 |              1 |      29.41 |       0.46 |
| Hot summer and warm winter zone | Sanya                   |  154 | 2015–2021 |              2 |      32.20 |       1.38 |
| Hot summer and cold winter zone | Changzhou               |  144 | 2018–2018 |              1 |      20.51 |       0.35 |
| Hot summer and cold winter zone | Nanjing                 |  130 | 2015–2015 |              1 |      28.96 |       0.65 |
| Hot summer and cold winter zone | Yueyang                 |  118 | 2007–2007 |              1 |      30.33 |       0.82 |
| Cold zone                       | Kangding                |  117 | 2014–2014 |              1 |      20.53 |       0.31 |
| Cold zone                       | Luoyang                 |   85 | 2019–2019 |              1 |      22.69 |      -0.21 |
| Hot summer and warm winter zone | Qingyuan                |   74 | 2015–2015 |              1 |      20.11 |      -0.42 |
| Hot summer and warm winter zone | Jiangmen                |   41 | 2015–2015 |              1 |      22.60 |      -0.37 |
| Hot summer and warm winter zone | Chaoyang                |   29 | 2011–2011 |              1 |      32.39 |       2.00 |
| Cold zone                       | Handan                  |   26 | 2019–2019 |              1 |      19.30 |      -0.38 |
| Hot summer and cold winter zone | Zigong                  |   23 | 2019–2019 |              1 |      11.03 |      -0.22 |
| Cold zone                       | Benxi                   |   22 | 2019–2019 |              1 |      19.74 |      -0.14 |
| Hot summer and warm winter zone | Dongguan                |   19 | 2015–2015 |              1 |      25.21 |      -0.21 |
| Hot summer and warm winter zone | Shenzhen                |   13 | 2020–2020 |              1 |      21.67 |      -0.46 |
| Cold zone                       | Hohhot                  |   12 | 2021–2021 |              1 |      20.73 |      -0.33 |
| Severe cold zone                | Lvliangfenyang          |    9 | 2021–2021 |              1 |      21.13 |      -0.22 |
| Severe cold zone                | Yantai                  |    7 | 2021–2021 |              1 |      25.67 |       0.86 |
| Hot summer and cold winter zone | Luoyang                 |    7 | 2021–2021 |              1 |      21.43 |       0.29 |
| Hot summer and warm winter zone | Fuzhou                  |    7 | 2021–2021 |              1 |      18.10 |      -0.71 |
| Severe cold zone                | Pingdingshan            |    5 | 2021–2021 |              1 |      17.56 |      -0.80 |
| Hot summer and cold winter zone | Nanping                 |    4 | 2021–2021 |              1 |      17.90 |       0.00 |
| Severe cold zone                | Xintai                  |    3 | 2021–2021 |              1 |      22.83 |       0.33 |
| Hot summer and warm winter zone | Zhenjiang               |    2 | 2021–2021 |              1 |      22.90 |      -0.50 |
| Hot summer and cold winter zone | Hengyang                |    1 | 2021–2021 |              1 |      16.90 |      -1.00 |
| Severe cold zone                | Kaifeng                 |    1 | 2021–2021 |              1 |      13.00 |       0.00 |
| Severe cold zone                | Qingdao                 |    1 | 2021–2021 |              1 |      23.00 |       1.00 |


## 4. 資料品質問題

以下只標記問題，不刪除資料；篩選規則見 README「前處理決定」與 `02_regional_eda.py`。


| 資料集   | 問題                                       | 筆數   | 處理方式                                                                                                  |
|:---------|:-------------------------------------------|:-------|:----------------------------------------------------------------------------------------------------------|
| ASHRAE   | 主鍵 `record_id` 重複                      | 0      | —                                                                                                         |
| ASHRAE   | 整列內容完全相同（不含 index、record_id）  | 3004   | 多為同一場次量測、多人投票相同（無 subject_id 可區分），可能是合法資料，保留                              |
| ASHRAE   | metadata `quality_assurance = fail` 的紀錄 | 798    | 02 中排除                                                                                                 |
| ASHRAE   | `region` 缺值                              | 13     | 02 中直接排除（不補）                                                                                     |
| Chinese  | `code` 重複（同一 code 對應不同紀錄）      | 965    | code 不是唯一鍵，改用 `row_id`（類別＋列號）                                                              |
| Chinese  | 整列內容完全相同（不含 id、類別）          | 0      | —                                                                                                         |
| Chinese  | 日期無法解析                               | 1      | —                                                                                                         |
| Chinese  | 日期為 1 月 1 日（疑似佔位值）             | 407    | 季節與年份可能不可靠；目前分析不用室外溫度（t_rm），只影響季節欄位的可信度                                |
| Chinese  | `ta` 缺值但 `top` 有值                     | 1309   | 有效樣本改以 top 判斷                                                                                     |
| Chinese  | 年齡 < 15 歲（最小 1 歲）                  | 332    | 1 歲不可能是受訪者，疑似輸入錯誤；年齡不進主分析                                                          |
| 兩庫     | 季節編碼不同                               | —      | ASHRAE：summer/winter/hot-wet/cool-dry/spring/autumn；Chinese：Summer/Winter/Transition Season，02 中統一 |
| 兩庫     | 運轉模式編碼不同                           | —      | ASHRAE 三類（AC／MM／NV）；Chinese 16 類，02 中明確對應到 NV／AC／Heated，無法判斷冷暖者設為缺值          |

超出合理範圍的數值（範圍定義見腳本 `PLAUSIBLE`）：

| 資料集   | 欄位   | 合理範圍   |   筆數 | 實際值範圍   |
|:---------|:-------|:-----------|-------:|:-------------|
| ASHRAE   | tr     | [5, 50]    |      1 | 1.17–1.17    |
| ASHRAE   | clo    | [0, 3]     |      3 | 4.00–4.00    |
| ASHRAE   | met    | [0.7, 4]   |     18 | 0.65–0.65    |
| ASHRAE   | age    | [15, 100]  |    946 | 6.00–14.00   |
| Chinese  | ta     | [5, 45]    |     60 | 0.60–4.80    |
| Chinese  | top    | [5, 45]    |     60 | 0.60–4.80    |
| Chinese  | tr     | [5, 50]    |     60 | 0.60–4.80    |
| Chinese  | age    | [15, 100]  |    332 | 1.00–14.00   |

Chinese 室溫低於 5°C 的 60 筆來自：{('Lhasa', 'Winter Season'): 27, ('Nanyang', 'Winter Season'): 11, ('Wuhan', 'Winter Season'): 22}。都是冬季無集中供暖的地區，屬真實情況，**保留**。這些紀錄的室溫遠低於本題關心的 20–30 °C，在溫度分層與標準化中只占極少權重。
ASHRAE 年齡 < 15 歲的 946 筆，依建築類型：{'office': 812, 'multifamily housing': 75, 'classroom': 59}；依 `has_age`：{'yes': 946}。辦公室出現 15 歲以下受訪者不合理，而 metadata 標示年齡為實際歲數，原因不明（疑似輸入錯誤）；年齡不進主分析，不影響結論。

## 5. 兩庫重複收錄

ASHRAE 中國樣本 n = 6243，文獻 9 篇。

以 (Ta, TSV, RH, clo) 逐筆比對：ASHRAE 中國樣本有 461 / 5446 筆（8.5%）在 Chinese dataset 出現相同組合（近似指標）。

城市 × 年份同時出現在兩庫者：

| city     |   year |   ASHRAE_n |   Chinese_n |
|:---------|-------:|-----------:|------------:|
| changsha |   2007 |         47 |          47 |
| harbin   |   2001 |        240 |         119 |
| harbin   |   2009 |        755 |         637 |
| harbin   |   2011 |        482 |         384 |
| nanyang  |   2006 |        175 |         251 |
| yueyang  |   2007 |        118 |         118 |

**決定**：ASHRAE 的中國樣本全部排除，中國資料只用 Chinese dataset（見 README「前處理決定」）。

## 6. 研究設計可行性：群聚單位（建築）數量

樣本與 `02_regional_eda.py` 的 ASHRAE 分析樣本相同（TSV、操作溫度 top、region 皆有值，排除 QA fail 與中國樣本）。主分析的群聚 Bootstrap 以**研究**為重抽單位（研究 = publication，缺值時用 contributor），建築層級為敏感度分析；所以各地區的研究數與建築數決定能不能做正式比較。下表的「建築（n ≥ 20）」只計每棟至少 20 筆者，研究數則以全部建築計算，與 02 一致。

ASHRAE：各地區 × 空調模式的建築數（n ≥ 20）

| region   |   air conditioned |   mixed mode |   naturally ventilated |   unknown |   All |
|:---------|------------------:|-------------:|-----------------------:|----------:|------:|
| africa   |                 0 |            0 |                     15 |         0 |    15 |
| americas |                42 |            4 |                     10 |         0 |    56 |
| asia     |                14 |           13 |                     30 |         3 |    60 |
| europe   |                 1 |            1 |                     18 |         0 |    20 |
| oceania  |                68 |           10 |                     15 |         0 |    93 |
| All      |               125 |           28 |                     88 |         3 |   244 |

ASHRAE：各地區的研究數與建築數（研究數為主分析的重抽單位數）

| region   |   研究 |   建築（全部） |   建築（n ≥ 20） |   研究（有 AC 建築） |
|:---------|-------:|---------------:|-----------------:|---------------------:|
| africa   |      1 |             25 |               15 |                    1 |
| americas |      9 |             57 |               56 |                    6 |
| asia     |      8 |            339 |               60 |                    4 |
| europe   |      6 |             28 |               20 |                    1 |
| oceania  |      7 |            116 |               93 |                    5 |

→ 歐洲、非洲的冷氣（AC）建築幾乎沒有，所以 AC 內的地區比較只做亞洲、美洲、大洋洲（見 methodology 4.7）。

Chinese dataset 沒有建築編號，以「contributor × city_short × year × season × building_type × building_function × op_mode」定義擬建築：

| 定義                   |   擬建築數 |   n ≥ 20 |
|:-----------------------|-----------:|---------:|
| 主定義                 |        343 |      231 |
| 加入月份（敏感度分析） |        684 |      389 |


## 7. Scales Project

n = 8225，調查國家 30，語言版本 21

| SurvCountry          |   n |   cities | languages   |
|:---------------------|----:|---------:|:------------|
| Germany              | 860 |        4 | de, en      |
| Iran                 | 655 |        4 | fa          |
| USA                  | 627 |        4 | en          |
| China                | 567 |        3 | en, zh      |
| Ecuador              | 522 |        3 | ese         |
| United Kingdom       | 490 |        5 | en          |
| Australia            | 457 |        4 | en          |
| India                | 411 |        4 | en          |
| Sverige              | 285 |        1 | en, sv      |
| Nigeria              | 281 |        4 | en          |
| Malaysia             | 217 |        1 | en, ms, zh  |
| Indonesia            | 208 |        1 | id          |
| The Netherlands      | 203 |        1 | en          |
| South Korea          | 202 |        1 | ko          |
| Polska               | 195 |        1 | pl          |
| Jordan               | 195 |        1 | ar, en      |
| Brasil               | 167 |        2 | pt          |
| Japan                | 163 |        1 | ja          |
| Taiwan               | 154 |        1 | tw          |
| Spain                | 148 |        1 | ess         |
| France               | 146 |        1 | fr          |
| Oman                 | 139 |        1 | ar          |
| United Arab Emirates | 129 |        1 | ar, en      |
| Italy                | 126 |        1 | it          |
| Greece               | 125 |        1 | el          |
| Chile                | 119 |        1 | esc         |
| Danmark              | 117 |        2 | da, en      |
| Iraq                 | 112 |        1 | ar          |
| Sri Lanka            | 104 |        1 | en, si      |
| Uganda               | 101 |        1 | en          |

Q4a 七級字詞位置欄位（0–100 線上的位置）：

|                 |   非缺值% | 分級   |   min |   p1 |   median |    p99 |    max |
|:----------------|----------:|:-------|------:|-----:|---------:|-------:|-------:|
| Q4aColdUnadj    |     94.20 | 不完整 |  0.00 | 3.00 |    78.00 | 100.00 | 101.00 |
| Q4aCoolUnadj    |     93.73 | 不完整 |  0.00 | 1.00 |    39.00 |  93.00 | 100.00 |
| Q4aSlCoolUnadj  |     93.67 | 不完整 |  0.00 | 0.00 |    25.00 |  81.00 |  99.00 |
| Q4aNeutralUnadj |     94.12 | 不完整 | -6.00 | 0.00 |    24.00 |  72.00 | 100.00 |
| Q4aSlWarmUnadj  |     93.59 | 不完整 |  0.00 | 0.00 |    34.00 |  86.00 | 447.00 |
| Q4aWarmUnadj    |     93.17 | 不完整 |  0.00 | 3.00 |    59.00 |  95.00 | 100.00 |
| Q4aHotUnadj     |     93.28 | 不完整 |  0.00 | 8.00 |    87.00 | 100.00 | 108.00 |


## 8. IEA 家戶冷氣


|                             |   n |   countries |
|:----------------------------|----:|------------:|
| ('Penetration', '%')        | 177 |          56 |
| ('Stocks', 'Million units') | 214 |          14 |

普及率（PENETRATION）只涵蓋 56 國，以開發中國家為主；美、日、韓、中只有存量。已開發國家的普及率改用 `iea_ac_share_by_country_2018.csv`。

已匯出：`data/processed/chinese_clean.csv`（解碼、統一欄名，未篩選）。