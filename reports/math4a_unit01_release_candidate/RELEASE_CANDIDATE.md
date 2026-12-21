# Math4A 單元01 空間概念：正式發布候選準備

狀態：`review_candidate_not_released`。人工審核：`not_approved`。本文件不代表正式發布通過。

## 已準備

- 來源釘選 `core/domain/promoted/math4a_u01_space_concepts/verified_source_pins.json` 只保留題號、anchor、來源描述、Skill、題幹與解法雜湊、圖檔內容雜湊。27 個來源、23 張圖。快照 SHA-256：`6d9076dc45e5a4fdc48cdef031d637c020c65b29d31ed18fbad5b37800929289`。
- 27 筆匯入資料的答案欄為空。判分使用已核對的 oracle，不修改資料庫。
- 正式套件從已匯入的 `TextbookExample` 讀取題目，並從 `uploads/question_assets` 或 `static/question_assets` 讀取圖檔，核對圖檔內容雜湊。
- 標準 compiler 產生 5 個 Skill 的 facade 與 27 個來源 component，包含隨堂練習7。
- 發布設定保留 14 個章末題位。隨堂練習7 列為不判分、不計掌握的自學題，三垂線定理練習頁提供進入連結。
- `configs/gencode_promoted_capabilities.json` 未修改，既有 domain registry 與技能綁定維持原狀。

## 標準 preflight

未核准 bundle 的標準 preflight 結果為未通過，阻擋項目：

- `human_review_not_approved`
- `approved_revision_mismatch`

沒有填入核准人或核准狀態。

## 待辦

1. 由獨立驗收確認候選內容。
2. 取得正式人工核准後，才能建立符合核准條件的 promotion bundle。
3. 經授權後才可執行 registry activation，並把發布設定改為 `released`。
4. activation 後需確認既有 domain registry 與技能綁定未被覆寫，並在學生端確認正式 runtime。
5. 正式服務若要載入發布後的路由，需要另行授權重啟；本次沒有重啟。
