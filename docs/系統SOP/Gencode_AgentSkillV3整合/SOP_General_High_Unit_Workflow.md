# 普高數學教材、變題與三段式練習 SOP

適用於後續普高教材單元。以龍騰普高數學第一冊「單元 1 實數」已上線版本為例，不把這一章的題數、卡片切法或題型套給下一章。技高規則與資料不在此 SOP 的修改範圍。正式 Gencode 發布條件仍依 [主 SOP](./SOP_Gencode_V3_Lean.md) §2–§7。

## 1. 先盤教材，再動題庫

1. 核對學制、出版社、冊別、單元、節次及教材版本。用實際教材確認題幹、解法、應附圖表和相依條件（例如「承上題」）；Word／PDF 版本未比對就明記，不假設相同。已有正式資料時先盤現況，不以整章刪除重匯代替差異修正。
2. 逐題建立對照：**來源頁／題號與原順序、來源類別、Skill、給定條件、所求、關鍵解法、作答形式、組別與階段、generator／operation／掌握 ID、圖表與判分狀態**。已匯入的標籤、資料庫 ID 及標示難度只能輔助，不用它們代替課本或數學比對。
3. 每一題及必要小題要能交代去向：已納入、同型併組、改為經核准的參考／自學、或有原因地待驗。不要把無法出題、無法可靠判分或吃不到入口的題算進可判分分母。

## 2. Skill 卡、學習題型與評量是三件事

| 來源／入口 | 編排規則 | 分母怎麼算 |
| --- | --- | --- |
| 課本例題＋其對應隨堂練習 | 由例題找出主要考法，再對照隨堂題。解法相同、只是換數字或換敘事就列同一題組；可輪替既有來源元件，不必為同考法增加掌握項。直接套用的放基礎；多步推理、反求或較複雜的應用放進階，逐組記理由。 | 每個可判分且可抽到的獨立學習題組算一次。不要把例題與同型隨堂各算一次，也不要因章末有類似題就把課內題組扣掉。 |
| 單元後的習題／習作 → Skill 評量 | 按題目實際所考 Skill 逐題歸屬；教材在習題內標「觀念澄清／基礎題／進階題」不改變它是評量的身分。每個原題位及必要小題保留，作答方式不強制改成選擇。 | 每個可判分習題原題位獨立計數。不得壓成一個相似題型，也不得與課內共用掌握 ID；同一原題位的不同生成版本不額外加分母。 |
| 本章自我評量 | 使用同一批單元後習題，依課本順序出變題；與 Skill 卡評量共用題源，不另貼掃描或固定答案。 | 依發布的章末實際題位數，不按解法去重，不照填 20 題，也不預設追加技高統測題。若有題位未能發布，報告列明缺題和原因，不默默縮減。 |

**章末獨立是非題一題一答。** 教材「觀念澄清」的每個敘述，只要能獨立理解與判斷，就各占一個章末題位，按教材敘述順序排列；每頁只有該題的正誤選項。答錯留原題、答對進下一題，單題重出不影響鄰題。不因教材把敘述排在同一標題下，就改成多格一起送答。真正共用同一組給定資料、同一張圖表、或後問依賴前問的多小題，仍保留為一題並保留各作答欄。章末分母按上述題位計算，不能因此調整 Skill 掌握分母。

驗收對照：數學二 U8 前 4 題、U9 前 5 題、U11 前 5 題為逐題是非。U10 的 4 個、U12 的 5 個獨立敘述也同規則，章末共 14、22 題。驗收須核對題序、正誤判分、單題重出及相依多小題仍合組。

**拆題型判準：**比較「給什麼、求什麼、要走哪個關鍵步驟、要怎麼作答」。正向與反求、不同推理或真正不同的作答要求，要拆成不同 generator 出題路徑及掌握項；共用同一安全、正確的底層數學 operation 並不等於同一題型。只換數值、變數名或情境，不新開題組。多小題保留實際會考的子任務，不為壓低分母而只留下其中一種。

**拆卡判準：**先尊重教材的 Skill 編排。某個定理只是既有題組的解題工具，不因這個名稱就另開卡；如果兩種考法不同，先在原卡拆出題型。真的要獨立派作業、複習入口難找，或有足夠獨立內容，再提拆卡並核對原 Skill 的分母、入口與舊進度。

## 3. 生成與學生端

- **普高數學邏輯要獨立。** 使用普高專屬 Domain Function、題型 ID、產題限制及解法，不借用技高數學函式。可共用頁面、題型輪替、通用判分介面、數學鍵盤、手寫及助教基礎設施。只改本輪單元，不順手重構共用檔。
- 變動有效條件或數字，讓學生不能只背答案。題幹、公式、圖與表、作答欄位、標準答案、判分契約和參考解法要一起對應本版本。先獨立重算，再核對答案；不要拿 generator 自己的輸出當唯一答案依據。等價解、要求最簡／完全分解、取值範圍、單位與唯一解也要驗。沒有可靠判分的徒手作圖可另列待驗，不用 AI 猜答取代正式判定。
- 沿用正常練習頁：有手寫區、助教、適合該題的鍵盤與原作答方式。章末上方只顯示「第 X 題／共 N 題」，不顯示三段分母、不計總分或時間、不寫 Skill 掌握或正式練習紀錄。錯答留原題；正答進下一題；末題顯示完成練習。重新出題只換目前這題，鄰題、題序及總數不改。
- 輸入要求不能只寫在題幹上，還要驗鍵盤真的能輸入。例：循環小數允許 `0.(18)`，用小數點與括號就能打；有限小數輸入 `0.275`。要驗數學鍵盤與純文字模式都能送判，不能因畫面顯示了上橫線就要求學生必須會打上橫線。

## 4. 單元交付順序與驗收清單

| 步驟 | 必須留下的證據 |
| --- | --- |
| ① 教材對帳 | 列各 Skill 三段的「來源題位 → 題組／評量題 → generator」，逐題標可出、可判分與待驗。章末題序逐項比對，明列評量、學習題組和章末的三種計數。 |
| ② 開發與數學驗算 | 用獨立資料庫副本測試。每個新／改元件按主 SOP 的 seed 與正確性規定，獨立驗算正解、錯答、等價解與邊界；圖表與參考解法要跟當前變題。不同考法共用 operation 時，特別驗答對只增加該型掌握。 |
| ③ 走學生入口 | 驗卡片與練習頁分母一致、每一型都能抽到和變題；測多小題漏格／補齊、重整保留、複習不誤加掌握。章末逐題位核對題序與入口，另測單題重出不動鄰題、錯答留題、正答前進及不寫練習紀錄。 |
| ④ 裝置與互動 | 桌機、手機窄版、iPad 橫向至少檢查公式、圖表、鍵盤遮擋及多欄切換。手寫分開驗筆跡、OCR、過程與正式判分、AI 助教回覆；測「過程錯、末答對」與修正重送。模擬、DPR 與真機／實體筆分開記，未測不標通過。 |
| ⑤ 合併、重啟與複驗 | 授權後才合併／重啟。重啟前核對本機與遠端 main、正式啟動設定、資料庫可讀與回復點；不清理學生紀錄、不開 debug。重啟後驗本機與公開健康、登入、資料庫、實際卡片分母及章末入口。需要試寫時只用核准測試學生。純文件不重啟。 |

每次結案至少交付 **四項**：各卡三段分母、章末題數與來源、PASS／FAIL／未測／排除清單、Git 與正式站實際版本。未通過的項目寫明重現方式、學生影響和後續條件；未完成上線就不寫「正式站已更新」。下一單元重新盤教材，不複製上一單元分母。

## 5. 已驗收樣例：數學一，單元 1 實數

| Skill | 基礎 | 進階 | 評量 |
| --- | ---: | ---: | ---: |
| 有理數 | 3 | 0 | 4 |
| 無理數與實數 | 1 | 1 | 0 |
| 乘法公式 | 5 | 2 | 5 |
| 根式與分式的運算 | 4 | 6 | 7 |
| 合計 | 13 | 9 | 16 |

- 課內 32 個可判分題位整理成 22 組；章末 16 個習題題位依原順序，和各卡合計 16 個評量題位來自同一題源。兩個 16 的計數口徑不同。
- 「固定周長求最大面積」和「固定乘積求加權和最小」都用算幾不等式，但考法不同，留在「根式與分式的運算」原卡進階，分開出題與累計掌握，沒有另開卡。數線徒手標點待驗，不計入分母。
- 證據：[單元一報告](../../../reports/general_high_math1_unit01_stage_preview.md)、[學生端驗證腳本](../../../scripts/check_general_high_stage_preview.py)、[題組與習題對照](../../../configs/general_high_stage_preview.json)。單元一已核對上線；不以此宣稱後續單元、實體筆或正式 AI 都已驗收。

## 6. 逐單元驗收 checklist：3A／4A 外部 QA 反覆問題

本節整理 2026-12-22 數學 3A 三批、數學 4A 三批及跨冊回歸中重複出現的問題。每個單元逐項填 PASS／FAIL／NOT_TESTED／DEFERRED，並記下題目、題型、帳號、版本與證據。既有 §1–§5、[Lean SOP](./SOP_Gencode_V3_Lean.md) §4、§5、§7、§9，以及 [技高練習契約](../../VOCATIONAL_PRACTICE_RUNTIME_CONTRACT.md) §12、§13、§15 的規則繼續適用。本節補充學生端驗收，不新增 Answer Type，也不降低發布 Gate。未完成的限制見 [KnownIssues](./KnownIssues_TechnicalDebt.md)。

### 6.1 重複根因與失敗案例

| 重複問題 | 根因 | 失敗案例 |
| --- | --- | --- |
| 基礎或評量答對後進度停在 0，後續階段無法解鎖 | 來源綁定的掌握 ID 被合併；Skill 評量沿用章末題源並帶有 `chapter_assessment=True`，送答進入章末批改，沒有記錄 Skill 掌握 | 3A U6–U9 共 15 張卡的基礎掌握停在 0；4A U6、U7、U9、U10 的評量停在 0/N |
| 直接指定題目的結果被當成正常階段結果 | 直接指定 `component_id` 的請求與複習請求不取得分段階段指派 | 4A U9 以 `component_id=src_2102036` 開啟評量題，改正後顯示答對，評量仍為 0/2；此結果不能判定正常評量路徑失敗 |
| 多欄、表格或矩陣無法完成 | 未分組欄位在分組時被略去；錯答後整張表停用；多選被呈現為單選；弧度欄使用只接受數字的輸入 | 4A U10 伸縮正方形缺少 `(2)` 面積欄；4A U5、U8 表格錯一格後全部停用；4A U1 多選顯示成單選下拉；3A U1 換算表弧度欄無法輸入 π 與分數 |
| 鍵盤不能輸入題目需要的內容 | 必要符號只放在「更多」；第一次按鍵遺失；游標停在括號外；鍵盤遮住欄位或提交鈕 | 3A U10 首面缺少 `t`、`∅`；對數的底數與參數游標；4A 2×3 矩陣裁切；手機 390×844 與平板 1024×768 的遮擋 |
| 題面或回饋無法閱讀 | 顯示層輸出 Python list／dict、原始 LaTeX、跳脫字元或重複小題標籤；等價形式被拒絕 | 3A U3 `['45', '135']`、U4 疊合係數 list、U5 多根 list 與 `\t`、`\n`；4A U3 `\o\ac`、U4 `)\(`；3A U5 `2^{3x}=8^x` |
| 手寫結果不能代表正式辨識 | 模擬 OCR 只能驗證辨識後的處理；真實模型未成功回覆；單一矩陣被當成多個小題；多欄坐標題把小題編號 `(1)、(2)` 當成欄位順序，或把坐標中的逗號當成欄位分隔 | 4A U9 手寫曾要求標註 `(1)、(2)`；真實 AI 檢查回傳 HTTP 503 或辨識不完整。4A U10 `src_2102094` 的真實模型已讀出 P′、Q′、R′、S′ 與面積，錯答的 `Pp_x` 變成 `P' = (16`、`Pp_y` 變成 `area = 1025`，改正後九欄全部空白 |
| 章末與技能掌握混用 | 章末共用習題題源，但章末作答不計 Skill 掌握 | 章末題序、單題重出與掌握紀錄須分開核對 |
| 測試讀到另一冊或舊狀態 | 3A、4A 使用同名 `instance/uNN_verified_source`；fixture 只依冊別選第一筆；發布後仍沿用發布前的斷言；Windows checkout 把 LF 改成 CRLF | 3A U4–U10 的 7 個 release candidate 測試在 4A 快照上失敗；U1 表格測試選到 U5 的「隨堂練習4」；U1 pilot 測試仍要求單元未發布；待審 revision 的 bytes 與 bundle hash 不一致 |

### 6.2 每個單元逐項執行

| # | 檢查項目 | 通過條件 | 可引用的測試與證據 |
| --- | --- | --- | --- |
| 1 | 正常學生路徑的基礎、進階、評量 | 使用新的隔離學生帳號，從 Skill 入口以 `mode=type_rotation` 依序取題。請求不含 `component_id`、`review_stage` 或 `chapter_review`。逐題先送錯答，再送正答。核對各段分母與教材對帳一致，答對後分子增加，前一段完成後下一段解鎖。評量階段至少連續確認兩個題型的掌握。直接指定 component、複習及章末的結果另外記錄，不能代替本項。只檢查原始碼字串的測試也不能代替學生路徑。 | `tests/test_math4a_external_qa_20261222.py::test_skill_assessment_stage_counts_mastery_for_math4a_units` 檢查評量路由條件；`::test_chapter_assessment_still_uses_chapter_grading_unless_skill_stage` 檢查章末分流。`tests/test_math3a_external_qa_batch3_20261222.py::test_u08_and_u09_source_bound_type_ids_stay_distinct` 檢查來源題型 ID 不合併。學生路徑另留逐題進度紀錄。 |
| 2 | AI 助教與掌握 | 未掌握的題型先取得 AI 助教提示，再在同一題答對。這次可以判對，掌握不增加，並顯示不計掌握的說明。接著在一般練習取得相同題型、不同 `question_uid` 的新題，獨立答對後才增加一次掌握。重複答對、複習不重複增加。純 OCR／AI 檢查不算助教提示。 | `tests/test_p0_round1_handwriting_mastery_assisted.py::test_ai_check_handwriting_source_does_not_mark_assisted`、`::test_tutor_paths_still_mark_assisted`、`::test_record_type_attempt_assisted_blocks_mastered`。規則見技高契約 §12.3、§13.1。 |
| 3 | 多欄、表格與矩陣 | 題目要求的每個子題與欄位都有輸入框，包括沒有群組標籤的欄位。漏填時提示完成，已填內容保留。錯答後，錯誤格或未完成格保留內容並可修改；正確格可依既有規則鎖定。改正後可重新送出並判對。多選可同時選取，正確集合不依順序，少選與多選不通過。選擇按鈕與對應選單狀態一致。回填只填入對應欄位，已有內容不被錯誤覆蓋。手寫多欄坐標依明確的點標籤與二維坐標對應：`(1)`、`(2)` 只代表小題，不代表欄位；保留辨識到的錯誤數值，交由既有 checker 判定；缺漏、重複矛盾、缺少撇號或無法確認的標示不判分；不由正解補填缺欄，也不採用模型自己的正誤判斷。前一次手寫回填的值可由下一次手寫檢查更新，學生自行輸入或修改的值保留。未完成或無法確認的新檢查，要清除前一次手寫回填且未被學生修改的欄位，避免舊結果殘留。重放須包含模型回傳的 `recognized_latex` 與 `recognized_steps`：LaTeX 控制空白 `\ `、換行 `\\`，以及 `aligned` 環境的對齊符號 `&`，不得使同一份辨識被判為矛盾。`recognized_answer` 若以 `(1)`、`(2)` 為鍵的字典回傳，也要依其中的標籤對應。第 (2) 小題只問面積時，`(2)` 後直接寫出的數值對應面積；無法辨識的標籤，例如 `□□ = 48`，不推定為面積。字型若無法顯示「面積」，測試圖會變成缺字方框，須改用可顯示中文的字型，或使用 area，並與缺字結果分開記錄。先用真實模型留下的辨識文字重放，再以真實模型限次檢查錯答、改正與送出。 | `tests/test_math4a_u10_handwriting_mapping_20261222.py`；`tests/test_math4a_external_qa_20261222.py::test_ungrouped_area_field_keeps_its_input`、`::test_scaling_square_contract_has_eight_coordinates_and_area`、`::test_single_matrix_handwriting_maps_to_cells_without_subquestion_labels`、`::test_single_matrix_mapping_keeps_wrong_entries`、`::test_handwriting_fill_back_waits_for_checker_and_process`；`tests/test_math3a_external_qa_20261222.py::test_u01_radian_blanks_accept_math_expressions`；`tests/test_math4a_u08_candidate.py::test_multipart_missing_and_no_solution_menu`；`tests/test_math4a_u09_student_entries.py::test_grading_correct_wrong_equivalent_shape_and_missing`。 |
| 4 | 數學鍵盤與裝置 | 不展開「更多」時，首面包含該題必要符號，例如 π、分數、不等號、括號、參數、矩陣括號或矩陣模板。第一次按鍵保留輸入，不重複插入。檢查游標能進入分數的分母、對數的底數與參數。桌機、手機 390×844、平板 1024×768 分別檢查，DPR 3 另外記錄。鍵盤展開後，目前欄位與提交操作可捲動到鍵盤上方；若主提交鈕無法同時顯示，確認鍵盤上的「提交 ✓」可以送出。矩陣不得被水平裁切。視窗模擬與實體裝置分開記錄。 | `tests/test_math3a_external_qa_batch3_20261222.py::test_keyboard_shortcuts_include_requested_symbols`、`::test_u10_written_questions_prioritize_first_page_symbols`、`::test_u10_keyboard_groups_remain_available`、`::test_practice_area_reserves_space_above_keyboard`；`tests/test_math3a_external_qa_20261222.py::test_keyboard_moves_from_log_base_into_argument_and_clears_empty_parentheses`、`::test_drawer_padding_applies_at_tablet_width`；`tests/test_math4a_external_qa_20261222.py::test_u10_first_keyboard_page_has_degree_and_coordinates`、`::test_u09_matrix_cell_keyboard_has_coordinates_without_template`。 |
| 5 | 公式、回饋與答案等價 | 在瀏覽器檢查題幹、選項、欄位標籤、錯答回饋與參考解法。公式完成渲染，沒有原始 Python list／dict、字面 `\t`／`\n`、未閉合定界符、原始 LaTeX 命令或重複小題編號。係數 1 依顯示規則省略。依該題 Answer Contract 接受數學等價答案，拒絕缺少、多出或不等價的答案。送出前不洩漏標準答案。選修數學甲上下可自動判分題，不顯示直接「查看參考解法」；伺服器也須拒絶 reference_only（含管理員進入學生練習），教材原題／作圖自學仍可查看，正常送答回饋、AI 助教不受影響。 | `tests/test_math3a_external_qa_20261222.py::test_u04_superposition_feedback_shows_sine_form`、`::test_u05_multi_root_feedback_is_readable`、`::test_u03_angle_feedback_lists_both_angles`、`::test_u05_equivalent_exponential_forms_are_accepted`、`::test_u05_inequivalent_or_invalid_exponential_forms_are_rejected`、`::test_generated_stems_have_no_literal_escapes_or_unsimplified_coefficients`；`tests/test_math4a_external_qa_20261222.py::test_nested_math_delimiters_and_coefficient_one_are_normalized`、`::test_duplicate_answer_labels_are_removed`；`tests/test_math3a_external_qa_batch3_20261222.py::test_u10_equivalent_exclusion_lists_are_accepted`、`::test_u10_missing_or_extra_exclusions_are_rejected`；`tests/test_practice_student_payload_no_answer_leak.py`。 |
| 6 | 配圖與手寫 | 需要在圖上作答的題目，原圖出現在手寫底圖，筆跡可寫在圖上。清除全部、橡皮擦修改及改正重送後，不殘留前一次筆跡或前一次辨識結果。辨識不確定、形狀不符或不完整時不判分、不記錄作答。實際模型的 OCR 只有在真實呼叫成功辨識後才能記 PASS。模擬 OCR 的結果標為模擬，不能代替真實辨識。模型不可用時記 NOT_TESTED，並記錄 HTTP 狀態與原因。報告不記錄或複製密鑰。 | `tests/test_math3a_external_qa_batch3_20261222.py::test_u08_choice_question_figure_can_use_handwriting_background`、`::test_single_field_handwriting_dictionary_matches_its_value`、`::test_multiple_handwriting_fields_are_not_reduced_to_one_value`；`tests/test_math4a_external_qa_20261222.py::test_matrix_with_wrong_shape_does_not_fill_cells`、`::test_unreadable_single_matrix_is_uncertain_and_not_recorded`；`tests/test_math4a_u06_candidate.py::test_five_figures_are_fixed_originals_on_handwriting_background`；`tests/test_handwriting_recognition_verification.py`。Lean SOP §7 第 5 點要求圖題檢查底圖及清除只清筆跡。 |
| 7 | 章末自我評量 | 題位依習作順序排列，題數依實際發布題位。獨立是非敘述依 §2 一題一答。錯答留在原題，正答進入下一題。單題重出只改目前題位，鄰題、順序與總數不變。章末作答前後比較 Skill 掌握紀錄，確認沒有增加。 | `tests/test_math4a_u07_student_entries.py::test_chapter_has_eighteen_positions_in_textbook_order`、`::test_chapter_grading_and_reference_do_not_record_mastery`、`::test_chapter_regeneration_changes_only_current_position`；`tests/test_math4a_u09_student_entries.py::test_chapter_has_eighteen_positions_in_textbook_order`、`::test_chapter_grading_does_not_record_mastery`、`::test_chapter_regeneration_changes_only_current_position`；`tests/test_math4a_external_qa_20261222.py::test_chapter_correct_answer_advances_to_next_item`。其他單元引用各自的同名章末測試。 |
| 8 | 教材來源與數學驗算 | 對照權威 DOCX／PDF、Stage 1 快照及來源題號。每個受影響題型使用多個 seed，包含正解、錯答、等價答案與邊界反例，並依學生看到的題面獨立驗算。題目能載入只證明載入覆蓋；正誤判分須另外經學生端實際送答。兩者分開記錄。 | Lean SOP §5.1 的 20 deterministic seeds 與逐 component 正錯答；§9 第 3、4 點。`tests/test_math4a_u06_student_entries.py::test_grading_correct_wrong_equivalent_and_missing` 及各單元的 `test_grading_correct_wrong_equivalent_and_missing`。`tests/test_math3a_u01_pilot_coverage.py::test_immutable_source_snapshot_matches_manifest` 需提供 `MATH3A_U01_SOURCE_DB`，未提供時的 skip 不算通過。 |
| 9 | 同名快照、promoted hash 與候選版本 | 3A 與 4A 的同名 Stage 1 快照依冊分開保存及讀取，例如 `instance/math3a_stage1`、`instance/math4a_stage1`。缺少該冊快照時失敗，不退回另一冊的同名路徑。fixture 依冊別與單元選取來源。已核准 promoted 檔案與 catalog hash 對照核准基準。待審 revision 維持 `ready_for_human_review`、`not_promoted`，預設判分不讀取待審內容；只有明確的隔離測試開關可使用候選判分。候選檔案保留 bundle 要求的 LF bytes。候選版本不能繞過人工核准與 Promotion Gate。 | `tests/test_math4a_u03_sandbox_promotion.py` 的 `U09_SNAPSHOT` 讀取 `instance/math3a_stage1/u09_verified_source/verified-stage1.json`；`tests/test_stage1_math3a_u01_table.py::test_verified_math3a_table_repair_preserves_exact_blank_columns`；`tests/test_math3a_external_qa_batch3_20261222.py::test_promoted_math3a_packages_keep_catalog_hashes_and_candidates_match_pending_bundles`；`tests/test_math4a_external_qa_20261222.py::test_promoted_math4a_packages_are_unchanged_from_base`、`::test_candidate_sources_use_lf_bytes`；`tests/test_math3a_candidate_grading_gate_20261222.py::test_default_grading_keeps_released_result_without_reading_pending_revision`、`::test_only_the_explicit_isolated_test_value_enables_candidate_grading`、`::test_pending_bundles_remain_unapproved`。 |

### 6.3 測試失敗的處理

測試失敗時先確認斷言對應的規格是否仍有效。產品行為違反有效規格時修正產品。fixture 選錯來源，或斷言停留在後來已核准變更之前的狀態時，保留可證明的變更紀錄，再調整該 fixture 或斷言。調整後仍須檢查原本要保護的內容，例如來源覆蓋、錯誤 PDF 的拒絕及表格空格。不得刪除斷言或放寬判分來取得通過。skip 另外列出原因；需要外部資料的檢查，在提供資料後執行，才能記錄結果。

### 6.4 結案紀錄

沿用 §4 的四項交付，另列本節 9 項的結果。每項附測試名稱或學生端紀錄。模擬辨識、viewport 模擬、載入覆蓋與真實送答分開標示。未測項目保留 NOT_TESTED。

### 正式匯入後的真實 ID 與 Skill 二次驗收

- Stage 1 READY 及隔離演練成功不等於正式 DB 的 ID 或 AI metadata 分類一定相同。正式 V3 匯入後必須以穩定 anchor_id 逐題比對實際 ID、題序、題幹與解答雜湊、Skill、圖檔雜湊；不得只比對整體分母或直接使用演練 ID。
- 例如選修甲上 U4 正式 ID 排列與演練有 27 筆差異，且觀念澄清 5（以二階導數判極大值）一度被誤分成最佳化。保留 V3 原匯入結果和備份，只在核對教材與 anchor 後修正該筆 Skill，確認其他題目及學生紀錄完全不變，再以正式 ID 重建 wrappers、coverage、章末及 promotion bundle。不要為了重綁 ID 反覆刪題重匯。
- 正式目標 ID 的套件要在正式 DB 複本、關閉 isolated candidate flag 且採正式服務模式驗收實際學生路徑；報告區的核准套件與正式套件均鎖定 LF 文字／原始圖檔 bytes，避免跨 Windows checkout 因換行而核准 hash 失效。

### 積分與多元答案的新增驗收（甲上U5）
- 積分的 DOCX/MathType 上下限可能被轉到 dx 後面，不能只修解析警告的題；逐題以 PDF 原文核對上下限、積分變數、被積函數、題意與詳解，原圖依實際題幹綁定。相同題圖供不同是非敘述時保留各題自己的 anchor；鄰題解答圖不得誤掛。
- 由教材例題/隨堂確立基礎與進階的群組後，coverage.source.operation、verified_source_pins、V3元件及正常 type_rotation 群組操作必須同步；不能只驗指定 source ID 的直連。課本沒有相應習題的 Skill 不憑空增評量分母，應可正常完成已有課內群組。
- 發佈包內 binding 必須只讀包內 verified_source_pins / snapshot，以免 promotion 演練查找外層工作樹配置時失敗。正式模式隔離驗收必須實際經 promotion 及每個operation smoke，再走正常學生端。
- 參考解法在顯示層去除原Word的tab，不更改已審核原詳解的雜湊；全題原題與變題的參考解法需測，避免多個答案標題或裸露解析占位。反導函數所有解的任意常數 C 必不可少，接受代數等價且常數確為任意參數，不接受缺常數或 x 相關假常數。
### 積分應用：配圖、比值及證明原題（甲上 U6）
- 面積與體積必須根據實際學生可見的上下曲線及積分區間獨立驗算；分段面積需找交點後上減下，旋轉體環形截面為外半徑平方減內半徑平方，不能誤用半徑差的平方。遇到反求參數、含不同截面公式及選擇＋計算混合題，保留不同題型與作答欄位。
- 比例題接受同順序的正數同比例答案（例如 5:3:4 與 10:6:8），拒絕錯順序、缺項及負數；百分比欄標明單位，接受 10.4 與 10.4%，不把 0.104 誤當 10.4%；需立方根之題接受根式及等價分數指數，動態鍵盤首面顯示 π、根式、分數、必要變數、冒號、百分號及逗號。混合選擇＋計算題要實際操作選項並送答，不能將選項強制當文字欄。
- 手寫多欄比對前須以同一規則正規化 OCR 文字和欄位標籤的全形／半形括號與標點（甲上 U6 吉尼係數百分比欄曾漏填）；錯／漏欄仍須停留，不能因 OCR 無法判定就贈分。
- 原圖逐張檢視實際裁切成品，保留座標、尺寸與標示，不能只以存在／雜湊代表無裁切；排除鄰題和解答圖及邊緣殘字。若修圖產生同名資產衝突，只在隔離或核准範圍內先備份該單元舊資產再重匯，保留舊 DB 和圖檔可還原證據。
- 球體、圓錐體積等教材證明題保留原題、原圖及完整參考證明，以同一 Skill 的自學入口呈現，不改成僅填最終公式即可得分；不列基礎／進階／評量掌握分母，實際學生端檢查自學後不新增掌握紀錄。

- 真模型亦可能以「(1) 10.4%、(2) k=2、(3) Gini=14/45」的 LaTeX 編號回傳，而不逐字複誦欄位標籤。對此類唯一編號小題按編號配對，保留分數／百分號，漏欄保持空白；不以答案推測辨識內容。保留真模型回傳文字做回歸，不將合成字型影像當真筆。

### 離散機率分布、中文事件描述與線性轉換（選修甲下 U1）
- AI 匯入的 Skill 英文別名可能每輪不同，必須回查正式課綱已存在的 Skill ID；Stage1 的來源審核依 DOCX/PDF 雙 hash、原題 anchor 和原題文字 hash 校正，不新增同義卡。裝飾圖、空白隨堂框不是題目缺圖；有來源圖像雜湊及 PDF 頁面證據才可標為非必要，不能將真實題圖移除。
- 機率分布表必須驗證所有可能 x 與 P 一一對應、P 非負且總和為 1；停止條件包含最後一次試驗成功與失敗，不能漏掉最後一次。表格 x 與 P 每列可實際填寫，明示由小到大，附加求機率或期望值的欄位不可被表格渲染隱藏。用有理數獨立枚舉、矩計算與反推方程驗算，而非只比對生成器自身答案。
- 「描述事件」需要可輸入中文的原生欄位，不能用 MathLive 遮住輸入；允許保守的正確同義描述，否定或不切題的描述不得蒙混通關。分布表並列數值與機率、期望／變異／標準差的 OCR 必須依 x、P、E(X)、Var(X)、σ(X) 明確標籤映射，缺項保留空白，不依正解猜填。
- 用桌機、390×844 與 1024×768 DPR3 測試表格、原生中文欄、多格錯答再提交及鍵盤首鍵；真模型合成圖片測試與真筆、獨立 Antigravity 分開紀錄，未做不可稱通過。

### 二項、幾何分布與合理性檢定（甲下 U2）
- 固定試驗次數的成功個數、首次成功所需次數、恰達第幾次成功、期望反推次數必須各依實際題意計算；不可以把幾何「先敗後成」加入組合數，也不能把累積至少/至多誤作恰好。跨連續例題的隨堂應補回同一來源明示條件，並依實際數學方法綁定，不強迫同例題同 Skill。混合單選/填空保留所有小題，圖的結構不變才可重用原圖生題。
- 合理性檢定需明確區分單左尾、單右尾、雙尾，離散拒絕域以精確機率累加並以題意嚴格小於顯著水準；「不拒絕」不能改成「接受」或誤判為「拒絕」。拒絕域允許等價整數列或不等式，需根據樣本個數限制離散支撐集。OCR 保留明確否定詞，缺欄不臆測。
- 題圖除了雜湊正確外，逐張視覺檢查必須非空白、標示不裁切，不能只用 HTTP200 或檔案存在當驗收。甲下 U2 數線曾因 y 座標錯誤裁成空白，即使 Stage1 READY 仍須修正重匯隔離、重對全部 anchor/hash，再測真實畫布背景。DPR3 瀏覽器檢查圖片在獨立手寫底圖、墨跡筆層分離；模擬滑鼠手寫/復原不應更動底圖。

### 複數、多項式根、勘根定理與牛頓法（甲下 U3）
- Stage1 READY 不代表詳解完整或例題關聯正確。遇到例題前置練習或中間加題，逐題以真正教材順序/anchor 修正隨堂連結；獨立題型不虛構例題歸屬。核對原始題意、Skill、每一小題和表格；無章末習題的 Skill 不虛構評量題數。
- 複數 i 要作為虛數單位而不是自由變數；複數答案等價需數學驗算。求所有根允許順序不同與成對 ±，不得接受漏根或多出不同根；題目如要求重數則另外判分，不能以集合抹除重數。實虛部與成對參數分開，不能把 (a,b) 的兩種同號解打散成獨立數字接受錯配；不等式端點及 k 的聯集須精確。
- 勘根定理只保證至少一實根；唯一性要有次數等附加條件。三相異實根與計重數的三實根不同。牛頓法依教材明示取位（截斷或四捨五入），以相鄰小數點的符號獨立驗證，不能猜近似精度。
- 選修多選須使用真正可逐項點選的選項並可以實際提交多個選項；只出現單選下拉或 A/B/C/D 與題源數字索引脫鉤均為阻斷。每新域前端 verified payload 的 Skill 清單要換成本單元，不能僅複製函式名字。以真瀏覽器按鍵提交正解、漏選、錯選，不可只測 API。
- 動態鍵盤第一頁直接顯示 i、範圍所需 k、∪、∞、括號與不等號，底部原有分數/根號/±/逗號仍保留。使用真 CDP 點選 i 而非 DOM 強塞值，檢查第一鍵、可見欄位與提交位置；合成圖片測漏根、完整複根、成對答案及實虛部，不臆測漏欄。

### 選修甲下 U4 複數幾何回歸
- 極式半徑及主輻角需獨立欄位；主輻角限定 0≤θ<360°，度數和含 π 的弧度等價。手寫明確標記 (1) r=… θ=…、(2) r=… θ=… 時按小題及欄名對應，缺欄保留空白，不從真答案推測。
- 複數點座標可含巢狀根號與分式，使用成對括號解析；根角清單須檢查完整集合。
- V3 圖片誤綁需按原圖 SHA 與 PDF 逐題核對，不能僅靠「如圖」文字；連連看題需保留每個實際待配對欄及已示範項，純作圖參考不計分母。圖片放入手寫底圖，DPR3 驗實際像素、筆跡及 undo。

### 選修甲下 U5 圓錐曲線回歸
- 由頂點／焦點／準線正向求方程、讀方程反求各元素、一般式配方、三點反求、應用正反向分開；不可把習題壓入前面範例。
- 方程式必須有完整等號，接受等價標準式、展開式與非零常數倍；拒絕乘入變數、缺等號、變數分母消去造成的定義域漏洞。頂點與焦點座標成對，不接受錯配，準線必須是完整方程式。
- 手寫 OCR 認出 (1) V,F,L 與 (2) V,F,L 時，依明確小題號及各標籤切欄，保留座標內逗號和準線等號；缺一欄不可位移或猜答案。
- 教材圖中數值固定的原題不得只換題幹數字造成圖文不符；原題例外明標，純作圖部分自行比對，僅評可判分答案。圖在手寫底層且能畫線、undo；鍵盤首面 x,y,=、平方及括號，逐次實點驗首鍵及提交鈕。

### 選修甲下 U6 橢圓回歸
- 參數式各小題拆x/y欄，明示採cos/sin型及共用θ（0≤θ<2π，t可同義）。判分支援正確三角等價式及完整方程，拒選錯坐標或改變參數週期。旋轉用反向矩陣，檢查xy項符號；伸縮和旋轉分型。
- 頂點、焦點以成對座標集合判分，接受順序改變，不許漏點、錯配。近日遠日長軸、焦點間距、另一焦點距離、餘弦定理分欄。
- OCR 六欄參數按(1)(2)(3)與 x/y標籤對應；旋轉的tan欄去掉明確tanθ標籤、方程保留等號；近日遠日按長軸/焦點距離及小題號，不能把漏欄位移或從真答案補。
- 方程純文字不能誤判為教材原圖，若Word與PDF crop皆誤掛，核對兩個SHA再排除；保留真圖當底圖。DPR3實點θ及sin/cos第一面，六欄最後一格與主提交必須可見，鍵盤提交也可操作。

- 橢圓及分式型手寫：畫座標圖、上下分式、底線時的墨跡橫列數，不等於計算步驟數。已辨識完整方程不可只因墨跡分帶而阻擋 AI 檢查；未辨識時允許實際看圖重試。對未標題號的單個方程不可擅自指定小題，依題目提供條件式下一步，不補答案、不贈分；測試本單元 `origin_foci_axis_equation` seed 17，包含真實 OCR、錯答與改正後的正式判分。回歸 `tests/test_handwriting_work_lifecycle.py`。

### 甲下 U7 雙曲線回歸補強（2026-12-23）
- 多選與計算輸入混合題：多選必須真正可選多項，保留計算欄位、錯答留原題並能只補漏選；不得把多選降成單選下拉。
- 雙曲線方程及漸近線須接受等價完整方程；正負斜率、水平與鉛直貫軸各用明確欄位；頂點與焦點採完整點集合。手寫只依辨識到的明示標籤映射，漏欄不得推測。
- 依原 PDF 對照刪除錯掛的相鄰圖片，不以整張題目掃描代替生成器；含固定數值的真圖保留原題並如實標記。


### 6.5 選修甲獨立 QA 的追加回歸門檻（2026-12-23）

- 升級正式候選包：同一教材來源、題號、Skill、operation、圖檔與 Stage 1 pin 保持原始雜湊，僅變更已查證的候選程式。舊核准 bundle 不覆寫；新 revision 以舊 bundle 和修正檔雜湊生成，保留核准來源及實際範圍。使用 `preflight_reviewed_bundle` 與 `promote_reviewed_workspace`；核准 actor 必須符合既有正式檢查（`admin`），不得更改 release gate 來讓未核准內容生效。
- 隔離測試不能代替正式路徑：以唯讀來源 DB 備份到 scratch，正式模式 `TESTING=False`、確認實際 DB 路徑，只新增測試帳號。逐冊確認 `released()`、實際 `/get_next_question` 和 `/chapter-self-practice` 後 `/check_answer` 錯答→正答；不評分的參考題可略讀且不增精熟。拒絕竄改來源 anchor、Skill、operation、checker 的請求。
- 同一組作答介面不可同時產生複選按鈕及多餘下拉選單；混合題保留數學填空。表格部分正確時鎖定正確欄並維持錯欄可重答，不能整表失能。實際點鍵驗證 MathLive 根號、除號、集合、分數或角度符號，以及游標跨欄。
- 參考解法非空，使用本題 seed 完整可讀的數學式；實際核對原圖、方程與答案，避免憑縮圖猜。極限、導數、複數、圓錐曲線須檢查正負號、原題特殊符號、根號等價輸入、分母合理性及 LaTeX 邊界。開鍵盤後保留可讀圖形大小並可捲動至題圖和提交；390×844／1024×768 DPR3 實際瀏覽器點按和捲動測試，非 Apple Pencil 真機。
- 獨立 QA 先完成同一版本的全冊基線，再整合修復；逐批來源數與實際送答分開，保留真機及未測邊界。

- 普高、國中正常可評分題會依技高原本的題幹顯示方式；不新增課本變題、教材原題改編、可自動判分標籤或額外步驟提示。保留題意必要的答案格式、原題不自動評分及參考功能；技高既有顯示不變更。
