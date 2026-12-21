# Math4A 單元03 空間向量的運算：Gencode V3 與標準正式包候選

狀態：`review_candidate_not_released`。人工審核：`not_approved`。本文件供獨立驗收，不代表核准、Promotion 或正式發布。

分支：`work/math4a-u03-cursor`，基準 `05e98369`。沒有合併、push、重啟服務或寫入正式資料庫。

## 來源

- 已核對快照：`instance/u03_verified_source/verified-stage1.json`
- SHA-256：`111eb64bc56ab8906e146837c1ee6110d145c195585a90b563effcec00601342`
- 章名：`單元3 空間向量的運算`
- 精確 `source_section`：`3.空間向量的運算`
- DOCX SHA-256：`5e1cb66b2bdaa3ee65408cb23c32a87f05c11875902db81e6dff55ffa5d97ad3`
- PDF SHA-256：`70e15ab5a7681d696eda2586cb34b1a556720e8d94640594b6b4763432720c3f`
- 45 個來源：13 例題、13 隨堂練習、5 個獨立觀念澄清、9 基礎習題、5 進階習題。來源 ID 為 2101798–2101842。
- 13 題各有 1 張經核對的題圖。
- 釘選檔：`core/domain/promoted/math4a_u03_space_vector_operations/verified_source_pins.json`。

快照與圖片位於被 git 忽略的 `instance/`，不納入提交。

## 各 Skill 的三段分母

| Skill | 來源數 | 基礎 | 進階 | 掌握分母 | 章末評量題位 | 自學參考 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `gh_InnerProductOfSpaceVectors` | 13 | 4 | 4 | 8 | 5 | 0 |
| `gh_OrthogonalProjection` | 6 | 2 | 2 | 4 | 2 | 0 |
| `gh_CauchySchwarzInequality` | 10 | 3 | 3 | 6 | 4 | 0 |
| `gh_CrossProductOfSpaceVectors` | 16 | 4 | 3 | 7 | 8 | 1 |

- 13 個例題列為基礎，13 個隨堂練習中的 12 個可評分題列為進階。
- 隨堂練習10（2101832）要求證明 \(\vec{i}\times\vec{j}=\vec{k}\) 與 \(\vec{j}\times\vec{i}=-\vec{k}\)。保留原題、解答參考與手寫作答，不自動評分，不列入掌握分母。外積 Skill 頁面提供自學參考連結。
- 四個 Skill 的掌握分母合計 8 + 4 + 6 + 7 = 25，對應 13 個例題與 12 個可評分隨堂練習。
- Skill 頁面內的評量段落可以記錄該 Skill 的掌握。章末頁面的 19 題不記錄 Skill 掌握，也不計卷分。這 19 題仍可自動評分，上表的「章末評量題位」列出各 Skill 的題數。
- 45 個來源 = 13 個例題 + 12 個可評分隨堂練習 + 1 個不評分證明題 + 19 個章末題。

題型分開處理：

- 內積：正求內積與夾角、由垂直條件反求參數、坐標軸上的兩個垂直解、夾角與垂直敘述。
- 正射影：正射影向量與投影長、投影向量、投影長與垂足、平行與垂直分解。
- 柯西：固定線性條件求平方和最小值、固定平方和求線性式的最大與最小值、等號成立時的變數值、幾何建模。例題9 只要求原題的選項與最低費用。
- 外積：外積向量與交換順序、平行四邊形面積、三角形面積、定長公共法向量的正負兩解、反求參數的兩根、帶正號條件的頂點、參數區域面積。

## 章末 19 題的 coverage 與 status

順序固定為教材順序。每個題位有自己的評量 operation。同題重出只更換目前題位。

| 位置 | 教材題號 | 來源 ID | operation | 出題 | 圖 | 狀態 |
| ---: | --- | ---: | --- | --- | --- | --- |
| 1 | 觀念澄清1 | 2101806 | `m4a_u03_assessment_perpendicular_statement` | 變題 | 無 | 可判分，原題 ○ |
| 2 | 觀念澄清2 | 2101816 | `m4a_u03_assessment_projection_scaling_statement` | 變題 | 無 | 可判分，原題 × |
| 3 | 觀念澄清3 | 2101836 | `m4a_u03_assessment_cross_product_magnitude_statement` | 變題 | 無 | 可判分，原題 × |
| 4 | 觀念澄清4 | 2101824 | `m4a_u03_assessment_cauchy_strict_inequality_statement` | 變題 | 無 | 可判分，原題 ○ |
| 5 | 觀念澄清5 | 2101837 | `m4a_u03_assessment_cross_product_perpendicular_statement` | 變題 | 無 | 可判分，原題 ○ |
| 6 | 基礎題1 | 2101807 | `m4a_u03_assessment_combination_dot_product_and_angle` | 變題 | 無 | 可判分，(2,-1,1)、3、60° |
| 7 | 基礎題2 | 2101808 | `m4a_u03_assessment_cube_midpoint_cosine` | 原題 | 原圖 | 可判分，3/√15 |
| 8 | 基礎題3 | 2101809 | `m4a_u03_assessment_unit_point_from_plane_distance` | 變題 | 無 | 可判分，(2/7, 3/7, 6/7) |
| 9 | 基礎題4 | 2101817 | `m4a_u03_assessment_point_vector_projection_and_length` | 變題 | 無 | 可判分，(4,2,-2)、2√6 |
| 10 | 基礎題5 | 2101825 | `m4a_u03_assessment_cauchy_weighted_minimum` | 變題 | 無 | 可判分，27，(1,-3,3) |
| 11 | 基礎題6 | 2101826 | `m4a_u03_assessment_cauchy_shifted_maximum` | 變題 | 無 | 可判分，56，(4,-4,6) |
| 12 | 基礎題7 | 2101838 | `m4a_u03_assessment_cross_products_and_area` | 變題 | 無 | 可判分，(1,2,-2)、(-1,-2,2)、3 |
| 13 | 基礎題8 | 2101839 | `m4a_u03_assessment_triangle_area_parameter_two_roots` | 變題 | 無 | 可判分，-2、0 |
| 14 | 基礎題9 | 2101840 | `m4a_u03_assessment_common_normal_two_directions` | 變題 | 無 | 可判分，(-2,3,6)、(2,-3,-6) |
| 15 | 進階題10 | 2101810 | `m4a_u03_assessment_cube_section_vectors_and_cosine` | 原題 | 原圖 | 可判分，AB=(0,6,1)、AD=(-6,0,1)、1/37 |
| 16 | 進階題11 | 2101811 | `m4a_u03_assessment_cross_product_length_from_dot_product` | 變題 | 無 | 可判分，12 |
| 17 | 進階題12 | 2101841 | `m4a_u03_assessment_parameter_region_area` | 變題 | 無 | 可判分，15√17 |
| 18 | 進階題13 | 2101842 | `m4a_u03_assessment_cube_vertex_from_cross_product` | 原題 | 原圖 | 可判分，(-2,-1,2) |
| 19 | 進階題14 | 2101827 | `m4a_u03_assessment_triangle_distance_sum_and_minimum` | 原題 | 原圖 | 可判分，3x+4y+5z=12、72/25 |

5 個觀念澄清各自占一個題位，答案為獨立的 ○ 或 ×。計算題保留原來的小題與作答欄位。固定原題在章末標示「教材原題｜可自動評分」。

隨堂練習2 的原題依圖中 BC 為面對角線，cos∠ABC = 2/√6，∠ABC ≈ 35°。

## 獨立閱稿追加修正

- 觀念澄清5 的 seed 5 原本使用 a=(1,1,1)、b=(2,2,2)。兩向量同向，a×b 是零向量，卻詢問它是否與 a+b 垂直，會產生零向量垂直的定義爭議。這個變題已改為 a=(2,1,3)、b=(-1,2,1)。
- 觀念澄清5 的所有變題都檢查 a 與 b 不平行，並檢查 a×b 與題目中的線性組合都不是零向量。seed 0–39 的測試由題面重新讀出兩個向量與線性組合係數，確認兩者非零，並依內積重算 ○／×。
- 觀念澄清5 的教材原題為 a=(3,5,7)、b=(7,8,9)，外積不是零向量。原文保留，答案為 ○。
- 觀念澄清3 在夾角為 0° 或 180° 時，參考解原本寫成 `=\sqrt{0}`，現在寫成 `=0`。
- `checkers.py` 原本重複定義 `MAX_INPUT_LENGTH` 與 `_clean`，後面的定義覆蓋純量輸入的 64 字元限制與正規化。現在純量使用 `_clean_scalar` 與 64 字元限制，向量與向量集合使用 `_clean_vector` 與 240 字元限制。
- `parse_vector` 原本拒絕分量中的括號，使合法輸入 `(sqrt(2),0,-sqrt(2))` 判錯。現在依括號與大括號深度拆分逗號，只移除外層包住整個向量的括號。向量集合也依巢狀深度找出各向量。
- 向量開頭的標籤只在有 `=`、`為`、`是` 或冒號時移除，避免把沒有外層括號的 `sqrt(2), 0, -sqrt(2)` 開頭的 `s` 當成標籤。
- 根號值物件補上雜湊，向量集合才能比較含根號的向量。
- 根號分解的迴圈在分解前檢查被分解的整數。超過 \(10^{12}\) 時拒絕。六位數的分子與分母相乘，以及兩個六位數根號的乘積，都在此上限內。四個六位數根號相乘時，超過上限的中間乘積會被拒絕，不再進入長時間的分解迴圈。

## 圖路由與原題 fallback

13 個附圖來源全部鎖定經核對的教材原題與原圖：

| 來源 | 來源 ID |
| --- | ---: |
| 例題2 | 2101799 |
| 隨堂練習2 | 2101803 |
| 例題3 | 2101800 |
| 隨堂練習3 | 2101804 |
| 隨堂練習5 | 2101814 |
| 例題6 | 2101813 |
| 例題9 | 2101820 |
| 隨堂練習9 | 2101823 |
| 隨堂練習13 | 2101835 |
| 基礎題2 | 2101808 |
| 進階題10 | 2101810 |
| 進階題13 | 2101842 |
| 進階題14 | 2101827 |

- 這些題目的 `generator_mode` 為 `original_fallback`，`variation_available` 為 false。每個 seed 都回傳同一道原題與同一張原圖，不把空間原圖套用到不同條件，也不宣稱可變題。
- 圖的位置為 `stem_with_handwriting`，可在手寫層上圈註。這些圖都不是選項圖。
- 13 個附圖題都可依審核答案評分。
- 隨堂練習10 是固定原題，不自動評分。
- 其餘 31 個來源提供變題。變題沒有附上原圖。
- 發布套件讀取正式匯入列時，核對題幹、解答、章節、anchor 與圖檔內容雜湊。來源或圖檔變更時拒絕出題。

Lean SOP §0.2.1 所列的原題 Fallback 缺圖檢查，以及 Generator 執行失敗後退回原題，仍是 IMPLEMENTATION_GAP。本單元的候選來源沒有缺圖題。

## 判分、鍵盤、提示與參考解

- 判分使用既有的有界解析器，只接受固定文法。學生作答字串不交給執行器執行。
- 根號、分數與小數的等價寫法可以判為正確。
- 多欄答案漏填任一欄時判錯，並提示尚有欄位未填。錯答判錯。
- 兩根與方向相反的兩個向量允許交換欄位順序。同一解填兩次判錯。
- 符號鍵盤提供 `vector_pair`，包含 `( ) , - /` 與 `√`。角度欄另加 `vector_degrees`，關係式另加 `vector_equation`。不評分的證明題不提供鍵盤群組。
- 每題提供三顆提示。初始題目資料不包含答案、參考解與證明參考。
- 證明題只有在要求參考解時回傳解答參考。章末題可要求參考解。

## 標準正式包 recipe

1. 確認快照雜湊為 `111eb64bc56ab8906e146837c1ee6110d145c195585a90b563effcec00601342`。
2. 產生來源 wrapper：

   ```powershell
   python scripts/build_math4a_u03_release_bundle.py --wrappers "$env:TEMP\math4a-u03-wrappers"
   ```

3. 在 checkout 之外的新目錄建立未核准 bundle，並執行標準 preflight：

   ```powershell
   python scripts/build_math4a_u03_release_bundle.py --bundle "$env:TEMP\math4a-u03-release-bundle-shared-binding" --reviewed-commit a7057caa
   ```

   Bundle 的 `skill_bindings` 只宣告單元03 獨有的 `gh_InnerProductOfSpaceVectors` 與 `gh_CrossProductOfSpaceVectors`。`gh_OrthogonalProjection` 與 `gh_CauchySchwarzInequality` 的全域預設仍是數學3A 單元9 的 `general_high.math3a_vector_operations`。
   45 個 operation 全部列入 bundle 的 `operations`、payload adapter、checker 與 `smoke_cases`，共 90 個 smoke case。四個 Skill 的 45 個來源 component 都保留在 wrapper 與 manifest 樣板中。

4. 產生 manifest 樣板：

   ```powershell
   python scripts/build_math4a_u03_release_bundle.py --manifest-templates "$env:TEMP\math4a-u03-manifest-final"
   ```

   樣板拒絕寫入 repository 根目錄及已安裝的 `agent_skills_v3`、`skills`。已提交的樣板位於 `reports/math4a_unit03_release_candidate/manifest_templates/`。

5. Checker 登錄：`core/gencode/checker_registry.py` 登錄 `math4a_u03_verified_answer_checker`，模組為 `core.domain.promoted.math4a_u03_space_vector_operations.domain`。登錄 checker 不會啟用 domain。

標準編譯產生 4 個 Skill、45 個來源 component、45 個 operation 與 90 個 smoke case。

Manifest 樣板：

| Skill | 保留的既有 component | 單元03 component | 合併後 |
| --- | ---: | ---: | ---: |
| `gh_InnerProductOfSpaceVectors` | 0 | 13 | 13 |
| `gh_OrthogonalProjection` | 11 | 6 | 17 |
| `gh_CauchySchwarzInequality` | 9 | 10 | 19 |
| `gh_CrossProductOfSpaceVectors` | 0 | 16 | 16 |

樣板狀態為 `manifest_template_not_installed`。合併樣板保留數學3A 已安裝的 component。已安裝的 wrapper 與 manifest 沒有修改。

未核准 bundle 的 preflight 結果為未通過，阻擋項目只剩兩項人工審核：

- `human_review_not_approved`
- `approved_revision_mismatch`

Bundle SHA-256：`573dc9fe173a7dac7afc34dc43a4de4f44fde6f8f49b63fe6b6b17f38fe10fa5`。

共用 Skill 的修正接在 `a7057caa` 之後：

- 先前的 bundle 把四個 Skill 都宣告為全域預設綁定，因此 preflight 對兩個共用 Skill 回報 `skill_binding_conflict_promoted`。現在 bundle 只宣告兩個獨有 Skill。共同 promotion 的審核與綁定衝突規則沒有修改，也沒有新增虛擬 Skill。
- `dispatch_registered_operation(domain_key, operation, seed=..., constraints=...)` 依明確指定的 domain 與 operation 取得 handler、validator 與 payload adapter，不檢查 Skill 的全域綁定。單元03 的發布 runtime 以 `dispatch_registered_operation(DOMAIN, operation, constraints={"source_id": sid, "skill_id": skill})` 出題。來源 ID、Skill 與 operation 必須符合釘選的來源歸屬，來源內容與圖檔雜湊必須符合釘選值。
- `_released_runtime` 要求兩個獨有 Skill 的全域綁定是單元03 domain，兩個共用 Skill 的全域綁定仍是 `general_high.math3a_vector_operations`。
- 發布 runtime 另核對：promoted store 中單元03 的 45 個 operation、每個 operation 的 handler、adapter 與 checker、store 記錄的 package 檔案雜湊與實際套件一致、domain spec 的 45 個 operation、單元03 目錄的四張 Skill Card，以及 45 個來源列。
- 共用 Skill 在以下入口使用單元03：導覽參數指出數學4A「單元3 空間向量的運算」、指定的 component 是單元03 已核對的來源，以及單元03 章末入口。
- 通用頁、書籤或只選 Skill 而沒有冊章脈絡時，共用 Skill 維持數學3A 單元9。
- 請求指出其他冊或章，卻指定單元03 的 component 或 operation 時，拒絕出題。錯 Skill、錯來源 ID、錯 operation 也拒絕出題。
- 目前請求本身帶有章名時，不再改用 referrer 的冊章。
- 已安裝的共用 Skill wrapper 與 manifest 沒有修改。manifest 樣板保留數學3A 的 component。

### 正式形狀 sandbox promotion

測試：`tests/test_math4a_u03_sandbox_promotion.py`。

- 未核准 bundle 的 preflight 只有上述兩項人工審核阻擋。
- 測試用的核准只寫入 `tmp_path` 的暫時 bundle，核准人為 `sandbox-test-only`。暫時 bundle 不提交。
- Promotion 寫入暫時 store 與暫時 package 目錄，使用標準 `promote_reviewed_workspace`。
- Promotion 後驗證實際執行 45 個 operation、90 個 smoke case。
- 暫時 store 中兩個獨有 Skill 綁定單元03；兩個共用 Skill 仍綁定數學3A 單元9。
- 其他 registry domain 的內容與 promotion 前相同。正式 `configs/gencode_promoted_capabilities.json` 的位元組不變，其中沒有單元03 domain。
- 發布 runtime 經 dispatcher 產生全部 45 個來源。學生入口載入全部 45 個來源，章末依教材順序載入 19 題。
- 數學3A 單元9 兩個共用 Skill 的 component 入口，以及不帶脈絡的 Skill 預設入口（`mode=type_rotation`），都回傳數學3A 單元9 的題目。
- 移除一張單元03 Skill Card 後，發布 runtime 關閉。
- 錯冊、錯 Skill、錯來源 ID、錯 operation 與錯冊的證明題入口都被拒絕。
- 測試結束後還原程序內的 registry 狀態。已提交的發布設定維持 `review_candidate_not_released` 與 `not_approved`。

`configs/gencode_promoted_capabilities.json` 沒有修改，單元03 domain 沒有登錄。發布設定維持 `review_candidate_not_released`，正式發布 runtime 保持關閉。已提交 bundle 的審核狀態為 `not_approved`，沒有填入核准人。

## 隔離測試

- 單元03 候選、發布候選與學生入口：29 passed。
- 上述單元03 測試，加上數學4A 單元02、數學3A 單元09，以及單元03 Stage 1 審核測試：151 passed。
- 共用 Skill 修正後，單元03 候選、學生入口、發布候選、sandbox promotion、數學4A 單元02 學生入口與數學3A 單元09 發布候選：43 passed。其中 sandbox promotion 為 5 passed。
- 修改的 Python 檔以 Python 3.11 文法解析通過。本機沒有 Python 3.11 執行環境。
- 45 個來源乘以 seed 0–39，共 1800 次生成。44 個可判分來源檢查正解、錯答、缺答與多欄漏答。
- 正式套件在隔離 SQLite 綁定 45/45 個匯入來源與 13 張圖。
- seed 0 的 44 個可判分答案與獨立審核答案一致。
- 學生入口以 Flask 測試用戶端檢查 45 個來源的傳送、圖檔雜湊、三顆提示、答案隱藏、符號鍵盤、證明題參考解、判分、章末 19 題順序、章末判分不記錄掌握、參考解、同題重出與共用 Skill 導覽。
- Python 3.11 對候選、發布套件、runtime 與 builder 執行編譯，通過。候選與發布套件中的 `source_contracts.py`、`checkers.py`、`figures.py` 內容一致。
- 重新產生的 152 個 manifest 樣板檔與已提交樣板一致。
- `git diff --check` 通過。

數學3A 單元02 的測試讀取 `instance/u02_verified_source/verified-stage1.json`。這個路徑在本工作樹放入的是數學4A 單元02 快照，因此數學3A 單元02 測試因來源不符而失敗。本次沒有把這些失敗列為通過，也沒有修改那些測試。

## 未測與待辦

- 沒有在瀏覽器實際操作學生頁面。
- 手寫辨識使用的外部 AI 服務沒有實際呼叫。
- 獨立 QA、人工核准、registry activation、Promotion、發布與服務重啟都沒有執行。
- 沒有合併或 push。

## 結案六項

1. 教材 Stage 1：使用者回報正式 Stage 1 已備份並替換 17→45，0 blockers、0 pending、13 張正確附圖。本候選使用的快照雜湊與指定值一致。
2. 原題完整性與 Fallback：45 個來源的 seed 0 都包含教材原文。13 個附圖來源與證明題固定使用原題。§0.2.1 的缺圖檢查與執行失敗退回原題仍是 IMPLEMENTATION_GAP。
3. Gencode V3 已核准的覆蓋範圍：沒有已核准的單元03 Gencode V3。候選包含 31 個可變題來源、13 個固定可判分附圖原題與 1 個不評分證明題。
4. 未通過題型及原因：隨堂練習10 是證明題，保留為不評分的自學參考。未核准 bundle 只受兩項人工審核阻擋。
5. 教師人工審核：`not_approved`，等待獨立驗收。
6. 正式發布及學生端狀態：未發布。manifest 與 wrapper 沒有寫入正式位置，沒有執行 verify-live，也沒有重啟正式服務。

## 提交

候選提交位於分支 `work/math4a-u03-cursor`。提交不包含教材 PDF、DOCX、圖檔、原始報告、資料庫、快照或憑證。
