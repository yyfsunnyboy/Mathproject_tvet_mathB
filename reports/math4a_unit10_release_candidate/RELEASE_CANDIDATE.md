# Math4A 單元10 矩陣的應用：Gencode V3 與標準正式包候選

狀態：`review_candidate_not_released`。人工審核：`not_approved`。本文件供 Dot 獨立驗收，不代表核准、Promotion 或正式發布。

分支：`work/math4a-u10-cursor`，基準為 Stage 1 提交 `8a9a265a`。沒有合併、push、部署、重啟服務或讀寫正式資料庫。隔離候選只在測試模式、指定旗標與暫存目錄中的 `u10-candidate-runtime.sqlite` 啟用。

## 來源

- 唯一正式來源快照：`instance/u10_verified_source/verified-stage1.json`
- SHA-256：`ddfb4dc435668a5218878f7984fcbe8c1e3f3e8aab942c0cc3cd562fff85ca52`
- 範圍：curriculum `general`、volume `數學4A`、chapter `單元10 矩陣的應用`、section `10.矩陣的應用`
- 37 個來源：12 例題、10 隨堂練習、4 個觀念澄清是非題、11 習題。章末共 15 題，順序為觀念澄清 1–4，再接基礎題 1–7 與進階題 8–11。
- 四張釘選 PNG：

| 來源 | 檔案 | SHA-256 |
| --- | --- | --- |
| 隨堂練習4 | `2102099-1.png` | `9eff5b1985169c230108858a2baef28f5f3fee14ea5fd299857fc1a1227a538d` |
| 隨堂練習5 | `2102100-1.png` | `f0f0bbbd6c3f0b079f07c151b6631685d4feb2aabadd539d176ea370327a6512` |
| 隨堂練習6 | `2102101-1.png` | `56b79a4d06494d9d347cfb2301477881063ac08ef5aa2bd48f5309e478b22d73` |
| 進階題10 | `2102108-1.png` | `15007d7ffcc3cc1b19132c730e0053052d096c1bcf3170080cec3c84e89d00b0` |

快照與 PNG 位於被 git 忽略的 `instance/`，不納入提交。釘選檔：`core/domain/promoted/math4a_u10_matrix_applications/verified_source_pins.json`。

## 各 Skill 的來源與題型

| Skill | 來源數 | 學習題型 |
| --- | ---: | --- |
| `gh_LinearTransformationsOnAPlane` 平面線性變換 | 8 | 基礎：點的正向對應與反向求原像、向量的正向對應、向量的反向求原像。進階：由兩個獨立映射反求矩陣。章末 2 題。 |
| `gh_ImportantLinearTransformations` 重要線性變換 | 16 | 基礎：伸縮後的頂點與面積、伸縮作圖與面積比、正三角形第三頂點的兩個解、正八邊形頂點、等腰直角三角形的第一象限頂點、矩形的第一象限頂點、對過原點直線的鏡射、對負斜率對角線的鏡射、水平推移與面積。章末 7 題。 |
| `gh_AreaRatioOfLinearTransformations` 面積比 | 4 | 基礎：變換後三角形面積、變換後平行四邊形面積。面積倍率取行列式絕對值。章末 2 題。 |
| `gh_TransitionMatrices` 轉移矩陣 | 9 | 基礎：一步與二步的人口比例、轉移矩陣與兩個時期、員工輪調的轉移矩陣與兩個時期。進階：初始狀態單選、轉移矩陣與長期比例、穩定的開車比例。章末 4 題。 |

沒有使用綜合習題。章末評量不計入掌握，也不顯示總分。不同問法使用不同 operation，共 35 個，前綴為 `m4a_u10_`。

`configs/gencode_promoted_capabilities.json` 沒有修改，單元10 domain 未登錄。

## 指定來源的處理

- 隨堂練習4：原三角形 O、P、Q 與工作格線作為手寫區底層。第(1)小題在原圖上作圖，沒有作答欄，`drawing_auto_graded` 為 false，不以 AI Check 判定作圖。第(2)小題面積比 3:1 自動評分，等值比 6:2 接受，反向的 1:3 拒絕。題圖與筆跡分屬背景層與筆跡層。
- 隨堂練習5 原圖答案：B = (√2, 3√2)，C = (2, −4)。
- 隨堂練習6 原圖答案：R = (9, 6)，Q = (11, 3)。
- 進階題10 原圖答案：Q = (√3 − 1, √3 + 1)，位於第一象限。
- 上述四題標記為固定原題，`generator_mode` 為 `original_fallback`，`variation_available` 為 false。40 個 seed 的題面與答案都維持原題，題圖維持釘選檔。
- 例題5 要求兩個有序對。兩個解的先後可以交換；單一有序對內的 x、y 不可顛倒；重複同一個解或只寫一個解不接受。
- 例題6 的答案限制在第一象限。
- 例題10 的原題轉移矩陣為 `[[0.9, 0.2], [0.1, 0.8]]`，原題答案為 69%、31%、68.3%、31.7%。
- 隨堂練習9 原題轉移矩陣為 `[[17/20, 7/20], [3/20, 13/20]]`，一年後 60%，兩年後 65%。
- 例題12 保留三個小題：初始狀態單選，原題為 ②；轉移矩陣 `[[1/3, 2/3], [2/3, 1/3]]`；長期比例 k = 1/2。
- 隨堂練習10 只問開車人口的穩定比例，原題為 40%。
- 基礎題3 保留伸縮、旋轉、鏡射、水平推移四個小題。
- 基礎題4 問無向夾角，原題為 45°。−45 與 315 拒絕。
- 進階題8 原題 a = 14。
- 進階題9 原題方程式為 (x+1)² + (y−√3)² = 4。展開式與等比例倍數的完整方程式接受；反方向的圓心、錯誤半徑與缺少等號的式子拒絕。
- 進階題11 的操作順序是先將甲瓶的一半倒入乙瓶，再將乙瓶的一半倒回甲瓶。原題轉移矩陣為 `[[3/4, 1/2], [1/4, 1/2]]`，a₂ = 195，穩定時甲瓶 200。
- 轉移矩陣的欄代表本期、列代表下一期。轉置後的矩陣拒絕。
- 觀念澄清 1–4 的原題答案依序為 ×、○、○、×。

## 原題與變題

- seed 0 保留教材原題。
- 37 個來源各檢查 seed 0–39，共 1480 題。每題可以產生，標準答案通過判分，錯誤答案與漏填答案不通過。
- 除四個固定原題外，其餘來源的題面在 40 個 seed 中有變化。部分來源的不同題面少於 40 種，包括觀念澄清1 的 11 種與觀念澄清2 的 12 種。
- 反向求原像所使用的矩陣在檢查的 seed 中可逆。轉移矩陣答案的每一欄和為 1。面積答案為正。

## 判分

- 矩陣沿用單元09 的原生格，每格的欄位鍵包含矩陣名稱、列與行。
- 坐標接受等值的根號與分數寫法，包含 LaTeX 根號。
- 百分數接受 `69%`、`69`、`0.69` 與 `69/100`。
- 面積比接受等值比。
- 漏填欄位記為 `missing_part`。

## 提示、鍵盤與畫面

- 每題有三個提示，依序回傳。提示說明方法。
- 可填寫的題目使用 `m4a_u10_transform` 鍵盤組。第一面包含根號、分數斜線、負號、括號、角度、數字與其他作答符號，不收入「更多」。
- 四張題圖設定為 `practice_scratchpad_background`、`stem_with_handwriting`，可在手寫區註記。

## 標準正式包 recipe

1. 確認快照雜湊為 `ddfb4dc435668a5218878f7984fcbe8c1e3f3e8aab942c0cc3cd562fff85ca52`。
2. `.gitattributes` 對 `core/domain/promoted/math4a_u10_matrix_applications/**` 與 `agent_domains_candidate/math4a_u10_matrix_applications/**` 設定 `text eol=lf`。
3. 在 checkout 之外建立未核准 bundle：

   ```powershell
   python scripts/build_math4a_u10_release_bundle.py --bundle "$env:TEMP\math4a-u10-release-bundle-final" --reviewed-commit 8a9a265a
   ```

4. Manifest 與 wrapper 樣板位於 `reports/math4a_unit10_release_candidate/manifest_templates/`。狀態為 `manifest_template_not_installed`，人工審核為 `not_approved`。四個 Skill 的 component 數為 8、16、4、9，合計 37。已安裝的 wrapper 沒有變更。
5. `core/gencode/checker_registry.py` 登錄 `math4a_u10_verified_answer_checker`。登錄 checker 不會啟用 domain。

標準 preflight 結果為未通過，阻擋項目只有兩項人工審核：

- `human_review_not_approved`
- `approved_revision_mismatch`

Bundle 包含 35 個 operation、74 個 smoke case 與 4 個 Skill 綁定。

## 測試

| 類別 | 結果 |
| --- | --- |
| `tests/test_math4a_u10_candidate.py` | PASS，8 項 |
| `tests/test_math4a_u10_student_entries.py` | PASS，8 項 |
| `tests/test_math4a_u10_release_candidate.py` | PASS，8 項 |
| 37 來源 × 40 seeds 產生、標準答案、錯答與漏答 | PASS，1480 題 |
| 單元09 候選、學生端與發布候選測試 | PASS |
| `node --check static/js/mathlive_input.js`、`node --check static/js/multipart_field_renderer.js` | PASS，Node v24.22.3 |
| `templates/index.html` 中不含模板語法的 3 段內嵌 script | `node --check` PASS |
| `git diff --check` | PASS |
| 候選與 promoted 套件 | LF；三個共用檔案內容相同 |

未測項目：

- 瀏覽器中的實際版面：手機 390、DPR 3 與平板 1024、DPR 2 的整頁溢出、鍵盤第一面、矩陣格與手寫區底圖上的註記。本次沒有啟動新的服務，也沒有操作既有的 5000 服務。
- 實機手機與平板。
- 手寫辨識服務對隨堂練習4 的實際辨識結果。程式只把已儲存的第(2)小題面積比交給判分。
- 正式發布後的 runtime。發布設定仍為未發布。

## 結案

- 需要發布授權：是。人工審核尚未核准。
- 需要重啟 Flask：否。本次沒有重啟服務。
- 交付給 Dot 獨立驗收與上線判斷。
