# Math4A 單元08 三元一次聯立方程式：Gencode V3 與標準正式包候選

狀態：`review_candidate_not_released`。人工審核：`not_approved`。本文件供 Dot 獨立驗收，不代表核准、Promotion 或正式發布。

分支：`work/math4a-u08-cursor`，基準為 Stage 1 提交 `450b75c2`。沒有合併、push、部署、重啟正式服務或讀寫正式資料庫。

## 來源

- 唯一正式來源快照：`instance/u08_verified_source/verified-stage1.json`
- SHA-256：`e808384dcefc4f74a4dace9f3b23f7e9ac0a077d855d58c214b7c8fc9fa481dc`
- 範圍：curriculum `general`、volume `數學4A`、chapter `單元8 三元一次聯立方程式`、section `8.三元一次聯立方程式`
- 31 個來源：10 例題、11 隨堂練習、3 個觀念澄清是非題、7 習題。章末共 10 題，順序為 TF1–3，再接 Q1–7。
- 1 張題圖：例題5，`2102004-1.png`，SHA-256 `91ba9d9ccc817b74b45567d7004343c701eb091cccd57dc180e1e94adabdc9cf`。圖上價格為單球 30 元、雙球 50 元、三球 60 元。
- 釘選檔：`core/domain/promoted/math4a_u08_linear_systems/verified_source_pins.json`。

快照與圖片位於被 git 忽略的 `instance/`，不納入提交。

## 各 Skill 的分母

| Skill | 來源數 | 學習題型 | 基礎 | 進階 | 章末評量題位 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `gh_AdditionSubtractionEliminationMethod` | 15 | 7 | 3 | 4 | 5 |
| `gh_GaussianElimination` | 16 | 8 | 4 | 4 | 5 |

學習題型即掌握分母。章末評量不計入掌握分母，也不計卷分。學生端維持基礎、進階、評量三個階段。

不同問法使用不同 operation，共 25 個，前綴為 `m4a_u08_`。唯一解、無解、無窮多組解各自獨立；依參數討論解的情形與反求使無窮多組解成立的參數分開；方程式轉矩陣與矩陣轉方程式同在隨堂練習6 的兩個方向，各自評分。向量線性組合的表示式與係數分屬例題10、隨堂練習11。

`configs/gencode_promoted_capabilities.json` 沒有修改，單元08 domain 未登錄。

## 章末 10 題

| 位置 | 教材題號 | 來源 ID | 原題答案 |
| ---: | --- | ---: | --- |
| 1 | 觀念澄清1 | 2102010 | ○ |
| 2 | 觀念澄清2 | 2102011 | × |
| 3 | 觀念澄清3 | 2102026 | ○ |
| 4 | 基礎題1 | 2102012 | (1) (1, 2, 3)；(2) 無解；(3) (−2−2t/3, 2−2t/3, t)，t∈ℝ |
| 5 | 基礎題2 | 2102013 | a=1，b=1，c=6 |
| 6 | 基礎題3 | 2102027 | (1) (1, 1, 2)；(2) 無解 |
| 7 | 基礎題4 | 2102028 | k=5 |
| 8 | 進階題5 | 2102029 | a=2，b=1；第二列滿足 a=y+z |
| 9 | 進階題6 | 2102030 | a=−1，b=9 |
| 10 | 進階題7 | 2102014 | 20 天；甲、乙、丙每天 1200、600、200 支 |

章末單題換題只更換目前題位，來源不變。

## 原題與變題

- seed 0 保留教材原題。
- 31 個來源都提供變題，沒有固定原題的來源。
- 例題5 的變題沿用原價目圖，價格維持 30、50、60 元，只變動球數、人數與收入，人數為非負整數。原題答案為 (19, 12, 19)。
- 進階題7 的變題使用正整數的每日產量與正整數天數。
- 隨堂練習6 使用原生作答表。第一個方向由三個方程式逐列寫出增廣矩陣，答案為 [3, −2, 1, 2]、[5, 2, −1, 6]、[1, 0, 1, 4]。第二個方向由矩陣寫出方程式，答案為 x−2y+5z=7、2x+y=4、3y−z=−6。零係數保留在題面與答案中。作答格不預填答案。欄位標題依教材用語，列為 row、行為 column。
- 例題6 答案為 1/6、1/2、1/3。
- 例題9：a=1 時有無窮多組解，參數式為 5−9t、−1+4t、t；a≠1 時無解。變題的參數欄位標籤不顯示臨界值。

## 判分

- 解聯立方程式的題目有「解的情形」選單，可選「無解」。座標欄填寫「無解」也接受。
- 無窮多組解要求 x、y、z 的完整參數式，題面標明 t∈ℝ。同一條解直線的非零重參數可接受，包括平移參數與更換參數名稱。單一解點、方向為零、座標不符、參數不一致、不完整的參數式及限制參數範圍的寫法均拒絕。
- 只寫解的類型不能通過需要座標的題目。
- 基礎題1 的三個小題與基礎題3 的兩個小題全部評分。
- 方程式欄接受非零倍數的等價方程式。
- 漏填欄位記為 `missing_part`，填錯的表格格記為 `incorrect`。
- 參數式與方程式使用既有的安全數學解析器，以 `fractions.Fraction` 與列簡化計算秩。沒有加入直接 `eval`、`exec` 或 `sympify`。

## 提示、鍵盤與畫面

每題有三個第一步提示，由提示端點依序回傳。提示說明方法，不寫出答案。隨堂練習6 的第二個提示原本含數字 0，會被防洩答檢查換成通用文字，已改寫為不含該數字的說明。

可填寫的題目在動態鍵盤第一面提供 `x`、`y`、`z`、`t`、`/`、`-`、`=`、`+`。

例題5 的原圖位於可手寫的題幹層。作答表在窄螢幕可橫向捲動；方程式作答格使用寬輸入框。多欄作答在手機寬度會換行。

## 標準正式包 recipe

1. 確認快照雜湊為 `e808384dcefc4f74a4dace9f3b23f7e9ac0a077d855d58c214b7c8fc9fa481dc`。
2. `.gitattributes` 對 `core/domain/promoted/math4a_u08_linear_systems/**` 設定 `text eol=lf`。
3. 在 checkout 之外建立未核准 bundle：

   ```powershell
   python scripts/build_math4a_u08_release_bundle.py --bundle "$env:TEMP\mathb-4a-u08-inspect\release-bundle" --reviewed-commit 450b75c2
   ```

4. Manifest 與 wrapper 樣板位於 `reports/math4a_unit08_release_candidate/manifest_templates/`。狀態為 `manifest_template_not_installed`，人工審核為 `not_approved`。兩個 Skill 的 component 數為 15、16，合計 31。已安裝的 wrapper 沒有變更。
5. `core/gencode/checker_registry.py` 登錄 `math4a_u08_verified_answer_checker`。登錄 checker 不會啟用 domain。

標準 preflight 結果為未通過，阻擋項目只有兩項人工審核：

- `human_review_not_approved`
- `approved_revision_mismatch`

Bundle 包含 25 個 operation、62 個 smoke case 與 2 個 Skill 綁定。審核狀態為 `not_approved`。發布設定維持 `review_candidate_not_released`。

## 逐類測試

| 類別 | 結果 |
| --- | --- |
| 單元08 候選 `tests/test_math4a_u08_candidate.py` | PASS，10 項 |
| 單元08 發布候選 `tests/test_math4a_u08_release_candidate.py` | PASS |
| 單元08 學生入口 `tests/test_math4a_u08_student_entries.py` | PASS |
| 單元08 Stage 1 審核 | PASS |
| 單元07 發布候選、單元07 學生入口、單元06 學生入口 | PASS |
| 合併執行上述測試 | 46 passed，22 skipped |
| 單元07 候選 `tests/test_math4a_u07_candidate.py` | 1 failed：工作目錄中的單元07 `binding.py` 為 CRLF。本次沒有修改該檔 |
| `git diff --check` | PASS |
| registry 檔案與 HEAD 比較 | 無差異 |

40 個 seed 的檢查涵蓋 31 個來源的標準答案、矩陣秩與解的類型、等價完整解族的非零重參數、隨堂練習6 的零係數、例題5 的人數與價目，以及進階題7 的整數產量與天數。學生入口以暫時 SQLite 檢查 31 題的題目資料、提示、鍵盤、圖檔、表格、送出判分、章末順序與掌握紀錄。

## 未測項目

- 沒有在瀏覽器開啟手機與平板畫面。排版依既有 CSS 與學生入口回傳的表格資料檢查。
- 沒有執行正式發布、Promotion 或 verify-live。
- 沒有讀寫正式資料庫。

## 結案六項

1. 教材 Stage 1：正式 Stage 1 已完成，提交為 `450b75c2`。快照雜湊與指定值一致，共 31 列、1 張已核題圖。Stage 1 審核測試通過。
2. 原題完整性與 Fallback：31 個來源的 seed 0 保留教材原題，且都提供變題。例題5 的變題保留原圖價格。§0.2.1 的缺圖檢查與執行失敗退回原題仍是 IMPLEMENTATION_GAP。本單元候選來源沒有缺圖題。
3. Gencode V3 已核准的覆蓋範圍：沒有已核准的單元08 Gencode V3。候選保留全部 31 個來源。
4. 未通過題型及原因：沒有不評分的來源。未核准 bundle 的阻擋項目只有 `human_review_not_approved` 與 `approved_revision_mismatch`。
5. 教師人工審核：`not_approved`，等待 Dot 獨立驗收。
6. 正式發布及學生端狀態：未發布。registry 保持未啟用，manifest 與 wrapper 沒有寫入正式位置，沒有執行 verify-live。正式服務不需要因本候選重啟；若日後正式啟用，再由管理者決定重啟。

提交不包含教材 PDF、DOCX、圖檔、資料庫、快照或憑證。

## 獨立驗收補修

首次測試發現第4題少數版本的係數行列式恒為0，不能只由無解确定 k。限制前兩列的 x、y 係數子式非零，讓行列式隨 k 變動；第6題的 a、b 皆隨題，並讓觀念第1、2題的答案不固定。

實際 Chromium 曾在第1、3題選無解後仍阻擋提交。限定本單元修正：隱藏及不送出無解分支的三欄，填完有解坐標可不必再選「有解」。修正後真瀏覽器確認第1題完整等價解族判對、單點判錯、少答被擋，第3題可送唯一解＋無解。S6 15 個原生欄位錯漏擋、等價方程能過；E5原題與變題沿用同一經核價目圖背景。手機390 DPR3和平板1024 DPR2是模擬，沒有真機。

由可見題幹獨立驗算章末 10 題各100 seeds：1,000/1,000 通過。候選待正式能力包擬真與發佈。
