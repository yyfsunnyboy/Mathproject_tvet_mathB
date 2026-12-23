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
