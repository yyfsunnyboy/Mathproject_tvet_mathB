# 普高數學二第 10–12 單元｜隔離學生端預覽

- 驗收：`python -m pytest -q tests/test_gh_math2_late_isolated_chapters.py`。測試建立只含教材的獨立 SQLite，再於另一個暫存資料庫建立測試帳號與 Skill 卡，才開啟 `MATHPROJECT_MATH2_ISOLATED_PREVIEW=1`。不讀任何正式學生紀錄。
- 啟動前重建題庫驗證：`python reports/gh_math2_unit11_backfill/build_isolated_student_catalog.py instance/kumon_math.db`。此條命令用唯讀模式讀快照，暫存題庫含原 89 列及 38 新列，驗完即刪；如果要留用教材存檔，加 `--keep-temp-catalog <OS暫存資料夾>/math2-late-preview-catalog.db`。禁止使用已存在的檔案；這只是教材表，不是完整 Flask 資料庫。
- 52 個章末題位：11、19、22。單元 10 四則觀念澄清共用書上一個原題位置；單元 11 Q1、Q8 各把兩列合為一題，另外 10 個章末補題接在正確題號。28 個新增隨堂題位可由對應 Skill 的指定原題入口進入。
- 本批僅「教材原題／不自動評分」，不計掌握度；舊題缺少的必要圖以提示代替，不給缺條件題。單元 12 隨堂 9 驗證原書商標裁圖雜湊後供頁面用，不公開整份教師版。未驗真實瀏覽器、手寫或生成變題，不得當成正式班級可用題庫。
