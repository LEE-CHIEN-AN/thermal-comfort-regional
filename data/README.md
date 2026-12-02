# 資料來源

| 資料夾 | 資料集 | 來源 | 下載日 |
|---|---|---|---|
| raw/ashrae/ | ASHRAE Global Thermal Comfort Database II v2.1.0（measurements + metadata） | github.com/CenterForTheBuiltEnvironment/ashrae-db-II | 2026-12-03 |
| raw/chinese/ | Chinese Thermal Comfort Dataset，Class I/II/III + 主觀問卷 | doi.org/10.17605/OSF.IO/D465N | 2026-12-03 |
| raw/scales/ | The Scales Project 最終資料集 + codebook | doi.org/10.17605/OSF.IO/9P2GQ | 2026-12-03 |
| raw/iea/iea_ac_share_by_country_2018.csv | IEA 圖表：2018 年 10 國家戶冷氣普及率（%） | iea.org/data-and-statistics/charts/percentage-of-households-equiped-with-ac-in-selected-countries-2018 | 2026-12-03（手動） |
| raw/iea/iea_ac_by_income_quintile.csv | IEA 圖表：三區域依所得五分位的冷氣普及率（%），原始研究為 Falchetta et al. (2024) *Nat Commun*, doi.org/10.1038/s41467-024-52028-8 | iea.org/data-and-statistics/charts/estimated-air-conditioner-penetration-by-income-quintile-in-europe-central-asia-east-asia-and-pacific-and-sub-saharan-africa | 2026-12-03（手動） |
| raw/iea/iea_appliances_db_full_2026-12-03.csv | IEA Household Appliances Database 全資料（.Stat Data Explorer 下載；120 國、9 種家電、2000–2024，11,759 筆）。冷氣：普及率（%）56 國、存量（百萬台）14 國 | iea.org/data-and-statistics/data-product/household-appliances-database | 2026-12-03（手動） |
| raw/iea/owid_households-air-conditioning.metadata.json | OWID 冷氣普及率圖表的 metadata（資料本身不可下載） | ourworldindata.org/grapher/households-air-conditioning | 2026-12-03 |

## 讀檔注意

- Chinese dataset 的 CSV 第 1 列是分組標題，欄名在第 2 列（`header=1`），編碼為 cp950，℃ 等符號會亂碼，因此 `scripts/01_data_inventory.py` 依欄位位置重新命名。
- Chinese dataset 的類別字串有尾端空白與拼字差異（`Sever cold zone`、`Educationnal`），已在腳本中統一。
- 兩庫 TSV 都有少量非整數值（ASHRAE 6.6%、Chinese 10.7%）。
- IEA 兩個 CSV 前 3 列是來源與授權說明，資料從第 4 列開始；`iea_ac_by_income_quintile.csv` 的分隔符號混用 `;` 與 tab，讀取時需清理。
- IEA 資料庫 CSV 為 SDMX 長表格式：篩選 `ENDUSE == "AC"`，`METRIC` 分 `PENETRATION`（%，擁有冷氣的家戶比例）與 `STOCKS`（百萬台）；冷氣沒有 `DIFFUSION`。數值在 `OBS_VALUE`，年份在 `TIME_PERIOD`。
- **冷氣普及率的涵蓋限制**：資料庫的普及率只有 56 國，以開發中國家為主；美、日、韓、中與歐洲國家只有存量。日、美、韓、中的普及率要用 2018 圖表 CSV。
- **兩個來源的數值不一致**：印度 2018 年普及率在圖表為 5%，在資料庫為 23.7%（墨西哥兩者接近：16% vs 15.2%），推測定義或調查來源不同。混用兩來源時須標明出處，並做敏感度分析。
- `processed/` 由 `python scripts/01_data_inventory.py` 重新產生，不需手動編輯。

## 授權

- ASHRAE DB II：Dryad 發布，CC0。
- Scales Project：OSF 標示 CC0 1.0。
- Chinese Thermal Comfort Dataset：OSF 專案頁未標示授權（論文發表於 Scientific Data）；建議 repo 設為 private，公開前再確認。
- IEA 兩張圖表 CSV：CC BY 4.0，引用格式「IEA, <圖表標題>, IEA, Paris <網址>, Licence: CC BY 4.0」。
- IEA Household Appliances Database：屬 IEA 資料庫，**不在 CC BY 4.0 範圍**，適用 IEA「Terms of Use for Non-CC Material」，可能限制再散布；repo 公開前須移除或確認條款。
- OWID 冷氣普及率：OWID 標示不可再散布，只在報告中引用數值並註明出處，不存資料檔。
