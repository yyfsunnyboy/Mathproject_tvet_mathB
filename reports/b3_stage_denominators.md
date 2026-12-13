# B3 各技能三階段分母（隔離版）

目前程式／隔離基準為 373 個元件、34 張卡、173 個題型。每個 Skill 與實際 `problem_type_id` 的組合只算一次。此表不代表正式站已部署，也未寫入正式資料庫。

| 章 | 基礎 | 進階 | 評量 | 合計 | 證據 |
|---|---:|---:|---:|---:|---|
| 1 | 20 | 3 | 13 | 36 | 核對歷史教材題源標籤 |
| 2 | 18 | 3 | 13 | 34 | 核對歷史教材題源標籤 |
| 3 | 17 | 2 | 15 | 34 | 程式標籤暫算，待教材原件或正式 SQLite 備份核對 |
| 4 | 38 | 5 | 26 | 69 | 兩個六小題填答已依教師提供原頁恢復，其餘仍以可用來源標籤核對 |
| **合計** | **93** | **13** | **67** | **173** | 隔離基準；不是正式站實測 |

同型題若同時出現在前面的教材練習與後面的自評，採最早有來源佐證的階段，不重複計數。例如 #11949 是進階習題，#11954、#11955 是同一單選型的自我評量，所以該型算進階一次。四選一不推斷為統測。

第 3、4 章仍有待對原頁的題型；其中 11 型來源等級優先待核。第 4 章新增兩型，是恢復 #12162、#12212 的獨立填答，不是把每個空格各算一型。#12160 由指數方程式回到指數函數的圖形，不增加全冊題型數。#12069 基礎、#12075 進階，同一選擇題型以較早階段計一次。

| 章 | Skill 代碼（省略 vh_數學B3_） | 基礎 | 進階 | 評量 | 合計 | 待複核 |
|---|---|---:|---:|---:|---:|---:|
| 1 | SubSection_1_1_1 | 1 | 0 | 0 | 1 | 0 |
| 1 | SubSection_1_1_2 | 3 | 0 | 4 | 7 | 0 |
| 1 | SubSection_1_1_3 | 1 | 0 | 0 | 1 | 0 |
| 1 | SubSection_1_1_4 | 1 | 0 | 0 | 1 | 0 |
| 1 | SubSection_1_1_5 | 3 | 1 | 4 | 8 | 0 |
| 1 | SubSection_1_2_1 | 6 | 2 | 2 | 10 | 0 |
| 1 | SubSection_1_2_2 | 2 | 0 | 1 | 3 | 0 |
| 1 | SubSection_1_2_3 | 1 | 0 | 0 | 1 | 0 |
| 1 | SubSection_1_2_4 | 2 | 0 | 2 | 4 | 0 |
| 2 | SubSection_2_1_1 | 6 | 2 | 3 | 11 | 0 |
| 2 | SubSection_2_1_2 | 2 | 0 | 3 | 5 | 0 |
| 2 | SubSection_2_2_1 | 0 | 0 | 1 | 1 | 0 |
| 2 | SubSection_2_2_2 | 5 | 0 | 2 | 7 | 0 |
| 2 | SubSection_2_2_3 | 3 | 0 | 2 | 5 | 0 |
| 2 | SubSection_2_2_4 | 2 | 1 | 2 | 5 | 0 |
| 3 | PlainHeading_3_2_2 | 0 | 0 | 2 | 2 | 2 |
| 3 | PlainHeading_3_2_3 | 2 | 1 | 0 | 3 | 3 |
| 3 | PlainHeading_3_2_4 | 2 | 0 | 2 | 4 | 4 |
| 3 | SubSection_3_1_2 | 4 | 0 | 4 | 8 | 8 |
| 3 | SubSection_3_1_3 | 3 | 1 | 2 | 6 | 6 |
| 3 | SubSection_3_3_1 | 4 | 0 | 2 | 6 | 6 |
| 3 | SubSection_3_3_3 | 1 | 0 | 1 | 2 | 2 |
| 3 | SubSection_3_3_4 | 1 | 0 | 2 | 3 | 3 |
| 4 | SubSection_4_1_1 | 1 | 1 | 1 | 3 | 3 |
| 4 | SubSection_4_1_2 | 3 | 0 | 0 | 3 | 3 |
| 4 | SubSection_4_1_3 | 2 | 1 | 3 | 6 | 6 |
| 4 | SubSection_4_2_1 | 4 | 1 | 2 | 7 | 7 |
| 4 | SubSection_4_2_2 | 4 | 0 | 3 | 7 | 7 |
| 4 | SubSection_4_3_1 | 2 | 0 | 1 | 3 | 3 |
| 4 | SubSection_4_3_2 | 7 | 1 | 7 | 15 | 15 |
| 4 | SubSection_4_4_1 | 4 | 0 | 2 | 6 | 6 |
| 4 | SubSection_4_4_2 | 4 | 1 | 3 | 8 | 8 |
| 4 | SubSection_4_5_1 | 1 | 0 | 1 | 2 | 2 |
| 4 | SubSection_4_5_3 | 6 | 0 | 3 | 9 | 9 |

## 來源等級優先複核

| 題型 | 尚需確認的教材題號 | 暫定階段 |
|---|---|---|
| system_abs_pair | 12057 | 基礎 |
| system_continued_ratio | 12062 | 基礎 |
| feasible_area | 12104 | 基礎 |
| integer_points_count | 12101 | 基礎 |
| exp_fill_integer_exponent | 12137 | 基礎 |
| exp_zero_negative_eval | 12138 | 基礎 |
| exp_equation_factor_common | 12167 | 基礎 |
| log_domain_validity_choice | 12188 | 基礎 |
| log_equation_quadratic_arg | 12215 | 基礎 |
| log_equation_solve_base | 12216 | 基礎 |
| log_characteristic_rule | 12241 | 基礎 |

## 重製與檢查

- `python -m scripts.audit_b3_stage_denominators --types B3題型.tsv --skills B3分母.tsv`
- 有新版 SQLite 備份時可加 `--db <備份路徑>`。只讀 B3 題庫來源欄位；來源需同 Skill 才採計，不讀學生紀錄。
- `python -m unittest discover -s tests -p test_b3_stage_denominator_audit.py`：4 項通過，包含階段去重、來源與作答方式分離、備份唯讀與原技能歸屬，以及暫定項明確標記。
- 本批只增加可重現的分母盤點；尚未啟用正式掌握制，未測正式站或 iPad 實機，不以此取代既有放行條件。
