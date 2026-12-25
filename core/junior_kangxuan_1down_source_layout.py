"""Exact-source layout corrections for verified Kangxuan 1-down source PDFs.

No answer or review status is supplied here. All bounds are confirmed on the
student edition, guarded by the matching source-pair bytes and parent order.
"""
from hashlib import sha256

_PAIR_11=("6c03393f3ad1f0e951b490769a16eb0bd45c5c73afba75209d8aaf1290ee0b46", "c74e1d2e1855e36f7cd920a9894209f3961cf6ed07ec3dd60f7e0ad57c027412")


def repair_11_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest()) != _PAIR_11:
        return False
    import fitz
    by_num={p["ordinal"]:p for p in parents}
    expected={6:(5,"in_class_practice"),9:(8,"textbook_example"),10:(8,"in_class_practice"),20:(13,"in_class_practice"),28:(17,"section_assessment"),31:(18,"section_assessment"),32:(18,"challenge")}
    if len(parents)!=32 or any((by_num[n]["pdf_page"],by_num[n]["kind"])!=signature for n,signature in expected.items()):
        raise ValueError("kx1down_11_parent_layout_changed")
    def crop(n,bbox,kind):
        p=by_num[n]
        with fitz.open(pdf) as source:
            rect=fitz.Rect(bbox)
            if rect.is_empty or not source[p["pdf_page"]-1].rect.contains(rect):
                raise ValueError("kx1down_11_crop_outside_source")
        p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":kind}]
    for n,bbox in ((6,(145,419,539,547)),(28,(64,131,512,248))):
        p=by_num[n]; lines=p["student_stem"].splitlines()
        assert len(lines)>8 and "空格" in lines[0]
        p["student_stem"]=lines[0]
        crop(n,bbox,"source_blank_value_table")
    # Do not include the duplicated first line of the worked solution.
    p=by_num[9]; lines=p["student_stem"].splitlines()
    assert len(lines)==4 and lines[3].startswith("(1)") and lines[2].startswith("(2)")
    p["student_stem"]="\n".join(lines[:3])
    # Source vertical subtraction must be visually preserved, not reordered.
    p=by_num[10];lines=p["student_stem"].splitlines()
    assert len(lines)==5 and lines[3]=="(2)"
    p["student_stem"]=lines[0]
    crop(10,(157,605,475,643),"source_vertical_expression_pair")
    p=by_num[20];lines=p["student_stem"].splitlines()
    assert len(lines)==11 and lines[0].startswith("在右表") and lines[8].startswith("方程式")
    p["student_stem"]="\n".join(lines[i] for i in (0,4,8))
    crop(20,(341,385,540,446),"source_blank_solution_pair_table")
    p=by_num[31];lines=p["student_stem"].splitlines()
    sub=next(i for i,line in enumerate(lines) if line.startswith("(1)"))
    p["student_stem"]="\n".join(lines[:1]+lines[sub:])
    crop(31,(78,125,528,176),"source_nutrition_table")
    # This comparison is the question itself, not a model solution.
    crop(32,(68,479,542,677),"worked_comparison_source_region")
    return True


_PAIR_12=("7e0ed456a216f66c5b9b55daaf733f3f1ea6c51dc2a4118f75bc007014de0b12", "2932122772512bb84ef46d19ffea2431a7aa70bb67df8de5a3e2b6c865b39993")


def repair_12_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest()) != _PAIR_12:
        return False
    by_num={p["ordinal"]:p for p in parents}
    if len(parents)!=26 or by_num[25]["pdf_page"]!=15 or by_num[26]["pdf_page"]!=16:
        raise ValueError("kx1down_12_parent_layout_changed")
    def system(a,b):
        return r"\(\begin{cases}"+a+r"\\"+b+r"\end{cases}\)"
    systems={3:[("x=2y","x+y=27")],5:[("x=4y","x+y=10"),("x+3y=10","y=-2x")],6:[("y=3-9x","3x+2y=6")],7:[("2x+5y=36","x=3y-4"),("y=-2x+1","4x-3y=17")],8:[("x+4y=-1","5x-y=16")],9:[("2x-3y=0","3x+y=11")],10:[("2x+5y=1","2x-5y=11")],11:[("3x+2y=18","-3x+y=-9"),("-5x+2y=1","2x+2y=1")],12:[("5x-2y=-4","3x+4y=8")],13:[("4x+3y=-5","2x+y=-3"),("2x-3y=8","-5x+9y=-29")],14:[("3x+5y=8","4x+3y=7")],15:[("3x+4y=3","2x+5y=-5"),("5x-6y=-4","3x+4y=9")],16:[("3x=-1+2x-2y","3x-2y-13=0")],17:[("2x-2=3y-3x","3x+2y-22=2x-y")],18:[(r"\frac{x}{2}-\frac{y}{3}=3",r"\frac{3x}{2}+y=3")],19:[(r"\frac{2x}{3}+\frac{y}{2}=\frac{17}{6}","2x+3y=13"),("0.3x-0.2y=2.5","5x+2y=15")],25:[("x=3y","2x-5y=-2"),("x=3y-1","3x+5y=11"),("3x+y=13","2x-y=-3"),("2x+3y=-16","3x-2y=2"),("x+10y=-2x+8y+5","2x-1=-x+y+1"),(r"\frac{x}{2}-\frac{y}{6}=\frac{1}{3}","-5x+2y=-1")]}
    for n,parts in systems.items():
        intro="解二元一次聯立方程式。" if len(parts)==1 else "解下列各二元一次聯立方程式。"
        by_num[n]["student_stem"]="\n".join([intro]+[(f"({i}) " if len(parts)>1 else "")+system(a,b) for i,(a,b) in enumerate(parts,1)])
    # Preserve the assessment parent; parts 5 and 6 continue on the next page.
    by_num[25]["pdf_pages"]=[15,16]
    for n,a,b in ((1,"x+3y=5","2x-y=3"),(2,"2x+3y=1","x-y=3"),(24,"3x+y=5","2x-3y=7")):
        stem=by_num[n]["student_stem"]
        choices=next(line for line in stem.splitlines() if line.startswith("A "))
        by_num[n]["student_stem"]="下列各選項中，何者是二元一次聯立方程式 "+system(a,b)+" 的解？\n"+choices
    by_num[4]["student_stem"]="\n".join(by_num[4]["student_stem"].splitlines()[:2])
    # Four self checks: keep each exact system with its own question and strip
    # the following item’s first equation from the previous item.
    by_num[20]["student_stem"]="「小佑到郵局買 5 元和 12 元的郵票，共買了 22 張，花了 180 元，若他買 x 張 5 元郵票、y 張 12 元郵票，則依題意列出二元一次聯立方程式為 "+system("x+y=22","5x+12y=180")+"」這個說法是否正確？\n□是　□否"
    by_num[21]["student_stem"]="「x=-5、y=3 是二元一次聯立方程式 "+system("x+y=-2","2x-3y=-19")+" 的解」這個說法是否正確？\n□是　□否"
    by_num[22]["student_stem"]="「解 "+system(r"2x+y=1\quad(1)",r"4x-y=5\quad(2)")+" 時，可由①−②消去 y」這個說法是否正確？\n□是　□否"
    by_num[23]["student_stem"]="「解 "+system(r"3x-4y=13\quad(1)",r"2x+3y=3\quad(2)")+" 時，可由①×2−②×3 消去 y」這個說法是否正確？\n□是　□否"
    p=by_num[26];p["student_stem"]="小妍和小美兩人對於「解二元一次聯立方程式 "+system(r"x-3y=-1\quad(1)",r"3x+2y=8\quad(2)")+"」的說法如下。判斷他們的說法是否正確，並說明你的理由。"
    p["vector_figure_candidates"]=[{"pdf_page":16,"crop_bbox":[113,427,459,544],"verified":False,"kind":"explicit_dialogue_source_region"}]
    return True


_PAIR_13=("131a3e3270c4908290ff3fcb32b970d8b3ea5742b7ce57de2051a5723a4931e6","6e6b350f61e3e46c32fb6fc091f984545ba65f16c0b2d1835e7d49095845ca99")


def repair_13_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest()) != _PAIR_13:
        return False
    if len(parents)!=13 or parents[-1]["ordinal"]!=13 or parents[-1]["pdf_page"]!=8 or parents[-1]["kind"]!="section_assessment":
        raise ValueError("kx1down_13_parent_layout_changed")
    p=parents[-1];lines=p["student_stem"].splitlines()
    assert lines[0].startswith("小妍") and lines[-1].startswith("已知小安")
    p["student_stem"]="\n".join(lines[:2]+lines[-1:]);p["vector_figure_candidates"]=[{"pdf_page":8,"crop_bbox":[78,358,549,507],"verified":False,"kind":"explicit_dialogue_source_region"}]
    # Actual last self-assessment source Word question is body 84..95;
    # body 96 starts the chapter's optional thematic page, not a scored parent.
    p["verified_optional_boundary_body_index"]=96
    return True


_PAIR_21=("8c4bf275f0ca2285e9bddbf5486f6ea4cc7f3d749ebd44129f686d9f10810917","156e16b57e43ddc3a1f311c6c821d0eb99df496d69078450890484be032e10e9")


def repair_21_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_21:return False
    d={p["ordinal"]:p for p in parents}
    if len(d)!=29 or d[29]["kind"]!="challenge" or d[25]["pdf_page"]!=16:raise ValueError("kx1down_21_parent_layout_changed")
    def crop(n,bbox,kind):
        p=d[n];p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":kind}];p.pop("required_visual_unresolved",None)
    d[1]["student_stem"]=r"數線：在數線上分別標記 A(3)、B(\(1\frac{2}{3}\))、C(\(-1\frac{3}{5}\))、D(-2.5) 的位置。"
    crop(1,(302,380,552,407),"source_numberline_blank")
    d[3]["student_stem"]=r"解二元一次聯立方程式。"+"\n"+r"(1) \(\begin{cases}3x+y=5\\x-3y=5\end{cases}\)"+"\n"+r"(2) \(\begin{cases}-2x+5y=8\\7x-4y=-1\end{cases}\)"
    for n,r in ((1,[9,16]),(2,[16,19]),(3,[19,27])):d[n]["verified_word_pretest_range"]=r
    crop(4,(381,382,538,560),"source_seating_grid")
    d[6]["student_stem"]=r"根據下列坐標，在坐標平面上標出對應的點。 A(4,0)、B(0,-2)、C(-3,4)、D(\(1\frac{2}{3}\),-3)。"
    d[7]["student_stem"]=r"根據下列坐標，在坐標平面上標出對應的點。 P(-3,0)、Q(0,5)、R(4,-3)、S(-3,\(-1\frac{1}{2}\))。"
    crop(7,(409,536,555,687),"source_blank_coordinate_grid")
    d[8]["student_stem"]="\n".join(d[8]["student_stem"].splitlines()[:2]);d[8].pop("required_visual_unresolved",None);d[8]["vector_figure_candidates"]=[]
    d[9]["student_stem"]="坐標平面上有 P、Q、R、S、T、U 六點，寫出它們的坐標。"
    crop(9,(395,87,543,242),"source_coordinate_read_points")
    d[10]["student_stem"]="坐標平面上有 A、B、C、D、E 五點，則依序寫出各點的坐標。"
    crop(10,(405,541,554,695),"source_coordinate_read_points")
    d[15]["student_stem"]="右圖是象棋的部分棋盤圖，如果將它看成是一個坐標平面，已知傌、兵二顆棋子的坐標分別為 (4,3)、(1,2)，回答下列問題：\n(1) 帥的坐標為何？車的坐標為何？\n(2) 哪一顆棋子在 x 軸上？其坐標為何？"
    crop(15,(375,91,532,194),"source_chess_coordinate_grid")
    d[16]["student_stem"]="下圖是武陵農場的部分平面圖，如果將它看成是一個坐標平面，設遊客服務中心的坐標為 (0,0)、櫻花鉤吻鮭生態中心的坐標為 (2,-3)，回答下列問題：\n(1) 入口花園的坐標為何？\n(2) 觀魚臺的坐標為何？\n(3) 哪些地點在 x 軸上？"
    crop(16,(293,481,539,651),"source_map_coordinate_grid")
    d[17]["student_stem"]=r"判別下列各點分別在哪一象限內或哪一坐標軸上？ A(-5,8)、B(7,-4)、C(\(\frac{3}{5}\),3)、D(\(-2\frac{2}{3}\),\(-\frac{3}{4}\))、E(21.8,0)、F(0,-107)。"
    for n,bbox in ((18,(144,554,536,695)),(27,(64,112,541,252))):
        d[n]["student_stem"]=d[n]["student_stem"].splitlines()[0];crop(n,bbox,"source_quadrant_classification_table")
    d[25]["student_stem"]="回答下列問題：\n(1) 坐標平面上有 P、Q、R、S 四點，寫出它們的坐標。\n(2) 在坐標平面上，標出 A(0,-2)、B(-5,2)、C(1,7)、D(-3,-6)、E(-1,8)、F(6,0) 這六點。"
    crop(25,(331,108,553,334),"source_coordinate_mixed_read_draw")
    crop(29,(56,478,528,596),"explicit_dialogue_source_region")
    return True


_PAIR_22=("22f29ffc6e05a5296d46d98ff84fd0e4d9aa5e9abd0bd82ebcd960063ccfabdb","845b986e968332f4ed32f13626d10cfe5eb7794db683a0b8b688dfc284880c2b")


def repair_22_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_22:return False
    d={p["ordinal"]:p for p in parents}
    if len(d)!=30 or d[25]["pdf_page"]!=17 or d[30]["kind"]!="challenge":raise ValueError("kx1down_22_parent_layout_changed")
    def crops(n,boxes,kind):
        p=d[n];p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(box),"verified":False,"kind":kind} for box in boxes];p.pop("required_visual_unresolved",None)
    d[3]["student_stem"]="如下圖，若坐標平面上的這五個點都是二元一次方程式 y=-2x+1 的解，則方程式 y=-2x+1 的圖形為何？並在坐標平面上畫出來。"
    crops(3,[(270,387,421,538)],"source_five_given_points")
    for n,b in ((5,(389,543,542,695)),(7,(405,548,553,698)),(17,(387,519,537,670)),(29,(423,151,554,285))):
        crops(n,[b],"source_blank_coordinate_grid")
    d[5]["student_stem"]="在坐標平面上，畫出方程式 3x-y=-3 的圖形。"
    d[7]["student_stem"]="(1) 求方程式 3x+4y+12=0 的圖形與 x 軸、y 軸的交點坐標。\n(2) 承(1)，畫出方程式 3x+4y+12=0 的圖形，並判斷此圖形不通過第幾象限？"
    d[9]["student_stem"]=r"在坐標平面上，畫出下列方程式的圖形。(1) \(y=\frac{5}{2}\) (2) \(x=\frac{7}{3}\)"
    crops(9,[(173,545,322,696),(377,545,523,696)],"source_blank_coordinate_grid")
    d[15]["student_stem"]="已知下圖為永康國中周圍的坐標平面地圖，若永康國中 (-4,-1)、介壽公園 (6,s) 和東東百貨 (2,5) 的位置恰好都在方程式 y=ax+b 的圖形上，則：\n(1) 此方程式為何？\n(2) 求 s 的值為多少？"
    crops(15,[(361,505,541,675)],"source_map_coordinate_grid")
    d[17]["student_stem"]="在坐標平面上分別畫出二元一次方程式 y=-x+6、x+2y=8 的圖形，並標記這兩條直線的交點坐標。"
    d[25]["student_stem"]=r"在坐標平面上，畫出下列各方程式的圖形。(1) 2x-y=0 (2) y=-x+1 (3) \(y=-\frac{7}{2}\) (4) x=-3"
    crops(25,[(92,191,245,346),(325,191,480,346),(92,418,246,573),(325,418,480,573)],"source_blank_coordinate_grid")
    d[26]["student_stem"]=r"若方程式 \(\frac{x}{5}-\frac{y}{4}=1\) 的圖形通過 (m,0)、(0,n)，則 m、n 的值分別為何？"
    d[29]["student_stem"]="在坐標平面上分別畫出二元一次方程式 3x-2y=-8、2x+y=4 的圖形，若兩個方程式圖形的交點為 A，與 x 軸的交點分別為 B、C 兩點，則：\n(1) 求 A 點的坐標。\n(2) 求三角形 ABC 的面積。"
    crops(30,[(73,468,548,596)],"explicit_dialogue_source_region")
    for n,scope in ((25,[184,186]),(26,[186,188]),(27,[188,190]),(28,[190,206]),(29,[206,213]),(30,[213,222])):
        d[n]["verified_word_assessment_range"]=scope
    return True
