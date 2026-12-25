"""Exact private source layout corrections for Kangxuan 1-down chapters 5-6.
Source bytes and parent signatures must agree; no review approvals are produced here.
"""
from hashlib import sha256
from math import floor,ceil
from pathlib import Path
PAIR_51=("de2bbbb39a3304e3d1f63c2cfd2b311500cd8d7c47f49526a8575c178755ed1e","eb14c61e27ae133d0d8fc47282bdc95879035d24d518d8155b235101a1bb6c5e")
PAIR_61=("7a40a475e562f80940c0a7a9d2db89e9a17fd026d333e3b9232fa537f8cb7892","21f36cb9ee8e879a8893816d0c6364092ff94ba2d127e7c4ac18fb7336662608")

def recover_verified_caption_markers(docx,children,markers):
    """Repeated practice artwork has a visible caption in these exact editions."""
    digest=sha256(Path(docx).read_bytes()).hexdigest()
    spec={PAIR_51[0]:{81:"七年 6 班學生體重次數分配直方圖"},
          PAIR_61[0]:{184:"《可搭配附件4操作》",216:"《可搭配附件6操作》",244:"《可搭配附件7操作》",252:"《可搭配附件7操作》"}}.get(digest)
    if spec is None:return
    ns={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    q=lambda k:"{"+ns["w"]+"}"+k
    existing={m["body_index"] for m in markers if m["kind"]=="in_class_practice"}
    for i,caption in spec.items():
        node=children[i]
        title="".join(node.xpath(".//w:t/text()",namespaces=ns)).strip()
        style=node.find("w:pPr/w:pStyle",ns)
        if node.tag!=q("p") or style is None or style.get(q("val"))!="16" or title!=caption or children[i+1].tag!=q("tbl"):
            raise ValueError("kx1down_verified_caption_marker_changed")
        if i not in existing:markers.append(dict(body_index=i,kind="in_class_practice",marker_basis="exact_verified_caption_style16"))
    markers.sort(key=lambda m:m["body_index"])

def repair_51_layout(docx,pdf,parents):
    if (sha256(Path(docx).read_bytes()).hexdigest(),sha256(Path(pdf).read_bytes()).hexdigest())!=PAIR_51:return False
    d={p["ordinal"]:p for p in parents}
    if len(d)!=39 or d[11]["pdf_page"]!=10 or d[39]["kind"]!="challenge":raise ValueError("kx1down_51_parent_layout_changed")
    import fitz
    def edit(n,stem,regions=()):
        p=d[n];p["student_stem"]=stem;p.pop("required_visual_unresolved",None)
        rec=[]
        with fitz.open(pdf) as source:
            for page,bbox,kind in regions:
                # Verified 1.4x student PDF display bounds, rounded outwards.
                b=(floor(bbox[0]/1.4),floor(bbox[1]/1.4),ceil(bbox[2]/1.4),ceil(bbox[3]/1.4))
                if not source[page-1].rect.contains(fitz.Rect(b)):raise ValueError("kx51_crop_outside_source")
                rec.append(dict(pdf_page=page,crop_bbox=list(b),verified=False,kind=kind))
        p["vector_figure_candidates"]=rec
        p["pdf_pages"]=sorted(set(p["pdf_pages"])|{page for page,_,_ in regions})
    edit(1,"右圖為某班學生投票表決旅遊地點的次數分配長條圖，則：\n(1) 哪一個地點的票數最多？\n(2) 票數最多與最少相差多少票？",[(2,(590,463,753,629),"source_bar_chart")])
    edit(2,"右圖為小靖某天從上午六時到晚上十時，每兩小時量一次氣溫的折線圖，則：\n(1) 氣溫最高在幾時？\n(2) 最高溫與最低溫相差多少°C？",[(2,(546,670,753,779),"source_line_chart")])
    edit(3,"右圖為小翊班上對運動喜好的圓形圖，若全班共有20人，則喜歡排球的有幾人？",[(2,(638,840,753,959),"source_pie_chart")])
    edit(4,"根據圖1，臺灣人最愛的夜市美食前三名依序為何？",[(3,(192,462,675,691),"source_bar_chart")])
    edit(5,"根據圖2，淡水、日月潭、恆春這三地在1～6月中，何者溫度一直是最高的？何者溫度一直是最低的？",[(4,(240,475,569,700),"source_line_chart")])
    edit(6,"某團體在海邊進行淨灘活動。當天活動結束後，統計所移除的海洋廢棄物前三名排行依序為吸管324件、寶特瓶252件、塑膠瓶蓋144件，試求出此三類海洋廢棄物各自所占的百分率，並將其繪製成圓形圖。",[(5,(545,779,713,946),"source_blank_pie_chart")])
    edit(7,"某年臺鐵局因應清明疏運旅客需要，全線加開各級列車，其中西部幹線加開自強號9列、莒光號4列、復興號8列；東部幹線加開自強號74列、莒光號18列、復興號14列。則：\n(1) 將上述資料製作成列聯表。\n(2) 哪一種車種，加開最多班次？",[(6,(243,759,743,919),"source_blank_contingency_table")])
    edit(8,"根據表3，以20分當組距，回答下列問題：\n(1) 完成右表小考分數的次數分配表。\n(2) 座號10號的學生屬於哪一組？",[(7,(186,236,739,463),"source_given_score_register"),(8,(575,800,776,976),"source_blank_frequency_table")])
    edit(9,"根據右表，繪製次數分配直方圖。",[(9,(552,800,733,950),"source_frequency_table"),(9,(202,830,553,975),"source_blank_histogram")])
    edit(10,"右圖是27位學生身高次數分配直方圖，依圖回答下列問題：\n(1) 哪一組的人數最多？\n(2) 身高在150公分以上（含），未滿170公分的有多少人？",[(10,(482,141,762,286),"source_histogram")])
    edit(11,"右圖是七年6班學生體重次數分配直方圖，依圖回答下列問題：\n(1) 七年6班全班共多少人？\n(2) 體重未滿50公斤的有多少人？",[(10,(558,506,778,687),"source_histogram")])
    edit(12,"根據下表，繪製次數分配折線圖。",[(12,(218,427,771,854),"source_given_frequency_and_blank_polygon")])
    edit(13,"下圖是七年甲、乙兩班的身高次數分配折線圖，依圖回答下列問題：\n(1) 兩班的身高分組中，哪一組的人數差距最大？\n(2) 身高低於155公分的人數，哪一個班比較多？",[(13,(207,165,617,347),"source_frequency_polygon")])
    edit(14,"右圖是A、B兩城市的時薪次數分配折線圖，依圖回答下列問題：\n(1) 兩城市時薪在210～230元的人數相差多少人？\n(2) 時薪在230元以上（含）的人數，哪一個城市比較多？",[(13,(496,726,759,956),"source_frequency_polygon")])
    edit(17,"憶昀期待自己在段考時能有亮眼的表現，因此他給自己設定目標為5科平均90分。最後他得到的分數如下表，則憶昀此次段考的5科平均分數為多少分？",[(16,(284,226,691,288),"source_score_difference_table")])
    edit(18,"振嘉每天練習投籃，他設定的目標是每天投進50球。若他這星期練習成果如下表，則振嘉這星期每天投籃平均投進多少球？",[(16,(231,760,741,844),"source_score_difference_table")])
    edit(19,"七年1班導師為了鼓勵班上學生閱讀，規定每人每月至少閱讀3本課外讀物，一個月後統計結果如下表，則全班在這個月當中，每人平均閱讀幾本書？",[(17,(304,226,628,289),"source_frequency_table")])
    edit(20,"凱鈞和偉銘進行射飛鏢比賽，每人有20枝飛鏢，若他們的得分狀況如下表，則兩人平均各得幾分？",[(17,(200,618,598,710),"source_frequency_table")])
    edit(21,"下表為七年甲班數學隨堂測驗分數次數分配表，則七年甲班全班學生的平均分數為多少分？",[(19,(200,192,738,255),"source_frequency_table")])
    edit(22,"右圖為七年3班學生身高的次數分配折線圖，則七年3班全班學生的平均身高為多少公分？",[(19,(502,733,752,949),"source_frequency_polygon")])
    edit(25,"七年5班27位學生進行體適能測驗，他們的1600公尺跑走時間如下表，則這些學生跑走時間的中位數為多少？",[(22,(219,197,738,260),"source_frequency_table")])
    edit(26,"三民國中籃球社共有42位學生，每人投籃10球後，進球數的次數分配表如下，則投籃進球數的中位數為多少？",[(22,(219,619,771,683),"source_frequency_table")])
    edit(27,"宜芳老師正在進行七年甲班的體適能檢測，其中坐姿體前彎的測驗結果如下表，則該班學生坐姿體前彎的中位數在哪一組？",[(23,(200,198,737,261),"source_frequency_table")])
    edit(28,"下圖為四維國中參加糾察隊甄選的學生身高次數分配折線圖，則參選學生身高的中位數在哪一組？",[(23,(286,553,643,731),"source_frequency_polygon")])
    edit(29,"新奇服裝公司上週襯衫的銷售量如下表，則襯衫銷售顏色的眾數是哪一種顏色？",[(24,(219,372,743,435),"source_frequency_table")])
    edit(30,"下圖為良善國中50位七年級女學生一分鐘屈膝仰臥起坐次數分配長條圖，則一分鐘屈膝仰臥起坐次數的眾數為多少？",[(24,(230,654,692,900),"source_bar_chart")])
    edit(31,"「已知七年甲班某次數學小考的次數分配表如下，小盈考了70分，會被分在60～70分這一組」這個說法是否正確？",[(26,(553,238,751,346),"source_frequency_table")])
    edit(32,r"「已知一群學生的體重如下，則這群學生體重的平均數為 \(\frac{55\times4+65\times4+75\times2}{10}=63\) 公斤」這個說法是否正確？",[(26,(553,470,751,578),"source_frequency_table")])
    edit(33,"「已知一群小孩的年齡如下：11、5、8、9、11，則這群小孩年齡的中位數為8歲」這個說法是否正確？")
    edit(34,"承上題，已知一群小孩的年齡如下：11、5、8、9、11。「這群小孩年齡的眾數為11歲」這個說法是否正確？")
    edit(35,"七年甲班全班學生體重如表1，回答下列問題：\n(1) 根據表1，完成體重的次數分配表。\n(2) 根據表2，繪製七年甲班體重次數分配直方圖與折線圖。",[(27,(91,177,709,299),"source_given_data_table"),(27,(109,371,355,572),"source_blank_frequency_table"),(27,(435,374,680,593),"source_blank_histogram")])
    edit(36,"右圖是七年乙班學生的身高次數分配直方圖，依圖回答下列問題：\n(1) 七年乙班全班共有多少位學生？\n(2) 哪一組人數最多？有多少位學生？\n(3) 七年乙班學生身高的中位數在哪一組？",[(27,(428,659,717,810),"source_histogram")])
    edit(38,"大勇國中調查100位學生上學的通勤時間，結果如右表，則這100位學生平均通勤時間是多少分鐘？",[(28,(599,384,739,568),"source_frequency_table")])
    edit(39,"右圖是七年甲班28位學生某次數學小考分數次數分配直方圖。小妍和小美對於此直方圖的說法如下。判斷他們的說法是否正確，並說明你的理由。",[(28,(440,608,737,736),"source_histogram"),(28,(97,745,716,821),"explicit_dialogue_source_region")])
    for n,r in ((1,[7,11]),(2,[12,16]),(3,[17,19])): d[n]["verified_word_pretest_range"]=r
    for n,r in ((35,[228,232]),(36,[233,242]),(37,[243,250]),(38,[250,256]),(39,[258,271])):d[n]["verified_word_assessment_range"]=r
    return True

def repair_61_layout(docx,pdf,parents):
    """Geometry: restore source notation and isolate only question figures."""
    if (sha256(Path(docx).read_bytes()).hexdigest(),sha256(Path(pdf).read_bytes()).hexdigest())!=PAIR_61:return False
    d={p["ordinal"]:p for p in parents}
    if len(d)!=37 or d[23]["pdf_page"]!=21 or d[37]["kind"]!="challenge":raise ValueError("kx1down_61_parent_layout_changed")
    import fitz
    def edit(n,stem,regions=()):
        p=d[n];p["student_stem"]=stem;p.pop("required_visual_unresolved",None)
        rec=[]
        with fitz.open(pdf) as source:
            for page,bbox,kind in regions:
                b=(floor(bbox[0]/1.4),floor(bbox[1]/1.4),ceil(bbox[2]/1.4),ceil(bbox[3]/1.4))
                if not source[page-1].rect.contains(fitz.Rect(b)):raise ValueError("kx61_crop_outside_source")
                rec.append(dict(pdf_page=page,crop_bbox=list(b),verified=False,kind=kind))
        p["vector_figure_candidates"]=rec
        p["pdf_pages"]=sorted(set(p["pdf_pages"])|{page for page,_,_ in regions})
    def R(page,box,kind="source_geometry"):return (page,box,kind)
    edit(1,"觀察下圖中鋪色的角，角度為多少度，是什麼角？（填銳、鈍或直）",[R(2,(421,520,698,674),"source_protractor")])
    edit(2,"(1) 五邊形有幾個邊、幾個頂點？\n(2) 如右圖，三角形一邊長為4，且此邊上的高為3，則面積為多少？",[R(2,(637,743,760,848))])
    edit(3,r"在右圖中畫出下列各線段、射線與直線。\n(1) \(\overline{BE}\) (2) \(\overrightarrow{AC}\) (3) \(\overleftrightarrow{CD}\) (4) \(\overrightarrow{DA}\)".replace(r"\n","\n"),[R(4,(594,772,759,909),"source_blank_point_plot")])
    edit(4,"請根據右圖的數據，寫出下列各角的度數，並判斷是銳角、直角或鈍角。\n(1) ∠BAD (2) ∠BAE (3) ∠CAE",[R(5,(609,553,761,687))])
    edit(5,"用五根長度相同的木棍圍出了一個五邊形，如右圖。這個五邊形是正五邊形嗎？為什麼？",[R(6,(610,833,759,966))])
    edit(6,"如右圖，A、B、C、D、E為五邊形的五個頂點。下列哪一個標示不可以表示此五邊形？\n(A) 五邊形 CBAED (B) 五邊形 DEABC (C) 五邊形 BECAD",[R(7,(601,465,752,605))])
    edit(7,"在下圖六邊形ABCDEF中，畫出以E點為頂點的所有對角線。",[R(7,(203,839,337,979))])
    edit(8,"如右圖，點C、D、E在直線L上，試判斷下列何者為B點到直線L的距離？（可複選）\n(A) 線段BA (B) 線段BC (C) 線段BD (D) 線段BE",[R(8,(582,729,782,832))])
    edit(9,"如右圖，線段AB長10，且M為AB的中點，N為AM的中點，則AN、BN的長度各為多少？",[R(9,(564,782,758,821))])
    edit(10,"根據圖16-2回答下列問題：\n(1) F點的對稱點是何點？D點的對稱點是何點？\n(2) 若∠E=40°，則∠E的對稱角為何，且度數為何？\n(3) 若線段AB長4公分，則AB的對稱線段為何，且長度為何？",[R(11,(467,170,609,353))])
    edit(11,"右圖是以直線L為對稱軸的線對稱圖形，其中A、B、C、D的對稱點分別為I、H、G、F。直線L不是下列哪一個線段的中垂線？\n(A) AI (B) CG (C) DH (D) BH",[R(13,(605,119,760,280))])
    edit(12,"如下圖，△ABC是正三角形，則它是否為線對稱圖形？如果是，畫出它所有的對稱軸。",[R(14,(219,703,363,830))])
    edit(13,"判斷下列各圖形是否為線對稱圖形。如果是，畫出它所有的對稱軸。\n(1) 正方形 (2) 平行四邊形 (3) 菱形 (4) 箏形",[R(15,(208,218,717,303))])
    edit(14,"判斷下列各圖形是否為線對稱圖形。如果是，畫出它所有的對稱軸。\n(1) 長方形 (2) 等腰梯形 (3) 正五邊形 (4) 直角三角形",[R(15,(219,797,752,883))])
    edit(15,"圓形是否為線對稱圖形？如果是，圓形的對稱軸有什麼特性呢？")
    edit(16,"如右圖，利用方格完成以直線L為對稱軸的線對稱圖形。",[R(16,(541,335,767,482),"source_reflection_grid")])
    edit(17,"利用方格完成以直線L為對稱軸的線對稱圖形。",[R(16,(219,768,434,973),"source_reflection_grid"),R(16,(495,768,723,973),"source_reflection_grid")])
    edit(18,"如右圖，利用方格完成以直線L為對稱軸的線對稱圖形。",[R(17,(550,319,739,455),"source_reflection_grid")])
    edit(19,"利用方格完成以直線L為對稱軸的線對稱圖形。",[R(17,(198,785,414,975),"source_reflection_grid"),R(17,(476,785,692,975),"source_reflection_grid")])
    edit(20,"以下是趣味美術教室「每日一剪紙」的節目內容。依照上圖步驟1、2對摺兩次，剪下3中灰色部分後，剩下的紙張展開會是什麼圖形呢？",[R(18,(230,304,624,469),"source_fold_sequence")])
    edit(21,"若依照下圖指示對摺兩次，剪下右上方三角形後，剩下的紙張展開是下列哪一個圖形？",[R(18,(307,821,663,896),"source_fold_sequence"),R(18,(218,899,707,975),"source_visual_choices")])
    edit(22,"右圖是一個立體圖形，請繪製它的三視圖。",[R(21,(578,341,735,468),"source_three_view_solid")])
    edit(23,"右圖是一個立體圖形，請繪製它的三視圖。",[R(21,(577,692,735,817),"source_three_view_solid"),R(21,(200,728,540,856),"source_blank_three_views")])
    edit(24,"已知一個立體圖形如右，小嘉和小鈺分別從不同方向觀察這個立體圖形，並繪製視圖如下。請判斷他們分別是從哪個方向觀察？",[R(22,(563,244,754,395),"source_three_view_solid"),R(22,(217,373,419,477),"source_given_views")])
    edit(25,"承例6，小球和小傑分別從不同方向觀察這個立體圖形，並繪製視圖如下。請判斷他們分別是從哪個方向觀察？（填前、後、左、右、上）",[R(22,(563,244,754,395),"source_three_view_solid"),R(22,(240,733,523,816),"source_given_views")])
    edit(26,r"「下圖可用 \(\overrightarrow{PQ}\) 表示」這個說法是否正確？",[R(24,(611,254,705,295))])
    edit(27,"「若直線L是線段AB的中垂線，且交AB於P點，則P點是L的中點」這個說法是否正確？")
    edit(28,"「下圖可標示為四邊形ABCD」這個說法是否正確？",[R(24,(588,624,700,713))])
    edit(29,"「圓形為線對稱圖形」這個說法是否正確？")
    edit(30,r"已知家豪、瑋倫、子昀的家分別位於右圖的A、B、C三點的位置，且D、E、F、G為其他同學家，試回答下列問題。\n(1) 宇澔家在∠ACB內部，位於何點？\n(2) 永希家在射線 \(\overrightarrow{BA}\) 上，位於何點？".replace(r"\n","\n"),[R(25,(416,145,760,374),"source_map")])
    edit(31,"畫出下圖五邊形ABCDE的所有對角線。",[R(25,(297,476,479,664))])
    edit(32,"如右圖，直線L垂直平分AB於C點，直線M垂直平分AC於D點。若CD=2x+1，BC=5x−4，則：(1) x=? (2) AB=?",[R(25,(571,679,760,861))])
    edit(33,"判斷下列各圖形是否為線對稱圖形，是的畫出所有對稱軸，不是的打「×」。",[R(26,(105,215,604,593),"source_four_symmetry_shapes")])
    edit(34,"利用方格完成以直線L為對稱軸的線對稱圖形。",[R(26,(105,672,342,899),"source_reflection_grid"),R(26,(416,670,664,899),"source_reflection_grid")])
    edit(35,"如下圖，將一張正方形色紙依下圖方式對摺兩次，然後在其右下角打一個洞，則此正方形色紙展開後的圖形可能為下列何者？",[R(27,(163,219,646,325),"source_fold_sequence"),R(27,(89,340,610,433),"source_visual_choices")])
    edit(36,"右圖是一個立體圖形，回答下列問題。\n(1) 下列A～D何者是此立體圖形的上視圖？\n(2) 下列A～D何者是此立體圖形的左視圖？",[R(27,(587,543,761,652),"source_three_view_solid"),R(27,(87,706,587,808),"source_visual_choices")])
    edit(37,"小翊和小妍對於「以一張正方形色紙對摺2次後，只剪一刀，得到正方形框（中央挖去一個與外框邊平行的正方形）」的說法如下。判斷他們的說法是否正確，並說明理由。",[R(28,(145,263,709,666),"source_fold_dialogue")])
    for n,r in ((1,[7,11]),(2,[11,15])):d[n]["verified_word_pretest_range"]=r
    for n,r in ((30,[286,291]),(31,[291,296]),(32,[296,301]),(33,[301,304]),(34,[304,308]),(35,[308,315]),(36,[315,324]),(37,[324,334])):d[n]["verified_word_assessment_range"]=r
    return True
