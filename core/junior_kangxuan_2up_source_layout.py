"""Digest-pinned, visually verified 115 Kangxuan 2-up source layout fixes."""
from hashlib import sha256

_PAIR_11 = ("0778ccb5380b5653254d11c7a79883621cab8e1dbc1e6e666bd9332d30e38bc6", "d58c7fba69a535133a94137a233ba1c5221838a3a73dfac5be8aea56886be89d")

def repair_11_layout(docx, pdf, parents):
    if (sha256(docx.read_bytes()).hexdigest(), sha256(pdf.read_bytes()).hexdigest()) != _PAIR_11:
        return False
    by = {p["ordinal"]: p for p in parents}
    if len(by) != 26 or by[1]["pdf_page"] != 4 or by[26]["pdf_page"] != 18:
        raise ValueError("kx2up_11_parent_layout_changed")
    def crop(n, bbox, kind):
        p=by[n]
        p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":kind}]
        p.pop("required_visual_unresolved",None)
    p=by[1];p["student_stem"]="".join(p["student_stem"].splitlines()[:3])+"\n面積=(____+____)×____=____+____。"
    crop(1,(219,258,498,332),"source_rectangle_partition")
    by[3]["student_stem"]=by[3]["student_stem"].splitlines()[0]
    for n, line in ((6,"201²=(200+____)²\n=____+2×____×____+____\n=____"), (10,"498²=(500-____)²\n=____-2×____×____+____\n=____"), (13,"301×299=(300+____)(300-____)\n=(____)²-(____)²\n=____")):
        by[n]["student_stem"]=by[n]["student_stem"].splitlines()[0]+"\n"+line
    by[7]["student_stem"]=by[7]["student_stem"].replace("( 45+\n)²=", "(45+____)²=____。")
    crop(7,(155,498,539,625),"source_formula_judgment_table")
    crop(11,(172,507,548,637),"source_formula_judgment_table")
    p=by[15];lines=p["student_stem"].splitlines();p["student_stem"]="".join(lines[i] for i in (1,2,4));crop(15,(418,153,536,241),"source_outer_square_L_strip")
    p=by[16];p["student_stem"]="如右圖,阿榮伯有一塊邊長10公尺的正方形土地,他規畫在土地內部開闢一條50公分寬的L型水泥道路,則扣除水泥道路後,剩餘的土地面積是多少平方公尺?";crop(16,(404,478,549,595),"source_inner_square_L_strip")
    by[20]["student_stem"]=by[20]["student_stem"].replace("1002+32","100²+3²")
    by[21]["student_stem"]="把相等的式子連起來。";crop(21,(63,131,540,275),"source_matching_formula_table")
    p=by[25];p["student_stem"]="".join(x for x in p["student_stem"].splitlines() if x.strip() not in {"17","33"});crop(25,(463,280,556,360),"source_nested_square_area")
    by[26]["student_stem"]="".join(by[26]["student_stem"].splitlines()[:2]);crop(26,(110,526,500,642),"source_two_worked_formula_solutions")
    return True


def finalize_11_visuals(docx,pdf,parents):
    """Existing generic audit cannot find this vector-only L-shaped road.

    Preserve a bounded exact source candidate instead of an unresolved flag.
    This is still only a proposal: reviewed import independently checks crop
    bytes, the source pin, and the two genuine source review reports.
    """
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_11:
        return False
    import fitz
    p=next(q for q in parents if q["ordinal"]==16)
    expected={"pdf_page":15,"crop_bbox":[404,478,549,595],"verified":False,"kind":"source_inner_square_L_strip"}
    if p.get("vector_figure_candidates")!=[expected]:raise ValueError("kx2up_11_road_crop_changed")
    with fitz.open(pdf) as doc:
        rect=fitz.Rect(expected["crop_bbox"])
        if rect.is_empty or not doc[14].rect.contains(rect):raise ValueError("kx2up_11_road_crop_outside_page")
    p.pop("required_visual_unresolved",None)
    p["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Exact digest-pinned PDF page 15 L-strip diagram, replacing generic unmatched visual region; independent acceptance required."
    return True

_PAIR_12=("161c4c0887e6ccb868a53db2a96166090fce29ff34275340b217a344c7bcb874","66afd009c61277a774d4b396fec2c00267586363123c61237eaa456ad57948f5")

def repair_12_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_12:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=25 or by[1]["pdf_page"]!=2 or by[25]["pdf_page"]!=13:raise ValueError("kx2up_12_parent_layout_changed")
    def crop(n,bbox,kind):
        p=by[n];p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":kind}];p.pop("required_visual_unresolved",None)
    by[1]["student_stem"]=by[1]["student_stem"].splitlines()[0];crop(1,(158,566,550,697),"source_polynomial_degree_coefficients_table")
    by[3]["student_stem"]=by[3]["student_stem"].splitlines()[0];crop(3,(158,292,550,386),"source_polynomial_order_table")
    by[4]["student_stem"]=by[4]["student_stem"].splitlines()[0]+"\n(1) "+r"\(\frac{5}{2}x^2\)"+"\n(2) 4x³\n(3) -8x²\n(4) -x"
    for n in (5,9):by[n]["student_stem"]=by[n]["student_stem"].splitlines()[0]
    by[17]["student_stem"]=by[17]["student_stem"].replace("2x2","2x²")
    by[20]["student_stem"]="\n".join(v for v in by[20]["student_stem"].splitlines() if not v.startswith("P."))
    by[21]["student_stem"]=by[21]["student_stem"].splitlines()[0];crop(21,(63,394,513,609),"source_polynomial_ascending_and_coeff_table")
    by[25]["student_stem"]="".join(by[25]["student_stem"].splitlines()[:2]);crop(25,(100,391,480,559),"source_two_vertical_subtractions")
    return True

_PAIR_13=("5ce1da21491ce51f0d86e3c764dbbbd0b006017750d4349740800eb6b832e5bc","960d1461994cab6223dd8080d691e56e73caaac2b514af99c177c9b5dfd51a88")

def repair_13_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_13:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=35 or by[29]["pdf_page"]!=16 or by[35]["pdf_page"]!=17:raise ValueError("kx2up_13_parent_layout_changed")
    def crop(n,bbox,kind):
        p=by[n];p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":kind}];p.pop("required_visual_unresolved",None)
    by[1]["student_stem"]=by[1]["student_stem"].replace(").5 x", ")×5 x").replace("x.(-", "x×(-")
    for n in (3,5):by[n]["student_stem"]="\n".join(by[n]["student_stem"].splitlines()[:3])
    by[4]["student_stem"]=by[4]["student_stem"].splitlines()[0]
    by[23]["student_stem"]="右圖中,大長方形的長為2x+5、寬為x+4,小長方形的長為2x+1、寬為x-1。試以x的多項式表示橘色部分的周長與面積。";crop(23,(421,89,535,163),"source_nested_rectangle_perimeter_area")
    by[24]["student_stem"]="".join(by[24]["student_stem"].splitlines());crop(24,(429,473,545,555),"source_trapezoid_dimensions")
    by[34]["student_stem"]="阿農分到一大塊長方形田地,田地中縱向、橫向各被開闢一條寬為x公尺的小路,其餘作為稻田耕作,如圖所示。若測量得知田地長為5x+3公尺、寬為4x-1公尺,則阿農能耕作的稻田面積有多少平方公尺?(以x的多項式表示)";crop(34,(418,199,555,291),"source_cross_road_rectangular_field")
    by[35]["student_stem"]="".join(by[35]["student_stem"].splitlines()[:2]);crop(35,(143,469,475,688),"source_two_polynomial_long_divisions")
    for n,lo,hi in ((29,175,178),(30,178,181),(31,181,188),(32,188,193),(33,193,198),(34,198,209),(35,209,212)):
        by[n]["verified_word_assessment_range"]=[lo,hi]
    return True


_PAIR_21=("a3476735b7e26b5ac9f17fd0faa55fa4a2da83c6efa37394489d3253015ec410","033ebf3d148e6eac221393510d1b0de607dd32e0e85ccd17719cce005f37260a")
_STEMS_21={1: '在下列空格中填入正確的值。 (1) \\( (\\sqrt{7})^2=\\underline{\\quad}\\) (2) \\((\\sqrt{\\frac{3}{10}})^2=\\underline{\\quad}\\) (3) \\((\\sqrt{7.9})^2=\\underline{\\quad}\\)', 2: '試比較下列各數的大小關係。(1) \\(\\sqrt{46},\\sqrt{49},\\sqrt{50}\\) (2) \\(\\sqrt{\\frac{5}{4}},\\sqrt{\\frac{4}{3}}\\)', 3: '在□中填入 >、< 或 =。(1) \\(\\sqrt{63}\\) □ \\(\\sqrt{56}\\) (2) \\(\\sqrt{36}\\) □ \\(\\sqrt{33\\frac{1}{3}}\\)', 4: '利用完全平方數，求出下列各數的值。(1) \\(\\sqrt{81}\\) (2) \\(\\sqrt{36}\\)', 5: '求出下列各數的值。(1) \\(\\sqrt{2^8}\\) (2) \\(\\sqrt{784}\\) (3) \\(\\sqrt{\\frac{9}{25}}\\) (4) \\(\\sqrt{1.69}\\)', 6: '求出下列各數的值。(1) \\(\\sqrt{5^6}\\) (2) \\(\\sqrt{1089}\\) (3) \\(\\sqrt{\\frac{196}{9}}\\) (4) \\(\\sqrt{1.21}\\)', 7: '試以十分逼近法求 \\(\\sqrt{5}\\) 的近似值。（以四捨五入法求到小數點後第 1 位）', 8: '試以十分逼近法求 \\(\\sqrt{7}\\) 的近似值。（以四捨五入法求到小數點後第 1 位）', 9: '下圖數線上有 A、B、C、D 四點，哪個點所表示的數最接近 \\(\\sqrt{19}\\)？', 10: '下圖數線上有 A、B、C、D 四點，哪個點所表示的數最接近 \\(\\sqrt{11}\\)？', 11: '利用計算機求下列各數的近似值。（以四捨五入法求到小數點後第 4 位）(1) \\(\\sqrt{5}\\) (2) \\(\\sqrt{2.6}\\) (3) \\(\\sqrt{\\frac{5}{7}}\\)', 12: '利用計算機求下列各數的近似值。（以四捨五入法求到小數點後第 4 位）(1) \\(\\sqrt{3}\\) (2) \\(\\sqrt{1.5}\\) (3) \\(\\sqrt{\\frac{20}{3}}\\)', 18: '「\\(\\sqrt{\\frac{1}{4}}>\\sqrt{\\frac{1}{16}}\\)」這個說法是否正確？', 19: '「\\(\\sqrt{289}=17\\)」這個說法是否正確？', 20: '「\\(\\sqrt{1\\frac{36}{64}}=1\\frac{6}{8}\\)」這個說法是否正確？', 21: '「\\(\\sqrt{1.44}=1.2\\)」這個說法是否正確？', 22: '「6 是 \\(\\pm\\sqrt{6}\\) 的平方根」這個說法是否正確？', 23: '比較下列各組數的大小關係。(1) \\(\\sqrt{3.2}\\) □ \\(\\sqrt{3.3}\\) (2) \\(\\sqrt{\\frac{4}{5}}\\) □ \\(\\sqrt{\\frac{4}{7}}\\) (3) \\(-\\sqrt{5}\\) □ \\(-\\sqrt{6}\\)', 24: '求下列各數的值。(1) \\(\\sqrt{\\frac{169}{121}}\\) (2) \\(-\\sqrt{361}\\) (3) \\(\\sqrt{12.25}\\)', 25: '回答下列問題。(1) 試估算 \\(\\sqrt{220}\\) 的整數部分為何？(2) 承(1)，\\(-\\sqrt{220}\\) 的值介於哪兩個連續整數之間？', 26: '利用計算機求下列各數的近似值。（以四捨五入法求到小數點後第 4 位）(1) \\(\\sqrt{179}\\) (2) \\(\\sqrt{\\frac{22}{7}}\\) (3) \\(\\sqrt{0.1}\\)', 28: '若 \\(\\sqrt{3x-1}\\) 是 8 的正平方根，求 x 的值。', 29: '以下是小翊、小妍和小美對於「a 是 150 的平方根，b 是 130 的平方根」的說法。判斷他們的說法是否正確，並說明你的理由。\n小翊：150 是正數，那 a 也一定是正數。\n小妍：因為 150>130，所以 a>b。\n小美：平方根有正有負，所以 b 也可能是負數。'}
def repair_21_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_21:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=29 or by[1]["pdf_page"]!=6 or by[29]["pdf_page"]!=19:raise ValueError("kx2up_21_parent_layout_changed")
    for n,stem in _STEMS_21.items():by[n]["student_stem"]=stem
    return True


_PAIR_22=("ba2c4ab2315569f2b3d480e11d72b2f34780213f5f9df69d9e12959e9d2e413c","3886dcbb19c32d1827c9f5ce8f3d08b8ee824c6ca25bf42b263f6b5b3c1386be")
_STEMS_22={1: '計算下列各式的值。\n(1) \\((-2)\\times3\\sqrt{5}\\)\n(2) \\(4\\sqrt{2}\\times\\frac{1}{6}\\)\n(3) \\(\\frac{2}{3}\\times\\frac{\\sqrt{3}}{3}\\)', 2: '計算下列各式的值。\n(1) \\(\\frac{3}{5}\\times5\\sqrt{2}\\)\n(2) \\(\\frac{\\sqrt{5}}{12}\\times(-16)\\)\n(3) \\(\\frac{3\\sqrt{7}}{4}\\times\\frac{1}{9}\\)', 3: '計算下列各式的值。\n(1) \\(\\sqrt{2}\\times\\sqrt{3}\\)\n(2) \\((-\\frac{2}{3}\\sqrt{5})\\times4\\sqrt{7}\\)\n(3) \\(7\\sqrt{2}\\times5\\sqrt{2}\\)', 4: '計算下列各式的值。\n(1) \\(\\sqrt{5}\\times\\sqrt{11}\\)\n(2) \\(\\frac{\\sqrt{5}}{2}\\times(-\\frac{\\sqrt{2}}{5})\\)\n(3) \\(3\\sqrt{6}\\times4\\sqrt{6}\\)', 5: '計算下列各式的值。\n(1) \\(\\sqrt{35}\\div\\sqrt{5}\\)\n(2) \\((-12\\sqrt{6})\\div(8\\sqrt{3})\\)\n(3) \\(\\frac{1}{\\sqrt{3}}\\div\\frac{\\sqrt{6}}{\\sqrt{2}}\\)', 6: '計算下列各式的值。\n(1) \\(\\sqrt{98}\\div\\sqrt{14}\\)\n(2) \\(9\\sqrt{35}\\div(-3\\sqrt{7})\\)\n(3) \\(\\frac{\\sqrt{33}}{\\sqrt{7}}\\div\\frac{\\sqrt{11}}{\\sqrt{21}}\\)', 8: '將下列根式化為最簡根式。\n(1) \\(\\sqrt{5^3}\\)\n(2) \\(\\sqrt{18}\\)\n(3) \\(\\sqrt{8}\\times\\sqrt{45}\\)', 9: '將下列根式化為最簡根式。\n(1) \\(\\sqrt{2^5}\\)\n(2) \\(\\sqrt{80}\\)\n(3) \\(\\sqrt{12}\\times\\sqrt{20}\\)', 10: '將下列根式化為最簡根式。\n(1) \\(\\frac{2}{\\sqrt{10}}\\)\n(2) \\(\\frac{5}{\\sqrt{12}}\\)', 11: '將下列根式化為最簡根式。\n(1) \\(\\frac{2}{\\sqrt{6}}\\)\n(2) \\(\\frac{3}{\\sqrt{32}}\\)', 12: '將下列根式化為最簡根式。\n(1) \\(\\sqrt{0.8}\\)\n(2) \\(\\sqrt{\\frac{5}{27}}\\)', 13: '將下列根式化為最簡根式。\n(1) \\(\\sqrt{7.2}\\)\n(2) \\(\\sqrt{\\frac{3}{28}}\\)', 15: '化簡下列各式。\n(1) \\(2\\sqrt{3}+3\\sqrt{3}\\)\n(2) \\(4\\sqrt{6}-3\\sqrt{6}\\)\n(3) \\(5\\sqrt{10}-3\\sqrt{5}-2\\sqrt{10}+4\\sqrt{5}\\)', 16: '化簡下列各式。\n(1) \\(7\\sqrt{13}-4\\sqrt{13}\\)\n(2) \\(5\\sqrt{11}-3\\sqrt{7}-2\\sqrt{11}+4\\sqrt{7}\\)', 17: '化簡下列各式。\n(1) \\(3\\sqrt{2}+\\sqrt{8}\\)\n(2) \\(\\sqrt{1\\frac{9}{16}}+\\sqrt{4\\frac{25}{36}}\\)\n(3) \\(\\frac{1}{\\sqrt{3}}-\\frac{2}{3}\\sqrt{3}\\)\n(4) \\(3\\sqrt{3}+2\\sqrt{5}-(\\sqrt{12}-\\sqrt{45})\\)', 18: '化簡下列各式。\n(1) \\(4\\sqrt{3}-\\sqrt{12}\\)\n(2) \\(\\frac{1}{\\sqrt{2}}+\\sqrt{18}\\)\n(3) \\(\\sqrt{12}+\\sqrt{18}-\\sqrt{27}+\\sqrt{50}\\)', 19: '化簡下列各式。\n(1) \\(\\sqrt{\\frac{1}{2}}\\times\\sqrt{\\frac{1}{5}}\\div\\sqrt{\\frac{1}{6}}\\)\n(2) \\((-4\\sqrt{15})\\times(-\\sqrt{\\frac{1}{3}})-4\\sqrt{5}\\)', 20: '化簡下列各式。\n(1) \\((-\\sqrt{6})\\times\\sqrt{\\frac{1}{3}}\\div(2\\sqrt{2})\\)\n(2) \\((-\\sqrt{1\\frac{2}{3}})\\times(-\\sqrt{\\frac{3}{10}})+\\frac{1}{\\sqrt{2}}\\)', 21: '化簡下列各式。\n(1) \\(2\\sqrt{3}\\times(\\sqrt{12}-\\sqrt{2})\\)\n(2) \\((-3\\sqrt{2}+\\sqrt{15})\\div\\sqrt{3}\\)\n(3) \\((\\sqrt{3}+\\sqrt{2})(\\sqrt{6}-1)\\)', 22: '化簡下列各式。\n(1) \\((\\sqrt{24}-2\\sqrt{3}+\\sqrt{15})\\div\\sqrt{12}\\)\n(2) \\((1+\\sqrt{2})(\\sqrt{6}-\\sqrt{3})\\)', 23: '利用乘法公式化簡下列各式。\n(1) \\((\\sqrt{3}-2\\sqrt{2})(\\sqrt{3}+2\\sqrt{2})\\)\n(2) \\((\\sqrt{3}+2\\sqrt{2})^2\\)', 24: '利用乘法公式化簡下列各式。\n(1) \\((\\sqrt{5}+2)(\\sqrt{5}-2)\\)\n(2) \\((\\sqrt{2}-2\\sqrt{3})^2\\)', 25: '將下列各式的分母有理化。\n(1) \\(\\frac{1}{\\sqrt{3}-\\sqrt{2}}\\)\n(2) \\(\\frac{\\sqrt{2}}{3\\sqrt{2}+4}\\)', 26: '將下列各式的分母有理化。\n(1) \\(\\frac{1}{3-\\sqrt{2}}\\)\n(2) \\(\\frac{\\sqrt{2}}{\\sqrt{5}+1}\\)', 34: '計算下列各式的值，並化為最簡根式。\n(1) \\((-3\\sqrt{3})\\times4\\sqrt{5}\\)\n(2) \\(\\sqrt{\\frac{5}{6}}\\div\\sqrt{2\\frac{1}{2}}\\)\n(3) \\(4+6\\sqrt{2}-(5\\sqrt{2}-3)\\)\n(4) \\(\\sqrt{2}+\\sqrt{4}+\\sqrt{8}+\\sqrt{16}\\)\n(5) \\((2\\sqrt{5}-\\sqrt{10})\\div\\sqrt{15}\\)\n(6) \\((1+\\sqrt{12})(\\sqrt{6}-\\sqrt{2})\\)', 35: '若 \\(a=2\\sqrt5\\)、\\(b=3\\sqrt2\\)，利用乘法公式計算下列各式的值，並化為最簡根式。\n(1) \\((a+b)(a-b)\\)\n(2) \\((a+b)^2\\)', 36: '將下式化為最簡根式。\n(1) \\(\\frac{2}{\\sqrt{6}-2}\\)', 7: '圈圈看，下列哪些是最簡根式？\n(A) \\(\\sqrt{2.7}\\)\n(B) \\(\\sqrt{18}\\)\n(C) \\(-\\sqrt{42}\\)\n(D) \\(\\frac{8}{3}\\sqrt{15}\\)\n(E) \\(\\frac{7}{\\sqrt{2}}\\)\n(F) \\(\\sqrt{\\frac{6}{11}}\\)\n(G) \\(\\frac{\\sqrt{12}}{\\sqrt{8}}\\)', 14: '圈圈看，下列哪些是 \\(\\sqrt{6}\\) 的同類方根？\n(A) \\(\\sqrt{12}\\)\n(B) \\(\\sqrt{24}\\)\n(C) \\(\\sqrt{16}\\)\n(D) \\(\\sqrt{\\frac{2}{3}}\\)\n(E) \\(\\frac{2}{\\sqrt{3}}\\)\n(F) \\(\\sqrt{0.06}\\)', 27: '「\\(\\sqrt{2}\\div2=\\sqrt{1}=1\\)」這個說法是否正確？', 28: '「\\(2\\sqrt{12}\\text{ 為最簡根式}\\)」這個說法是否正確？', 29: '「\\(\\sqrt{3}\\text{ 與 }\\sqrt{12}\\text{ 為同類方根}\\)」這個說法是否正確？', 30: '「\\(\\sqrt{4}+\\sqrt{9}=\\sqrt{13}\\)」這個說法是否正確？', 31: '「\\(\\frac{1}{\\sqrt{2}}=\\frac{\\sqrt{2}}{2}\\)」這個說法是否正確？', 32: '下列何者是最簡根式？\n(A) \\(\\sqrt{75}\\)\n(B) \\(\\frac{2}{9}\\sqrt{7}\\)\n(C) \\(\\frac{3}{\\sqrt{6}}\\)\n(D) \\(\\sqrt{\\frac{5}{19}}\\)', 33: '下列何者不是 \\(\\sqrt{3}\\) 的同類方根？\n(A) \\(\\sqrt{12}\\)\n(B) \\(\\frac{6}{\\sqrt{3}}\\)\n(C) \\(\\frac{1}{3}\\sqrt{24}\\)\n(D) \\(\\sqrt{16\\frac{1}{3}}\\)', 37: '以下是小翊和小妍計算 \\(\\sqrt{16\\frac{1}{9}}-\\sqrt{4\\frac{1}{9}}\\) 的過程。判斷他們的解法是否正確？若不正確，請標出開始發生錯誤的部分，並寫出正確的解法。'}
def repair_22_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_22:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=37 or by[1]["pdf_page"]!=2 or by[37]["pdf_page"]!=19:raise ValueError("kx2up_22_parent_layout_changed")
    for n,stem in _STEMS_22.items():by[n]["student_stem"]=stem
    by[37]["vector_figure_candidates"]=[{"pdf_page":19,"crop_bbox":[110,456,492,620],"verified":False,"kind":"source_two_radical_worked_solutions"}]
    return True


_PAIR_23=("4c03a3f8d7512594f4c9e81aab2d48d720a30a1b9f7de453845a45acbe05124a","1c4a00259a955e938a18f1185cf5a2385005330ed85402d045e0b084146d376f")
_STEMS_23={1: '求出下列各直角三角形邊長 a、b、c 的值。', 2: '求出下列各直角三角形邊長 a、b、c 的值。', 3: '求出右圖中邊長 a、b 的值。', 4: '如右圖，四邊形 ABCD 中，∠A=∠C=90°，若 AB=4、BC=3、AD=5，則：(1) BD=____。(2) CD=____。', 5: '如右圖，直角三角形 ABC 中，∠ABC 為直角，且 AB=10、BC=24。若 BD 為斜邊上的高，則：(1) 斜邊 AC 的長為多少？(2) BD 的長為多少？', 6: '如右圖，直角三角形 ABC 中，∠ABC 和 ∠BDC 均為直角，且 AC=2.5、BC=2，則 BD 的長為多少？', 7: '已知等腰三角形 ABC 中，AB=AC=13、BC=10，則：(1) BC 上的高為多少？(2) 等腰三角形 ABC 的面積為何？', 8: '已知等腰三角形 ABC 中，AB=AC=15、BC=18，則等腰三角形 ABC 的面積為何？', 10: '(1) 已知一正三角形的邊長為 10，求此正三角形的高與面積分別為多少？\n(2) 如右圖，上半部是 5 個邊長為 2 的正三角形，下半部是 5 個邊長為 2 的正方形所組成的圖形，求此圖形的面積為多少？', 11: '某公司推出最新款摺疊手機，該款手機在摺疊前後均配有螢幕顯示，其中螢幕的大小即為對角線的長度。根據右圖中顯示的數據，計算摺疊前手機的螢幕尺寸比摺疊後多了幾吋？', 12: '如右圖，小翊買了一條編織帶，這條編織帶是由 5 個相連的正方形組成，若每個正方形邊長皆為 2 公分，則此編織帶的總長度約為多少公分？（已知 \\(\\sqrt{2}\\approx1.4\\)）', 13: '小康將一支長 2.5 公尺的竹竿放在牆角處，此時竹竿、牆面和地面剛好形成一個直角三角形，如右圖。(1) 若牆底和竹竿底端距離（AC）為 1.5 公尺，則竹竿頂端距離牆底（BC）多少公尺？(2) 小康後來調整竹竿位置，竹竿頂端（B 點）往上移動了 0.4 公尺，那竹竿底端（A 點）往牆底移動了多少公尺？', 14: '如右圖，已知梯子長 2 公尺、牆高 1.2 公尺，如果將梯腳往牆壁的方向移動 1.1 公尺後，梯子凸出牆頂的部分為多少公尺？', 19: '「若直角三角形邊長分別為 11、60、61，則可藉由畢氏定理得知 61²=60²+11²」這個說法是否正確？', 20: '「直角三角形中，若其中兩邊為 3、4，則第三邊的長度必為 5」這個說法是否正確？', 21: '「邊長為 \\(\\sqrt{3}\\) 的正三角形，面積為 \\(\\frac{3}{4}\\)」這個說法是否正確？', 22: '「直角坐標平面上有 A(7,4)、B(3,2) 兩點，則 \\(AB=\\sqrt{(7-4)^2+(3-2)^2}\\)」這個說法是否正確？', 23: '求出下列各線段長 a、b、c 所代表的值。', 24: '如右圖，等腰三角形 ABC 中，若 AB=AC=10、BC=12，則：(1) BC 上的高為多少？(2) 等腰三角形 ABC 的面積為何？', 25: '如右圖，有一張星形色紙，連接其中四個頂點後，發現此色紙恰可分為 4 個正三角形與 1 個正方形。已知正方形的邊長為 10 公分，則此星形色紙的面積為多少平方公分？', 26: '小妍想用膠帶把兩個箱子黏在一起，已知兩個箱子的側面分別為正方形與長方形，其長度如右圖所示，圖中紅色線段為所需要的膠帶，則至少需要多少公分的膠帶？', 27: '佳佳卡丁車的跑道如右圖所示。已知 A(1,3)、B(-2,-5)、C(4,-2)、D(4,3) 四點為四個轉彎處，則：(1) AD+DC 的長度為多少？(2) AB+BC 的長度為多少？', 28: '以下是小翊和小妍對於「△ABC 是以 AC 為斜邊的直角三角形，並分別以 AB、BC、AC 為邊，作正方形甲、乙、丙。」的說法。判斷他們的說法是否正確，並說明你的理由。\n小翊：(甲的面積)²+(乙的面積)²=(丙的面積)²。\n小妍：(甲的周長)²+(乙的周長)²=(丙的周長)²。'}
_CROPS_23={1: (142, 165, 527, 249), 2: (142, 492, 546, 568), 3: (420, 91, 550, 177), 4: (443, 414, 544, 519), 5: (372, 150, 530, 226), 6: (430, 510, 545, 590), 7: (465, 89, 550, 186), 8: (439, 444, 560, 535), 10: (425, 423, 555, 482), 11: (377, 91, 526, 227), 12: (484, 446, 543, 698), 13: (432, 76, 553, 227), 14: (444, 510, 557, 607), 23: (74, 140, 432, 225), 24: (48, 319, 530, 415), 25: (418, 512, 510, 603), 26: (452, 90, 547, 223), 27: (434, 258, 546, 391), 28: (465, 477, 546, 548.5)}
def repair_23_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_23:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=28 or by[1]["pdf_page"]!=5 or by[28]["pdf_page"]!=18:raise ValueError("kx2up_23_parent_layout_changed")
    for n,stem in _STEMS_23.items():by[n]["student_stem"]=stem
    for n,bbox in _CROPS_23.items():
        p=by[n];p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":"source_pythagorean_question_diagram"}]
        p.pop("required_visual_unresolved",None)
    for n,lo,hi in ((23,145,147),(24,147,156),(25,156,162),(26,162,168),(27,168,175),(28,177,183)):
        by[n]["verified_word_assessment_range"]=[lo,hi]
    return True

def finalize_23_visuals(docx,pdf,parents):
    """Keep only exact PDF diagrams independently checked, not generic duplicate regions."""
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_23:return False
    import fitz
    with fitz.open(pdf) as d:
        for p in parents:
            if p["ordinal"] not in _CROPS_23:continue
            bbox=list(_CROPS_23[p["ordinal"]]);pg=p["pdf_page"]
            rect=fitz.Rect(bbox)
            if rect.is_empty or not d[pg-1].rect.contains(rect):raise ValueError("kx2up_23_crop_outside_page")
            p["vector_figure_candidates"]=[{"pdf_page":pg,"crop_bbox":bbox,"verified":False,"kind":"source_pythagorean_question_diagram"}]
            p.pop("required_visual_unresolved",None)
            p["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Exact digest-pinned verified diagram; generic duplicate or unrelated region excluded. Independent acceptance required."
    return True

_PAIR_31=("d9ee088b5fee945591748a89f07a87662eda34a5d3da0cff3fe90dbfbc59ef3b","e651ee5ba311ccf147b48785121dcdffe52f4ab6733015a4ded2cdc9ccd2eaa0")
def repair_31_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_31:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=35 or by[1]["pdf_page"]!=2 or by[35]["pdf_page"]!=18:raise ValueError("kx2up_31_parent_layout_changed")
    by[2]["student_stem"]="多項式的除法\n(1) 求 (x²-4x+3)÷(x-1) 的商式與餘式。(2) 利用被除式=商式×除式+餘式，完成 (x²-4x+3)=(____)×(x-1)+____。"
    by[3]["student_stem"]="乘法公式\n利用乘法公式，在下列空格填入適當的數。\n(1) 201²=(200+____)²=200²+2×200×____+____。\n(2) 198²=(200-____)²=200²-2×200×____+____。\n(3) 103×97=(100+____)(100-____)=100²-____。"
    by[10]["student_stem"]="1. 下列各多項式中，哪些是 -3x² 和 12x² 的公因式？(A) x (B) -3x (C) 3x² (D) -3x²。\n2. 下列各多項式中，哪個是 (3x+1)(x+4) 和 (3x+1)(x+5) 的公因式？(A) x+4 (B) x+5 (C) 3x+1 (D) (x+4)(x+5)(3x+1)。\n3. 下列各多項式中，哪個是 (3x+1)² 和 (3x+1)(x+5) 的公因式？(A) 3x+1 (B) (3x+1)² (C) x+5 (D) (3x+1)(x+5)。"
    by[15]["student_stem"]="利用平方差公式因式分解下列各式。\n(1) x²-1²=(x+1)(____)\n(2) y²-2²=(____)(y-2)\n(3) (5x)²-3²=(____)(____)"
    by[20]["student_stem"]="利用和或差的平方公式，因式分解下列各式。\n(1) x²+2×x×5+5²=(x+____)²\n(2) (3x)²+2×3x×7+7²=(____+7)²\n(3) x²-2×x×4+4²=(x-____)²\n(4) (5x)²-2×5x×6+6²=(____-6)²"
    by[30]["student_stem"]="已知 2x²+x-1=(x+1)(2x-1)，則下列哪些是 2x²+x-1 的因式？\n(A) x+1 (B) 2x-1 (C) x-1 (D) 2x+1 (E) (x+1)(2x-1) (F) -2x+1"
    by[35]["student_stem"]="以下是小翊和小妍因式分解 x(x+1)-(x+1) 的過程。判斷他們的解法是否正確？若不正確，請標出開始發生錯誤的部分，並寫出正確的解法。"
    by[35]["vector_figure_candidates"]=[{"pdf_page":18,"crop_bbox":[107,499,488,661],"verified":False,"kind":"source_factorization_worked_comparison"}]
    for n,stem in {25: '「已知 x²−x=x(x−1)，則 (x−1) 是 x²−x 的倍式」這個說法是否正確？', 26: '「x+1 是 x²−1 的因式」這個說法是否正確？', 27: '「2x 是 4x² 和 −8x 的公因式」這個說法是否正確？', 28: '「x(x−2)−(1−x)(x−2) 可因式分解成 (x−2)(2x+1)」這個說法是否正確？', 29: '「4x²−9 可利用平方差公式因式分解成 (4x+3)(4x−3)」這個說法是否正確？', 33: '已知 P、Q、R 三個多項式，其中 P=(x+1)(x−2)、Q=(x+2)(x−3)、R=2x²−4x，則下列選項中何者有一次公因式？\n(A) P、Q (B) Q、R (C) P、R (D) 以上皆無'}.items():by[n]["student_stem"]=stem
    return True

_PAIR_32=("dca8de79dfe75cb523ee0ef4d4bcee7d9fe9e6f02d77281e94f25d4181f6bab2","563a245b93b20ff73cad63c42132aa2604005198e3c4b274b365d80eec4eaf71")
def repair_32_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_32:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=19 or by[1]["pdf_page"]!=3 or by[19]["pdf_page"]!=12:raise ValueError("kx2up_32_parent_layout_changed")
    by[10]["student_stem"]="因式分解下列各式。\n(1) -3x²+11x+4\n(2) -18x²-45x+17"
    by[18]["student_stem"]="若 x²+5x-6 與 2x²+9x-18 的公因式為 x+a，則 a 之值為何？"
    by[19]["student_stem"]="以下是小翊和小妍因式分解 2x²-10x-12 的過程。判斷他們的解法是否正確？若不正確，請標出開始發生錯誤的部分，並寫出正確的解法。"
    by[19]["vector_figure_candidates"]=[{"pdf_page":12,"crop_bbox":[65,414,540,586],"verified":False,"kind":"source_cross_multiply_worked_comparison"}]
    for n,lo,hi in ((16,131,135),(17,136,141),(18,142,149),(19,151,160)):
        by[n]["verified_word_assessment_range"]=[lo,hi]
    for n,stem in {13: '「x²+4x+8 可以利用十字交乘法分解成兩個一次式相乘」這個說法是否正確？', 14: '「x²−10x−24=(x−6)(x−4)」這個說法是否正確？', 15: '「多項式 x²−4，雖然缺少一次項但仍可以進行十字交乘」這個說法是否正確？'}.items():by[n]["student_stem"]=stem
    return True

_PAIR_43=('06aa0165617f6511285be6d55da7a2d4b0fb3c13699239bfc96f49e845387e56', '8c92658899ad0fde35d5df900cbbcc07943e7fc2d880e0136961270896cc2cca')
_STEMS_43={5: '一長方形客廳，寬比長少 3 公尺，中央擺一塊長方形地毯，地毯邊緣與牆邊的垂直距離都是 1.5 公尺。若沒鋪地毯的面積是地毯面積的 3 倍，則客廳的長、寬各是多少公尺？', 6: '一長方形農地，其寬比長少 4 公尺，在農地內部周圍開闢一條寬 2 公尺的道路，剩下的部分做為菜園。若菜園的面積是道路面積的 5 倍，則原來農地的長、寬各是多少公尺？', 8: '小歐購買餐券，單張 1000 元，每筆訂單需購買 4 張以上（含），最多 15 張。超過 4 張後，每多買 1 張，每張可便宜 50 元。總花費 7200 元，請問共買了多少張？', 14: '某場啦啦隊大賽設置長 30 公尺、寬 18 公尺的長方形觀賽座位區，內部規畫等寬的十字走道，如圖。若其餘座位區面積為 448 平方公尺，走道寬為多少公尺？', 15: '某專賣店免運團購，原每條 220 元，每筆訂單 20 條以上（含），30 條為上限。超過 20 條後，每多一條，每條降價 5 元。某筆訂單金額 5040 元，請問共訂了幾條？', 16: '男性理想體重的兩種算法（身高用公尺）：算法① 身高×身高×22；算法② (100×身高−80)×0.7。若阿誠依兩種算法算出的理想體重相同，則身高為多少公尺？若無符合條件的解，回答無解。'}
_CROPS_43={5: (4, (442, 97, 546, 174)), 6: (4, (424, 537, 554, 647)), 8: (5, (406, 503, 531, 688)), 14: (9, (404, 480.5, 535, 566)), 15: (10, (397, 109, 551, 307)), 16: (10, (339, 399, 554, 462))}

def repair_43_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_43:return False
    by={x["ordinal"]:x for x in parents}
    if len(by)!=16 or by[11]["pdf_page"]!=8 or by[16]["pdf_page"]!=10:raise ValueError("kx2up_43_parent_layout_changed")
    for n,stem in _STEMS_43.items():by[n]["student_stem"]=stem
    for n,lo,hi in ((11,48,57),(12,57,68),(13,68,80),(14,80,92),(15,92,103),(16,103,111)):by[n]["verified_word_assessment_range"]=[lo,hi]
    for n,(pg,bbox) in _CROPS_43.items():
        by[n]["vector_figure_candidates"]=[{"pdf_page":pg,"crop_bbox":list(bbox),"verified":False,"kind":"source_application_question_diagram"}]
        by[n].pop("required_visual_unresolved",None)
    return True

def finalize_43_visuals(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_43:return False
    import fitz
    with fitz.open(pdf) as d:
        for p in parents:
            n=p["ordinal"]
            if n in _CROPS_43:
                pg,bbox=_CROPS_43[n]
                if not d[pg-1].rect.contains(fitz.Rect(bbox)):raise ValueError("kx2up_43_crop_outside_page")
                p["vector_figure_candidates"]=[{"pdf_page":pg,"crop_bbox":list(bbox),"verified":False,"kind":"source_application_question_diagram"}]
                p["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Exact verified task region; independent acceptance required."
            else:p.pop("vector_figure_candidates",None)
            p.pop("required_visual_unresolved",None)
    return True

_PAIR_41=('6890dbc3b206fd9e9e9a5a2a66d3fd9edeb444901506c06706922393eace58cc', 'bbf7eca2a4e5d0bcc3f449ec344c131571ff1a1e93d22cd34115c2a830ca687c')
_PAIR_42=('b9c3bd8c00112723f7badafabb223b1eb796a168c934a7e8b68c8f8ed8209b49', '64290329dc3ffc588103c698e0147d6898e614545ce4c959ab7b9f14436c6301')
_STEMS_41={1: '判斷下列各式是否為一元二次方程式：(1) x+3=0 (2) x²+5x=−13 (3) (x−4)(x+3)=0 (4) 2x²+5x−2=(2x+1)(x−2) (5) x²+x−3。', 7: '解一元二次方程式 2x(5x+6)−3(5x+6)=0。', 9: '解一元二次方程式 (x−1)(2x+3)=(x−1)(x+2)。', 16: '解一元二次方程式 (x−4)(2x−7)=1。', 23: '「x²−2x−8 是一元二次方程式」這個說法是否正確？', 24: '「−5 是 x²+4x−5=0 的解」這個說法是否正確？', 25: '「方程式 (2x−3)(3x+2)=0，可得 2x−3=0 或 3x+2=0」這個說法是否正確？', 26: '「解方程式 x(x+3)=2(x+3) 時，等號兩邊可同時消去 (x+3)，求得此方程式的解為 x=2」這個說法是否正確？', 27: '「若 (x−5)(x−7)=0，則 (x−7) 必為 0」這個說法是否正確？', 28: '判斷下列各式是否為一元二次方程式：(1) x²−4x (2) \\(\\frac{1}{2}\\)x²=16 (3) (2x−1)(5x+\\(\\frac{2}{5}\\))=0 (4) (2x−1)²=4x²−1+9x。', 31: '以下是小翊和小妍解一元二次方程式 (x−1)²=9 的過程（見圖）。判斷他們的解法是否正確；若不正確，請標出開始發生錯誤的部分，並寫出正確的解法。'}
_STEMS_42={5: '在下列空格填入適當的數，使各式成為完全平方式：(1) x²+12x+□ (2) x²−7x+□。', 6: '在空格填入適當的數：(1) x²−6x+□=(x−○)² (2) x²+\\(\\frac{1}{3}\\)x+□=(x+○)²。', 9: '解一元二次方程式 x²−4x−396=0。', 18: '解一元二次方程式 −3x²−x+3=0。', 22: '「方程式 x²=49 的解為 ±\\(\\sqrt{7}\\)」這個說法是否正確？', 23: '「4x²+12x+9 是完全平方式」這個說法是否正確？', 24: '「若 x²−10x+□ 是完全平方式，則 □=−25」這個說法是否正確？', 25: '「方程式 4x²+5x+3=0 解的情形為無解」這個說法是否正確？', 26: '「方程式 2x²+3x−3=0 的解為 \\(x=\\frac{-3\\pm\\sqrt{3^2-4\\times2\\times(-3)}}{2}\\)」這個說法是否正確？', 27: '在空格填入適當的數，使各式成為完全平方式：(1) x²+18x+□=(x+□)² (2) x²−x+□=(x−□)²。', 30: '以下是小翊和小妍解一元二次方程式 x²+3x−1=0 的過程（見圖）。判斷他們的解法是否正確；若不正確，請標出開始發生錯誤的部分，並寫出正確的解法。'}


def _repair_quadratic_layout(docx,pdf,parents,sec,pair,stems,count,challenge,bbox):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=pair:return False
    by={x["ordinal"]:x for x in parents}
    if len(by)!=count or by[challenge]["pdf_page"]!=18:raise ValueError("kx2up_quadratic_layout_changed")
    for n,stem in stems.items():by[n]["student_stem"]=stem
    if sec=="41":
        by[26]["verified_missing_concept_open_quote"]=True
    by[challenge]["vector_figure_candidates"]=[{"pdf_page":18,"crop_bbox":list(bbox),"verified":False,"kind":"source_worked_comparison_board"}]
    by[challenge].pop("required_visual_unresolved",None)
    return True

def repair_41_layout(docx,pdf,parents):return _repair_quadratic_layout(docx,pdf,parents,"41",_PAIR_41,_STEMS_41,31,31,(85,408,522,592))
def repair_42_layout(docx,pdf,parents):return _repair_quadratic_layout(docx,pdf,parents,"42",_PAIR_42,_STEMS_42,30,30,(115,384,492,571))

def _finalize_quadratic_visuals(docx,pdf,parents,pair,n,bbox):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=pair:return False
    for p in parents:
        if p["ordinal"]==n:
            p["vector_figure_candidates"]=[{"pdf_page":18,"crop_bbox":list(bbox),"verified":False,"kind":"source_worked_comparison_board"}]
            p["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Exact complete source board; independent validation required."
        else:p.pop("vector_figure_candidates",None)
        p.pop("required_visual_unresolved",None)
    return True

def finalize_41_visuals(docx,pdf,parents):return _finalize_quadratic_visuals(docx,pdf,parents,_PAIR_41,31,(85,408,522,592))
def finalize_42_visuals(docx,pdf,parents):return _finalize_quadratic_visuals(docx,pdf,parents,_PAIR_42,30,(115,384,492,571))


_PAIR_51=('21d13a2640e3f7032234bbdbdaacd65c29972fe043d4327690183dfda5e399ce', 'cd68885df10dd130857674efde8ab2e101eb0553f8c72a41e6f2c9cfe31b74e8')
_STEMS_51={1: '如圖，某批電池的使用時間次數分配折線圖。 (1) 哪一組使用時間的電池個數最多？有幾個？ (2) 使用時間在8小時以上、未滿10小時的電池有幾個？', 2: '根據表3回答：(1) 未滿60分的學生有多少人？ (2) 80分以上（含）的學生有多少人？', 3: '下表為小妍全班體重的累積次數分配表。完成累積次數欄，並繪製累積次數分配折線圖。', 4: '圖為甲、乙兩職棒聯盟球員全壘打數的累積次數分配折線圖（分別統計出場數前500名）。(1) 哪個聯盟全壘打未滿20支的人數較多？ (2) 哪個聯盟全壘打30支以上（含）的人數較多？ (3) 擊出最多支全壘打的球員在哪一個聯盟？', 5: '如圖，小翊全班體重的累積次數分配折線圖。(1) 全班共有多少人？ (2) 體重50公斤以上（含）的有多少人？', 6: '根據表4回答：(1) 哪一組分數的學生，其相對次數最大？ (2) 未滿60分的學生占全班人數的百分比為多少？', 7: '下表為八年2班屈膝仰臥起坐的相對次數分配表。(1) 完成相對次數欄（含合計）。(2) 繪製相對次數分配折線圖。(3) 次數25次以上（含）、未滿45次的學生占全班百分比為多少？', 8: '表為八年甲班立定跳遠紀錄。(1) 完成累積次數與累積相對次數欄。(2) 未滿140公分的學生占全班百分比為多少？(3) 100公分以上、未滿180公分有多少人？占全班百分比為多少？', 9: '下表為班上學生週末在家讀書的時間。(1) 完成累積相對次數欄。(2) 繪製累積相對次數分配折線圖。(3) 讀書時間10小時以上（含）的學生占全班百分比為多少？', 10: '右圖為某公司跑步社團成員每週練跑量的相對次數分配折線圖。(1) 完成相對次數及累積相對次數分配表。(2) 繪製累積相對次數分配折線圖。(3) 每週練跑量比40公里少的人數百分比為多少？(4) 社團共有40人，每週練跑量60公里以上（含）有多少人？', 11: '圖為某次數學競賽分數的累積相對次數分配折線圖，共200人報考。(1) 未滿60分的考生占百分比為多少？(2) 80分以上（含）的考生占百分比為多少？(3) 小妍70分，她的分數贏過多少人？', 12: '圖為20至29歲、30至39歲兩族群每月平均購書量的累積相對次數分配折線圖。(1) 哪一族群購買6本以上、未滿8本的相對次數較小？(2) 哪一族群購買8本以上（含）的相對次數較高？', 13: '圖為甲、乙兩班英語聽力分數的累積相對次數分配折線圖。(1) 甲、乙兩班50分以上、未滿60分的相對次數各為多少？(2) 哪班及格（60分以上，含）比例較高？', 14: '如表，某次數學小考分數的累積次數分配表。判斷「60分以上（含）的學生有33人」是否正確。', 15: '如圖，某地區人口體重的相對次數分配折線圖。判斷「未滿45公斤的人數占全體人數30%」是否正確。', 16: '判斷「某一筆或某一組資料的次數占全體資料次數的百分比稱為累積相對次數」是否正確。', 17: '圖為某班數學段考分數的累積次數分配折線圖。(1) 未滿60分的人數？(2) 至少70分的學生占全班百分比？', 18: '圖為某班身高的相對次數分配折線圖。已知人數最多的一組為12人，則全班共有多少人？', 19: '下表為某動物園三天連假50000名入園遊客年齡的次數分配表。(1) w、x、y、z各為多少？(2) 30至40歲及50至60歲兩組的相對次數因汙損無法看出，若分別為a%及b%，則a+b為何？(3) 年齡未滿40歲占全部遊客的百分比為多少？', 20: '圖為A、B兩家連鎖飲料公司活動期間所有分店售出杯數的累積相對次數分配折線圖。(1) 哪家公司售出700杯以上未滿800杯的相對次數較大？(2) A、B分別有35間與120間分店售出不到700杯，哪家公司售出800杯以上（含）的分店數較多？(3) 售出杯數最多的分店在哪一家公司？', 21: '圖為八年級第二次段考數學分數的累積次數分配折線圖。判斷下列說法是否正確，並說明理由。小妍：最高分100分，最低分40分。小翊：排名第30名在50至60分這組。小美：80分以上（含）的相對次數為60%。'}
_CROPS_51={1: [[4, [420.0, 574.3, 557.1, 675.0]]], 2: [[5, [198.6, 317.9, 467.9, 462.1]]], 3: [[6, [157.1, 574.3, 553.6, 695.7]]], 4: [[7, [145.0, 213.6, 533.6, 524.3]]], 5: [[8, [187.9, 337.9, 525.0, 477.9]]], 6: [[10, [205.0, 283.6, 489.3, 509.3]]], 7: [[12, [225.7, 110.7, 482.9, 295.7]], [12, [172.9, 420.7, 503.6, 565.0]]], 8: [[14, [180.0, 135.0, 528.6, 318.6]]], 9: [[16, [180.0, 155.0, 528.6, 384.3]], [16, [173.6, 423.6, 545.0, 582.1]]], 10: [[17, [337.9, 95.0, 522.9, 202.9]]], 11: [[18, [157.1, 128.6, 564.3, 295.0]]], 12: [[19, [162.1, 192.1, 503.6, 359.3]]], 13: [[20, [199.3, 135.0, 496.4, 307.1]]], 14: [[22, [395.7, 182.9, 535.0, 271.4]]], 15: [[22, [395.7, 393.6, 535.7, 492.9]]], 17: [[23, [130.0, 133.6, 452.1, 275.7]]], 18: [[23, [147.9, 508.6, 433.6, 617.9]]], 19: [[24, [77.9, 153.6, 525.7, 384.3]]], 20: [[25, [102.1, 153.6, 503.6, 314.3]]], 21: [[26, [110.0, 157.1, 500.7, 302.1]]]}
def repair_51_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_51:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=21 or by[1]["pdf_page"]!=4 or by[21]["pdf_page"]!=26:raise ValueError("kx2up_51_parent_layout_changed")
    for n,stem in _STEMS_51.items():by[n]["student_stem"]=stem
    by[4]["verified_word_task_range"]=[57,63];by[4]["pdf_pages"]=[7,8]
    by[7]["verified_word_task_range"]=[86,89]
    for n,a,b in ((17,143,152),(18,152,157),(19,157,175),(20,175,200),(21,200,216)):by[n]["verified_word_assessment_range"]=[a,b]
    for n,crops in _CROPS_51.items():
        by[n]["vector_figure_candidates"]=[{"pdf_page":pg,"crop_bbox":bbox,"verified":False,"kind":"source_statistics_task_chart_or_table"} for pg,bbox in crops]
        by[n].pop("required_visual_unresolved",None)
    return True

def finalize_51_visuals(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_51:return False
    import fitz
    with fitz.open(pdf) as d:
        for p in parents:
            crops=_CROPS_51.get(p["ordinal"],[])
            for pg,bbox in crops:
                if not d[pg-1].rect.contains(fitz.Rect(bbox)):raise ValueError("kx2up_51_crop_outside_page")
            p["vector_figure_candidates"]=[{"pdf_page":pg,"crop_bbox":bbox,"verified":False,"kind":"source_statistics_task_chart_or_table"} for pg,bbox in crops]
            p.pop("required_visual_unresolved",None)
            if crops:p["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Exact digest-pinned task chart and table; independent acceptance required."
    return True
