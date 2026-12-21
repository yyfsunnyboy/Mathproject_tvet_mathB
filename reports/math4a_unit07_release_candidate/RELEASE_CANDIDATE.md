# Math4A 單元07 條件機率與貝氏定理：Gencode V3 與標準正式包候選

狀態：`review_candidate_not_released`。人工審核：`not_approved`。本文件供 Dot 獨立驗收，不代表核准、Promotion 或正式發布。

分支：`work/math4a-u07-cursor`，基準為 Stage 1 提交 `f7714dca`。沒有合併、push、部署、重啟正式服務或讀寫正式資料庫。

## 來源

- 唯一正式來源快照：`instance/u07_verified_source/verified-stage1.json`
- SHA-256：`d5d2e301e636db979ec3ca105faa6bd6ab0a8b10b2f87b03a50117d757f1a452`
- 範圍：curriculum `general`、volume `數學4A`、chapter `單元7 條件機率與貝氏定理`、section `7.條件機率與貝氏定理`
- 45 個來源：13 例題、14 隨堂練習、4 個觀念澄清是非題、14 習題。章末共 18 題，順序為 TF1–4，再接 Q1–14。
- 3 題附圖：
  - 隨堂練習4，`2101963-1.png`：`1eace61ba0c8cace8eb9bb89d0f6227b70fd1eb8a48f3b6518b7a113a61f9ca8`
  - 例題8，`2101973-1.png`：`1c65e42b922971940914556d4600b12a0fa1774744d8016be29ff43248d84e8b`
  - 進階題12，`2101990-1.png`：`6e64f73f9732a29e26edd7d7ff8d2d608124f9220384dbd0448f3033824f7d98`
- 釘選檔：`core/domain/promoted/math4a_u07_conditional_probability/verified_source_pins.json`。

快照與圖片位於被 git 忽略的 `instance/`，不納入提交。

## 各 Skill 的分母

| Skill | 來源數 | 學習題型 | 基礎 | 進階 | 章末評量題位 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `gh_ConditionalProbability` | 16 | 10 | 6 | 4 | 6 |
| `gh_IndependentEvents` | 20 | 12 | 6 | 6 | 8 |
| `gh_BayesTheorem` | 8 | 4 | 2 | 2 | 4 |
| `gh_ReviewOfProbability` | 1 | 1 | 1 | 0 | 0 |

學習題型即掌握分母。章末評量不計入掌握分母。`gh_ReviewOfProbability` 只有隨堂練習14 一個學習來源，進階階段沒有來源。

每道來源各自保留為獨立 operation，共 45 個，前綴為 `m4a_u07_`。沒有未分類題型。例題11 的「至少一次」與隨堂練習11 的「連續全中」使用不同 operation。

`configs/gencode_promoted_capabilities.json` 沒有修改，單元07 domain 未登錄。

## 章末 18 題

| 位置 | 教材題號 | 來源 ID | 原題答案 |
| ---: | --- | ---: | --- |
| 1 | 觀念澄清1 | 2101965 | × |
| 2 | 觀念澄清2 | 2101966 | × |
| 3 | 觀念澄清3 | 2101983 | × |
| 4 | 觀念澄清4 | 2101995 | ○ |
| 5 | 基礎題1 | 2101967 | 2/5 |
| 6 | 基礎題2 | 2101968 | 3/8、3/4 |
| 7 | 基礎題3 | 2101969 | 1/2、1/6、5/6 |
| 8 | 基礎題4 | 2101970 | 1/3 |
| 9 | 基礎題5 | 2101984 | 選 2、4 |
| 10 | 基礎題6 | 2101985 | 1/5、1/2、7/10 |
| 11 | 基礎題7 | 2101986 | 7/8 |
| 12 | 基礎題8 | 2101987 | 5880 |
| 13 | 基礎題9 | 2101996 | 18/43 |
| 14 | 進階題10 | 2101988 | 互斥 3/10；獨立 3/5 |
| 15 | 進階題11 | 2101989 | 7/12 |
| 16 | 進階題12 | 2101990 | 放回 4/27；不放回 3/5 |
| 17 | 進階題13 | 2101997 | 6/11 |
| 18 | 進階題14 | 2101998 | x=5 |

章末題不記錄 Skill 掌握，也不計卷分。單題換題只更換目前題位。

## 原題、變題與圖表

- seed 0 保留教材原題。例題11 與例題13 在兩個小題前補上 `(1)`、`(2)`，題目文字其餘內容與來源相同。
- 42 個來源提供變題。隨堂練習4、隨堂練習14、進階題12 固定使用可評分的教材原題，`generator_mode` 為 `original_fallback`，`variation_available` 為 false。
- 隨堂練習4 的原圖畫出 12 格，進階題12 的原圖畫出 2 顆紅球與 4 顆白球，因此固定原題，避免題圖與變題數字矛盾。
- 隨堂練習14 是客觀與主觀機率的概念多選題，固定原題以保留敘述語意。
- 例題8 保留情境原圖，題目中的命中率可以變動；原圖沒有數值。
- 三張原圖都放在可手寫的題幹層，位置為 `stem_with_handwriting`。沒有放入解答圖。
- 例題5、隨堂練習5、隨堂練習12 保留題幹中的原生 LaTeX 表格，並帶有 `table_data`。隨堂練習5 重放例題5 的同一張表。
- 隨堂練習13 的題面包含盛行率 5%、患病者陽性率 99%、未患病者偽陽性率 0.2%，原題答案為 9481/9486。

教材預稽核把隨堂練習10 記為 1400。來源題面的獎金是 1600 元，兩人實力相當，前 2 局皆甲勝，先勝 3 局者得獎。乙必須連勝接下來兩局才能贏得比賽，機率為 1/4，甲贏得比賽的機率為 3/4，甲應分得 1600×3/4=1200 元。候選採用 1200。

## 判分

- 機率欄接受等值分數、小數、LaTeX 分數與百分數，並拒絕超出 0 到 1 的值。
- 隨堂練習12、隨堂練習14 與基礎題5 是多選。正確選項次序可以調換，重複選項判錯。
- 例題11 的一般項接受 `1-(4/5)^n`、對應的 LaTeX 與 `1-0.8^n`。最小正整數 n=21。
- 進階題14 的欄位是 `x`，表示題目中 \(x\)％ 的 x。接受 5 與 5%，拒絕 .05 與 0.05。
- 漏填的小題記為 `missing_part`，提示補齊。已填且答對的小題仍記為正確，答錯的小題可以修改後再送出。
- 基礎題4 依題面順序：先從甲袋取一球放入乙袋，再從乙袋取一球放回甲袋。
- 基礎題8 每答對一題得到該題獎金，期望值為 5000×[(3/5)+(3/5)²+(3/5)³]=5880。
- 進階題10 的互斥與獨立分成兩個欄位。

## 提示與鍵盤

每題有三個 AI 提示。第一個提示說明解題方向，不包含答案。初始學生資料不含答案與參考解。

機率作答的額外快速鍵包含括號、斜線與負號。例題11 另提供 n。數學鍵盤第一面原有的數字、小數點、分數與次方維持原樣。

## 標準正式包 recipe

1. 確認快照雜湊為 `d5d2e301e636db979ec3ca105faa6bd6ab0a8b10b2f87b03a50117d757f1a452`。
2. `.gitattributes` 對 `core/domain/promoted/math4a_u07_conditional_probability/**` 設定 `text eol=lf`。
3. 在 checkout 之外建立未核准 bundle：

   ```powershell
   python scripts/build_math4a_u07_release_bundle.py --bundle "$env:TEMP\mathb-4a-u07-inspect\release-bundle" --reviewed-commit f7714dca
   ```

4. Manifest 與 wrapper 樣板位於 `reports/math4a_unit07_release_candidate/manifest_templates/`。狀態為 `manifest_template_not_installed`，人工審核為 `not_approved`。四個 Skill 的 component 數為 16、20、8、1，合計 45。已安裝的 wrapper 沒有變更。
5. `core/gencode/checker_registry.py` 登錄 `math4a_u07_verified_answer_checker`。登錄 checker 不會啟用 domain。

標準 preflight 結果為未通過，阻擋項目只有兩項人工審核：

- `human_review_not_approved`
- `approved_revision_mismatch`

Bundle 包含 45 個 operation、90 個 smoke case 與 4 個 Skill 綁定。審核狀態為 `not_approved`。發布設定維持 `review_candidate_not_released`。

## 隔離測試

- 單元07 候選、發布候選、學生入口與單元07 Stage 1 審核：43 passed。
- 45 個來源的 seed 0–39 檢查正確答案、錯答與漏答。
- 同一組 seed 檢查機率介於 0 到 1、題面分數分母非 0、選擇題選項不重複且正確組唯一，以及進階題14 的逆推條件有解。
- 技能練習入口與章末入口使用相同的來源 component 與 operation。
- 隔離學生入口使用暫時 SQLite。
- 單元05、單元06 回歸：17 passed，53 skipped，1 failed。失敗項目是單元06 `binding.py` 在工作目錄中的換行為 CRLF；Git 索引中的該檔為 LF。本次沒有修改該檔。
- `git diff --check` 通過。

瀏覽器畫面沒有另外開啟檢查。學生入口的題目資料、圖檔雜湊、表格資料與送出判分由上述 HTTP 測試檢查。

## 結案六項

1. 教材 Stage 1：正式 Stage 1 已完成，提交為 `f7714dca`。快照雜湊與指定值一致，共 45 列、3 張已核題圖。Stage 1 審核測試通過。
2. 原題完整性與 Fallback：45 個來源的 seed 0 保留教材原題，例題11 與例題13 補上小題編號。隨堂練習4、隨堂練習14、進階題12 固定使用可評分原題。§0.2.1 的缺圖檢查與執行失敗退回原題仍是 IMPLEMENTATION_GAP。本單元候選來源沒有缺圖題。
3. Gencode V3 已核准的覆蓋範圍：沒有已核准的單元07 Gencode V3。候選保留全部 45 個來源；42 個來源提供變題，3 個固定原題來源保留原題。
4. 未通過題型及原因：沒有不評分的來源。未核准 bundle 的阻擋項目只有 `human_review_not_approved` 與 `approved_revision_mismatch`。
5. 教師人工審核：`not_approved`，等待 Dot 獨立驗收。
6. 正式發布及學生端狀態：未發布。registry 保持未啟用，manifest 與 wrapper 沒有寫入正式位置，沒有執行 verify-live。正式服務不需要因本候選重啟；若日後正式啟用，再由管理者決定重啟。

提交不包含教材 PDF、DOCX、圖檔、資料庫、快照或憑證。
