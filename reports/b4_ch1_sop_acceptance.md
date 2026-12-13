# 技高數學 B4 第 1 章｜排列組合來源、題型與判分核對

- 基線：合併版 6f877380，依 Lean SOP §0–7 與技高 Runtime Contract §12–13；不動正式站、不寫正式 DB。
- 只讀比對 `skill_curriculum`、`skills_info`、`textbook_examples` 的教材欄位：本章 15 張均啟用，92 筆教材來源。未查閱學生資料。原始 B4 DOCX／PDF 未見於本機專案的 vocational 教材來源；以下是教材 DB + 歷史映射可交叉證實的結論，不等於原始教材封板重驗。參照 [歷史映射](b4_generator_planning/b4_phase2a_example_template_candidate_map_counting_binomial.csv) 和 [既有模式覆蓋](b4_generator_planning/b4_final_mode_aware_runtime_coverage_recount.md)。
- 判分入口：`core/vocational_math_b4/services/question_router.py` 的 Chapter 1 路由，經一般輸出正規化，建議三階段清單中的 34 個填答題型均為數值填答。不能用名稱中的 `_choice` 或原題自評標籤，宣稱舊生成器已可供評量選擇作答。兩個非一般填答技能另有手寫／過程路徑，不計普通自動掌握。
- 表中「基礎」為同 Skill 且相同主要書寫任務有例／隨／基證據；「暫定」只是在原有題型上給教學階段候選，不能稱原題模式、題源或正式分母已驗證。「待核」表示對應不完整，並非停用或刪題指令。「補充」題源同一小節但改了子任務，仍需要更精確的原稿/答案確認。來源中的「需要複查」標籤是歷史匯入狀態，本輪不覆寫。
- 正式 DB 中自評題等可見性的現況及其是否能通過獨立判分／導航，仍須走路由端隔離驗收。

## 逐卡對照（以候選三階段題型 ID，不以教材列數計分母）

| 小節／Skill | Runtime 題型 ID | 階段與教材證據 |
| --- | --- | --- |
| 1-1 加法原理 | add_principle_mutually_exclusive_choice | 基礎 #3618、#3619、#3620。名稱保留歷史，但實際回傳無選項；#3668 是另一模式的自評來源。 |
| 1-1 乘法原理 | mult_principle_independent_choices | 基礎 #3621、#3623；#3625 第(1)的來回選路可用乘法，第(2)另有不重複限制，不能說現題覆蓋兩問。 |
| 1-1 乘法原理 | divisor_count_prime_factorization | 基礎 #3622、#3624。不覆蓋 #3626 指定倍數的進階變式。 |
| 1-1 乘法原理 | mult_digits_no_repeat | 基礎暫定：#3671 自評為同類且限制首位、但真實來源是選擇；現有生成器是數值。 |
| 1-1 階乘記法 | factorial_evaluation | 基礎 #3628、#3630（現型練階乘／階乘相除的子任務；不聲稱整份多小題照搬）。 |
| 1-1 階乘記法 | factorial_equation_solve_n | 基礎 #3629、#3631。逆向求 n 與直接計算分開。 |
| 1-1 樹狀圖 | tree_diagram_listing | 特殊手寫／列舉路徑；題源 #3614–3617，含停止條件、擲幣、數字卡。不計普通分母。 |
| 1-2 相異物的排列 | permutation_full_arrangement | 基礎 #3599、#3604。 |
| 1-2 相異物的排列 | permutation_formula_evaluation | 基礎 #3600、#3605。 |
| 1-2 相異物的排列 | permutation_role_assignment | 基礎 #3601、#3606。 |
| 1-2 相異物的排列 | permutation_digit_parity | 基礎 #3602、#3607（奇偶條件的小題，不等於全題）。 |
| 1-2 相異物的排列 | permutation_adjacent_block | 基礎 #3603(1)、#3608(1)。 |
| 1-2 相異物的排列 | permutation_non_adjacent_arrangement | 基礎 #3603(2)、#3608(2)；四處理相鄰、不相鄰有不同關鍵推理。 |
| 1-2 不盡相異物的排列 | non_distinct_objects_arrangement | 基礎 #3610、#3612，#3679 是另有選擇形式的自評。同卡既有的 repeated_permutation_digits 歸屬待核；只不列入新三階段候選，舊抽題照常。 |
| 1-3 重複排列（RepeatedPermutation） | repeated_permutation_digits | 基礎 #3632、#3635、#3638，歷史生成器也用鎖輪或密碼情境；首位不得 0 的所有任務不因有同型即視為已覆蓋。 |
| 1-3 重複排列（PermutationWithRepetition） | repeated_choice_basic | 基礎暫定；#3681、#3682 為同 Skill 自評選擇，現型是填答。 |
| 1-3 重複排列（PermutationWithRepetition） | repeated_permutation_assignment | 基礎暫定；相同教材任務 #3633、#3634(1)、#3636、#3637(1)、#3639 資料綁在 RepeatedPermutation，兩卡同名，不擅自動 DB。非必得／恰得分派的進階型；#3640 不計為已覆蓋。 |
| 1-4 組合的定義與計算 | combination_definition_basic | 基礎 #3643、#3645。 |
| 1-4 組合的性質 | combination_properties_simplification | 基礎 #3646、#3647。既有資料有匯入複查標記。 |
| 1-4 組合的應用 | combination_required_excluded_person | 基礎 #3648(2)(3)、#3651(2)(3)。 |
| 1-4 組合的應用 | combination_group_selection | 基礎 #3649、#3652；#3654 含一組選一的統測來源，不僅因是統測就新增相同書寫型。 |
| 1-4 組合的應用 | combination_polygon_count | 基礎 #3650、#3653；目前題目以「正 n 邊形」作為充足文字條件，不要求視讀原插圖。原圖未核。 |
| 1-4 組合的應用 | grid_shortest_path_count | 待核，鄰 Skill「不盡相異物的排列」#3611、#3613 是可證同類的題源；本 Skill 歷史追加生成器已能出題。不可稱本 Skill 原圖與來源已過。 |
| 1-4 組合 | combination_basic_selection | 基礎暫定：同 Skill #3683 是評量選擇，現填答；#3684 資料也同掛，和為偶數的限制不可視為無條件選取。 |
| 1-4 組合 | combination_restricted_selection | 進階暫定：#3687、#3688 同類是自評選擇，現填答。#3685 的確定各組數量另有分類組合運算。 |
| 1-4 組合 | combination_seat_assignment | 待核；#3689 按分區限制計數、自評選擇，而現型只一般 n 選 r 個不同職務，與「相異物排列」工作重複，不可稱教材同型。建議保留舊 ID 供重播，改造來源一致後再納入新分母。 |
| 1-5 二項式定理 | binomial_specific_term_coefficient | 基礎 #3663 同 Skill 基礎題；#3690 是自評選擇，不重算為另一個已發布書寫型。 |
| 1-5 二項式定理 | binomial_middle_term_coefficient | 進階補充暫定；沒有核實同 Skill 直接問中間項的本文。 |
| 1-5 二項式定理 | binomial_specific_coefficient_with_negative_term | 待核；#3692 舉負常數但為自評選擇；現填答與一般指定項同一主運算，只換符號時不應硬拆掌握分母。 |
| 1-5 二項式定理 | binomial_two_variable_specific_coefficient | 基礎 #3657、#3660 有係數子任務，也要求完整展開；目前生成器只驗係數，兩項不得混稱。 |
| 1-5 二項式定理 | binomial_laurent_specific_power_coefficient | 基礎 #3658、#3661；#3664 有進階常數項，同型按最早可靠階段，不因數字或同型練習另計。 |
| 1-5 二項式係數性質 | binomial_coefficient_sum | 基礎 #3665(1)、#3666，#3667 是同族但排除第零項的進階題。 |
| 1-5 二項式係數性質 | binomial_equation_solve_n | 待核：#3691 的原歸屬是二項式定理、形式為自評選擇；逆求 n 確與求和不同，但不是此 Skill 已確認的原題。 |
| 1-5 二項式係數性質 | binomial_odd_even_coefficient_sum | 待核：#3665(2) 是交錯和，不是直接奇項／偶項和。相同理論不足以聲稱同一題型。 |
| 1-5 二項式係數性質 | combination_hockey_stick_sum | 待核：#3667 是固定上標的係數和，不是上標改變的曲棍球棒恆等式。 |
| 1-5 巴斯卡三角形 | pascal_triangle_handwriting | 特殊手寫／推導路徑；#3655 要求產生第 5／6 列，不轉成單數字普通分母。 |

## 已修正、暫緩及驗收界線

- 待教師確認：不盡相異物排列卡既有的重複選取數字題保留原抽題順序與回放；新三階段候選暫不計入該卡。未搬題、未重新分類、未刪除任何歷史記錄。
- 仍待核：原始 DOCX／PDF、上述待核細項、考試題原樣選擇與判分在學生端的可達性；完整二項式展開 #3656／#3659 不因其他係數練習正常就視為已上架。兩張重複排列卡、網格路徑及逆求組合數原歸屬在正式 DB 中維持不動。
- 驗證以 Chapter 1 router／facade 離線回歸為此次證據，不冒充經登入後的正式站測試或實機 iPad／Apple Pencil。正式 DB、正式站進程與部署版本未更動。


## 已確認並接通的自我評量題型

以下兩型保留匯入題庫的數量、原選項順序與唯一正解；題幹以學生容易讀懂的方式表述，非統測題。原填答 ID 和舊題回放不變，只有明確指定題型（如三階段評量）才抽這兩型。

| 技能 | 教材來源 | 新題型 ID | 原選項順序 | 正解 |
|---|---|---|---|---|
| 加法原理 | #3668 自我評量 1 | `add_principle_single_pick_assessment_choice` | 40、20、13、5 | C：13 |
| 不盡相異物的排列 | #3679 自我評量 11 | `non_distinct_digit_arrangement_assessment_choice` | 140、210、350、420 | B：210 |

這兩個題型各只有一筆已核對題幹的來源題，不聲稱已新增同型變式。#3683 確認是自我評量 16 的基本兩色組合選擇題，本輪未接通。
