# Math4A 單元02 空間向量的坐標表示法：正式發布候選準備

狀態：`review_candidate_not_released`。人工審核：`not_approved`。本文件不代表正式發布通過。

## 來源

- 權威輸入：`instance/u02_verified_source/verified-stage1.json`，SHA-256 `ca050d8452444e36c37e8f19ba41e0875c9f33e6fdf8e7c87274658fe14fdb60`。
- 冊別：數學4A。單元：單元2 空間向量的坐標表示法。`source_section`：`2.空間向量的坐標表示法`。
- 40 個來源：10 例題、11 隨堂練習、5 個獨立是非題、9 基礎習題、5 進階習題。10 題各有 1 張已核對原圖。
- 來源釘選 `core/domain/promoted/math4a_u02_space_vector_coordinates/verified_source_pins.json` 只保留題號、anchor、來源描述、Skill、題幹與解法雜湊、圖檔內容雜湊。

## 題型與分母

| Skill | 來源數 | 學習題型／掌握分母 | 基礎 | 進階 | 章末評量題位 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `gh_SpatialCoordinateSystem` | 13 | 7 | 4 | 3 | 5 |
| `gh_CoordinateRepresentationOfSpaceVectors` | 5 | 3 | 2 | 1 | 2 |
| `gh_AdditionSubtractionAndScalarMultiplicationOfSpaceVectors` | 8 | 4 | 1 | 3 | 4 |
| `gh_LinearCombinationAndDivisionFormulaOfSpaceVectors` | 14 | 5 | 3 | 2 | 8 |

- 例題6 的三向量線性組合再求長度使用 `m4a_u02_three_vector_linear_operation_and_length`，列為進階。隨堂練習7 的二向量相減使用 `m4a_u02_two_vector_linear_operation_and_length`，列為基礎。例題6 的兩個小問留在同一題，第二小問包含三個向量。
- 例題8 已知部分坐標、聯立並反求 k，使用 `m4a_u02_plane_combination_with_unknown_coordinate`，列為進階。隨堂練習9 已知完整坐標並解兩個係數，使用 `m4a_u02_plane_combination_coefficients`，列為基礎。
- 章末維持 19 題：5 個獨立是非題、9 題基礎習題、5 題進階習題。每個章末題位有自己的評量題型，使用同一變題池，不計入 Skill 掌握分母，不計總分。重出只更換當題。
- 例題9 是徒手作圖參考，保留經核對的教材原題，不自動評分，不計掌握，也不宣稱可重出。
- 隨堂練習2 的邊長計算可評分，口頭解釋寫在手寫區，不評分。
- 隨堂練習10 的題幹包含自足條件，答案為 3/4。

## 修正

- 章末基礎題1 的原題答案依原圖 x 軸方向修正為 A=(-2,0,0)、B=(-2,6,0)、G=(0,6,4)、F=(-2,6,4)。變題的 A、B、F 也位於負 x 側，自繪圖的 x 軸箭頭由 O 往左下。
- 隨堂練習3 保留已確認的等邊原型 P=(3,0,1)、Q=(1,1,2)、R=(2,2,0)，變題只做平移。
- 章末基礎題3 的變題保留 AP=2AB，B 不在所求坐標軸上，並產生兩個相異整數解。seed 0–39 均可生成。
- `source_contracts.py` 的 f-string 表達式不再包含反斜線，Python 3.11 可解析並編譯。

## 標準編譯與 preflight

- 標準 compiler 產生 4 個 Skill facade 與 40 個來源 component。
- 編譯結果：40 個 component、39 個 operation、80 個 smoke case、4 個 Skill binding。
- 隔離副本的未核准 bundle 經標準 preflight，結果為未通過。阻擋項目：`human_review_not_approved`、`approved_revision_mismatch`。
- Bundle SHA-256：`96492e8652e637320cb3aa85939ca1ce9c644c15e8e011f49207d89fc4ee07f3`。
- 沒有填入核准人或核准狀態。`configs/gencode_promoted_capabilities.json` 未修改，單元02 domain 尚未登錄。未登錄的 domain 由 dispatcher 拒絕。
- 發布設定維持 `review_candidate_not_released`，正式發布 runtime 保持關閉。

## 驗證

- 單元02 候選、發布候選與學生入口測試：29 passed。
- 40 個來源乘以 seed 0–39，共 1600 次生成；可評分題的正解、錯答與缺答檢查通過。
- 正式套件在隔離 SQLite 綁定 40/40 個匯入來源。
- 19 個章末原題與獨立答案核對一致。
- 單元01 與 Stage 1 回歸：79 passed，1 failed 已修正。失敗原因是單元02 選項判分分支插入時，單元01 判分結果的回傳被移到單元02 分支。已恢復單元01 的回傳。
- Python 3.11 對候選與發布套件執行語法解析及編譯，通過。

## 未測與待辦

- 沒有在瀏覽器實際操作學生頁面。學生入口、判分、提示、鍵盤群組與章末行為由 Flask 測試用戶端驗證。
- Python 3.11 環境沒有 Pillow 與 pytest，因此未在 Python 3.11 執行出題流程。
- 手寫辨識使用的外部 AI 服務未實際呼叫。
- 正式人工核准、registry activation、發布與服務重啟均未執行。
- 本次沒有 merge、push 或對外發布。
