# Math4A 單元09 矩陣的運算：Gencode V3 與標準正式包候選

狀態：`review_candidate_not_released`。人工審核：`not_approved`。本文件供 Dot 獨立驗收，不代表核准、Promotion 或正式發布。

分支：`work/math4a-u09-cursor`，基準為 Stage 1 提交 `0a42c54e`。沒有合併、push、部署、重啟服務或讀寫正式資料庫。隔離候選只在測試模式、指定旗標與暫存目錄中的 `u09-candidate-runtime.sqlite` 啟用。

## 來源

- 唯一正式來源快照：`instance/u09_verified_source/verified-stage1.json`
- SHA-256：`7003d55cae2b539883c63908263c6278cb611d4e3f1036ac7633a91664bffc91`
- 範圍：curriculum `general`、volume `數學4A`、chapter `單元9 矩陣的運算`、section `9.矩陣的運算`
- 54 個來源：17 例題、19 隨堂練習、3 個觀念澄清是非題、15 習題。章末共 18 題，順序為觀念澄清 1–3，再接基礎題 1–9 與進階題 10–15。
- 本單元沒有必要題圖。課文資料表與 Excel 解說不作為題面。
- 釘選檔：`core/domain/promoted/math4a_u09_matrix_operations/verified_source_pins.json`。

快照位於被 git 忽略的 `instance/`，不納入提交。

## 各 Skill 的分母

| Skill | 來源數 | 基礎 | 進階 | 章末評量題位 |
| --- | ---: | --- | --- | ---: |
| `gh_MatrixMeaningAndEquality` | 7 | 階數與元素選項、依元素公式寫矩陣、對應元素相等 | 聯立求出相等矩陣的未知數 | 2 |
| `gh_MatrixAdditionSubtractionScalarMultiplication` | 13 | 加法、兩種順序的減法、係數積與線性組合 | X+A=B、X−A=B、含係數的方程、未知矩陣在等號兩邊 | 3 |
| `gh_MatrixMultiplication` | 19 | 只有一種順序可乘、兩種順序皆可乘而階數不同、同階但不相等、結合律與左分配律、右分配律、提出係數、只求 AB | 不同因數的乘積相等、非零矩陣乘積為零矩陣、次方為單位方陣的倍數、週期次方、乘法性質複選、可交換平方展開的參數 | 5 |
| `gh_InverseOfSecondOrderMatrix` | 15 | 以乘積驗證反方陣、求反方陣、可逆與奇異矩陣 | AX=B 的行向量方程 | 8 |

章末評量不計入掌握，也不顯示總分。學生端維持基礎、進階、評量三個階段。不同問法使用不同 operation，共 46 個，前綴為 `m4a_u09_`。

`configs/gencode_promoted_capabilities.json` 沒有修改，單元09 domain 未登錄。

## 指定來源的處理

- 隨堂練習1 與隨堂練習16 各自獨立。隨堂練習4 內嵌例題3 的 A、B；隨堂練習11 內嵌例題10 的 A、B、C，原題兩邊都是 `[[9,12],[0,0]]`。
- 例題12 要求填寫 AB 與 AC；隨堂練習13 要求填寫 AB。兩者都實算矩陣，沒有改成是非題。隨堂練習12 只求 AB。
- 隨堂練習16 要求填寫 AB、BA，並判斷 B 是否為 A 的反方陣。
- 基礎題5 第(1)小題的 AB、CA、C² 各自評分。第(2)小題的 Excel 操作保留在題面並註明供參考、不另外計分；參考解法保留 MMULT 說明，沒有另加作答欄。
- 基礎題7 的和為 A+A²+…+A^10，不含 I。原題答案為 `[[10,55],[0,10]]`。
- 基礎題8 要求 a=−4 與 a=3 兩個值。順序可以交換，重複值不接受，只寫一個值不接受。
- 進階題10：A=(AB+AC)(B+C)⁻¹=`[[-5,2],[-23,6]]`。
- 進階題11：(2A−3I)X=B，X=`[[2,-8],[1,-11]]`。
- 進階題12：A²−4A=I，a=1，b=−4。變題若係數為負，題面寫成加法，例如 A²+3A。
- 進階題13：r、a、b=2、1、13。
- 進階題14 有兩個小題。第(2)小題未知矩陣的位置為 `[[a,c],[b,d]]`，題面不先給第(1)小題答案。原題 A=`[[5,-11],[-11,26]]`，a、b、c、d=4、−3、−9、7。
- 進階題15 保留 XA=B，以右乘 A⁻¹ 驗證有序的 X。原題密碼 a、b、c、d=1、3、1、4；交換 b、c 位置不接受。
- 基礎題4 的來源矩陣為 3×2，X=`[[3,-6],[-2,-2],[4,4]]`。稽核文字中的 `[[3,-6,-2],[-2,4,4]]` 是 2×3，判分拒絕這個形狀。

## 原題與變題

- seed 0 保留教材原題。54 個來源都提供變題，沒有標記為固定原題的來源。
- 54 個來源各檢查 seed 0–39，共 2160 題，全部可以產生並以標準答案通過判分。
- 例題14 的變題曾有 38/40 個 seed 的正確選項都是 (3)。已調整變題的矩陣與敘述，並打亂選項順序；目前 40 個 seed 有 12 種正確選項組合。
- 隨堂練習13 的題目要求驗證 AB=O，因此每個變題的乘積都是零矩陣。題面仍要求算出 AB 的四個元素。
- 例題13、隨堂練習14、觀念澄清3 與進階題13 的變題種類較少，但題面有變化，答案仍依當題計算。

## 判分

- 矩陣以原生格作答，每格的欄位鍵包含矩陣名稱、列與行。判分檢查列數、行數與每個元素的位置。
- 整個矩陣也可以用 LaTeX 或巢狀括號提交，形狀不同時拒絕。
- 等值分數接受，例如 3/2 與 6/4。負數與零依元素位置判分。
- 乘積沒有意義或矩陣沒有反方陣時，使用選擇控制。選取「沒有意義」或「沒有反方陣」後，不要求填寫不存在的矩陣。可乘或有反方陣時，填完矩陣格即可，不必另外選狀態。
- 複選題拒絕重複選項。
- 漏填欄位記為 `missing_part`。

## 提示、鍵盤與畫面

- 每題有三個提示，依序回傳。提示說明方法，不寫出答案。
- 可填寫的題目使用 `m4a_u09_matrix` 鍵盤組，第一面列出 `-`、`/`、`I`、數字 0–9、`^`、括號、`+`、矩陣括號與逗號，不收入「更多」。
- 矩陣格依列與行排成原生格，外框標示矩陣名稱與階數。每格是獨立輸入欄。
- 矩陣區在窄螢幕可於區塊內橫向捲動。
- 章末重出只更換目前題位。

## 標準正式包 recipe

1. 確認快照雜湊為 `7003d55cae2b539883c63908263c6278cb611d4e3f1036ac7633a91664bffc91`。
2. `.gitattributes` 對 `core/domain/promoted/math4a_u09_matrix_operations/**` 設定 `text eol=lf`。
3. 在 checkout 之外建立未核准 bundle：

   ```powershell
   python scripts/build_math4a_u09_release_bundle.py --bundle "$env:TEMP\math4a-u09-release-bundle-final" --reviewed-commit 0a42c54e
   ```

4. Manifest 與 wrapper 樣板位於 `reports/math4a_unit09_release_candidate/manifest_templates/`。狀態為 `manifest_template_not_installed`，人工審核為 `not_approved`。四個 Skill 的 component 數為 7、13、19、15，合計 54。已安裝的 wrapper 沒有變更。
5. `core/gencode/checker_registry.py` 登錄 `math4a_u09_verified_answer_checker`。登錄 checker 不會啟用 domain。

標準 preflight 結果為未通過，阻擋項目只有兩項人工審核：

- `human_review_not_approved`
- `approved_revision_mismatch`

Bundle 包含 46 個 operation、108 個 smoke case 與 4 個 Skill 綁定。

## 測試

| 類別 | 結果 |
| --- | --- |
| `tests/test_math4a_u09_candidate.py` | PASS，8 項 |
| `tests/test_math4a_u09_student_entries.py` | PASS，8 項 |
| `tests/test_math4a_u09_release_candidate.py` | PASS，8 項 |
| 54 來源 × 40 seeds 產生與標準答案判分 | PASS，2160 題 |
| 單元08 學生端與發布候選測試 | PASS，14 項；10 項因本機缺少單元08 快照而略過 |
| 單元08 候選測試 `test_python_syntax_promoted_copy_and_lf_bytes` | FAIL：未修改的單元08 候選檔在工作目錄為 CRLF，與 LF 副本不同 |

未測項目：

- 瀏覽器中的實際點選、切換矩陣格、選單隱藏矩陣、手機與平板的局部捲動，以及動態鍵盤顯示。瀏覽器工具不能開啟本機 `file://` 頁面，本次沒有啟動新的服務。
- 實機手機與平板。
- 正式發布後的 runtime。發布設定仍為未發布。

## 結案

- 需要發布授權：是。人工審核尚未核准。
- 需要重啟 Flask：否。本次沒有重啟服務。
- 交付給 Dot 獨立 QA。
