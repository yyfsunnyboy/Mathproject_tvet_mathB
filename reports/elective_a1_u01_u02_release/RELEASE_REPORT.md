# 選修數學甲(上) U1、U2 正式發布報告

## 核准來源

- 專案擁有者葉士瑋於 2026-12-22 20:19（台灣時間）在原聊天室回覆「正式上線核准」。
- 對象：已完成隔離驗收的甲上 U1 數列的極限與無窮等比級數（45 題）、U2 函數與函數的極限（55 題）。
- 核准紀錄：approver `admin`，`approved_at` `2026-12-22T20:19:00+08:00`，message id `Sentinel_be491b9aec208191a750027f119e8477`。
- 紀錄檔：`approval_record.json`、`u01/promotion_bundle.json`、`u02/promotion_bundle.json`。

| 單元 | 已核對候選 commit | 已核對候選 bundle 檔 SHA-256 | 候選 proposal_revision | 發布 proposal_revision | 核准 bundle 檔 SHA-256 | 晉級登錄 bundle_sha256 |
|---|---|---|---|---|---|---|
| U1 | `f6b986f11cad724ad59e4d74df9739f5a134f63a`（r3） | `9E52C976B8AFA69EE9E5E157C048DB246895EF05A8C5C7BB7695BE00F261F4EC` | `8cb1b75b510eb0f1dacf1b8e7706d50aa008a00bf1e96367f3a7a405503ddcb2` | `8dbd5ef994d3480411e66219a51cfbe317d06d89a2c7d285861337e8466ba7f5` | `D767D7E4E9F60FED8E061F664231EDE0D4A1FB77530D5B673493D162F5C76BCA` | `61da6f55ec90be9166a29201ff177bd2fffef62bf6f51a397008156f8db301d7` |
| U2 | `409ce6a315151b7f2e93ec09f36e64c70ecc5aff`（r2） | `8E1960561BAA6F4FC4E6CBDD09679783AFAA5BB24581F3A3B341E83A1F03CF22` | `b595455e12fcb61f6cffb8818fdb4ca3cad24024961e4c7b70803feba931cb25` | `dda0d47e804dc1d63739198b4a69f8bc55a11c65825c95b8d2f0e851ac7832e3` | `48E02B3E1746593DB85C6679F7F7C81480E7EF8FC427F2A538DEAB8BAEBEE694` | `4f0e9416d3de48ddd809b8637098cd4042c19e5c4aa07624ea96e786cadf33b1` |

## 正式教材

- 發布者 longteng，curriculum general，volume 選修數學甲(上)。
- U1：正式 45 題，ID 2102122–2102166。依 anchor_id 比對，45 筆 ID 與內容皆與隔離候選相同。
- U2：經官方 V3 匯入 `/textbook_importer_v3`，以替換確認流程將舊 50 題（ID 2877–2926）替換為 55 題，正式 ID 2102167–2102221。舊 ID 剩餘 0。匯入 task `6c691850-4bbc-42c3-8b0b-b829d00191b2`，Stage 1 READY，blocked 0。
- U2 的 55 個 anchor 與隔離候選相同；題幹 SHA-256 55/55、解答 SHA-256 55/55 與隔離候選相同。29 筆正式 ID 與隔離 ID 不同，對應表為 `u02-formal-anchor-id-map.json`（SHA-256 `B1A1124282998D902AAC56CF9EEEE49C85A7309A1AEF93184E66BE21DA253CFB`）。
- U2 有兩筆 `source_paragraph` 與隔離候選不同：觀念澄清2 為「函數的運算」，進階題16 為「函數的極限」。兩筆最終 skill 分別為 `gh_FunctionOperations`、`gh_PropertiesOfLimits`，與候選相同。
- 匯入連帶更新 U2 技能中繼資料：`gh_ContinuousFunctions.order_index` 1→5；`gh_FunctionConcept` 的 `skill_ch_name` 為「函數的概念」，category 為「2.函數與函數的極限」。
- 正式資料庫總題數 6027→6032，integrity ok。U2 以外的 textbook_examples 內容雜湊不變。
- 學生資料表在匯入前後相同：practice_attempts 4822（`1868b6ab…c567`）、mistake_logs 0、student_problem_type_mastery 924（`87672b57…0825`）、mistake_notebook_entries 713（`73fb3db7…e1c2`）。
- 可還原備份：`C:/Users/yehiv/AppData/Local/Temp/mathb-elective-a1-release-20261222/backup/kumon_math_before_elective_a1_u01_u02_release.db`，SHA-256 `B6C3E6A1F0CA86497DC0F128C0813D3E89B331D9D24D7E42CF1E4070C694CAED`，以 SQLite backup API 建立並包含 WAL 內容，integrity ok。晉級前登錄檔備份 SHA-256 `AE47AAF9F1FDCE83449BF35B8F3EEFDD1AC02B41F23B7ADD2B028B1C4130312C`。
- U2 永久來源檔已放入正式 `textbook_import/uploaded_sources/general/選修數學甲(上)/`：DOCX SHA-256 `27B21210F1872B3C59143F8A41B52A73397D2351C823A757E64EBABE218360CA`，PDF SHA-256 `FF2E7181905585CD69629712EDB2F986435ADA7A6177211730455CE5ABAC2202`，來源紀錄 JSON SHA-256 `BAE766BEDE10574A29D42FC11113D2881503D84077CA5212C2E0DC4B754350EB`。

## 發布套件相對已核對候選的變更

1. U2 正式 ID 重綁：依 anchor_id 將快照、來源 pin、coverage 與 smoke case 的 29 筆 ID 改為正式 ID；基礎題2 圖檔名稱由 `2102177-1.png` 改為 `2102176-1.png`，圖檔 SHA-256 不變（`37975f32ef238ec6c7a259c48e4f688a66a2e728dc21646386cd3934e21a0fcc`）。
2. 晉級 Gate 的 seed 中繼資料修正：晉級後驗證要求同一 operation 重複產生的輸出完全相同。候選的變題快取在重複呼叫時回傳內部嘗試用的 seed，導致 `operation_not_deterministic`。U1、U2 的 `candidates/source_contracts.py` 改為在快取命中時回報請求的 seed。
3. U2 的 Python 3.11 相容修正：`run_production.bat` 使用 `.venv` 的 Python 3.11。U2 r2 的 `candidates/source_contracts.py` 有 24 處 f-string 運算式含反斜線，Python 3.11 無法載入。這些運算式已改寫為等價的 `str.format`。
4. 正式模式啟用：`core/elective_a1_u01_candidate_runtime.py`、`core/elective_a1_u02_candidate_runtime.py` 在晉級登錄的 `approved_by` 為 `admin` 且安裝套件檔案雜湊與登錄相符時，於正式環境啟用；`core/practice_type_mastery.py` 的 U2 自學完成判斷改用同一啟用條件。

第 2、3 項超出 ID 映射，屬於發布 Gate 與正式執行環境所需的程式修正，revision 因此改變。出題內容比對：

- U1：45 個來源各 20 個 seed，正向與重複共 1800 次出題，除 seed 欄位外的題目、答案與其他欄位差異為 0。
- U2：55 個來源各 20 個 seed，正向與重複共 2200 次出題；以 Python 3.11 執行發布版，與以 Python 3.14 執行 r2 相比，除 seed 欄位外差異為 0。

## 晉級

- 隔離晉級演練：U1、U2 均通過晉級後驗證；演練登錄只新增這兩個 domain，其他 domain 不變。
- 發布分支晉級：`configs/gencode_promoted_capabilities.json` 由 45 個 domain 增為 47 個，新增 `general_high.elective_a1_sequence_limits` 與 `general_high.elective_a1_function_limits`，兩者 `approved_by` 為 `admin`。登錄檔 SHA-256 `74E0141368B4782B184E530BD6C35F1D0FCA72D53A5CDDE795B6E59345B30858`，與演練結果相同。
- 九個 Skill 的 `agent_skills_v3/<skill>` 與 `skills/<skill>.py` 已安裝：U1 四個、U2 五個。U2 元件 ID 使用正式 ID。
- `.gitattributes` 讓兩個套件的文字檔保持 LF，圖檔標記為 `-text`，避免 PNG 位元組被換行轉換。

## 測試（Python 3.11，測試資料庫為正式資料庫的一致性副本）

- 範圍：U1、U2 候選與學生端測試、晉級測試、共用助教、手寫、練習版面、Math3A 外部 QA、Math4A U10、跨冊候選 Gate。
- 結果：2516 passed，18 skipped，2 failed。
- `tests/test_ai_tutor_latex_rendering.py::test_practice_page_rounds_and_suggestions_share_tutor_renderer`：測試期待 `math_display_normalizer.js` 的版本參數 `tutor-math-1`，main `c8c94508` 的 `templates/index.html` 已是 `math2-reference-2`，屬於既有失敗。
- `tests/test_math4a_u10_release_candidate.py::test_checker_and_exact_reviewed_domain_are_registered`：測試要求晉級登錄檔與 HEAD 無差異；本次晉級在提交前修改了登錄檔。
- 原候選測試中要求「候選未核准」及「正式資料庫仍為舊 50 題」的四項斷言，已改為核對正式核准紀錄、正式 ID 對應與正式 U2 的 55 題。

## 範圍

- 本次只包含 U1、U2 候選、對應的共用學生端整合與發布紀錄。U3 微分沒有提交內容，未納入。
