# 文獻回顧：不同區域使用者在相近室內條件下的熱感覺差異

> 撰寫日期：2026-12-03。所有 DOI 已透過 Crossref API 或出版社/典藏頁面確認存在；數字來自論文摘要或全文（eScholarship / PMC / 機構典藏 / 官方網站）。
> 標示【未查證】者，表示該項目或該項數字沒能從一手來源確認，引用前請自行核對。
> 研究問題：在相近的室內操作溫度（operative temperature）與建築條件（季節、建築類型、空調模式 AC / NV / MM）下，亞洲、歐洲、美洲、大洋洲、非洲使用者（另以中國資料作外部比較）的熱感覺投票（TSV, −3..+3）是否不同？差異是截距平移，還是溫度敏感度（斜率）不同？

我們自己的初步檢查（DB II v2.1，通過 QA，排除中國，n = 41,846，1982–2021）：操作溫度在 24–27 °C 時，TSV ≥ 1 的比例為歐洲 54%、非洲 47%、美洲 36%、大洋洲 34%、亞洲 20%；中國熱舒適資料集（2001–2021）為 23%。

---

## 1. ASHRAE Global Thermal Comfort Database II（資料庫本身）

**[1.1] Földváry Ličina, V., Cheung, T., Zhang, H., de Dear, R., Parkinson, T., Arens, E., … Zhou, X. (2018).** Development of the ASHRAE Global Thermal Comfort Database II. *Building and Environment*, 142, 502–512.
DOI: https://doi.org/10.1016/j.buildenv.2018.06.022 ；開放全文：https://escholarship.org/uc/item/0dh6c67d
- 重點：2014 年由 UC Berkeley CBE 與 University of Sydney 發起。收錄 1995–2016 年的田野研究，QA 後有 81,846 筆「當下」主觀投票與儀器量測的配對資料。再併入 RP-884（DB I）的 25,617 筆後，總數為 107,463 筆。依洲別：歐洲 31,392、亞洲 29,064、北美 9,969、南美 7,390、非洲 2,163、澳洲 1,868。新資料來自 23 國、16 個 Köppen 氣候類別。依冷卻策略：NV 38,584、AC 28,544、MM 11,745、機械通風 1,804、未定義 1,169。季節以夏 (30,545) 與冬 (30,440) 為主。
- 注意事項（全文第 3.1.4 節）：各洲的建築類型分布很不平衡。歐洲資料多為辦公室（26,929），亞洲辦公室多為 MM，南美多為 NV/MM 教室（4,366），非洲以住宅為主，北美與澳洲則全部是辦公室。Query Builder 也提醒，出現率低於 30% 的參數查詢可能沒有意義。
- **對本專題的用途**：主要資料來源的引用，並據此說明「區域」與建築類型、冷卻模式高度共線（confounding），所以必須在相同條件的分層內比較。

**[1.2] Parkinson, T., Tartarini, F., Földváry Ličina, V., et al. (2022).** ASHRAE global database of thermal comfort field measurements (v2.1) [Dataset]. Dryad.
DOI: https://doi.org/10.6078/D1F671 ；程式碼：https://github.com/ruijis/ashrae-db-II
- 重點：v2.1（2022-06 檔案 `db_measurements_v2.1.0.csv.gz` + `db_metadata.csv`）新增 6,441 筆，總計 109,033 筆（77,304 筆 QA 後田野資料 + 25,288 筆 RP-884 + 6,441 筆新增）。不含氣候艙實驗，只收有同儕審查論文的研究；缺值以 null 表示。
- **對本專題的用途**：引用我們實際使用的版本與檔名，確保分析可重現。也說明 `building_id`/研究編號可作為群集單位，用於 cluster bootstrap。

## 2. Chinese Thermal Comfort Dataset（外部比較）

**[2.1] Yang, L., Zhao, S., Zhai, Y., Gao, S., Wang, F., Lian, Z., Duanmu, L., Zhang, Y., Zhou, X., Cao, B., Wang, Z., Yan, H., Zhang, H., Arens, E., & de Dear, R. (2023).** The Chinese thermal comfort dataset. *Scientific Data*, 10, 662.
DOI: https://doi.org/10.1038/s41597-023-02568-3 ；PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC10539401/
- 重點：共 41,977 筆，涵蓋 49 個城市、5 個建築氣候區：嚴寒 5,808、寒冷 13,868、夏熱冬冷 11,787、夏熱冬暖 9,477、溫和 1,037。調查期間約 2001–2021（2001–2016 為自願參與，2017–2021 經 UC Berkeley 倫理審查）。建築類型包括辦公、住宅、教室、宿舍與其他；運轉模式分 NV、HVAC（含輻射式）與 MM。資料由 7 所機構提供，依量測完整度分為 Class I/II/III（7,246 / 26,184 / 8,547）。
- 注意事項：衣著與代謝率部分為自填後對照標準表換算。各機構的量測方法雖已標準化，但並不完全一致；夏熱冬暖區幾乎全為 Class II。
- **對本專題的用途**：作為「亞洲內部」的獨立外部樣本，檢驗 DB II 亞洲子集偏低的暖感比例（20%）能否在另一資料集重現（23%），藉此排除只是 DB II 抽樣造成的偶然結果。
- 注意：使用者提供的 DOI 字尾 `-2` 有誤，正確為 `s41597-023-02568-3`（已用 PMC 頁面確認）。

## 3. 區域／氣候／文化造成的熱感覺或中性溫度差異

**[3.1] de Dear, R. J., & Brager, G. S. (1998).** Developing an adaptive model of thermal comfort and preference. *ASHRAE Transactions*, 104(1), 145–167.（無 DOI）
URL: https://escholarship.org/uc/item/4qq2p9c6 ；OSTI: https://www.osti.gov/biblio/653186
- 重點：ASHRAE RP-884 匯整約 21,000 筆觀測，來自 160 棟建築、四大洲。最佳室內溫度同時追隨室內與室外的盛行溫度，支持適應性假說，並因此提出可變室內溫度標準。
- **對本專題的用途**：理論基礎。「區域差異」可能是長期氣候適應與期待（expectation）所致，所以模型要控制季節與冷卻模式（室外溫度不納入，見 methodology 4.5）。

**[3.2] Wang, Z., de Dear, R., Luo, M., Lin, B., He, Y., Ghahramani, A., & Zhu, Y. (2018).** Individual difference in thermal comfort: A literature review. *Building and Environment*, 138, 181–193.
DOI: https://doi.org/10.1016/j.buildenv.2018.04.040
- 重點：回顧氣候艙與田野研究中個體差異對偏好、中性與舒適溫度的影響。結論是性別、年齡等群體差異的顯著性與大小「沒有一致結論」，因此主張改用個人化空調與個人舒適模型。
- **對本專題的用途**：說明群體差異的文獻並不一致，我們用大樣本並控制條件後的估計可以補上這個缺口。

**[3.3] Wang, Z., Zhang, H., He, Y., Luo, M., Li, Z., Hong, T., & Lin, B. (2020).** Revisiting individual and group differences in thermal comfort based on ASHRAE database. *Energy and Buildings*, 219, 110017.
DOI: https://doi.org/10.1016/j.enbuild.2020.110017 ；LBNL 全文：https://eta-publications.lbl.gov/sites/default/files/revisiting_individual_and_group_differences_in_thermal_comfort_based_on_ashrae_database.pdf
- 重點（**與本專題最接近的前例**）：以 DB II 迴歸 `T ~ β0 + β1·factor + (β2 + β3·factor)·TSV`，**截距 = 中性溫度，斜率 = 溫度敏感度**（K/TSV 單位，是 Griffiths 常數的倒數）。結果：氣候區對中性溫度影響最大（效應量 3.5 °C），其次為國家、HVAC 模式與體型（各 > 1 °C）。「國家」只粗分為高所得與非高所得：高所得國家中性溫度低 1.86 °C（23.62 vs 25.48 °C），可接受溫度範圍窄 60%（n = 57,908）。HVAC 模式：冷房 25.02 °C、NV 24.53 °C、暖房 22.94 °C；斜率 NV 1.46、冷房 1.03、暖房 0.78 K/TS。
- 限制（作者自述）：採用逐一單變量迴歸，未作多變量調整；作者也指出國家與 HVAC 模式、國家與氣候區高度相關。
- **對本專題的用途**：直接前例。我們的改進是：(a) 以「洲／區域」取代二分的所得分組；(b) 在多變量模型中同時控制季節、建築類型與冷卻模式；(c) 以 TSV 為反應變數的 OLS／logistic 模型（ordinal 作敏感度），取代把 TSV 當連續自變數的反向迴歸；(d) 用依地區分層、以研究為單位的 cluster bootstrap 處理研究內相關。

**[3.4] Parkinson, T., de Dear, R., & Brager, G. (2020).** Nudging the adaptive thermal comfort model. *Energy and Buildings*, 206, 109559.
DOI: https://doi.org/10.1016/j.enbuild.2019.109559
- 重點：以 DB II 的 60,321 筆資料重做 ASHRAE 55 適應模型的分析。所有區域都觀察到適應效應，但**在可比的室外氣候下，亞洲子集的中性（舒適）溫度比西方國家高 1–2 °C**（NV 與 AC 皆然）。另建立了 MM 建築的適應模型，並主張 AC 建築也應採用適應性設定點微調（set-point nudging）。
- **對本專題的用途**：最直接支持「亞洲 vs 西方截距平移」的一手證據，與我們觀察到的亞洲 20% vs 歐洲 54% 暖感比例方向一致。

**[3.5] Havenith, G., Griggs, K., Qiu, Y., Dorman, L., Kulasekaran, V., & Hodder, S. (2020).** Higher comfort temperature preferences for anthropometrically matched Chinese and Japanese versus white-western-middle-European individuals using a personal comfort / cooling system. *Building and Environment*, 183, 107162.
DOI: https://doi.org/10.1016/j.buildenv.2020.107162
- 重點：五組氣候艙實驗（n = 167），受試者以年齡、身高、體重、體表面積與 BMI 配對。亞洲組（日、漢）自選的個人冷卻出風溫度平均高 5 °C，胸前微氣候溫度高 1.9 °C；族群 × 實驗之間沒有交互作用。
- **對本專題的用途**：在控制體型與環境的實驗條件下，亞洲人偏好較暖的環境，可排除「只是建築或量測差異」的解釋，作為族群／文化因素的佐證。

**[3.6] de Dear, R. J., Leow, K. G., & Foo, S. C. (1991).** Thermal comfort in the humid tropics: Field experiments in air conditioned and naturally ventilated buildings in Singapore. *International Journal of Biometeorology*, 34, 259–265.
DOI: https://doi.org/10.1007/BF01041840
- 重點：新加坡 AC 與 NV 建築的田野比較，屬於早期亞洲熱帶研究。【未查證：摘要中的中性溫度數值，出版社頁面需登入】
- **對本專題的用途**：說明亞洲資料中 AC 與 NV 的對比由來已久，同一區域內冷卻模式的效應可能大於區域本身的效應。

**[3.7] Luo, M., de Dear, R., Ji, W., Bin, C., Lin, B., Ouyang, Q., & Zhu, Y. (2016).** The dynamics of thermal comfort expectations: The problem, challenge and impication. *Building and Environment*, 95, 322–329.
DOI: https://doi.org/10.1016/j.buildenv.2015.07.015
- 重點：討論長期熱暴露史（例如習慣空調）如何改變熱舒適「期待」。【未查證：具體數值與結論細節，無法取得摘要】
- **對本專題的用途**：作為「期待／熱歷史」機制的引用，用來解釋為何區域差異可能隨 AC 普及而改變。

**[3.8] Proaño, C., Pasut, W., & Varin, C. (2026).** Cross-Country variations in indoor thermal sensation: A statistical analysis of the ASHRAE Global Thermal Comfort Database II and SCATS databases. SSRN preprint.
DOI: https://doi.org/10.2139/ssrn.6065457（DOI 已由 Crossref 確認；SSRN 頁面拒絕自動存取）
- 重點：相關的碩士論文（Ca' Foscari, 2024/25）以操作溫度、RH、風速、代謝率、衣著與「國家」預測 TSV，發現國家具有顯著差異。【未查證：預印本的實際方法與數值】
- **對本專題的用途**：最新的同類研究，說明「國家／區域效應」是現在仍在研究的問題。我們需要清楚區隔自己的貢獻：區域層級、斜率檢定、量表語意的替代解釋。

**[3.9] Pistore, L., Varin, C., & Pasut, W. (2023).** Development of climate-based thermal comfort ranges from existing data: Analysis of the Smart Controls and thermal comfort (SCATS) database. *Energy and Buildings*, 298, 113509.
DOI: https://doi.org/10.1016/j.enbuild.2023.113509
- 重點：以歐洲 SCATS 資料發展依氣候區分的舒適範圍。【未查證：具體數值，全文頁面 403】
- **對本專題的用途**：作為歐洲內部國家差異的旁證。

## 4. 量表語意的跨語言差異（替代解釋：測量偏誤）

**[4.1] Schweiker, M., Fuchs, X., Becker, S., Shukuya, M., Dovjak, M., Hawighorst, M., & Kolarik, J. (2017).** Challenging the assumptions for thermal sensation scales. *Building Research & Information*, 45(5), 572–589.
DOI: https://doi.org/10.1080/09613218.2016.1183185
- 重點：兩項分析顯示溫度與熱感覺的關係是非線性的，而且依量表類型而異。多數人並不認為量表各類別等距，被視為「舒適」的區間也因人而有很大差異（依摘要）。
- **對本專題的用途**：支持把 TSV 當作**有序類別**（ordinal）分析，而不是等距連續變數。

**[4.2] Schweiker, M., Abdul-Zahra, A., André, M., Al-Atrash, F., Al-Khatri, H., et al. (2019).** The Scales Project, a cross-national dataset on the interpretation of thermal perception scales. *Scientific Data*, 6, 289.
DOI: https://doi.org/10.1038/s41597-019-0272-6 ；PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC6879730 ；metadata: https://doi.org/10.6084/m9.figshare.9805289（資料本體在 OSF，CC0）
- 重點：IEA EBC Annex 69 計畫，共 8,225 名受試者、21 種語言版本、30 國 57 城市（資料中 SurvCity 有 58 個不同值）。受試者要在連續軸上標出各語意錨點（如 "slightly warm"、"warm"）的位置，其中 5,031 份另有室內溫度量測。
- **對本專題的用途**：替代解釋的資料來源；若時間允許，可用來估算各語言 "slightly warm" 錨點的位置差。

**[4.3] Schweiker, M., André, M., Al-Atrash, F., … Zomorodian, Z. S. (2020).** Evaluating assumptions of scales for subjective assessment of thermal environments – Do laypersons perceive them the way, we researchers believe? *Energy and Buildings*, 211, 109761.
DOI: https://doi.org/10.1016/j.enbuild.2020.109761 ；開放全文（CC BY）：https://vbn.aau.dk/ws/files/406031281/1_s2.0_S0378778819314070_main.pdf
- 重點：26 國、21 種語言、8,225 份問卷。只有約 22.0% 的受試者認為熱感覺量表「全部」等距，55.7% 認為「部分」等距，20.7% 認為「都不」等距。潛在類別迴歸在熱感覺量表上找出 6 個詮釋子群，子群與季節有顯著關聯（χ² = 964, df = 25, p < 0.0001），也與居住地氣候有關：**熱帶氣候居民傾向把「cold 至 neutral」視為舒適，溫和／寒冷氣候居民則把「neutral 至 slightly warm」視為舒適**。調查語言對量表詮釋也有統計上顯著的影響。
- **對本專題的用途**：本專題最重要的替代解釋。歐洲受訪者 TSV ≥ 1 的比例較高，可能部分源自 "slightly warm" 一詞在各語言中的語意位置不同，而不全是感覺本身的差異。因此要 (a) 同時分析 thermal preference 或 acceptability 是否呈現相同的區域差異；(b) 在討論中明確說明測量不變性（measurement invariance）的限制。

## 5. 冷卻模式與季節：適應性舒適

**[5.1] de Dear, R. J., & Brager, G. S. (2002).** Thermal comfort in naturally ventilated buildings: revisions to ASHRAE Standard 55. *Energy and Buildings*, 34(6), 549–561.
DOI: https://doi.org/10.1016/S0378-7788(02)00005-1
- 重點：ASHRAE 55 的適應性舒適標準（ACS）以 160 棟建築、21,000 筆資料為基礎，允許 NV 建築在夏季及較暖氣候區採用較高室溫，並以 GIS 評估其在美國的節能潛力。
- **對本專題的用途**：說明冷卻模式（NV vs AC）必須作為控制變數或分層變數。

**[5.2] ASHRAE Standard 55 adaptive model（2010 addendum 等）。**
URL: https://www.ashrae.org/File%20Library/Technical%20Resources/Standards%20and%20Guidelines/Standards%20Addenda/55_2010_a.pdf ；CBE 說明：https://cbe.berkeley.edu/research/adaptive-comfort-model
- 重點：80% 可接受上下限為 0.31·t_pma(out) + 21.3 與 + 14.3 °C，90% 為 + 20.3 與 + 15.3 °C。換算中線為 0.31·t + 17.8 °C，80% 帶寬 ±3.5 K、90% 帶寬 ±2.5 K（這是我們由上下限推算的結果）。適用於盛行平均室外溫度 10–33.5 °C、使用者可控制開窗的 NV 空間。【未查證：最新版 55-2023 條文是否有更動】
- **對本專題的用途**：只作背景；本專題不使用室外溫度（見 methodology 4.5）。

**[5.3] Rupp, R. F., Kim, J., Ghisi, E., & de Dear, R. (2019).** Thermal sensitivity of occupants in different building typologies: The Griffiths Constant is a Variable. *Energy and Buildings*, 200, 11–20.
DOI: https://doi.org/10.1016/j.enbuild.2019.07.048
- 重點：分析約 11,500 筆資料後發現，熱敏感度（每 °C 的 TSV 變化）隨建築類型與通風模式而變；**NV 使用者的敏感度約只有 AC 使用者的一半**，年齡、性別與氣候也有影響。慣用的 Griffiths 常數 0.5/°C 不應視為普適常數。
- **對本專題的用途**：直接支持「斜率可能不同」的假設，也說明斜率差異的檢定必須讓斜率隨冷卻模式改變（加入「室溫 × 冷卻模式」項，或只在 NV 內比較），否則區域效應會和冷卻模式效應混在一起。

**[5.4] Wang et al. (2020)**（見 [3.3]）：NV / 冷房 / 暖房的中性溫度與斜率數值，可作為我們估計值的比較基準。

## 6. 空調設定溫度與節能

**[6.1] Hoyt, T., Arens, E., & Zhang, H. (2015).** Extending air temperature setpoints: Simulated energy savings and design considerations for new and retrofit buildings. *Building and Environment*, 88, 89–96.
DOI: https://doi.org/10.1016/j.buildenv.2014.09.010
- 重點：模擬顯示，在不降低滿意度的前提下，冷房設定點由 22.2 °C 提高到 25 °C，平均節省 29% 冷房能源、27% 總 HVAC 能源；暖房設定點由 21.1 降到 20 °C，可節省 34% 末端暖房能源。要完全實現節能，需要降低 VAV 最小風量。（數值取自摘要與摘錄）
- **對本專題的用途**：把我們的「中性溫度差（°C）」換算成節能潛力的量級。

**[6.2] International Energy Agency (2018).** *The Future of Cooling: Opportunities for energy-efficient air conditioning*. Paris: IEA.
URL: https://www.iea.org/reports/the-future-of-cooling ；全文 PDF：https://iea.blob.core.windows.net/assets/0bb45525-277f-4c9c-8d0c-9c0cb5e7d525/The_Future_of_Cooling.pdf（92 頁，Typeset in France by IEA – May 2018）
- 查證方式：2026-12-03 下載全文 PDF，抽出文字後逐句核對，頁碼為報告印刷頁碼。以下引文皆來自原文。
  - **p. 3（Foreword）**："Using air conditioners and electric fans to stay cool accounts for nearly 20% of the total electricity used in buildings around the world today." ／ "If left unchecked, energy demand from air conditioners will more than triple by 2050, equal to China's electricity demand today."
  - **p. 11（Executive summary）**："There are now about 1.6 billion in use, with over half in just two countries – the People's Republic of China … and the United States." ／ "The lion's share of the projected growth in energy use for space cooling by 2050 comes from the emerging economies, with just three countries – India, China and Indonesia – contributing half of global cooling energy demand growth." ／ "In our Baseline Scenario … energy needs for space cooling will triple by 2050." ／ "Of the 2.8 billion people living in the hottest parts of the world, only 8% currently possess ACs, compared to 90% ownership in the United States and Japan."
  - **p. 12**："Cooling-related energy demand climbs to 3 400 TWh in 2050 – 45% lower than the level in the Baseline Scenario."（Efficient Cooling Scenario）
  - **p. 21**："Of the 1.6 billion ACs in use throughout the world at the end of 2016, over half were in just two …"（基準年為 2016 年底）
  - **p. 20**："… air conditioning takes off in other parts of the world, notably in Asian countries." ／ "Sales continue to grow rapidly in the other main markets – especially India, Indonesia and the Middle East."
  - **p. 59**："The global average rate of household ownership of ACs surges from just over 30% in 2016 to almost two-thirds in 2050." ／ "India sees the biggest growth in absolute terms, followed by … China … Together, these two countries account for around half of the total increase in the household ownership of ACs worldwide, with over 2 billion residential ACs installed in China and India by 2050."
- **「56 億台」與「全球用電 10%」的出處**：這兩個數字**不在報告全文**，出自 IEA 2018-05-14 新聞稿〈Air conditioning use emerges as one of the key drivers of global electricity-demand growth〉（組員從瀏覽器取得全文）：
  - "The global stock of air conditioners in buildings will grow to 5.6 billion by 2050, up from 1.6 billion today – which amounts to 10 new ACs sold every second for the next 30 years"
  - "… about a fifth of the total electricity used in buildings around the world – or 10% of all global electricity consumption today."

  引用時要寫明出處是新聞稿，不是報告本文。基準年依報告為 2016 年底。
- **勘誤已確認（2026-12-03）**：
  - OECD 版 PDF 是勘誤後的修正版（https://www.oecd.org/content/dam/oecd/en/publications/reports/2018/05/the-future-of-cooling_g1g90406/9789264301993-en.pdf），與 IEA 官網 PDF 逐頁比對，差異有兩處：
    - p. 11：年銷量 "more than tripled" → "nearly quadrupled"。
    - p. 27：沙烏地阿拉伯冷氣占總用電 "70%" → "51%"。
  - 「India, China and Indonesia – contributing half of global cooling energy demand growth」**兩版文字相同**，可以引用。
  - 正式引用以 OECD 修正版為準：DOI https://doi.org/10.1787/9789264301993-en。
- **對本專題的用途**：說明冷房設定溫度政策的重要性，以及需求成長集中在亞洲（印度、中國、印尼）。

**[6.2b] Falchetta, G., De Cian, E., Pavanello, F., & Sue Wing, I. (2024).** Inequalities in global residential cooling energy use to 2050. *Nature Communications*, 15, 7874. DOI: https://doi.org/10.1038/s41467-024-52028-8（2024-09-16 發表；開放取用 PMC11405700；本文以 Europe PMC 全文核對）
- **方法**：以多國家戶調查（n = 673,215）訓練統計模型，推估到 2050 年的冷氣普及與用電。
- **全球結果**：
  - 有冷氣的家戶比例從 27% 增加到 41%（各情境範圍 33–48%）。
  - 住宅冷氣用電從 1,220 增加到 1,940 TWh/年，最多約倍增（各情境範圍 1,590–2,377）。
  - 2050 年仍可能有多達 40 億人沒有冷氣。
- **區域原文**：
  - "Such growth is particularly strong in areas with currently low levels of AC penetration, such as South-East Asia (+96 million households, scenario mean), e.g. Indonesia, and Eastern Asia (+41 millions) … sub-Saharan Africa (+72 millions), while it will grow more slowly in Central Europe (+30 millions), North Africa and the Middle East (+24 millions) and portions of Latin America (+33 millions)"
  - "By 2050, new areas with high concentration of demand are projected to emerge in India, Mexico, and East and South-East Asia."
  - "in specific regions, such as East Asia & Pacific, we witness a very rapid growth of AC prevalence and use already in the 2020s"
- **對本專題的用途**：近年、同儕審查的獨立來源，佐證「新增冷氣需求主要在亞洲（東南亞增量最大）」。其方法與資料來源和 IEA 2018 不同，兩者結論一致，可信度更高。卷號 15、文章號 7874 已由 Europe PMC 確認。

**[6.2c] Voswinkel, F., Senat, D., Della Valle, N., D'Angiolini, G., & Callioni, F. (2025, July 28).** Staying cool without overheating the energy system [Commentary]. IEA. https://www.iea.org/commentaries/staying-cool-without-overheating-the-energy-system
- 查證：IEA 網站拒絕自動抓取，組員於 2026-12-03 用瀏覽器開啟並貼上全文，以下為原句。
- "especially in emerging and developing economies, where more than 80% of projected electricity demand for cooling by 2050 is expected to occur."
- "about 3.5 billion people live in regions with high temperatures, yet only about 15% of them own an air conditioner … Across Southeast Asia, for example, the stock of air conditioners is set to increase ninefold between 2020 and 2040 based on today's policy settings. In Indonesia specifically, the share of the population that owns an air conditioning unit is expected to rise from 14% in 2023 to 85% by 2050"
- "Space cooling is now the fastest growing source of energy demand from the buildings sector, rising by almost 4% annually to 2035 under today's policy settings."
- "in India, each 1 °C increase in outdoor temperature in 2024 was associated with a 7 gigawatt (GW) increase in peak electricity demand."
- **與本專題最相關**："In a study on thermal comfort in Singapore, participants reported feeling equally or more comfortable when air conditioners were set to a higher temperature and used in combination with a fan … an air conditioner of average efficiency set to 26 °C in a well-insulated building in Singapore consumes about 30% less energy than one set to 24 °C."（原研究未列出，【未查證：新加坡研究的原始文獻】）
- **對本專題的用途**：
  - 佐證新增冷氣需求集中在新興經濟體與東南亞。
  - 「新加坡受訪者在較高設定溫度下一樣舒適」，正是「亞洲使用者可能不需要那麼冷」的直接案例。
  - 「24 → 26 °C 約省 30%」可作為節能換算的近年參考。

**[6.2d] Vautrin, A., Dou, J., Nordin Furdos, A., & Voswinkel, F. (2026, July 10).** Cooling a hotter world: El Niño meets strong growth in global electricity demand [Commentary]. IEA. https://www.iea.org/commentaries/cooling-a-hotter-world-el-nino-meets-strong-growth-in-global-electricity-demand
- 查證：同上，組員以瀏覽器取得全文。
- 小節標題原文："More air conditioners are being sold than ever before, driven by rising penetration in Asia"
- **與本專題最相關（真實需求）**："Eight countries have introduced measures related to cooling since March 2026. Bangladesh, Cambodia, Malaysia, the Philippines, Singapore and Sri Lanka have set minimum AC temperatures in offices, ranging from 24 °C to 26 °C."
- "Global electricity demand for space cooling has grown by 50% since 2015, rising to around 2 900 terawatt-hours – more than the total electricity demand of the entire European Union. Since 2015, cooling has accounted for 14% of global electricity demand growth"
- "In 2024, amid exceptional heatwaves, global AC shipments reached 200 million units."
- "Nearly 90% of households in Japan and the United States have an air conditioner, while ownership rates remain substantially lower in Southeast Asia and India despite high cooling needs. In China, access to cooling has expanded rapidly, with ownership rising by 50% over the past decade."
- "although cooling demand represents around 10% of annual electricity consumption, it accounts for 30% of peak electricity demand."
- "an AC set at 26 °C combined with a fan can provide the same thermal comfort as an AC alone set at 24 °C, while reducing energy use by around 25%."
- 註：本文所稱 space cooling 不含資料中心（文末註 1）；"shipments" 是出貨量，不等於最終銷售（註 2）。
- **對本專題的用途**：
  - 2026 年亞洲多國以行政命令規定辦公室冷氣最低溫度（24–26 °C），各國數字不同。這直接說明「冷氣該開幾度」是正在發生的政策問題；我們沒有找到這些數字是依當地使用者感受訂定的證據。
  - 「約占年用電 10%、尖峰 30%」可取代 2018 年新聞稿的舊數字。

**[6.2e] 仍未查證**
- IEA〈Space Cooling〉主題頁（https://www.iea.org/energy-system/buildings/cooling）：組員開啟後顯示頁面不存在，已移除，不再引用。先前搜尋摘要中的「2,900 TWh、10%、30%」已由 [6.2d] 原文取代。
- IEA *World Energy Outlook 2026* 的冷氣段落（印度到 2035 年新增約 2 億台）：目前只有印度媒體報導，**不可引用**；若要使用，需取得 WEO 2026 原文與頁碼。

**[6.3] 經濟部能源署（2022-07-25）。** 新聞澄清：九年前即開始輔導營業場所冷氣不低於26度。
URL: https://www.moeaea.gov.tw/ecw/populace/news/News.aspx?kind=9&menu_id=4360&news_id=27127
- 重點：依《能源管理法》第 8 條公告「指定能源用戶應遵行之節約能源規定」。自 2013 年（民國 102 年）起，營業場所的室內冷氣溫度限值為不低於 26 °C（2014 年擴大適用範圍）。經濟部研究報告指出，「90% 以上人員可接受之舒適度且達節能目的之空調溫度，最高可設定在 26~27 °C」，並稱「冷氣溫度每調高 1 °C，可節省冷氣用電 6%」。
- 法規頁：https://www.moeaea.gov.tw/ECW/populace/Law/Content.aspx?menu_id=1063【未逐條查證現行條文】

**[6.4] 經濟部能源署。** 省電36計。
URL: https://www.moeaea.gov.tw/ECW/populace/content/Content.aspx?menu_id=86
- 重點：「冷氣溫度設定範圍以26-28℃為宜，並應裝設自動溫控設備」，並建議搭配電扇，在維持舒適下適度調高溫度。
- **對本專題的用途**：作為台灣政策基準。我們可以把各區域在 26–28 °C 區間的暖感比例，對照這個建議值來討論（例如亞洲使用者在此區間的暖感比例較低，表示政策對亞洲使用者較可行）。

**[6.5] 日本環境省 COOL BIZ（2005 年起）。**
URL: https://ondankataisaku.env.go.jp/decokatsu/coolbiz/archives/2017/sp/article/action_detail_004.html ；https://www.env.go.jp/press/109505.html
- 重點：夏季冷房時「室溫」以 28 °C 為目安。這個數字指室溫而非設定溫度，源自建築物衛生法與事務所衛生基準規則的 17–28 °C 範圍。
- **對本專題的用途**：作為亞洲另一個高設定點政策的對照。

## 7. 統計方法前例

**[7.1] Ballantyne, E. R., Hill, R. K., & Spencer, J. W. (1977).** Probit analysis of thermal sensation assessments. *International Journal of Biometeorology*, 21, 29–43.
DOI: https://doi.org/10.1007/BF01552964（注意：不是 BF01553003）
- 重點：最早將 probit 模型用於熱感覺類別投票的研究之一，用來估計相鄰類別間的溫度閾值。【未查證：摘要細節，出版社頁面需登入】
- **對本專題的用途**：作為對 P(TSV ≥ 1 | T, region) 使用 probit/logit 模型的前例；cumulative probit 等同於「有序類別閾值」模型。

**[7.2] Humphreys, M. A., Nicol, J. F., & Raja, I. A. (2007).** Field studies of indoor thermal comfort and the progress of the adaptive approach. *Advances in Building Energy Research*, 1(1), 55–88.
DOI: https://doi.org/10.1080/17512549.2007.9687269
- 重點：回顧田野研究方法，包括 Griffiths 法：以 T_n = T − TSV/G 推算個別中性溫度，G 常取 0.5/K。【未查證：本文中 G 的確切建議值；G = 0.5/°C 的慣例已由 [5.3] 摘要確認】
- **對本專題的用途**：Griffiths 法可作為補充分析，但 [5.3] 顯示 G 因 NV/AC 而異，所以我們應以估計出的斜率取代固定的 G。

**[7.3] Humphreys, M. A., Rijal, H. B., & Nicol, J. F. (2013).** Updating the adaptive relation between climate and comfort indoors; new insights and an extended database. *Building and Environment*, 63, 40–55.
DOI: https://doi.org/10.1016/j.buildenv.2013.01.024
- 重點：擴充適應性資料庫並更新氣候與舒適溫度的關係。【未查證：具體數值，無法取得摘要】
- **對本專題的用途**：作為適應模型與 Griffiths 法應用的方法引用。

**[7.4] Humphreys, M. A., & Nicol, J. F. (2002).** The validity of ISO-PMV for predicting comfort votes in every-day thermal environments. *Energy and Buildings*, 34(6), 667–684.
DOI: https://doi.org/10.1016/S0378-7788(02)00018-X
- 重點：以田野資料檢驗 PMV 的預測偏誤。【未查證：摘要細節】
- **對本專題的用途**：說明為何直接比較實測 TSV，而不比較 PMV 或 TSV−PMV。

**[7.5] Cheung, T., Schiavon, S., Parkinson, T., Li, P., & Brager, G. (2019).** Analysis of the accuracy on PMV–PPD model using the ASHRAE Global Thermal Comfort Database II. *Building and Environment*, 153, 205–217.
DOI: https://doi.org/10.1016/j.buildenv.2019.01.055
- 重點：PMV 預測實際熱感覺的準確率只有 34%，平均絕對誤差約 1 個量表單位，準確度也隨冷卻策略、建築類型與氣候群而有很大差異。一個只用氣溫的簡單模型反而比 PMV 準確。
- **對本專題的用途**：支持以操作溫度為主要共變數的簡潔模型，並提醒我們 PMV 不能拿來當「相同條件」的控制變數。

**[7.6] Li, P., Parkinson, T., Brager, G., Schiavon, S., Cheung, T., & Froese, T. (2019).** A data-driven approach to defining acceptable temperature ranges in buildings. *Building and Environment*, 153, 302–312.
DOI: https://doi.org/10.1016/j.buildenv.2019.02.020
- 重點：以兩種統計方法從 DB II 推導可接受溫度範圍，得到 7.4–12.2 K，比標準要求的 2–6 K 寬。
- **對本專題的用途**：「以機率模型從投票推估溫度範圍」的方法前例，可以仿照它把區域模型換算成各區域的可接受溫度帶。

**[7.7] Cameron, A. C., Gelbach, J. B., & Miller, D. L. (2008).** Bootstrap-based improvements for inference with clustered errors. *Review of Economics and Statistics*, 90(3), 414–427.
DOI: https://doi.org/10.1162/rest.90.3.414
- 重點：群集數少時，一般的 cluster-robust 標準誤會低估不確定性；以 wild cluster bootstrap 等重抽方法可以改善推論。
- **對本專題的用途**：DB II 的觀測巢套在「研究／建築」內，每個區域的研究數有限（例如大洋洲、非洲），所以主分析以研究為單位做 cluster bootstrap（建築層級作敏感度），求區域差的信賴區間。

**[7.7b] 階層資料的群聚 Bootstrap 與群聚數少時的推論**（2026-12-04 以 Crossref 確認書目）
- Davison, A. C., & Hinkley, D. V. (1997). *Bootstrap Methods and their Application*. Cambridge University Press. DOI: https://doi.org/10.1017/CBO9780511802843 。§3.8 討論階層（多階段）資料的重抽：對最上層單位重抽。【未查證：章節內文，依教科書目錄引用】
- Field, C. A., & Welsh, A. H. (2007). Bootstrapping clustered data. *Journal of the Royal Statistical Society: Series B*, 69(3), 369–390. DOI: https://doi.org/10.1111/j.1467-9868.2007.00593.x
- Ren, S., Lai, H., Tong, W., Aminzadeh, M., Hou, X., & Lai, S. (2010). Nonparametric bootstrapping for hierarchical data. *Journal of Applied Statistics*, 37(9), 1487–1498. DOI: https://doi.org/10.1080/02664760903046102
- MacKinnon, J. G., & Webb, M. D. (2017). Wild bootstrap inference for wildly different cluster sizes. *Journal of Applied Econometrics*, 32(2), 233–254. DOI: https://doi.org/10.1002/jae.2508
- **對本專題的用途**：DB II 是「受訪者 → 建築 → 研究」三層資料，且單一研究可能包含大量小建築（2022 年發表的印度研究有 294 棟，主分析樣本中 234 棟）。依這些文獻，主分析以研究為單位、依地區分層重抽；研究數少（每區 6–9 篇），所以並列逐一剔除研究與建築層級的結果，迴歸係數另以 wild cluster bootstrap 對照。內容摘要依各文獻標題與摘要的一般結論，【未查證：逐篇內文細節】。

**[7.8] 工具：** Schweiker, M. (2016). comf: An R Package for Thermal Comfort Studies. *The R Journal*, 8(2), 341–351. DOI: https://doi.org/10.32614/RJ-2016-050 ；Tartarini, F., & Schiavon, S. (2020). pythermalcomfort: A Python package for thermal comfort research. *SoftwareX*, 12, 100578. DOI: https://doi.org/10.1016/j.softx.2020.100578
- **對本專題的用途**：計算或核對操作溫度時引用。

---

## 對研究設計的啟示

- **區域與建築條件高度共線**（[1.1] 洲別 × 建築類型 × 冷卻模式分布不均；[3.3] 國家與 HVAC 模式、氣候區相關）。所以比較必須在「季節 × 冷卻模式 × 建築類型」分層或配對後進行，或在多變量模型中加入這些變數及其交互作用，並報告各分層的樣本數。
- **截距 vs 斜率要分開檢定**：仿照 [3.3] 的框架，以 OLS 加入「地區 × 操作溫度」交互作用，以斜率差的群聚 Bootstrap CI 對照 0.05 /°C 門檻判斷斜率差異（偏 F 檢定為輔助），地區主效應代表截距平移；以 cumulative logit（ordinal）模型 `logit P(TSV ≤ k) = τ_k − (地區截距 + 地區斜率·T_op + controls)` 作敏感度分析。斜率必須允許隨冷卻模式改變（[5.3]）：methodology RQ4 加入「室溫 × 空調模式」項，並另做只用 NV 建築的斜率比較。
- **TSV 不宜當等距變數**（[4.1]、[4.3]），所以主要估計目標用二元（TSV ≥ 1）logistic 模型的偏暖機率。截距與斜率的比較（RQ3、RQ4）仍用 OLS，以便和文獻的斜率、中性溫度直接比較，並以 ordinal logistic 作敏感度分析；Griffiths 法只用於換算與對照文獻。
- **推論單位是研究／建築，不是個人**：以 cluster bootstrap 求區域差的 CI（[7.7]），並做 leave-one-study-out 分析，確認區域差異不是由單一大型研究驅動（探索結果見 regional_eda 3.2：剔除任何一篇研究後，歐洲 − 亞洲介於 18.2–43.7 個百分點，全樣本 27.9；影響最大的是一篇希臘研究，剔除後升到 43.7）。
- **量表語意的替代解釋**（[4.3]）：如果區域差異只出現在 TSV，但沒出現在 thermal preference 或 acceptability，就比較支持「語意或測量」解釋；若各量表都一致出現，則比較支持真實的感覺或適應差異。可以加入「問卷語言（英語 vs 非英語）」作為共變數來檢驗。
- **政策換算**：把地區截距差換算成「等效溫度差（°C）」= 地區截距差 ÷ 溫度斜率（methodology 的 γ_r / β1），再用 Hoyt et al. [6.1] 與能源署的「每 1 °C 約 6%」[6.3] 粗估節能幅度，並對照台灣 26–28 °C 建議 [6.4]。

## Contribution（本專題的貢獻）

既有文獻已經證實中性溫度會隨氣候、冷卻模式與所得水準改變（[3.3] Wang et al. 2020），也發現亞洲子集的舒適溫度比西方高 1–2 °C（[3.4] Parkinson et al. 2020）。但這些研究有幾個缺口：多半把 TSV 當作連續自變數做反向線性迴歸；「國家」只粗分為高所得與非高所得；採單變量分析，沒有同時控制季節、建築類型與冷卻模式；也沒有把量表語意差異（[4.3]）當作正式的競爭假說來檢驗。本專題 (1) 使用最新的 DB II v2.1（QA 後 41,846 筆，排除中國），以**五大洲區域**為單位，在相近操作溫度與「季節 × 建築類型 × 冷卻模式」條件下比較 TSV；(2) 以 OLS 交互作用模型**分離截距平移與溫度敏感度（斜率）差異**、以 logistic 模型估計標準化偏暖機率，並以依地區分層、以研究為單位的 cluster bootstrap 量化不確定性（建築層級作敏感度）；(3) 用獨立的**中國熱舒適資料集**作外部複製；(4) 以 thermal preference 與問卷語言檢驗「量表語意測量偏誤」這個替代解釋；(5) 把區域差異換算成等效溫度（°C）與節能潛力，並對照台灣能源署 26–28 °C 建議，討論單一空調設定點是否適用於不同背景的使用者。
