# 技高數學 B2 第 3、4 章精熟題型複核

基準：`3ae91af`、PR #17。逐一核對兩章 165 個目前可練習元件的清冊、實際題幹（seed 13）及作答方式；第三章另比對封存的原教材摘錄。逐題依據見 [TSV](b2_mastery_ch34.tsv)。這是隔離環境的題型稽核，不代表全種子數學驗證、原紙本校閱或實機 iPad 驗收。

以學生要做的數學操作，而非來源題數、題號或 generator family 名稱決定精熟題型。填答與單選分開，同一技能內正算與反求分開；純變式沿用同一型。每個元件、原教材 ID 與生成器都保留。

| 小節 | 技能 | 元件 | 原題型 | 修訂後 |
|---|---|---:|---:|---:|
| 3_1_1 | 向量定義 | 3 | 2 | 2 |
| 3_1_2 | 向量的加法作圖 | 3 | 1 | 1 |
| 3_1_3 | 向量的減法作圖 | 7 | 1 | 1 |
| 3_1_4 | 向量的實數積作圖 | 14 | 6 | 7 |
| 3_2_1 | 向量的坐標表示法 | 11 | 6 | 6 |
| 3_2_2 | 向量加減的坐標表示法 | 15 | 8 | 8 |
| 3_2_3 | 向量實數積的坐標表示法 | 2 | 2 | 2 |
| 3_2_4 | 向量實數積的基本性質 | 3 | 2 | 2 |
| 3_2_5 | 向量的平行 | 4 | 2 | 2 |
| 3_2_6 | 單位向量 | 5 | 3 | 3 |
| 3_3_1 | 向量的夾角 | 4 | 4 | 4 |
| 3_3_2 | 向量內積的定義 | 5 | 3 | 3 |
| 3_3_3 | 向量內積的坐標表示法 | 9 | 5 | 5 |
| 3_3_4 | 兩向量的垂直 | 4 | 2 | 2 |
| 3_3_5 | 向量內積的性質 | 6 | 5 | 5 |
| 4_1_1 | 圓的標準式 | 16 | 9 | 9 |
| 4_1_2 | 圓的一般式 | 19 | 10 | 10 |
| 4_2_1 | 點與圓的關係 | 5 | 3 | 3 |
| 4_2_2 | 圓與直線的關係 | 18 | 13 | 9 |
| 4_2_3 | 圓的切線方程式 | 8 | 5 | 5 |
| 4_2_4 | 切線段長 | 4 | 2 | 2 |

### 需人工核對的跨卡應用

- **11776** 和 11760/11761 數學與作答相同，但目前一個教材來源被放在向量加法應用，另外兩個是坐標表示示例；不跨卡合併掌握或在未確認教材安排前移卡。11780/11808（加減卡）及 11768/11769（線性組合卡）也生成相同線性組合，保留原課程位置、待確認。
- **11895** 要求以圓外點的兩切線與圓心形成的四邊形面積，不要解出切線方程式；數學上更接近切線段長的綜合應用。未改卡，待確認原教材安排，再決定要不要連同 skill、來源 registry 與學生端路由一起移。
- **11804** 是 11805 航向題的方位坐標準備題，沒有測內積；保留為獨立前置題，不拿來代替內積題型。11749 目前是選終點的單選，不視為實作向量作圖。
- **11775** 保留原題的正向與反向小題作為混合應用，不併入純正向題，不重複計數。

### 各卡題型與教材 ID

#### 3_1_1 向量定義
- 填答 `express_named_vectors_in_given_basis`：11731, 11732
- 單選 `identify_equal_vector_mcq`：11806

#### 3_1_2 向量的加法作圖
- 填答 `simplify_vector_addition_path_written`：11733, 11734, 11745

#### 3_1_3 向量的減法作圖
- 填答 `simplify_vector_subtraction_path_written`：11735, 11736, 11737, 11738, 11746, 11747, 11816

#### 3_1_4 向量的實數積作圖
- 填答 `solve_scalar_multiple_relation_fill`：11739, 11740, 11750
- 填答 `express_section_point_vector`：11741, 11742, 11744, 11751, 11752, 11753
- 單選 `identify_resultant_path_mcq`：11743
- 填答 `express_collinear_section_vector_written`：11748
- 單選 `construct_linear_combination_choice`：11749
- 填答 `solve_section_coefficient_pair`：11817
- 填答 `express_linear_combination_from_givens`：11818

#### 3_2_1 向量的坐標表示法
- 填答 `compute_vector_components_and_magnitude`：11754, 11755
- 填答 `solve_equal_vector_coordinates`：11756, 11757
- 填答 `compute_directed_segment_and_magnitude`：11758, 11759, 11783
- 填答 `solve_parallelogram_fourth_vertex`：11760, 11761
- 填答 `compute_directed_segment_mixed_multipart`：11775
- 單選 `compute_triangle_perimeter_from_two_vectors`：11822

#### 3_2_2 向量加減的坐標表示法
- 填答 `compute_vector_sum_difference_written`：11762, 11763, 11777, 11807
- 填答 `compute_point_vectors_linear_combination`：11764, 11765, 11778
- 填答 `compute_triangle_chain_and_perimeter`：11766, 11767
- 填答 `solve_parallelogram_fourth_vertex`：11776
- 填答 `compute_triangle_side_from_common_origin_written`：11779
- 填答 `compute_vector_linear_combination`：11780, 11808
- 單選 `compute_vector_sum_difference_choice`：11819
- 填答 `compute_chain_closure_vector_written`：11821

#### 3_2_3 向量實數積的坐標表示法
- 填答 `solve_point_from_vector_combination`：11784
- 單選 `solve_collinear_ratio_mcq`：11820

#### 3_2_4 向量實數積的基本性質
- 填答 `compute_vector_linear_combination`：11768, 11769
- 單選 `solve_unknown_vector_linear_equation`：11823

#### 3_2_5 向量的平行
- 填答 `solve_parallel_vector_parameter`：11770, 11771, 11781
- 單選 `solve_parallel_then_magnitude_mcq`：11809

#### 3_2_6 單位向量
- 填答 `compute_scaled_direction_vector_written`：11772, 11773, 11782
- 單選 `identify_unit_vector_mcq`：11774
- 單選 `compute_scaled_direction_vector_choice`：11810

#### 3_3_1 向量的夾角
- 填答 `compute_cosine_of_angle_from_dot_written`：11799
- 填答 `solve_navigation_heading_correction`：11805
- 單選 `classify_angle_quality_from_dot_mcq`：11815
- 單選 `compute_angle_from_vectors_choice`：11824

#### 3_3_2 向量內積的定義
- 填答 `compute_regular_polygon_edge_dot`：11785, 11786, 11796
- 填答 `compute_dot_product_from_magnitudes_angle`：11797
- 填答 `compute_dot_identity_multipart`：11802

#### 3_3_3 向量內積的坐標表示法
- 填答 `compute_dot_product_coordinates`：11787, 11788, 11798, 11811
- 填答 `compute_cosine_of_angle_from_dot`：11789, 11790
- 填答 `plot_navigation_points_coordinates`：11804
- 單選 `compute_midpoint_dot_product`：11812
- 單選 `solve_dot_product_parameter_mcq`：11813

#### 3_3_4 兩向量的垂直
- 填答 `solve_perpendicular_vector_parameter`：11791, 11792, 11800
- 填答 `solve_perpendicular_composite_parameter`：11814

#### 3_3_5 向量內積的性質
- 填答 `compute_dot_product_from_magnitudes_angle_written`：11793, 11794
- 單選 `classify_dot_sign_from_diagram_mcq`：11795
- 填答 `expand_perpendicular_dot_product`：11801
- 填答 `solve_angle_from_magnitude_identity`：11803
- 單選 `compute_norm_of_vector_difference_choice`：11825

#### 4_1_1 圓的標準式
- 填答 `identify_center_radius_from_standard`：11826, 11827, 11841
- 填答 `interpret_circular_locus_equation`：11828
- 填答 `write_circle_equations_from_conditions`：11829, 11842
- 填答 `circle_from_diameter_endpoints`：11830, 11831, 11844, 11891
- 填答 `circle_equal_radius_at_origin`：11843
- 填答 `translate_and_scale_circle`：11850, 11877
- 單選 `circle_origin_through_lines_intersection`：11886
- 單選 `circle_same_center_scaled_area`：11887
- 單選 `circle_center_tangent_to_line`：11890

#### 4_1_2 圓的一般式
- 填答 `identify_center_radius_from_general`：11832, 11833, 11834, 11835, 11845
- 填答 `solve_circle_parameter_range`：11836, 11837, 11847
- 填答 `circle_through_three_points`：11838, 11839, 11848, 11892
- 單選 `circle_center_on_axis_area`：11840
- 填答 `classify_general_circle_graph`：11846
- 填答 `translate_and_scale_circle`：11849
- 單選 `evaluate_center_radius_expression`：11876
- 填答 `compute_circle_area_from_general`：11888
- 單選 `identify_circle_from_product_form`：11889
- 單選 `solve_circle_parameter_range_mcq`：11893

#### 4_2_1 點與圓的關係
- 填答 `classify_point_vs_circles_multipart`：11851, 11852, 11866
- 填答 `solve_point_circle_parameter_range`：11875
- 單選 `identify_point_on_circle_mcq`：11884

#### 4_2_2 圓與直線的關係
- 填答 `classify_line_circle_relation_written`：11853, 11854, 11867, 11869
- 填答 `solve_line_circle_parameter_range`：11855, 11868
- 填答 `solve_line_circle_tangent_parameter_written`：11856, 11883
- 填答 `compute_chord_length`：11857, 11858, 11870, 11874
- 單選 `count_line_vs_two_circles_intersections`：11865
- 單選 `classify_line_circle_relation_mcq`：11878, 11882
- 單選 `solve_diameter_chord_parameter_mcq`：11879
- 單選 `solve_line_circle_tangent_parameter_choice`：11880
- 單選 `compute_triangle_center_chord_area`：11881

#### 4_2_3 圓的切線方程式
- 填答 `tangent_at_point_on_circle`：11859, 11860, 11871
- 填答 `tangents_parallel_to_line`：11861, 11872
- 填答 `tangents_perpendicular_to_line`：11862
- 單選 `tangent_at_point_on_circle_mcq`：11885
- 單選 `compute_tangents_from_point_quad_area`：11895

#### 4_2_4 切線段長
- 填答 `compute_tangent_segment_lengths`：11863, 11864, 11873
- 單選 `compute_tangent_segment_length_mcq`：11894
