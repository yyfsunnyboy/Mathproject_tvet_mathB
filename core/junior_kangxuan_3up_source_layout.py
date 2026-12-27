"""Exact-source fifth-book layout repairs. Real PDF pixels and Word markers only."""
from hashlib import sha256

_PAIR_11=('660308690a6fb5e484d1d085c41ea2bb2f41590e7b84c7dfb213aa508524c297', '93b386f682e8e72217c9a683b6ad799aee00f88fa6300f3331dadfb7aa4f26b2')
_PAIR_21=('a291cb54c21467e1494024f8344ad5b747310f5d759e96f98e5ea093a87ac2f3', 'ab0196eedb4dabe935c1ee268f7398067b2d9016df1d5b6ad95d3990cd03c76b')
_STEMS_11={
14:"小翊、小靖和小妍去餐廳吃飯共付了690元，且三人所付金額的比為9:6:8，則三人分別付了多少元？",
16:"如右圖，小翊拿了一根竹竿和一支掃把，並將其綁在一起，形成一根220公分的長掃把，用來打掃教室的天花板，其中BC為竹竿與掃把綁在一起的部分。若竹竿的AB:BC=5:2，掃把的BC:CD=1:2，則竹竿和掃把的長度分別為多少公分？",
17:"如右圖，小妍練習踩高蹺，將兩根高蹺綁在腿上。已知小妍踩在高蹺上時高200公分，若身高的AB:BC=2:1，高蹺的BC:CD=1:1，則他原來的身高為多少公分？",
18:"「若x:y:z=5:2:4，則x=5、y=2、z=4」這個說法是否正確？",
19:"「若x:y:z=1:2:3，則x:y:z=3:6:9」這個說法是否正確？",
20:"「若x:y=2:3，y:z=3:5，則x:y:z=2:3:5」這個說法是否正確？",
21:"「若x:y:z=2:5:1，則2x=5y=z」這個說法是否正確？",
27:"如右圖，某摺疊傘傘柄伸長(AD)可達50公分，此時傘柄重疊的長度為BC，且AB:BC=9:2，BC:CD=1:7。若將摺疊傘傘柄縮至最短，使B點落在A點上，D點落在D'點上，此時摺疊傘傘柄的長度AD'為多少公分？",
28:"小翊和小美對於「若x、y、z皆不為0，且2x=3y=4z」說法如下。判斷他們的說法是否正確，並說明你的理由。\n小翊：由2x=3y=4z可推得x/2=y/3=z/4。\n小美：由2x=3y=4z可推得x:y:z=4:3:2。"
}
_CROPS_11={16:(13,(451,2,557,213)),17:(13,(456,506,550,691)),27:(16,(388,335,556,426)),28:(16,(54,521,548,588))}

def _matches(docx,pdf,pins):
    return (sha256(docx.read_bytes()).hexdigest(),sha256(pdf.read_bytes()).hexdigest())==pins

def repair_11_layout(docx,pdf,parents):
    if not _matches(docx,pdf,_PAIR_11):return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=28 or by[14]["pdf_page"]!=12 or by[28]["pdf_page"]!=16:raise ValueError("kx3up_11_parent_layout_changed")
    for n,stem in _STEMS_11.items():by[n]["student_stem"]=stem
    for n,(page,bbox) in _CROPS_11.items():
        if by[n]["pdf_page"]!=page:raise ValueError("kx3up_11_page_changed")
        by[n]["vector_figure_candidates"]=[dict(pdf_page=page,crop_bbox=list(bbox),verified=False,kind="source_ratio_figure")]
        by[n].pop("required_visual_unresolved",None)
    return True

def finalize_11_visuals(docx,pdf,parents):
    if not _matches(docx,pdf,_PAIR_11):return False
    import fitz
    with fitz.open(pdf) as d:
        for row in parents:
            n=row["ordinal"]
            if n not in _CROPS_11:continue
            pg,bbox=_CROPS_11[n]
            rect=fitz.Rect(bbox)
            if rect.is_empty or not d[pg-1].rect.contains(rect):raise ValueError("kx3up_11_invalid_crop")
            row["vector_figure_candidates"]=[dict(pdf_page=pg,crop_bbox=list(bbox),verified=False,kind="source_ratio_figure")]
            row.pop("required_visual_unresolved",None)
            row["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Digest-pinned real student page and manually inspected bounds; independent content QA pending."
    return True

def reconcile_21_markers(docx,pdf,markers):
    if not _matches(docx,pdf,_PAIR_21):return False
    from zipfile import ZipFile
    from lxml import etree
    ns={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main","r":"http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
    with ZipFile(docx) as ar:body=etree.fromstring(ar.read("word/document.xml")).find("w:body",ns)
    refs=body[199].xpath(".//@r:embed",namespaces=ns)
    prompt="".join(body[200].xpath(".//w:t/text()",namespaces=ns))
    if len(markers)!=22 or set(refs)!={"rId170","rId36"} or "利用尺規作圖找出此圓的圓心" not in prompt or not any(m.get("label_image_relationship")=="rId36" for m in markers) or any(m["body_index"]==199 for m in markers):
        raise ValueError("kx3up_21_word_marker_evidence_changed")
    markers.append({"body_index":199,"kind":"in_class_practice","label_image_relationship":"rId36","marker_basis":"verified_same_practice_label_plus_qr_at_body199","table_activity_cues":[]})
    markers.sort(key=lambda m:m["body_index"])
    return True

_PAIR_12=('79c6dc37f0ac4c1c4f06d9e65ddc63dc4f20e25d1482b6fa41bf1ad9ad3b1d53','7a5037820f14164b4a32831e2499dd2264ea735b237a1d06453f8b2bcf54622d')
# Exact student-page figure bounds, measured on 1.7x source render.
_CROPS_12_PX={
1:(2,(718,152,930,340)),2:(2,(681,789,933,989)),
3:(5,(673,152,913,325)),4:(5,(656,628,913,796)),
5:(7,(715,152,898,381)),6:(7,(608,786,921,941)),
7:(8,(734,981,947,1109)),8:(10,(741,591,926,752)),
9:(10,(742,969,951,1193)),10:(11,(671,626,927,777)),
11:(12,(697,836,950,1001)),12:(13,(692,154,902,313)),
13:(13,(701,723,908,931)),14:(14,(674,266,925,299)),
15:(14,(624,955,920,987)),16:(16,(733,333,862,427)),
19:(16,(688,946,931,1073)),20:(17,(675,183,925,369)),
21:(17,(746,641,926,855)),22:(18,(765,179,954,334)),
23:(18,(649,474,955,624)),24:(18,(729,781,956,953)),
25:(19,(101,259,370,292)),26:(19,(739,544,926,691))}
_STEMS_12={
1:"如右圖，△ABC 中，D 為 AB 上一點，且 AD=3、DB=5，則：(1) △ADC 面積：△DBC 面積為何？ (2) △DBC 面積：△ABC 面積為何？",
2:"如右圖，在梯形 ABCD 中，AD // BC，且 AD=7、BC=12。若 M 為 BC 的中點，則 △ABM 面積：△AMD 面積：△DMC 面積為何？",
3:"如右圖，△ABC 中，D、E 分別為 AB、AC 上一點，且 DE // BC。若 AD=6、DB=9、AE=4，則 EC 的長度為何？",
4:"如右圖，△ABC 中，D 點在 AB 上，過 D 點作 BC 的平行線，交 AC 於 E 點。若 AB=12、AC=18、AD=6，則 AE、EC 的長度分別為何？",
5:"如右圖，△ABC 中，D、E 分別為 AB、AC 上一點，且 DE // BC。已知 DE=3、DB=4、BC=5，則 AD 的長度為何？",
6:"如右圖，△ABC 中，已知 D、E 兩點把 AB 分成三等分，且 F、G 兩點在 AC 上。若 DF // EG // BC、BC=12，則 DF、EG 的長度各為何？",
7:"如右圖，若 AE=2、AD=EC=4、DB=8，且 ∠B=30°，則 ∠ADE 的度數為何？",
8:"如右圖，△ABC 中，D、E 分別為 AB、AC 的中點，若 AD=DE=4，則 AB+BC 為何？",
9:"如右圖，△ABC 中，D、E 分別為 AB、AC 的中點，若 AB=6、BC=4，則 AD-DE 為何？",
10:"如右圖，△ABC 中，D、E 分別為 AB、AC 上一點，DE // BC，且 AC=17、BC=15、AD=DB=4，求 AE 與 DE 的長度。",
11:"如右圖，AD // BE // CF，直線 M1 與 M2 為截線。若 AB=x+1、BC=3x-1、DE=5、EF=10，則 x 的值為多少？",
12:"如右圖，四邊形 ABCD 中，E、F 分別為 AB、CD 上一點，且 AD // EF // BC。若 AE:EB=1:2，且 AD=6、BC=12，則 EF 的長度為何？",
13:"如右圖，四邊形 ABCD 中，E、F、N 分別為 AB、CD、BC 上一點，DN 交 EF 於 M 點，且 AD // EF // BC、AB // DN。若 AE:EB=3:5、AD=6、BC=10，則 EF 的長度為多少？",
14:"已知 AB，利用尺規作圖在 AB 上找到一點 C，使得 AC:CB=1:2。",
15:"已知 AB，利用尺規作圖在 AB 上找到一點 D，使得 AD:DB=2:3。",
16:"「如下圖，若 AD // BC，則 △ABD 面積：△ABC 面積=AD:BC」這個說法是否正確？",
17:"「△ABC 中，D、E 分別為 AB、AC 上一點，當 DE:BC=AD:AB 時，則 DE // BC」這個說法是否正確？",
18:"「△ABC 中，D、E 分別為 AB、AC 的中點，則 BC=\\(\\frac{1}{2}\\)DE」這個說法是否正確？",
19:"「如下圖，若 L1 // L2 // L3 且 AB=1、BC=2、DE=2，則 EF=3」這個說法是否正確？",
20:"如右圖，平行四邊形 ABCD 中，E、F 將 BC 三等分，G、H、I 將 AD 四等分，則 △HBF 面積：△EGI 面積為何？",
21:"如右圖，△ABC 中，D、F 兩點在 AB 上，E、G 兩點在 AC 上，且 DE // FG // BC。若 AD:DF:FB=1:2:3、BC=10 cm、AC=15 cm，則：(1) EG=? (2) DE=? (3) FG=?",
22:"如右圖，△ABC 中，D、E 分別為 AB、AC 的中點，若 AB=8、BC=10、AC=12，則 △ADE 的周長為多少？",
23:"如右圖，L1 // L2 // L3，M1 與 M2 為截線，若 AC=4、CE=4x+2、BD=3x+3、DF=9，則 x 的值為多少？",
24:"如右圖，四邊形 ABCD 中，AD // BC，且 AC、BD 相交於 G 點，過 G 點作一直線交 AB 於 E 點、交 CD 於 F 點，且 EF // BC。已知 AE:EB=2:3、BC=15，回答下列問題：(1) AD=? (2) EF=?",
25:"已知 AB，利用尺規作圖在 AB 上找到一點 C，使得 AC:AB=3:5。",
26:"小妍計算下列題目：「如右圖，已知 L1 // L2 // L3，且 M1 與 M2 為截線，若 AB=2、BC=AD=3、BE=4，則 CF 的值為何？」她的解法為：因 L1 // L2 // L3，故 AB:AC=BE:CF。又 AB:AC=AB:(AB+BC)=2:5，所以 BE:CF=2:5=4:10，故 CF=10。判斷解法是否正確，若不正確，找出開始錯誤處並求正確值。"
}
_RANGES_12={20:(221,228),21:(229,233),22:(234,239),23:(240,247),24:(248,251),25:(252,260),26:(261,274)}
def repair_12_layout(docx,pdf,parents):
    if not _matches(docx,pdf,_PAIR_12):return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=26 or by[10]["pdf_page"]!=11 or by[26]["pdf_page"]!=19:raise ValueError("kx3up_12_parent_layout_changed")
    for n,stem in _STEMS_12.items():by[n]["student_stem"]=stem
    for n,span in _RANGES_12.items():by[n]["verified_word_assessment_range"]=list(span)
    for n,(page,px) in _CROPS_12_PX.items():
        if by[n]["pdf_page"]!=page:raise ValueError("kx3up_12_page_changed")
        by[n]["vector_figure_candidates"]=[dict(pdf_page=page,crop_bbox=[x/1.7 for x in px],verified=False,kind="source_geometry_figure")]
        by[n].pop("required_visual_unresolved",None)
    return True
def finalize_12_visuals(docx,pdf,parents):
    if not _matches(docx,pdf,_PAIR_12):return False
    import fitz
    with fitz.open(pdf) as d:
        for row in parents:
            n=row["ordinal"]
            if n not in _CROPS_12_PX:continue
            page,px=_CROPS_12_PX[n]
            bbox=[x/1.7 for x in px]
            if not d[page-1].rect.contains(fitz.Rect(bbox)):raise ValueError("kx3up_12_invalid_crop")
            row["vector_figure_candidates"]=[dict(pdf_page=page,crop_bbox=bbox,verified=False,kind="source_geometry_figure")]
            row.pop("required_visual_unresolved",None)
            row["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Digest-pinned student page, actual geometry and labels; independent QA pending."
    return True

_PAIR_13=('414d0a748a7c735bd4318ba848c5e5157859cd2407a03915bb2b455403dedf5f','e56a649a6c361ab29d29514619e9f837f4f11bfa840b4e5380117b6f43f19cae')
_CROPS_13_PX={1:(3,(694,492,948,684)),2:(6,(682,155,895,342)),3:(8,(807,157,906,251)),5:(10,(685,320,925,633)),7:(11,(751,786,947,925)),8:(12,(623,316,907,439)),9:(12,(619,965,928,1119)),11:(15,(735,153,928,296)),12:(15,(713,687,930,811)),13:(17,(700,153,930,310)),14:(17,(681,633,943,774)),17:(19,(701,303,929,426)),18:(19,(258,910,942,1067)),23:(22,(149,219,559,412)),24:(22,(623,501,930,664)),25:(22,(103,756,734,1061)),26:(23,(744,181,950,349)),27:(23,(791,486,934,646)),28:(23,(189,930,834,1084))}
_STEMS_13={
1:"畫出以 O 為中心，將 AB 縮放 \\(\\frac{1}{2}\\) 倍後的圖形。",
2:"如右圖，O 為 △ABC 外部一點。若 △A'B'C' 是以 O 為中心，將 △ABC 縮放 2 倍後的縮放圖形。試說明：(1) △A'B'C' 與 △ABC 對應邊成比例。(2) △A'B'C' 與 △ABC 對應角相等。",
5:"1. 右圖為甲與乙兩個五邊形，其中 ∠A=∠F、∠B=∠G、∠C=∠H、∠D=∠I、∠E=∠J，且各邊長度如圖所示。(1) 甲與乙的對應邊是否成比例？對應角是否相等？(2) 甲與乙是否相似？\\n2. 多邊形丙、丁都是正多邊形，而且邊數相同。這兩個多邊形會相似嗎？試說明你的理由。",
7:"如右圖，長方形 ABCD 中，AB=6、AD=10，E、F 分別為 AB、CD 的中點，則長方形 ABCD 與長方形 AEFD 是否相似？試說明理由。",
8:"如右圖，四邊形 ABCD～四邊形 EFGH，且 A、B、C、D 的對應點分別為 E、F、G、H。回答：(1) 若 ∠A=90°、∠B=65°、∠C=50°，則 ∠F 及 ∠H 分別為多少度？(2) 若 AB=6、EF=4、BC=10，則 FG=?",
9:"如右圖，五邊形 ABCDE～五邊形 PQRST，且 A、B、C、D、E 的對應點分別為 P、Q、R、S、T。若 ∠R=120°、AB=8.5，且 ST/DE=2，則：(1) ∠C=? (2) PQ=?",
10:"若兩個三角形中，只有一組對應角相等時，則這兩個三角形是否相似？試說明理由。",
11:"如右圖，△ABC 中，D、E 兩點分別為 AB、AC 上的點，且 DE // BC，則：(1) △ADE 與 △ABC 是否相似？試說明理由。(2) 若 AD=DE=6、AE=4、EC=2，則 BC=?",
12:"如右圖，△ABC 中，D、E 兩點分別在 AB、AC 上，若 ∠B=∠AED，則：(1) △ABC 與 △AED 是否相似？試說明理由。(2) 若 AD=2、AE=4、EC=3，則 BD=?",
13:"右圖為剪刀的平面圖，AC 與 ED 相交於 B 點，若 AB=BE=10、CB=BD=5，則：(1) △ABE 與 △CBD 是否相似？試說明理由。(2) 若 CD=3，則 AE=?",
14:"如右圖，AE 與 BD 相交於 C 點，AB=7、BC=3、AC=5、CD=10、CE=6，則：(1) △ABC 與 △DEC 是否相似？試說明理由。(2) DE=?",
17:"四邊形 ABCD 中，AB=3、BC=12、CD=10、AD=5、BD=6，則：(1) △ABD 與 △DBC 是否相似？試說明理由。(2) ∠A 與 △DBC 中哪一個內角相等？",
18:"△ABC 中，已知 AB=2、BC=3、CA=4，則下列各選項中的三角形，哪些與 △ABC 相似？(A) DEF：4、6、5；(B) GHI：4、6、8；(C) JKL：12、6、9。",
19:"「若 ∠A=45°，則 ∠A 縮放 2 倍後得到的 ∠A'=90°」這個說法是否正確？",
20:"「若兩個多邊形對應角相等，則兩個多邊形就一定相似」這個說法是否正確？",
21:"「兩個正五邊形必定相似」這個說法是否正確？",
22:"「若兩個三角形每組對應角都相等，則兩個三角形就一定相似」這個說法是否正確？",
23:"畫出以 O 為中心，將五邊形 ABCDE 縮放 2 倍的圖形。",
24:"如右圖，長方形 ABCD～長方形 EFGH，且 A、B、C、D 的對應點依序為 E、F、G、H，EF=3 公分、EH=6 公分。若 AD 比 EH 多 2 公分，則 AB 比 EF 多幾公分？",
25:"判斷圖中哪些三角形相似，並寫出所依據的相似性質：(1) 甲與哪一個相似？(2) 乙與哪一個相似？(3) 丙與哪一個相似？",
26:"如右圖，長方形 ABCD 中，E 點在 BC 上，AE 與 BD 互相垂直。若 AB=6、AD=8，則：(1) △ABE 與 △DAB 是否相似？試說明理由。(2) BE=?",
27:"如右圖，D、E 兩點分別在 AB、AC 上。若 AD=10、BD=2、AC=15、AE=8、DE=4，則：(1) △ABC 與 △AED 是否相似？試說明理由。(2) BC=?",
28:"小妍和小翊對於「已知 △ABC 中，AC=10、∠A=80°、∠B=70°，作出一個與 △ABC 相似的三角形」的說法如下。小妍：作 △DEF，使 DF=5、∠D=40°、∠E=35°，對應角與對應邊剛好都是 1/2 倍，所以 △DEF 和 △ABC 相似。小翊：作 △DEF，使 DF=5、∠D=80°、∠F=30°，利用 AA 相似性質可知 △DEF 和 △ABC 相似。判斷兩人的說法是否正確並說明理由。"
}
_RANGES_13={23:(230,233),24:(233,239),25:(240,246),26:(246,250),27:(251,255),28:(256,262)}
def repair_13_layout(docx,pdf,parents):
    if not _matches(docx,pdf,_PAIR_13):return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=28 or by[5]["pdf_page"]!=10 or by[28]["pdf_page"]!=23:raise ValueError("kx3up_13_parent_layout_changed")
    for n,stem in _STEMS_13.items():by[n]["student_stem"]=stem
    for n,span in _RANGES_13.items():by[n]["verified_word_assessment_range"]=list(span)
    for n,(page,px) in _CROPS_13_PX.items():
        if by[n]["pdf_page"]!=page:raise ValueError("kx3up_13_page_changed")
        by[n]["vector_figure_candidates"]=[dict(pdf_page=page,crop_bbox=[x/1.7 for x in px],verified=False,kind="source_similarity_figure")]
        by[n].pop("required_visual_unresolved",None)
    return True
def finalize_13_visuals(docx,pdf,parents):
    if not _matches(docx,pdf,_PAIR_13):return False
    import fitz
    with fitz.open(pdf) as d:
        for row in parents:
            n=row["ordinal"]
            if n not in _CROPS_13_PX:continue
            page,px=_CROPS_13_PX[n]; bbox=[x/1.7 for x in px]
            if not d[page-1].rect.contains(fitz.Rect(bbox)):raise ValueError("kx3up_13_invalid_crop")
            row["vector_figure_candidates"]=[dict(pdf_page=page,crop_bbox=bbox,verified=False,kind="source_similarity_figure")]
            row.pop("required_visual_unresolved",None)
            row["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Digest-pinned actual student figures; independent QA pending."
    return True

_PAIR_14=('b7ed73b2d78dff5d0a5de1f6bcecba094ca0866ae1f4dd29acb74592c71ffe55','76737bb9f8a98cd1b764de73ddc07684866a8aa9ff52d68e3e7980b5510fb4ad')
_CROPS_14_PX={3:(3,(243,200,894,460)),4:(3,(640,953,923,1144)),5:(4,(639,317,932,481)),6:(4,(622,1018,951,1158)),7:(6,(671,161,936,287)),8:(6,(702,685,949,837)),9:(7,(681,940,925,1090)),10:(10,(690,154,921,306)),11:(10,(720,721,924,890)),12:(11,(333,304,813,434)),13:(11,(333,304,813,434)),14:(13,(735,151,906,322)),15:(13,(755,612,893,828)),16:(14,(715,202,930,402)),17:(14,(706,751,944,918)),20:(16,(753,773,852,884)),22:(17,(636,180,924,362)),23:(17,(738,567,920,748)),24:(17,(759,872,926,1042)),25:(18,(671,185,925,335)),26:(18,(682,535,952,697))}
_STEMS_14={
3:"小翊站在岸邊 A 點，欲測河寬 AB。如圖，他沿與河寬垂直的河岸走 20 步到 C 點，再走 5 步到 D 點，從 D 沿 CD 的垂直方向離開河岸走到 E 點，使 B、C、E 共線。每一步距離相等，且 DE=2 公尺，則 AB 為多少公尺？",
4:"如右圖，小妍利用相似三角形測量河寬 DE，若測量出 AB=10 公尺、CD=4 公尺、BD=9 公尺，則 DE 為多少公尺？",
5:"如右圖，△ABC～△DEF，A、B、C 的對應點分別為 D、E、F。若 AP、DQ 分別為 BC、EF 上的高，試說明 AP:DQ=AB:DE。",
6:"如右圖，△ABC～△DEF，A、B、C 的對應點分別為 D、E、F。若 CM、FN 分別為 AB、DE 上的高，且 CM:FN=3:2、BC=12，則 EF=?",
7:"如右圖，△ABC～△DEF，A、B、C 的對應點分別為 D、E、F，AH 與 DK 為對應高，AH:DK=3:2。若 △ABC 的面積為 18，則 △DEF 的面積為多少？",
8:"如右圖，△ABC 中，∠A=90°、AB=8、AC=6，若從 AB 中點 D 作 DE⊥BC，交 BC 於 E 點，則：(1) △EBD 和 △ABC 是否相似？試說明理由。(2) △EBD 面積：△ABC 面積為何？",
9:"△ABC 中，D、E、F 分別為 BC、AC、AB 的中點，已知 DE=3、DF=4、∠FDE=90°，求 △ABC 的周長與面積。",
10:"如右圖，在直角 △ABC 中，∠C=90°、AB=17、BC=8、AC=15。求下列各比值，並以 sin A、cos A、tan A 表示：(1) ∠A 的對邊長/斜邊長。(2) ∠A 的鄰邊長/斜邊長。(3) ∠A 的對邊長/鄰邊長。",
11:"如右圖，在直角 △ABC 中，∠C=90°、AB=5、BC=3、AC=4。求下列各比值，並以 sin A、cos A、tan A 表示：(1) ∠A 的對邊長/鄰邊長。(2) ∠A 的鄰邊長/斜邊長。(3) ∠A 的對邊長/斜邊長。",
12:"如下圖，車道與水平面的夾角為 6°，且車道長 AC=1000 公尺，求垂直高度 BC 為多少公尺？已知 sin 6°≈0.1045、cos 6°≈0.9945、tan 6°≈0.1051，以四捨五入法取至整數位。",
13:"承例 6：車道與水平面的夾角為 6°，AC=1000 公尺，已知 cos 6°≈0.9945，求水平距離 AB 為多少公尺？以四捨五入法取至整數位。",
14:"如右圖，在直角 △ABC 中，∠C=90°、∠A=45°、AC=6，則：(1) BC=? (2) AB=?",
15:"如右圖，在直角 △ABC 中，∠C=90°、∠A=60°、AC=10，則：(1) BC=? (2) AB=?",
16:"如右圖，顏老師打算從校舍頂樓到地面設置一條三角旗 AB。已知三角旗與地面夾角 ∠A=45°、校舍高度 BC=15 公尺，試利用計算機求 AB 約為多少公尺？四捨五入取到小數點後第 2 位。",
17:"如右圖，商場設置一座電扶梯，傾斜角 ∠A=30°，一樓與二樓間高度 BC=3.6 公尺，則電扶梯長 AB 為多少公尺？",
18:"「兩個相似三角形面積的比等於對應高平方的比」這個說法是否正確？",
19:"「若 △DEF 是由 △ABC 三邊中點連線段所形成，則 △DEF 面積等於 \\(\\frac12\\) △ABC 面積」這個說法是否正確？",
20:"「如下圖，在直角三角形 ABC 中，若 ∠B 為直角，∠A 為其中一個銳角，則 tan A=BC/AB」這個說法是否正確？",
21:"「若三角形的三內角為 30°、60°、90°，其對應邊長比為 \\(1:2:\\sqrt3\\)」這個說法是否正確？",
22:"如右圖，小翊在 C 點找到第 1 個寶藏，往西走到 B 點，再往北走到 A 點找到第 2 個寶藏。接著直行返回 C，往東走到 D，再往南走到 E 找到第 3 個寶藏。A、C、E 共線。若 AB=10、DE=4、BD=21，則 BC=?",
23:"如右圖，四邊形 ABCD 為平行四邊形，E 點在 AD 上，射線 BE 與 CD 相交於 F 點。若 BC=10、DE=6，則 △ABE 面積：△DFE 面積為多少？",
24:"如右圖，△ABC 為邊長 12 的正三角形，D、E、F 分別為 △ABC 各邊中點，G、H、I 分別為 △DEF 各邊中點，求：(1) 圖中所有線段長的和。(2) △DEF 的面積。",
25:"如右圖，小妍在 A 點測得山頂 D 的仰角 30°，往山腳 C 的方向前進 500 公尺到達 B 點，再測山頂仰角 45°，求山高 CD。",
26:"如右圖，△ABC、△EBD 皆為直角三角形，其中 ∠A=90°、∠BED=90°、AB=40、AC=30 且 BD=AB/2。小妍認為 △EBD 面積為 △ABC 面積的 1/4。她的解法：∠DBE=∠ABC、∠BED=∠BAC=90°，故 △EBD～△ABC（AA）。又 BD:AB=1:2，所以兩三角形面積比=1²:2²=1:4。判斷是否正確，若不正確，找出第一個錯誤並寫出正確解法。"
}
_RANGES_14={22:(173,181),23:(181,187),24:(187,194),25:(194,200),26:(201,208)}
def repair_14_layout(docx,pdf,parents):
    if not _matches(docx,pdf,_PAIR_14):return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=26 or by[13]["pdf_page"]!=11 or by[26]["pdf_page"]!=18:raise ValueError("kx3up_14_parent_layout_changed")
    for n,stem in _STEMS_14.items():by[n]["student_stem"]=stem
    for n,span in _RANGES_14.items():by[n]["verified_word_assessment_range"]=list(span)
    for n,(page,px) in _CROPS_14_PX.items():
        if by[n]["pdf_page"]!=page:raise ValueError("kx3up_14_page_changed")
        by[n]["vector_figure_candidates"]=[dict(pdf_page=page,crop_bbox=[x/1.7 for x in px],verified=False,kind="source_similarity_application_figure")]
        by[n].pop("required_visual_unresolved",None)
    return True
def finalize_14_visuals(docx,pdf,parents):
    if not _matches(docx,pdf,_PAIR_14):return False
    import fitz
    with fitz.open(pdf) as d:
        for row in parents:
            n=row["ordinal"]
            if n not in _CROPS_14_PX:continue
            page,px=_CROPS_14_PX[n];bbox=[x/1.7 for x in px]
            if not d[page-1].rect.contains(fitz.Rect(bbox)):raise ValueError("kx3up_14_invalid_crop")
            row["vector_figure_candidates"]=[dict(pdf_page=page,crop_bbox=bbox,verified=False,kind="source_similarity_application_figure")]
            row.pop("required_visual_unresolved",None)
            row["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Digest-pinned actual student figure, verified locally; independent QA pending."
    return True

# Paired Word/PDF digests _PAIR_21 already pinned by real repeated practice marker.
_CROPS_21_PX={1:[(2,(785,557,936,703))],2:[(2,(787,787,947,928))],3:[(2,(791,1006,950,1177))],4:[(4,(285,789,926,952)),(4,(297,989,507,1164))],5:[(6,(761,148,942,317))],6:[(6,(762,609,947,776))],9:[(8,(787,150,942,305))],10:[(8,(789,660,934,820))],11:[(9,(692,773,924,955))],12:[(12,(697,148,946,370)),(12,(310,565,938,750)),(12,(437,850,663,1077))],14:[(13,(734,698,925,831))],15:[(14,(655,406,926,574))],16:[(14,(706,862,907,1036))],17:[(16,(715,150,936,308))],18:[(16,(753,874,949,1024))],19:[(18,(658,978,896,1162))],20:[(19,(718,319,903,487))],21:[(19,(724,765,895,935))],22:[(20,(746,140,927,310))],23:[(20,(746,748,931,917))],25:[(22,(614,81,943,317))],26:[(22,(724,736,941,914))],30:[(24,(828,729,949,835))],33:[(25,(758,410,926,596))],34:[(25,(624,681,927,869))],35:[(25,(700,928,925,1108))],36:[(26,(780,177,948,345))],37:[(26,(728,400,953,588))],38:[(26,(782,791,949,961)),(26,(233,907,623,998))]}
_STEMS_21={
1:"線外一點到直線的距離：如圖，O 為直線 L 外一點，O 點到 L 的距離是哪一條線段長？(A) OP (B) OQ。",
2:"畢氏定理：如圖，AB⊥BC、DE⊥AC，AB=9、BC=12、CD=10、DE=6，求 (1) AC、(2) AD。",
3:"弧長與扇形面積：扇形半徑 12、∠AOB=60°，求弧長、面積（圓周率以 π 表示）。",
4:"1. 下列圖 A、B、C 何者是圓 O 的圓心角？2. 填入名稱：(1) 連接圓上任兩點的線段；(2) 圓的一弦和一弧所圍成的圖形；(3) 通過圓心的弦；(4) 兩半徑和一弧所圍成的圖形。",
5:"如圖，圓 O 的半徑為 10、圓心角 ∠AOB=60°，求：(1) 弧 AB 的長度。(2) 扇形 AOB 的周長。(3) 扇形 AOB 的面積。",
6:"如圖，圓 O 的半徑為 8、圓心角 ∠COD=135°，求：(1) 弧 CD 的長度。(2) 扇形 COD 的周長。(3) 扇形 COD 的面積。",
9:"如圖，圓 O 半徑 4、圓心角 ∠AOB=90°，求：(1) 藍色弓形面積。(2) 藍色弓形周長。",
10:"如圖，圓 O 半徑為 6，且 △COD 為正三角形，求：(1) 藍色弓形面積。(2) 藍色弓形周長。",
11:"1. 依圖判斷 A、B、C、D、E 各點與圓 O 位置關係：(1) 圓外的點；(2) 圓上的點；(3) 圓內的點。2. 若圓半徑為 r，比較 AO、BO、CO、DO、EO 與 r 的大小（填 >、<、=）。",
12:"1. 已知圓 O 半徑 OA=r，直線 L 與 OA 垂直於 A。依圖：(1) L、M、N 分別與圓 O 有幾個交點？(2) 哪一條是切線？哪一條是割線？(3) O 到直線 M、N 距離分別為 r1、r2，依序填 r、r1、r2 的大小（由大到小）。(4) 完成表格：不相交、切線、割線的交點數及圓心到直線距離與半徑的關係。2. 如圖 A 是圓 O 上一點，利用尺規作圖畫出過 A 點且與圓 O 相切的直線。",
14:"如圖，五條平行線相鄰距離皆為 2 公分，O 在 L2 上。以 O 為圓心、半徑 4 公分畫圓，則：(1) 哪些直線與圓 O 不相交？(2) 哪些是切線？(3) 哪些是割線？",
15:"如圖，直線 AB 為圓 O 的切線、切點 A，圓 O 半徑 5、OB=13，求切線段 AB 長。",
16:"如圖，直線 CD 切圓 O 於 C 點，CD=4、OD=5，求圓 O 半徑。",
17:"如圖，PM、PN 切圓 O 於 M、N，圓 O 半徑為 8、OP=17，求：(1) 四邊形 OMPN 周長。(2) MN 的長度。",
18:"如圖，PM、PN 切圓 O 於 M、N，圓 O 半徑 9、PM=12，求：(1) OP 的長度。(2) MN 的長度。",
19:"右圖為某一個圓的部分圓弧，利用尺規作圖找出此圓的圓心。",
20:"如圖，AB 為圓 O 的弦，OM 為其弦心距，OM=5、半徑為 13，求：(1) AM。(2) AB。",
21:"如圖，CD 為圓 O 的弦，ON 為其弦心距，CD=16、半徑 10，求：(1) ON。(2) △CON 的面積。",
22:"如圖，AB、CD 分別為圓 O 的兩弦，OM、ON 分別為其弦心距，CD=12、ON=8、OM=5，求 AB。",
23:"如圖，OM、ON 分別為 AB、CD 的弦心距；O、M、N 三點共線且 M 位於 O、N 間。OM=7、AB=48、CD=30，求 MN。",
25:"如圖，隧道橫切面為圓 O 一部分，路面寬 AB=8 公尺、隧道高度 CD=8 公尺，求半徑。",
26:"如圖，水管屋為圓形截面，圓心 O。床長 AB=160 公分，床面與地面的垂直距離 CD=40 公分，不計床厚，求半徑。",
27:"「若圓 O 半徑 6，其中一弧所對圓心角為 60°，則弧長為 π」這個說法是否正確？",
28:"「若 P 在圓 O 內且 OP=6，則圓 O 半徑大於 6」這個說法是否正確？",
29:"「L 為圓 O 切線、切點 P，若 Q 是 L 上異於 P 的點，則 OP<OQ」這個說法是否正確？",
30:"「如圖，AP 是圓 O 切線、切點 P，OP=3、OA=5，則切線段 AP=4」這個說法是否正確？",
31:"「AB 為圓 O 的弦，CD 為圓 P 的弦，若 AB<CD，則 AB 的弦心距大於 CD 的弦心距」這個說法是否正確？",
33:"如圖，圓 O 半徑 8、圓心角 ∠AOB=120°，且 △AOB 的面積為 \\(16\\sqrt3\\)，求橘色弓形面積。",
34:"如圖，AB、AC 分別切圓 O 於 B、C。若 ∠A=30°，則 ∠BOC 的度數為何？",
35:"如圖，直線 PQ 為圓 O 切線、切點 Q、半徑 6，OP=10，求 PQ。",
36:"如圖，AB 為圓 O 之一弦，OP 為弦心距，AB=24、圓 O 面積 225π，求 OP。",
37:"如圖，下水道截面為圓形、圓心 O。上午水深 EN=5 公分、水面寬 CD=30 公分；下午水深上升為 EM=18 公分，求此時水面寬 AB。",
38:"如圖，AB、CD 為圓 O 中兩弦，OE、OF 分別為其弦心距。小翊：若 OF>OE，則 CD>AB。小妍：若 OF>OE，則 OF²+CF²>OE²+AE²。判斷兩人說法是否正確並說明理由。"
}
_RANGES_21={32:(269,275),33:(275,280),34:(280,287),35:(287,294),36:(294,300),37:(300,307),38:(307,317)}
def repair_21_layout(docx,pdf,parents):
    if not _matches(docx,pdf,_PAIR_21):return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=38 or by[19]["pdf_page"]!=18 or by[38]["pdf_page"]!=26:raise ValueError("kx3up_21_parent_layout_changed")
    from zipfile import ZipFile
    from lxml import etree
    ns={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    with ZipFile(docx) as ar:b=etree.fromstring(ar.read("word/document.xml")).find("w:body",ns)
    tr=b[7].findall("w:tr",ns)
    for n,title in [(1,"線外一點到直線的距離"),(2,"畢氏定理"),(3,"弧長與扇形面積")]:
        cells=tr[(n-1)*2].findall("w:tc",ns)
        text="".join(cells[2].xpath(".//w:t/text()",namespaces=ns))
        if not text.startswith(title):raise ValueError("kx3up_21_native_pretest_row_mismatch")
        by[n]["verified_word_pretest_range"]=[7,8]
        by[n]["verified_word_pretest_table_row"]=(n-1)*2
    for n,stem in _STEMS_21.items():by[n]["student_stem"]=stem
    for n,span in _RANGES_21.items():by[n]["verified_word_assessment_range"]=list(span)
    for n,crops in _CROPS_21_PX.items():
        if any(by[n]["pdf_page"]!=page for page,_ in crops):raise ValueError("kx3up_21_page_changed")
        by[n]["vector_figure_candidates"]=[dict(pdf_page=page,crop_bbox=[x/1.7 for x in px],verified=False,kind="source_circle_figure") for page,px in crops]
        by[n].pop("required_visual_unresolved",None)
    return True
def finalize_21_visuals(docx,pdf,parents):
    if not _matches(docx,pdf,_PAIR_21):return False
    import fitz
    with fitz.open(pdf) as d:
        for row in parents:
            n=row["ordinal"]
            if n not in _CROPS_21_PX:continue
            figures=[]
            for page,px in _CROPS_21_PX[n]:
                bbox=[x/1.7 for x in px]
                if not d[page-1].rect.contains(fitz.Rect(bbox)):raise ValueError("kx3up_21_invalid_crop")
                figures.append(dict(pdf_page=page,crop_bbox=bbox,verified=False,kind="source_circle_figure"))
            row["vector_figure_candidates"]=figures
            row.pop("required_visual_unresolved",None)
            row["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Digest-pinned real figures and actual teacher Word ranges; independent QA pending."
    return True

_PAIR_22=('d37addecb622d582186f532f46be3f5e8d743ee5ccf5288d7d1cbf5ef7438dbc','289fd4c051fbab60b2526b351ded93f0b7e37b062df48acd4192e3b44046ae97')
_CROPS_22_PX={1:[(2,(762,486,933,664))],2:[(2,(756,943,950,1133))],3:[(3,(716,148,900,334))],4:[(3,(716,744,902,937))],5:[(4,(740,153,929,334))],6:[(4,(740,609,931,793))],7:[(7,(715,377,909,560))],8:[(7,(725,824,894,1004))],9:[(8,(754,443,941,613))],10:[(8,(262,963,445,1124)),(8,(489,963,673,1124)),(8,(716,963,900,1124))],11:[(9,(738,328,911,512))],12:[(9,(721,926,911,1106))],13:[(10,(757,506,949,635))],14:[(11,(719,202,911,370))],15:[(11,(734,780,925,949))],16:[(12,(713,796,925,978))],17:[(13,(707,144,923,335))],18:[(14,(766,329,871,430))],19:[(14,(767,577,862,685))],20:[(14,(756,831,869,924))],22:[(15,(748,177,923,345))],23:[(15,(735,511,919,706))],24:[(15,(747,891,929,1062))],25:[(16,(756,176,936,353))],26:[(16,(712,439,941,645))],27:[(16,(773,752,940,936)),(16,(236,831,680,958))]}
_STEMS_22={
1:"如圖，兩同心圓的圓心為 O，外圓半徑 10、內圓半徑 8，且 ∠AOB=∠COD=120°。求內圓弧 AB 與外圓弧 CD 的度數與長度分別為多少？",
2:"如圖，扇形 POQ 中，∠POQ=72°、OP=10，M、N 分別為 OP、OQ 中點，求弧 PQ 比弧 MN 長多少。",
3:"如圖，若圓 O 中弧 AB 的度數等於弧 CD 的度數，則弦 AB 與 CD 是否等長？為什麼？",
4:"如圖，圓 O 的兩弦 AB、CD 等長，則：(1) 弧 AB 與 CD 的度數是否相等？為什麼？(2) 弧 AB 與 CD 的長度是否相等？為什麼？",
5:"如圖，正五邊形 ABCDE 的頂點皆在圓 O 上，∠AOC 的度數為何？",
6:"如圖，若圓 O 中兩弦 AB=CD，則弧 AC 與弧 BD 是否相等？",
7:"如圖，AB 為圓 O 的直徑，CD 為一弦。若 ∠ADC=60° 且弧 BD=72°，則：(1) ∠ABC 為何？(2) ∠ACD 為何？",
8:"如圖，AB、CD 為圓 O 兩弦，O 在 AB 上。若 ∠ADC=44°、弧 BD=100°，則：(1) ∠ABC。(2) ∠ABD。(3) ∠ACD。",
9:"如圖，A、B、C、D 為圓 O 上相異四點，∠AOC=130°，求：(1) ∠ABC。(2) ∠ADC。",
10:"求圖 (1)、(2)、(3) 中 ∠1、∠2、∠3 的度數。",
11:"如圖，A、B、C、D 為圓 O 上相異四點，∠COD=80°、弧 AD=70°、∠DAB=110°，求：(1) ∠ABC 的度數。(2) 弧 BC 的度數。",
12:"如圖，A、B、C、D 為圓上 8 個等分點中的四個點，則：(1) ∠ACB 的度數。(2) ∠ABC+∠ADC 的度數。",
13:"如圖為半圓，O 是圓心、AB 為直徑、C 為圓上一點。若 ∠CAB=36°，求 ∠ABC。",
14:"如圖，若弦 AB 和弦 CD 平行，試說明弧 AC 和弧 BD 相等。",
15:"如圖，若弧 AC=弧 BD，試說明 AB 和 CD 平行。",
16:"如圖，四邊形 ABCD 為圓內接四邊形，試說明其外角 ∠1=∠BAD。",
17:"如圖，四邊形 ABCD 為圓內接四邊形，B、C、E 三點共線且 E 為 BC 延長線上的點。若 ∠ABC=70°、∠BAD=115°，則：(1) ∠ADC。(2) ∠DCE。",
18:"「如下圖，若弧 AB=60°，則 ∠AOB=60°」這個說法是否正確？",
19:"「如下圖，若弧 AC=60°，則 ∠ABC=60°」這個說法是否正確？",
20:"「如下圖，若 ∠AOC=80°，則 ∠ABC=40°」這個說法是否正確？",
21:"「A、B、C 為圓 O 上相異三點，若 AB 為圓 O 直徑，則 △ABC 為直角三角形」這個說法是否正確？",
22:"如圖，O 為兩同心圓的圓心，∠AOB=∠COD，外圓半徑 5、內圓半徑 2。若外圓弧 AB 的長度為 \\(\\frac{10}{3}\\pi\\)，求內圓弧 CD 長度。",
23:"如圖，AB、CD 為圓 O 的直徑，E 為圓上一點。若 ∠EAB=32°、∠DBA=34°，則：(1) 弧 AD 的度數。(2) ∠EDB。(3) 弧 DE 的度數。(4) ∠EDC。",
24:"如圖，A、B、C 為圓 O 上三點，若 ∠AOC=82°，則：(1) 弧 AC 的度數。(2) ∠ABC 的度數。",
25:"如圖，圓 O 中，AB // OC，且弧 AB=70°，求優弧 CDB 的度數。",
26:"如圖，ABCD 為圓內接四邊形，E 為 AB、DC 延長線交點，F 為 AD、BC 延長線交點。若 ∠A=50°、∠F=35°，則 ∠E 的度數為何？",
27:"如圖，A、B、C、D 為圓 O 上相異四點，AC 為直徑，AC、DB 交於 E。小翊：圓周角 ∠CAB 和 ∠CDB 所對弧都是 BC，所以 ∠CAB=∠CDB。小妍：∠AEB=∠CED，所以弧 AB=弧 CD。判斷兩人說法是否正確並說明理由。"
}
_RANGES_22={22:(157,160),23:(160,170),24:(170,175),25:(175,183),26:(183,189),27:(190,199)}
def repair_22_layout(docx,pdf,parents):
    if not _matches(docx,pdf,_PAIR_22):return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=27 or by[16]["pdf_page"]!=12 or by[27]["pdf_page"]!=16:raise ValueError("kx3up_22_parent_layout_changed")
    for n,stem in _STEMS_22.items():by[n]["student_stem"]=stem
    for n,span in _RANGES_22.items():by[n]["verified_word_assessment_range"]=list(span)
    for n,crops in _CROPS_22_PX.items():
        if any(by[n]["pdf_page"]!=page for page,_ in crops):raise ValueError("kx3up_22_page_changed")
        by[n]["vector_figure_candidates"]=[dict(pdf_page=page,crop_bbox=[x/1.7 for x in px],verified=False,kind="source_circle_angle_figure") for page,px in crops]
        by[n].pop("required_visual_unresolved",None)
    return True
def finalize_22_visuals(docx,pdf,parents):
    if not _matches(docx,pdf,_PAIR_22):return False
    import fitz
    with fitz.open(pdf) as d:
        for row in parents:
            n=row["ordinal"]
            if n not in _CROPS_22_PX:continue
            figures=[]
            for page,px in _CROPS_22_PX[n]:
                bbox=[x/1.7 for x in px]
                if not d[page-1].rect.contains(fitz.Rect(bbox)):raise ValueError("kx3up_22_invalid_crop")
                figures.append(dict(pdf_page=page,crop_bbox=bbox,verified=False,kind="source_circle_angle_figure"))
            row["vector_figure_candidates"]=figures
            row.pop("required_visual_unresolved",None)
            row["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Digest-pinned real student geometry, verified directly; independent QA pending."
    return True

_PAIR_31=('e524c6d060d6f7319990d51335ea9f37b776d44e58b3d33a69c91542a210cd46','582e815bc9a29031f971f788b28885b6c5f9e0c94f642f91f77bc7e304170839')
_CROPS_31_PX={1:[(2,(761,565,928,706))],2:[(2,(802,943,924,1085))],3:[(6,(769,148,921,300))],4:[(6,(789,842,934,1015))],5:[(7,(732,157,905,295))],6:[(7,(709,746,925,882))],7:[(8,(725,157,924,300))],8:[(8,(740,827,933,1002))],9:[(9,(698,145,917,282))],10:[(9,(695,786,916,927))],11:[(10,(302,197,451,363)),(10,(515,197,679,363)),(10,(736,197,901,363))],12:[(10,(780,978,948,1150))],21:[(16,(731,405,901,500))],24:[(17,(652,213,928,370))],25:[(17,(636,488,925,649))],26:[(17,(683,829,926,969))],29:[(18,(716,714,950,872)),(18,(237,875,788,1008))]}
_STEMS_31={
1:"中垂線與角平分線性質：圖中五邊形 ABCDE 內部有 F。(1) 若 FA=FE，選 F 位於 AE 或 DE 的中垂線？(2) 若 F 到 AE、DE 的距離相等，選 F 位於 ∠A、∠E 或 ∠D 的角平分線？",
2:"平行線截角性質：如圖 L1//L2，(1) 同位角相等：∠1=？(2) 內錯角相等：∠1=？(3) 同側內角互補：∠1 加哪一角等於多少度？",
3:"已知等腰 △ABC 中 AB=AC，BD、CE 分別為 AC、AB 上的高；求證 BD=CE。",
4:"已知等腰 △ABC 中 AB=AC，D、E 分別為 AB、AC 中點。求證 BE=CD。填空：(1) D、E 是中點，故 AD=AB/2，AE 為哪一線段的一半？又 AB=AC，得 AD=哪一線段？(2) 在 △ABE 和 △ACD 中，由已知、共用角及上一步分別填三個全等條件，依 SAS 證 BE=CD。",
5:"已知四邊形 ABCD、AEFG 皆為正方形，E 在 AB 上；求證 DE=BG。",
6:"已知正 △ABC 的 AB、AC 分別往外側作正 △ABD、△ACE。求證 BE=CD。填空：(1) 三個正三角形的角 ∠DAB、∠BAC、∠CAE 各幾度？∠BAE 與 ∠DAC 各幾度？(2) 在 △ABE 和 △ADC 中，依序填 △ABD 的等邊關係、相等夾角、△ACE 的等邊關係；由 SAS 得全等，故 BE=CD。",
7:"長方形 ABCD 中，E、F 分別在 BC、CD 上，且 ∠AEF=90°；證明 △ABE～△ECF。",
8:"正 △ABC 中，P、Q 分別在 BC、AC 上，∠APQ=60°；證明：(1) ∠1=∠2。(2) △ABP～△PCQ。",
9:"已知四邊形 ABCD 中 ∠1=∠2，且 △ABC、△ACD 面積相等；求證 ABCD 為平行四邊形。",
10:"四邊形 ABCD 中兩對角線 AC、BD 交於 O，△AOB、△BOC、△COD、△AOD 面積皆相等；證明 ABCD 為平行四邊形。",
11:"如圖為摺正三角形的過程。步驟 1：正方形 ABCD 對摺，使 P、Q 分別為 AD、BC 中點，PQ 為摺痕。步驟 2：將 C 摺到 PQ 上的 E，BR 為摺痕。步驟 3：摺出 BE、CE，證明 △BCE 為正三角形。",
12:"承例 5：正方形 ABCD，P、Q 分別為 AD、BC 中點，將 C 摺至 PQ 上的 E，BR 為摺痕；證明 BR=2ER。",
14:"在證明任意偶數 a 與任意奇數 b 的和為奇數時，是否可以假設 a=2m、b=2m+1（其中 m 是同一整數）？",
15:"已知 a 是任意一個奇數，證明 a² 也是奇數。",
16:"已知 a 是任意一個偶數，證明 a² 也是偶數。",
17:"直角三角形三邊長為正整數 a、b、c，其中 c 為斜邊；證明 a² 是 (b+c) 的倍數。",
19:"已知 a、b 為正數且 a>b，證明 a²>b²。",
21:"「如下圖，AB 與 CD 互相平分於 E 點，求證 ∠A=∠B。根據題目可以知道，已知條件為 AE=BE、CE=DE」這個說法是否正確？",
22:"「已知 k 為正整數，則算式 4(k-1) 的值必為奇數」這個說法是否正確？",
23:"「若 a>b，則 a² 必大於 b²」這個說法是否正確？",
24:"如圖，四邊形 ABCD 中，∠CBA=∠DAB、∠CAB=∠DBA；證明 AC=BD。",
25:"如圖，△ABC 和 △DBE 中 AC 交 DE 於 F，AB=DB、BC=BE、∠CBE=∠DBA=50°、∠ABE=55°。試回答：(1) 證明 △ABC≅△DBE。(2) ∠AFE 的度數。",
26:"如圖，平行四邊形 ABCD 中，E 為 AB 中點，F 為 AC、ED 交點；(1) 證明 △AEF～△CDF。(2) 證明 CF=2AF。",
29:"如圖，四邊形 ABCD 的對角線 AC、BD 交於 O，OA:OC=OB:OD=2:3。小翊：∠AOD=∠BOC、OA:OC=OB:OD=2:3，所以 △AOD～△BOC（SAS）。小妍：∠AOB=∠COD、OA:OC=OB:OD=2:3，所以 △AOB～△COD（SAS）。判斷兩人說法是否正確並說明理由。"
}
_RANGES_31={24:(147,152),25:(152,161),26:(161,170),27:(171,180),28:(181,188),29:(189,198)}
def repair_31_layout(docx,pdf,parents):
    if not _matches(docx,pdf,_PAIR_31):return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=29 or by[11]["pdf_page"]!=10 or by[29]["pdf_page"]!=18:raise ValueError("kx3up_31_parent_layout_changed")
    from zipfile import ZipFile
    from lxml import etree
    ns={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    with ZipFile(docx) as ar:b=etree.fromstring(ar.read("word/document.xml")).find("w:body",ns)
    alltext="".join(b[7].xpath(".//w:t/text()",namespaces=ns))
    if "中垂線與角平分線性質" not in alltext or "平行線的截角性質" not in alltext:raise ValueError("kx3up_31_pretest_table_mismatch")
    for n in (1,2):by[n]["verified_word_pretest_range"]=[7,8]
    for n,stem in _STEMS_31.items():by[n]["student_stem"]=stem
    for n,span in _RANGES_31.items():by[n]["verified_word_assessment_range"]=list(span)
    for n,crops in _CROPS_31_PX.items():
        if any(by[n]["pdf_page"]!=page for page,_ in crops):raise ValueError("kx3up_31_page_changed")
        by[n]["vector_figure_candidates"]=[dict(pdf_page=page,crop_bbox=[x/1.7 for x in px],verified=False,kind="source_proof_figure") for page,px in crops]
        by[n].pop("required_visual_unresolved",None)
    return True
def finalize_31_visuals(docx,pdf,parents):
    if not _matches(docx,pdf,_PAIR_31):return False
    import fitz
    with fitz.open(pdf) as d:
        for row in parents:
            n=row["ordinal"]
            if n not in _CROPS_31_PX:continue
            figures=[]
            for page,px in _CROPS_31_PX[n]:
                bbox=[x/1.7 for x in px]
                if not d[page-1].rect.contains(fitz.Rect(bbox)):raise ValueError("kx3up_31_invalid_crop")
                figures.append(dict(pdf_page=page,crop_bbox=bbox,verified=False,kind="source_proof_figure"))
            row["vector_figure_candidates"]=figures
            row.pop("required_visual_unresolved",None)
            row["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Digest-pinned actual source proof figure, independent QA pending."
    return True

_PAIR_32=('5a67f3073d387bff9c83c3d576a321488b1235aab568f396f693846b1a71dd0c','976896e24b5cc25b90bfb6887b72d5e36a3d5b0bed604b535d378fa45c18d1a4')
_CROPS_32_PX={1:[(3,(681,151,902,334))],2:[(3,(681,718,884,877))],3:[(4,(709,153,932,294))],5:[(5,(701,155,901,310))],6:[(5,(757,681,904,893))],7:[(6,(730,155,921,300))],8:[(6,(716,876,935,1038))],9:[(9,(647,151,885,308))],10:[(9,(711,739,928,847)),(9,(714,953,928,1055))],11:[(10,(675,151,908,313))],12:[(10,(722,900,931,1064))],13:[(11,(661,151,898,306))],14:[(11,(673,901,908,1075))],15:[(12,(720,152,932,316))],16:[(12,(701,971,936,1096))],17:[(16,(774,844,950,1043))],18:[(17,(708,151,913,311))],19:[(17,(685,759,909,935))],20:[(18,(735,152,938,317))],21:[(18,(711,663,940,836))],22:[(19,(670,154,905,295))],23:[(19,(690,866,913,1016))],24:[(20,(737,152,926,290))],25:[(20,(780,568,931,779))],32:[(22,(804,454,939,612))],33:[(22,(774,850,937,1049))],34:[(23,(691,181,930,291))],35:[(23,(713,581,897,818)),(23,(710,840,892,1088))],36:[(24,(705,185,954,409))],37:[(24,(767,519,950,703)),(24,(194,706,411,1012)),(24,(418,705,824,1012))]}
_STEMS_32={
1:"如圖，銳角 △ABC 中 O 為外心，若 ∠A=65°，則 ∠BOC 為何？",
2:"如圖，銳角 △ABC 中 O 為外心，若 ∠AOC=100°，則：(1) ∠ABC。(2) 若 ∠ABO=30°，則 ∠AOB。(3) 承(2)，∠ACB。",
3:"如圖，鈍角 △ABC 中 O 為外心，若 ∠BAC=110°，則較小的 ∠BOC 為何？",
4:"△ABC 中 O 為外心，若較小的 ∠BOC=140°，則 ∠BAC 的度數可能為何？分別考慮銳角或鈍角。",
5:"如圖，直角 △ABC 中 ∠C=90°、AC=8、BC=6，求外接圓半徑。",
6:"如圖，直角 △ABC 中 ∠C=90°，O 為外心，若 OC=BC=6，求 △ABC 面積。",
7:"如圖，O 為鈍角 △ABC 外心，AB=AC=13、BC=24，求外接圓半徑。",
8:"如圖，O 為等腰 △ABC 外心，AB=AC=5、BC=6，求外接圓半徑。",
9:"如圖，I 為 △ABC 的內心，若 ∠A=80°，求 ∠BIC。",
10:"1. 如圖，I 為 △ABC 內心，若 ∠A=100°，求 ∠BIC。2. 如圖，I 為另一 △ABC 的內心，若 ∠BIC=150°，求 ∠BAC。",
11:"如圖，I 為 △ABC 內心，證明 △AIB 面積：△BIC 面積：△CIA 面積=AB:BC:CA。",
12:"如圖，I 為直角 △ABC 的內心，∠C=90°、AB=10、BC=8，求 △ABI 面積。",
13:"如圖，I 為 △ABC 內心，s 表示 △ABC 周長，r 表示內切圓半徑；證明 △ABC 面積=\\(\\frac{1}{2}rs\\)。",
14:"如圖，△ABC 中，AB=AC=10、BC=12，求內切圓半徑。",
15:"如圖，直角 △ABC 中 ∠C=90°，I 為內心，內切圓半徑為 r；證明 AC+BC=AB+2r。",
16:"如圖，直角 △ABC 中 ∠B=90°、I 為內心，AB=10、AC=26，求內切圓半徑。",
17:"如圖，△ABC 中線 AD、BE、CF 相交於 G，AD=18、BE=12、CF=15，求 AG+BG+CG。",
18:"如圖，G 為 △ABC 的重心；證明 △ABG 面積=△BCG 面積=△ACG 面積。",
19:"如圖，G 為 △ABC 的重心，D 為 BC 中點；證明 △GBD 面積=\\(\\frac16\\)△ABC 面積。",
20:"如圖，直角 △ABC 中 ∠B=90°，G 為中線 AD、CE 的交點，若 AB=8、AC=10，求 △ACG 面積。",
21:"如圖，△ABC 中 G 為中線 AD、BE 的交點，若 AB=AC=5、BC=6，則 △AGE 面積為何？",
22:"如圖，ABCD 為平行四邊形，對角線 AC、BD 交於 O，E 為 BC 中點，AE、BD 交於 G，OG=5，則：(1) BD 長度。(2) △AGO 面積為 ABCD 面積的幾分之幾？",
23:"如圖，ABCD 為平行四邊形，AC、BD 交於 O，E 為 CD 中點，AE、BD 交於 G。若 △GDE 面積為 3，求 ABCD 面積。",
24:"如圖，G 為直角 △ABC 的重心，∠B=90°，AG 交 BC 於 D，BG 交 AC 於 E。若 AC=24，求 EG。",
25:"如圖，G 為直角 △ABC 的重心，∠B=90°，AG 交 BC 於 D，BG 交 AC 於 E，若 EG=5，求 AC。",
26:"「在 △ABC 中，若 ∠A=100°，則其外心在 △ABC 內部」這個說法是否正確？",
27:"「在 △ABC 中，若 AB=6、BC=8、AC=10，則外接圓半徑為 5」這個說法是否正確？",
28:"「三角形的內心到其三頂點等距離」這個說法是否正確？",
29:"「不論是何種三角形，其內心、重心一定在三角形內部」這個說法是否正確？",
30:"「若 G 是 △ABC 的重心，則 AG=BG=CG」這個說法是否正確？",
32:"如圖，直角 △ABC 中 ∠B=90°、AB=6、BC=8，求外接圓半徑、內切圓半徑。",
33:"如圖，I 為 △ABC 的內心，I 在 DE 上且 DE//BC，若 AB=8、AC=7、BC=5，求 △ADE 周長。",
34:"如圖，等腰 △ABC 中 AB=AC=10，若 G 為重心、AG=4，求 △ABC、△ABG 面積。",
35:"△ABC 中，∠A=90°、AB=12、AC=9，D、E 分別在 AB、AC 上，P 為 CD、BE 交點。(1) 如圖(a)，P 為重心，求四邊形 AEPD 面積。(2) 如圖(b)，P 為內心，求 △BEA 面積：△BEC 面積的比值。",
36:"如圖，AB 為圓 O 直徑、C 在圓 O 上，D、E 分別為 AC、BC 中點，AE、BD 交於 G。圓 O 面積為 12π，求 OG 長度。",
37:"如圖，圓形劇場設甲、乙、丙三弓形觀眾席，其中甲面積>丙面積>乙面積。主舞臺中心須位於舞臺內，且到 AB、CD、EF 等距離。小翊：作圓形劇場圓心 O，即為所求。小妍：延長 AB、CD、EF，交於 M、N、P，作 △MNP 內心 I 即為所求。判斷兩人說法是否正確並說明理由。"
}
_RANGES_32={31:(244,251),32:(251,261),33:(261,270),34:(270,278),35:(278,292),36:(292,299),37:(299,307)}
def repair_32_layout(docx,pdf,parents):
    if not _matches(docx,pdf,_PAIR_32):return False
    by={p["ordinal"]:p for p in parents}
    if len(by)!=37 or by[21]["pdf_page"]!=18 or by[37]["pdf_page"]!=24:raise ValueError("kx3up_32_parent_layout_changed")
    for n,stem in _STEMS_32.items():by[n]["student_stem"]=stem
    for n,span in _RANGES_32.items():by[n]["verified_word_assessment_range"]=list(span)
    for n,crops in _CROPS_32_PX.items():
        if any(by[n]["pdf_page"]!=page for page,_ in crops):raise ValueError("kx3up_32_page_changed")
        by[n]["vector_figure_candidates"]=[dict(pdf_page=page,crop_bbox=[x/1.7 for x in px],verified=False,kind="source_triangle_centres_figure") for page,px in crops]
        by[n].pop("required_visual_unresolved",None)
    return True
def finalize_32_visuals(docx,pdf,parents):
    if not _matches(docx,pdf,_PAIR_32):return False
    import fitz
    with fitz.open(pdf) as d:
        for row in parents:
            n=row["ordinal"]
            if n not in _CROPS_32_PX:continue
            figures=[]
            for page,px in _CROPS_32_PX[n]:
                bbox=[x/1.7 for x in px]
                if not d[page-1].rect.contains(fitz.Rect(bbox)):raise ValueError("kx3up_32_invalid_crop")
                figures.append(dict(pdf_page=page,crop_bbox=bbox,verified=False,kind="source_triangle_centres_figure"))
            row["vector_figure_candidates"]=figures
            row.pop("required_visual_unresolved",None)
            row["notes"]["source_evidence"]["bounded_vector_candidate_reason"]="Digest-pinned actual source centre figures, independent QA pending."
    return True
