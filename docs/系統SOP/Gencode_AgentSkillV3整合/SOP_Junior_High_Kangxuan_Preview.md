# 國中康軒教材 V3 雙軌預覽 SOP（試作）

本分支不部署、不清舊國中教材、不寫正式 DB、不生題。沿用 V3 上傳、來源目錄、目錄預覽及既有 SkillCurriculum、TextbookExample；未通過完整 Stage 1 問題、公式、答案、圖、skill 及父題驗證前，僅允許預覽。不得將未確認的 preview 當作已匯入。

## 一、課綱、版本及冊別

- `junior_high / kangxuan` 獨立 profile。數學1上、1下=7年級，2上、2下=8年級，3上、3下=9年級。卷冊來源、學年、章節核對。
- 目錄 PDF 完整章節預覽後，再沿用原目錄確認機制。正式題目依 Word 與學生 PDF 同名（僅 `(學)` 後綴可不同）配對，PDF 是學生題幹及印刷父題順序；Word 是公式及答案的佐證。六冊 anchor 不重複；不得套龍騰的題型結構。

## 二、康軒題型與來源

- DOCX 的「例題標」段落樣式及隨堂/動動腦圖片描述，是結構標記，不是待掛載的數學題圖。PDF 的標題及分散數字 badge、左右欄、題號字型及位置需共同驗證。原父題內各小題保留，不能因拆題增加章末分母。
- 例題、隨堂及觀念自我檢核為基礎／進階候選，按實際解題法拆分適當 Skill。節末與挑錯的客觀評分部份按印刷父題列為評量與本節自我評量；作圖／開放理由可保留原題參考，不強迫自動評分。Are You Ready 為章前前置診斷，不列本節精熟；Key point、Hint、學習時光機、漫畫及重點摘要非題。
- 使用既有 MathType/OLE/EQ converter 於暫存副本驗證原檔未變；Word 答案標示僅作候選，不能把 magenta 視為唯一正解標記（黑字可能含答案；數學公式與帶分數須獨立核對）。答案候選獨立於 student stem 與 notes。重複或跨頁不明處保留待核。
- `question_anchor` 與 `source_evidence` 記錄來源 hash、父題順序、候選頁碼及 Word 證據。圖形沿用只讀 V3 PDF 視覺稽核，候選 bbox 不等於已掛載；對位不明或缺圖保持 BLOCKED。Skill 僅檢視已存在確切同冊同節候選，不變更 2113 筆舊示範題。

## 三、1-1 試作驗收要求

權威 SA 盤點：6例題、12隨堂、2動動腦、7自檢、6節末+1挑錯=34本節父題；另3章前診斷父題。未確認跨頁、公式、圖形、答案及 Skill 之前不得形成正式題庫。實際原始檔案核對與合成測試結果須分開記錄。正式測試必須驗證正確/錯誤/漏寫等答案、圖形、動態鍵盤、手寫、AI助教、分母及章末順序；真機與 viewport 模擬分開。先完成可稽核的 Stage1 來源，才可依原 SOP 提案 gencode V3；不得自動替換舊題或購買任何服務。

### 本次試作驗證紀錄

- 115版實體原始 Word/PDF/目錄在原檔所在電腦唯讀執行同一版 parser：37父題（34本節＋3前置），20個 Word 明確結構標記順序全部吻合；目錄3章11節及印刷頁碼全吻合。分數上下數字不能當作父題號：僅採 PDF 字型及欄位題號 badge；直接標題文字無 badge 的合成測試單獨處理。
- 原教材兩處已核實的同頁混入：Word 表後內文樣式的精確文字前綴切除正文；獨立活動以 Word 表未包含的活動語意及 PDF 彎曲字行與重疊向量圖形分群，保留為不評分候選區域。兩處原始檔再驗均無核對的混入詞，額外活動區域1個，不增加父題分母。
- 新 profile 18項測試 PASS；加共用舊 V3／anchor 後合計93 PASS、1 SKIP（舊真實來源 fixture）。舊目錄套件5項無 Gemini key 的失敗在前一版本完全重現，並非本次變更。測試未購買外部 AI 資源。
- **尚未封板：** 實體原始3檔位置與 home 開發 worktree 不同，已在原檔所在機驗證 parser 結構/區域，並非完整正式 V3 原檔執行。現有本機 converter、PDF 視覺稽核、Word 答案候選、同冊同節 Skill 候選已串接合成實檔和 scratch DB；仍需在可讀完整原檔的隔離環境逐題驗證所有公式（尤其分數、帶分數）、答案與小題、實際裁圖、Skill，及不評分例外。Stage 1 維持 BLOCKED，不寫教材 DB、不清舊資料、不生題、不部署。


## Real source verification (preview, not release)

- An actual 22-page student PDF and its matching 115 edition Word source yielded 37 parents, 20 independent Word heading markers, 7 section assessment positions, 3 prerequisite diagnostic parents and one separate optional activity. Existing exact-scope curriculum has four card IDs; opposite numbers and absolute value share one curriculum card. Do not insert a new Skill merely from a five-concept diagnostic analysis.
- Distinguish a successfully executed preview from a passed Stage 1 Gate. Small gray solution badges may sort below the first answer line; use their geometric ordering. Remove unrelated pretest sidebar and source-reference/footer prose, but preserve student mathematical values.
- Do not interpret zero MathType objects as proof all formulas converted. Word.Picture.8 and Word.Document.12 require separate classification and semantic reconstruction, not renaming their ProgID to MathType. Stacked PDF fractions and adjacent columns require independent visual validation.
- PDF vector number-line axes are not raster images: preserve candidate positions and ticks independently; require verified crop bounds with labels and correct parent/subpart before mounting. Exclude answer lines and solution figures. Candidate count does not establish figure completeness.
- Group answer evidence by Word body heading boundaries; fuzzy lexical matches alone can point to a neighboring exercise. Verify every objective field independently of private answer candidate extraction. Exclude optional enrichment from scored counts.
- Keep the Gate closed for mismatched or unverified source stems, formula/subpart ordering, accepted answers, crop bounds and exact Skill ownership. A real source preview with unchanged database counts is a safe partial milestone, not permission to grade or publish.


### Native formula, vector and answer validation

- Office native OMML (`m:oMath/m:f`) is distinct from MathType OLE and legacy embedded Word Picture/document objects. Preserve the original file, extract exact numerator/denominator atoms from XML, and compare each reconstructed PDF fraction with its own Word parent scope. A short horizontal PDF rule and aligned above/below numeric glyphs are required to reconstruct a stacked fraction; do not guess from adjacent numbers.
- Recover actual comparison boxes from the vector square geometry; for two-column numbered responses, use paired consecutive explicit labels and independent terminal punctuation. Preserve parent and part order rather than splitting parents or concatenating unrelated material. Explicit source Word last-question/solution boundary excludes subsequent cartoon and knowledge prose.
- For number-line originals, crop from axis plus actual surrounding graph labels; review every crop at source resolution including tick marks, points, labels, arrows and separation from stem/solution. Verify Word legacy comparison and selected-response symbols from rendered source graphics, and bind by source hash, not image filename or unchecked assumptions. Never mount source teacher answer art as a student's question figure.
- Reuse existing Gencode V3 operations for later approved generation: `core/domain/promoted/number_system_rational_numbers/rational_numbers_domain.py` operation `plot_rational_points_on_number_line` and its adapter `number_line_canvas`; `core/domain/promoted/algebra_absolute_value_relations/absolute_value_relations_domain.py` operation `evaluate_number_line_division_points`. Existing `core/math1_number_line_reference.py` is an example of hash-bound original ungraded reference. Do not invent a parallel renderer or change older volume domains; verify actual applicability separately, only after Stage 1 review.
- Optional activity, extension reading, cartoon, summaries and knowledge sidebars shall not be imported as scored questions. Preserve diagnostic/source evidence independently where relevant; no chapter or Skill mastery credit for prerequisite pretests.

### Safe replacement scope (future, after Stage 1 approval)

- Use the existing V3 section-level “replace section” workflow to remove the matching old textbook questions and reimport the approved new set. Never delete the entire book, curriculum, or unrelated Skill bindings. Before replacement validate exact curriculum, publisher, volume, grade, chapter and section scope and current source/anchor identity.
- Back up the affected rows, assets and relationships with recoverable restore instructions. Preserve student attempts/history and existing stable Skill IDs where applicable; explicitly map or isolate historical references rather than silently deleting learning records. Existing combined Skill card may retain its ID with separate diagnostic concept and operation metadata.
- Complete preflight, exact source/stem/answer/figure and skill checks before write. Do not delete old records first and then attempt a risky import. Use one transaction, rollback on any validation or write failure, verify counts, anchor/relationship uniqueness and absence of duplicates after commit, and verify no other sections changed. Current prototype stays preview-only until reviewed formal storage/replacement contract is implemented and verified.


### Reviewed replacement rehearsal, not production approval

- The reviewed scratch route accepts one exact DOCX/PDF pair plus a digest-pinned private review artifact, explicit admin/test confirmation and full section scope. It rejects arbitrary production configuration: both the app root and SQLite file must be inside a named disposable scratch root. This restriction is intentional; do not remove it just because rehearsal succeeded.
- Test-only junior records may now be cleared when explicitly authorized, but only for the exact section and exclusively bound junior Skill IDs. Preserve all user accounts, curriculum bindings, other junior sections, high-school attempts and progress, and any ambiguous or cross-scope historical references. If the same Skill is reused outside target source scope, or generator/catalog/job links exist, stop rather than deleting them implicitly.
- Keep prerequisites as private section-level diagnostic evidence outside the non-null Skill-bound TextbookExample table, with no mastery credit. The section's source rows are separately inserted using the existing TextbookExample/anchor/image_assets/answer contract metadata. Imported originals remain nonautomatic until reviewed Gencode V3 is separately available.
- Check reviewed typed answer fields and exact source/anchor pins, verify every crop digest, create a uniquely named online backup, perform an immediate SQLite transaction, and verify all non-target data hashes and FK integrity. Any failure rolls back the DB and removes only newly created scratch assets. Reimporting an identical artifact must verify full existing row payloads and return idempotent reuse; do not delete and recreate or duplicate.
- Production-ready workflow still requires server-held, versioned private source/review artifacts with a server-issued signed approval token binding admin identity, hashes, section scope, expiration and current old-row fingerprint; a review screen with explicit stem/answer/figure/Skill acceptance; private asset serving and diagnostic entry/access design; a production-target-specific lock/backup/rollback workflow and rehearsal of restore. Normal preview stays BLOCKED until those are explicitly reviewed. Never treat an uploaded self-asserted JSON approval or a scratch-only token as production authority.


### Normal V3 web review rehearsal

- The existing V3 upload-and-preview path remains the only student/teacher textbook source entry. After the deterministic preview completes, an administrator who owns that task may open the review screen. In a configured isolated service it loads the server-owned private candidate keyed by both original source hashes. This is a file created by the independent review process, never by an arbitrary web upload. Without a matching candidate, the page reports review pending; normal V3 still blocks production writes.
- Review shows every parent, its types/stage/skill, private answer fields, source page and verified crop. The three prerequisite diagnostics are labelled separately. Render formula text using the existing local MathLive bundle, not an external model. Each parent has its own review checkbox and the replacement confirmation is separate.
- The server signs a short-lived approval token binding the actual admin actor, preview task, exact section, Word/PDF SHA-256, server artifact SHA-256, exact displayed stem/anchor/crop inventory fingerprint and existing scoped database fingerprint. All checkboxes and explicit replacement confirmation are required. Recompute source and old-state pins on submission, reparse once in the writer, check exact preview fingerprint, then recheck old-state fingerprint inside the write transaction. Reject unauthorized actor, wrong task/scope, stale token, modified files/artifact/rows, missing review and previously consumed token. A client-uploaded approval JSON is never accepted.
- Once the isolated transaction succeeds, a private approval receipt binds source anchor and exact stem hash to the approved Skill. The existing student original-question selector/API can show these rows/figures for self-study, with no automatic grade or mastery and without returning the canonical answer in the question payload. Only authenticated access to the scoped junior source asset path is allowed, and the file hash must match the approved source. Missing/corrupted receipt or original asset blocks the reviewed source instead of falling back to a graded legacy question.
- Scope restrictions are still deliberately scratch-only; no production route is enabled. The candidate, teacher answers, diagnostics and source crops remain outside Git. To enable production after explicit release approval, review the target-specific guard/backup lock, asset authorization, persistent review-receipt storage, scope fingerprint and restore procedure in a separate release. Gencode V3 and graded assessment delivery remain separate subsequent work.


### Production-target authorization (disabled by default)

- Real deployment requires explicitly enabled `MATHPROJECT_JUNIOR_REVIEWED_WRITE=1` only in the production service and an operator-provisioned `MATHPROJECT_JUNIOR_REVIEW_POLICY_PATH` at that exact project's private `instance/junior_review_policy.json`. The single-section policy binds canonical project/database paths, admin actor ID, exact curriculum/volume/chapter/section, server artifact SHA-256, approval reference and UTC expiry. A production-clone policy is restricted to named disposable clone roots and cannot target the real service; a real production policy cannot target a clone. Neither setting is enabled by default.
- The signed review token additionally binds policy digest/target mode, source/preview/asset/old-scope hashes and actor. The writer independently verifies the signature and claims; it rechecks the private policy under an exclusive cross-process scope lock and checks old state again inside BEGIN IMMEDIATE. Refuse contention, expired/changed policy, wrong root/database/actor/scope/artifact, and untrusted client approvals. Do not delete a stale lock automatically; investigate it.
- Read access is independently opt-in with `MATHPROJECT_JUNIOR_REVIEWED_READ=1` on the exact production database; expiry of a write policy does not revoke previously approved originals. Student delivery still requires a verified immutable receipt, source stem/Skill and crop content hashes. Do not enable read or write features until the corresponding deployment has been explicitly approved.
- Validate production-target behavior first using a fresh clone, including restoring the online backup into a separate clone and comparing all table fingerprints to preapproval. Never restore a full backup over a live service merely to test recovery; use a scoped recovery plan and coordinate concurrent users.

### Whole-volume source parsing and legacy failed tracker retirement

- Match official edition/book/section keys, not title filename spelling alone; if title differs, inspect actual Word section heading and PDF header. Never pair teacher edition with student PDF.
- Use source example badges and repeated Word image labels, not repeated titles; compare parent counts and source positions from both independent rails. Keep explicit subpart order, separate marginal teaching commentary and optional activities, and do not count concept summary graphics as question images.
- Reconstruct fractions and exponent blanks from actual vector rules, glyph baselines/size and source bounds. Do not flatten superscripts in Unicode normalization; preserve typed notation, normalized scientific notation, fraction versus decimal, and exact unordered choices as distinct review contracts for future Gencode.
- A mandatory referenced raster figure should reuse V3 visual audit exact page/bounds; verify actual crop pixels and SHA before approval. If required crop is missing or outside page, fail closed.
- Scoped replacement may retire only failed, never-published legacy tracker rows if exact original question ID and the canonical component ID agree, exact Skill ownership matches, no published catalog/telemetry/job/manifest/component files exist. Include tracker and related link hashes in signed stale-review guard; active/pending/usable/verified or cross-scope rows stay blocked. Backup and transactional rollback remain required; protect every other table/section.
