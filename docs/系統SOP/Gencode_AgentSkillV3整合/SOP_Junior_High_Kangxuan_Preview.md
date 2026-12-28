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

## 2026-12-25 正式產線（國一下已驗證，後續國中冊別沿用）

本節為正式產線作業規範，取代上方歷史試作紀錄中的「僅 scratch／不生題／不部署」限制；上方的來源、範圍、備份及簽章安全約束仍然有效。正式流程與普高、技高一致，不為國中額外要求教師逐題真人簽核。

1. **來源與替換範圍**：找到同版 Word + PDF，先核對舊資料範圍、章節、Skill、父題及自評位置。GPT 負責獨立校對原教材、數學答案、公式、圖形、分類與題型覆蓋；Antigravity 完成獨立來源 QA。精確來源雜湊與雙 AI 審查報告存於私有資料夾，不能把原始預覽 BLOCKED、未審核或假報告當成已完成。章前診斷不列分母；正式學生端不另加「教材原題」入口。作圖練習有經核實的變題與清楚參考操作，未有可靠自動判分契約不得計入精熟度。
2. **生題與審查**：匯入／來源由 GPT；Claude Code Sonnet 依已核實的最小題型契約生 Gencode V3（不得送原始教材、私人 repo 或學生資料）；依正式規格測 20 seeds、正錯與等價答案。Antigravity 獨立以國中生視角完成實際學生頁、手機／平板、輸入、圖、作圖、重抽與評量驗證；發現問題即修正、複驗，通過始合併部署。禁止未授權加購或替代模型、未通過即宣稱完成。模型額度不足時保留工作，待既有額度恢復。
3. **正式部署**：先凍結通過獨立 QA 的程式與套件 SHA，預檢並晉升 Gencode 能力；跨章合併後跑全冊與普高、技高既有回歸。正式 DB 備份、完整性/FK、舊教材與所屬學生紀錄核對；只替換已授權的章節，其他教材及真人紀錄保留。每節使用單一 Word/PDF 配對建立獨立正式預覽任務，再以同一章的既有批次審查入口確認多節（多配對預覽任務不能直接作單節核准）。正式操作政策一律限制同一章，完成且查證後才切換下一章。使用已驗證的 GPT 與 Antigravity 來源報告作為 schema 3 證據、既有教師全冊授權與真正管理員操作；不偽造真人逐題簽核、不要求教師再逐題點選、不任意解除正式站安全限制。
4. **上線確認**：實際匯入成功後核對每節新筆數、完整真實收據、分母與 Gencode 能力；立即關閉匯入 WRITE，保留 READ，以 `run_production.bat` 正常啟動，驗證外網 200、學生端章節及自評。最終獨立正式站 QA 若發現缺陷，回到修復、複驗、再部署；僅在真實已部署時回報上線。
5. **隔離 QA 會話**：相同 hostname 不同 port 的 Flask 預設 session cookie 仍會互相覆蓋。多章並行隔離站須使用各自唯一 cookie 名稱及測試帳號，測試實際課程樹和章末入口；正式站以單一測試學生會話，避免同一帳號多代理並行。遇 409 先比對 request/session Skill、UID、fixture 與實際登入，再判斷產品缺陷；不得因為 fixture 問題跳過真實複驗。重抽後立即提交，逐題驗證只改本題、不寫自評精熟度。
6. **學生端版面一致性**：國中一般 Skill 練習頁沿用基礎／進階／評量三段式；不在題目標題旁額外顯示不評分作圖自學捷徑或新增第四段。保留經驗證的作圖變題、既有直接入口及章末自評參考操作，未能可靠判分的內容不灌入掌握度分母。QA 檢查一般 Skill 頁無額外連結、直接作圖及參考解法仍可用，並確認既有三段分母和其他課群不變。
7. **選擇題操作一致性**：獨立單選題僅有一個 A、B、C…選項欄位時，學生端沿用既有選擇題按鍵，直接點選送答，不以「請選擇」下拉選單加提交鍵呈現；題幹內的選項文字須完整保留，結構化選項須顯示內容。維持原始判分契約；多選、混合填答、表格內下拉欄位不改為單點送答。QA 以實際學生畫面及送答驗證錯答、改選答對、重抽、手機／平板，並檢查其他課群不變。

8. **答案語意與學生操作的回歸**：等值分數與有限小數應依題意判對；百分比明確說明百分數與比例表示、不把明寫的 0.2% 當成 20%。根式要求最簡時，允許有理共同分母、拒絕未化簡根式與根號分母；二次方程式完整根集合需允許順序互換、重根一次或重複、±、分數／小數等價及無解，無理根不接受未指定精度的近似值。完全因式分解從原始書寫結構檢查每一非數字因式的公因數、允許交換順序和等價符號、拒絕展開與未分解；兩個可交換空格須以一對一匹配，不能重複同因式。所有規則必須有正解／錯解／漏填／等價書寫、自動測試恰當範圍與實際學生提交案例。
9. **防洩漏及圖表可操作性**：國中生題練習先錯後改，不可在錯答中回傳標準答案或參考圖；混合挑錯、作圖參考須在客觀欄全數答對後才於同題呈現（作圖參考不計分），讓學生讀完再按下一題。表格填答強制以確切 field key 與答案契約對齊，不得因 row-major 重排而改判分器，答對格可鎖，錯格留可編輯，混合題額外欄位不能隱藏。手機／平板驗 Dashboard 初始 viewport、全部自評入口、動態鍵盤、長算式不遮提交鈕、幾何文字、圖表軸與圖例，QA 精確配對實際 Skill/operation 而非錯誤路由的 legacy fallback；測試用 qa_case 篩選離開練習頁必須清除。普通練習下一題沿用同 Skill 選題，章／節自評單題重抽不變位置且不寫掌握度。

10. **實際鍵盤及回傳資料**：除 UI 錯答不洩漏外，檢查 check_answer JSON 的逐小題結果亦不得含未答對標準答案。正負號連接根號、含分數之根集合須實際點 MathLive 鍵盤並通過精確判分，同時保留明顯可點無解按鈕。百分數欄必須允許真正輸入 %（不可只因小數可判對而忽略輸入限制），表格錯格同題補正，圖表題的描述與變題情境一致。

11. **圖形標示唯一與清楚**：每個獨立圖的標題、下標、圖例、軸刻度及點名逐一檢查；同一圖巢狀包裝的內外相同標題只保留一次。不同圖可有相同刻度、不同位置可有同值長度，不能誤刪合法標示。生成多種 seed 後檢測同座標重複文字、刻度唯一性及相鄰字樣重疊，並實際以手機、平板圖形視覺 QA，不以產生 SVG 就當通過。

12. **真實圖表可讀性與比例**：讀圖題不是單純的草稿插圖，不能依桌機寬度啟用縮小模式，造成 iPad 上刻度與點標過小。保留既有可手寫底圖位置；按原圖長寬比及可用寬度配置畫布，單圖 640×420、雙圖 640×840 的國二上統計題都必須實際在 390×844 與 1024×768 DPR3 顯示，圖形清晰、無橫向裁切、雙圖可透過垂直捲動完整閱讀。抽查圖表的實際呈現像素與課群範圍，而非僅驗證 SVG 存在；圖與答題欄需要往返時記為學生操作 UX，勿任意更改既有圖形置放政策。
13. **同題參考解答後不得重複提交**：答對後原題同頁保留參考解法供閱讀時，立即更新基礎／進階／評量完成數，鎖定原答案與提交按鍵，收合數學鍵盤，保留「下一題」。QA 測試連按提交或鍵盤送出不新增第二筆作答、不重計掌握度、不蓋掉答對與參考解法；下一題恢復正常輸入與提交。

14. **正式目錄實際綁定 QA**：不得只用測試 fixture 取代 reviewed_order 或 catalog；上線前測試原始錨點 JSON 解析與每個 domain 真實 resolve_catalog，上線後立即以正式 DB 唯讀的實際來源錨點及簽收檔重新核對每節正式題型分母和自評位置，實際學生 Dashboard 與練習頁 HTTP 200 才算完成。

15. **來源圖形與客觀圖選項的可讀性**：含幾何、函數圖之題型需檢測所有 seed 的已知點與待求值不重合（例如生產線交點不可恰為已標記乙線的點）。題文與圖面點名須一致，角弧或已知度數標示應位於所指兩射線之間，不使用會讓學生誤讀的重疊弧。尺規作圖有 A/B/C 圖選項者，沿用同題原生按鈕，圖選項在題面以可辨識比例呈現，獨立於手寫計算區；必要時以原創、安全SVG分列，不讓手機需橫向捲動才看完整圖。測試真實 390×844 與 1024×768 DPR3 的內部圖容器寬度、標籤、登出鍵以及點選、錯答、等價小數與重抽，不能只檢查 document.scrollWidth 或以測試假名稱判定正式中文技能標題。

16. **表格型題目須以真實表格呈現**：題幹若說「完成下表」，列欄順序應直接對應每格的作答鍵，不可只列十八個孤立欄位。是非題仍採既有是／否按鍵，每格保留獨立 field key；窄手機按鍵垂直排列，平板水平排列。確認 390×844、1024×768 DPR3 時表格及隱藏控制項不造成水平溢出，先錯一格再改正，確認無答案外洩且十八欄答案序列判分正確。

17. **幾何圖的數學一致性**：題幹已知角度、長短關係、比例、垂直／平行、翻摺和平移，須以生成座標反算至少 100 個 seed 驗證，不得把補角畫成內角、長短畫反，或用等長記號直接洩漏待證結論。圖中每個必要點及撇號、選項符號均須可辨識，所有選項敘述中的變數均有定義。多張選項圖可按實際學生端分列；若 PDF／PNG 點陣化漏掉巢狀 SVG，須另以真實瀏覽器與個別子圖複驗，不能將截圖工具缺圖當成學生端缺圖或未檢查就判通過。

18. **正式技能卡清單與舊殼清理**：整冊來源替換後，以實際來源收據綁定的正式 catalog 與學生 Dashboard 逐章比對完整 Skill ID 集、三段題型總數及每節自評入口；正式介面不得殘留「暫無可練習題型」的舊空殼、重複技能或 Auto-materialized 內部代碼。若確認舊技能無任何正式題、學生記錄、前置依賴或其他冊別映射，先備份、限定同冊並可逆地停用，保留 ID，不刪除學生或其他冊資料。若正式技能名稱為內部代碼，核對同節原本的等價名稱與正確說明後修復。實際逐卡開啟一題及逐節開啟自評第一題、核對總題數與普高技高回歸；不只檢查 DB 題數。所有身份與資料安全門檻依既有正式流程，整冊最終版本的真人發布核准不得冒稱逐題真人審查。

19. **來源裁圖精確渲染參數與接觸表時效**：來源裁圖校對時須使用匯入器該冊節明定的解析度，並實際以隔離匯入演練驗證每張 SHA，而非只拿生成當時的渲染參數重算。既有冊及數學3上 1-1 仍為 216 dpi；數學3上其餘七節的獨立來源 QA 已確切核對 144 dpi 裁圖，匯入器限定這七節以 144 dpi 重製同一影像，所有 SHA256 必須完全相同。後續新冊建立前須先同步渲染規格；若需改解析度，應重新核對實際圖形與完整證據，不得以無關的雜湊、放寬核對、或假簽核替代。接觸表須由最新精確單圖產生、核對檔案雜湊與時間；如 QA 接觸表與個別單圖不一致，直接開啟正式候選所綁定的實際單圖和原 PDF，再獨立複驗，保留原報告與修正紀錄。

20. **多圖比較與證明選項手機可讀性**：單圖維持可書寫底圖；原圖加多張比較／折圖／選項的長圖，若全塞入手寫畫布會將單一圖框壓得過小，沿用既有題目附圖顯示，限定必要題型、保持原比例及可垂直捲動，手寫區仍保留。長證明理由的每個選項應有獨立換行，且誘答自身不應透露錯誤原因。以真實 Chrome 渲染檢查 SVG paint-order、圖形文字是否被裁切、標籤是否壓線、相似多邊形的同一比例尺與不同大小；點陣化工具對 SVG 描邊的差異不能誤判成學生端缺字。所有圖形修正須以手機、平板實際圖寬與清楚標籤重驗，並透過平台逐欄檢查分數含斜線、有限小數、錯後重答與等值正答。

### 正式站重啟驗收（所有國中教材、習作發布）

- 正式站使用 `run_production.bat`；本機未追蹤的 `.env` 必須持久保留 `MATHPROJECT_JUNIOR_REVIEWED_READ=1`。不啟用教材寫入權限，也不得提交 `.env`。
- 每次部署前後執行 `.venv\Scripts\python.exe scripts\smoke_junior_production_readiness.py`。使用正式資料庫唯讀查驗六冊（至少 58 節／24 章）的章節評量、已發布第一章 29 題及三段式卡片。
- `/login` 回 200 不代表教材運作正常。重啟後還要開正式站，確認學生章節連結使用 `chapter-self-practice`、章末題數與 Skill 基礎／進階／評量正確。只用測試學生測試作答；不修改其他學生紀錄。
- 任一驗證失敗，暫停後續部署，排除退回舊版或錯誤跳轉 Demo 的原因並完成重驗。


### 國中習作題型、生成器與精熟分母對帳（2026-12-28）

依 Gencode V3 Complete「題型分類必查」、Lean §9 與 `VOCATIONAL_PRACTICE_RUNTIME_CONTRACT.md` §12.2，先分類再生題；評量原題位、generator operation 與學生端精熟 ID 是三種不同計數，不得直接相等。

1. 變題契約先列原母題、必要子任務、Skill、給什麼、求什麼、關鍵解法與實際作答型態，判定是否同型。只換數字、情境、變數名稱、同法小題數，或同一母題重複考同一能力者，不另增精熟分母。正向／反求、不同關鍵推理、填答／選擇、作圖／讀圖及需不同判分契約者分開。不可只依共同 Skill、operation 或題號合併，也不以預設總數強行壓縮；原本獨立評量題位仍保持可出與可判分。
2. 每章發布前生成精熟分類對照，逐一核對可用的實際 generator、作答契約、同型理由與必練 ID。整批保留習作來源位置和不同生成版本；本章自我評量沿用母題及必要子題順序，既有課本基礎／進階／評量不變。真正相依多欄題一題完成；獨立是非原題位依既有普高流程逐題答，章末不記 Skill 精熟。
3. 不重做已驗證的 generator 以修正分類。`configs/junior_workbook_mastery_aliases.json` 只在已驗證的同 domain、同 Skill、同母題與 assessment operation 上建立一層精熟 ID 對照，並鎖定已發布 bundle／catalog SHA；不修改已核准套件、來源或學生紀錄，不繞過 promotion。未知、跨 Skill／母題／階段、循環或過期對照皆不適用，不隱藏生成器。原先不同 ID 的真實已掌握紀錄，僅在證明同型時讀取合併，不刪除、灌分或把一筆舊紀錄抵多個新題型。
4. QA 獨立驗算確切拆合理由、各 Skill 三段 before/after 分母、所有同型 generator 可被輪替抽到、實際正錯判分、舊歷史與舊會話相容、章末題位／順序／單題重出、其他冊和學制不變。只有完整通過才上線，無須逐題真人點選。以四種數字各自回報：來源母題、可用生成器、不同精熟 ID、章末實際位置。
