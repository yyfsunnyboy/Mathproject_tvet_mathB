"""Exact Unit 8 source contracts and deterministic candidate generation.

Seed 0 preserves the official Stage 1 wording and the independent audit.
Figure-dependent items, proofs, and drawings stay on the original source.
Text-only items may use finite variants whose answers are recomputed exactly.
"""
from __future__ import annotations

from base64 import b64encode
from fractions import Fraction
from hashlib import sha256

from . import domain

SKILL_REP = "gh_VectorRepresentation"
SKILL_ADD = "gh_VectorAdditionAndSubtraction"
SKILL_SCALAR = "gh_ScalarMultiplicationOfVectors"
SKILL_LINEAR = "gh_LinearCombinationOfVectors"
SKILL_SECTION = "gh_VectorSectionFormula"

SOURCE_SHA256 = "bcfc1f9b7adc1e28b6fb725ef1c2c708463da1dac0a85c00c5b92c29c3a76f30"

ORDER = (
    "ex1", "pr1", "pr2", "ex2", "pr3",
    "pr4", "ex3", "pr5", "ex4", "pr6",
    "pr7", "ex5", "pr8",
    "ex6", "pr9",
    "ex7", "pr10", "ex8", "pr11",
    "ex9", "pr12", "ex10", "pr13", "ex11", "pr14",
    "ex12", "pr15", "ex13", "pr16", "ex14", "pr17", "ex15", "pr18", "pr19",
    "tf1", "tf2", "tf3", "tf4", "tf5",
    "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8",
    "q9", "q10", "q11", "q12", "q13", "q14", "q15", "q16",
)
WORKSHEET = (
    "tf1", "tf2", "tf3", "tf4", "tf5",
    "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8",
    "q9", "q10", "q11", "q12", "q13", "q14", "q15", "q16",
)

SOURCE_IDS = {
    "ex1": 2101594, "pr1": 2101596, "pr2": 2101597, "ex2": 2101595, "pr3": 2101598,
    "pr4": 2101605, "ex3": 2101603, "pr5": 2101606, "ex4": 2101604, "pr6": 2101607,
    "pr7": 2101622, "ex5": 2101611, "pr8": 2101623,
    "ex6": 2101612, "pr9": 2101624,
    "ex7": 2101613, "pr10": 2101625, "ex8": 2101614, "pr11": 2101626,
    "ex9": 2101615, "pr12": 2101627, "ex10": 2101616, "pr13": 2101628, "ex11": 2101617, "pr14": 2101629,
    "ex12": 2101618, "pr15": 2101630, "ex13": 2101619, "pr16": 2101631, "ex14": 2101620, "pr17": 2101632,
    "ex15": 2101621, "pr18": 2101633, "pr19": 2101634,
    "tf1": 2101599, "tf2": 2101600, "tf3": 2101635, "tf4": 2101608, "tf5": 2101636,
    "q1": 2101601, "q2": 2101602, "q3": 2101609, "q4": 2101610, "q5": 2101637,
    "q6": 2101638, "q7": 2101639, "q8": 2101640, "q9": 2101641, "q10": 2101642,
    "q11": 2101643, "q12": 2101644, "q13": 2101645, "q14": 2101646, "q15": 2101647, "q16": 2101648,
}

LABELS = {
    **{f"ex{i}": f"例題{i}" for i in range(1, 16)},
    **{f"pr{i}": f"隨堂練習{i}" for i in range(1, 20)},
    **{f"tf{i}": f"8習題 觀念澄清{i}" for i in range(1, 6)},
    **{f"q{i}": f"8習題 基礎題{i}" for i in range(1, 12)},
    **{f"q{i}": f"8習題 進階題{i}" for i in range(12, 17)},
}

SOURCE_TYPES = {
    **{f"ex{i}": "textbook_example" for i in range(1, 16)},
    **{f"pr{i}": "in_class_practice" for i in range(1, 20)},
    **{f"tf{i}": "chapter_exercise" for i in range(1, 6)},
    **{f"q{i}": "basic_exercise" for i in range(1, 12)},
    **{f"q{i}": "advanced_exercise" for i in range(12, 17)},
}

OWNERS = {
    "ex1": SKILL_REP, "pr1": SKILL_REP, "pr2": SKILL_REP, "ex2": SKILL_REP, "pr3": SKILL_REP,
    "tf1": SKILL_REP, "q1": SKILL_REP, "q2": SKILL_REP, "q16": SKILL_REP,
    "pr4": SKILL_ADD, "ex3": SKILL_ADD, "pr5": SKILL_ADD, "ex4": SKILL_ADD, "pr6": SKILL_ADD, "tf2": SKILL_ADD,
    "pr7": SKILL_SCALAR, "ex5": SKILL_SCALAR, "pr8": SKILL_SCALAR, "ex7": SKILL_SCALAR, "pr10": SKILL_SCALAR,
    "ex8": SKILL_SCALAR, "pr11": SKILL_SCALAR, "tf3": SKILL_SCALAR, "q3": SKILL_SCALAR, "q5": SKILL_SCALAR, "q13": SKILL_SCALAR,
    "ex6": SKILL_LINEAR, "pr9": SKILL_LINEAR, "ex9": SKILL_LINEAR, "pr12": SKILL_LINEAR, "ex10": SKILL_LINEAR,
    "pr13": SKILL_LINEAR, "ex11": SKILL_LINEAR, "pr14": SKILL_LINEAR, "tf5": SKILL_LINEAR,
    "q4": SKILL_LINEAR, "q7": SKILL_LINEAR, "q8": SKILL_LINEAR, "q12": SKILL_LINEAR,
    "ex12": SKILL_SECTION, "pr15": SKILL_SECTION, "ex13": SKILL_SECTION, "pr16": SKILL_SECTION,
    "ex14": SKILL_SECTION, "pr17": SKILL_SECTION, "ex15": SKILL_SECTION, "pr18": SKILL_SECTION, "pr19": SKILL_SECTION,
    "tf4": SKILL_SECTION, "q6": SKILL_SECTION, "q9": SKILL_SECTION, "q10": SKILL_SECTION,
    "q11": SKILL_SECTION, "q14": SKILL_SECTION, "q15": SKILL_SECTION,
}

INHERITED_LINKS = {
    "pr1": "例題1", "pr2": "例題2", "pr3": "例題2", "pr4": "例題4", "pr5": "例題4", "pr6": "例題4",
    "pr7": "例題7", "pr8": "例題8", "pr9": "例題9", "pr10": "例題10", "pr11": "例題11",
    "pr12": "例題12", "pr13": "例題13", "pr14": "例題14", "pr15": "例題15", "pr16": "例題15",
    "pr17": "例題15", "pr18": "例題15", "pr19": "例題15",
}
PEDAGOGICAL_LINKS = {
    "pr1": "例題1", "pr2": "例題2", "pr3": "例題2", "pr4": "例題4", "pr5": "例題3", "pr6": "例題4",
    "pr7": "例題7", "pr8": "例題5", "pr9": "例題6", "pr10": "例題7", "pr11": "例題8",
    "pr12": "例題9", "pr13": "例題10", "pr14": "例題11", "pr15": "例題12", "pr16": "例題13",
    "pr17": "例題14", "pr18": "例題15", "pr19": "例題15",
}

OPERATIONS = {
    "ex1": "m3a_u08_equal_vectors_multiselect",
    "pr1": "m3a_u08_distinct_square_side_vectors",
    "pr2": "m3a_u08_angle_coordinate_vectors",
    "ex2": "m3a_u08_displacement_and_parallelogram_vertex",
    "pr3": "m3a_u08_equal_displacement_endpoint_and_norm",
    "pr4": "m3a_u08_draw_vector_sums_on_oblique_grid",
    "ex3": "m3a_u08_coordinate_sum_difference_and_norms",
    "pr5": "m3a_u08_coordinate_difference_and_norm",
    "ex4": "m3a_u08_triangle_difference_and_perimeter",
    "pr6": "m3a_u08_midpoint_three_vectors",
    "pr7": "m3a_u08_signed_quarter_point_coefficients",
    "ex5": "m3a_u08_scalar_combinations_and_norms",
    "pr8": "m3a_u08_scalar_difference_and_norm",
    "ex6": "m3a_u08_fence_linear_combinations",
    "pr9": "m3a_u08_fence_difference_vector",
    "ex7": "m3a_u08_midpoint_theorem_proof",
    "pr10": "m3a_u08_proportional_segment_scalar",
    "ex8": "m3a_u08_parallel_parameter",
    "pr11": "m3a_u08_collinear_parallel_and_coordinate",
    "ex9": "m3a_u08_parallelogram_two_decompositions",
    "pr12": "m3a_u08_parallelogram_diagonal_decompositions",
    "ex10": "m3a_u08_express_as_linear_combination",
    "pr13": "m3a_u08_ordered_linear_combination_coefficients",
    "ex11": "m3a_u08_draw_linear_combination_regions",
    "pr14": "m3a_u08_region_drawing_and_areas",
    "ex12": "m3a_u08_internal_section_decompositions",
    "pr15": "m3a_u08_trisection_difference",
    "ex13": "m3a_u08_external_section_beyond_b",
    "pr16": "m3a_u08_external_section_beyond_a",
    "ex14": "m3a_u08_internal_and_external_division_points",
    "pr17": "m3a_u08_internal_division_point",
    "ex15": "m3a_u08_centroid_coefficients_and_proof",
    "pr18": "m3a_u08_centroid_vector_sum_proof",
    "pr19": "m3a_u08_forward_centroid",
    "tf1": "m3a_u08_tf_midpoint_orientation",
    "tf2": "m3a_u08_tf_chain_sum",
    "tf3": "m3a_u08_tf_unit_direction",
    "tf4": "m3a_u08_tf_vector_midpoint",
    "tf5": "m3a_u08_tf_independent_basis",
    "q1": "m3a_u08_endpoint_from_displacement_and_norm",
    "q2": "m3a_u08_parallelogram_unknown_coordinates",
    "q3": "m3a_u08_scalar_combination_and_norm",
    "q4": "m3a_u08_star_linear_combinations",
    "q5": "m3a_u08_parallel_unknown_component",
    "q6": "m3a_u08_extended_segment_decomposition",
    "q7": "m3a_u08_ordered_basis_coefficients",
    "q8": "m3a_u08_reverse_shaded_region_bounds",
    "q9": "m3a_u08_internal_chain_decomposition",
    "q10": "m3a_u08_two_division_points_set",
    "q11": "m3a_u08_reverse_centroid_vertex",
    "q12": "m3a_u08_hexagon_basis_decomposition",
    "q13": "m3a_u08_opposite_parallel_ratio_and_vertex",
    "q14": "m3a_u08_area_ratio_and_signed_coefficients",
    "q15": "m3a_u08_line_intersection_ratio_and_area",
    "q16": "m3a_u08_rhombus_equal_sides_at_a",
}

MANUAL = frozenset({"ex7", "ex11", "pr4", "pr18"})
MIXED = frozenset({"ex15", "pr14"})

# Figures attached to the student stem. pr9 inherits the unmarked example 6 fence.
FIGURES = {
    "ex1": [("2101594-1.png", "3bf8db744963e9975ef43fa797832b34f3086b100096fd24768ed541bb271135")],
    "pr1": [("2101596-1.png", "951e70a5cec259d7f13bd35eaee68e5c96e504128fd5f7747d6117561c92fb35")],
    "pr2": [("2101597-1.png", "1e581f463f8647b639f140cc6e8deab0480aa22fe52b3748f715c510f616adb5")],
    "pr4": [("2101605-1.png", "cb88d58176ef57425cde8b67f1c8da678857cca7deb429705dbe0cbe390f307e")],
    "pr6": [("2101607-1.png", "3ae9913412e0ba101b192b84fc9cc0659bf04103fc4b94b8c18b92025343da52")],
    "pr7": [("2101622-1.png", "6ed65011a0879a391426b04f2a04359aafd0391b40e68286be0cca18c7f7e9b4")],
    "ex6": [("2101612-1.png", "0fa922ae4ff9b9d7298fcc3e99ab9b3b69c4d702c705970055ee1f4acb6fec12")],
    "pr9": [("2101624-1.png", "765d9a0fc25822c146d9709b451eee951532514db8c4f56350b2a1b14ab7f413")],
    "ex9": [("2101615-1.png", "14466d369201dad5fd682df4fc8511764bebb9fdfa00e55a926990ff6d243599")],
    "pr12": [("2101627-1.png", "2f5ba34833d13e750ccd351444c879ba83bf01872873790feb05597669d75fb7")],
    "pr14": [
        ("2101629-1.png", "89b41efa7f70d0360e58cfa6ad47bdf6664d768defadedc7effda5da230d7035"),
        ("2101629-2.png", "7e928cf3bd4b3e7d421587af12b2f99623a731c8c6675f8779d396b79962da5c"),
    ],
    "ex12": [("2101618-1.png", "0a6e7e5dec98fa6d9baa781c1527460dab6c9cdf88e6170d73ffe4193bf2bc16")],
    "pr15": [("2101630-1.png", "74ff46481cfc3ea43a550ac135ca0e75dc63f6fa3fe348b18a791c5db19daa88")],
    "ex13": [("2101619-1.png", "84b785c392afd02fd940c0f7fccbf4c7c9844ea104d34facecca4845f15991da")],
    "pr16": [("2101631-1.png", "fdc9f974ab57cdfe1235502a9e02acc7b14e6ff5e7229ef5f087d2ab3310a564")],
    "q4": [("2101610-1.png", "c9c2e331a8caa7f030b60738bb72263e81d4c93fa5cb59bd91b64f45089c967d")],
    "q6": [("2101638-1.png", "b56d63c055dd238d41a90460944bb080d2822e3725a20eaffe58a87de835067b")],
    "q8": [("2101640-1.png", "b4811f5868c050cfde2052fe07ef181908c28c4701c19ae9c75560880076913a")],
    "q9": [("2101641-1.png", "1dbb4343ec5ccb27ef026d59209c023c8749a8716223c779ab63d607ee550211")],
    "q12": [("2101644-1.png", "9cdb97cda7f9b27f00e19195a4b9ba134c260680c9f8716f20e302db70c2ff15")],
    "q13": [("2101645-1.png", "aa366a7486e89603e61318bf5c7818ce5de883f2bc180243006ac18c5e7a13cb")],
    "q15": [("2101647-1.png", "c636f58ae4e8eb1d3426e0dbf2a8ed79861987b2a281930f69bc7b6581d9236e")],
}
SOURCE_FIGURES = dict(FIGURES)
SOURCE_FIGURES["pr9"] = [("2101624-1.png", "765d9a0fc25822c146d9709b451eee951532514db8c4f56350b2a1b14ab7f413")]

FIGURE_DEPENDENT = frozenset(FIGURES) | {"ex11"}
FIXED = MANUAL | MIXED | FIGURE_DEPENDENT

STAGES = {
    "ex1": "basic", "pr1": "basic", "ex2": "basic", "pr3": "basic",
    "pr2": "advanced",
    "ex3": "basic", "pr5": "basic",
    "ex4": "advanced", "pr6": "advanced",
    "pr4": "reference",
    "ex5": "basic", "pr8": "basic", "pr7": "basic", "pr10": "basic",
    "ex8": "advanced", "pr11": "advanced",
    "ex7": "reference",
    "ex10": "basic", "pr13": "basic",
    "ex6": "advanced", "pr9": "advanced", "ex9": "advanced", "pr12": "advanced",
    "ex11": "reference", "pr14": "advanced",
    "ex12": "basic", "pr15": "basic", "pr17": "basic", "pr19": "basic",
    "ex13": "advanced", "pr16": "advanced", "ex14": "advanced", "ex15": "advanced",
    "pr18": "reference",
}
STAGES.update({key: "assessment" for key in WORKSHEET})

ORIGINAL = {
    "ex1": "如圖，已知△ABC為正三角形，\\(P,\\ Q,\\ R\\) 是三邊的中點。選出所有與 \\(\\overrightarrow{PQ}\\) 相等的向量。\n(1)\\(\\overrightarrow{PR}\\) (2)\\(\\overrightarrow{AR}\\) (3)\\(\\overrightarrow{RA}\\) (4)\\(\\overrightarrow{RC}\\) (5)\\(\\overrightarrow{QR}\\)。",
    "pr1": "正方形ABCD的四個邊可決定幾個不相等的向量？",
    "pr2": "如圖，已知A點在x軸上，\\({\\overline{ OA }} = {\\overline{ OB }} =4\\)，\n\\(\\angle AOB=120{}^\\circ\\)，求向量 \\(\\overrightarrow{OA}\\) 與 \\(\\overrightarrow{OB}\\) 的坐標表示。",
    "ex2": "已知坐標平面上的三點 \\(A\\left ( { 1,\\ 1 } \\right ),\\ B\\left ( { 3,\\ 2 } \\right )\\) 與 \\(C\\left ( { 4,\\ 5 } \\right )\\)，且ABCD為平行四邊形。\n(1)求向量 \\(\\overrightarrow{AB}\\) 與 \\(\\overrightarrow{BC}\\)。 (2) 求D點的坐標。",
    "pr3": "已知坐標平面上的三點 \\(A\\left ( { 3,\\ 4 } \\right ),\\ B\\left ( { -1,\\ 7 } \\right )\\) 與 \\(C\\left ( { -2,\\ 3 } \\right )\\)，且 \\(\\overrightarrow{CD}=\\overrightarrow{AB}\\)。\n(1)求向量 \\(\\overrightarrow{AB}\\) 及 \\(\\left | { \\overrightarrow{AB} } \\right |\\)。\n(2)求D點的坐標。",
    "pr4": "下圖中，每個小平行四邊形均全等。請以A點為始點畫出 \\(\\vec{a}+\\vec{b}\\) 與 \\(\\vec{a}+\\vec{c}\\)。",
    "ex3": "已知向量 \\(\\vec{a}=\\left ( { 2,\\ -1 } \\right ),\\ \\vec{b}=\\left ( { 1,\\ 5 } \\right )\\)。\n(1)求向量 \\(\\vec{a}+\\vec{b}\\) 及其長度。 (2)求向量 \\(\\vec{a}-\\vec{b}\\) 及其長度。",
    "pr5": "已知 \\(\\vec{a}=\\left ( { 5,\\ -4 } \\right ),\\ \\vec{b}=\\left ( { -3,\\ 2 } \\right )\\)，求 \\(\\vec{a}-\\vec{b}\\) 及 \\(\\left | { \\vec{a}-\\vec{b} } \\right |\\)。",
    "ex4": "在△ABC中，已知 \\(\\overrightarrow{AB}=\\left ( { 3,\\ 4 } \\right ),\\ \\overrightarrow{AC}=\\left ( { 7,\\ 1 } \\right )\\)，求 \\(\\overrightarrow{BC}\\) 及△ABC的周長。",
    "pr6": "在△ABC中，已知D是 \\({\\overline{ BC }}\\) 的中點，且 \\(\\overrightarrow{DA}=\\left ( { 2,\\ 3 } \\right ),\\ \\overrightarrow{DB}=\\left ( { -1,\\ 2 } \\right )\\)，求下列各向量。\n(1)\\(\\overrightarrow{AB}\\)。\n(2)\\(\\overrightarrow{DC}\\)。\n(3)\\(\\overrightarrow{AC}\\)。",
    "pr7": "如圖，\\(P,\\ Q,\\ R\\) 為 \\({\\overline{ AB }}\\) 的四等分點。\n已知 \\(\\overrightarrow{AR}=x\\overrightarrow{PR},\\ \\overrightarrow{AP}=y\\overrightarrow{BP}\\)，求實數 \\(x,\\ y\\) 的值。",
    "ex5": "已知向量 \\(\\vec{a}=\\left ( { 2,\\ -3 } \\right ),\\ \\vec{b}=\\left ( { 2,\\ 3 } \\right ),\\ \\vec{c}=\\left ( { -1,\\ -3 } \\right )\\)。\n(1)求向量 \\(\\vec{a}+3\\vec{b}\\) 及其長度。 (2)求向量 \\(2\\vec{a}-\\vec{b}-2\\vec{c}\\) 及其長度。",
    "pr8": "已知 \\(\\vec{a}=\\left ( { -1,\\ 1 } \\right ),\\ \\vec{b}=\\left ( { 2,\\ -1 } \\right )\\)，求 \\(2\\vec{a}-\\vec{b}\\) 及 \\(\\left | { 2\\vec{a}-\\vec{b} } \\right |\\)。",
    "ex6": "右圖是工地圍籬經常使用的菱形網，它是由鐵絲交織而成。今將菱形網的格線視為直線，則此菱形網可由兩組等距離的平行線所構成；再將格線的五個交點分別標記為 \\(O,\\ A,\\ B,\\ P\\) 及Q，且令 \\(\\vec{a}=\\overrightarrow{OA}\\) 及 \\(\\vec{b}=\\overrightarrow{OB}\\)。試用 \\(\\vec{a}\\) 與 \\(\\vec{b}\\) 表示下列各向量。\n(1)\\(\\overrightarrow{OP}\\)。 (2)\\(\\overrightarrow{OQ}\\)。 (3)\\(\\overrightarrow{OP}\\ -2\\overrightarrow{OQ}\\)。",
    "pr9": "如圖，菱形網由兩組等距離的平行線構成。格線上的五個交點標為 \\(O,A,B,P,Q\\)，令 \\(\\vec a=\\overrightarrow{OA}\\)、\\(\\vec b=\\overrightarrow{OB}\\)。試用 \\(\\vec a\\) 與 \\(\\vec b\\) 表示向量 \\(\\overrightarrow{PQ}\\)。",
    "ex7": "在△ABC中，\\(D,\\ E\\) 分別為 \\({\\overline{ AB }}\\) 與 \\({\\overline{ AC }}\\) 的中點，證明：\n\\({\\overline{ DE }} \\parallel {\\overline{ BC }}\\) 且 \\({\\overline{ DE }} =\\frac { 1 } { 2 } {\\overline{ BC }}\\)。",
    "pr10": "在△ABC中，\\(D,\\ E\\) 分別在 \\({\\overline{ AB }}\\) 與 \\({\\overline{ AC }}\\) 上，且 \\({\\overline{ AD }} \\,\\ :\\ \\, {\\overline{ DB }} = {\\overline{ AE }} \\,\\ :\\ \\, {\\overline{ EC }} =1\\,\\ :\\ \\,2\\)。\n已知 \\(\\overrightarrow{DE}=r\\overrightarrow{BC}\\)，求實數r的值。",
    "ex8": "已知 \\(\\vec{a}=\\left ( { 1,\\ 2 } \\right ),\\ \\vec{b}=\\left ( { 2,\\ 3 } \\right ),\\ \\vec{c}=\\left ( { 3,\\ 4 } \\right )\\)，且實數t滿足 \\(\\left ( { \\vec{a}+t\\vec{b} } \\right )\\parallel \\vec{c}\\)，求t的值。",
    "pr11": "設坐標平面上 \\(A\\left ( { 1,\\ 1 } \\right ),\\ B\\left ( { 2,\\ -4 } \\right ),\\ C\\left ( { x,\\ -9 } \\right )\\) 三點共線。\n(1)問：向量 \\(\\overrightarrow{AB}\\) 與 \\(\\overrightarrow{AC}\\) 是否平行？\n(2)求實數x的值。",
    "ex9": "如圖，在平行四邊形ABCD中，\\(\\overrightarrow{AE}=3\\overrightarrow{EC}\\),\nF為 \\({\\overline{ BC }}\\) 的中點。\n(1)已知 \\(\\overrightarrow{AE}=x\\overrightarrow{AB}\\ +y\\overrightarrow{AD}\\)，求 \\(x,\\ y\\) 的值。\n(2)已知 \\(\\overrightarrow{EF}=r\\overrightarrow{AB}\\ +s\\overrightarrow{AD}\\)，求 \\(r,\\ s\\) 的值。",
    "pr12": "如圖，在平行四邊形ABCD中，\\(\\overrightarrow{AE}=\\frac { 2 } { 3 }\\overrightarrow{AC}\\)。\n(1)已知 \\(\\overrightarrow{AE}=x\\overrightarrow{AB}\\ +y\\overrightarrow{AD}\\)，求 \\(x,\\ y\\) 的值。\n(2)已知 \\(\\overrightarrow{EB}=r\\overrightarrow{AB}\\ +s\\overrightarrow{AD}\\)，求 \\(r,\\ s\\) 的值。",
    "ex10": "將向量 \\(\\vec{c}=\\left ( { 4,\\ 5 } \\right )\\) 表成向量 \\(\\vec{a}=\\left ( { 1,\\ 2 } \\right )\\) 與 \\(\\vec{b}=\\left ( { 2,\\ 1 } \\right )\\) 的線性組合。",
    "pr13": "已知向量 \\(\\vec{a}=\\left ( { 2,\\ 1 } \\right ),\\ \\vec{b}=\\left ( { -1,\\ 2 } \\right ),\\ \\vec{c}=\\left ( { 7,\\ -4 } \\right )\\)，求滿足 \\(\\vec{c}=x\\vec{a}+y\\vec{b}\\) 的 \\(x,\\ y\\) 之值。",
    "ex11": "設 \\(O\\left ( { 0,\\ 0 } \\right ),\\ A\\left ( { 3,\\ 0 } \\right ),\\ B\\left ( { 1,\\ 2 } \\right )\\) 為坐標平面上三點，且令 \\(\\overrightarrow{OP}=x\\overrightarrow{OA}\\ +y\\overrightarrow{OB}\\)。\n試依下列各指定範圍標出所有P點所形成的區域：\n(1)\\(x=1,\\ y=1\\)。 (2)\\(x=1,\\ 0\\le y\\le 1\\)。 (3)\\(0\\le x\\le 1,\\ 0\\le y\\le 1\\)。",
    "pr14": "設 \\(O(0,0), A(3,0), B(1,2)\\)，令 \\(\\overrightarrow{OP}=x\\overrightarrow{OA}+y\\overrightarrow{OB}\\)。依下列範圍標出所有 \\(P\\) 點所形成的區域，並求其面積：\n(1)\\(-1\\le x\\le 1,\\ 0\\le y\\le 1\\)。 (2)\\(-1\\le x\\le 1,\\ -1\\le y\\le 1\\)。",
    "ex12": "如圖，在△OAB中，P為 \\({\\overline{ AB }}\\) 邊上一點，\n且 \\({\\overline{ BP }} =2 {\\overline{ AP }} ,\\ C\\) 為 \\({\\overline{ OB }}\\) 的中點。\n(1)已知 \\(\\overrightarrow{OP}=x\\overrightarrow{OA}\\ +y\\overrightarrow{OB}\\)，求 \\(x,\\ y\\) 的值。\n(2)已知 \\(\\overrightarrow{CP}=r\\overrightarrow{OA}\\ +s\\overrightarrow{OB}\\)，求 \\(r,\\ s\\) 的值。",
    "pr15": "如圖，在△OAB中，\\(C,\\ P\\) 分別為 \\({\\overline{ OA }} ,\\ {\\overline{ AB }}\\) 邊上的三等分點。已知 \\(\\overrightarrow{CP}=x\\overrightarrow{OA}\\ +y\\overrightarrow{OB}\\)，求 \\(x,\\ y\\) 的值。",
    "ex13": "如圖，\\(O,\\ A,\\ B\\) 三點不共線，P點在直線AB上，\n但P點不在線段AB上，且 \\({\\overline{ AP }} =5,\\ {\\overline{ BP }} =3\\)。\n已知 \\(\\overrightarrow{OP}=x\\overrightarrow{OA}\\ +y\\overrightarrow{OB}\\)，求 \\(x,\\ y\\) 的值。",
    "pr16": "如圖，\\(O,\\ A,\\ B\\) 三點不共線，P點在直線AB上，\n但P點不在線段AB上，且 \\({\\overline{ BP }} \\,\\ :\\ \\, {\\overline{ AP }} =5\\,\\ :\\ \\,3\\)。\n已知 \\(\\overrightarrow{OP}=x\\overrightarrow{OA}\\ +y\\overrightarrow{OB}\\)，求 \\(x,\\ y\\) 的值。",
    "ex14": "設 \\(A\\left ( { 2,\\ 5 } \\right ),\\ B\\left ( { -3,\\ 0 } \\right )\\) 為坐標平面上的兩點，P為直線AB上一點，且\n\\({\\overline{ AP }} \\,\\ :\\ \\, {\\overline{ PB }} =2\\,\\ :\\ \\,3\\)。\n(1)當P在線段AB上時，求P點坐標。\n(2)當P不在線段AB上時，求P點坐標。",
    "pr17": "已知 \\(A\\left ( { 2,\\ -1 } \\right ),\\ B\\left ( { -1,\\ 5 } \\right )\\) 為坐標平面上的兩點，P點在線段AB上，且\n\\({\\overline{ AP }} \\,\\ :\\ \\, {\\overline{ PB }} =1\\,\\ :\\ \\,2\\)，求P點的坐標。",
    "ex15": "設G是△ABC的重心，O為平面上任一點。\n(1)已知 \\(\\overrightarrow{AG}=x\\overrightarrow{AB}\\ +y\\overrightarrow{AC}\\)，求 \\(x,\\ y\\) 的值。\n(2)利用(1)的結果導出 \\(\\overrightarrow{OG}=\\frac { 1 } { 3 }\\overrightarrow{OA}\\ +\\frac { 1 } { 3 }\\overrightarrow{OB}\\ +\\frac { 1 } { 3 }\\overrightarrow{OC}\\)。",
    "pr18": "已知G是△ABC的重心，證明：\\(\\overrightarrow{GA}\\ +\\overrightarrow{GB}\\ +\\overrightarrow{GC}=\\overrightarrow{0}\\)。",
    "pr19": "已知 \\(A\\left ( { 3,\\ 2 } \\right ),\\ B\\left ( { -2,\\ 1 } \\right )\\)、\\(C\\left ( { 5,\\ 6 } \\right )\\) 為坐標平面上的三點，求△ABC的重心坐標。",
    "tf1": "下列敘述對的打「○」，錯的打「╳」。\n若M為 \\({\\overline{ AB }}\\) 的中點，則 \\(\\overrightarrow{AM}=\\overrightarrow{BM}\\)。",
    "tf2": "下列敘述對的打「○」，錯的打「╳」。\n若 \\(\\overrightarrow{AB}=\\left ( { 1,\\ 2 } \\right ),\\ \\overrightarrow{BC}=\\left ( { 1,\\ 1 } \\right ),\\ \\overrightarrow{CD}=\\left ( { -2,\\ 3 } \\right )\\)，則 \\(\\overrightarrow{AD}=\\left ( { 0,\\ 6 } \\right )\\)。",
    "tf3": "下列敘述對的打「○」，錯的打「╳」。\n與 \\(\\vec{a}=\\left ( { 3,\\ 4 } \\right )\\) 方向相同且長度為 \\(1\\) 的向量為 \\(\\left ( { \\frac { 3 } { 5 },\\ \\frac { 4 } { 5 } } \\right )\\)。",
    "tf4": "下列敘述對的打「○」，錯的打「╳」。\n在△ABC中，若P為 \\({\\overline{ BC }}\\) 的中點，則 \\(\\overrightarrow{AP}=\\frac { 1 } { 2 }\\overrightarrow{AB}\\ +\\frac { 1 } { 2 }\\overrightarrow{AC}\\)。",
    "tf5": "下列敘述對的打「○」，錯的打「╳」。\n若兩不平行的非零向量 \\(\\vec{a}\\) 與 \\(\\vec{b}\\) 滿足 \\(x\\vec{a}\\ +y\\vec{b}=\\overrightarrow{0}\\)，則 \\(x=y=0\\)。",
    "q1": "已知A點的坐標為 \\(\\left ( { 1,\\ 2 } \\right )\\)，且 \\(\\overrightarrow{AB}=\\left ( { -3,\\ 4 } \\right )\\)，求B點的坐標及 \\(\\left | { \\overrightarrow{AB} } \\right |\\)。",
    "q2": "已知平行四邊形ABCD的四個頂點為 \\(A\\left ( { a,\\ 1 } \\right ),\\ B\\left ( { 3,\\ b } \\right ),\\ C\\left ( { 7,\\ 3 } \\right )\\) 與 \\(D\\left ( { 5,\\ -1 } \\right )\\)，\n求實數 \\(a,\\ b\\) 的值。",
    "q3": "已知 \\(\\vec{a}=\\left ( { -2,\\ 1 } \\right ),\\ \\vec{b}=\\left ( { 1,\\ 2 } \\right )\\)，求 \\(\\vec{a}\\ -2\\vec{b}\\) 及 \\(\\left | { \\vec{a}\\ -2\\vec{b} } \\right |\\)。",
    "q4": "右圖的六角星是由 \\(12\\) 個小正三角形所拼接而成，試用 \\(\\vec{a}\\) 與 \\(\\vec{b}\\) 表示下列各向量：\n(1)\\(\\overrightarrow{OP}\\)。 (2)\\(\\overrightarrow{OQ}\\)。 (3)\\(2\\overrightarrow{OP}-3\\overrightarrow{OQ}\\)。",
    "q5": "設 \\(\\vec{a}=\\left ( { 3,\\ 2 } \\right ),\\ \\vec{b}=\\left ( { 2,\\ t } \\right )\\)，且 \\(\\vec{a}\\parallel \\vec{b}\\)，求實數t的值。",
    "q6": "如右圖，D為 \\({\\overline{ AB }}\\) 的中點，\\({\\overline{ AC }} \\,\\ :\\ \\, {\\overline{ CE }} =2\\,\\ :\\ \\,1\\)。已知 \\(\\overrightarrow{DE}=x\\overrightarrow{AB}\\ +y\\overrightarrow{AC}\\)，求 \\(x,\\ y\\) 的值。",
    "q7": "已知 \\(\\vec{a}=\\left ( { 1,\\ 1 } \\right ),\\ \\vec{b}=\\left ( { -1,\\ 3 } \\right ),\\ \\vec{c}=\\left ( { -1,\\ 7 } \\right )\\)，求滿足 \\(\\vec{c}=x\\vec{a}\\ +y\\vec{b}\\) 的 \\(x,\\ y\\) 之值。",
    "q8": "如右圖，每個小平行四邊形均全等，且令 \\(\\overrightarrow{OP}=x\\overrightarrow{OA}\\ +y\\overrightarrow{OB}\\)。已知鋪色區域表示P點所形成的區域，求 \\(x,\\ y\\) 的範圍。",
    "q9": "如右圖，在△OAB中，C為 \\({\\overline{ OB }}\\) 中點，\\({\\overline{ AD }} \\,\\ :\\ \\, {\\overline{ DC }} =2\\,\\ :\\ \\,3\\)。\n設 \\(\\overrightarrow{OD}=x\\overrightarrow{OA}\\ +y\\overrightarrow{OB}\\)，求 \\(x,\\ y\\) 的值。",
    "q10": "已知 \\(A\\left ( { -6,\\ 3 } \\right ),\\ B\\left ( { 4,\\ -7 } \\right )\\) 為坐標平面上兩點，P點在直線AB上，且\n\\({\\overline{ AP }} \\,\\ :\\ \\, {\\overline{ PB }} =3\\,\\ :\\ \\,2\\)，求P點的坐標（兩解）。",
    "q11": "已知△ABC的二個頂點坐標為 \\(A\\left ( { -2,\\ 2 } \\right ),\\ B\\left ( { 5,\\ 3 } \\right )\\)，重心G的坐標為 \\(\\left ( { 2,\\ 1 } \\right )\\)，\n求頂點C的坐標。",
    "q12": "右圖為正六邊形ABCDEF。\n(1)\t已知 \\(\\overrightarrow{AD}=x\\overrightarrow{AB}\\ +y\\overrightarrow{AF}\\)，求 \\(x,\\ y\\) 的值。\n(2)\t已知 \\(\\overrightarrow{AC}=r\\overrightarrow{AB}\\ +s\\overrightarrow{AF}\\)，求 \\(r,\\ s\\) 的值。",
    "q13": "如右圖，在梯形ABCD中，\\(A\\left ( { 4,\\ 5 } \\right ),\\ B\\left ( { 1,\\ 1 } \\right ),\\ C\\left ( { -1,\\ 4 } \\right ),\\ {\\overline{ AB }} \\parallel {\\overline{ CD }} ,\\ {\\overline{ CD }} =2\\)。\n(1)\t已知 \\(\\overrightarrow{AB}=r\\overrightarrow{CD}\\)，求r的值。\n(2)\t求D點的坐標。",
    "q14": "在△ABC中，\\(D,\\ E\\) 分別是 \\({\\overline{ AB }} ,\\ {\\overline{ AC }}\\) 上的點，且滿足△ADE面積：△ABC面積 \\(=\\)3：7及 \\(\\overrightarrow{AB}=2\\overrightarrow{AD}\\)。\n(1)\t求線段比 \\({\\overline{ AE }} \\,\\ :\\ \\, {\\overline{ EC }}\\)。\n(2)\t已知 \\(\\overrightarrow{DE}=a\\overrightarrow{DB}\\ +b\\overrightarrow{EC}\\)，求 \\(a,\\ b\\) 的值。",
    "q15": "如右圖，設 \\(\\overrightarrow{AP}=\\frac { 1 } { 5 }\\overrightarrow{AB}\\ +\\frac { 2 } { 5 }\\overrightarrow{AC}\\)，且直線AP交 \\({\\overline{ BC }}\\) 於D點。\n(1)\t已知 \\(\\overrightarrow{AD}=r\\overrightarrow{AP}\\)，求r的值。\n(2)\t求 \\({\\overline{ BD }} \\,\\ :\\ \\, {\\overline{ CD }}\\)。\n(3)\t求△ABP面積：△ABC面積。",
    "q16": "已知 \\(A\\left ( { -6,\\ -2 } \\right ),\\ B\\left ( { 2,\\ -1 } \\right ),\\ C\\left ( { 1,\\ 2 } \\right )\\) 為坐標平面上三點。若有第四點和此三點形成一菱形，則第四點的坐標為何？",
}

KEYBOARD = ["fraction", "nth_root", "parentheses", "coordinate", "relation", "interval", "set", "choice"]


def ft(value):
    return domain.fraction_text(value)


def tex(value):
    return domain.tex_fraction(value)


def tex_pair(u):
    return rf"\left ( {{ {tex(u[0])},\ {tex(u[1])} }} \right )"


def text_pair(u):
    return [ft(u[0]), ft(u[1])]


def _part(key, label, answer, checker, example, **extra):
    part = {
        "key": key,
        "label": label,
        "checker": checker,
        "answer_format_example": example,
        "input_type": extra.pop("input_type", "math"),
        "scored": extra.pop("scored", True),
    }
    part.update(extra)
    return part, answer


def num(key, label, answer, **extra):
    return _part(key, label, ft(answer) if not isinstance(answer, str) else answer, "scalar", "例如：填入整數、分數或根式", **extra)


def vec(key, label, answer, **extra):
    value = answer if isinstance(answer, list) else text_pair(answer)
    return _part(key, label, value, "vector", "例如：(整數, 整數)，依序填兩個分量", input_type="coordinate_pair", **extra)


def coord(key, label, answer, **extra):
    value = answer if isinstance(answer, list) else text_pair(answer)
    return _part(key, label, value, "coordinate", "例如：(橫坐標, 縱坐標)", input_type="coordinate_pair", **extra)


def expr(key, label, answer, **extra):
    return _part(key, label, answer, "linear_expression", "例如：用 a 與 b 的線性組合表示", symbols=["a", "b"], **extra)


def ratio(key, label, answer, **extra):
    return _part(key, label, answer, "ratio", "例如：前項:後項", input_type="ratio", **extra)


def interval(key, label, answer, variable):
    return _part(key, label, answer, "interval", "例如：用閉區間或不等式表示範圍", input_type="interval", variable=variable)


def tf(answer):
    return _part("choice", "判斷", answer, "true_false", "選擇 ○ 或 ╳",
                 input_type="true_false", choices=[{"label": "○", "text": "○"}, {"label": "×", "text": "╳"}])


def yes_no(key, label, answer):
    return _part(key, label, answer, "yes_no", "選擇 是 或 否", input_type="single_choice",
                 choices=[{"label": "是", "text": "是"}, {"label": "否", "text": "否"}])


def manual(key, label, kind):
    return _part(key, label, "", kind, "請在作答區寫出過程或作圖", input_type="handwriting", scored=False, graded=False)


def _pick(table, seed):
    return table[(seed - 1) % len(table)]


def _P(x, y):
    return domain.point(x, y)


def _content(key, seed):
    original = seed == 0
    if key == "ex1":
        part = _part("choice", "選出所有相等的向量", ["2", "4"], "multi_choice", "選擇選項編號",
                     input_type="multi_choice",
                     choices=[
                         {"label": "1", "text": r"\(\overrightarrow{PR}\)"},
                         {"label": "2", "text": r"\(\overrightarrow{AR}\)"},
                         {"label": "3", "text": r"\(\overrightarrow{RA}\)"},
                         {"label": "4", "text": r"\(\overrightarrow{RC}\)"},
                         {"label": "5", "text": r"\(\overrightarrow{QR}\)"},
                     ])
        return ORIGINAL[key], [part], ["下一步：先比較各向量與 PQ 的長度，再比較箭頭方向。"], [
            r"由中點連線，\(\overrightarrow{PQ}=\overrightarrow{AR}=\overrightarrow{RC}\)，故選(2)(4)。\(\overrightarrow{RA}\) 與它方向相反。"
        ], {}
    if key == "pr1":
        return ORIGINAL[key], [num("count", "不相等的向量個數", 4)], [
            "下一步：先把正方形四邊的兩個方向分別看成有向線段，再比較哪些方向相同且長度相同。"
        ], ["四邊的兩個方向共有四種彼此不同的位移向量，答案為 4。"], {}
    if key == "pr2":
        return ORIGINAL[key], [
            vec("oa", r"\(\overrightarrow{OA}\)", ["4", "0"]),
            vec("ob", r"\(\overrightarrow{OB}\)", ["-2", "2sqrt(3)"]),
        ], ["下一步：先由 A 在正 x 軸上寫出 OA，再依圖中 B 位於第二象限分解 OB 的兩個分量。"], [
            r"\(\overrightarrow{OA}=(4,0)\)，\(\overrightarrow{OB}=(-4\cos 60^\circ,\ 4\sin 60^\circ)=(-2,\ 2\sqrt3)\)。"
        ], {}
    if key == "ex2":
        table = [((1, 1), (3, 2), (4, 5)), ((0, -1), (2, 1), (5, 0)), ((-2, 3), (1, 4), (2, 0)), ((3, -2), (0, 1), (-1, 4))]
        a, b, c = (_P(*item) for item in (_pick(table, seed) if not original else table[0]))
        ab, bc = domain.displacement(a, b), domain.displacement(b, c)
        d = domain.parallelogram_fourth_vertex(a, b, c)
        stem = ORIGINAL[key] if original else (
            rf"已知坐標平面上的三點 \(A{tex_pair(a)},\ B{tex_pair(b)}\) 與 \(C{tex_pair(c)}\)，且ABCD為平行四邊形。"
            "\n(1)求向量 \\(\\overrightarrow{AB}\\) 與 \\(\\overrightarrow{BC}\\)。 (2) 求D點的坐標。"
        )
        return stem, [
            vec("ab", r"(1) \(\overrightarrow{AB}\)", ab),
            vec("bc", r"(1) \(\overrightarrow{BC}\)", bc),
            coord("d", "(2) D點的坐標", d),
        ], ["下一步：先用終點坐標減去起點坐標，求由 A 指向 B 的位移。"], [
            rf"\(\overrightarrow{{AB}}={tex_pair(ab)}\)，\(\overrightarrow{{BC}}={tex_pair(bc)}\)。",
            rf"由 \(\overrightarrow{{AD}}=\overrightarrow{{BC}}\)，D={tex_pair(d)}。",
        ], {}
    if key == "pr3":
        table = [((3, 4), (-1, 7), (-2, 3)), ((1, -2), (4, 2), (0, 5)), ((-3, 1), (1, 4), (2, -1)), ((2, 2), (-2, -1), (5, 3))]
        a, b, c = (_P(*item) for item in (_pick(table, seed) if not original else table[0]))
        ab = domain.displacement(a, b)
        d = domain.translate_point(c, ab)
        stem = ORIGINAL[key] if original else (
            rf"已知坐標平面上的三點 \(A{tex_pair(a)},\ B{tex_pair(b)}\) 與 \(C{tex_pair(c)}\)，且 \(\overrightarrow{{CD}}=\overrightarrow{{AB}}\)。"
            "\n(1)求向量 \\(\\overrightarrow{AB}\\) 及 \\(\\left | { \\overrightarrow{AB} } \\right |\\)。\n(2)求D點的坐標。"
        )
        return stem, [
            vec("ab", r"(1) \(\overrightarrow{AB}\)", ab),
            num("norm", r"(1) \(\left|\overrightarrow{AB}\right|\)", domain.norm_text(ab)),
            coord("d", "(2) D點的坐標", d),
        ], ["下一步：先用 B 的坐標減去 A 的坐標，得到由 A 指向 B 的向量。"], [
            rf"\(\overrightarrow{{AB}}={tex_pair(ab)}\)，長度為 {domain.norm_text(ab)}。",
            rf"由 \(\overrightarrow{{CD}}=\overrightarrow{{AB}}\)，D={tex_pair(d)}。",
        ], {}
    if key == "pr4":
        return ORIGINAL[key], [
            manual("sum_ab", r"以 A 為始點畫出 \(\vec a+\vec b\)", "manual_drawing"),
            manual("sum_ac", r"以 A 為始點畫出 \(\vec a+\vec c\)", "manual_drawing"),
        ], ["下一步：先在斜向格線上辨認由 A 出發的 a，以及 b、c 各自沿格線的方向與格數。"], [
            "以向右的列方向單位 u 與右上的欄方向單位 v 表示，a=3u，b=2v，c=−u−v。",
            "所求為 a+b=3u+2v，a+c=2u−v，皆由 A 點畫出。",
        ], {"reference_drawing": {"a": "3u", "b": "2v", "c": "-u-v", "targets": ["3u+2v", "2u-v"]}}
    if key == "ex3":
        table = [((2, -1), (1, 5)), ((3, 4), (1, -2)), ((-2, 3), (4, 1)), ((5, -1), (-1, -3))]
        a, b = (_P(*item) for item in (_pick(table, seed) if not original else table[0]))
        s, d = domain.add(a, b), domain.sub(a, b)
        stem = ORIGINAL[key] if original else (
            rf"已知向量 \(\vec{{a}}={tex_pair(a)},\ \vec{{b}}={tex_pair(b)}\)。"
            "\n(1)求向量 \\(\\vec{a}+\\vec{b}\\) 及其長度。 (2)求向量 \\(\\vec{a}-\\vec{b}\\) 及其長度。"
        )
        return stem, [
            vec("sum", r"(1) \(\vec a+\vec b\)", s),
            num("sum_norm", r"(1) \(\left|\vec a+\vec b\right|\)", domain.norm_text(s)),
            vec("difference", r"(2) \(\vec a-\vec b\)", d),
            num("difference_norm", r"(2) \(\left|\vec a-\vec b\right|\)", domain.norm_text(d)),
        ], ["下一步：先把兩個向量的對應分量分別相加。"], [
            rf"\(\vec a+\vec b={tex_pair(s)}\)，長度 {domain.norm_text(s)}。",
            rf"\(\vec a-\vec b={tex_pair(d)}\)，長度 {domain.norm_text(d)}。",
        ], {}
    if key == "pr5":
        table = [((5, -4), (-3, 2)), ((1, 6), (-2, 2)), ((-4, 1), (2, -2)), ((3, -5), (-1, 1))]
        a, b = (_P(*item) for item in (_pick(table, seed) if not original else table[0]))
        d = domain.sub(a, b)
        stem = ORIGINAL[key] if original else rf"已知 \(\vec{{a}}={tex_pair(a)},\ \vec{{b}}={tex_pair(b)}\)，求 \(\vec{{a}}-\vec{{b}}\) 及 \(\left | {{ \vec{{a}}-\vec{{b}} }} \right |\)。"
        return stem, [
            vec("difference", r"\(\vec a-\vec b\)", d),
            num("norm", r"\(\left|\vec a-\vec b\right|\)", domain.norm_text(d)),
        ], ["下一步：先把 a 的分量減去 b 的對應分量。"], [rf"\(\vec a-\vec b={tex_pair(d)}\)，長度 {domain.norm_text(d)}。"], {}
    if key == "ex4":
        table = [((3, 4), (7, 1)), ((6, 8), (1, 4)), ((-3, 4), (1, 1)), ((5, 12), (0, 5))]
        ab, ac = (_P(*item) for item in (_pick(table, seed) if not original else table[0]))
        bc = domain.sub(ac, ab)
        perimeter = domain.perimeter_text(ab, ac)
        stem = ORIGINAL[key] if original else rf"在△ABC中，已知 \(\overrightarrow{{AB}}={tex_pair(ab)},\ \overrightarrow{{AC}}={tex_pair(ac)}\)，求 \(\overrightarrow{{BC}}\) 及△ABC的周長。"
        return stem, [
            vec("bc", r"\(\overrightarrow{BC}\)", bc),
            num("perimeter", "△ABC 的周長", perimeter),
        ], ["下一步：先用 AC 減去 AB，寫出由 B 指向 C 的向量。"], [
            rf"\(\overrightarrow{{BC}}=\overrightarrow{{AC}}-\overrightarrow{{AB}}={tex_pair(bc)}\)。",
            rf"周長為三邊長之和：{perimeter}。",
        ], {}
    if key == "pr6":
        da, db = _P(2, 3), _P(-1, 2)
        ab, dc, ac = domain.midpoint_chain(da, db)
        return ORIGINAL[key], [
            vec("ab", r"(1) \(\overrightarrow{AB}\)", ab),
            vec("dc", r"(2) \(\overrightarrow{DC}\)", dc),
            vec("ac", r"(3) \(\overrightarrow{AC}\)", ac),
        ], ["下一步：先利用 AB = DB − DA，依箭頭方向寫出由 A 指向 B 的向量。"], [
            rf"\(\overrightarrow{{AB}}={tex_pair(ab)}\)，\(\overrightarrow{{DC}}={tex_pair(dc)}\)，\(\overrightarrow{{AC}}={tex_pair(ac)}\)。"
        ], {}
    if key == "pr7":
        return ORIGINAL[key], [num("x", "x", Fraction(3, 2)), num("y", "y", Fraction(-1, 3))], [
            "下一步：先依圖上 A、P、Q、R、B 的順序，數出 AR 與 PR 各占幾段，並比較 BP 的方向。"
        ], [r"\(x=\frac32\)，\(y=-\frac13\)。BP 由 B 指向 P，與 AP 方向相反。"], {}
    if key == "ex5":
        table = [((2, -3), (2, 3), (-1, -3)), ((1, 2), (2, -1), (3, 1)), ((-2, 1), (1, 3), (2, -2)), ((3, -1), (-1, 2), (1, 1))]
        a, b, c = (_P(*item) for item in (_pick(table, seed) if not original else table[0]))
        first = domain.add(a, domain.scale(3, b))
        second = domain.sub(domain.sub(domain.scale(2, a), b), domain.scale(2, c))
        stem = ORIGINAL[key] if original else (
            rf"已知向量 \(\vec{{a}}={tex_pair(a)},\ \vec{{b}}={tex_pair(b)},\ \vec{{c}}={tex_pair(c)}\)。"
            "\n(1)求向量 \\(\\vec{a}+3\\vec{b}\\) 及其長度。 (2)求向量 \\(2\\vec{a}-\\vec{b}-2\\vec{c}\\) 及其長度。"
        )
        return stem, [
            vec("first", r"(1) \(\vec a+3\vec b\)", first),
            num("first_norm", "(1) 長度", domain.norm_text(first)),
            vec("second", r"(2) \(2\vec a-\vec b-2\vec c\)", second),
            num("second_norm", "(2) 長度", domain.norm_text(second)),
        ], ["下一步：先把 3b 的兩個分量算出來，再與 a 的對應分量相加。"], [
            rf"\(\vec a+3\vec b={tex_pair(first)}\)，長度 {domain.norm_text(first)}。",
            rf"\(2\vec a-\vec b-2\vec c={tex_pair(second)}\)，長度 {domain.norm_text(second)}。",
        ], {}
    if key == "pr8":
        table = [((-1, 1), (2, -1)), ((2, 3), (1, -1)), ((-3, 2), (1, 4)), ((4, -1), (2, 3))]
        a, b = (_P(*item) for item in (_pick(table, seed) if not original else table[0]))
        value = domain.sub(domain.scale(2, a), b)
        stem = ORIGINAL[key] if original else rf"已知 \(\vec{{a}}={tex_pair(a)},\ \vec{{b}}={tex_pair(b)}\)，求 \(2\vec{{a}}-\vec{{b}}\) 及 \(\left | {{ 2\vec{{a}}-\vec{{b}} }} \right |\)。"
        return stem, [vec("value", r"\(2\vec a-\vec b\)", value), num("norm", "長度", domain.norm_text(value))], [
            "下一步：先將 a 的兩個分量同乘 2。"
        ], [rf"\(2\vec a-\vec b={tex_pair(value)}\)，長度 {domain.norm_text(value)}。"], {}
    if key == "ex6":
        return ORIGINAL[key], [
            expr("op", r"(1) \(\overrightarrow{OP}\)", "3a+4b"),
            expr("oq", r"(2) \(\overrightarrow{OQ}\)", "-2a+3b"),
            expr("combination", r"(3) \(\overrightarrow{OP}-2\overrightarrow{OQ}\)", "7a-2b"),
        ], ["下一步：先在未加輔助線的圍籬圖上，沿 a=OA 與 b=OB 的方向數出從 O 到 P 的格數。"], [
            r"\(\overrightarrow{OP}=3\vec a+4\vec b\)，\(\overrightarrow{OQ}=-2\vec a+3\vec b\)。",
            r"\(\overrightarrow{OP}-2\overrightarrow{OQ}=7\vec a-2\vec b\)。",
        ], {}
    if key == "pr9":
        return ORIGINAL[key], [expr("pq", r"\(\overrightarrow{PQ}\)", "-5a-b")], [
            "下一步：先在原圍籬圖上，分別用 a=OA 與 b=OB 表示 OP 與 OQ，再寫出 PQ = OQ − OP。"
        ], [r"\(\overrightarrow{PQ}=\overrightarrow{OQ}-\overrightarrow{OP}=(-2\vec a+3\vec b)-(3\vec a+4\vec b)=-5\vec a-\vec b\)。"], {
            "inherited_figure_from": "ex6",
            "inherited_figure_note": "使用例題6原始未加輔助線的圍籬圖",
        }
    if key == "ex7":
        return ORIGINAL[key], [manual("proof", "證明", "manual_proof")], [
            "下一步：先把 DE 寫成 DA + AE，再用 D、E 為中點改寫 DA 與 AE。"
        ], [r"\(\overrightarrow{DE}=\overrightarrow{DA}+\overrightarrow{AE}=\frac12(\overrightarrow{BA}+\overrightarrow{AC})=\frac12\overrightarrow{BC}\)。因此 DE 平行 BC，且長度為 BC 的一半。"], {
            "reference_proof": True,
        }
    if key == "pr10":
        table = [(1, 2), (1, 3), (2, 3), (1, 4), (3, 2)]
        m, n = (1, 2) if original else _pick(table, seed)
        r = Fraction(m, m + n)
        stem = ORIGINAL[key] if original else (
            rf"在△ABC中，\(D,\ E\) 分別在 \({{\overline{{ AB }}}}\) 與 \({{\overline{{ AC }}}}\) 上，且 "
            rf"\({{\overline{{ AD }}}} \,:\, {{\overline{{ DB }}}} = {{\overline{{ AE }}}} \,:\, {{\overline{{ EC }}}} ={m}\,:\,{n}\)。"
            "\n已知 \\(\\overrightarrow{DE}=r\\overrightarrow{BC}\\)，求實數r的值。"
        )
        return stem, [num("r", "r", r)], ["下一步：先把 AD 占 AB 的比例寫成分數，並對 AE 使用相同比例。"], [
            rf"AD:AB = {m}:{m + n}，所以 \(\overrightarrow{{DE}}=\frac{{{m}}}{{{m + n}}}\overrightarrow{{BC}}\)，r={ft(r)}。"
        ], {}
    if key == "ex8":
        table = [((1, 2), (2, 3), (3, 4)), ((2, 1), (1, 3), (1, -1)), ((1, -1), (2, 1), (3, 3)), ((3, 1), (1, 2), (1, 3))]
        a, b, c = (_P(*item) for item in (_pick(table, seed) if not original else table[0]))
        t, result = domain.parallel_parameter(a, b, c)
        stem = ORIGINAL[key] if original else (
            rf"已知 \(\vec{{a}}={tex_pair(a)},\ \vec{{b}}={tex_pair(b)},\ \vec{{c}}={tex_pair(c)}\)，"
            r"且實數t滿足 \(\left ( { \vec{a}+t\vec{b} } \right )\parallel \vec{c}\)，求t的值。"
        )
        direction = "方向相反" if not domain.same_direction(result, c) else "方向相同"
        return stem, [num("t", "t", t)], ["下一步：先寫出 a+tb 的兩個分量，再用平行時對應分量成比例的條件列式。"], [
            rf"t={ft(t)}，此時 \(\vec a+t\vec b={tex_pair(result)}\)，與 \(\vec c\) 平行，{direction}。平行不要求同向。"
        ], {"resulting_vector": text_pair(result), "orientation": direction}
    if key == "pr11":
        table = [((1, 1), (2, -4), -9), ((0, 0), (2, 3), 6), ((-1, 2), (1, 0), -4), ((2, -1), (4, 2), 5)]
        a, b, cy = (_P(*item) if isinstance(item, tuple) else item for item in (_pick(table, seed) if not original else table[0]))
        ab = domain.displacement(a, b)
        # (x - ax) / ab_x = (cy - ay) / ab_y
        if ab[1] == 0:
            raise ValueError("collinear variant needs vertical change")
        x = a[0] + ab[0] * Fraction(cy - a[1], ab[1])
        c = _P(x, cy)
        parallel = domain.parallel(ab, domain.displacement(a, c))
        stem = ORIGINAL[key] if original else (
            rf"設坐標平面上 \(A{tex_pair(a)},\ B{tex_pair(b)},\ C\left ( {{ x,\ {tex(cy)} }} \right )\) 三點共線。"
            "\n(1)問：向量 \\(\\overrightarrow{AB}\\) 與 \\(\\overrightarrow{AC}\\) 是否平行？\n(2)求實數x的值。"
        )
        return stem, [yes_no("parallel", "(1) 是否平行", "是" if parallel else "否"), num("x", "(2) x", x)], [
            "下一步：先判斷三點共線時，由 A 出發到 B 與到 C 的兩個向量有什麼方向關係。"
        ], [f"三點共線，所以 AB 與 AC 平行，回答{'是' if parallel else '否'}。x={ft(x)}。"], {}
    if key == "ex9":
        return ORIGINAL[key], [
            num("x", "(1) x", Fraction(3, 4)), num("y", "(1) y", Fraction(3, 4)),
            num("r", "(2) r", Fraction(1, 4)), num("s", "(2) s", Fraction(-1, 4)),
        ], ["下一步：先由 AE = 3 EC 求出 AE 占對角線 AC 的比例。"], [
            r"\((x,y)=(\frac34,\frac34)\)，\((r,s)=(\frac14,-\frac14)\)。"
        ], {}
    if key == "pr12":
        return ORIGINAL[key], [
            num("x", "(1) x", Fraction(2, 3)), num("y", "(1) y", Fraction(2, 3)),
            num("r", "(2) r", Fraction(1, 3)), num("s", "(2) s", Fraction(-2, 3)),
        ], ["下一步：先把 AC 寫成 AB + AD，再乘上 AE 占 AC 的比例。"], [
            r"\((x,y)=(\frac23,\frac23)\)，\(\overrightarrow{EB}=\frac13\overrightarrow{AB}-\frac23\overrightarrow{AD}\)。"
        ], {}
    if key in {"ex10", "pr13", "q7"}:
        tables = {
            "ex10": [((1, 2), (2, 1), (4, 5)), ((2, 1), (1, 3), (5, 5)), ((1, -1), (2, 1), (1, 5)), ((3, 1), (-1, 2), (1, 5))],
            "pr13": [((2, 1), (-1, 2), (7, -4)), ((1, 2), (3, -1), (5, 3)), ((2, -1), (1, 1), (1, 4)), ((-1, 3), (2, 1), (4, 2))],
            "q7": [((1, 1), (-1, 3), (-1, 7)), ((2, 1), (1, -1), (5, 1)), ((1, -2), (3, 1), (5, -3)), ((-2, 1), (1, 2), (0, 5))],
        }
        a, b, c = (_P(*item) for item in (tables[key][0] if original else _pick(tables[key], seed)))
        x, y = domain.linear_combination_coefficients(a, b, c)
        if key == "ex10":
            stem = ORIGINAL[key] if original else rf"將向量 \(\vec{{c}}={tex_pair(c)}\) 表成向量 \(\vec{{a}}={tex_pair(a)}\) 與 \(\vec{{b}}={tex_pair(b)}\) 的線性組合。"
            expression = f"{ft(x)}a" + ("+" if y >= 0 else "") + f"{ft(y)}b"
            parts = [expr("combination", r"以 \(\vec a,\vec b\) 表示 \(\vec c\)", expression)]
        else:
            stem = ORIGINAL[key] if original else (
                rf"已知向量 \(\vec{{a}}={tex_pair(a)},\ \vec{{b}}={tex_pair(b)},\ \vec{{c}}={tex_pair(c)}\)，"
                r"求滿足 \(\vec{c}=x\vec{a}+y\vec{b}\) 的 \(x,\ y\) 之值。"
            )
            parts = [num("x", "x", x), num("y", "y", y)]
        return stem, parts, ["下一步：先確認 a 與 b 不平行，再設 c = x a + y b，依兩個分量列出聯立方程式。"], [
            rf"基底不平行，係數唯一：x={ft(x)}，y={ft(y)}，即 \(\vec c={ft(x)}\vec a+({ft(y)})\vec b\)。"
        ], {"basis_independent": domain.independent(a, b)}
    if key == "ex11":
        return ORIGINAL[key], [
            manual("point", "(1) x=1, y=1", "manual_drawing"),
            manual("segment", "(2) x=1, 0≤y≤1", "manual_drawing"),
            manual("region", "(3) 0≤x≤1, 0≤y≤1", "manual_drawing"),
        ], ["下一步：先在空白方格上標出 O、A(3, 0)、B(1, 2)，再看 x=1、y=1 對應的位置。"], [
            "點 (4, 2)。",
            "線段，端點為 (3, 0) 與 (4, 2)。",
            "封閉平行四邊形，頂點為 (0, 0)、(3, 0)、(4, 2)、(1, 2)，含邊界。",
        ], {"reference_drawing": {
            "point": [[4, 2]],
            "segment": [[3, 0], [4, 2]],
            "parallelogram": [[0, 0], [3, 0], [4, 2], [1, 2]],
        }}
    if key == "pr14":
        return ORIGINAL[key], [
            manual("draw1", "(1) 標出區域（作圖不自動評分）", "manual_drawing"),
            num("area1", "(1) 面積", 12),
            manual("draw2", "(2) 標出區域（作圖不自動評分）", "manual_drawing"),
            num("area2", "(2) 面積", 24),
        ], ["下一步：先在給定的兩個方格面板上標出 O、A、B，再依 x 與 y 的範圍決定區域的邊界。"], [
            "第一個區域的頂點為 (−3, 0)、(3, 0)、(4, 2)、(−2, 2)，面積 12。",
            "第二個區域的頂點為 (−4, −2)、(2, −2)、(4, 2)、(−2, 2)，面積 24。",
            "作圖部分不自動評分；只評分面積 12 與 24。",
        ], {
            "reference_drawing": {
                "first_corners": [[-3, 0], [3, 0], [4, 2], [-2, 2]],
                "second_corners": [[-4, -2], [2, -2], [4, 2], [-2, 2]],
            },
            "manual_parts_not_scored": ["draw1", "draw2"],
        }
    if key == "ex12":
        return ORIGINAL[key], [
            num("x", "(1) x", Fraction(2, 3)), num("y", "(1) y", Fraction(1, 3)),
            num("r", "(2) r", Fraction(2, 3)), num("s", "(2) s", Fraction(-1, 6)),
        ], ["下一步：先由 BP = 2 AP 寫出 AP:PB，再使用內分點公式。"], [
            r"\((x,y)=(\frac23,\frac13)\)，\((r,s)=(\frac23,-\frac16)\)。"
        ], {}
    if key == "pr15":
        return ORIGINAL[key], [num("x", "x", Fraction(1, 3)), num("y", "y", Fraction(1, 3))], [
            "下一步：先依本題圖形確認 C 在 OA 上距離 O 三分之一，以及 P 在 AB 上距離 A 三分之一。"
        ], [r"C 由 O 向 A 取三分之一，P 由 A 向 B 取三分之一，\(\overrightarrow{CP}=\frac13\overrightarrow{OA}+\frac13\overrightarrow{OB}\)。"], {}
    if key == "ex13":
        return ORIGINAL[key], [num("x", "x", Fraction(-3, 2)), num("y", "y", Fraction(5, 2))], [
            "下一步：先依圖確認點的順序為 A、B、P，並用 AP 與 BP 求出 AB。"
        ], [r"順序 A–B–P，\(\overrightarrow{OP}=-\frac32\overrightarrow{OA}+\frac52\overrightarrow{OB}\)。"], {"point_order": "A-B-P"}
    if key == "pr16":
        return ORIGINAL[key], [num("x", "x", Fraction(5, 2)), num("y", "y", Fraction(-3, 2))], [
            "下一步：先依圖確認點的順序為 P、A、B，再判斷 A 在線段 PB 上的位置。"
        ], [r"順序 P–A–B，\(\overrightarrow{OP}=\frac52\overrightarrow{OA}-\frac32\overrightarrow{OB}\)。"], {"point_order": "P-A-B"}
    if key == "ex14":
        table = [((2, 5), (-3, 0), 2, 3), ((1, 2), (5, 6), 1, 3), ((-2, 1), (4, 4), 2, 1), ((0, -3), (6, 3), 1, 2)]
        ax, ay, bx, by, m, n = (*table[0][0], *table[0][1], table[0][2], table[0][3]) if original else (
            *_pick(table, seed)[0], *_pick(table, seed)[1], _pick(table, seed)[2], _pick(table, seed)[3]
        )
        a, b = _P(ax, ay), _P(bx, by)
        inside = domain.internal_division(a, b, m, n)
        outside = domain.external_division(a, b, m, n)
        stem = ORIGINAL[key] if original else (
            rf"設 \(A{tex_pair(a)},\ B{tex_pair(b)}\) 為坐標平面上的兩點，P為直線AB上一點，且 "
            rf"\({{\overline{{ AP }}}} \,:\, {{\overline{{ PB }}}} ={m}\,:\,{n}\)。"
            "\n(1)當P在線段AB上時，求P點坐標。\n(2)當P不在線段AB上時，求P點坐標。"
        )
        return stem, [coord("inside", "(1) P 在線段 AB 上", inside), coord("outside", "(2) P 不在線段 AB 上", outside)], [
            "下一步：先分別處理 P 在線段 AB 上的內分，以及 P 在線段外的外分。"
        ], [rf"內分點 {tex_pair(inside)}，外分點 {tex_pair(outside)}。"], {}
    if key == "pr17":
        table = [((2, -1), (-1, 5), 1, 2), ((0, 0), (6, 3), 1, 2), ((-3, 2), (3, -1), 2, 1), ((1, 4), (5, 0), 3, 1)]
        item = table[0] if original else _pick(table, seed)
        a, b, m, n = _P(*item[0]), _P(*item[1]), item[2], item[3]
        p = domain.internal_division(a, b, m, n)
        stem = ORIGINAL[key] if original else (
            rf"已知 \(A{tex_pair(a)},\ B{tex_pair(b)}\) 為坐標平面上的兩點，P點在線段AB上，且 "
            rf"\({{\overline{{ AP }}}} \,:\, {{\overline{{ PB }}}} ={m}\,:\,{n}\)，求P點的坐標。"
        )
        return stem, [coord("p", "P點的坐標", p)], ["下一步：P 在線段 AB 上，先依 AP:PB 使用內分點公式。"], [rf"P={tex_pair(p)}。"], {}
    if key == "ex15":
        return ORIGINAL[key], [
            num("x", "(1) x", Fraction(1, 3)),
            num("y", "(1) y", Fraction(1, 3)),
            manual("proof", "(2) 導出重心向量公式（證明不自動評分）", "manual_proof"),
        ], ["下一步：先設 BC 的中點為 D，寫出 AD 與 AB、AC 的關係，再使用重心在中線上的比例。"], [
            r"\(\overrightarrow{AG}=\frac13\overrightarrow{AB}+\frac13\overrightarrow{AC}\)，所以 x=1/3，y=1/3。",
            r"\(\overrightarrow{OG}=\overrightarrow{OA}+\overrightarrow{AG}=\frac13\overrightarrow{OA}+\frac13\overrightarrow{OB}+\frac13\overrightarrow{OC}\)。",
            "第(2)小題的推導不自動評分；只評分第(1)小題的係數。",
        ], {"manual_parts_not_scored": ["proof"]}
    if key == "pr18":
        return ORIGINAL[key], [manual("proof", "證明", "manual_proof")], [
            "下一步：先寫出重心的向量公式 OG = (OA + OB + OC)/3，再把 GA、GB、GC 改寫成位置向量的差。"
        ], [r"由 \(\overrightarrow{OG}=\frac13(\overrightarrow{OA}+\overrightarrow{OB}+\overrightarrow{OC})\)，得 \(\overrightarrow{GA}+\overrightarrow{GB}+\overrightarrow{GC}=\overrightarrow{0}\)。"], {}
    if key == "pr19":
        table = [((3, 2), (-2, 1), (5, 6)), ((1, 1), (4, 2), (1, 6)), ((-1, 0), (2, 5), (5, 1)), ((0, 3), (3, -3), (6, 6))]
        a, b, c = (_P(*item) for item in (table[0] if original else _pick(table, seed)))
        g = domain.centroid(a, b, c)
        stem = ORIGINAL[key] if original else rf"已知 \(A{tex_pair(a)},\ B{tex_pair(b)}\)、\(C{tex_pair(c)}\) 為坐標平面上的三點，求△ABC的重心坐標。"
        return stem, [coord("g", "重心坐標", g)], ["下一步：先把三個頂點的橫坐標相加，再除以 3。"], [rf"重心為 {tex_pair(g)}。"], {}
    if key.startswith("tf"):
        return _true_false(key, seed)
    if key == "q1":
        table = [((1, 2), (-3, 4)), ((2, -1), (4, 3)), ((-2, 5), (6, -8)), ((0, 1), (-5, 12))]
        a, ab = (_P(*item) for item in (table[0] if original else _pick(table, seed)))
        b = domain.translate_point(a, ab)
        stem = ORIGINAL[key] if original else rf"已知A點的坐標為 \({tex_pair(a)}\)，且 \(\overrightarrow{{AB}}={tex_pair(ab)}\)，求B點的坐標及 \(\left | {{ \overrightarrow{{AB}} }} \right |\)。"
        return stem, [coord("b", "B點的坐標", b), num("norm", r"\(\left|\overrightarrow{AB}\right|\)", domain.norm_text(ab))], [
            "下一步：B 是由 A 沿 AB 移動得到，先把 A 的坐標加上 AB 的分量。"
        ], [rf"B={tex_pair(b)}，長度為 {domain.norm_text(ab)}。"], {}
    if key == "q2":
        variants = [
            ((1, 1), (3, 5), (7, 3), (5, -1)),
            ((2, 0), (5, 3), (8, 1), (5, -2)),
            ((-2, 4), (1, 1), (6, 3), (3, 6)),
            ((0, -3), (-1, 2), (4, 5), (5, 0)),
        ]
        a, b, c, d = (_P(*item) for item in (variants[0] if original else _pick(variants, seed)))
        # Unknowns: A x = a, B y = b.
        if domain.add(a, c) != domain.add(b, d):
            raise ValueError("variant is not a parallelogram")
        stem = ORIGINAL[key] if original else (
            rf"已知平行四邊形ABCD的四個頂點為 \(A\left ( {{ a,\ {tex(a[1])} }} \right ),\ B\left ( {{ {tex(b[0])},\ b }} \right ),\ "
            rf"C{tex_pair(c)}\) 與 \(D{tex_pair(d)}\)，求實數 \(a,\ b\) 的值。"
        )
        return stem, [num("a", "a", a[0]), num("b", "b", b[1])], [
            "下一步：平行四邊形 ABCD 的對角線互相平分，先寫出 A + C = B + D 的坐標關係。"
        ], [rf"a={ft(a[0])}，b={ft(b[1])}。"], {}
    if key == "q3":
        table = [((-2, 1), (1, 2), -2), ((1, 3), (2, -1), 2), ((3, -2), (-1, 1), -1), ((-1, -4), (2, 2), 3)]
        item = table[0] if original else _pick(table, seed)
        a, b, k = _P(*item[0]), _P(*item[1]), item[2]
        value = domain.add(a, domain.scale(k, b))
        sign = "+" if k > 0 else "-"
        magnitude = abs(k)
        coefficient = "" if magnitude == 1 else str(magnitude)
        expression = rf"\vec{{a}}{sign}{coefficient}\vec{{b}}"
        stem = ORIGINAL[key] if original else rf"已知 \(\vec{{a}}={tex_pair(a)},\ \vec{{b}}={tex_pair(b)}\)，求 \({expression}\) 及 \(\left | {{ {expression} }} \right |\)。"
        return stem, [vec("value", "所求向量", value), num("norm", "長度", domain.norm_text(value))], [
            "下一步：先將 b 乘上題目中的係數，再與 a 的對應分量合併。"
        ], [rf"所求向量為 {tex_pair(value)}，長度 {domain.norm_text(value)}。"], {}
    if key == "q4":
        return ORIGINAL[key], [
            expr("op", r"(1) \(\overrightarrow{OP}\)", "2a+b"),
            expr("oq", r"(2) \(\overrightarrow{OQ}\)", "a+2b"),
            expr("combination", r"(3) \(2\overrightarrow{OP}-3\overrightarrow{OQ}\)", "a-4b"),
        ], ["下一步：先在六角星圖上，沿 a 與 b 的方向數出由 O 到 P 的格線步數。"], [
            r"\(\overrightarrow{OP}=2\vec a+\vec b\)，\(\overrightarrow{OQ}=\vec a+2\vec b\)，\(2\overrightarrow{OP}-3\overrightarrow{OQ}=\vec a-4\vec b\)。"
        ], {}
    if key == "q5":
        table = [((3, 2), 2), ((4, 6), 2), ((2, -3), 4), ((-3, 1), 6), ((5, 0), 2)]
        a, bx = (_P(*item) if isinstance(item, tuple) else item for item in (table[0] if original else _pick(table, seed)))
        t = domain.parallel_unknown_component(a, bx)
        stem = ORIGINAL[key] if original else rf"設 \(\vec{{a}}={tex_pair(a)},\ \vec{{b}}=\left ( {{ {bx},\ t }} \right )\)，且 \(\vec{{a}}\parallel \vec{{b}}\)，求實數t的值。"
        return stem, [num("t", "t", t)], ["下一步：兩向量平行時，可用對應分量的乘積交叉相等列式。"], [rf"由交叉相乘，t={ft(t)}。"], {}
    if key == "q6":
        return ORIGINAL[key], [num("x", "x", Fraction(-1, 2)), num("y", "y", Fraction(3, 2))], [
            "下一步：先依圖確認 E 在 C 的外側，並由 AC:CE = 2:1 寫出 AE 與 AC 的倍數。"
        ], [r"\(\overrightarrow{DE}=-\frac12\overrightarrow{AB}+\frac32\overrightarrow{AC}\)。"], {}
    if key == "q8":
        return ORIGINAL[key], [
            interval("x", "x 的範圍", "[-1,3]", "x"),
            interval("y", "y 的範圍", "[-1,2]", "y"),
        ], ["下一步：先在斜向格線上，以 OA 為一格的方向、OB 為另一格的方向，讀出鋪色區域沿兩個方向各涵蓋幾格。"], [
            "−1 ≤ x ≤ 3，−1 ≤ y ≤ 2，兩端皆包含。",
        ], {}
    if key == "q9":
        return ORIGINAL[key], [num("x", "x", Fraction(3, 5)), num("y", "y", Fraction(1, 5))], [
            "下一步：C 是 OB 的中點，先寫出 OC；再依 AD:DC = 2:3 對線段 AC 使用內分。"
        ], [r"\(\overrightarrow{OD}=\frac35\overrightarrow{OA}+\frac15\overrightarrow{OB}\)。"], {}
    if key == "q10":
        table = [((-6, 3), (4, -7), 3, 2), ((0, 0), (5, 10), 2, 3), ((-4, 2), (2, 8), 1, 2), ((1, -1), (7, 5), 3, 1)]
        item = table[0] if original else _pick(table, seed)
        a, b, m, n = _P(*item[0]), _P(*item[1]), item[2], item[3]
        inside = domain.internal_division(a, b, m, n)
        outside = domain.external_division(a, b, m, n)
        stem = ORIGINAL[key] if original else (
            rf"已知 \(A{tex_pair(a)},\ B{tex_pair(b)}\) 為坐標平面上兩點，P點在直線AB上，且 "
            rf"\({{\overline{{ AP }}}} \,:\, {{\overline{{ PB }}}} ={m}\,:\,{n}\)，求P點的坐標（兩解）。"
        )
        answer = [text_pair(inside), text_pair(outside)]
        part = _part("points", "P點的兩個坐標", answer, "point_set", "例如：{(橫坐標, 縱坐標), (橫坐標, 縱坐標)}", input_type="point_set")
        return stem, [part], ["下一步：先求線段 AB 上的內分點，再另外考慮直線 AB 上線段外的外分點。"], [
            rf"兩個點為 {tex_pair(inside)} 與 {tex_pair(outside)}，兩點的先後順序不拘。"
        ], {}
    if key == "q11":
        table = [((-2, 2), (5, 3), (2, 1)), ((1, 0), (4, 3), (2, 2)), ((-3, 1), (0, 4), (1, 1)), ((2, -2), (5, 1), (3, 0))]
        a, b, g = (_P(*item) for item in (table[0] if original else _pick(table, seed)))
        c = domain.missing_centroid_vertex(a, b, g)
        stem = ORIGINAL[key] if original else (
            rf"已知△ABC的二個頂點坐標為 \(A{tex_pair(a)},\ B{tex_pair(b)}\)，重心G的坐標為 \({tex_pair(g)}\)，求頂點C的坐標。"
        )
        return stem, [coord("c", "頂點 C 的坐標", c)], ["下一步：重心坐標是三頂點坐標的平均，先寫出 G 與 A、B、C 的關係。"], [
            rf"C = 3G − A − B = {tex_pair(c)}。"
        ], {}
    if key == "q12":
        return ORIGINAL[key], [
            num("x", "(1) x", 2), num("y", "(1) y", 2),
            num("r", "(2) r", 2), num("s", "(2) s", 1),
        ], ["下一步：先依正六邊形圖上 A、B、C、D、F 的位置，把 AD 沿 AB 與 AF 的方向分解。"], [
            r"\(\overrightarrow{AD}=2\overrightarrow{AB}+2\overrightarrow{AF}\)，\(\overrightarrow{AC}=2\overrightarrow{AB}+\overrightarrow{AF}\)。"
        ], {}
    if key == "q13":
        a, b, c = _P(4, 5), _P(1, 1), _P(-1, 4)
        ab = domain.displacement(a, b)
        length = 2
        # Opposite direction, |CD| = 2 and |AB| = 5.
        cd = domain.scale(Fraction(-length, 5), ab)
        d = domain.add(c, cd)
        r = Fraction(-5, 2)
        if domain.scale(r, cd) != ab:
            raise ValueError("trapezoid ratio mismatch")
        return ORIGINAL[key], [num("r", "(1) r", r), coord("d", "(2) D點的坐標", d)], [
            "下一步：先依梯形圖判斷 AB 與 CD 的方向是相同或相反，再比較兩線段的長度。"
        ], [rf"AB 與 CD 方向相反，r={ft(r)}。D={tex_pair(d)}。"], {"directions": "opposite"}
    if key == "q14":
        table = [(3, 7, 2), (1, 3, 2), (2, 5, 2), (1, 4, 3)]
        area_num, area_den, multiple = table[0] if original else _pick(table, seed)
        ad_over_ab = Fraction(1, multiple)
        ae_over_ac = domain.area_ratio_segment(area_num, area_den, ad_over_ab)
        if not 0 < ae_over_ac < 1:
            raise ValueError("E must lie on AC")
        reduced = ae_over_ac / (1 - ae_over_ac)
        ratio_left,ratio_right = reduced.numerator,reduced.denominator
        # DE = a DB + b EC.
        # DB = (1 - 1/multiple) AB, EC = (1 - ae_over_ac) AC.
        # DE = ae_over_ac AC - ad_over_ab AB.
        a_coef = -ad_over_ab / (1 - ad_over_ab)
        b_coef = ae_over_ac / (1 - ae_over_ac)
        stem = ORIGINAL[key] if original else (
            rf"在△ABC中，\(D,\ E\) 分別是 \({{\overline{{ AB }}}} ,\ {{\overline{{ AC }}}}\) 上的點，且滿足△ADE面積：△ABC面積 \(=\){area_num}：{area_den}"
            rf"及 \(\overrightarrow{{AB}}={multiple}\overrightarrow{{AD}}\)。"
            "\n(1)\t求線段比 \\({\\overline{ AE }} \\,\\ :\\ \\, {\\overline{ EC }}\\)。"
            "\n(2)\t已知 \\(\\overrightarrow{DE}=a\\overrightarrow{DB}\\ +b\\overrightarrow{EC}\\)，求 \\(a,\\ b\\) 的值。"
        )
        return stem, [
            ratio("ratio", r"(1) \(\overline{AE}:\overline{EC}\)", f"{ft(ratio_left)}:{ft(ratio_right)}"),
            num("a", "(2) a", a_coef),
            num("b", "(2) b", b_coef),
        ], ["下一步：先用共角的兩個三角形面積比等於兩邊比例的乘積，求出 AE 占 AC 的比例。"], [
            rf"AE:EC = {ft(ratio_left)}:{ft(ratio_right)}。a={ft(a_coef)}，b={ft(b_coef)}。"
        ], {}
    if key == "q15":
        return ORIGINAL[key], [
            num("r", "(1) r", Fraction(5, 3)),
            ratio("bd_cd", r"(2) \(\overline{BD}:\overline{CD}\)", "2:1"),
            ratio("area", "(3) △ABP面積：△ABC面積", "2:5"),
        ], ["下一步：先求把 AP 延長到 BC 上的 D 時，AD 中 AB 與 AC 的係數和必須為多少。"], [
            r"r=5/3。BD:CD = 2:1。△ABP面積：△ABC面積 = 2:5。"
        ], {}
    if key == "q16":
        table = [((-6, -2), (2, -1), (1, 2)), ((0, 0), (3, 4), (4, 3)), ((1, 1), (4, 5), (5, 4)), ((-2, 1), (1, 5), (2, 4))]
        a, b, c = (_P(*item) for item in (table[0] if original else _pick(table, seed)))
        d = domain.rhombus_opposite_vertex(a, b, c)
        stem = ORIGINAL[key] if original else (
            rf"已知 \(A{tex_pair(a)},\ B{tex_pair(b)},\ C{tex_pair(c)}\) 為坐標平面上三點。若有第四點和此三點形成一菱形，則第四點的坐標為何？"
        )
        return stem, [coord("d", "第四點的坐標", d)], [
            "下一步：先比較 AB、AC、BC 的長度，找出兩條等長邊相交的頂點。"
        ], [rf"|AB| = |AC|，且與 |BC| 不同，等長的鄰邊交於 A。第四點 D = B + C − A = {tex_pair(d)}。"], {
            "equal_sides_meet_at": "A",
        }
    raise ValueError(f"unsupported U08 source {key}")


def _true_false(key, seed):
    number = int(key[2:])
    original = seed == 0
    if number == 1:
        table = [("AM", "BM"), ("AM", "MB"), ("AM", "BM"), ("MA", "MB")]
        left, right = table[0] if original else _pick(table, seed)
        position = {"A": -1, "M": 0, "B": 1}
        truth = (position[left[1]] - position[left[0]]
                 == position[right[1]] - position[right[0]])
        stem = ORIGINAL[key] if original else (
            "下列敘述對的打「○」，錯的打「╳」。\n"
            rf"若M為 \({{\overline{{ AB }}}}\) 的中點，則 \(\overrightarrow{{{left}}}=\overrightarrow{{{right}}}\)。"
        )
        hint = "下一步：先比較兩個向量的起點與終點，確認它們的方向是否相同。"
    elif number == 2:
        table = [
            (((1, 2), (1, 1), (-2, 3)), (0, 6)),
            (((2, 1), (1, 3), (1, -1)), (4, 3)),
            (((1, -2), (3, 1), (-1, 2)), (2, 1)),
            (((-1, 4), (2, -1), (3, 1)), (4, 3)),
        ]
        vectors, claimed = table[0] if original else _pick(table, seed)
        total = domain.add(domain.add(_P(*vectors[0]), _P(*vectors[1])), _P(*vectors[2]))
        truth = total == _P(*claimed)
        stem = ORIGINAL[key] if original else (
            "下列敘述對的打「○」，錯的打「╳」。\n"
            rf"若 \(\overrightarrow{{AB}}={tex_pair(_P(*vectors[0]))},\ \overrightarrow{{BC}}={tex_pair(_P(*vectors[1]))},\ "
            rf"\overrightarrow{{CD}}={tex_pair(_P(*vectors[2]))}\)，則 \(\overrightarrow{{AD}}={tex_pair(_P(*claimed))}\)。"
        )
        hint = "下一步：先把首尾相接的三個向量依序相加。"
    elif number == 3:
        table = [
            ((3, 4), (Fraction(3, 5), Fraction(4, 5))),
            ((3, 4), (Fraction(-3, 5), Fraction(-4, 5))),
            ((5, 12), (Fraction(5, 13), Fraction(12, 13))),
            ((-6, 8), (Fraction(3, 5), Fraction(-4, 5))),
            ((0, -5), (0, 1)),
        ]
        a, claimed = table[0] if original else _pick(table, seed)
        a, claimed = _P(*a), _P(*claimed)
        length = domain.norm_squared(a)
        unit_ok = domain.norm_squared(claimed) == 1 and domain.same_direction(a, claimed)
        truth = unit_ok
        stem = ORIGINAL[key] if original else (
            "下列敘述對的打「○」，錯的打「╳」。\n"
            rf"與 \(\vec{{a}}={tex_pair(a)}\) 方向相同且長度為 \(1\) 的向量為 \({tex_pair(claimed)}\)。"
        )
        hint = "下一步：先求題目向量的長度，再檢查候選向量的長度與方向。"
        del length
    elif number == 4:
        table = [(Fraction(1, 2), Fraction(1, 2)), (Fraction(1, 2), Fraction(-1, 2)), (1, 1), (Fraction(1, 2), Fraction(1, 2))]
        p, q = table[0] if original else _pick(table, seed)
        truth = p == Fraction(1, 2) and q == Fraction(1, 2)
        sign = "+" if q >= 0 else "-"
        stem = ORIGINAL[key] if original else (
            "下列敘述對的打「○」，錯的打「╳」。\n"
            rf"在△ABC中，若P為 \({{\overline{{ BC }}}}\) 的中點，則 \(\overrightarrow{{AP}}={tex(p)}\overrightarrow{{AB}}{sign}{tex(abs(q))}\overrightarrow{{AC}}\)。"
        )
        hint = "下一步：先把 AP 寫成 AB 加上由 B 到中點 P 的向量。"
    else:
        table = [
            ("兩不平行的非零向量", True, "則 \\(x=y=0\\)"),
            ("兩不平行的非零向量", False, "則 \\(x=y=1\\)"),
            ("兩平行的非零向量", False, "則 \\(x=y=0\\)"),
            ("兩不平行的非零向量", True, "則 \\(x=0\\) 且 \\(y=0\\)"),
        ]
        condition, truth, conclusion = table[0] if original else _pick(table, seed)
        stem = ORIGINAL[key] if original else (
            "下列敘述對的打「○」，錯的打「╳」。\n"
            rf"若{condition} \(\vec{{a}}\) 與 \(\vec{{b}}\) 滿足 \(x\vec{{a}}+y\vec{{b}}=\overrightarrow{{0}}\)，{conclusion}。"
        )
        hint = "下一步：先看題目是否說明兩個非零向量不平行，再判斷線性組合為零時係數是否唯一。"
    answer = "○" if truth else "×"
    return stem, [tf(answer)], [hint], [f"此敘述為{'正確' if truth else '錯誤'}。"], {}


def build(key, seed, *, reviewed_source=None, figure_loader=None):
    if key not in ORDER or type(seed) is not int or isinstance(seed, bool) or seed < 0:
        raise ValueError("invalid U08 local source label or seed")
    effective_seed = 0 if key in FIXED else seed
    stem, spec, hints, solution, extra = _content(key, effective_seed)
    if reviewed_source is not None:
        if reviewed_source.get("local_key") != key or reviewed_source.get("skill_id") != OWNERS[key]:
            raise ValueError("reviewed U08 source does not match the candidate label")
        if effective_seed == 0:
            stem = reviewed_source["problem_text"]
    parts = [part for part, _ in spec]
    answer = {part["key"]: value for part, value in spec}
    manual_only = key in MANUAL
    payload = {
        "candidate_source_key": key,
        "source_label": LABELS[key],
        "source_order": ORDER.index(key) + 1,
        "source_type": SOURCE_TYPES[key],
        "skill_id": OWNERS[key],
        "operation": OPERATIONS[key],
        "stage": STAGES[key],
        "seed": seed,
        "question_text": stem,
        "answer": answer,
        "answer_contract": {
            "answer_type": "manual_drawing" if key in {"ex11", "pr4"} else (
                "manual_proof" if key in {"ex7", "pr18"} else ("multi_part" if len(parts) > 1 else parts[0]["checker"])
            ),
            "parts": parts,
            "structured_parts": True,
        },
        "show_handwriting": True,
        "runtime_enabled": False,
        "publication_status": "candidate_unpublished",
        "keyboard_groups": list(KEYBOARD),
        "tutor_hints": list(hints),
        "reference_solution": list(solution),
        "inherited_linked_example": INHERITED_LINKS.get(key),
        "pedagogical_linked_example": PEDAGOGICAL_LINKS.get(key),
        "generator_mode": "original_fallback" if key in FIXED else ("original" if seed == 0 else "variant"),
        "fixed_original": key in FIXED,
        "source_problem_text": ORIGINAL[key],
        "source_id": SOURCE_IDS[key],
        "textbook_original": effective_seed == 0,
    }
    payload.update(extra)
    if key in FIXED:
        if key in MANUAL:
            reason = "證明或作圖保留教材原題，不自動評分"
        elif key in MIXED:
            reason = "保留教材原題；作圖或證明部分不自動評分，只評分數值部分"
        else:
            reason = "題目依賴教材原圖，無法安全改寫圖形，固定教材原題"
        payload["fixed_reason"] = reason
        payload["variation_status"] = "fixed_original_no_reroll"
    if manual_only:
        payload.update(
            grading_mode="manual_reference",
            auto_graded=False,
            counts_toward_mastery=False,
            mastery_numerator=False,
            mastery_denominator=False,
            requires_handwriting=True,
            response_mode="handwritten_proof" if key in {"ex7", "pr18"} else "handwritten_drawing",
            reference_action={"available": True, "requires_learner_request": True},
        )
        payload["answer_contract"]["graded"] = False
    if key in MIXED:
        payload.update(
            grading_mode="mixed_partial",
            auto_graded=True,
            manual_parts_scored=False,
            requires_handwriting=True,
            reference_action={"available": True, "requires_learner_request": True},
            scoring_note="只自動評分數值或面積；證明或作圖部分明確不評分",
        )
    if key in {"ex11", "pr4", "pr14"}:
        kind = {
            "ex11": "blank_grid",
            "pr4": "given_oblique_grid",
            "pr14": "given_pair_of_grid_panels",
        }[key]
        payload["drawing_canvas"] = {
            "kind": kind,
            "writable": True,
            "show_solution": False,
            "show_solved_polygons": False,
            "shaded_answer": False,
            "optional": key == "ex11",
        }
        if key == "ex11":
            payload["drawing_canvas"]["axes"] = True
            payload["drawing_canvas"]["initial_content"] = "blank_grid_without_solved_polygons"
        if key == "pr14":
            payload["drawing_canvas"]["panel_count"] = 2
    if key in FIGURES:
        if reviewed_source is None or not callable(figure_loader):
            raise ValueError("reviewed U08 figure and loader are required")
        images = []
        for filename, digest in FIGURES[key]:
            raw = figure_loader(filename, digest)
            if not isinstance(raw, bytes) or not raw.startswith(b"\x89PNG\r\n\x1a\n") or sha256(raw).hexdigest() != digest:
                raise ValueError("reviewed U08 figure bytes changed")
            images.append({
                "file": filename,
                "sha256": digest,
                "image_base64": "data:image/png;base64," + b64encode(raw).decode("ascii"),
            })
        payload["figures"] = images
        payload["image_base64"] = images[0]["image_base64"]
        payload["figure_sha256"] = images[0]["sha256"]
        payload["figure_file"] = images[0]["file"]
        payload["figure_placement"] = "stem"
        payload["figure_usage"] = "given_workspace" if key in {"pr4", "pr14"} else "question_figure"
    if key in WORKSHEET:
        payload.update(
            chapter_position=WORKSHEET.index(key) + 1,
            chapter_total=len(WORKSHEET),
            records_skill_mastery=False,
            shows_total_score=False,
            chapter_heading=f"第 {WORKSHEET.index(key) + 1} 題／共 {len(WORKSHEET)} 題",
        )
    for part in parts:
        example = part.get("answer_format_example", "")
        expected = answer.get(part["key"])
        values = expected if isinstance(expected, list) else [expected]
        for value in values:
            if isinstance(value, list):
                continue
            if example and isinstance(value, str) and len(value) >= 2 and value not in {"○", "×"} and value in example:
                raise ValueError("answer format example discloses the answer")
    if hints and any(isinstance(answer.get(part["key"]), str) and answer[part["key"]] and answer[part["key"]] in hints[0]
                     for part in parts if part.get("scored", True) and isinstance(answer.get(part["key"]), str) and len(answer[part["key"]]) > 1):
        # Hints describe the next action and must not quote a multi-character answer.
        for part in parts:
            value = answer.get(part["key"])
            if part.get("scored", True) and isinstance(value, str) and len(value) >= 3 and value in hints[0] and value not in {"sqrt"}:
                if any(ch.isdigit() for ch in value):
                    raise ValueError("first tutor hint discloses the answer")
    return payload


def reference_view(payload):
    view = {"reference_solution": list(payload.get("reference_solution", []))}
    if "reference_drawing" in payload:
        view["reference_drawing"] = payload["reference_drawing"]
    return view
