# 選修數學甲(上) U3 微分正式發布報告

## 核准來源

- 使用者葉士瑋於 2026-12-22 22:15:59（台灣時間）明確核准 U3 正式上線，message id `Sentinel_a462e5f9f3e481918b38fedf34dd6f51`。
- 使用者葉士瑋於 2026-12-23 00:13:36 授權後續範圍「做完自己判斷 沒問題就合併上線」，message id `Sentinel_164be7b70f048191b4870154dce5d3f5`。本單元沿用 22:15:59 的 U3 核准；合併、推送與重啟依上述授權執行。
- 核准紀錄：`approval_record.json`，approver `admin`。
- 候選 commit `12720d2b0aaf8309730f6f8b37a56e053531cb4c`，隔離整合 commit `dea3b86a2a399fba715091be81f9c89ad8876c83`。
- 已核准候選 bundle 檔 SHA-256 `e94be01aa4b9d7d68152a0c635d97a660edf7daf7b429ba22d57dc8d1bb48d8d`。
- 發布 bundle 檔 SHA-256 `da4203cc7488bd84658517007af25db241e773fd87de7fa947eb5035ea00642b`，proposal revision `393220abe0ef39bb4f7105cc4292b4d425fcdf0b618b767c3c34e956618dbbdf`。
- 晉級登錄 bundle SHA-256 `32f585e8118113f08d177c0fd6ae89b1c15907955aac20ae40980967e29f6b53`，domain `general_high.elective_a1_differentiation`，`approved_by` 為 `admin`。

## 正式教材

- 發布者 longteng，curriculum general，volume 選修數學甲(上)，單元3 微分。
- 經官方 V3 匯入 `/textbook_importer_v3`。第一次請求回傳 409 `general_replacement_confirmation_required`，確認替換後回傳 200。匯入 task `6fd21e39-a33d-485f-9d90-617600ab5209`，Stage 1 READY，61 列，blocked 0，needs_review 0。
- 舊 45 題（ID 2927–2971）替換為 61 題，正式 ID 2102222–2102282。舊 ID 剩餘 0。
- 依 anchor_id 比對，61 筆正式 ID、題幹、解答與 Skill 的差異為 0。正式 anchor 對照 `u03-formal-anchor-id-map.json`，SHA-256 `2203949c61b826d401daf63fc2a17f89e06278aeee5ec438130d709fa3673f12`。
- 正式資料庫總題數 6032→6048，integrity ok。U3 以外的 textbook_examples 內容雜湊不變：`8ee3f6e8250f22c0a6d8f337ecb34fed5843db0c0d99f0eb43503a0de4ceb2a3`。
- 甲上 U1 維持 45 題（2102122–2102166），U2 維持 55 題（2102167–2102221）。U4、U5、U6 維持原有 28、7、34 題。
- 匯入連帶更新 U3 技能順序：`skill_curriculum` 的四個 U3 Skill `display_order` 改為 30001–30004，與 U2 的 20001 起算方式一致。`skills_info.order_index` 為導數與切線 1、導函數與微分公式 2、高階導函數 3、導數的應用 4。
- 學生資料表在發布與公開驗收後，與發布前備份相同：practice_attempts 4822（`aab97244b3d450795add8b048a77a9f40f8e604f933be042b421631a4c1eb04f`）、mistake_logs 0（`4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945`）、student_problem_type_mastery 924（`b608d928daac7cb05335d10b54836db5c94fa071b82fbb8c0e10832fd01e5e8a`）、mistake_notebook_entries 713（`4526e5b70f8d0931d66f0bdda9b74d97c07be3c1251da95982c2c8f32b59d2f2`）。
- 可還原備份：`C:/Users/yehiv/AppData/Local/Temp/mathb-elective-a1-u03-release-20261222/backup/kumon_math_before_elective_a1_u03_release.db`，SHA-256 `8c1c4cc00eff45632f3e80e4806922a24ef74b657b08f0ef6a4af156f194191e`，integrity ok。正式匯入前另存 `production-import/kumon_math_immediately_before_formal_u03_import.db`。
- U3 題圖已放入正式 `uploads/question_assets/general/longteng/選修數學甲上/ch_unknown_單元3_微分/`：進階題17 SHA-256 `0d1e0d42bb69e592e79c9f6e773048c3c1648daecb34e1c99b710b1df2664475`，基礎題9 SHA-256 `b664a59c5b5531185b0ba6b4556d37a503d29ff64bf5bb2c10c4730116d17db1`。
- U3 永久來源檔位於正式 `textbook_import/uploaded_sources/general/選修數學甲(上)/`：DOCX SHA-256 `c932cad5d3c7edd2fc1f90cb9d492bf857cdd75a25f250ab3e218fa134d243e6`，PDF SHA-256 `d4bc729a182946c4e370c2177a9522524ef0d1bb0012740036bbf4ed88c93450`。
- 觀念澄清1–4 的 `notes` 保留修復前原文，其中含 `MATH_PARSE_FAILED`。學生看到的 `problem_text` 已是「錯的打「×」」。例10、例11、隨堂練習10 的 `notes` 保留修復前的合成符號；學生看到的題幹使用 `g\circ f`。公開站回傳的 U3 題面沒有 `MATH_PARSE_FAILED`。

## 發布套件與晉級

- 依正式 ID 重綁後，與已核准候選不同的套件檔為 `candidates/binding.py`、`verified-stage1.json`、`verified_source_pins.json`。題圖檔名隨正式 ID 改為 `2102231-1.png`、`2102278-1.png`，圖檔 SHA-256 不變。
- `configs/gencode_promoted_capabilities.json` 由 47 個 domain 增為 48 個，新增 `general_high.elective_a1_differentiation`。其他 domain 不變。
- 四個 Skill 的 `agent_skills_v3/<skill>` 與 `skills/<skill>.py` 已安裝。舊版 `skills/gh_ApplicationsOfDerivatives.py` 由發布版取代，原檔保存在 `legacy-gh_ApplicationsOfDerivatives.py`。
- `core/elective_a1_u03_candidate_runtime.py` 在晉級登錄的 `approved_by` 為 `admin`、套件名稱相符，且安裝套件檔案雜湊與登錄相符時，於正式環境啟用。
- `.gitattributes` 讓 U3 套件文字檔保持 LF，圖檔標記為 `-text`。

## 各卡三段分母

分母依學習題組計算。學習來源共 40 題，整理成 23 個學習題組。

| Skill | 基礎 | 進階 | 評量 |
| --- | ---: | ---: | ---: |
| 甲.導數與切線 | 2 | 2 | 5 |
| 乙.導函數與微分公式 | 4 | 5 | 6 |
| 丙.高階導函數 | 1 | 1 | 2 |
| 丁.導數的應用 | 4 | 4 | 8 |
| 合計 | 11 | 12 | 21 |

- 來源題數：基礎 20、進階 20、評量 21。
- 章末自我評量共 21 個題位，依習作順序：觀念澄清 4 題各自獨立作答，基礎題 11 題，進階題 6 題。四個 Skill 的評量題位合計同為 21，題源相同。
- 教材組成：例題 20、隨堂練習 20、章末 21。

## 測試

- Python 3.11。正式匯入後的選定回歸範圍：U1、U2、U3 候選與學生端測試、晉級測試、共用助教、手寫、練習版面、Math3A 外部 QA、Math4A U10、答案不洩漏。
- 結果：6 failed，4051 passed，21 skipped。
- U3 候選測試與 U3 學生端測試全部通過，包含正式資料庫 61 題、正常學生路徑依序通過基礎、進階與評量、各來源正答／錯答／漏答判分、章末題序與單題重出、助教提示不計掌握，以及模擬手寫。
- 五項失敗在正式 main 基準 `a26f4211` 的乾淨 worktree 重跑，同樣失敗：
  - `tests/test_elective_a1_u01_student_entries.py::test_released_bundle_records_human_approval`：U1 `__init__.py` 的 LF／CRLF 雜湊差異。
  - `tests/test_ai_tutor_latex_rendering.py::test_practice_page_rounds_and_suggestions_share_tutor_renderer`：模板版本參數與測試期待不同。
  - `tests/test_handwriting_completion_runtime.py::test_wrong_37_then_new_submission_14_regrades_and_advances`。
  - `tests/test_handwriting_recognition_verification.py::test_b4_qa_frontends_hold_uncertain_or_process_revision_before_submitting`。
  - `tests/test_math4a_external_qa_20261222.py::test_promoted_math4a_packages_are_unchanged_from_base`：比較基準 `734ca233` 早於已發布的 U1、U2 套件。
- `tests/test_math4a_u10_release_candidate.py::test_checker_and_exact_reviewed_domain_are_registered`：提交前登錄檔尚未提交而失敗；基準 `a26f4211` 通過。U3 發布提交 `bfd48519` 後重跑通過。同次重跑的兩項 U3 正式資料庫測試也通過，共 3 passed。
- 匯入前的全庫回歸為 1150 failed、16435 passed、529 skipped、203 errors。其中 647 項提到缺少檔案，43 項拒絕以可寫方式開啟正式資料庫。發布 worktree 缺少被 git 忽略的 `reports/gencode_v3_dryrun/` 等執行檔。另有 3 個收集錯誤：`tests/test_core_roundtrip_21sheet_import.py` 的 f-string 語法錯誤，以及數學3A U02、U03 候選測試缺少 `instance/u02_verified_source`、`instance/u03_verified_source` 快照。這些快照在正式 checkout 也不存在。全庫結果不作為 U3 發布判定；判定採用上述選定回歸與基準比較。

## Git 與正式服務

- 發布 commit：`bfd48519560c2055464f7640ca88ca5e99ac3bda`，訊息「Release approved elective mathematics A upper unit 3」。
- 正式 checkout `main` 以 fast-forward 由 `a26f4211` 併入 `bfd48519`，並推送 `a26f4211..bfd48519  main -> main`。`HEAD` 與 `origin/main` 都是 `bfd48519560c2055464f7640ca88ca5e99ac3bda`。
- 正式 checkout 原有的數學4A U06–U08 未提交修改，以及 `reports/import_debug/數學3A_unknown_title_inventory_report.md`、`reports/import_debug/數學4A_unknown_title_inventory_report.md` 均保留，未納入發布提交。
- 測試產生的 `reports/b4_generator_planning/`、`reports/gencode_closed_loop/`、`reports/b2_ch3_math_typography_audit.json` 與 `generated_scripts/live_show_*.py` 未納入發布提交。
- 2026-12-23 00:58:27 以 `run_production.bat` 重啟。cmd PID 11256、`.venv` python PID 22752、實際 Python PID 28700；埠 5000 由 PID 28700 監聽。啟動日誌為 `MathProject production application initialized debug=False database=sqlite` 與 `Serving on http://127.0.0.1:5000`。啟動時 User、Machine 與目前程序的 `MATHPROJECT_DATABASE_URI` 均未設定。cloudflared PID 5140 持續執行。
- 重啟後本機與公開站 `/login` 都回傳 HTTP 200。重啟日誌沒有 `Traceback`、`ownership mismatch`、`failed delivery` 或 `provenance check failed`。

## 公開站驗收

- 網站：`https://mathb.math-adaptive.org`。使用核准測試學生帳號（user id 2806）的登入工作階段，只送出 GET 請求，沒有提交答案。
- 證據：`C:/Users/yehiv/AppData/Local/Temp/mathb-elective-a1-u03-release-20261222/public-acceptance/public-acceptance.json`，SHA-256 `a959b116970576e09e8784ae725bb30baa00149cda04fa390b1c44b0905cf094`。
- 首頁 200，dashboard 200。

| 項目 | U3 | U1 回歸 | U2 回歸 |
| --- | --- | --- | --- |
| 技能頁 | 4/4 HTTP 200，皆含基礎、進階、評量標示 | 4/4 HTTP 200 | 5/5 HTTP 200 |
| 基礎直接取題 | 20/20 | 19/19 | 20/20 |
| 進階直接取題 | 20/20 | 11/11 | 15/15 |
| 評量直接取題 | 21/21 | 15/15 | 20/20 |
| 一般輪替 | 4/4 HTTP 200，題型前綴 `elective_a1_u03_` | 4/4 HTTP 200 | 5/5 HTTP 200 |
| 章末 | 21/21 HTTP 200，來源 ID 與順序相符 | 15/15 | 20/20 |
| 私有答案欄位 | 0 | 0 | 0 |
| 驗收失敗 | 0 | 0 | 0 |

- 章末順序的來源 ID：2102228、2102229、2102250、2102251、2102252、2102253、2102254、2102255、2102256、2102263、2102264、2102277、2102278、2102279、2102280、2102257、2102258、2102230、2102281、2102282、2102231。
- 題圖：直接取題中，基礎題9（2102278）與進階題17（2102231）各附 1 張圖。公開站對這兩張圖的靜態網址回傳 200 `image/png`，內容 SHA-256 分別為 `b664a59c5b5531185b0ba6b4556d37a503d29ff64bf5bb2c10c4730116d17db1` 與 `0d1e0d42bb69e592e79c9f6e773048c3c1648daecb34e1c99b710b1df2664475`，與晉級套件圖檔相同。
- 跨冊回歸：數學4A `gh_ImportantLinearTransformations` 技能頁與題目 200，來源 2102094；章末「單元10 矩陣的應用」200，來源 2102103。數學3A `gh_AreaAndDeterminants` 技能頁與題目 200，來源 2101715；章末「單元10 二元一次聯立方程式」200，來源 2101700。甲上 U2 `gh_FunctionConcept` 與章末第 1 題皆為 200。
- 驗收前後四張學生資料表相同。

## SOP §6 逐項紀錄

| # | 項目 | 結果 | 證據 |
| --- | --- | --- | --- |
| 1 | 正常學生路徑的基礎、進階、評量 | PASS（隔離測試學生） | `tests/test_elective_a1_u03_student_entries.py::test_normal_skill_entry_starts_at_basic_stage`、`::test_normal_path_progresses_through_basic_advanced_and_assessment`。公開站以 GET 確認四個 Skill 的一般輪替。公開站未送出答案。 |
| 2 | AI 助教與掌握 | PASS | `::test_tutor_hints_do_not_reveal_answers_and_assisted_answer_does_not_master` |
| 3 | 多欄、表格與矩陣 | PASS | `::test_absolute_value_types_and_linear_estimate_difference_on_student_path`、`::test_handwriting_text_with_labels_maps_to_fields`、候選測試 `test_linear_estimate_four_answers_and_difference_field`、`test_multi_choice_and_true_false` |
| 4 | 數學鍵盤與裝置 | 鍵盤 PASS；裝置視窗 NOT_TESTED | `::test_keyboard_first_page_contains_derivative_symbols`。桌機、手機 390×844、平板 1024×768 與實體裝置未在瀏覽器逐一操作。 |
| 5 | 公式、回饋與答案等價 | PASS（自動化）；瀏覽器視覺 NOT_TESTED | `::test_all_sources_grade_correct_wrong_and_missing`、候選測試的獨立答案與等價判定、`tests/test_practice_student_payload_no_answer_leak.py`。公開站題面沒有 `MATH_PARSE_FAILED`。 |
| 6 | 配圖與手寫 | 題圖 PASS；模擬手寫 PASS；真實 OCR NOT_TESTED | 公開站兩張題圖與套件雜湊相同。`::test_simulated_handwriting_recognition_grades_multipart_and_wrong` 為模擬辨識。未呼叫真實辨識模型，避免增加付費額度。 |
| 7 | 章末自我評量 | PASS | `::test_chapter_order_denominator_and_regeneration`；公開站 21/21 題位順序相符。 |
| 8 | 教材來源與數學驗算 | PASS | 61 筆 anchor、題幹與解答與隔離候選相符。候選測試 `test_twenty_seeds_grading_and_original_retention`、`test_original_answers_match_independent_calculation`。 |
| 9 | 同名快照、promoted hash 與候選版本 | PASS | 安裝套件檔案雜湊與晉級登錄相符，`test_released_bundle_records_human_approval` 通過。Math4A 相對舊基準的比較測試在發布前基準已失敗。 |

## 未測與後續

- 裝置版面、瀏覽器公式視覺檢查與真實手寫辨識未測。
- 整冊 Antigravity 獨立 QA 由 Dot 協調，本報告不代表該項 QA。
- 本次發布只包含甲上 U3。甲上 U4–U6 與甲下 U1–U7 不在本提交內。
