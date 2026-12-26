"""Digest-pinned, visually reviewed 115 Kangxuan 2-down source layout repairs."""
from hashlib import sha256
_PAIR_11=("3a188297da0d6b21908fd50e1ffcb84f8a56a568ad1d5b0ee8db88607e75f4e4","cc070ed95e32560f032f26548babee45c9ba3f6787424c423d0eb90ef75e974a")

def repair_11_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_11:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=29 or by[10]["pdf_page"]!=8 or by[29]["pdf_page"]!=17:raise ValueError("kx2down_11_parent_layout_changed")
    for n,stem in STEMS_11.items():by[n]["student_stem"]=stem
    for n in range(1,5):by[n]["verified_word_pretest_range"]=[7,8]
    for n,lo,hi in ((24,165,171),(25,171,174),(26,174,184),(27,184,191),(28,191,196),(29,196,202)):by[n]["verified_word_assessment_range"]=[lo,hi]
    for n,bbox in CROPS_11.items():
        p=by[n];p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":"source_sequence_pattern"}];p.pop("required_visual_unresolved",None)
    return True

def finalize_11_visuals(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_11:return False
    import fitz
    with fitz.open(pdf) as d:
        for p in parents:
            n=p["ordinal"]
            if n not in CROPS_11:continue
            box=fitz.Rect(CROPS_11[n]);page=d[p["pdf_page"]-1]
            if not page.rect.contains(box) or box.is_empty:raise ValueError("kx2down_11_crop_outside_page")
            p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(CROPS_11[n]),"verified":False,"kind":"source_sequence_pattern"}]
            p.pop("required_visual_unresolved",None)
            p["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Digest-pinned visually observed diagram; independent verification required."
    return True

STEMS_11={1: '依圖1至圖3的規律，圖4要用到幾個黑點？', 10: '在下列各空格中填入適當的數，使每個數列成為等差數列。\n(1) ____, 11, 7, ____。\n(2) \\(-2\\frac{1}{3},3\\frac{1}{3}\\), ____, ____。\n(3) ____, a, a+5, a+10, ____。', 11: '在下列各空格中填入適當的數，使每個數列成為等差數列。\n(1) ____, ____, 1, 5, 9, ____。\n(2) ____, 1.1, 0.5, ____。\n(3) ____, \\(\\sqrt 2,3\\sqrt 2,5\\sqrt 2\\), ____。', 13: '若等差數列的首項為 7,公差為 6,求此等差數列的第 23 項。', 16: '用等長的吸管，依圖1至圖4的規律排出相連的正方形。\n(1) 排出圖10需要幾根吸管？\n(2) 排出圖n需要40根吸管，n=?\n(3) 是否剛好可用90根吸管排出若干個相連且完整的正方形？', 17: '用等長的吸管，依圖1至圖4的規律排出相連的正六邊形。\n(1) 排出圖10需要幾根吸管？\n(2) 排出圖n需要76根吸管，n=?\n(3) 是否剛好可用266根吸管排出若干個相連且完整的正六邊形？', 24: '在下列各空格中填入適當的數，使每個數列成為等差數列。\n(1) -3, 3, ____, ____。\n(2) ____, 2, 5, ____。\n(3) ____, ____, ____, 3, -2。\n(4) ____, 2a-3d, 3a, ____。', 27: '有一木橋，上面的護欄以木條彼此互相交錯構成一幅有規律的圖形，如圖。觀察圖形中的木條交點個數。\n(1) 每增加一個框會增加幾個交點？\n(2) 若有15個框，共有幾個交點？\n(3) 若有n個框，共有89個交點，n=?', 28: '數線上有A、B、C、D、E五點，分別代表a、12、c、30、e。已知相鄰兩點的距離皆相等，求a、c、e。', 29: '一個數列的前三項是1,1,1。判斷兩個說法並說明理由。\n小妍：由前三項相同，可知此數列是等差數列。\n小翊：若數列為1,1,1,2,2,2,3,3,3,...，因具有規律，所以是等差數列。'}
CROPS_11={1: (300, 355, 524, 414), 16: (180, 139, 515, 188), 17: (140, 130, 537, 187), 27: (295, 152, 539, 201), 28: (340, 337, 527, 372), 29: (82, 502, 504, 630)}

_PAIR_12=('338744baaf7565b0a54e43b4c6cd8ae9e108b8f16b56a82ad19cf232c87033ae', 'ce1c8871ec4a24574a96fa1291ac95170618430418491b282ed6ed5886cf169d')
STEMS_12={6: '已知等差級數-4+2+8+⋯⋯,求此等差級數前 8 項的和。', 8: '若等差級數的首項為 5,前 10 項的和為 365,則公差為多少?', 10: '一面牆由積木堆疊，第1層有1個，第2層有2個，每層比上一層多1個。最底層有23個積木，求整面牆的積木總數。', 14: '甲每天跑10圈，連續跑10天；乙第1天跑2圈、第2天跑5圈，之後每日增加3圈。乙要跑幾天，總圈數才與甲相同？', 15: '展示架上堆疊公仔，每一層比上一層多2個，最下面一層19個，共100個。(1) 共有幾層？(2) 最上面一層幾個？', 18: '「等差級數 (-1)+(-3)+(-5)+(-7)+(-9)+(-11) 的和為 \\(\\frac{6[(-1)+(-11)]}{2}\\)」這個說法是否正確？', 19: '「等差級數首項為1，公差為2，前10項的和為 \\(\\frac{10(2\\times1+10\\times2)}{2}\\)」這個說法是否正確？', 25: '如下圖,用一些棋子排出正六邊形,由內而外共排了 6 圈。已知最內圈每邊 3 顆棋子,\n往外每圈每邊增加 2 顆 ( 即由內向外算起第 2 圈每邊 5 顆,第 3 圈每邊 7 顆,⋯⋯),\n則完成此圖形共需要幾顆棋子?', 27: '判斷下列關於等差級數和的說法並說明理由。\n小翊：若首項與末項互為相反數，則和一定是0。\n小妍：等差級數前10項的和一定比前9項的和大。'}
CROPS_12={10: (92, 160, 540, 316), 14: (126, 88, 386, 206), 25: (132, 500, 470, 600), 26: (390, 115, 543, 191), 27: (103, 451, 461, 575)}
def repair_12_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_12:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=27 or by[27]["pdf_page"]!=14:raise ValueError("kx2down_12_parent_layout_changed")
    for n,stem in STEMS_12.items():by[n]["student_stem"]=stem
    for n,lo,hi in ((26,155,166),(27,166,176)):by[n]["verified_word_assessment_range"]=[lo,hi]
    for n,bbox in CROPS_12.items():
        p=by[n];p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":"source_arithmetic_series_visual"}];p.pop("required_visual_unresolved",None)
    return True

def finalize_12_visuals(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_12:return False
    import fitz
    with fitz.open(pdf) as d:
        for p in parents:
            n=p["ordinal"]
            if n not in CROPS_12:continue
            box=fitz.Rect(CROPS_12[n]);page=d[p["pdf_page"]-1]
            if not page.rect.contains(box) or box.is_empty:raise ValueError("kx2down_12_crop_outside_page")
            p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(CROPS_12[n]),"verified":False,"kind":"source_arithmetic_series_visual"}]
            p.pop("required_visual_unresolved",None)
            p["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Digest-pinned source diagram or dialogue, explicitly reviewed; independent acceptance pending."
    return True

_PAIR_13=('a25c71449a2fdc1f4ba0297bd6df2d80be1afab1c8098a9a60f0b0588be13f47', '1b264c2cac82dbefa4944d9b442839fc8dd96724b904a423df368e08eaa95ba2')
STEMS_13={4: '在下列空格中填入適當的數，使每個數列成為等比數列。\n(1) ____, 2, 8, ____。\n(2) \\(3,3\\sqrt{2}\\), ____, ____。\n(3) ____, 3a, 2a, ____（a≠0）。', 5: '在下列空格中填入適當的數，使每個數列成為等比數列。\n(1) ____, 11, 22, ____。\n(2) ____, \\(6,6\\sqrt{3}\\), ____。\n(3) ____, a, -4a, ____（a≠0）。', 11: '如圖，樹的第1層有1根主幹，第2層有3枝；第3層各枝再增加為3枝，共9枝，依此類推。第幾層有243枝？', 12: '紙張初始厚度0.1毫米，每對摺一次厚度變為原來的2倍。第幾次對摺後厚度為6.4毫米？', 21: '在空格填入適當的數，使各數列成為等比數列。\n(1) -6, 6, ____, ____。\n(2) ____, 1, 5, ____。\n(3) ____, ____, ____, 1, -2。', 23: '球自離地200公分處自由落下，每次碰地後的彈跳高度為之前高度的1/2。第幾次彈跳高度為6.25公分？', 26: '已知5,a,b為等比數列，公比為r。判斷小翊、小妍說法並說明理由。\n小翊：若r>0，則b>5。\n小妍：若r<0，則b>a。'}
CROPS_13={11: (389, 101, 534, 220), 12: (173, 535, 498, 589), 23: (331, 533, 545, 671), 26: (139, 470, 468, 549)}
def repair_13_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_13:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=26 or by[26]["pdf_page"]!=13:raise ValueError("kx2down_13_parent_layout_changed")
    for n,stem in STEMS_13.items():by[n]["student_stem"]=stem
    by[25]["verified_word_assessment_range"]=[146,154]
    by[26]["verified_word_assessment_range"]=[154,160]
    for n,bbox in CROPS_13.items():
        p=by[n];p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":"source_geometric_sequence_visual"}];p.pop("required_visual_unresolved",None)
    return True

def finalize_13_visuals(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_13:return False
    import fitz
    with fitz.open(pdf) as d:
        for p in parents:
            n=p["ordinal"]
            if n not in CROPS_13:continue
            box=fitz.Rect(CROPS_13[n]);page=d[p["pdf_page"]-1]
            if not page.rect.contains(box) or box.is_empty:raise ValueError("kx2down_13_crop_outside_page")
            p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(CROPS_13[n]),"verified":False,"kind":"source_geometric_sequence_visual"}]
            p.pop("required_visual_unresolved",None)
            p["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Digest-pinned diagram or table, independently review before release."
    return True

_PAIR_21=('8370e6a6232d1376709b2f60f1f0a1fdcae94a55892cdc921fc15626ae5d2dbd', 'b14573acae8a0412a9454837e80bf706bb7f3d32942c7a925974a5ec0ac7f61e')
STEMS_21={1: '正比與反比。\n(1) 時速固定70公里，行駛x小時的距離為y公里，列出關係式。\n(2) 以時速x公里行駛120公里，費時y小時，列出關係式。', 2: '在坐標平面上畫出各二元一次方程式圖形：(1) y=3x+2；(2) y=-4。', 3: '用360元購買飲料，每杯x元，恰好可買y杯。\n(1) 當x=10、15、20、30、40、60時，填出各y值。\n(2) 每一個x是否恰有一個對應的y？\n(3) y是否為x的函數？', 7: '月繳800元不限上網時間，x為上網分鐘數，y為費用。\n(1) x=20、50、250、500、1000時，分別求y。\n(2) y是否為x的函數？', 9: '販賣機中A、B、C、D、E、F、G的價格依序為25、25、30、35、25、20、20元。價格x所對應的飲料品項為y。\n(1) 對x=20、25、30、35，分別列出對應的全部品項。\n(2) y是否為x的函數？', 16: '平地氣溫28℃，高度每上升100公尺便下降0.6℃。x為高度（公尺），y為氣溫（℃）。\n(1) y是否為x的函數？\n(2) 高度3952公尺處的氣溫約幾度？四捨五入到整數位。', 19: '座號1、2、3、4號的體重分別為53、52.5、51、50.5公斤。x代表座號，y代表體重。在坐標平面上畫出此函數圖形。', 21: '在坐標平面上畫出各函數圖形：(1) y=-2x；(2) y=-5。', 26: '高速公路收費如圖：每日行駛優惠里程以內不收費，超過部分費用與距離成線型函數關係。求每日優惠里程數。', 27: '250 c.c.蜂蜜連同玻璃杯共重600公克，使用100 c.c.後共重450公克。重量和杯中蜂蜜體積成線型函數關係，如圖。求空玻璃杯重量。', 28: '兩臺影印機的複印張數y與時間x成線型函數關係，如圖。乙的線型函數為y=2x-50。\n(1) 求甲的線型函數。\n(2) 若兩臺影印機同時複印，經過幾秒後複印張數相同？', 29: '烏龜出發20分鐘後，兔子開始追趕。兩者離終點距離y（百公尺）與比賽時間x（分鐘）的關係如圖；烏龜起跑後為\\(y=-\\frac{1}{6}x+10\\)。\n(1) 求兔子起跑後的線型函數。\n(2) 比賽經過多少時間兔子會追上烏龜？', 31: '班上參加考試同學的座號為x、數學成績為y。判斷「x是y的函數」是否正確。', 35: '下表列出x、y的對應關係，哪一組y不是x的函數？\n(A) x:1,2,3,4；y:1,2,3,4。\n(B) x:1,2,3,4；y:1,1,1,1。\n(C) x:1,1,1,1；y:1,2,3,4。\n(D) x:1,2,3,4；y:4,3,2,1。', 36: '一條24公分長的繩子圍成長方形，長x公分、寬y公分。\n(1) y是否為x的函數？\n(2) 當x=2及8時，分別求y。', 37: '畫出各函數的圖形：(1) \\(y=\\frac{5}{2}x-1\\)；(2) y=-3。', 40: '已知y是x的線型函數，圖形通過(3,4)。判斷兩個說法並說明理由。\n小翊：通過(3,4)的直線有很多條，所以符合的線型函數有很多種可能。\n小妍：如果y是x的常數函數，通過(3,4)的鉛垂線與水平線分別為x=3、y=4，所以線型函數只有兩種可能。'}
CROPS_21={2: (313, 586, 536, 694), 3: (153, 153, 519, 201), 7: (158, 180, 486, 226), 9: (156, 388, 556, 434), 19: (354, 548, 557, 670), 21: (169, 565, 499, 701), 26: (401, 93, 531, 182), 27: (423, 433, 536, 569), 28: (385, 91, 525, 205), 29: (432, 435, 553, 562), 35: (61, 125, 495, 228), 37: (69, 520, 443, 669), 40: (74, 515, 523, 630)}
def repair_21_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_21:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=40 or by[40]["pdf_page"]!=24:raise ValueError("kx2down_21_parent_layout_changed")
    for n,stem in STEMS_21.items():by[n]["student_stem"]=stem
    for n in (30,32,33,34):
        by[n]["student_stem"]=by[n]["student_stem"].removesuffix("\n□ 是\n□ 否").rstrip()
    for n in (1,2):by[n]["verified_word_pretest_range"]=[7,8]
    for n in range(30,35):by[n]["verified_word_task_range"]=[210,211]
    by[39]["verified_word_assessment_range"]=[239,246]
    by[40]["verified_word_assessment_range"]=[246,254]
    for n,bbox in CROPS_21.items():
        p=by[n];p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":"source_function_diagram_or_table"}];p.pop("required_visual_unresolved",None)
    return True

def finalize_21_visuals(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_21:return False
    import fitz
    with fitz.open(pdf) as d:
        for p in parents:
            n=p["ordinal"]
            if n not in CROPS_21:continue
            box=fitz.Rect(CROPS_21[n]);page=d[p["pdf_page"]-1]
            if not page.rect.contains(box) or box.is_empty:raise ValueError("kx2down_21_crop_outside_page")
            p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(CROPS_21[n]),"verified":False,"kind":"source_function_diagram_or_table"}]
            p.pop("required_visual_unresolved",None)
            p["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Exact digest-pinned diagram/table crop; student issue and original answers independently verify."
    return True

_PAIR_31=('8caf19c0d8e9719f507b9332b585bd89d9cb4d983d62294bf3bb572cb49b4c1c', '57d13f4714e13947914f0363c7ed78b8545fc99a44385fa46436f42ac5415f35')
STEMS_31={2: '求出下列四幅圖括號裡的角度。', 6: '(1) 如圖，直線L、M、N相交於O，∠1=100°，∠3=42°。求∠2、∠4、∠5、∠6。\n(2) 如圖，直線L與M相交於O，E、O、F三點不在同一直線上。判斷是否為對頂角：∠1與∠4、∠2與∠5、∠3與∠6。', 8: '三角形車道DEF中，∠EDF=70°。遊園車由P經D到Q，繞車道一圈回P。\n(1) P經D到Q轉了幾度？\n(2) Q經E、F回P兩次轉彎合計幾度？', 11: '如圖，△ABC中，∠1為∠BAC的外角，∠B=30°、∠C=45°。求∠1。', 12: '如圖，△ABC中，∠B的外角為120°，且∠C=2∠A。求∠A。', 13: '如圖，△ABC中，∠1、∠2分別為∠A、∠C的外角。∠1=100°，求∠2−∠B。', 14: '如圖，AD與BC交於O，連接AB與CD，說明∠A+∠B=∠C+∠D。', 15: '如圖，AD與BC交於O，連接AB與CD，∠A=x°、∠B=45°、∠C=(2x−5)°、∠D=30°。求x。', 16: '如圖，AB與AD交於A，BC與CD交於C，說明小角∠BCD=∠B+∠A+∠D。', 17: '如圖，AE與BD交於C，DF與EF交於F。∠A=60°、∠B=50°、∠D=30°、∠E=20°。求∠DFE。', 19: '如圖，將四邊形ABCD分割成四個三角形，四邊形ABCD內角和是否為4×180°=720°？為什麼？', 20: '新版1英鎊硬幣採正十二邊形設計，每一個內角為幾度？', 21: '若正n邊形的每一個內角為156°，求n。', 23: '若正n邊形的一個內角度數恰為一個外角度數的3倍，求n。', 32: '如圖，△ABC中，∠A=30°、∠B的外角=140°，求∠C的外角。', 33: '如圖，求∠A+∠B+∠C+∠D+∠E。', 35: '如圖，正五邊形與正六邊形的一邊在同一直線上，且有一個頂點重合，求∠1。', 36: '如圖，綠車路線P→A→B→C→Q；藍車P→A→D→Q。判斷以下說法並說明理由。\n甲：綠車總共轉130°+95°=225°。\n乙：藍車總共轉55°+85°=140°。'}
CROPS_31={2: [(304, 444, 533, 612)], 6: [(440, 399, 556, 492), (440, 558, 555, 661)], 8: [(393, 357, 557, 506)], 11: [(416, 154, 555, 221)], 12: [(426, 317, 547, 397)], 13: [(438, 546, 556, 632)], 14: [(429, 93, 536, 187)], 15: [(350, 530, 542, 651)], 16: [(465, 91, 551, 185)], 17: [(441, 569, 555, 682)], 18: [(435, 88, 544, 193)], 19: [(421, 275, 526, 357)], 32: [(415, 418, 532, 500)], 33: [(428, 550, 530, 673)], 35: [(378, 253, 544, 324)], 36: [(378, 417, 548, 540), (121, 535, 500, 609)]}
def repair_31_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_31:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=36 or by[36]["pdf_page"]!=24:raise ValueError("kx2down_31_parent_layout_changed")
    for n,stem in STEMS_31.items():by[n]["student_stem"]=stem
    for n in (1,2):by[n]["verified_word_pretest_range"]=[7,8]
    for n,lo,hi in ((30,250,258),(31,258,263),(32,264,270),(33,270,280),(34,280,286),(35,286,292),(36,292,302)):
        by[n]["verified_word_assessment_range"]=[lo,hi]
    for n,boxes in CROPS_31.items():
        p=by[n];p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":"source_geometry_angle_diagram"} for bbox in boxes];p.pop("required_visual_unresolved",None)
    return True

def finalize_31_visuals(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_31:return False
    import fitz
    with fitz.open(pdf) as d:
        for p in parents:
            n=p["ordinal"]
            if n not in CROPS_31:continue
            page=d[p["pdf_page"]-1]
            for bbox in CROPS_31[n]:
                box=fitz.Rect(bbox)
                if not page.rect.contains(box) or box.is_empty:raise ValueError("kx2down_31_crop_outside_page")
            p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":"source_geometry_angle_diagram"} for bbox in CROPS_31[n]]
            p.pop("required_visual_unresolved",None)
            p["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Digest-pinned diagram source, explicitly inspected; independent source verification pending."
    return True

_PAIR_32=('ea2c9d41664d57cbae181daa35a0f4a03804a5eb4d219d7fc8a56e6dd487a259', '79964434f5ee58b648e2f752cb4d8f368c8e3c4c75f243df23d2bae1549ddde5')
STEMS_32={1: '已知線段AB，利用尺規作出CD，使CD=AB。', 2: '已知兩線段長a、b，利用尺規作出AB，使AB=a+b。', 3: '已知點P及線段MN，在MN上找Q點，使MQ=MP。', 4: '已知兩線段長a、b（a>b），利用尺規作出MN，使MN=a−b。', 5: '已知∠A，利用尺規畫出一角使它等於∠A。', 6: '已知∠B，利用尺規畫出一角使它等於∠B。', 7: '已知∠1與∠2，利用尺規畫出一角使它等於∠1+∠2。', 8: '已知∠1與∠2且∠1>∠2，利用尺規畫出一角使它等於∠1−∠2。', 9: '已知線段AB，求作AB的中垂線。', 10: '中垂線作法中，為什麼要用大於線段AB一半的長度為半徑畫弧？', 11: '已知CD，利用中垂線作圖在CD上找M點，使CM:MD=3:1。', 12: '已知∠P，畫出∠P的角平分線。', 13: '已知∠ABC=90°，利用角平分線作圖畫出∠1，使∠1=45°。', 14: '已知直線L及線上一點P，求作過P點且垂直L的直線。', 15: '已知直線L及線外一點P，求作過P點且垂直L的直線。', 16: '如圖，△ABC中M為BC上一點，利用尺規作圖，過M作垂直BC的直線。', 17: '如圖，已知△ABC，利用尺規作圖作AC邊的高BH。', 21: '如圖，此作圖痕跡必可得知PM=MQ，是否正確？', 22: '已知一線段長ℓ。依序作BC=ℓ；以B、C為圓心，各以ℓ為半徑在BC上方畫弧；兩弧交於A；連接AB、AC，完成圖形。', 23: '依前題作法，以長ℓ的BC為底、B與C為圓心且半徑均為ℓ的兩圓弧交於A。△ABC是正三角形嗎？為什麼？', 24: '如圖，作AB的中垂線L1交AB於C，再作AC的中垂線L2交AC於D，再作CD的中垂線L3交CD於E。求AE:AB。', 25: '依圖作角平分線：以A為圓心同半徑畫弧交兩邊於B、C；再分別以B、C為圓心，大於BC一半的相同長度為半徑畫弧，交於P，連AP。判斷各敘述正確與否：(A) AB=AC；(B) PB=PC；(C) ∠BAP=∠CAP；(D) AP=BP。', 26: '如圖，已知△ABC，求作AB邊上的高CH（必要時延長AB）。', 27: '如圖，過線外P作垂線：以P為圓心畫弧交L於A、B，以A、B為圓心各用大於AB一半的相同半徑畫弧交Q，連PQ。判斷三個說法並說明理由。\n甲：PA=PB=QA=QB。\n乙：L一定是PQ的中垂線。\n丙：PQ與AB互相垂直。'}
CROPS_32={1: [(320, 115, 414, 133)], 2: [(285, 404, 392, 427)], 3: [(302, 205, 495, 287)], 4: [(285, 445, 520, 470)], 5: [(327, 222, 431, 277)], 6: [(297, 260, 516, 379)], 7: [(239, 108, 403, 168)], 8: [(286, 142, 530, 240)], 9: [(282, 249, 434, 267)], 11: [(292, 383, 517, 400)], 12: [(286, 303, 392, 355)], 13: [(286, 357, 530, 510)], 14: [(419, 111, 532, 130)], 15: [(423, 425, 530, 457)], 16: [(343, 160, 542, 244)], 17: [(302, 446, 485, 548)], 21: [(437, 540, 520, 607)], 22: [(420, 123, 518, 145)], 24: [(350, 438, 542, 576)], 25: [(320, 150, 499, 256)], 26: [(140, 484, 323, 624)], 27: [(342, 154, 514, 314), (83, 367, 521, 492)]}
def reconcile_32_markers(docx,pdf,markers):
    """Two verified Word source parts; one QR-bearing practice marker is real."""
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_32:return False
    from zipfile import ZipFile
    from lxml import etree
    ns={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main","r":"http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
    with ZipFile(docx) as z:body=etree.fromstring(z.read("word/document.xml")).find("w:body",ns)
    marker=body[110];refs=marker.xpath(".//@r:embed",namespaces=ns);text="".join(body[111].xpath(".//w:t/text()",namespaces=ns))
    if len(markers)!=16 or "rId45" not in refs or "已知∠ABC＝90°" not in text or any(x["body_index"]==110 for x in markers):raise ValueError("kx2down_32_marker_evidence_changed")
    markers.append({"body_index":110,"kind":"in_class_practice","label_image_relationship":"rId45","marker_basis":"verified_same_practice_label_plus_qr_at_body110","table_activity_cues":[]})
    markers.sort(key=lambda x:x["body_index"]);return True

def reconcile_32_parents(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_32:return False
    from collections import Counter
    by={p["ordinal"]:p for p in parents}
    if len(by)!=28 or by[12]["kind"]!="textbook_example" or by[12]["pdf_page"]!=11 or "這個角要怎麼把它分" not in by[12]["student_stem"] or not by[13]["student_stem"].startswith("已知∠P"):
        raise ValueError("kx2down_32_pdf_dialogue_evidence_changed")
    # p11 speech bubbles are topic introduction, not an example. The actual example 6 follows.
    # p10 left-column thinking precedes right-column practice in the exact Word source reading order.
    revised=[by[n] for n in (*range(1,10),11,10,*range(13,29))]; counters=Counter()
    for i,p in enumerate(revised,1):
        counters[p["source_type"]]+=1;p["ordinal"]=i;p["type_ordinal"]=counters[p["source_type"]]
    parents[:]=revised;return True

def repair_32_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_32:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=27:raise ValueError("kx2down_32_parent_layout_changed")
    for n,stem in STEMS_32.items():by[n]["student_stem"]=stem
    for n,b in enumerate((27,30,46,50,57,62,65,79,86,92,96,104,111,115,119,131,135),1):by[n]["verified_word_task_range"]=[b,b+1]
    by[26]["verified_word_assessment_range"]=[179,185]
    by[27]["verified_word_assessment_range"]=[185,203]
    for n,boxes in CROPS_32.items():
        p=by[n];p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":"source_construction_givens"} for bbox in boxes];p.pop("required_visual_unresolved",None)
    return True

def finalize_32_visuals(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_32:return False
    import fitz
    with fitz.open(pdf) as d:
        for p in parents:
            n=p["ordinal"]
            if n not in CROPS_32:continue
            page=d[p["pdf_page"]-1]
            for bbox in CROPS_32[n]:
                box=fitz.Rect(bbox)
                if not page.rect.contains(box) or box.is_empty:raise ValueError("kx2down_32_crop_outside_page")
            p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":"source_construction_givens"} for bbox in CROPS_32[n]]
            p.pop("required_visual_unresolved",None)
            p["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Original givens-only crop, not worked solution or QR; independent acceptance pending."
    return True

_PAIR_33=('a281f2de823d3fdba6b8089c6eee045573a7f0638c0349c5bbae553972a952d9','a3a82f1bb0c9b252c1bf164a0cd65729e753069ac75fb6ca916f75d487727944')
STEMS_33={1: "如下圖，已知△ABC≅△DEF，其中 A 和 D、B 和 E、C 和 F 為對應點。若∠A=40°，∠F=110°，求∠B、∠C、∠D 和∠E。",2: "如下圖，已知△ABC≅△PQR，A、B、C 分別對應 P、Q、R。若 AB=5、QR=6、CA=7，求 PQ、BC、PR。",3: "已知△ABC 與△DEF，各邊長如圖。若 AB=DE，(1) x=? (2) 兩三角形是否全等？說明理由。",4: "已知△ABC、△DEF，各邊長如圖，兩三角形是否全等？說明理由。",5: "已知△ABD 與△ACD，部分邊長及角度如圖。(1) 求∠ADB。(2) 兩三角形是否全等？說明理由。",6: "如圖，四邊形 ABCD 中，AD=BC=12，∠1=∠2=30°。(1) △ABD 與△CDB 是否全等？說明理由。(2) 若四邊形 ABCD 周長46，求 CD。",7: "如圖，△ABC 中 AD⊥BC 於 D，AB=AC，△ADB 與△ADC 是否全等？說明理由。",8: "已知△ABC 與△DEF 部分邊長和角度如圖，兩三角形是否全等？說明理由。",9: "如圖，正方形 ABCD 中 E、F 分別在 AB、AD 上，∠1=∠2=25°。(1) △CBE 與△CDF 是否全等？說明理由。(2) 求∠CEF。",10: "如圖，AC 交 BD 於 O，AO=CO=5，∠A=∠C=20°。(1) △ABO 與△CDO 是否全等？說明理由。(2) 若 AB=8，求 CD。",11: "如圖，△ABC 中 AB=15、AC=13；△DEF 中 DE=15、EF=18。∠A=∠D，∠C=∠F。(1) 兩三角形是否全等？說明理由。(2) 求△DEF 周長。",12: "如圖，△ABC 中∠A=40°、AB=7、AC=12；△DEF 中∠D=40°、DF=5x+2。∠B=∠E、BC=EF。(1) 兩三角形是否全等？說明理由。(2) 求 x。",13: "如圖，△ABC 與△DBE 中 AC 與 DE 交於 F。AB=DB，BC=BE，AC=DE，∠ABE=60°，∠DBC=150°。(1) 兩三角形是否全等？說明理由。(2) 求∠ABD。",14: "如圖，△ABC 中 CA=CB，D、E 分別在 BC、AC 上，AD⊥BC、BE⊥AC，AD=4、CD=3。(1) △ACD 與△BCE 是否全等？說明理由。(2) 求 AE。",15: "若△ABC≅△DEF，A、B、C 分別對應 D、E、F，且∠A=60°、∠E=30°，則∠C=90°。判斷是否正確。",16: "若△ABC 和△DEF 面積相等，則△ABC≅△DEF。判斷是否正確。",19: "已知△ABC≅△DEF，A、B、C 分別對應 D、E、F。AB=6、BC=2x+3、AC=x+3、EF=5x。(1) 求 DF。(2) 求△DEF 周長。",20: "如下圖①～⑩，將全等的三角形配對，並說明根據何種全等性質。",21: "已知直角△ABC，利用尺規作圖作與其全等的△PQR：(1) 作直線 L，另作直線 M 垂直 L 於 P。(2) 以 P 為圓心、AC 為半徑畫弧，交 M 於 R。(3) 以 R 為圓心、BC 為半徑畫弧，交 L 於 Q。(4) 連接 QR。根據圖及作法：____=∠A=90°，____=AC，____=BC，根據 ____ 全等性質得△PQR≅△ABC。",22: "如圖，∠1=∠2，CD⊥AD、CB⊥AB，AB=4cm、CD=3cm。(1) △ADC 與△ABC 是否全等？說明理由。(2) 求四邊形 ABCD 面積。",23: "如圖，ABCD 是正方形，P、Q 分別為 AB、BC 中點，延長 PQ 交直線 DC 於 R，AB=20。(1) △BPQ 與△CRQ 是否全等？說明理由。(2) 求四邊形 APRD 面積。",24: "如圖，△ABC 中∠A=60°、∠B=59°。兩人欲在△ABC 外找 D，使△ABC 與△DBC 全等。甲：在 BC 下方作∠1=∠ABC、∠2=∠ACB，兩射線交於 D。乙：以 B、C 為圓心、BC 為半徑畫弧，兩弧交於 D。分別判斷兩作法對錯並說明理由。"}
CROPS_33={1: [[233,148,459,221]],2: [[238,505,464,586]],3: [[344,124,531,192]],4: [[353,485,540,574]],5: [[428,94,544,204]],6: [[429,458,556,545]],7: [[419,94,530,177]],8: [[392,363,541,487]],9: [[454,94,544,181]],10: [[439,484,556,631]],11: [[359,119,543,204]],12: [[371,431,553,499]],13: [[395,141,544,222]],14: [[450,550,554,649]],20: [[91,310,532,585]],21: [[306,147,514,257]],22: [[433,434,529,523]],23: [[460,99,545,210]],24: [[476,394,544,464],[259,468,313,563],[423,470,478,561]]}
def repair_33_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_33:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=24 or by[24]["pdf_page"]!=22:raise ValueError("kx2down_33_parent_layout_changed")
    for n,stem in STEMS_33.items():by[n]["student_stem"]=stem
    for n,lo,hi in ((19,256,263),(20,264,271),(21,271,277),(22,278,289),(23,291,299),(24,301,310)):
        by[n]["verified_word_assessment_range"]=[lo,hi]
    for n,boxes in CROPS_33.items():
        p=by[n];p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":"source_congruent_triangles"} for bbox in boxes];p.pop("required_visual_unresolved",None)
    return True

def finalize_33_visuals(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_33:return False
    import fitz
    with fitz.open(pdf) as d:
        for p in parents:
            n=p["ordinal"]
            if n not in CROPS_33:continue
            page=d[p["pdf_page"]-1]
            for bbox in CROPS_33[n]:
                box=fitz.Rect(bbox)
                if not page.rect.contains(box) or box.is_empty:raise ValueError("kx2down_33_crop_outside_page")
            p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":"source_congruent_triangles"} for bbox in CROPS_33[n]]
            p.pop("required_visual_unresolved",None)
            p["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Digest-pinned source givens diagrams; independent QA pending."
    return True

_PAIR_34=('2338238383d5f2f15cfdedc98ee4e9a8dbdf38b567afa23b66ab82c6e46d96cb','17b7dc6eeeb54fecf1d6e271fd9972db5a8d90c6ce9d4d44c351edf504989fbd')
STEMS_34={1: "如圖，直線 L 為 BC 的中垂線，交 AB 於 E。若△AEC 周長26，AC=8，求 AB。",2: "如圖，P 是 AB 外一點。若 PA=PB，說明 P 在 AB 的中垂線上。",3: "如圖，△ABC 中∠A=90°，DE⊥BC，BE=CE，AB=5、BD=13/2。(1) 求 AC。(2) 求△ABE 周長。",4: "如圖，△ABC 中∠ACB=90°，BD 為∠ABC 角平分線且交 AC 於 D，DE⊥AB，AB=16、CD=3。(1) 求 DE。(2) 求△ABD 面積。",5: "如圖，P 為∠EAF 內一點，PB⊥AE 於 B、PC⊥AF 於 C，PB=PC。說明 P 在∠EAF 角平分線上。",6: "如圖，△ABC 中 D 在 BC 上，DE⊥AB、DF⊥AC，DE=DF，∠BAD=42°、∠C=60°，求∠B。",7: "如圖，梯形 ABCD 中 AD 平行 BC，∠A=∠B=90°，AB=18、AD=6，CE 平分∠BCD 且交 AB 於 E，∠CDE=90°，求 BE。",8: "如圖，△ABC 中∠C=90°，AB=10、BC=8、AC=6，直線 L 是 AB 的中垂線，求 CE。",9: "如圖，△ABC 中 D、E、F 分別在 BC、AB、AC 上，BD=BE、CD=CF，∠B=70°、∠C=40°，求∠EDF。",10: "如圖，△ABC 中 D 為 BC 上一點，AB=AD=CD，∠C=32°，求∠B。",11: "如圖，△ABC 中∠B=∠C，說明△ABC 是等腰三角形。",12: "如圖，△ABC 中∠A=58°、∠B=64°，哪兩個邊長相等？",13: "如圖，△BCD 中 A 為 CD 上一點，AC=BC。若∠1=1/2∠2，△ABD 是否為等腰三角形？",14: "如圖，△ABC 中 AB=7、BC=3，D 為 AB 上一點。若∠A=∠1、∠B=∠2，求 BD。",15: "△ABC 中若 AB=AC，則 BC 的中垂線必平分∠BAC。判斷是否正確。",16: "若一點到某角兩邊等距離，則此點必在該角的中垂線上。判斷是否正確。",17: "△ABC 中 AD 為∠BAC 的角平分線，則 BD=CD。判斷是否正確。",18: "若△ABC 為等腰三角形，頂角∠A=80°，則∠B、∠C 分別為50°。判斷是否正確。",19: "如圖，△BCD 中直線 L 為 CD 的中垂線，交 BD 於 A、CD 於 E。若∠ACB=90°、AC=4、BD=9，求 BC。",20: "如圖，AD 為∠BAC 角平分線，交 BC 於 D，DE⊥AB、DF⊥AC，AB=6、AC=8。若△ABC 面積21，求 DE。",21: "如圖，直角△ABC 中∠A=90°，直線 L 為 BC 的中垂線；BD 平分∠ABC 且交 AC 於 D，L 與 BD 交於 O。若∠DCO=30°，求∠COD。",22: "如圖，B、C、D 共線，AB=AC、EC=ED。若∠A+∠E=160°，求∠ACE。",23: "如圖，△ABC 中 CD 為∠ACB 的角平分線，D 在 AB 上，AD=CD=BC，說明△ABC 為等腰三角形。",24: "如圖，五邊形公園內設一座涼亭，使它到兩條步道 AB、BC 距離相等，且到 C、E 兩處的距離相等。甲：∠ABC 角平分線與 CE 的交點。乙：∠ABC 角平分線與 CE 中垂線的交點。分別判斷是否符合並說明理由。"}
CROPS_34={1: [[430, 594, 545, 668]], 2: [[452, 90, 544, 153]], 3: [[423, 538, 557, 613]], 4: [[400, 502, 541, 577]], 5: [[439, 91, 541, 190]], 6: [[429, 576, 556, 656]], 7: [[389, 135, 528, 230]], 8: [[416, 501, 543, 621]], 9: [[409, 223, 541, 316]], 10: [[421, 534, 556, 615]], 11: [[446, 143, 527, 239]], 12: [[441, 555, 543, 644]], 13: [[429, 93, 546, 165]], 14: [[435, 466, 556, 543]], 19: [[391, 100, 545, 178]], 20: [[444, 258, 544, 347]], 21: [[431, 398, 543, 486]], 22: [[411, 562, 543, 644]], 23: [[441, 96, 525, 213]], 24: [[374, 342, 524, 478]]}
def repair_34_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_34:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=24 or by[24]["pdf_page"]!=11:raise ValueError("kx2down_34_parent_layout_changed")
    for n,stem in STEMS_34.items():by[n]["student_stem"]=stem
    for n,lo,hi in ((19,104,108),(20,108,114),(21,114,121),(22,121,129),(23,129,135),(24,140,153)):
        by[n]["verified_word_assessment_range"]=[lo,hi]
    for n,boxes in CROPS_34.items():
        p=by[n];p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":"source_bisector_isosceles"} for bbox in boxes];p.pop("required_visual_unresolved",None)
    return True

def finalize_34_visuals(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_34:return False
    import fitz
    with fitz.open(pdf) as d:
        for p in parents:
            n=p["ordinal"]
            if n not in CROPS_34:continue
            page=d[p["pdf_page"]-1]
            for bbox in CROPS_34[n]:
                box=fitz.Rect(bbox)
                if not page.rect.contains(box) or box.is_empty:raise ValueError("kx2down_34_crop_outside_page")
            p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":"source_bisector_isosceles"} for bbox in CROPS_34[n]]
            p.pop("required_visual_unresolved",None)
            p["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Digest-pinned original givens diagram; independent QA pending."
    return True

_PAIR_35=('3323409db8f056466a3860eba12565a7aad8db2ca63802401e49235ad1a2026b','068edfb337f7ee2b6724adce7084a8ab0402c9a59508a112ace5b462feb3525e')
STEMS_35={4: "甲、乙、丙三點不共線，甲到乙2.5公尺、乙到丙6.8公尺；若丙到甲距離為整數，可能是哪些整數？",5: "如圖，四邊形 ABCD 中 AB=14、BC=16、AD=14、CD=19。若 AC 為整數，求 AC 最大值。",6: "如圖，四邊形 ABCD 中 AB=12、BC=6、CD=10、AD=7。若 AC 為整數，求 AC 最大值、最小值。",7: "如圖，△ABC 中 AB=14、AC=19。(1) 比較∠B 與∠C。(2) 若 AH⊥BC 且 H 在 BC 上，比較∠BAH 與∠CAH。",8: "△ABC 中 AB=BC，AC 最短。比較：(1) ∠C 與∠A。(2) ∠B 與∠C。",9: "如圖，ABCD、AEFG 皆為正方形，E 在 BC 上，連接 BG，比較∠1 與∠2。",10: "如圖，正方形 ABCD 中 E 在 AD 上，比較∠1 與∠2。",11: "如圖，△ABC 為等腰三角形，AB=AC，∠A=62°，比較 AB 與 BC。",13: "如圖，△OAB 與△OBC 中，∠A=70°、∠1=60°、∠2=60°、∠3=65°。OA、OB、OC 哪一條最長？",14: "如圖，四邊形 ABCD 中各角度數如圖，判斷 DA、DB、DC 大小關係。",15: "下列各組數是否可以構成直角△ABC？如果可以，寫出哪個角是直角。(1) AB=7、BC=25、CA=24。(2) AB=5、BC=2、CA=\\(\\sqrt{28}\\)。",16: "三角形三邊長5、x、8，則3<x<13。判斷是否正確。",17: "若等腰三角形三邊長8、4、x，則 x=4 或 x=8。判斷是否正確。",18: "△ABC 中若∠B=∠C，則 AB=AC。判斷是否正確。",19: "△ABC 與△PQR 中若 AB>PQ，則∠C>∠R。判斷是否正確。",20: "6、12、15 為直角三角形三邊長。判斷是否正確。",21: "下列各組長度哪些可構成三角形？哪些恰為直角三角形？(1) 2、3、4。(2) 4、6、10。(3) 1/2、3/5、1。(4) 1、\\(\\sqrt{8}\\)、3。",23: "△ABC 中 AB=5、BC=6、CA=7，求最大的角、最小的角並說明理由。",25: "△ABC 中∠A=50°、∠B=60°，求最長的邊、最短的邊並說明理由。",26: "如圖，△ABC 中以 B 為圓心、AB 為半徑畫弧交 BC 於 P；以 C 為圓心、AC 為半徑畫弧交 BC 於 Q。若∠B>∠C，比較 AP 與 AQ。",27: "如圖，四邊形 ABCD 中 E、F 分別在 BC、CD 上，∠AEB=∠AFD=90°，AE=9、AF=10。甲：因兩直角相等，依等角對等邊得 AB=AD。乙：因 AF>AE，依大邊對大角得∠D>∠B。分別判斷是否正確並說明理由。"}
CROPS_35={4: [[359,426,537,484]],5: [[426,89,538,194]],6: [[434,440,558,529]],7: [[422,111,547,184]],9: [[406,91,531,219]],10: [[419,423,529,530]],11: [[439,93,529,171]],13: [[424,90,546,186]],14: [[396,453,558,563]],26: [[434,229,544,314]],27: [[421,434,544,508]]}
def repair_35_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_35:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=27 or by[27]["pdf_page"]!=15:raise ValueError("kx2down_35_parent_layout_changed")
    for n,stem in STEMS_35.items():by[n]["student_stem"]=stem
    for n in range(16,21):by[n]["verified_word_task_range"]=[139,140]
    by[26]["verified_word_assessment_range"]=[177,184]
    by[27]["verified_word_assessment_range"]=[184,194]
    for n,boxes in CROPS_35.items():
        p=by[n];p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":"source_triangle_side_angle"} for bbox in boxes];p.pop("required_visual_unresolved",None)
    return True

def finalize_35_visuals(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_35:return False
    import fitz
    with fitz.open(pdf) as d:
        for p in parents:
            n=p["ordinal"]
            if n not in CROPS_35:continue
            page=d[p["pdf_page"]-1]
            for bbox in CROPS_35[n]:
                box=fitz.Rect(bbox)
                if not page.rect.contains(box) or box.is_empty:raise ValueError("kx2down_35_crop_outside_page")
            p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":"source_triangle_side_angle"} for bbox in CROPS_35[n]]
            p.pop("required_visual_unresolved",None)
            p["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Digest-pinned original givens diagram; independent QA pending."
    return True

_PAIR_41=('26647ba71ed806c05c458939f466d678db14d98579be03c57af8a2de503d8307','d05552c703b4b16a361cc9e84886cab79a8404eb9e8ece922a18ddbf17f3abfd')
STEMS_41={1: "下列各圖中，兩條直線互相平行的畫○，互相垂直的打√，都不是的打×。(1)(2)(3) 如圖。",2: "下列性質可以是哪些四邊形？a.正方形 b.長方形 c.菱形 d.平行四邊形。(1) 四條邊等長。(2) 兩雙對邊互相平行。(3) 四個角都是直角。",4: "如圖，L//M，A、B、C 在 L 上，D、E 在 M 上。△ADE、△BDE、△CDE 中哪個面積最大？",5: "如圖，L 是 L1 與 L2 的截線。(1) ∠1 的同位角。(2) ∠4 的內錯角。(3) ∠7 的同側內角。",6: "如圖7-1，利用∠2=∠6 說明同位角∠1與∠5、∠3與∠7、∠4與∠8 度數相等。",7: "如圖，L1//L2，∠2=70°，求其餘七個截角度數。",8: "如圖，L1//L2，∠1=60°，求∠2、∠3。",9: "如圖，L1//L2，M、N 為兩平行線截線，N⊥L2。依圖示度數求∠1、∠2、∠3、∠4。",10: "如圖，L1//L2，M、N 是截線，∠2=108°、∠4=81°，求∠1、∠3、∠5。",11: "如圖，L1//L2、M1//M2，求∠1、∠2。",12: "如圖，L1//L2、M1//M2，求∠1、∠2。",13: "如圖，L1//L2，∠1=50°、∠2=60°，求∠ABC。",14: "如圖，L1//L2，∠1=135°、∠2=55°，求∠ABC。",15: "如圖，直線 M 截 L1、L2。分別判斷下列條件能否使 L1//L2：(1) ∠4=136°、∠6=44°。(2) ∠3=61°、∠6=62°。(3) ∠1=152°、∠7=28°。",16: "如圖，AB//CD，EF 與 GH 是一組內錯角的角平分線。EF 與 GH 互相平行嗎？為什麼？",17: "如圖，AB//CD，EF 與 GH 是一組同位角的角平分線。EF 與 GH 互相平行嗎？為什麼？",18: "如圖示方法一，將三角板直角一邊貼齊 L，直尺貼齊另一邊並固定，滑動三角板至 P，通過 P 作 M。說明 M//L 理由。",19: "如圖示方法二，經 P 作截線 K，與 L 交於 A。在 P 複製同位角，延長另一邊得 M。說明 M//L 理由。",20: "如圖，已知△ABC，利用尺規作過 A 且與 BC 平行的直線。",21: "在一平面上，兩相異直線若有共同的垂直線，則兩直線互相垂直。判斷是否正確。",22: "在一平面上，與一直線距離為5的平行線有2條。判斷是否正確。",23: "如圖，L1//L2，L 是截線，∠1=88°。判斷是否正確。",24: "如圖，L 是 L1、L2 的截線。判斷 L1、L2 是否平行。",25: "如圖，L//M，∠1=(2x+5)°、∠2=(4x-5)°，求 x。",26: "如圖，L//M，∠APB=82°、∠1=28°，求∠2。",27: "如圖，∠1=127°、∠2=55°、∠3=53°。(1) L1 與 L2 是否平行？為什麼？(2) L3 與 L4 是否平行？為什麼？(3) 求∠4。",28: "如圖，AB//CD，同側內角∠BGH、∠DHG 的角平分線交於 I。求∠GIH。",29: "如圖，△ABC，P 為 AB 上一點。利用尺規在 AC 上找 Q，使 PQ//BC。",30: "如圖，四邊形 ABCD 四個內角不等。甲：延長 AB 作 L，沿 L 將 ABCD 平移得 A'B'C'D'，則 AD//A'D'。乙：以 L 為軸翻轉得 ABC'D'，則 AD//BC'。分別判斷並說明理由。"}
CROPS_41={1: [[2, [304, 369, 528, 449]]], 4: [[4, [388, 424, 556, 499]]], 5: [[6, [416, 574, 556, 669]]], 6: [[7, [414, 436, 521, 557]]], 7: [[9, [423, 91, 531, 178]]], 8: [[9, [441, 448, 543, 542]]], 9: [[10, [433, 91, 547, 174]]], 10: [[10, [454, 405, 556, 488]]], 11: [[11, [440, 94, 528, 178]]], 12: [[11, [428, 339, 540, 444]]], 13: [[12, [421, 94, 543, 181]]], 14: [[12, [419, 551, 543, 636]]], 15: [[14, [424, 532, 545, 619]]], 16: [[15, [414, 93, 527, 165]]], 17: [[15, [427, 379, 532, 477]]], 18: [[16, [144, 248, 556, 580]]], 19: [[17, [127, 78, 551, 288]]], 20: [[17, [158, 521, 346, 645]]], 23: [[18, [443, 426, 514, 479]]], 24: [[18, [443, 588, 513, 647]]], 25: [[19, [398, 108, 525, 195]]], 26: [[19, [392, 301, 524, 395]]], 27: [[19, [413, 504, 526, 596]]], 28: [[20, [410, 116, 528, 219]]], 29: [[20, [380, 249, 548, 409]]], 30: [[20, [489, 433, 529, 484]], [20, [236, 504, 288, 596]], [20, [416, 504, 489, 571]]]}
def repair_41_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_41:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=30 or by[30]["pdf_page"]!=20:raise ValueError("kx2down_41_parent_layout_changed")
    for n,stem in STEMS_41.items():by[n]["student_stem"]=stem
    for n in (1,2):by[n]["verified_word_pretest_range"]=[7,8]
    for n,lo,hi in ((25,204,210),(26,211,216),(27,217,227),(28,229,234),(29,235,238),(30,244,251)):
        by[n]["verified_word_assessment_range"]=[lo,hi]
    for n,boxes in CROPS_41.items():
        p=by[n];p["vector_figure_candidates"]=[{"pdf_page":page,"crop_bbox":list(bbox),"verified":False,"kind":"source_parallel_line_geometry"} for page,bbox in boxes];p.pop("required_visual_unresolved",None)
    return True

def finalize_41_visuals(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_41:return False
    import fitz
    with fitz.open(pdf) as d:
        for p in parents:
            n=p["ordinal"]
            if n not in CROPS_41:continue
            for page,bbox in CROPS_41[n]:
                box=fitz.Rect(bbox)
                if not d[page-1].rect.contains(box) or box.is_empty:raise ValueError("kx2down_41_crop_outside_page")
            p["vector_figure_candidates"]=[{"pdf_page":page,"crop_bbox":list(bbox),"verified":False,"kind":"source_parallel_line_geometry"} for page,bbox in CROPS_41[n]]
            p.pop("required_visual_unresolved",None)
            p["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Digest-pinned original diagram or referenced construction, including figure 7-1 on prior page; independent QA pending."
    return True

_PAIR_42=('80f47aca0996c8c9935c0b57dd435285f9de7e5064095aecfa808684fa31624b','400feecc6639f9a71ecb12ad5b1858cddd6ac805bed731fd5d310af19f0346b7')
STEMS_42={1: "如圖，平行四邊形 ABCD 中，∠B=(x+25)°、∠D=(3x-15)°，求∠C。",2: "如圖所示建築形狀為平行四邊形 ABCD，∠C=24°，求其他三個內角。",3: "如圖，平行四邊形 ABCD 周長36公分，BC=2CD，求四邊長。",4: "平行四邊形 ABCD 中，AB 比 BC 的2倍多5公分、CD 比 AD 的3倍少6公分，求周長。",5: "如圖，平行四邊形 ABCD 的 AC 與 BD 互相垂直，OA=3公分、OB=4公分。(1) 求兩對角線長度和。(2) 求面積。",6: "如圖，平行四邊形 ABCD 的 AC 與 BD 互相垂直，BC=13公分、BD=24公分。(1) 求 AC。(2) 求面積。",7: "如圖，四邊形 ABCD 中，∠A=∠C 且∠B=∠D，是否為平行四邊形？",8: "四個四邊形的內角依 A、B、C、D 順序如下，哪些為平行四邊形？甲120°、60°、60°、120°；乙70°、110°、70°、110°；丙89°、89°、91°、91°；丁90°、90°、90°、90°。",9: "如圖，四邊形 ABCD 中，AB=CD、AD=BC，是否為平行四邊形？",10: "四個四邊形邊長依 AB、BC、CD、DA 順序如下，哪些為平行四邊形？甲4、4、4、4；乙1、2、3、4；丙2、2、3、3；丁2、3、2、3（公分）。",11: "如圖，四邊形 ABCD 中，AD//BC 且 AD=BC，是否為平行四邊形？",12: "如圖，L//M，A、B 在 M 上，C 在 L 上。在 L 找 D 使四點成為平行四邊形頂點，標示兩個符合條件的位置。",13: "如圖，四邊形 ABCD 對角線 AC 與 BD 交於 O，OA=OC、OB=OD，是否為平行四邊形？",14: "如圖，兩根不同長度的筷子中點對齊，連接四端點所得四邊形是否為平行四邊形？說明理由。",15: "如圖，已知 A、B、C 三點。作 BA、BC；分別以 A、C 為圓心，BC、AB 為半徑畫弧交於 D，連接 AD、CD。依何判別性質知 ABCD 為平行四邊形？",16: "如圖，已知 A、B、C 三點。作 BA、BC；過 C 作 CE 使∠1=∠ABC；以 C 為圓心、AB 為半徑畫弧交 CE 於 D，連接 AD。依何判別性質知 ABCD 為平行四邊形？",17: "若四邊形 ABCD 為平行四邊形，兩雙對邊分別平行。判斷是否正確。",18: "若四邊形 ABCD 為平行四邊形，其對角線 AC 與 BD 必相等。判斷是否正確。",19: "如圖，平行四邊形 ABCD 中 AC 與 BD 交於 O，面積24，則△BOC 面積4。判斷是否正確。",20: "長度3、5、3、5公分的四條線段可構成平行四邊形。判斷是否正確。",21: "平行四邊形 ABCD 中∠A+3∠C=120°，求∠B。",22: "平行四邊形 ABCD 周長40公分，AB 比 BC 多4公分，求四邊長。",23: "如圖，ABCE 與 ACDE 皆為平行四邊形，∠1=60°、∠2=35°，求∠D。",24: "如圖，利用平行四邊形創造立體視覺效果。∠1=60°、∠2=130°，求∠3。",25: "如圖，平行四邊形 ABCD 中 E 為 AD 中點、F 為 BC 中點。(1) 說明 AFCE 為平行四邊形。(2) AFCE 面積為 ABCD 面積多少倍？",26: "如圖，平行四邊形 ABCD 中 O 為對角線交點，P、Q、R、S 分別為 OA、OB、OC、OD 中點。說明 PQRS 為平行四邊形。",27: "判斷以下兩個平行四邊形判別說法，並說明理由。甲：四邊形 ABCD 中，若∠A=∠B 且 AB=CD，則必為平行四邊形。乙：若∠A 與∠B 互補且∠B=∠D，則必為平行四邊形。"}
CROPS_42={1: [[403, 93, 543, 156]], 2: [[270, 522, 448, 624]], 3: [[413, 304, 531, 360]], 5: [[432, 93, 531, 169]], 6: [[410, 396, 543, 466]], 7: [[433, 215, 545, 281]], 9: [[407, 125, 535, 199]], 11: [[423, 121, 549, 198]], 12: [[389, 534, 554, 641]], 13: [[402, 122, 533, 193]], 14: [[441, 437, 543, 498]], 15: [[437, 122, 543, 197]], 16: [[446, 408, 554, 506]], 19: [[403, 437, 476, 489]], 23: [[444, 383, 546, 473]], 24: [[443, 531, 550, 671]], 25: [[394, 113, 528, 194]], 26: [[391, 291, 526, 368]], 27: [[47, 518, 503, 598]]}
def repair_42_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_42:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=27 or by[27]["pdf_page"]!=13:raise ValueError("kx2down_42_parent_layout_changed")
    for n,stem in STEMS_42.items():by[n]["student_stem"]=stem
    for n in range(17,21):by[n]["verified_word_task_range"]=[120,121]
    for n,lo,hi in ((21,125,129),(22,130,135),(23,136,142),(24,143,148),(25,150,159),(26,159,164),(27,166,176)):
        by[n]["verified_word_assessment_range"]=[lo,hi]
    for n,boxes in CROPS_42.items():
        p=by[n];p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":"source_parallelogram_geometry"} for bbox in boxes];p.pop("required_visual_unresolved",None)
    return True

def finalize_42_visuals(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_42:return False
    import fitz
    with fitz.open(pdf) as d:
        for p in parents:
            n=p["ordinal"]
            if n not in CROPS_42:continue
            page=d[p["pdf_page"]-1]
            for bbox in CROPS_42[n]:
                box=fitz.Rect(bbox)
                if not page.rect.contains(box) or box.is_empty:raise ValueError("kx2down_42_crop_outside_page")
            p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":"source_parallelogram_geometry"} for bbox in CROPS_42[n]]
            p.pop("required_visual_unresolved",None)
            p["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Digest-pinned original diagram, independent QA pending."
    return True

_PAIR_43=('4809baf28db8e1c9a34a5ae1ed0c7be68406f34215e3c8fbda3f34efe959f5a3','0b91753be21c3fbc43bb9c65bbe15f4f271961d5c5cab5c3fd5ec11c438a7d31')
STEMS_43={1: "如圖，長方形 ABCD 中 CD=12、BC=16。(1) 求 BD。(2) 求 CO。",2: "如圖，長方形 ABCD 中 BC=8cm、CD=6cm，求△BOC 周長、面積。",3: "如圖，四邊形 ABCD 中 AC=BD，O 為 AC、BD 的中點，是否為長方形？",4: "如圖，L1、L2 相交於 P，以 P 為圓心畫圓，圓與 L1 交於 A、C，與 L2 交於 B、D。說明 ABCD 為長方形的理由。",5: "長方形兩對角線相等，兩對角線相等的四邊形一定是長方形嗎？說明理由。",6: "如圖，菱形 ABCD 中∠BAO=30°、AB=12。(1) 求∠ABO。(2) 求兩對角線長之和。",7: "如圖，四邊形 ABCD 中 AC 與 BD 交於 O，OA=OC、OB=OD、AC⊥BD，是否為菱形？",8: "如圖，L1⊥L2 於 Q。在 L1 取 A、C，使 AQ=CQ；在 L2 取 B、D，使 BQ=DQ。說明 ABCD 為菱形的理由。",9: "菱形兩對角線互相垂直，兩對角線互相垂直的四邊形一定是菱形嗎？說明理由。",10: "如圖，長方形 ABCD 色紙 AD=16公分、AB=20公分，連接各邊中點剪去四角，剩下菱形 EFGH，求周長與面積。",11: "如圖，箏形 ABCD，AB=AD=\\(10\\sqrt{2}\\)，BC=CD=\\(10\\sqrt{5}\\)，∠BAD=90°，兩根竹棍固定於對角線。(1) 求∠1。(2) 求兩對角線長。",12: "箏形是兩雙鄰邊分別等長的四邊形，箏形是否必為平行四邊形？說明理由。",13: "如圖，四邊形 ABCD 中 AC、BD 交於 O，若 BD 垂直平分 AC，ABCD 是否為箏形？",14: "如圖，L1⊥L2 於 Q。在 L1 取 A、C 使 AQ=CQ，在 L2 取 B、D 使 B、D 在 L1 兩側。說明 ABCD 為箏形的理由。",15: "如圖，O 為正方形 ABCD 對角線交點，BD=6，求周長與面積。",16: "正方形 ABCD 中 A、C 坐標分別為(5,3)、(1,3)，求 B、D 兩點坐標。",17: "如圖，梯形 ABCD 中 AD//BC，E、F、G 四等分 AB，H、I、J 四等分 DC，AD=10cm、BC=30cm，求 EH、FI、GJ 長度。",18: "如圖，梯形 ABCD 中 AD//BC，EF 為兩腰中點連線段。AD=5cm、EF=10cm、高8cm。(1) 求 BC。(2) 求面積。",20: "如圖，等腰梯形 ABCD 中 AD//BC，∠A+∠D=260°，求∠B。",21: "如圖，等腰梯形 ABCD 中 AD//BC，A、D 到 BC 的垂足為 P、Q，AD=7、BC=9、AP=DQ=6，求對角線長。",22: "如圖，等腰梯形 ABCD 中 AD//BC，AD=5cm、BC=15cm、∠B=45°，求 AC 長。",23: "如圖，梯形 ABCD 中 AD//BC，若∠ABC=∠DCB，則是否為等腰梯形？",24: "四個四邊形的內角依 A、B、C、D 順序如下，哪些為等腰梯形 ABCD？甲60°、120°、120°、60°；乙70°、110°、70°、110°；丙100°、80°、80°、100°；丁130°、50°、130°、50°。",25: "箏形 ABCD 的對角線 AC 與 BD 必互相垂直平分。判斷是否正確。",26: "菱形兩條對角線長6、8，面積48。判斷是否正確。",27: "梯形面積20、高5，兩腰中點連線段長4。判斷是否正確。",28: "四邊都相等的四邊形必為正方形。判斷是否正確。",29: "如圖，長方形 ABCD 中 AB=6cm、BC=10cm，求兩對角線長度之和。",30: "如圖，菱形 ABCD 對角線 AC、BD 交於 O，BC=25、AC=14，求 BD。",32: "判斷下列四邊形的對角線是否必定相互平分、相互垂直、等長：平行四邊形、長方形、菱形、箏形、正方形、等腰梯形。",33: "四邊形 ABCD 的 AC、BD 交於 O。條件(A) AC⊥BD；(B) AC=BD；(C) AO=CO 且 BO=DO。分別選出構成菱形、長方形、正方形、平行四邊形所需最少條件。",34: "如圖，梯形 ABCD 中 AD//BC、AB≠CD，畫一線段使兩部分面積相等。甲：連接 AD、BC 的中點 E、F；乙：作 BC 中垂線與 AD、BC 交於 P、Q，連接 PQ。分別判斷是否符合並說明理由。"}
CROPS_43={1: [[421, 93, 531, 166]], 2: [[437, 370, 531, 453]], 3: [[396, 149, 545, 211]], 4: [[417, 586, 559, 664]], 6: [[464, 441, 543, 557]], 7: [[450, 93, 543, 165]], 8: [[428, 375, 557, 459]], 10: [[446, 371, 543, 488]], 11: [[468, 304, 558, 436]], 13: [[420, 146, 533, 266]], 14: [[415, 389, 543, 478]], 15: [[439, 263, 541, 353]], 17: [[431, 343, 558, 435]], 18: [[414, 311, 538, 385]], 20: [[426, 573, 542, 644]], 21: [[428, 88, 548, 188]], 22: [[409, 390, 557, 469]], 23: [[410, 147, 524, 235]], 29: [[411, 108, 529, 193]], 30: [[366, 311, 526, 379]], 32: [[93, 128, 543, 273]], 34: [[453, 444, 546, 505]]}
def repair_43_layout(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_43:return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=34 or by[34]["pdf_page"]!=19:raise ValueError("kx2down_43_parent_layout_changed")
    for n,stem in STEMS_43.items():by[n]["student_stem"]=stem
    for n,lo,hi in ((29,187,191),(30,194,199),(31,202,207),(32,209,211),(33,212,216),(34,218,227)):
        by[n]["verified_word_assessment_range"]=[lo,hi]
    for n,boxes in CROPS_43.items():
        p=by[n];p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":"source_special_quadrilateral_geometry"} for bbox in boxes];p.pop("required_visual_unresolved",None)
    return True

def finalize_43_visuals(docx,pdf,parents):
    if (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())!=_PAIR_43:return False
    import fitz
    with fitz.open(pdf) as d:
        for p in parents:
            n=p["ordinal"]
            if n not in CROPS_43:continue
            page=d[p["pdf_page"]-1]
            for bbox in CROPS_43[n]:
                box=fitz.Rect(bbox)
                if not page.rect.contains(box) or box.is_empty:raise ValueError("kx2down_43_crop_outside_page")
            p["vector_figure_candidates"]=[{"pdf_page":p["pdf_page"],"crop_bbox":list(bbox),"verified":False,"kind":"source_special_quadrilateral_geometry"} for bbox in CROPS_43[n]]
            p.pop("required_visual_unresolved",None)
            p["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Digest-pinned original diagram or blank property table; independent QA pending."
    return True
