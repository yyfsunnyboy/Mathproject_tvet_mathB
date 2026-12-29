# Gencode V3 日常執行 SOP（v1.18-Lean）

> 本文件是唯一日常主要 SOP，涵蓋教材 Stage 1 到學生端驗收。
> 欄位、Answer Type、Checker、Gate 定義以 [Specification](./SOP_Gencode_AgentSkillV3_Specification.md) 為準。
> 時序、狀態與 recovery 以 [PipelineFlow](./SOP_Gencode_AgentSkillV3_PipelineFlow.md) 為準。
> 本文件不創建 V3.1，也不修改正式契約；衝突時停止猜測，回查相應權威。

## 一頁式管線入口

`Authoritative DOCX + 配對 PDF → Stage 1 匯入封板 → Gencode V3 → Domain Function → Generator → Canonical Oracle → Shared Checker → Sandbox / Gate → Publish → 學生端驗收`

| 看見的問題 | 先查的責任層 | PASS / FAIL / STOP |
| --- | --- | --- |
| 題幹、公式、圖、Skill 錯位 | authoritative source / Stage 1 | 來源不可信即 FAIL；Stage 1 未封板即 STOP Stage 2 |
| 數學操作錯或能力缺失 | Domain Function / Capability | 先重用；Exact Readiness 未過即 STOP rebuild |
| 出題參數、題意或 payload 錯 | 該題 Generator | 只修該元件及共用依賴，不重建整條管線 |
| canonical answer 錯或缺 | Source Oracle / verified Domain operation | Oracle Gate 未過即 FAIL VERIFIED |
| 等價答案誤判 | Answer Contract / Shared Checker | 修相應 checker；不可用答案顯示反推評分 |
| staging 或學生端失敗 | Phase 3 / runtime | Publish Gate 未過即 STOP；已發布按既有回滾流程 |
| 無可用 Generator，題目仍需練習 | 原題 Fallback（§0.2、§6.1） | 原題完整即作單次練習；缺圖、缺答案或 Checker 標記不可用，不阻擋其他已驗證題 |

詳細 PASS 條件和狀態名稱只查 Specification、PipelineFlow 相應章節。

## 0. 開工與停止

1. 先讀 Repository 根目錄 `AGENTS.md`；依任務只讀本 SOP 的相關節。新單元導入必先讀 §0.2。
2. 確認工作樹、現有成果、教材來源、Skill、DB tracker 與發布狀態。
3. 將項目分為 complete、partial、missing；保留有效成果，只處理缺口。
4. 根因已明時修正責任層；不得逐題補丁、無限重試或重跑已通過 Gate。
5. 工具同一操作連續失敗兩次即停止並報告證據與阻礙。
6. Gate 通過且驗收完成即結案，不自動開始下一單元。

### 0.1 Unit-Level Workflow

`教材匯入（Stage 1 封板）→ Gencode V3 完整單元流程 → 一次性驗收與發布 → 下一 Unit`

1. 工作單位是整個 Unit，驗證單位仍是 Component；不逐 Skill、逐 Gate 要求人工確認。
2. 已授權範圍內自動依序完成 Domain 盤點、Generator、Bundle（`ready_for_human_review`）與隔離演練；原有所有必要 Gate 一個都不省略。
3. 只在真正的 Blocker（來源不可信、Gate 失敗、需要正式寫入）或 Promotion／Publish 授權時中斷；每個 Unit 集中進行一次人工發布核可。
4. 不追求 100% 覆蓋率：已 verified 的 Component 依 §6 Partial Publish，其餘保留 DEFERRED 與理由；Generator 覆蓋率與教材可用率依 §0.2 分開報告。
5. 已驗證且未受影響的成果不重跑、不重建；只處理缺口與受影響元件。
6. 最終一次回報 PASS／DEFERRED／Blocker 與是否需要發布授權、是否需要重啟 Flask。

### 0.2 單元導入核心原則：教材可用性與 Generator 分離（MUST）

適用於普高（`gh_`）單元的教材匯入、GenCode V3 與學生端出題；技高練習仍依 [VOCATIONAL_PRACTICE_RUNTIME_CONTRACT](../../VOCATIONAL_PRACTICE_RUNTIME_CONTRACT.md)，本節不取代。技高 B1 已驗證的「Runtime `problem_type_id` 題型掌握制／完成 MsgBox／同章導航」見該契約 **§12**（預設不自動套用到 B2～B4）。每個新單元開工前必讀本節，以下決策視為已定案，不逐單元重新討論。

1. **教材匯入與 Generator 發布是兩個獨立階段**：Stage 1 READY（§2.3 封板）證明教材完整，文字、公式、表格、圖形與 Skill 綁定均已保留。Generator 未完成不得阻止已封板教材的原題練習；Generator 成功也不能掩蓋 Stage 1 缺陷（§5.1）。
2. **Generator 優先，原題 Fallback 保底**：每次學生取題時——
   - A. 有正式發布且 Runtime 可用的 Generator：以 GenCode V3 動態生成，可重複練習。
   - B. 沒有 Generator、未通過驗證、尚未發布或執行失敗：依 §6.1 Fallback 契約提供正式教材原題，作單次練習。
   - Fallback 必須保留完整題幹、公式、原始表格及圖片；缺必要資訊的題目（例如「承例題 N」卻沒有該圖）不得出題。
   - 單次練習的重複控制沿用既有紀錄機制，避免同一學生無限制重複取得完全相同的原題。
   - 原題、圖片、答案或 Checker 不完整時，明確標記不可用，或依 §6.1 走未評分自學；不得假裝出題或評分成功。
   - 此「原題 Fallback」不是 PipelineFlow §10 已廢除的「全域 Generic Domain Fallback」；跨 Domain 借用 Generator 仍禁止。
3. **不強制 100% Generator**：Generator 覆蓋率與教材可用率分開報告。允許部分題型使用 V3、部分使用原題 Fallback，無法安全生成者列為待改善（§6 DEFERRED）。不得為了覆蓋率犧牲原始數學語意、表格、圖形或答案正確性。
4. **人工審核不依賴正式發布**：優先沿用既有 Candidate Preview、Sandbox Preview 或教師審核入口，讓教師檢視生成題目、圖形、答案及 Checker 結果後再決定核准。不得為了讓教師看到題目，把未核准 Generator 部署給正式學生；也不以複製整個專案或新增 Flask port 作為例行審核方式。現有預覽能力不足時，先回報最小缺口並停止，不自建第二套系統。
5. **停止條件**：同一 Generator 經既有 V3 修復與驗證流程後仍有必要能力缺口時，記錄失敗原因與責任層、保留已通過成果、將不合格題型標為 DEFERRED，並確認可否安全退回原題 Fallback；不為完成當前單元無限增加 revision。只有影響學生作答正確性、系統安全或正式契約的問題，才阻擋**對應功能**的發布，其餘已驗證部分照 §6 Partial Publish 處理。
6. **固定結案報告**：依 §7 第 13 點的六項回報。Generator 覆蓋率未達 100% 不等於整個單元不能使用。

#### 0.2.1 Runtime 支援現況

依 2026-11-03 第二冊 Unit 8 唯讀查核。EXISTING＝已實作；DOCUMENTATION_GAP＝已實作、由本節補上 SOP；IMPLEMENTATION_GAP＝本節要求但程式尚未支援，詳見 [KnownIssues](./KnownIssues_TechnicalDebt.md)。非 EXISTING 項目不得在報告中寫成已完成。

| 原則 | 狀態 | 證據或缺口 |
| --- | --- | --- |
| 無 Generator 時仍可取得原題 | EXISTING | 無已發布 facade 時，`/get_next_question` 回傳 `route_mode=textbook_example`（`core/routes/practice.py`） |
| 已發布 V3 Generator 優先 | EXISTING | `core/generator_route_resolver.py` 以已發布 facade 為先 |
| 未驗證、未發布、未 Promotion 的成果不進學生端 | EXISTING | Phase 3 只封裝 verified；候選 Domain 未 Promotion 時不在 store、不註冊 |
| 原題保留題幹、公式、LaTeX 表格與已驗收圖片 | DOCUMENTATION_GAP | `problem_text` 原樣送出；圖片只取 `notes.image_assets` 中已驗收者 |
| 缺必要圖片或資訊的原題標記不可用 | IMPLEMENTATION_GAP | Fallback 不檢查 Stage 1 封板與 required visual。個案：Unit 8 id 12930 已於 2026-11-03 在正式 DB 單筆補綁 12926 長條圖（P0-A，`reports/gh_math2_unit8_fallback_repair/link_12930_visual.py`），重新匯入會遺失 |
| 無答案或 Checker 時明確不可用或未評分 | 部分 EXISTING | 已實作：`configs/fixed_textbook_practice.json`（graded／ungraded）與 `UNGRADED_SELF_STUDY_SKILLS`；Unit 8 四個 Skill 已列入 `UNGRADED_NO_VERIFIED_ANSWER_SKILLS`（P0-B，5001 已驗收，5000 待重啟載入）。缺口：其他未登錄原題仍以空答案出題，送出顯示「模組載入錯誤」 |
| Generator 執行失敗時退回原題 | IMPLEMENTATION_GAP | 重試用盡後回傳明確出題失敗，不退回原題 |
| 單次練習的重複控制 | IMPLEMENTATION_GAP | 只有 session 內依 id 循環並避免連續同題；沒有學生層級持久紀錄，一輪後或重新登入會重複 |
| 同一 Skill 混合 V3 與原題 | 部分 EXISTING | `core/textbook_order_practice.py`：Skill 有 fixed 登錄列時依 Stage 1 閱讀順序混合；否則已發布 Skill 只出 Generator 元件 |
| 覆蓋率與可用率分開、停止條件、結案六項 | DOCUMENTATION_GAP | 本節、§6 與 §7 第 13 點 |
| 未發布即可供教師預覽 | IMPLEMENTATION_GAP | `/admin/textbook-examples/<id>/v3-preview` 僅限 admin，且需 tracker `verified`、`reports/gencode_v3_dryrun` 產物與已註冊 Domain（等同已 Promotion）；`/admin/domain-bootstrap/gaps/<gap_id>/preview` 只服務自動 Bootstrap gap，回傳最多 5 筆 JSON 樣本，無學生頁呈現、圖形或 Checker 試答 |

#### 0.2.2 開工預設決策

1. Stage 1 封板後，未發布 Generator 的題目預設由原題 Fallback 提供，不等 Generator。開工時先檢查 §0.2.1 的 IMPLEMENTATION_GAP 對本單元的影響（缺圖、無答案、無 fixed 登錄），列入結案報告。
2. 教師審核沒有符合規則 4 的入口時，回報缺口並停止；不主動提議複製專案、新增 port 或為審核而正式發布。
3. Generator 達停止條件即列為 DEFERRED，不再新增 revision。
4. 正式發布只含已 verified 且經人工核准的部分，其餘題目維持原題 Fallback 或明確標記不可用。

## 1. 權威與作業邊界

- 一道教材例題對應一個獨立 component：`component_id = src_<textbook_example_id>`。
- DB 有教材紀錄不代表 authoritative Stage 1 完成；舊 tracker `verified` 不抵銷來源變更。
- 教材來源、Skill binding、公式、圖片、題幹或答案契約變更時，重新判定受影響 Gate。
- Generator、Oracle、Validator 分離；Generator 只抽樣、呼叫 Domain operation、組裝 payload 與 contract。
- 不把 `fixed_domain_key` 存在、可編譯、schema 通過或 placeholder 當 Capability ready。
- 不降低數學、來源、發布 Gate 以增加 published 數量。
- 不以歷史案例、技術債或舊 Master SOP 覆寫兩份正式權威。

## 2. Stage 1：教材匯入與封板

### 2.1 找到 authoritative source

1. 原始 DOCX 是教材文字、題目結構與順序的主要權威；配對 PDF 是圖形與視覺資訊的權威。
2. 先查 project-local 原始 DOCX／PDF 及其 provenance，再考慮外部來源。
   網頁 V3 依 DB 匯入來源紀錄定位 `textbook_import/uploaded_sources/{curriculum}/{volume}/` 的永久檔，驗證完整 SHA-256；`textbook_import/source/` 為既有人工來源，不是網頁上傳的唯一預設位置。舊紀錄無永久路徑時，只能在相同學制／冊別內以完整雜湊唯一比對，不能猜檔名或混用版本。
3. 記錄來源 identity、hash／size、版本與對應學制、冊別、章節、Skill。
   網頁上傳的同內容重傳重用永久檔；同名異內容保留不同雜湊版本，不覆蓋。匯入前保存狀態僅為待匯入，不代表 Stage 1 PASS；來源版本變更須重驗受影響 Gate。
4. `*_Latex.docx`、converter output、temporary／staging／failed artifact 只能當中間產物。
5. 原始檔與轉換檔並存時，明確排除後者；來源不能唯一確認則 Gate FAIL。
   來源紀錄可驗證且永久檔存在時，不得因人工來源目錄缺檔判為來源缺失；真正缺檔或雜湊不符才回報來源缺失／驗證失敗。

### 2.2 結構與數學保真

1. 解析 DOCX 段落、runs、style、表格、錨點與順序；區分 section 與 skill heading。
2. Skill candidate 依教材結構抽取、去重，進行 `KEEP / MERGE / CONCEPT_ONLY` 決策。
3. Example → Skill 先依 heading span，章末題用可稽核 deterministic binding。
4. MathType/OLE、OMML、Symbol、負號與 template record 均通過共用 fidelity 檢查。
5. `MATH_PARSE_FAILED rows/tokens` 與 conversion failures 必須為 0；不可用 `FORMULA_MISSING=0` 掩蓋 parse corruption。
6. 每張 `QUESTION_REQUIRED` 圖像保留 DOCX anchor、題目 region、PDF page／bbox、文字與唯一配對證據。
7. Required visual unmatched 或錯掛均阻斷正式匯入；不要做 example-specific 修補。

### 2.3 Dry-run、匯入、封板

1. Dry-run 查題目總數、例題、隨堂練習、習題的分題與來源一致性，以及順序、公式、圖片、mapping、duplicates、學制／冊別／章節／Skill binding。
2. Dry-run 對 examples、skills、outline、mappings、assets、tracker 等所有 persistent state 寫入必須為 0。
3. 以 before/after row count、hash 或 snapshot 證明無寫入；否則 Gate FAIL。
4. 所有阻斷項 PASS 才以明確 transaction/write scope 執行正式 import。
5. 匯入後重查數量、順序、anchors、skill IDs、公式診斷、required visuals、頁面及狀態。
6. 封板記錄 authoritative source、Gate 證據與版本；Stage 1 未封板不得依舊 DB 開始新 Generator。
7. 中斷或失敗先查 transaction 與已寫入範圍，不把 half-import 宣稱完成。
8. 重匯入須明確界定 write scope 並保護正式 DB、既有有效教材與學生作答紀錄；不可用全域清空代替局部修復。
   普高教材建置期間，同單元網頁重新匯入預設取代舊版：先核對來源、顯示範圍並確認，備份後在新版寫入的同一交易清理舊題與該單元無效 `skill_curriculum` 綁定（不刪 Skill 與 Domain Function）；多份來源範圍不明或有作答關聯時停止。匯入成功仍須獨立通過 Stage 1 封板。
   例題、隨堂練習、習題（含「戊.習題」）只是來源類型，不得自動建立 Skill；無法可靠判定數學 Skill 時標記待確認。已驗證且仍有效的 Domain Function 重用，不隨教材版本刪除。
   教材管理列表依題目自身 `source_volume`／`source_chapter` 歸屬，共用 Skill（如 `gh_Exercises`）不得造成跨單元顯示；清理範圍不得以 Skill 名稱或 ID 範圍界定。匯入確認視窗選「否」＝保留舊題、維持原匯入行為。
   來源題幹被截斷（題尾缺小題或條件）時，只修該題 `problem_text`：依 authoritative DOCX／PDF 逐字還原，保留 `raw_problem_backup`、`question_anchor` 與 Skill 綁定，於 `notes` 記錄修復來源與原文；修復前備份 DB；無法由來源確認的內容不得推測。範例：`reports/gh_unit11_repair/repair_truncated_stems.py`。
   已被新版取代的舊版題目，確認無作答、Tracker、圖片及其他參照後，先備份 DB，再以明確範圍的交易實體刪除；不使用連鎖刪除，也不以軟停用機制長期與新版並存。
9. **WARNING**：DB 已有教材只證明曾寫入，不證明 authoritative source 已驗證；Stage 1 PASS 前不得正式進 Stage 2。

## 3. Stage 2：Gencode V3 Generator

### 3.1 盤點與重用

1. 逐題盤點 source fidelity、作答拓撲、既有 component、Domain、Operation、Capability、Oracle。
2. 優先沿用已完成且對目前來源仍有效的 Generator／Domain 能力。
3. 對已有能力檢查 Exact Capability Readiness，而非只看名稱或舊 verified 標記。
4. 只有真正缺失的共用能力才新增；先定義責任、input/output、canonical contract 與覆蓋題目。
5. 禁止逐題複製數學公式、以不相關題型映射或讓 fallback-only 進入 production。
6. **WARNING**：不得因新單元重新打造已有的數學能力；先確認舊能力對新教材來源仍有效。
7. Generator 須保留來源必要特徵（核心推理、條件、作答拓撲、必要情境／圖表）；可共用 Domain，但不得以空 constraints 抹平來源差異（Specification §2、§9）。
8. 經核准的 Skill 歸屬更正須使 DB `skill_id`、Tracker、Manifest／Wrapper 與 Runtime 一致；未核准不得改正式 DB（Specification §3）。

### 3.1.1 Domain Function：共用數學能力

1. 依數學概念與語意設計，避免綁課本章節或單一 `example_id`。
2. 例：絕對值方程式／不等式解集、多項式運算／因式分解、函數與座標關係、數線分點／比例。
3. 每個函式說明 input、output、定義域、邊界情況與數學不變量。
4. 支援多個 Generator 重用，可提供或支援 Canonical Oracle，不複製現有共用能力。
5. Domain 負責數學計算；Generator 負責取樣與組題；Checker 依 Answer Contract 判學生答案。
6. Domain 數學正確性須有必要測試或獨立驗證依據，涵蓋代表值與邊界值。
7. **WARNING**：Generator 與 Checker 共用同一段錯誤邏輯不能互相證明正確；必要時使用獨立手算、正式來源或另一種驗證方法。

### 3.2 Capability Gate

1. 查 shared implementation、registry、taxonomy/fixed-domain、adapter、contract、validator、tests 與 invariants。
2. 缺 operation 時依 PipelineFlow 的 Extension／Bootstrap／Healer 隔離流程處理。
3. `pass`、`NotImplementedError`、固定空回傳、無 assertion、僅編譯或僅 schema 不能算 executable。
4. Exact Readiness 與 Executable Workspace Gate 均 PASS 後才能 `ready_to_rebuild`。
5. 對每題獨立 rebuild 與驗證；不得把一題成功視為整個 Capability 的發布資格。
6. 已 Promotion 的 Domain 套件以 hash 鎖定；新增 Operation 或題型 kind 時建立新 revision（`revision_000N`）與新 Bundle，經人工核准後才 Promotion，不就地修改已核准套件。
7. Promotion 前先在臨時 store 與 DB 副本做隔離演練（範本：`reports/gh_unit11_deploy/rehearse_unit11*.py`），並確認正式路徑零寫入；核准步驟由人工記錄於 Bundle 的 `review` 區塊。
8. Adapter 與 Domain 程式須同時相容 Python 3.11 與 3.14：f-string 運算式內不得含反斜線，LaTeX 片段以模組常數組合。

### 3.3 Component 與答案權威

1. 每個 `textbook_example_row` 保留自己的 component、source、metadata、hint 與 tracker。
2. 有教材例題即保留 component 存在性；未通過 Gate 的 component 不進 wrapper/publish。
3. Source Fidelity 與 Answer Oracle 分開判斷；學生版無答案不自動否決 VERIFIED。
4. Oracle 僅用正式來源或通過 Exact Readiness 的 verified mathematical operation。
5. 禁止從 generator output、學生答案、LLM 猜測或前端反推 canonical answer。
6. VERIFIED 依 Specification §10.6 的完整充要條件，不以 `correct_answer` 欄位存在代替。

## 4. Answer Contract、Checker 與 UI

1. Nested `answer_contract` 是作答與批改權威；legacy 外層欄位僅供相容，衝突由 Gate 擋下。
2. 正式 Answer Type 僅依 Specification §4–§6：`short_answer`、`single_choice`、`multi_part`、`table_fill`、`drawing`。
3. Presentation mode／input widget 與 Answer Type 分開；不自行宣告第六種 Answer Type。
4. 一般填充／簡答用 `short_answer`；單選用 `single_choice`，正解 mapping 必須語義正確。
5. 多小題逐 part 保存 canonical answer 與 grading；表格填空逐 cell 保存答案。
6. 作圖題依 drawing contract 的 reference／rubric 與正式 grader；不可偽造文字答案。
7. 應用問題依實際作答拓撲選現有 Answer Type；不可憑敘述題另創分類。
8. `answer_contract → runtime dispatch → core.checkers` 是評分路徑；local `check()` 不得另立權威。
9. 等價判分遵守 Specification §8.4 與[數學答案檢核原則](../數學答案檢核原則_v1.12_20260908.md)。
10. 區分數學等價、required form、parse failure 與 checker crash；後兩者不可靜默判錯。
11. 數學等價判分與正確答案顯示分離；顯示只能從 canonical `answer_contract` 經 backend submit response。
12. 送出前不得曝露 canonical answer；`answer_format_example` 等格式提示不得等於正解或包含當題答案成員，須跨變體檢查；答錯後依 Answer Type 顯示正解或正確格式。
13. 不等式回饋優先顯示含 `x` 的不等式；題目明確要求區間形式時依題目要求。此為待核對的 Unit 2 經驗，正式契約未明訂前不得作 Gate 規則。
14. 數線拖曳、手繪、AI 判圖只按已存在的作答契約執行；目前三者的完整分流契約待確認，不自行升格為新規範。
15. 不以 AI 判圖替代正式 drawing grader，除非正式契約明確授權。

### 4.1 Shared Checker 的已定義範圍

- 數學答案採 `safe parse → normalize → mathematical equivalence → optional required-form validation`，核心是數學語意，不是完全相同字串。
- 代數式依相應 expression checker 判等價；方程式依相應 equation checker 判等價，不比較左右文字順序。
- 解集類以相應 solution-set／inequality／interval checker 比較；不等式與區間可否互通仍以該題 `answer_contract`、required form 及 checker 支援範圍為準。
- 數值類依契約處理等價分數、小數、正負號；小數容差與表示限制必須由契約指定。
- 不同順序但語意等價的答案須由專用 checker／semantic mapping 處理；不能一律用同一字串 parser。
- `multi_part` 各 part 用自己的 contract；`single_choice` 用選項語意 mapping；`table_fill` 逐 cell；`drawing` 用正式 rubric／grader。
- 無法安全解析或可靠判定時回報 parse／checker error，不猜測為正確，也不靜默判錯。
- 禁止單題硬編答案、特殊字串、放寬判分；不得把尚未實作的智慧判分宣稱已上線。
- 正確答案顯示是提交後 feedback，來源為 canonical answer；不參與 grading authority。
- 共用 checker 新增可解析的解集原子（例如 `x=a`、`x≠a`）屬契約擴充：保留既有測試並加入對應的等價與錯答案例，影響範圍須寫入 Bundle 核准說明。
- 題型與 checker 對照（Unit 11 實例）：不等式解集→`inequality_solution_checker`；根的集合／複選→`solution_set_checker`；方程式→`equation_checker`；多項式→`expression_checker`；選擇→`choice_label_checker`；多小題→`multi_part_answer_checker`；作圖→`free_response_drawing_checker`。

## 5. 必要驗證與 Sandbox

### 5.0 Impact-Based Testing（MUST）

| 變更 | 最小必要驗證 |
| --- | --- |
| 純文字／SOP | Markdown 連結、引用、`git diff --check` |
| 單一 UI／CSS | 對應頁面及受影響互動 |
| 單一 Generator | 該元件出題、答案、必要回歸案例 |
| Domain Function | 該函式及所有已知直接依賴它的 Generator |
| Shared Checker | 受影響答案類型的等價與錯誤答案 |
| 教材匯入 | 本次範圍完整性、來源一致性、資料保護 |
| 正式 Gencode Publish | 正式契約規定的全部必要發布 Gate |

先界定直接影響、優先用現有測試、先跑最小單元；失敗只追該案例與直接依賴。
只有證實共用契約受影響才擴大至相關消費端；正式契約若要求更廣範圍不得擅自縮減，需簡述理由。
不因單一 Generator 重跑 B1–B4／所有普高單元，也不因單一 Checker 測所有無關題型。
相同測試 PASS 後，沒有新相關修改不得重跑；只記錄 PASS/FAIL 與失敗原因，不貼大量日誌。
禁止無理由全域 pytest、全技能 seed sweep 或完整瀏覽器巡檢；數量多不等於修正品質高。
未經授權不得完整複製 Repository，也不得為單一功能修復另建大型 baseline 專案副本；Impact-Based Testing 以就地唯讀分析、最小受影響測試與既有隔離 sandbox／DB 副本為準。
Stage 1 封板、Capability Promotion、正式 Publish 仍執行所有必要 Gate，優先使用仍有效的既有證據。

### 5.1 正式 Gate

1. Stage 1 與 Stage 2 Gate 獨立保存證據；不得用 Generator 成功掩蓋教材匯入錯誤。
2. 逐 component 驗證 import/execute、canonical answer、contract、正解接受、錯解拒絕。
3. 適用時驗證等價解、required form、undefined case 與 no duplicate math。
4. 依現有 20 deterministic seeds 協定做正式 component 驗證；seeds 不能充當 Oracle。
5. 失敗時按責任層修復，再只重跑受影響驗證；已通過且未受影響的 Gate 不重跑。
6. Sandbox／staging 中驗證 wrapper、manifest、thin facade、per-component selection 與 generation。
7. 正式發布前查 Source Fidelity、Answer Oracle、Exact Readiness、Executable Workspace、Validator、Answer Contract、Shared Checker。
8. 另查 Specification 與 PipelineFlow 規定的 Phase 3 publish eligibility、runtime smoke 與人工審核位置。
9. Staging 失敗不得 promote；修正通用責任層後重新驗證 staging。
10. 驗收報告分開列出 Source／Verified Component／Core Problem Type／Preserved Presentation Variant／Runtime Selectable；不得只用 Component 數量代表多樣性（Specification §2.2）。

### 5.2 增量驗收（新增元件或新 revision）

1. 只重建受影響元件（部署腳本的 `ONLY` 範圍）；已發布元件不重建、不重跑。
2. 發布後執行 `verify-live`（manifest 數量與規格相符、tracker 全為 verified、wrapper 判分）與 `accept`（新程序、Flask test client、DB 副本；不寫學生紀錄、不呼叫外部 AI）。
3. 教材管理頁以 DB 副本確認該單元清單與教材題數一致。
4. 不重啟正式 Flask：Skill 綁定於服務啟動時載入，重啟由管理者決定，結案時回報「需要重啟」。
5. 部署腳本範本：`reports/gh_unit11_deploy/deploy_unit11*.py`（backup → promote → quarantine → rebuild → publish → verify-live → accept）。
6. 已發布能力要新增 operation 或元件時，建立新的 Bundle revision（含新增套件檔、`approval_scope` 註明為增量），不覆蓋、不重建已核准並已 promote 的歷史 revision；部署紀錄以 revision 區分檔名。

## 6. Partial Publish、DEFERRED、回滾

1. Phase 3 只封裝 VERIFIED component；failed／未 ready／來源或 Oracle 不合格者保留明確 exclusion reason。
2. Partial Publish 是合法流程，少數 DEFERRED 題目不阻擋其他已 verified 題目上線。
3. `DEFERRED` 是待辦／排除記錄；不要擅自寫成 production tracker 未定義的 enum。
4. 每個排除題保留 source、reason、責任層、後續條件及對應 tracker 證據。
5. 發布前記錄現行 manifest、wrapper、DB／教材版本與可回復點。
6. Publish 後 smoke FAIL：停止擴大發布，查明現有部署回滾機制後回復至最近已驗收版本；具體命令不由本 SOP 自創。
7. 回滾後核對 runtime selectable、manifest 與服務狀態，保存失敗證據。
8. 不因回滾或 DEFERRED 降低 Gate，也不將未驗證 component 偷放進 wrapper。

### 6.1 無可用 Generator 的教材原題 Fallback

原則見 §0.2 規則 2；現況與缺口見 §0.2.1。

1. 觸發：Skill 沒有已發布且可載入的 runtime facade。`/get_next_question` 回傳 `route_mode=textbook_example`（`route_reason=no_generator_serve_textbook_example`），送出該 Skill 綁定之 `TextbookExample` 的 `problem_text`（含 LaTeX 公式與 `array` 表格），以及 `notes.image_assets` 中已驗收的圖片；送出前不曝露答案。
2. 順序：一般情況依題目 id 在 session 內循環，以 `current_textbook_example_id` 接續，不只靠會被 session 精簡的欄位，並避免連續重複同一題。Skill 若有 `configs/fixed_textbook_practice.json` 登錄列，改依 Stage 1 閱讀順序（`question_anchor.source_order`）混合已發布元件與登錄原題，未登錄列不出題（`core/textbook_order_practice.py`）。
3. 評分：原題只有在 `fixed_textbook_practice.json` 以 `graded` 登錄時才評分（需獨立推導的參考答案與 answer contract，並以題幹 SHA-256 綁定）。以 `ungraded` 登錄，或 Skill 列入 `UNGRADED_SELF_STUDY_SKILLS`（目前為 `gh_MathematicalInduction`，以及經 `UNGRADED_NO_VERIFIED_ANSWER_SKILLS` 列入、顯示「沒有經驗證的標準答案」提示的 Unit 8 四個 Skill）時，為未評分自學：不判對錯、不用自由文字或 AI 回饋當正式判定，也不寫入答題紀錄、連續答對、學習進度或掌握度。
4. 新增 fixed 登錄或 opt-in 須有可稽核的答案／解法依據並驗證影響；不得宣稱未登錄的原題已可評分，也不得宣稱其他 Legacy Skill 已支援未評分模式。
5. 已知缺口（§0.2.1 IMPLEMENTATION_GAP）：未登錄原題以空答案出題、送出顯示錯誤（Unit 8 已個案處理）；未檢查 required visual（Unit 8 id 12930 已個案補綁）；沒有學生層級的重複控制；Generator 執行失敗不退回原題。結案報告須逐項列出受影響題目，不得寫成可用。

## 7. 學生端驗收與結案

1. 每個已發布 Skill 驗證 wrapper import、manifest/component count、可選取、可生成、無 fallback／duplicate。
2. 逐 Answer Type 驗證呈現、提交、正解／錯解及適用時等價解；practice HTTP 成功。
3. 提交後錯誤回饋顯示 backend canonical answer；單選顯示 label 與 option text，多小題／表格逐項顯示。
4. 作圖僅顯示 contract 所有的 reference／rubric；數學內容走共用渲染，分數按正式顯示規則。
5. 圖題驗證 required image、scratchpad background 與 clear 只清筆跡。
6. Teacher-facing ONLINE 以 production manifest、wrapper、runtime facade、component selectable 為證據。
7. 教材 Stage 1 和 Gencode Stage 2 的封板證據分別保留，記錄 published／DEFERRED 清單。
8. 所有必要 Gate 與學生端驗收通過後立即結案；未通過者只報明確 blocker 與下一條件。
9. 問題已修、直接及必要回歸 PASS、無直接 blocker 時 STOP；報告限修改範圍、測試及理由、PASS/FAIL、相關 blocker。
10. 結案狀態分三級並分別回報：Published（manifest／wrapper 已寫入）、Runtime Verified（`verify-live`／`accept` 通過）、Live Accepted（正式服務重啟後確認載入）。
11. 正式 Flask 的 Skill 綁定與路由程式於啟動時載入；發布或修改路由後必須明確回報「需要重啟」，未經授權不得自行重啟。
12. 已通過的單元不因非阻斷性 DEFERRED 題目持續延長開發；DEFERRED 另案排期。
13. 每個單元的固定結案報告只需確認六項（§0.2 規則 6）：
    1. 教材 Stage 1 狀態。
    2. 原題完整性與 Fallback 可用性，逐題列出 §0.2.1 缺口的影響。
    3. GenCode V3 已核准的覆蓋範圍。
    4. 未通過題型及原因。
    5. 教師人工審核狀態。
    6. 正式發布及學生端狀態（第 10 點三級）。

    Generator 覆蓋率與教材可用率分開表示；覆蓋率未達 100% 不得直接等同單元不可用。
14. 技高 B1／B2 逐冊驗收及 B3 放行，依 [技高練習契約 §13](../../VOCATIONAL_PRACTICE_RUNTIME_CONTRACT.md#13-b1b2-分階段驗收與-b3-放行) 執行；必要 Gate、正式站複驗、裝置證據與待測項分開記錄。

15. **等值數值判分必測（國中、普高、技高共同；2026-12-25）。** 對每個可評分且允許數學等值答案的題型／子欄，依實際 canonical oracle 獨立計算後，使用學生實際輸入與正式 `/check_answer` 路徑執行：
    - 分數、等值未約分分數、正負帶分數（MathLive `1\frac{2}{3}` 與純文字 `1 2/3`／`1又2/3`）、正負號、有限等值小數、適用時明確循環節（`1.(6)`／`1.\overline{6}`）；不以字串相等判定，也不可把帶分數的空白移除後拼接成假分數。
    - 例：數線 `F=5/3` 與 `1 2/3`、`1.(6)` 等值；`G=-9/5` 與 `-1 4/5`、`-1.8` 等值。反例 `12/3`、`-14/5`、錯號、未指定近似時的 `1.67` 不得判對；逐欄檢查漏填及只錯一欄，完整補答後才通過。
    - 正常計算不要求學生固定格式。若題幹明確要求最簡分數、循環小數、指定精度或其他形式，仍依獨立 required-form／tolerance 契約，不能把格式要求取消來取得 PASS。
    - 共用數值正規化、checker 或輸入序列化修正，必須掃描影響面：單欄、多欄、表格、座標、解集合、算式與不等式／區間；分別驗正確等值和不等值，跨三學制跑既有回歸。QA 記錄 seed、題型／欄名、實際 MathLive／純文字送出的值、canonical、正誤結果，另列真實手寫 OCR 與未測項。任何正確等值被拒或錯值被接受皆為發布阻斷，修正後由獨立 QA 複驗再上線。

16. **先以學生真正看到的畫面驗收，再上線（國中、普高、技高共同；2026-12-25）。** 使用指定測試學生帳號，在隔離站正常進入每個新增／修改 Skill 的基礎、進階、評量與章節自我評量；逐題型／component 至少一個實際變題，等待 MathJax 排版完成再檢查。題幹、雙式聯立、分式、矩陣、表格、圖形與小題位置須清楚完整；掃描 `mjx-merror`、`data-mjx-error`、未完成 TeX（如 Missing end、Missing brace）、被裁切圖形、文字重疊等，任何公式或必要資訊不可讀均為發布阻斷。不能以 Python/JSON、Flask 路由測試或生成器 PASS 替代實際瀏覽器驗收。以學生視角在手機 390×844、平板 1024×768 與桌機確認可讀，再做錯答／漏答→正答、動態鍵盤、手寫與 AI 助教、單題重抽；獨立 QA 記錄題型、版本、seed、裝置、實際畫面與結果。共用渲染器改動須跨三學制掃描同類公式，修正後重新實測。正式部署後再用測試帳號複驗，不讓使用者逐題簽核。

17. **國中生視角與真實操作（2026-12-25）。** 獨立 QA 扮演尚未學會該節的國中生，不看後台或正解先開題，逐項判斷：題意與所求是否一眼清楚、每個問題有對應操作、選項數量及可複選契約是否一致、動態數學鍵盤能直接完成輸入、坐標刻度與點名不重疊、手機圖形是否足夠大且可手寫（雙圖窄版應上下排列）、作圖區是否就是要提交的畫布、只評文字／數值時明示作圖不計分、實際可評作圖須測錯線／對線及漏畫／重畫、錯誤回饋是國中生可理解的內容而非 JSON／例外。使用正常學生路徑與獨立測試帳號，避免多個 QA 代理共用學生會話造成假性舊題／409。相同 hostname 不同 port 的隔離 Flask 服務必須使用獨立 session/remember cookie 名，先驗證同一瀏覽器的登入、課程樹和各章自評；409 先核對 request/session Skill 與 UID，章末重抽後需直接送答，不可依賴手動重整。記錄實際下一題、重抽、錯答→修正→送出、手機與平板操作；任何學生無法完成應答、被誤導或提交失敗均需修復複驗，不以後端通過替代。

18. **學生端顯示與資源載入回歸（2026-12-29）。** 整冊／單元交付前除數學 oracle 外，逐題型檢查以下實際操作；不得以人工逐題簽核替代：
    - 一般輸入格須可見、可點且適合觸控（至少 44 px 高；公式格不可縮成空白寬度），單欄不顯示無意義「空格①」；是非及單選用按鍵、多選用真正可勾選的選項，測漏選、錯選、全對。因式分解一般相鄰括號與乘號等價，僅在題意要求時限制形式；題面、圖標以正常指數、根式呈現，不要求程式符號。
    - 單一計算／幾何／統計圖放在可直接手寫的畫布，清除筆跡保留母圖；真正需比較的多圖、共用座標／盒狀圖或表格保留同一視野，選項圖等寬不裁切，手機須實測數字與標籤。圖中資料、圖形坐標、答案與契約不可因呈現轉換而改變；密集刻度留足辨讀空間，重合中位數、斜邊等標示不混淆。
    - 若必要渲染資源首次未載入，驗證出題前有界重試及恢復，不能靜默退回錯誤下拉、缺圖或空格；重試後仍失敗須清楚提示。以隔離測試故意阻擋首次載入，查實際鍵盤／多選／手寫及送答；部署後確認資源版本與快取更新。並行 QA 使用獨立測試資料庫／會話，任何缺圖、錯路由或未完整載入均須留證並精確複驗，不因測試程式返回 PASS 而放行。

## 8. 依需求查閱的詳細契約

- [Specification](./SOP_Gencode_AgentSkillV3_Specification.md) §2–§10：component、Domain、正式 Answer Type、Checker、Gate。
- [PipelineFlow](./SOP_Gencode_AgentSkillV3_PipelineFlow.md) §3–§7：Phase 1–3、Capability recovery、publish、runtime、lifecycle。
- [數學答案檢核原則](../數學答案檢核原則_v1.12_20260908.md)：等價判定與 required form 補充。
- [普高數學一題目排版通例](../../GENERAL_HIGH_MATH1_QUESTION_LAYOUT.md)：小題分行、閱讀表格與可註記的手寫底圖。
- [KnownIssues](./KnownIssues_TechnicalDebt.md)：暫緩技術債，不能作新實作範例。
- [普高單元流程 §6](./SOP_General_High_Unit_Workflow.md#6-逐單元驗收-checklist3a4a-外部-qa-反覆問題)：3A／4A 外部 QA 反覆問題的逐單元驗收 checklist，涵蓋正常階段路徑、助教後掌握、多欄輸入、鍵盤、顯示、手寫、章末、來源及候選 Gate。
- [Complete Master SOP](./SOP_Gencode_AgentSkillV3_Complete.md)：歷史案例與詳細整合紀錄，僅在查證舊行為時選讀。
- [README](../../../README.md)：專案概觀、成熟度與文件導覽。

## 9. 跨冊移交：題庫品質、回歸與上線清單

技高 B1～B4 已驗收案例可供普高沿用流程；不能沿用技高題型 ID、分母、章末題數、考試名稱或發布設定。章末與一般 Skill 的差異及具體案例見[學生練習契約 §15](../../VOCATIONAL_PRACTICE_RUNTIME_CONTRACT.md#15-b1b4-本章自我評量與回歸驗收)。既有 §2～§7 必要 Gate 不變。

1. **教材先對帳。** 確認教材版本、章節、小節、題號、答案來源及圖表配對，再決定真正考哪個 Skill。習作、例題、統測等是來源，不是 Skill；選擇題不是統測的充分證據。保留原題和 generator 題型的一對多／多對一對照；不確定先標待核，不靠猜題補數。
2. **先分型再分段。** 以「給什麼、求什麼、關鍵解法、作答方式」分型，再放基礎／進階／評量。反求參數、獨立推理、填答與選擇不得被壓成同型；單純改數字、情境、圖例或輸入裝置不另算一型。逐卡列教材題號、Skill、題型 ID、階段、可出題／可判分與拆合理由。分母規則見學生練習契約 §12.2；自學／未上架或不可判分的內容不灌入必練分母。
3. **先遮住選項獨立驗算。** 每個受影響題型檢查不同種子及邊界；有限參數可列舉時驗全部。由學生實際看見的條件重算而非讀 generator 的答案欄自比；除唯一答案外，核對定義域、單位、圖表、解法與選項；複選則核對唯一的正確選項集合。只洗 A–D、不改題意參數或內容，不算變題。生成不保真就走 §6.1 的核准流程，不用固定原題或圖檔冒充變題。
4. **學生端實跑。** 區分「題幹、選項、解法」及「OCR、正式判分、助教」。驗正錯答、適用的等價解及漏欄；手寫須另驗過程錯但末答對、修正重送、重整保留。到真瀏覽器看實際公式、圖表和選項，不以 payload 有 TeX 判定畫面通過；桌機、手機窄版、橫向平板分列，高像素倍率與真機也分列。新整冊、共用渲染或判分改動才擴至受影響面；單題依 §5.0 跑必要回歸。
5. **逐單元套用反覆問題 checklist。** 普高單元的學生端驗收依[普高單元流程 §6](./SOP_General_High_Unit_Workflow.md#6-逐單元驗收-checklist3a4a-外部-qa-反覆問題)逐項記錄。階段進度須由正常學生路徑確認；直接指定 component 或複習的結果不能代替。模擬 OCR 不能記為真實辨識通過。
6. **發布與收尾分開。** 隔離環境用資料庫副本先驗。必要 Gate 通過且獲准才合併／部署；合併不等於已上線。重啟前確認目標 commit、正式設定、備份可讀與已知良好回滾點；沿用正式啟動方式及連接埠，不啟用 debug、不自作主張改 Cloudflare 或清資料。重啟後先驗本機／公開健康、登入及資料庫，再用核准測試帳號驗受影響入口；不以管理員或真實學生試寫、不重置正式紀錄。證據分「隔離驗證」和「正式站複驗」，列 PASS／FAIL／NOT_TESTED／DEFERRED、章節和裝置、種子／版本、缺陷重現與學生影響，不留帳密。核對本機與遠端 main 及工作樹；只清已合併且未被使用的本輪分支，備份與其他工作不動。純文件不重啟。

### 9.1 普高第一冊試做（尚未啟動）

- 第一個交付只選第一冊一章。先取正式教材版本與 Stage 1 憑證，交付章／節／Skill 題型對照，再確認該章實際有哪些正向／反向、填答／選擇及圖表題。
- 普高沿用或擴充**普高專屬** Domain 與 Generator，不和技高共用數學運算、產題限制或解法；同一普高 Domain 可服務多個普高 Skill。跨學制只共用頁面、三段進度、判分介面與通用基礎工具，不合併題庫、路由政策與教學規則。只補這一章缺的型。依序跑完 Stage 1、Stage 2、隔離學生端與必要發布 Gate。若有章末自評，先核定該章教材順序、題源與行為，不照搬技高的統測或 20 題假設。
- 完成條件：教材來源可核對、必練分母逐項對帳、有代表性的種子能獨立驗算、學生端可取題並通過正誤判分，無阻斷缺陷；留下可重跑的證據及未測清單。先結案再擴第一冊，第二冊依結果接續。不要為了試做先拆共用大檔；遇到已重現的維護阻礙，再另立最小重構、用等價回歸驗證。
