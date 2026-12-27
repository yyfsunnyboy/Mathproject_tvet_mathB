"""Kangxuan junior-high source profile; preview-only until dual-source fidelity is verified.

Student PDF is authority for boundaries/blank question stem, while DOCX is
answer/math evidence. Never send this scope through Longteng question parsing.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

CURRICULUM = "junior_high"
PUBLISHER = "kangxuan"
VOLUMES = {f"數學{year}{term}": 6 + year for year in (1, 2, 3) for term in ("上", "下")}
PROFILE = "junior_high.kangxuan"


def grade_for_junior_volume(volume: str) -> int | None:
    return VOLUMES.get(str(volume or "").strip())


def validate_profile(curriculum: str, publisher: str, volume: str) -> int:
    if curriculum != CURRICULUM or publisher != PUBLISHER or volume not in VOLUMES:
        raise ValueError("invalid_junior_kangxuan_profile")
    return VOLUMES[volume]


METADATA_PROMPT = (
    "康軒國中數學：PDF 學生版為題目邊界及題幹空格權威；回答與公式由 DOCX 對位。"
    "例題與隨堂、觀念自我檢核分入基礎／進階；節末練習與挑錯可客觀判分部分為評量。"
    "動動腦依客觀判分能力處理；作圖及開放論證保留原題不自動評分。"
    "Are You Ready 分為章前診斷，不計本節掌握。Key point、Hint、學習時光機、漫畫及摘要非題。"
    "保留父題、子題、來源順序及原圖；不把 Word 內嵌答案放到學生題幹；不得猜分數及帶分數。"
)


def source_pair_stem(stem: str) -> str:
    # Only the actual student-edition suffix may differ; retain edition, unit,
    # publisher and title in the pairing identity. Do not pair teacher PDFs.
    return re.sub(r"\s*\(學\)\s*$", "", normalize(stem))


def source_pair_key(stem: str) -> str:
    """Pair official edition/volume/section filenames despite title typo.

    Actual header equality is separately required if titles differ.
    Never canonicalize a teacher edition suffix or unknown filenames.
    """
    value=source_pair_stem(stem)
    if re.search(r"\([^)]*\)$",value):return value
    match=re.match(r"^(\d+_\d{3}\u570b\u4e2d\u6578\u5b78[123][\u4e0a\u4e0b]\u8ab2\u672c_\d+-\d+)(?:_.+)?$",value)
    return match[1] if match else value


def assert_matching_section_headers(docx: Path,pdf: Path,section: str) -> dict:
    from zipfile import ZipFile
    from lxml import etree
    import fitz
    ns={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    with ZipFile(docx) as archive:root=etree.fromstring(archive.read("word/document.xml"))
    titles=[]
    for node in root.find("w:body",ns):
        text=normalize("".join(node.xpath(".//w:t/text()",namespaces=ns)))
        style=node.find("w:pPr/w:pStyle",ns)
        if style is not None and style.get("{"+ns["w"]+"}val")=="1-1" and re.match(r"^"+re.escape(section)+r"\s+",text):
            titles.append(re.sub(r"^"+re.escape(section)+r"\s+","",text))
    if len(set(titles))!=1:raise ValueError("junior_word_section_header_unverified")
    title=titles[0];key=re.sub(r"\s+","",section+title)
    with fitz.open(pdf) as doc:
        hit=next((i+1 for i,pg in enumerate(doc) if i<3 and key in re.sub(r"\s+","",normalize(pg.get_text(sort=True)))),None)
    if hit is None:raise ValueError("junior_pair_header_mismatch")
    return {"section_code":section,"section_title":title,"matching_pdf_page":hit,"title_filename_difference_verified":True}


def normalize(value: str) -> str:
    # NFKC flattens mathematical superscripts; retain these source glyphs.
    raised="⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿᵐ⁽⁾ᵃᵇᶜᵈ"
    return "".join(part if part and part[0] in raised else unicodedata.normalize("NFKC",part)
                   for part in re.split("(["+raised+"]+)",value or "")).strip()


# Labels may contain spaced Chinese glyphs in the PDF text layer.
_LABELS = (
    (r"例\s*題", "textbook_example", "basic"),
    (r"隨\s*堂(?:\s*練\s*習)?", "in_class_practice", "advanced"),
    (r"動\s*動\s*腦", "in_class_practice", "review"),
    (r"挑\s*錯(?:\s*題)?", "textbook_exercise", "assessment"),
)
_SECTION_ASSESS = re.compile(r"^(?:節\s*末\s*練\s*習|\d+\s*[-－]\s*\d+\s*練\s*習|習\s*作|練\s*習\s*題)\s*$")
_SELF_CHECK = re.compile(r"^(?:觀\s*念\s*)?(?:自\s*我\s*檢\s*核|自\s*我\s*評\s*量|觀\s*念\s*檢\s*核)\s*$")
_AUR = re.compile(r"Are\s*You\s*Ready", re.I)
_SIDEBAR = re.compile(r"^(?:Key\s*point|Hint|學習時光機|數學好好玩|數學好玩|數學史|漫畫|本節摘要|重點整理|主題\s*\d+)", re.I)
_NUMBERED = re.compile(r"^(\d{1,2})(?:[.、)）]\s*|\s{2,})(.*)$")
_SOLUTION = re.compile(r"^(?:解\s*[：:]?|答\s*[：:]|參考解法)\s*(.*)$")




def extract_word_markers(docx: Path) -> list[dict]:
    """Recover labels encoded as actual Word styles or image alt text.

    Kangxuan headings use a named example style and repeated label artwork.
    Label artwork does not count as a required mathematical stem figure.
    """
    from zipfile import ZipFile
    from lxml import etree
    ns = {"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main", "wp":"http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"}
    with ZipFile(docx) as z:
        root = etree.fromstring(z.read("word/document.xml"))
        styles = etree.fromstring(z.read("word/styles.xml")) if "word/styles.xml" in z.namelist() else None
    q = lambda name: "{"+ns["w"]+"}"+name
    style_names = {st.get(q("styleId")): (st.find("w:name",ns).get(q("val")) if st.find("w:name",ns) is not None else "") for st in styles.findall("w:style",ns)} if styles is not None else {}
    markers=[];anonymous_practice_art=[]
    for i,node in enumerate(root.find("w:body",ns)):
        style = node.find("w:pPr/w:pStyle",ns)
        style_id = style.get(q("val")) if style is not None else ""
        title = "".join(node.xpath(".//w:t/text()", namespaces=ns)).strip()
        labels = [desc.get("descr", "") for desc in node.xpath(".//wp:docPr", namespaces=ns)]
        if title and "例題標" in style_names.get(style_id, ""):
            markers.append({"body_index":i,"kind":"textbook_example","title":title,"style_id":style_id})
        for label in labels:
            kind = next((kind for value,kind in (("隨堂練習","in_class_practice"),("動動腦","thinking")) if value in label),None)
            if kind:
                markers.append({"body_index":i,"kind":kind,"label_art":label})
        if not title and style_id=="16" and node.tag==q("p"):
            blips=node.xpath('.//*[local-name()="blip"]')
            for ref in {b.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed") for b in blips}:
                if ref:anonymous_practice_art.append((i,ref))
    # CH2/CH3 artwork can lack alt text. A repeatedly identical single
    # embedded image in empty body style16, followed by practice table, is
    # the structural counterpart of the literal PDF practice label.
    counts=Counter(ref for _,ref in anonymous_practice_art)
    ranked=counts.most_common()
    if ranked and ranked[0][1]>=2 and (len(ranked)==1 or ranked[0][1]>ranked[1][1]):
        ref=ranked[0][0]
        existing={m["body_index"] for m in markers if m["kind"]=="in_class_practice"}
        repeated={idx for idx,rid in anonymous_practice_art if rid==ref}
        # If some labels have alt text, they must be the same repeated image;
        # no unrelated artwork can be appended on frequency alone.
        if not existing or existing.issubset(repeated):
            for idx in sorted(repeated-existing):
                markers.append({"body_index":idx,"kind":"in_class_practice","label_image_relationship":ref,"marker_basis":"repeated_empty_style16_image"})
        markers.sort(key=lambda m:m["body_index"])
    # Real Kangxuan practice content is a Word table; a following ordinary
    # textbook paragraph (not an answer/heading) supplies a strong end cue.
    # Only accept source-derived exact Chinese prefixes rather than page-specific
    # coordinates or numerical guesses.
    children=list(root.find("w:body",ns))
    from core.junior_kangxuan_1down_ch56_layout import recover_verified_caption_markers
    recover_verified_caption_markers(docx,children,markers)
    for index,marker in enumerate(markers):
        if marker["kind"]!="in_class_practice":continue
        boundary=markers[index+1]["body_index"] if index+1<len(markers) else len(children)
        saw_table=False
        for child_index in range(marker["body_index"]+1,boundary):
            node=children[child_index]
            if node.tag==q("tbl"):
                saw_table=True
                table_text="".join(node.xpath(".//w:t/text()",namespaces=ns))
                # A question paragraph immediately followed by a distinct
                # answer-style paragraph gives a reliable final text boundary.
                # Only use question punctuation, and avoid figure/drawing tasks.
                table_paragraphs=node.xpath(".//w:p",namespaces=ns)
                for j,par in enumerate(table_paragraphs[:-1]):
                    phrase="".join(par.xpath(".//w:t/text()",namespaces=ns)).strip()
                    next_style=table_paragraphs[j+1].find("w:pPr/w:pStyle",ns)
                    next_name=style_names.get(next_style.get(q("val")),"") if next_style is not None else ""
                    if phrase.endswith(("?","？")) and not re.search(r"圖|畫|標記|坐標",phrase) and re.search(r"解|答",next_name):
                        han=re.sub(r"[^\u4e00-\u9fff]","",phrase)
                        if len(han)>=8:marker["last_question_han_tail"]=han[-12:]
                marker.setdefault("table_activity_cues",[]).extend(cue for cue in ("星座圖","牡羊","活動","遊戲","圖案") if cue in table_text)
                continue
            if not saw_table or node.tag!=q("p"):continue
            sty=node.find("w:pPr/w:pStyle",ns);style_name=style_names.get(sty.get(q("val")),"") if sty is not None else ""
            phrase="".join(node.xpath(".//w:t/text()",namespaces=ns))
            chinese=re.sub(r"[^\u4e00-\u9fff]", "", phrase)
            if "內文" in style_name and "題" not in style_name and len(chinese)>=12 and not re.match(r"^\s*[(（\d]",phrase):
                marker["following_prose_prefix"]=chinese[:12]
                marker["following_prose_body_index"]=child_index
                break
    return markers



def recover_fraction_lines(page) -> tuple[list[dict], list[dict]]:
    """Reconstruct numeric stacked fractions only from explicit vector bars.

    A matching pair must have aligned horizontal glyphs and distinct baselines
    straddling the actual short dark fraction rule. Unknown shapes/expressions
    retain original text and are not declared converted. Reconnect only nearby
    fragments sharing the inline baseline; unrelated columns remain distinct.
    """
    import fitz
    lines=[]
    superscript_count=0
    raised_digits=str.maketrans("0123456789+-−－＋nm()abcd", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁻⁺ⁿᵐ⁽⁾ᵃᵇᶜᵈ")
    rawlines=[]
    for block in page.get_text("rawdict",flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES).get("blocks",[]):
        for line in block.get("lines",[]):
            spans=line.get("spans",[])
            if rawlines and len(spans)>=2 and abs(line.get("dir",(1,0))[1])<.02:
                prev=rawlines[-1];ps=prev.get("spans",[])
                last=next((c for sp in reversed(ps) for c in reversed(sp.get("chars",[])) if c["c"].strip()),None)
                first=next((c for c in spans[0].get("chars",[]) if c["c"].strip()),None)
                resume=next((c for c in spans[1].get("chars",[]) if c["c"].strip()),None)
                token="".join(c["c"] for c in spans[0].get("chars",[])).strip()
                if last and first and resume and re.fullmatch(r"[a-dnm0-9]+",token) and ps[-1].get("size",0)>0 and .55<=spans[0].get("size",0)/ps[-1]["size"]<=.82 and -.5<=first["bbox"][0]-last["bbox"][2]<=1.2 and abs(resume["origin"][1]-last["origin"][1])<1.5 and .3*ps[-1]["size"]<last["origin"][1]-first["origin"][1]<.72*ps[-1]["size"]:
                    spans[0]={**spans[0],"flags":spans[0].get("flags",0)|1}
                    prev["spans"].extend(spans);prev["bbox"]=tuple(fitz.Rect(prev["bbox"])|fitz.Rect(line["bbox"]));continue
            rawlines.append(line)
    for block in [{"lines":rawlines}]:
        for line in block.get("lines",[]):
            spans=line.get("spans",[])
            if any("chars" not in span for span in spans):
                return [],[]
            chars=[]
            base=None; previous=None
            for span in spans:
                span_chars=span.get("chars",[])
                token="".join(c["c"] for c in span_chars).strip()
                size=span.get("size",0)
                first=next((c for c in span_chars if c["c"].strip()),None)
                last=next((c for c in reversed(span_chars) if c["c"].strip()),None)
                raised=False
                if base is not None and previous is not None and first is not None and size and abs(line.get("dir",(1,0))[1])<.02:
                    base_char,base_size=base
                    gap=first["bbox"][0]-previous["bbox"][2]
                    rise=base_char["origin"][1]-first["origin"][1]
                    raised=(bool(span.get("flags",0)&1) and .55<=size/base_size<=.82 and .23*base_size<=rise<=.72*base_size and -.7<=gap<=1.8 and bool(re.fullmatch(r"(?:[0-9a-dnm+＋−－-]+|\(\s*\))",token)))
                for char in span_chars:
                    chars.append({**char,"c":char["c"].translate(raised_digits) if raised else char["c"],"font":span.get("font",""),"size":size,"color":span.get("color",0)})
                if raised:superscript_count+=1
                elif last is not None:
                    base=(last,size) if re.fullmatch(r"[0-9A-Za-z)）\]\|]",last["c"]) and size else None
                if last is not None:previous=last
            lines.append({"bbox":line["bbox"],"dir":line.get("dir",(1,0)),"chars":chars})
    if not lines:return [],[]
    flat=[(li,ci,c) for li,line in enumerate(lines) if abs(line["dir"][1])<.02 for ci,c in enumerate(line["chars"])]
    used=set(); groups=[]; observations=[]
    for drawing in page.get_drawings():
        r=drawing.get("rect");color=drawing.get("color")
        if r is None or color is None or max(color)>.35 or not 5<r.width<100 or r.height>.4 or not .15<float(drawing.get("width") or 0)<1:
            continue
        def stack(above):
            result=[]
            for li,ci,c in flat:
                if (li,ci) in used or not re.fullmatch(r"[0-9a-z()+−－＋×÷□⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿᵐ⁽⁾-]",c["c"]):continue
                x0,y0,x1,y1=c["bbox"];base=c["origin"][1]
                if x0<r.x0-.8 or x1>r.x1+.8:continue
                delta=base-r.y0
                if (above and -7<delta<-1) or (not above and 7<delta<15):
                    result.append((li,ci,c))
            # Raised exponent atoms may lie above the ordinary numerator
            # band. Attach only adjacent explicitly raised glyphs to a
            # selected same-stack base, not arbitrary text above a rule.
            for li,ci,c in flat:
                if (li,ci) in used or any(a==li and b==ci for a,b,_ in result) or c["c"] not in "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿᵐ⁽⁾□":continue
                if not r.x0-.8<=c["bbox"][0] or not c["bbox"][2]<=r.x1+.8:continue
                if any(-.8<=c["bbox"][0]-other["bbox"][2]<=1.5 and .6<=other["origin"][1]-c["origin"][1]<=8.5 for _,_,other in result):result.append((li,ci,c))
            return sorted(result,key=lambda item:item[2]["bbox"][0])
        upper,lower=stack(True),stack(False)
        if not upper or not lower:continue
        def parse_stack(seq):
            raw="".join(c["c"] for _,_,c in seq).translate(str.maketrans("−－＋","--+"))
            normal=[c for _,_,c in seq if c["c"] not in "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿᵐ⁽⁾□"]
            if not normal or max(c["origin"][1] for c in normal)-min(c["origin"][1] for c in normal)>1.4:return None
            if raw=="()":return r"\square"
            m=re.fullmatch(r"([+-]?\d+|\([+-]?\d+\))([⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿᵐ]+|⁽⁾|□)?",raw)
            compound=bool(re.fullmatch(r"[+-]?(?:\d*[a-z]|\d+)(?:[+×÷-](?:\d*[a-z]|\d+))*",raw))
            if not m and not compound:return None
            for aa,bb in zip(seq,seq[1:]):
                gap=bb[2]["bbox"][0]-aa[2]["bbox"][2]
                if not (-.5<=gap<=(4.5 if m and m[1].startswith("(") else 2.6) or (aa[2]["c"]=="⁽" and bb[2]["c"]=="⁾")):return None
            if compound and not m:return raw.replace("×",r"\times ").replace("÷",r"\div ")
            if m[2] in {"⁽⁾","□"}:return m[1]+r"^{\square}"
            if m[2]:return m[1]+"^{"+m[2].translate(str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿᵐ","0123456789+-nm"))+"}"
            return m[1]
        a,b=parse_stack(upper),parse_stack(lower)
        if a is None or b is None or b=="0":continue
        center=lambda seq:(seq[0][2]["bbox"][0]+seq[-1][2]["bbox"][2])/2
        if abs(center(upper)-center(lower))>2:continue
        ids={(li,ci) for li,ci,_ in upper+lower};used.update(ids)
        glyph={**upper[0][2],"c":r"\(\frac{"+a+"}{"+b+r"}\)","bbox":tuple(r),"origin":(r.x0,r.y0+4.7)}
        li_set={li for li,_,_ in upper+lower}
        groups.append({"rows":li_set,"glyphs":[glyph],"baseline":r.y0+4.7})
        observations.append({"bar_bbox":list(r),"numerator_digits":len(a),"denominator_digits":len(b),"verified":False})
    if not groups and not superscript_count:return [],[]
    # Expand groups transitively via nearby fragments on the same text line.
    def bounds(ids):
        return min(lines[i]["bbox"][0] for i in ids),max(lines[i]["bbox"][2] for i in ids)
    changed=True
    while changed:
        changed=False
        for g in groups:
            x0,x1=bounds(g["rows"])
            for i,line in enumerate(lines):
                if i in g["rows"] or abs(line["dir"][1])>.02:continue
                if max(0,x0-line["bbox"][2],line["bbox"][0]-x1)>18:continue
                if not any(c["c"].strip() and abs(c["origin"][1]-g["baseline"])<2.5 for c in line["chars"]):continue
                g["rows"].add(i);changed=True
        for i,g in enumerate(groups):
            for j in range(i+1,len(groups)):
                h=groups[j]
                if g["rows"] & h["rows"] and abs(g["baseline"]-h["baseline"])<2.5:
                    g["rows"] |= h["rows"];g["glyphs"]+=h["glyphs"];groups.pop(j);changed=True;break
            if changed:break
    out=[];merged=set()
    def make_line(chars, bbox, direction):
        spans=[]
        for c in chars:
            # Keep original font/color for label and parent badge geometry.
            spans.append({"text":c["c"],"bbox":c["bbox"],"font":c["font"],"size":c["size"],"color":c["color"]})
        return {"bbox":bbox,"dir":direction,"spans":spans}
    for g in groups:
        if merged & g["rows"]:continue
        merged|=g["rows"]
        chars=[c for i in g["rows"] for j,c in enumerate(lines[i]["chars"]) if (i,j) not in used]+g["glyphs"]
        # PDF spaces whose baselines belong to stacked numerator/denominator
        # are layout artifacts; real inline spaces remain.
        chars=[c for c in chars if c["c"].strip() or abs(c["origin"][1]-g["baseline"])<3]
        chars.sort(key=lambda c:c["bbox"][0])
        x0,x1=bounds(g["rows"])
        out.append(make_line(chars,(x0,g["baseline"]-11,x1,g["baseline"]+4),(1,0)))
    for i,line in enumerate(lines):
        if i not in merged:out.append(make_line(line["chars"],line["bbox"],line["dir"]))
    # Recombine contiguous identical-font spans: label detectors use font/size
    # and an entire numeric badge, while equation tokens remain indivisible.
    for line in out:
        combined=[]
        for sp in line["spans"]:
            if combined and all(combined[-1][k]==sp[k] for k in ("font","size","color")) and not sp["text"].startswith(r"\(") and not combined[-1]["text"].endswith(r"\)"):
                last=combined[-1];last["text"]+=sp["text"];a,b=last["bbox"],sp["bbox"]
                last["bbox"]=(min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3]))
            else:combined.append(sp.copy())
        line["spans"]=combined
    return out,observations




def merge_comparison_boxes(rows: list[dict], drawings: list[dict]) -> list[dict]:
    """Preserve actual small unfilled comparison square between two operands."""
    removed=set();add=[]
    for d in drawings:
        r=d.get("rect");color=d.get("color");items=d.get("items",[])
        if r is None or color is None or max(color)>=.35 or d.get("fill") is not None or len(items)!=1:
            continue
        if not 8<r.width<22 or abs(r.width-r.height)>1 or not items[0] or items[0][0]!="re":continue
        cy=(r.y0+r.y1)/2
        near=[row for row in rows if id(row) not in removed and abs((row["bbox"][1]+row["bbox"][3])/2-cy)<4]
        left=next((row for row in near if row["bbox"][2]<=r.x0+2 and abs(row["bbox"][2]-r.x0)<5 and row["text"].strip()),None)
        right=next((row for row in near if row["bbox"][0]>=r.x1-2 and abs(row["bbox"][0]-r.x1)<5 and row["text"].strip()),None)
        if left and right:
            a,b=normalize(left["text"]),normalize(right["text"])
            if not (re.match(r"^\(\d+\)",a) or (a.endswith("\u5728") and b.startswith("\u4e2d"))):continue
            removed.update((id(left),id(right)))
            row={**left,"text":a+" \u25a1 "+b,"bbox":(left["bbox"][0],min(left["bbox"][1],right["bbox"][1]),right["bbox"][2],max(left["bbox"][3],right["bbox"][3]))}
            row["spans"]=left["spans"]+[{"text":" \u25a1 ","bbox":tuple(r),"font":"source_vector_box","size":0,"color":0}]+right["spans"]
            add.append(row);continue
        # Reconstructed fraction line may already span both operands. Use its
        # individually positioned nonspace glyph runs; never infer a square
        # from a merely large whitespace gap.
        for row in near:
            if row["bbox"][0]>=r.x0 or row["bbox"][2]<=r.x1:continue
            a="".join(sp["text"] for sp in row["spans"] if sp["bbox"][2]<=r.x0+2)
            b="".join(sp["text"] for sp in row["spans"] if sp["bbox"][0]>=r.x1-2)
            if a.strip() and b.strip() and re.match(r"^\(\d+\)",normalize(a)):
                removed.add(id(row));add.append({**row,"text":normalize(a)+" \u25a1 "+normalize(b)});break
    return [row for row in rows if id(row) not in removed]+add


def merge_numbered_answer_columns(rows: list[dict], width: float) -> list[dict]:
    """Recover paired horizontally separated subquestion rows with blank fields.

    Restrict to consecutive explicit subpart markers and cell-terminal
    punctuation on the same baseline. Other columns remain untouched.
    """
    parts=[r for r in rows if re.match(r"^\(\d+\)",normalize(r["text"]))]
    removed=set(); additions=[]
    for left in parts:
        n=int(re.match(r"^\((\d+)\)",normalize(left["text"]))[1])
        right=next((r for r in parts if r["x"]-left["x"]>width*.24 and abs(r["y"]-left["y"])<4
                    and int(re.match(r"^\((\d+)\)",normalize(r["text"]))[1])==n+1),None)
        if right is None:continue
        terminals=[]
        for cell,limit in ((left,right["x"]),(right,width)):
            punct=[r for r in rows if id(r) not in removed and normalize(r["text"])=="\u3002"
                   and cell["bbox"][2]<r["x"]<limit and abs(r["y"]-cell["y"])<4]
            if len(punct)!=1:break
            terminals.append((cell,punct[0]))
        if len(terminals)!=2:continue
        y=min(left["y"],right["y"])
        for j,(cell,punct) in enumerate(terminals):
            removed.update((id(cell),id(punct)))
            row={**cell,"text":cell["text"].rstrip()+" ____\u3002","y":y+j*.01}
            additions.append(row)
    return [r for r in rows if id(r) not in removed]+additions


def pdf_layout_lines(page, *, word_markers=None, side_regions=None, fraction_regions=None) -> list[str]:
    """Use actual Kangxuan typography; text-only result remains provisional.

    The badge in some headings and the numeric parent markers are independent
    PDF spans. Identify by font family, relative column and size, not hardcoded
    page numbers. The right-hand concept-check column is separate from summary.
    """
    import fitz
    rows=[]
    reconstructed, fractions=recover_fraction_lines(page)
    if fraction_regions is not None:
        fraction_regions.extend({**obs,"pdf_page":page.number+1} for obs in fractions)
    blocks=[{"lines":reconstructed}] if reconstructed else page.get_text("dict",flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES).get("blocks",[])
    for block in blocks:
        for line in block.get("lines",[]):
            x0,y0,x1,y1=line.get("bbox",(0,0,0,0))
            if y0 < 30 or y1 > page.rect.height-24: continue
            spans=line.get("spans",[]);text="".join(span.get("text","") for span in spans)
            if text.strip(): rows.append({"y":y0,"x":x0,"bbox":(x0,y0,x1,y1),"direction":line.get("dir",(1,0)),"text":text,"spans":spans})
    rows=merge_comparison_boxes(rows,page.get_drawings())
    rows=merge_numbered_answer_columns(rows,page.rect.width)
    # Actual example badge, not repeated pedagogical title in body. All
    # observed sections use Arial-BoldMT white digit in the left label art.
    badges=[]
    for row in rows:
        badge=next((sp for sp in row["spans"] if "Arial-Bold" in sp.get("font","") and 21.3<sp.get("size",0)<22.2 and sp.get("color")==0xffffff and re.fullmatch(r"\d{1,2}",normalize(sp.get("text",""))) and sp["bbox"][0]<page.rect.width*.27),None)
        if badge is not None:badges.append((row,badge))
    if badges:
        remove=set();new=[]
        titles=[_compact(m.get("title","")) for m in (word_markers or []) if m["kind"]=="textbook_example"]
        for row,badge in badges:
            bx,by=badge["bbox"][:2];number=normalize(badge["text"])
            nearby=[]
            for other in rows:
                if other is row or other["x"]<bx+18 or not -5<=other["y"]-by<=30:continue
                compact=re.sub(r"\d+$","",_compact(other["text"]))
                match=any(len(compact)>=4 and (title.startswith(compact) or compact.startswith(title)) for title in titles)
                heading=any("W7" in sp.get("font","") and 13<sp.get("size",0)<15 for sp in other["spans"])
                if match or (heading and other["x"]<bx+95):nearby.append(other)
            remove.add(id(row))
            if nearby:
                # Usually one title row; exclude only adjacent heading art,
                # never global title matches in explanatory text.
                nearest=min(nearby,key=lambda r:abs(r["y"]-(by+10)))
                remove.add(id(nearest))
            new.append({"y":by,"x":bx,"bbox":tuple(badge["bbox"]),"direction":(1,0),"spans":[],"text":"@kangxuan-example:"+number})
        rows=[r for r in rows if id(r) not in remove]+new
    rows.sort(key=lambda row:(round(row["y"],1),row["x"]))
    has_self_check=any("自我檢核" in normalize(row["text"]).replace(" ","") for row in rows)
    has_pretest=any(_AUR.search(row["text"]) for row in rows)
    result=["@kangxuan-layout"]; aur_index=0; used=set()
    # The solution label is a separate small grey glyph. Its text lies
    # slightly lower than the first actual solution line, so geometrically
    # order it before the neighbouring answer line instead of leaking that line.
    solution_rows=[row for row in rows if normalize(row["text"])=="解" and
                   any("W7" in span.get("font","") and 9<span.get("size",0)<12 for span in row["spans"])]
    for row in solution_rows: row["y"]-=23
    rows.sort(key=lambda row:(round(row["y"],1),row["x"]))
    # Independent activity can overlap the regular exercise vertically. Only
    # isolate the right region when its rotated instructions have explicit
    # activity/action cues, a complex adjacent graphic, and the corresponding
    # Word practice tables do not contain those activity cues. Retain bbox as
    # reference-only evidence, rather than lose the optional source.
    rotated=[row for row in rows if row["x"]>page.rect.width*.45 and abs(row["direction"][1])>.10]
    # Curved captions include near-horizontal glyph runs; grow only through
    # immediately adjacent same-font/size lines in the same vertical region.
    # This keeps the full activity instruction together without assuming all
    # graphic text is itself a rotated span.
    def same_caption(a,b):
        if not a["spans"] or not b["spans"]:return False
        af,bf=a["spans"][0],b["spans"][0]
        if af.get("font")!=bf.get("font") or abs(af.get("size",0)-bf.get("size",0))>.35:return False
        ax0,ay0,ax1,ay1=a["bbox"];bx0,by0,bx1,by1=b["bbox"]
        horizontal_gap=max(0,ax0-bx1,bx0-ax1); vertical_gap=max(0,ay0-by1,by0-ay1)
        return horizontal_gap<=12 and vertical_gap<=10 and abs(ay0-by0)<=20
    changed=True
    while changed:
        changed=False
        for row in rows:
            if row["x"]>page.rect.width*.45 and row not in rotated and any(same_caption(row,existing) for existing in rotated):
                rotated.append(row);changed=True
    activity_text=re.sub(r"[^\u4e00-\u9fff]", "", "".join(normalize(row["text"]) for row in sorted(rotated,key=lambda row:row["x"])))
    topics={cue for cue in ("星座圖","牡羊","活動","遊戲","圖案") if cue in activity_text}
    actions={cue for cue in ("連接","連線","排序","小到大","找出") if cue in activity_text}
    word_topics={cue for marker in (word_markers or []) for cue in marker.get("table_activity_cues",[])}
    if rotated and topics and actions and word_markers is not None and not (topics & word_topics):
        prompt_top=min(row["bbox"][1] for row in rotated)
        candidates=[]
        for drawing in page.get_drawings():
            rect=drawing.get("rect")
            if rect is not None and len(drawing.get("items",[]))>=100 and rect.x0>page.rect.width*.47 and .10*page.rect.width<rect.width and abs(rect.y1-prompt_top)<65:
                candidates.append(rect)
        # A single illustration is often composed of several overlaid vector
        # paths. Accept one connected graphic group only, not several unrelated
        # graphics or a guessed fixed page rectangle.
        rect=None
        if candidates:
            merged=fitz.Rect(candidates[0]);remaining=list(candidates[1:]);progress=True
            while remaining and progress:
                progress=False
                for other in list(remaining):
                    if merged.intersects(other):
                        merged |= other;remaining.remove(other);progress=True
            if not remaining:rect=merged
        if rect is not None:
            for i,row in enumerate(rows):
                x0,y0,x1,y1=row["bbox"];cx=(x0+x1)/2;cy=(y0+y1)/2
                if row in rotated or (rect.x0-8<=cx<=rect.x1+8 and rect.y0-8<=cy<=rect.y1+8):used.add(i)
            if side_regions is not None:
                side_regions.append({"pdf_page":page.number+1,"kind":"optional_activity_reference", "image_bbox":list(rect),
                    "instruction_bbox":[min(r["bbox"][0] for r in rotated),min(r["bbox"][1] for r in rotated),max(r["bbox"][2] for r in rotated),max(r["bbox"][3] for r in rotated)],
                    "grading":"reference_only", "verified":False})
    # A PDF number-line drawing may be pure vector paths rather than an image.
    # Horizontal dark thin axis plus ticks is a strong candidate; even a blank
    # axis is kept as provisional for drawing tasks. Keep in geometric order
    # without importing any solution-region or unrelated artwork.
    drawings=page.get_drawings()
    for drawing in drawings:
        rect=drawing.get("rect");color=drawing.get("color")
        if rect is None or color is None or max(color)>=.35 or rect.width<page.rect.width*.15 or rect.height>1.5:
            continue
        if rect.x0<25 or rect.x1>page.rect.width or rect.y0<40 or rect.y1>page.rect.height-30:continue
        ticks=[d["rect"] for d in drawings if d.get("rect") is not None and d["rect"].width<1.5 and 3<d["rect"].height<18 and
               d["rect"].x0>=rect.x0-1 and d["rect"].x1<=rect.x1+1 and abs((d["rect"].y0+d["rect"].y1)/2-rect.y0)<4]
        # Store the axis bbox, not a guessed final crop: the complete tick
        # labels/point annotation extent is still a required visual check.
        # Derive tight label-aware crop from actual standalone coordinate
        # annotations (not surrounding prose or guessed fixed-height padding).
        graph_labels=[]
        for r in rows:
            x0,y0,x1,y1=r["bbox"]
            label=normalize(r["text"])
            if x0>=rect.x0-12 and x1<=rect.x1+12 and y0>=rect.y0-29 and y1<=rect.y0+34 and re.fullmatch(r"(?:[A-Z]|[-+]?\d+(?:\.\d+)?|\(\s*\))",label):
                graph_labels.append(r)
        ymin=min([rect.y0-8]+[r["bbox"][1]-.7 for r in graph_labels]);ymax=max([rect.y0+8]+[r["bbox"][3]+2 for r in graph_labels])
        crop=fitz.Rect(rect.x0-14,ymin,rect.x1+18,ymax)&page.rect
        meta={"axis_bbox":list(rect),"crop_bbox":list(crop),"tick_count":len(ticks),"verified":False}
        if len(ticks)>=3:
            used.update(i for i,r in enumerate(rows) if r in graph_labels)
        rows.append({"y":rect.y0,"x":rect.x0,"bbox":tuple(rect),"direction":(1,0),
                     "text":"@kangxuan-vector:"+json.dumps(meta,separators=(",",":")),"spans":[]})
    # Indices in used and thinking markers refer to the old order; preserve
    # excluded rows by identity, then sort and rebuild exclusions.
    removed={id(rows[i]) for i in used}
    rows.sort(key=lambda row:(round(row["y"],1),row["x"]))
    used={i for i,row in enumerate(rows) if id(row) in removed}
    history_rows=[row for row in rows if re.search(r"數學史|數學好好玩",normalize(row["text"])) or normalize(row["text"])=="數學遊戲"]
    history_boundary=None
    if history_rows:
        headline=min(row["y"] for row in history_rows)
        # title artwork often starts slightly above the literal history label.
        adjacent=[row["y"] for row in rows if abs(row["y"]-headline)<22 and abs(row["direction"][1])>.05 and any(span.get("size",0)>15 for span in row["spans"])]
        history_boundary=min([headline]+adjacent)
    history_started=False
    # Decorative characters may be individual rotated spans with differing y.
    # Group the 3 adjacent glyphs by x and near baseline even when text order
    # from the PDF engine is not the reading order.
    thinking_groups={}
    for i,row in enumerate(rows):
        if normalize(row["text"]) != "動":continue
        candidates=sorted([(j,m) for j,m in enumerate(rows) if normalize(m["text"]) in {"動","腦"} and abs(m["y"]-row["y"])<=12 and abs(m["x"]-row["x"])<=70],key=lambda entry:entry[1]["x"])
        for k in range(len(candidates)-2):
            triple=candidates[k:k+3]
            if "".join(normalize(m["text"]) for _,m in triple)=="動動腦":
                ids={j for j,_ in triple};thinking_groups[min(ids)]=ids;break
    for i,row in enumerate(rows):
        if i in used:continue
        if history_boundary is not None and row["y"]>=history_boundary and not history_started:
            result.append("數學史");history_started=True
        if i in thinking_groups:
            result.append("動動腦");used.update(thinking_groups[i]);continue
        text=normalize(row["text"]);x=row["x"];y=row["y"];spans=row["spans"]
        if row in solution_rows:
            result.append("解");continue
        if text.startswith("@kangxuan-vector:"):
            if has_self_check and x < page.rect.width*.60:continue
            result.append(text);continue
        if x<page.rect.width*.20 and row["bbox"][2]<page.rect.width*.24 and spans and all(0<sp.get("size",0)<11.3 for sp in spans):continue
        if has_self_check and x>page.rect.width*.60 and spans and all("DFKaiShu" in sp.get("font","") and sp.get("color",0)>0x222222 for sp in spans):
            result.append("@kangxuan-annotation:"+text);continue
        if has_pretest and x < page.rect.width*.48 and not _AUR.search(text): continue
        if has_self_check and x < page.rect.width*.60: continue
        if re.fullmatch(r"\d+",text) and any("Arial-Bold" in sp.get("font","") and sp.get("size",0)>20 and sp.get("color")==0xffffff for sp in spans):continue
        if re.match(r"^解答詳見",text):continue
        # Small marginal example references are not student response fields.
        if re.fullmatch(r"P\.\s*\d+\s*(?:例\s*\d+(?:、(?:P\.\s*\d+\s*)?例\s*\d+)*|(?:上方|下方)?隨堂)?",text):continue
        text=re.sub(r"(?:^|\s+)P\.\s*\d+\s*(?:例\s*\d+|內文)(?:、(?:P\.\s*\d+\s*)?(?:例\s*\d+|內文))*(?=\s|$)"," ",text).strip()
        # Graphic heading may contain only first glyph (自), while numeric
        # markers have rounded-bold font; retain actual section parent order.
        if text=="自" and any("W7" in span.get("font", "") and span.get("size",0)>20 for span in spans):
            result.append("節末練習"); continue
        if text in {"動", "動動", "挑錯"}:
            joined="".join([text]+[normalize(other["text"]) for j,other in enumerate(rows) if j>i and abs(other["y"]-y)<=6 and x<other["x"]<x+65 and normalize(other["text"]) in {"動","腦","題"}])
            if joined in {"動動腦","挑錯題"}:
                for j,other in enumerate(rows):
                    if j>i and abs(other["y"]-y)<=6 and x<other["x"]<x+65 and normalize(other["text"]) in {"動","腦","題"}:used.add(j)
                result.append(joined);continue
        badge=next((span for span in spans if "ArialRounded" in span.get("font", "") and re.fullmatch(r"\d{1,2}",normalize(span.get("text", "")))),None)
        if badge:
            badge_x=badge["bbox"][0];left=badge_x<page.rect.width*.16;right=has_self_check and badge_x>page.rect.width*.60
            if left or right:
                number=normalize(badge["text"]); rest="".join(span.get("text", "") for span in spans if span is not badge).strip()
                result.append(f"@kangxuan-numbered:{number}. {rest}");continue
        if has_pretest and x>page.rect.width*.48 and any("W7" in span.get("font", "") and 11< span.get("size",0)<14 for span in spans) and not _AUR.search(text):
            aur_index+=1;result.append(f"@kangxuan-pretest:{aur_index}. {text}");continue
        result.append(text)
    return result


def parse_student_pdf_lines(pages: list[list[str]], example_titles: list[str] | None = None, nonquestion_prefixes: list[str] | None = None, question_tails: list[str] | None = None) -> list[dict[str, Any]]:
    """Detect provisional parents from the student PDF text layer; do not split (1)/(2)."""
    parents: list[dict] = []
    current = None
    bucket = None
    hidden = False
    counters: Counter = Counter()
    examples = [_compact(x) for x in (example_titles or []) if len(_compact(x)) >= 4]

    def start(label, source_type, stage, page, line, text="", kind=None):
        nonlocal current, hidden
        counters[source_type] += 1
        current = {"label": label, "source_type": source_type, "stage_hint": stage,
                   "kind": kind or source_type, "ordinal": len(parents) + 1,
                   "type_ordinal": counters[source_type], "pdf_page": page, "pdf_line": line,
                   "stem_lines": [text] if text else [], "pdf_pages": [page]}
        parents.append(current)
        hidden = False

    physical_examples=any(line.startswith("@kangxuan-example:") for lines in pages for line in lines)
    for page, lines in enumerate(pages, 1):
        # Do not append the next page's exposition to the previous parent.
        # Unverified cross-page continuations remain a review blocker.
        previous=current;current=None;hidden=False
        # A printed assessment may continue on the following page. Carry
        # only when the first numbered subpart is exactly the next subpart.
        if previous and previous["kind"]=="section_assessment":
            prior_numbers=[int(m[1]) for v in previous.get("stem_lines",[]) for m in [re.match(r"^\((\d+)\)",normalize(v))] if m]
            first=next((normalize(v) for v in lines if normalize(v) and v!="@kangxuan-layout" and not v.startswith("@kangxuan-vector:")),"")
            m=re.match(r"^\((\d+)\)",first)
            if prior_numbers and m and int(m[1])==max(prior_numbers)+1:current=previous
        geometric_pretest = any(line.startswith("@kangxuan-pretest:") for line in lines)
        physical_layout = "@kangxuan-layout" in lines
        for no, raw in enumerate(lines, 1):
            line = normalize(raw)
            if not line or line == "@kangxuan-layout":
                continue
            if line.startswith("@kangxuan-example:"):
                # Keep label compatible with previous source anchors; actual
                # printed badge number is independently captured as evidence.
                start("例題","textbook_example","basic",page,no,kind="textbook_example")
                current["printed_example_number"]=int(line.removeprefix("@kangxuan-example:"))
                bucket=None;continue
            if re.fullmatch(r"\d{1,3}", line) and (not physical_layout or current is None):
                continue
            if _AUR.search(line):
                bucket = ("in_class_practice", "prerequisite", "pretest"); current = None; hidden = False; continue
            if _SECTION_ASSESS.match(line):
                bucket = ("textbook_exercise", "assessment", "section_assessment"); current = None; hidden = False; continue
            if _SELF_CHECK.match(line):
                bucket = ("in_class_practice", "basic", "concept_check"); current = None; hidden = False; continue
            chinese_line=re.sub(r"[^\u4e00-\u9fff]", "", line)
            if current and current.get("kind")=="in_class_practice" and any(chinese_line.startswith(prefix) for prefix in (nonquestion_prefixes or []) if len(prefix)>=8):
                current["boundary_evidence"]={"kind":"word_table_following_prose","pdf_page":page,"pdf_line":no}
                current=None;bucket=None;hidden=True;continue
            if current and current["kind"]=="in_class_practice" and current["stem_lines"] and re.match(r"^(?:由前面的討論可以知道|由例\s*\d+\s*與隨堂練習可知)\s*[:：,，]",line):
                current["boundary_evidence"]={"kind":"explicit_pedagogical_exposition_marker","pdf_page":page,"pdf_line":no}
                current=None;bucket=None;hidden=True;continue
            if current and current["kind"]=="in_class_practice" and current["stem_lines"] and (line in {"圖解筆記","質數篩檢法"} or (re.match(r"^我們也可以利用計算機來檢驗",line) and any(re.match(r"^\(\d+\)",v) for v in current["stem_lines"])) or (re.match(r"^在第\s*\d+\s*章我們學過",line) and any(re.match(r"^\(\d+\)",v) for v in current["stem_lines"])) or (re.match(r"^有些計算機上會有",line) and any(re.match(r"^\(\d+\)",v) for v in current["stem_lines"])) or (re.match(r"^因為",line) and len([v for v in current["stem_lines"] if re.match(r"^\(\d+\)",v)])>=2 and "計算下列各式" in current["stem_lines"][0])):
                current["boundary_evidence"]={"kind":"explicit_post_exercise_note","pdf_page":page,"pdf_line":no}
                current=None;bucket=None;hidden=True;continue
            if current and current["kind"] in ("challenge","section_assessment") and line.startswith("學完本章的數學概念後"):
                current=None;hidden=True;continue
            if _SIDEBAR.match(line):
                current = None; bucket = None; hidden = True; continue
            found = False
            # Example badge number is often a graphic/OLE, with title and
            # optional lesson code left in the PDF text layer. Match Word
            # heading titles conservatively rather than guess by numeric dose.
            compact = _compact(line)
            for ex_title in ([] if physical_examples else examples):
                comparable = re.sub(r"\d+$", "", compact)
                if comparable and len(comparable) >= 4 and (ex_title.startswith(comparable) or comparable.startswith(ex_title)):
                    start("例題", "textbook_example", "basic", page, no, kind="textbook_example")
                    bucket = None; found = True; break
            if found: continue
            for pattern, source_type, stage in _LABELS:
                match = re.match(r"^(" + pattern + r")(?:\s*(\d+))?\s*[:：.、]?\s*(.*)$", line)
                if match:
                    if physical_examples and physical_layout and source_type=="textbook_example":continue
                    label = re.sub(r"\s+", "", match.group(1)) + (match.group(2) or "")
                    start(label, source_type, stage, page, no, match.group(3), "thinking" if stage == "review" else ("challenge" if stage == "assessment" else None))
                    bucket = None; found = True; break
            if found:
                continue
            pretest_marker = line.startswith("@kangxuan-pretest:")
            numbered_marker = line.startswith("@kangxuan-numbered:")
            if pretest_marker:
                line=line.removeprefix("@kangxuan-pretest:")
            if numbered_marker:
                line=line.removeprefix("@kangxuan-numbered:")
            n = _NUMBERED.match(line)
            allow_parent = (pretest_marker or not geometric_pretest) if bucket and bucket[2]=="pretest" else (numbered_marker or not physical_layout)
            if bucket and n and allow_parent:
                start(n.group(1), *bucket[:2], page, no, n.group(2), bucket[2]); continue
            if current and current["kind"]=="textbook_example" and re.match(r"^想法(?:\s|$)",line):
                hidden=True;continue
            if current and current["kind"]=="in_class_practice" and re.fullmatch(r"答案[:：]",line) and current["stem_lines"] and current["stem_lines"][-1].endswith("?"):
                hidden=True;current=None;continue
            if _SOLUTION.match(line) and current is not None and current["kind"] == "textbook_example" and not (not current["stem_lines"] and re.match(r"^解(?:一元一次方程式|下列|方程式)",line)):
                hidden = True; continue
            if line.startswith("@kangxuan-vector:"):
                if current is not None and not hidden:
                    candidate=json.loads(line.removeprefix("@kangxuan-vector:"))
                    candidate["pdf_page"]=page
                    current.setdefault("vector_figure_candidates",[]).append(candidate)
                continue
            if line.startswith("@kangxuan-annotation:"):
                if current is not None and not hidden:current.setdefault("source_annotations",[]).append(line.removeprefix("@kangxuan-annotation:"))
                continue
            if current is not None and not hidden:
                current["stem_lines"].append(line)
                if page not in current["pdf_pages"]: current["pdf_pages"].append(page)
                if current["kind"]=="in_class_practice" and line.endswith(("?","？")):
                    han=re.sub(r"[^\u4e00-\u9fff]","","".join(current["stem_lines"]))
                    next_line=next((normalize(v) for v in lines[no:] if normalize(v) and not v.startswith("@kangxuan-vector:")),"")
                    pending_subpart=bool(re.match(r"^(?:\(\d+\)|\d+\.)",next_line))
                    if not pending_subpart and any(han.endswith(tail) for tail in (question_tails or []) if len(tail)>=8):
                        current["boundary_evidence"]={"kind":"word_last_question_before_answer","pdf_page":page,"pdf_line":no}
                        current=None;bucket=None;hidden=True
    assessment_order=0
    for parent in parents:
        stem_lines=parent.pop("stem_lines")
        # Two explicit subpart tokens can share one source baseline. Split at
        # a substantial column gap, never at single-spaced parentheses inside a formula.
        stem_lines=[piece for value in stem_lines for piece in re.split(r"\s{2,}(?=\(\d+\)\s+)",value) if piece]
        # Complete contiguous explicitly numbered subparts may arrive inverted
        # by slight baseline differences in adjacent columns. Restore their
        # printed numbering; never reorder multiline or separately nested rows.
        subpart=re.compile(r"^\((\d+)\)\s*\S")
        i=0
        while i<len(stem_lines):
            if not subpart.match(stem_lines[i]):i+=1;continue
            j=i+1
            while j<len(stem_lines) and subpart.match(stem_lines[j]):j+=1
            numbers=[int(subpart.match(v)[1]) for v in stem_lines[i:j]]
            if len(numbers)>1 and sorted(numbers)==list(range(min(numbers),max(numbers)+1)):
                stem_lines[i:j]=sorted(stem_lines[i:j],key=lambda v:int(subpart.match(v)[1]))
            i=j
        # A duplicate unlabeled option expression immediately after a complete
        # explicit numbered option list belongs to the worked solution.
        if parent["kind"]=="textbook_example" and len(stem_lines)>3 and re.fullmatch(r"[0-9×÷+−⁰¹²³⁴⁵⁶⁷⁸⁹ⁿᵐ ]+",stem_lines[-1]):
            option_values=[re.sub(r"^\(\d+\)\s*","",v).strip() for v in stem_lines[:-1] if subpart.match(v)]
            if len(option_values)>=3 and stem_lines[-1].strip() in option_values:stem_lines.pop()
        if parent["kind"]=="in_class_practice" and len(stem_lines)>2 and re.fullmatch(r"標準分解式與(?:最大公因數|最小公倍數)",stem_lines[-1]):stem_lines.pop()
        if parent["kind"]=="textbook_example" and len(stem_lines)>1:
            while stem_lines and (stem_lines[-1] in {"通分,","通分"} or re.fullmatch(r"\d+\s*個\s*\(-?\d+\s*\)",stem_lines[-1]) or re.match(r"^\(\d+\)\s*因為",stem_lines[-1]) or re.fullmatch(r"=[0-9.]+\s*kg",stem_lines[-1])):stem_lines.pop()
        if parent.get("source_annotations"):
            stem_lines.extend("（圖中註記："+annotation+"）" for annotation in parent["source_annotations"])
        if parent["kind"]=="textbook_example" and len(stem_lines)>2:
            j=1
            while j<len(stem_lines) and subpart.match(stem_lines[j]):j+=1
            numbers=[int(subpart.match(v)[1]) for v in stem_lines[1:j]]
            if len(numbers)>1 and sorted(numbers)==list(range(min(numbers),max(numbers)+1)):stem_lines[1:j]=sorted(stem_lines[1:j],key=lambda v:int(subpart.match(v)[1]))
        # Four printed one-line choices may be read in alternating column order.
        # Restore only a complete A-D set; don't alter answer selection identity.
        if len(stem_lines)>=4 and all(re.match(r"^[A-D]\s+\S",v) for v in stem_lines[-4:]) and {v[0] for v in stem_lines[-4:]}==set("ABCD"):
            stem_lines[-4:]=sorted(stem_lines[-4:],key=lambda v:v[0])
        stem="\n".join(stem_lines)
        if "填入適當的數" in stem and "等號成立" in stem and re.search(r"[⁰¹²³⁴⁵⁶⁷⁸⁹]",stem):
            stem=re.sub(r"(?<=[0-9)])□","^□",stem)
        parent["student_stem"]=re.sub(r"(\d+)⁽\s*⁾",lambda match:r"\("+match[1]+r"^{\square}\)",stem)
        parent["mastery_scope"] = "prerequisite_diagnostic" if parent["kind"]=="pretest" else "section"
        if parent["kind"] in {"section_assessment", "challenge"}:
            assessment_order += 1
            parent["chapter_assessment_order"] = assessment_order
        stem=parent["student_stem"]
        if parent.get("vector_figure_candidates"):
            parent["vector_figure_candidates"]=[candidate for candidate in parent["vector_figure_candidates"]
                if candidate["tick_count"]>=3 or ("數線" in stem and "標記" in stem)]
        if re.search(r"畫出|畫在|畫一|標記.*點|數線.*標記|連線",stem):
            parent["grading_hint"]="reference_or_mixed_review"
        elif parent["kind"]=="thinking" or re.search(r"說明|解釋|理由|證明",stem):
            parent["grading_hint"]="objective_parts_review"
        else:
            parent["grading_hint"]="objective_candidate_unverified"
    return parents


def _compact(value: str) -> str:
    # Do not infer numeric equivalence: matching identifies evidence, not grade.
    return re.sub(r"[^\w\u4e00-\u9fff]", "", normalize(value))


def align_word_evidence(parents: list[dict], paragraphs: list[dict]) -> None:
    """Monotonic, conservative lexical evidence; ambiguity is always a blocker."""
    cursor = 0
    for parent in parents:
        q = _compact(parent.get("student_stem", ""))
        scores = []
        if len(q) >= 8:
            probe = q[:42]
            for i in range(cursor, len(paragraphs)):
                for span in (1, 2, 3):
                    sample = _compact("".join(row.get("text", "") for row in paragraphs[i:i+span]))
                    if not sample:
                        continue
                    score = 1.0 if probe in sample else SequenceMatcher(None, probe, sample[:max(42, len(probe))]).ratio()
                    scores.append((score, i, span))
        best = sorted(scores, reverse=True)
        if best and best[0][0] >= .80:
            score, i, span = best[0]
            rival = next((s for s in best[1:] if abs(s[1]-i) > 2), None)
            if rival is None or score - rival[0] >= .08:
                rows = paragraphs[i:i+span]
                parent["word_evidence"] = {"paragraph_indices": [x["paragraph_index"] for x in rows], "lexical_score": round(score,3),
                    "formula_refs": sum(len(x.get("formula_refs") or []) + len(x.get("eq_field_refs") or []) for x in rows),
                    "image_present": any(x.get("has_image") for x in rows)}
                cursor = i + span


def align_word_structure(parents: list[dict], markers: list[dict]) -> int:
    """Link actual matching marker order, separate from uncertain lexical stem.

    Marker alignment is accepted only when the *entire* sequence agrees; this
    prevents silent shifts caused by a missing/extra heading in either rail.
    """
    kinds={"textbook_example","in_class_practice","thinking"}
    target=[item for item in parents if item["kind"] in kinds]
    if [x["kind"] for x in target] != [x["kind"] for x in markers]:return 0
    for i,(parent,marker) in enumerate(zip(target,markers)):
        parent["word_structural_evidence"]={**marker,
            "next_marker_body_index": markers[i+1]["body_index"] if i+1<len(markers) else None,
            "verified_stem":False}
    return len(target)



def inspect_word_native_math_and_shapes(docx: Path, parents: list[dict], *, include_embedded_docx: bool = False) -> dict:
    """Read native Office fractions and classify OLE containers without guessing.

    Private answer/stem spans remain separate from the student PDF. Exact
    Word marker scopes and table boundaries have priority over fuzzy text.
    """
    from zipfile import ZipFile
    from lxml import etree
    import io, olefile, posixpath
    ns={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main",
        "m":"http://schemas.openxmlformats.org/officeDocument/2006/math",
        "r":"http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
    q=lambda prefix,tag:"{"+ns[prefix]+"}"+tag
    with ZipFile(docx) as z:
        root=etree.fromstring(z.read("word/document.xml"));body=list(root.find("w:body",ns))
        styles=etree.fromstring(z.read("word/styles.xml")) if "word/styles.xml" in z.namelist() else None
        names={st.get(q("w","styleId")):st.find("w:name",ns).get(q("w","val")) for st in styles.findall("w:style",ns) if st.find("w:name",ns) is not None} if styles is not None else {}
        rels={x.get("Id"):x.get("Target") for x in etree.fromstring(z.read("word/_rels/document.xml.rels"))}
        media_hashes={}
        for rel,target in rels.items():
            if not target or not target.startswith("media/"):continue
            try:media_hashes[rel]=hashlib.sha256(z.read(posixpath.normpath(posixpath.join("word",target)))).hexdigest()
            except KeyError:continue
        shapes=[]
        embedded_roots={}
        for i,child in enumerate(body):
            for obj in child.xpath('.//*[local-name()="OLEObject"]'):
                target=rels.get(obj.get(q("r","id")));prog=obj.get("ProgID")
                if not target:kind="unresolved_relationship"
                else:
                    path=posixpath.normpath(posixpath.join("word",target))
                    try:
                        data=z.read(path)
                        if olefile.isOleFile(io.BytesIO(data)):
                            with olefile.OleFileIO(io.BytesIO(data)) as ole:
                                streams={entry[-1] for entry in ole.listdir()}
                                kind="equation_native" if "Equation Native" in streams else ("legacy_word_shape_or_document" if "WordDocument" in streams else "unclassified_ole")
                        elif data.startswith(b"PK"):
                            with ZipFile(io.BytesIO(data)) as embedded:
                                kind="embedded_word_document" if "word/document.xml" in embedded.namelist() else "unclassified_package"
                                # Word.Document.12 can contain a real nested DOCX table,
                                # including native OMML not visible on the outer XML rail.
                                if include_embedded_docx and kind=="embedded_word_document" and embedded.getinfo("word/document.xml").file_size<=16*1024*1024:
                                    nested=etree.fromstring(embedded.read("word/document.xml"),parser=etree.XMLParser(resolve_entities=False,no_network=True))
                                    embedded_roots.setdefault(i,[]).append(nested)
                        else:kind="unclassified_ole"
                    except Exception:kind="unreadable_ole"
                shapes.append({"body_index":i,"prog_id":prog,"kind":kind,"role_verified":False})
    all_math=root.xpath(".//m:oMath",namespaces=ns)+[x for docs in embedded_roots.values() for doc in docs for x in doc.xpath(".//m:oMath",namespaces=ns)]
    def fraction_value(f):
        numerator="".join(f.xpath("./m:num//m:t/text()",namespaces=ns)).translate(str.maketrans("−－＋","--+"));denominator="".join(f.xpath("./m:den//m:t/text()",namespaces=ns)).translate(str.maketrans("−－＋","--+"))
        if include_embedded_docx:
            numerator,denominator=numerator.strip(),denominator.strip()
        return (numerator,denominator) if re.fullmatch(r"[-+]?\d+",numerator) and re.fullmatch(r"[-+]?\d+",denominator) and int(denominator)!=0 else None
    def render(node):
        if node.tag==q("w","t"):return node.text or ""
        if node.tag==q("m","f"):
            pair=fraction_value(node)
            return r"\(\frac{"+pair[0]+"}{"+pair[1]+r"}\)" if pair else "[OMML_REVIEW]"
        return "".join(render(child) for child in node)
    word_fractions=root.xpath(".//m:f",namespaces=ns)+[x for docs in embedded_roots.values() for doc in docs for x in doc.xpath(".//m:f",namespaces=ns)]
    rows=[]
    for i,child in enumerate(body):
        for par in child.iter(q("w","p")):
            text=render(par).strip()
            if not text and not par.xpath('.//*[local-name()="imagedata" or local-name()="blip"]'):continue
            node=par.find("w:pPr/w:pStyle",ns);style=names.get(node.get(q("w","val")),"") if node is not None else ""
            colors=set(par.xpath(".//w:color/@w:val",namespaces=ns))
            preview_images=[]
            for image in par.xpath('.//*[local-name()="imagedata" or local-name()="blip"]'):
                rel=image.get(q("r","id")) or image.get(q("r","embed"))
                if rel in media_hashes:preview_images.append({"sha256":media_hashes[rel],"extension":Path(rels[rel]).suffix})
            rows.append({"body_index":i,"text":text,"style":style,"contains_teacher_color":"E4007F" in colors,
                         "fraction_count":len(par.xpath(".//m:f",namespaces=ns)),"preview_image_evidence":preview_images})
        # Keep nested table atoms in their exact outer-body scope, never
        # expose teacher answer evidence in the student payload.
        for nested in embedded_roots.get(i,[]):
            for par in nested.iter(q("w","p")):
                text=render(par).strip()
                if text:
                    rows.append({"body_index":i,"text":text,"style":"embedded_word_document","contains_teacher_color":False,
                                 "fraction_count":len(par.xpath(".//m:f",namespaces=ns)),"preview_image_evidence":[]})
    # Section assessment starts only after exact self-check table and the whole
    # sequence of standalone numbered question starts agrees with PDF.
    check_index=next((i for i,node in enumerate(body) if node.tag==q("w","tbl") and any(normalize("".join(par.xpath(".//w:t/text()",namespaces=ns)))=="自我檢核" for par in node.iter(q("w","p")))),None)
    assessment=[p for p in parents if p["kind"]=="section_assessment"]
    section_starts=[]
    last_structural=max((v["word_structural_evidence"]["body_index"] for v in parents if v.get("word_structural_evidence")),default=-1)
    assessment_floor=check_index if check_index is not None else last_structural
    if assessment_floor>=0:
        for i,child in enumerate(body):
            if i<=assessment_floor or child.tag!=q("w","p"):continue
            # Floating native math can precede the visible parent number in
            # OOXML; plain label rail identifies the number, not the formula.
            text="".join(child.xpath(".//w:t/text()",namespaces=ns))
            match=re.match(r"^([1-9]\d*)\.",normalize(text))
            if match:
                # A numbered question may begin with a numeric datum, e.g.
                # `2.12...`; exclude unnumbered decimal answer equations only
                # when the apparent label cannot belong to the known sequence.
                number=int(match[1]);tail=normalize(text)[match.end():]
                if number>len(assessment)+1 and re.match(r"^\d",tail):continue
                section_starts.append((number,i))
        if [n for n,_ in section_starts]!=list(range(1,len(assessment)+1)):
            # Publisher Word may misnumber one parent; require independent
            # exact source-order count and Chinese stem prefix corroboration.
            expected=list(range(1,len(assessment)+1))
            def han(v):return re.sub(r"[^\u4e00-\u9fff]","",v)
            verified=len(section_starts)==len(assessment) and all(
                len(han(p["student_stem"]))>=4 and han("".join(body[i].xpath(".//w:t/text()",namespaces=ns))).startswith(han(p["student_stem"])[:min(8,len(han(p["student_stem" ])))])
                for (_,i),p in zip(section_starts,assessment))
            if verified:
                for ((number,index),p) in zip(section_starts,assessment):
                    if number!=int(p["label"]):p["word_label_discrepancy"]={"word":number,"pdf":int(p["label"]),"word_body_index":index,"verified_by_stem":True}
                section_starts=[(n,i) for n,(_,i) in zip(expected,section_starts)]
            else:section_starts=[]
    challenge=next((p for p in parents if p["kind"]=="challenge"),None)
    challenge_start=None
    if challenge and section_starts:
        probe=re.sub(r"[^\u4e00-\u9fff]","",challenge["student_stem"])[:12]
        matches=[row["body_index"] for row in rows if row["body_index"]>section_starts[-1][1] and re.sub(r"[^\u4e00-\u9fff]","",row["text"]).startswith(probe)]
        if len(matches)==1:challenge_start=matches[0]
    pretests=[p for p in parents if p["kind"]=="pretest"];pretest_starts=[]
    first_section=next((i for i,node in enumerate(body) if re.match(r"^\d+-\d+ ",normalize("".join(node.xpath(".//w:t/text()",namespaces=ns)))) and node.find("w:pPr/w:pStyle",ns) is not None and re.fullmatch(r"\d+-\d+",node.find("w:pPr/w:pStyle",ns).get(q("w","val"),""))),None)
    # Exact matching title in the colored AUR heading, never course prose.
    aur_headers=[row for row in rows if _AUR.search(row["text"])]
    if first_section is not None and len(aur_headers)==1:
        aur=aur_headers[0]
        for p in pretests:
            title=_compact(p["student_stem"].splitlines()[0])
            matches=[row["body_index"] for row in rows if aur["body_index"]<row["body_index"]<first_section and
                     row["style"]==aur["style"] and _compact(row["text"]).endswith(title)]
            # Reprinted chapter outline entries do not end with exact title.
            if len(matches)==1:pretest_starts.append(matches[0])
        if len(pretest_starts)!=len(pretests) or pretest_starts!=sorted(set(pretest_starts)):pretest_starts=[]
    concept=[p for p in parents if p["kind"]=="concept_check"];concept_groups=[]
    if check_index is not None:
        check_rows=[row for row in rows if row["body_index"]==check_index]
        heading=next((i for i,row in enumerate(check_rows) if normalize(row["text"])=="自我檢核"),None)
        if heading is not None:check_rows=check_rows[heading+1:]
        current=None
        for row in check_rows:
            number=re.match(r"^(\d+)\.?\s*(?:[「『]|承上題)",normalize(row["text"]))
            if not number and any(p.get("verified_missing_concept_open_quote") for p in concept):
                number=re.match(r"^(4)\s*解方程式",normalize(row["text"]))
            if number:
                current=[int(number[1]),[]];concept_groups.append(current)
            if current is not None:current[1].append(row)
        if [n for n,_ in concept_groups]!=list(range(1,len(concept)+1)):concept_groups=[]
    for p in parents:
        scope=None;struct=p.get("word_structural_evidence");specific_rows=None
        if include_embedded_docx and p.get("verified_word_task_range"):
            lo,hi=p["verified_word_task_range"]
            if 0<=lo<hi<=len(body):scope=(lo,hi)
        elif struct:
            lo=struct["body_index"];hi=struct.get("next_marker_body_index") or len(body)
            # Source table immediately follows heading: exclude narrative and
            # following supplementary textbook prose. It contains explicit
            # answers, source figures and native inline fraction atoms.
            table=next((i for i in range(lo+1,hi) if body[i].tag==q("w","tbl")),None)
            if table is not None:scope=(table,table+1)
        elif p["kind"]=="pretest" and include_embedded_docx and p.get("verified_word_pretest_range"):
            lo,hi=p["verified_word_pretest_range"]
            if 0<=lo<hi<=len(body):scope=(lo,hi)
        elif p["kind"]=="pretest" and pretest_starts:
            ix=pretests.index(p);scope=(pretest_starts[ix],pretest_starts[ix+1] if ix+1<len(pretest_starts) else first_section)
        elif p["kind"]=="concept_check" and concept_groups:
            ix=concept.index(p);scope=(check_index,check_index+1);specific_rows=concept_groups[ix][1]
        elif p["kind"] in {"section_assessment","challenge"} and include_embedded_docx and p.get("verified_word_assessment_range"):
            lo,hi=p["verified_word_assessment_range"]
            if 0<=lo<hi<=len(body):scope=(lo,hi)
        elif p["kind"]=="section_assessment" and section_starts:
            ix=int(p["label"])-1;lo=section_starts[ix][1]
            hi=section_starts[ix+1][1] if ix+1<len(section_starts) else challenge_start
            if hi is None and not challenge:
                # No challenge in this section: stop at explicit recap/extension,
                # not at the end of an entire chapter's supplemental materials.
                hi=next((row["body_index"] for row in rows if row["body_index"]>lo and normalize(row["text"]).startswith("學完本章的數學概念後")),None)
            if hi is None and include_embedded_docx and p.get("verified_optional_boundary_body_index") is not None:
                end=p["verified_optional_boundary_body_index"]
                if isinstance(end,int) and lo<end<len(body):hi=end
            if hi is not None:scope=(lo,hi)
        elif p["kind"]=="challenge" and challenge_start is not None:scope=(challenge_start,len(body))
        if scope is None:continue
        relevant=specific_rows if specific_rows is not None else [row for row in rows if scope[0]<=row["body_index"]<scope[1]]
        private_rows=[];solution=False
        for row in relevant:
            if normalize(row["text"])=="\u89e3":solution=True;continue
            kind="answer_style" if solution or re.search(r"\u89e3|\u7b54",row["style"]) else ("mixed_colored_review" if row["contains_teacher_color"] else "stem_or_unmarked_review")
            private_rows.append({**row,"role_candidate":kind})
        pdf_pairs=Counter(re.findall(r"\\frac\{([-+]?\d+)\}\{([-+]?\d+)\}",p["student_stem"]))
        word_pairs=Counter(pair for i in range(*scope) for node in [body[i], *embedded_roots.get(i,[])] for f in node.xpath(".//m:f",namespaces=ns) if (pair:=fraction_value(f)))
        p["private_word_scope_review"]={"body_range":list(scope),"rows":private_rows,"ole_objects":[x for x in shapes if scope[0]<=x["body_index"]<scope[1]],
            "pdf_fraction_count":sum(pdf_pairs.values()),"word_fraction_count":sum(word_pairs.values()),
            "pdf_fraction_atoms_covered":all(word_pairs[k]>=v for k,v in pdf_pairs.items()),"verified":False}
    return {"omml_objects":len(all_math),"omml_fractions":len(word_fractions),
            "omml_numeric_fractions":sum(fraction_value(f) is not None for f in word_fractions),
            "ole_container_counts":dict(Counter(x["kind"] for x in shapes)),"ole_program_counts":dict(Counter(x["prog_id"] for x in shapes)),
            "exact_scope_parents":sum("private_word_scope_review" in p for p in parents),
            "fraction_atom_mismatches":sum(not p["private_word_scope_review"]["pdf_fraction_atoms_covered"] for p in parents if "private_word_scope_review" in p)}


def extract_formula_and_answer_evidence(docx: Path, parents: list[dict]) -> dict:
    """Reuse production MathType/EQ conversion on a temporary copy.

    Extract explicit answer-labelled / coloured Word runs only as private
    *candidate* evidence, never insert into the PDF student stem or grade.
    The source's black inline answers and multi-part matching still need review.
    """
    from tempfile import TemporaryDirectory
    from zipfile import ZipFile
    from lxml import etree
    from core.textbook_mathtype_converter import convert_docx_mathtype_to_latex_docx
    from core.textbook_importer_v3_docx import parse_docx_structure
    ns={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    q=lambda name: "{"+ns["w"]+"}"+name
    with TemporaryDirectory(prefix="kangxuan-v3-qa-") as directory:
        dest=Path(directory)/"converted.docx"
        report=convert_docx_mathtype_to_latex_docx(docx,dest)
        if not report.get("original_unchanged") or not dest.is_file():
            raise ValueError("junior_formula_conversion_source_integrity_failed")
        converted=parse_docx_structure(dest.read_bytes(),include_blocks=True)
        with ZipFile(dest) as z:
            root=etree.fromstring(z.read("word/document.xml"))
        paragraphs=[]
        body=root.find("w:body",ns)
        body_map={node: i for i,child in enumerate(body) for node in child.iter(q("p"))}
        for index,node in enumerate(root.xpath(".//w:body//w:p",namespaces=ns)):
            text="".join(node.xpath(".//w:t/text()",namespaces=ns))
            colored=[]
            for run in node.xpath("./w:r",namespaces=ns):
                color=run.find("w:rPr/w:color",ns)
                if color is not None and color.get(q("val"),"").upper()=="E4007F":
                    value="".join(run.xpath(".//w:t/text()",namespaces=ns))
                    if value:colored.append(value)
            explicit=re.match(r"^\s*(?:答|解|參考答案)\s*[：:]\s*(.+)$",text)
            paragraphs.append({"index":index,"body_index":body_map.get(node),"converted_latex":text,"explicit_answer":explicit[1] if explicit else None,"colored_runs":colored})
        for parent in parents:
            evidence=parent.get("word_evidence")
            structural=parent.get("word_structural_evidence")
            if not evidence and not structural:continue
            # Marker scope outranks fuzzy lexical matches. Last marker needs a
            # verified end boundary, so don't read past it into assessment.
            candidates=[]
            if structural and structural.get("next_marker_body_index") is not None:
                indices=[row["index"] for row in paragraphs if row["body_index"] is not None
                         and structural["body_index"] <= row["body_index"] < structural["next_marker_body_index"]]
            else:
                indices=(evidence or {}).get("paragraph_indices",[])
            for i in indices:
                if 0<=i<len(paragraphs):
                    row=paragraphs[i]
                    if row["explicit_answer"] or row["colored_runs"]:
                        candidates.append({"paragraph_index":i,"explicit_answer":row["explicit_answer"],"colored_runs":row["colored_runs"],"verified":False})
            parent["private_answer_candidates"]=candidates
            if evidence is not None:
                evidence["answer_candidate_count"]=len(candidates)
                evidence["converted_docx_sha256"]=converted["sha256"]
        return {"mathtype_found":report.get("mathtype_ole",0),"mathtype_converted":report.get("converted_ok",0),
                "formula_failures":report.get("converted_failed",0),"eq_fields":report.get("eq_fields",0),"eq_converted":report.get("eq_converted_ok",0),
                "original_unchanged":True,"converted_docx_sha256":converted["sha256"]}


def attach_section_skill_candidates(preview: dict, candidates: list[dict]) -> None:
    """Exact section scope only. Candidates are not inferred assignments.

    Bindings from existing demo curriculum must not be overwritten until the
    curriculum/teacher independently confirms each topic and parent.
    """
    preview["skill_candidates"]=candidates
    for parent in preview.get("parents",[]):
        if parent["kind"]=="pretest":continue
        parent["notes"]["skill_binding_candidates"]=[row["skill_id"] for row in candidates]


def inspect_pair(docx: Path, pdf: Path, *, volume: str, publisher: str = PUBLISHER) -> dict:
    """Read real DOCX/PDF bytes and produce provisional anchors and a fail-closed gate.

    No database write, formula guessing, image extraction acceptance or AI request.
    Full mathematical and visual reconciliation is separate from lexical alignment.
    """
    import fitz
    from core.textbook_importer_v3_docx import parse_docx_structure
    from core.textbook_importer_v3_source import classify_textbook_source
    from core.textbook_question_anchor import build_question_anchor
    from core.textbook_stage1_gate import evaluate_stage1_gate
    grade = validate_profile(CURRICULUM, publisher, volume)
    source = classify_textbook_source(docx.stem)
    if source.get("type") != "section":
        raise ValueError("junior_section_filename_required")
    section = f"{source['chapter']}-{source['section']}"
    named_volume=re.search(r"國中(數學[123][上下])",normalize(docx.stem))
    if named_volume and named_volume[1] != volume:
        raise ValueError("junior_source_volume_mismatch")
    if source_pair_key(docx.stem) != source_pair_key(pdf.stem) or classify_textbook_source(pdf.stem) != source:
        raise ValueError("junior_source_section_mismatch")
    header_evidence=None
    if source_pair_stem(docx.stem)!=source_pair_stem(pdf.stem):
        header_evidence=assert_matching_section_headers(docx,pdf,section)
    parsed = parse_docx_structure(docx.read_bytes(), include_blocks=True)
    paragraphs = [item for block in parsed.get("blocks", []) for item in ([block] if block.get("type") == "paragraph" else [p for row in block.get("rows", []) for cell in row.get("cells", []) for p in cell.get("paragraphs", [])])]
    word_markers = extract_word_markers(docx)
    if volume=="數學2下" and section=="3-2":
        from core.junior_kangxuan_2down_source_layout import reconcile_32_markers
        reconcile_32_markers(docx,pdf,word_markers)
    if volume=="數學3上" and section=="2-1":
        from core.junior_kangxuan_3up_source_layout import reconcile_21_markers
        reconcile_21_markers(docx,pdf,word_markers)
    side_regions=[];fraction_regions=[]
    with fitz.open(pdf) as document:
        pages = [pdf_layout_lines(page,word_markers=word_markers,side_regions=side_regions,fraction_regions=fraction_regions) for page in document]
    parents = parse_student_pdf_lines(pages, [marker.get("title", "") for marker in word_markers if marker["kind"] == "textbook_example"], [marker["following_prose_prefix"] for marker in word_markers if marker.get("following_prose_prefix")], [marker["last_question_han_tail"] for marker in word_markers if marker.get("last_question_han_tail")])
    if volume=="數學2下" and section=="3-2":
        from core.junior_kangxuan_2down_source_layout import reconcile_32_parents
        reconcile_32_parents(docx,pdf,parents)
    for parent in parents:
        stem=parent["student_stem"]
        stem=re.sub(r"(?m)^P\.\s*\d+(?:、\s*\d+)*\s*(?:隨堂|內文|例\s*\d+)(?:、\s*P\.\s*\d+(?:、\s*\d+)*\s*(?:隨堂|內文|例\s*\d+))*[ \t]*$", "",stem)
        # A detached two-sign diagram legend between prose fragments is not a
        # mathematical response; leave actual number/formula lines intact.
        stem=re.sub(r"(?<=[\u4e00-\u9fff])\n=\n\+\n(?=[\u4e00-\u9fff])", "\n",stem)
        parent["student_stem"]=re.sub(r"\n{2,}","\n",stem).strip()
    # Explicit dialogue tasks may use masked composite raster images, which
    # the generic visual audit classifies as decorative. Confirm an actual
    # bounded image group between printed prompt and solution/response rows.
    with fitz.open(pdf) as document:
        for parent in parents:
            stem=parent["student_stem"]
            is_dialogue=bool(re.search(r"根據以下.{0,20}對話",stem))
            is_discussion=parent["kind"]=="challenge" and ("說法如下" in stem or "如下的說法" in stem)
            if not (is_dialogue or is_discussion):continue
            page=document[parent["pdf_page"]-1]
            lines=[(fitz.Rect(line["bbox"]),"".join(sp["text"] for sp in line["spans"])) for b in page.get_text("dict",flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)["blocks"] for line in b.get("lines",[])]
            prompt=next((r for r,t in lines if ("對話過程" in t if is_dialogue else ("說法如下" in t or "如下的說法" in t))),None)
            if prompt is None:continue
            end=next((r.y0 for r,t in sorted(lines,key=lambda v:v[0].y0) if r.y0>prompt.y1 and (normalize(t)=="解" if is_dialogue else bool(re.fullmatch(r"[\u4e00-\u9fff]{2,4}[:：]",normalize(t))))),page.rect.height-25)
            candidates=[fitz.Rect(im["bbox"]) for im in page.get_image_info() if page.rect.contains(fitz.Rect(im["bbox"])) and prompt.y1<=im["bbox"][1]<im["bbox"][3]<end and im["bbox"][2]-im["bbox"][0]>(page.rect.width*.25 if is_dialogue else 30)]
            crop=None
            if is_dialogue and len(candidates)==1:crop=candidates[0]
            elif is_discussion and len(candidates)>=2:
                crop=fitz.Rect(candidates[0]);
                for rr in candidates[1:]:crop|=rr
                if crop.width<page.rect.width*.5:crop=None
                elif crop:
                    captions=[r for r,t in lines if prompt.y1+8<r.y0<crop.y0 and r.y1<crop.y0+20 and r.x0>=crop.x0-30 and r.x1<=crop.x1+30 and "理由" not in t]
                    if captions:
                        crop.x0=min(crop.x0,min(r.x0 for r in captions)-2);crop.x1=max(crop.x1,max(r.x1 for r in captions)+2)
                    if captions:crop.y0=min(r.y0 for r in captions)-3
                    crop.y1+=3;crop &= page.rect
            if crop is not None:
                parent["vector_figure_candidates"]=[{"pdf_page":parent["pdf_page"],"crop_bbox":list(crop),"verified":False,"kind":"explicit_dialogue_source_region"}]
                if is_dialogue:parent["student_stem"]=stem.splitlines()[0]
                elif is_discussion:
                    stem_lines=stem.splitlines();endline=next((i for i,v in enumerate(stem_lines) if v.endswith("理由。")),None)
                    if endline is not None:parent["student_stem"]="\n".join(stem_lines[:endline+1])
            elif is_dialogue:parent["required_visual_unresolved"]=True
    with fitz.open(pdf) as document:
        for parent in parents:
            stem=parent["student_stem"];page=document[parent["pdf_page"]-1]
            if not any(k in stem for k in ("右側短除法","如下表","的說法正確嗎","長方形土地")):continue
            lines=[(fitz.Rect(line["bbox"]),normalize("".join(sp["text"] for sp in line["spans"]))) for b in page.get_text("dict",flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)["blocks"] for line in b.get("lines",[])]
            crop=None
            if "右側短除法" in stem:
                prompt=next((r for r,t in lines if "右側短除法" in t),None)
                if prompt:
                    nearby=[r for r,t in lines if re.fullmatch(r"[0-9 ]+",t) and r.x0>prompt.x1 and prompt.y0-3<=r.y0<prompt.y0+38]
                    if len(nearby)>=4:
                        crop=fitz.Rect(nearby[0]);
                        for rr in nearby[1:]:crop|=rr
                        crop.x0-=3;crop.x1+=7;crop.y0-=2;crop.y1+=2
                        parent["student_stem"]="\n".join(v for v in stem.splitlines() if not re.fullmatch(r"[0-9 ]+",v) and not v.startswith(r"\(\frac"))
            elif "如下表" in stem:
                a=next((r for r,t in lines if t=="天干"),None);b=next((r for r,t in lines if t=="地支"),None)
                if a and b:
                    cells=[r for r,t in lines if r.x0>=a.x0-2 and (abs(r.y0-a.y0)<4 or abs(r.y0-b.y0)<4) and 1<=len(t)<=2]
                    if len(cells)>=20:
                        crop=fitz.Rect(cells[0]);
                        for rr in cells[1:]:crop|=rr
                        crop.x0-=8;crop.x1+=8;crop.y0-=4;crop.y1+=4
                        values=stem.splitlines();start=next((i for i,v in enumerate(values) if v=="天干"),None);end=next((i for i,v in enumerate(values) if v.startswith("天干在上")),None)
                        if start is not None and end is not None:parent["student_stem"]="\n".join(values[:start]+values[end:])
            elif "長方形土地" in stem and parent["kind"]=="textbook_example":
                prompt=next((r for r,t in lines if "長方形土地" in t or "王伯伯有一塊長" in t),None)
                if prompt:
                    imgs=[fitz.Rect(im["bbox"]) for im in page.get_image_info() if page.rect.contains(fitz.Rect(im["bbox"])) and abs(im["bbox"][1]-prompt.y0)<45 and im["bbox"][0]>page.rect.width*.55]
                    if len(imgs)==1:
                        crop=imgs[0]
                        labels=[rr for rr,tt in lines if crop.y0-12<=rr.y0<=crop.y1+20 and rr.x0>=crop.x0-28 and rr.x1<=crop.x1+10 and re.fullmatch(r"(?:\d+\s*(?:公尺)?|公|尺)",tt)]
                        for rr in labels:crop|=rr
                        parent["student_stem"]="\n".join(v for v in stem.splitlines() if not re.fullmatch(r"(?:\d+\s*(?:公尺)?|公|尺)",v))
            elif parent["kind"]=="thinking":
                ask=next((r for r,t in lines if "的說法正確嗎" in t),None)
                if ask:
                    imgs=[fitz.Rect(im["bbox"]) for im in page.get_image_info() if page.rect.contains(fitz.Rect(im["bbox"])) and im["bbox"][2]-im["bbox"][0]>page.rect.width*.20 and abs(im["bbox"][1]-ask.y0)<100]
                    if len(imgs)==1:
                        crop=imgs[0];caption=[r for r,t in lines if crop.y0-8<=r.y0<=ask.y0 and r.x0>=crop.x0 and r.x1<=page.rect.width-25]
                        if caption:crop.x1=max([crop.x1]+[r.x1 for r in caption]);crop.y0=min([crop.y0]+[r.y0 for r in caption])
            if crop is not None and page.rect.contains(crop):
                parent["vector_figure_candidates"]=[{"pdf_page":parent["pdf_page"],"crop_bbox":list(crop),"verified":False,"kind":"explicit_source_table_or_assertion"}]
    with fitz.open(pdf) as document:
        for parent in parents:
            stem=parent["student_stem"]
            if parent["kind"]!="challenge" or (stem.count(r"\frac")<6 and sum(stem.count(c) for c in "⁰¹²³⁴⁵⁶⁷⁸⁹")<12) or not any(v in stem for v in ("計算","化簡","方程式")) or "過程" not in stem:continue
            page=document[parent["pdf_page"]-1]
            lines=[(fitz.Rect(line["bbox"]),normalize("".join(sp["text"] for sp in line["spans"]))) for b in page.get_text("dict",flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)["blocks"] for line in b.get("lines",[])]
            heads=[r for r,t in lines if re.fullmatch(r"[\u4e00-\u9fff]{2,4}[:：]",t)]
            heads=sorted(heads,key=lambda r:r.y0)
            if len(heads)<2 or abs(heads[0].y0-heads[1].y0)>6 or abs(heads[0].x0-heads[1].x0)<page.rect.width*.2:continue
            low=min(heads[0].y0,heads[1].y0);other=next((r.y0 for r,t in sorted(lines,key=lambda v:v[0].y0) if r.y0>low+20 and re.search(r"正確[;；]|錯誤[，,]理由|學完本章的數學概念後",t)),page.rect.height-28)
            region=[r for r,t in lines if low-3<=r.y0<other and r.y1<other+2 and t.strip() and (r in heads[:2] or not re.search(r"[\u4e00-\u9fff]",t))]
            if not region:continue
            crop=fitz.Rect(region[0]);
            for rr in region[1:]:crop|=rr
            crop.x0-=3;crop.x1+=3;crop.y0-=4;crop.y1+=4;crop &= page.rect
            if crop.height<40 or crop.width<page.rect.width*.4:continue
            parent["vector_figure_candidates"]=[{"pdf_page":parent["pdf_page"],"crop_bbox":list(crop),"verified":False,"kind":"worked_comparison_source_region"}]
            head_index=next((i for i,v in enumerate(stem.splitlines()) if re.fullmatch(r"[\u4e00-\u9fff]{2,4}[:：]",v)),None)
            if head_index is not None:parent["student_stem"]="\n".join(stem.splitlines()[:head_index])
    # Geometric side dialogue, blank-price table and illustrated axis are
    # original evidence. Text layer mixes these with the prompt; retain crop.
    with fitz.open(pdf) as document:
        for parent in parents:
            stem=parent["student_stem"]
            page=document[parent["pdf_page"]-1]
            lines=[(fitz.Rect(line["bbox"]),normalize("".join(sp["text"] for sp in line["spans"]))) for b in page.get_text("dict",flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)["blocks"] for line in b.get("lines",[])]
            if re.search(r"根據右圖中.{0,20}對話",stem):
                top=next((r for r,t in lines if "根據右圖中" in t and "對話" in t),None)
                if top:
                    images=[fitz.Rect(im["bbox"]) for im in page.get_image_info() if im["bbox"][0]>page.rect.width*.55 and im["bbox"][1]>top.y0-20 and im["bbox"][3]<page.rect.height-25]
                    if len(images)>=2:
                        crop=fitz.Rect(images[0]);
                        for rr in images[1:]:crop|=rr
                        tails=[(r,t) for r,t in lines if r.x0>=crop.x0-5 and crop.y0-8<r.y0<crop.y1+10 and r.y1<page.rect.height-25]
                        for rr,t in tails:crop|=rr
                        crop.x0-=3;crop.x1+=3;crop.y0-=3;crop.y1+=3;crop&=page.rect
                        parent["vector_figure_candidates"]=[{"pdf_page":parent["pdf_page"],"crop_bbox":list(crop),"verified":False,"kind":"dialogue_source_region"}]
                        parent["student_stem"]="\n".join(stem.splitlines()[:2])
            if "收費如右表" in stem and "項目" in stem and "費用" in stem:
                headers=[r for r,t in lines if t in ("項目","費用")]
                if len(headers)==2:
                    top=min(r.y0 for r in headers);bottom=max(r.y1 for r,t in lines if r.x0>=min(x.x0 for x in headers)-5 and top<r.y0<top+90 and ("元/" in t or "元／" in t or len(t)<=5))
                    region=[r for r,t in lines if r.x0>=min(x.x0 for x in headers)-5 and top-5<=r.y0<=bottom+3 and (len(t)<=10 or "元" in t)]
                    if region:
                        crop=fitz.Rect(region[0]);
                        for rr in region[1:]:crop|=rr
                        crop.x0-=9;crop.x1+=9;crop.y0-=8;crop.y1+=6;crop&=page.rect
                        parent["vector_figure_candidates"]=[{"pdf_page":parent["pdf_page"],"crop_bbox":list(crop),"verified":False,"kind":"price_table_source_region"}]
                        parent["student_stem"]="\n".join(re.sub(r"\s*(?:項目|費用|[0-9]+ 元/[個隻]|魚缸|孔雀魚)$","",v) for v in stem.splitlines() if v not in ("項目 費用","費用 項目","魚缸","孔雀魚"))
            if "如右圖" in stem and "線段" in stem:
                labels=[r for r,t in lines if r.x0>page.rect.width*.70 and re.fullmatch(r"[A-Z]|[0-9]+",t)]
                if len(labels)>=5:
                    # Restrict figure labels to the question vertically, not worked solution.
                    prompt=[(r,t) for r,t in lines if "如右圖" in t or "則" in t and "線段" in t and "多少" in t]
                    if len(prompt)==2:
                        lo=min(r.y0 for r,t in prompt)-12;hi=max(r.y1 for r,t in prompt)+45
                        cluster=[r for r in labels if lo<r.y0<hi]
                        if len(cluster)>=5:
                            crop=fitz.Rect(cluster[0])
                            for rr in cluster[1:]:crop|=rr
                            crop.x0-=5;crop.x1+=5;crop.y0-=7;crop.y1+=5;crop&=page.rect
                            parent["vector_figure_candidates"]=[{"pdf_page":parent["pdf_page"],"crop_bbox":list(crop),"verified":False,"kind":"labeled_geometry_source_region"}]
                            parent["student_stem"]="\n".join(t for r,t in sorted(prompt,key=lambda v:v[0].y0))
            if "數線" in stem and "如下圖" in stem:
                axes=[c for c in parent.get("vector_figure_candidates",[]) if c.get("axis_bbox") and c.get("tick_count",0)>=3]
                if len(axes)==1:
                    crop=fitz.Rect(axes[0]["crop_bbox"])
                    images=[fitz.Rect(im["bbox"]) for im in page.get_image_info() if crop.x0<im["bbox"][0]<im["bbox"][2]<crop.x1 and crop.y0-70<im["bbox"][1]<crop.y0 and im["bbox"][3]<=crop.y1]
                    if images:
                        for rr in images:crop|=rr
                        crop.y0-=4;crop&=page.rect
                        parent["vector_figure_candidates"]=[{"pdf_page":parent["pdf_page"],"crop_bbox":list(crop),"verified":False,"kind":"illustrated_numberline_source_region"}]
    # Student matching choices and blank answer tables are geometric source
    # structures. Keep the actual layout as reviewed source crop instead of
    # flattening distractors or incorrectly treating a table row as a fraction.
    with fitz.open(pdf) as document:
        for parent in parents:
            stem=parent["student_stem"]
            if not (stem.startswith("連連看") or ("x 值" in stem and "代數式" in stem)):continue
            page=document[parent["pdf_page"]-1]
            lines=[(fitz.Rect(line["bbox"]),normalize("".join(sp["text"] for sp in line["spans"]))) for b in page.get_text("dict",flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)["blocks"] for line in b.get("lines",[])]
            crop=None
            if stem.startswith("連連看"):
                prompt=next((r for r,t in lines if t.startswith("連連看") and _compact(t)==_compact(stem.splitlines()[0])),None)
                if prompt:
                    dots=[r for r,t in lines if t=="●" and prompt.y1<r.y0<prompt.y1+150 and r.x0>page.rect.width*.18]
                    if len(dots)>=4 and max(r.y0 for r in dots)-min(r.y0 for r in dots)>15:
                        lower=max(r.y0 for r in dots);region=[r for r,t in lines if prompt.y1<r.y0<lower+40 and r.x0>page.rect.width*.18 and t.strip()]
                        if region:
                            crop=fitz.Rect(region[0]);
                            for rr in region[1:]:crop|=rr
                            crop.x0-=3;crop.x1+=3;crop.y0-=2;crop.y1+=4
            else:
                a=next((r for r,t in lines if t in {"x 值","x值"}),None);b=next((r for r,t in lines if t=="代數式"),None)
                if a and b:
                    boxes=[q["rect"] for q in page.get_drawings() if q.get("fill") is not None and q["rect"].width>page.rect.width*.4 and q["rect"].height>40 and q["rect"].contains(a) and q["rect"].contains(b)]
                    if boxes:crop=fitz.Rect(min(boxes,key=lambda rect:rect.get_area()))
                    else:
                        boxes=[q["rect"] for q in page.get_drawings() if q.get("fill") is not None and q["rect"].width>page.rect.width*.4 and q["rect"].height>40 and q["rect"].x0<=b.x0 and q["rect"].x1>=a.x1 and q["rect"].y0<a.y0+2 and q["rect"].y1>b.y1]
                        if boxes:crop=fitz.Rect(min(boxes,key=lambda rect:rect.get_area()))
                    if crop:crop=fitz.Rect(crop.x0-2,crop.y0-2,crop.x1+2,crop.y1+2)
            if crop is not None and page.rect.contains(crop):
                parent["vector_figure_candidates"]=[{"pdf_page":parent["pdf_page"],"crop_bbox":list(crop),"verified":False,"kind":"source_matching_or_blank_table"}]
                parent["student_stem"]=stem.splitlines()[0]
            else:parent["required_visual_unresolved"]=True
    if volume=="數學1下" and section=="1-2":
        from core.junior_kangxuan_1down_source_layout import repair_12_layout
        repair_12_layout(docx,pdf,parents)
    if volume=="數學1下" and section=="1-3":
        from core.junior_kangxuan_1down_source_layout import repair_13_layout
        repair_13_layout(docx,pdf,parents)
    if volume=="數學1下" and section=="2-1":
        from core.junior_kangxuan_1down_source_layout import repair_21_layout
        repair_21_layout(docx,pdf,parents)
    if volume=="數學1下" and section=="2-2":
        from core.junior_kangxuan_1down_source_layout import repair_22_layout
        repair_22_layout(docx,pdf,parents)
    if volume=="數學1下" and section=="3-1":
        from core.junior_kangxuan_1down_source_layout import repair_31_layout
        repair_31_layout(docx,pdf,parents)
    if volume=="數學1下" and section=="3-2":
        from core.junior_kangxuan_1down_source_layout import repair_32_layout
        repair_32_layout(docx,pdf,parents)
    if volume=="數學1下" and section=="4-1":
        from core.junior_kangxuan_1down_source_layout import repair_41_layout
        repair_41_layout(docx,pdf,parents)
    if volume=="數學1下" and section=="4-2":
        from core.junior_kangxuan_1down_source_layout import repair_42_layout
        repair_42_layout(docx,pdf,parents)
    if volume=="數學2上" and section=="5-1":
        from core.junior_kangxuan_2up_source_layout import repair_51_layout
        repair_51_layout(docx,pdf,parents)
    if volume=="數學1下" and section=="5-1":
        from core.junior_kangxuan_1down_ch56_layout import repair_51_layout
        repair_51_layout(docx,pdf,parents)
    if volume=="數學1下" and section=="6-1":
        from core.junior_kangxuan_1down_ch56_layout import repair_61_layout
        repair_61_layout(docx,pdf,parents)
    if volume=="數學2上" and section=="1-1":
        from core.junior_kangxuan_2up_source_layout import repair_11_layout as repair_2up_11_layout
        repair_2up_11_layout(docx,pdf,parents)
    if volume=="數學2上" and section=="1-2":
        from core.junior_kangxuan_2up_source_layout import repair_12_layout as repair_2up_12_layout
        repair_2up_12_layout(docx,pdf,parents)
    if volume=="數學2上" and section=="1-3":
        from core.junior_kangxuan_2up_source_layout import repair_13_layout as repair_2up_13_layout
        repair_2up_13_layout(docx,pdf,parents)
    if volume=="數學2上" and section=="2-1":
        from core.junior_kangxuan_2up_source_layout import repair_21_layout
        repair_21_layout(docx,pdf,parents)
    if volume=="數學2上" and section=="2-2":
        from core.junior_kangxuan_2up_source_layout import repair_22_layout
        repair_22_layout(docx,pdf,parents)
    if volume=="數學2上" and section=="2-3":
        from core.junior_kangxuan_2up_source_layout import repair_23_layout
        repair_23_layout(docx,pdf,parents)
    if volume=="數學2上" and section=="3-1":
        from core.junior_kangxuan_2up_source_layout import repair_31_layout
        repair_31_layout(docx,pdf,parents)
    if volume=="數學2上" and section=="3-2":
        from core.junior_kangxuan_2up_source_layout import repair_32_layout
        repair_32_layout(docx,pdf,parents)
    if volume=="數學2上" and section=="4-3":
        from core.junior_kangxuan_2up_source_layout import repair_43_layout
        repair_43_layout(docx,pdf,parents)
    if volume=="數學2上" and section=="4-1":
        from core.junior_kangxuan_2up_source_layout import repair_41_layout
        repair_41_layout(docx,pdf,parents)
    if volume=="數學2上" and section=="4-2":
        from core.junior_kangxuan_2up_source_layout import repair_42_layout
        repair_42_layout(docx,pdf,parents)
    if volume=="數學2上" and section=="5-1":
        from core.junior_kangxuan_2up_source_layout import repair_51_layout
        repair_51_layout(docx,pdf,parents)
    if volume=="數學2下" and section=="1-1":
        from core.junior_kangxuan_2down_source_layout import repair_11_layout as repair_2down_11_layout
        repair_2down_11_layout(docx,pdf,parents)
    if volume=="數學2下" and section=="1-2":
        from core.junior_kangxuan_2down_source_layout import repair_12_layout as repair_2down_12_layout
        repair_2down_12_layout(docx,pdf,parents)
    if volume=="數學2下" and section=="1-3":
        from core.junior_kangxuan_2down_source_layout import repair_13_layout as repair_2down_13_layout
        repair_2down_13_layout(docx,pdf,parents)
    if volume=="數學2下" and section=="2-1":
        from core.junior_kangxuan_2down_source_layout import repair_21_layout as repair_2down_21_layout
        repair_2down_21_layout(docx,pdf,parents)
    if volume=="數學2下" and section=="3-1":
        from core.junior_kangxuan_2down_source_layout import repair_31_layout as repair_2down_31_layout
        repair_2down_31_layout(docx,pdf,parents)
    if volume=="數學2下" and section=="3-2":
        from core.junior_kangxuan_2down_source_layout import repair_32_layout as repair_2down_32_layout
        repair_2down_32_layout(docx,pdf,parents)
    if volume=="數學2下" and section=="3-3":
        from core.junior_kangxuan_2down_source_layout import repair_33_layout as repair_2down_33_layout
        repair_2down_33_layout(docx,pdf,parents)
    if volume=="數學2下" and section=="3-4":
        from core.junior_kangxuan_2down_source_layout import repair_34_layout as repair_2down_34_layout
        repair_2down_34_layout(docx,pdf,parents)
    if volume=="數學2下" and section=="3-5":
        from core.junior_kangxuan_2down_source_layout import repair_35_layout as repair_2down_35_layout
        repair_2down_35_layout(docx,pdf,parents)
    if volume=="數學2下" and section=="4-1":
        from core.junior_kangxuan_2down_source_layout import repair_41_layout as repair_2down_41_layout
        repair_2down_41_layout(docx,pdf,parents)
    if volume=="數學2下" and section=="4-2":
        from core.junior_kangxuan_2down_source_layout import repair_42_layout as repair_2down_42_layout
        repair_2down_42_layout(docx,pdf,parents)
    if volume=="數學2下" and section=="4-3":
        from core.junior_kangxuan_2down_source_layout import repair_43_layout as repair_2down_43_layout
        repair_2down_43_layout(docx,pdf,parents)
    if volume=="數學3上" and section=="1-1":
        from core.junior_kangxuan_3up_source_layout import repair_11_layout as repair_3up_11_layout
        repair_3up_11_layout(docx,pdf,parents)
    if volume=="數學3上" and section=="1-2":
        from core.junior_kangxuan_3up_source_layout import repair_12_layout as repair_3up_12_layout
        repair_3up_12_layout(docx,pdf,parents)
    if volume=="數學3上" and section=="1-3":
        from core.junior_kangxuan_3up_source_layout import repair_13_layout as repair_3up_13_layout
        repair_3up_13_layout(docx,pdf,parents)
    if volume=="數學3上" and section=="1-4":
        from core.junior_kangxuan_3up_source_layout import repair_14_layout as repair_3up_14_layout
        repair_3up_14_layout(docx,pdf,parents)
    if volume=="數學3上" and section=="2-1":
        from core.junior_kangxuan_3up_source_layout import repair_21_layout as repair_3up_21_layout
        repair_3up_21_layout(docx,pdf,parents)
    if volume=="數學3上" and section=="2-2":
        from core.junior_kangxuan_3up_source_layout import repair_22_layout as repair_3up_22_layout
        repair_3up_22_layout(docx,pdf,parents)
    if volume=="數學3上" and section=="3-1":
        from core.junior_kangxuan_3up_source_layout import repair_31_layout as repair_3up_31_layout
        repair_3up_31_layout(docx,pdf,parents)
    if volume=="數學3上" and section=="3-2":
        from core.junior_kangxuan_3up_source_layout import repair_32_layout as repair_3up_32_layout
        repair_3up_32_layout(docx,pdf,parents)
    if volume=="數學3下":
        from core.junior_kangxuan_3down_source_layout import repair_layout
        repair_layout(docx,pdf,section,parents)
    align_word_evidence(parents, paragraphs)
    structure_matches=align_word_structure(parents,word_markers)
    formula_metrics = extract_formula_and_answer_evidence(docx, parents)
    native_metrics=inspect_word_native_math_and_shapes(docx,parents,include_embedded_docx=(volume in ("數學1下","數學2上","數學2下","數學3下") or (volume=="數學3上" and section in ("1-2","1-3","1-4","2-1","2-2","3-1","3-2"))))
    formula_metrics["non_mathtype_ole_review_required"]=parsed["summary"].get("non_mathtype_ole_skipped",0)
    if volume=="數學1下" and section=="1-1":
        from core.junior_kangxuan_1down_source_layout import repair_11_layout
        repair_11_layout(docx,pdf,parents)
    pdf_sha = hashlib.sha256(pdf.read_bytes()).hexdigest()
    rows = []
    for item in parents:
        anchor = build_question_anchor(question_label=item["label"], problem_text=item["student_stem"], source_order=item["ordinal"], curriculum=CURRICULUM,
            publisher=PUBLISHER, volume=volume, chapter=str(source["chapter"]), section=section, source_type=item["source_type"], question_number=str(item["type_ordinal"]))
        # Provisional anchor only. Word answers deliberately not leaked into student stems.
        item["notes"] = {"question_anchor": anchor, "source_evidence": {"profile": PROFILE, "pdf_sha256": pdf_sha,
            "docx_sha256": parsed["sha256"], "pdf_pages": item["pdf_pages"], "word_evidence": item.get("word_evidence"), "word_structural_evidence": item.get("word_structural_evidence"), **({"word_label_discrepancy":item["word_label_discrepancy"]} if item.get("word_label_discrepancy") else {})},
            "skill_binding": None, "needs_review": True, "review_required_by_confidence": True,
            "prerequisite_diagnostic": item["kind"] == "pretest", "stage_hint": item["stage_hint"],
            "mastery_scope":item["mastery_scope"], "chapter_assessment_order":item.get("chapter_assessment_order"), "grading_hint":item["grading_hint"]}
        rows.append({"id": item["ordinal"], "source_description": item["label"], "problem_text": item["student_stem"], "notes": item["notes"]})
    # Existing V3 read-only PDF region matching is reused. Word label art must
    # not be treated as stem figures, so don't supply Longteng-specific image
    # provenance. Regions are proposals only, no mounted graphics or crop files.
    from core.textbook_pdf_visual import audit_pdf_visuals
    block_meta={f"{item['ordinal']}:{item['label']}": {"problem_text":item["student_stem"],
                  "source_type":item["source_type"], "anchor_id":item["notes"]["question_anchor"]["anchor_id"]}
                for item in parents}
    visual_error=None
    try:
        visual=audit_pdf_visuals(pdf_path=pdf,phase3_parsed={},block_meta=block_meta,
              curriculum_info={"curriculum":CURRICULUM,"publisher":PUBLISHER,"volume":volume,"section_code":section})
        for evidence in visual.get("rows",[]):
            ordinal=evidence.get("id")
            if isinstance(ordinal,int) and 1<=ordinal<=len(parents):
                parents[ordinal-1]["notes"]["source_evidence"]["pdf_visual_candidate"]={
                    key:evidence.get(key) for key in ("pdf_match","match_score","visual_bbox","visual_crops","source_visual_class")}
                # Existing V3 audits non-vector raster/embedded source assets.
                # A required figure still needs explicit stem reference, exact
                # page and a bounded crop; manual review signs the actual pixels.
                parent=parents[ordinal-1]
                if evidence.get("source_visual_class")=="QUESTION_REQUIRED" and re.search(r"如(?:下|右|左)?圖|(?:下|右|左)圖所示|根據以下.{0,20}對話",parent["student_stem"]):
                    page_no=(evidence.get("pdf_match") or {}).get("page");bbox=evidence.get("visual_bbox")
                    if isinstance(page_no,int) and page_no in parent["pdf_pages"] and isinstance(bbox,(list,tuple)) and len(bbox)==4:
                        with fitz.open(pdf) as doc:
                            r=fitz.Rect(bbox)
                            if not r.is_empty and doc[page_no-1].rect.contains(r):
                                existing=parent.setdefault("vector_figure_candidates",[])
                                if not any(f["pdf_page"]==page_no and (fitz.Rect(f["crop_bbox"]).intersects(r) or f.get("kind") in ("illustrated_numberline_source_region","labeled_geometry_source_region","source_sweetness_scale")) for f in existing):
                                    existing.append({"pdf_page":page_no,"crop_bbox":list(r),"verified":False,"kind":"v3_required_source_visual"})
                            else:parent["required_visual_unresolved"]=True
                    elif not parent.get("vector_figure_candidates"):parent["required_visual_unresolved"]=True
    except Exception as exc:
        visual={"errors":1,"questions_scanned":len(parents),"questions_matched":0,"rows":[]}
        visual_error=type(exc).__name__
    if volume=="數學2上" and section=="1-1":
        from core.junior_kangxuan_2up_source_layout import finalize_11_visuals
        finalize_11_visuals(docx,pdf,parents)
    if volume=="數學2上" and section=="2-3":
        from core.junior_kangxuan_2up_source_layout import finalize_23_visuals
        finalize_23_visuals(docx,pdf,parents)
    if volume=="數學2上" and section=="4-3":
        from core.junior_kangxuan_2up_source_layout import finalize_43_visuals
        finalize_43_visuals(docx,pdf,parents)
    if volume=="數學2上" and section=="4-1":
        from core.junior_kangxuan_2up_source_layout import finalize_41_visuals
        finalize_41_visuals(docx,pdf,parents)
    if volume=="數學2上" and section=="4-2":
        from core.junior_kangxuan_2up_source_layout import finalize_42_visuals
        finalize_42_visuals(docx,pdf,parents)
    if volume=="數學2上" and section=="5-1":
        from core.junior_kangxuan_2up_source_layout import finalize_51_visuals
        finalize_51_visuals(docx,pdf,parents)
    if volume=="數學2下" and section=="1-1":
        from core.junior_kangxuan_2down_source_layout import finalize_11_visuals as finalize_2down_11_visuals
        finalize_2down_11_visuals(docx,pdf,parents)
    if volume=="數學2下" and section=="1-2":
        from core.junior_kangxuan_2down_source_layout import finalize_12_visuals as finalize_2down_12_visuals
        finalize_2down_12_visuals(docx,pdf,parents)
    if volume=="數學2下" and section=="1-3":
        from core.junior_kangxuan_2down_source_layout import finalize_13_visuals as finalize_2down_13_visuals
        finalize_2down_13_visuals(docx,pdf,parents)
    if volume=="數學2下" and section=="2-1":
        from core.junior_kangxuan_2down_source_layout import finalize_21_visuals as finalize_2down_21_visuals
        finalize_2down_21_visuals(docx,pdf,parents)
    if volume=="數學2下" and section=="3-1":
        from core.junior_kangxuan_2down_source_layout import finalize_31_visuals as finalize_2down_31_visuals
        finalize_2down_31_visuals(docx,pdf,parents)
    if volume=="數學2下" and section=="3-2":
        from core.junior_kangxuan_2down_source_layout import finalize_32_visuals as finalize_2down_32_visuals
        finalize_2down_32_visuals(docx,pdf,parents)
    if volume=="數學2下" and section=="3-3":
        from core.junior_kangxuan_2down_source_layout import finalize_33_visuals as finalize_2down_33_visuals
        finalize_2down_33_visuals(docx,pdf,parents)
    if volume=="數學2下" and section=="3-4":
        from core.junior_kangxuan_2down_source_layout import finalize_34_visuals as finalize_2down_34_visuals
        finalize_2down_34_visuals(docx,pdf,parents)
    if volume=="數學2下" and section=="3-5":
        from core.junior_kangxuan_2down_source_layout import finalize_35_visuals as finalize_2down_35_visuals
        finalize_2down_35_visuals(docx,pdf,parents)
    if volume=="數學2下" and section=="4-1":
        from core.junior_kangxuan_2down_source_layout import finalize_41_visuals as finalize_2down_41_visuals
        finalize_2down_41_visuals(docx,pdf,parents)
    if volume=="數學2下" and section=="4-2":
        from core.junior_kangxuan_2down_source_layout import finalize_42_visuals as finalize_2down_42_visuals
        finalize_2down_42_visuals(docx,pdf,parents)
    if volume=="數學2下" and section=="4-3":
        from core.junior_kangxuan_2down_source_layout import finalize_43_visuals as finalize_2down_43_visuals
        finalize_2down_43_visuals(docx,pdf,parents)
    if volume=="數學3上" and section=="1-1":
        from core.junior_kangxuan_3up_source_layout import finalize_11_visuals as finalize_3up_11_visuals
        finalize_3up_11_visuals(docx,pdf,parents)
    if volume=="數學3上" and section=="1-2":
        from core.junior_kangxuan_3up_source_layout import finalize_12_visuals as finalize_3up_12_visuals
        finalize_3up_12_visuals(docx,pdf,parents)
    if volume=="數學3上" and section=="1-3":
        from core.junior_kangxuan_3up_source_layout import finalize_13_visuals as finalize_3up_13_visuals
        finalize_3up_13_visuals(docx,pdf,parents)
    if volume=="數學3上" and section=="1-4":
        from core.junior_kangxuan_3up_source_layout import finalize_14_visuals as finalize_3up_14_visuals
        finalize_3up_14_visuals(docx,pdf,parents)
    if volume=="數學3上" and section=="2-1":
        from core.junior_kangxuan_3up_source_layout import finalize_21_visuals as finalize_3up_21_visuals
        finalize_3up_21_visuals(docx,pdf,parents)
    if volume=="數學3上" and section=="2-2":
        from core.junior_kangxuan_3up_source_layout import finalize_22_visuals as finalize_3up_22_visuals
        finalize_3up_22_visuals(docx,pdf,parents)
    if volume=="數學3上" and section=="3-1":
        from core.junior_kangxuan_3up_source_layout import finalize_31_visuals as finalize_3up_31_visuals
        finalize_3up_31_visuals(docx,pdf,parents)
    if volume=="數學3上" and section=="3-2":
        from core.junior_kangxuan_3up_source_layout import finalize_32_visuals as finalize_3up_32_visuals
        finalize_3up_32_visuals(docx,pdf,parents)
    if volume=="數學3下":
        from core.junior_kangxuan_3down_source_layout import finalize_visuals
        finalize_visuals(docx,pdf,section,parents)
    visual_metrics={key:value for key,value in visual.items() if key!="rows"}
    gate = evaluate_stage1_gate(rows)
    # The lexical preview deliberately cannot certify the required formula,
    # figure, answer or Skill bindings. Do not permit an empty or uncertain pass.
    unresolved = {"dual_source_formula_answer_visual_verification_required": len(parents) or 1,
                  "skill_binding_unverified": len(parents) or 1,
                  "word_alignment_unresolved": sum("word_evidence" not in x for x in parents),
                  "vector_figure_crop_unverified":sum(len(x.get("vector_figure_candidates",[])) for x in parents),
                  "native_word_scope_unresolved":len(parents)-native_metrics["exact_scope_parents"],
                  "native_fraction_atom_mismatch":native_metrics["fraction_atom_mismatches"],
                  "native_omml_expression_unresolved":native_metrics["omml_fractions"]-native_metrics["omml_numeric_fractions"]}
    if visual_error: unresolved["visual_audit_failed"] = 1
    if visual_metrics.get("errors"): unresolved["required_visual_unresolved"] = int(visual_metrics["errors"])
    if formula_metrics["non_mathtype_ole_review_required"]:
        unresolved["non_mathtype_ole_review_required"]=formula_metrics["non_mathtype_ole_review_required"]
    if formula_metrics["formula_failures"]: unresolved["formula_conversion_failed"] = formula_metrics["formula_failures"]
    if not parents: unresolved["question_parse_empty"] = 1
    word_counts=Counter(x["kind"] for x in word_markers)
    pdf_counts=Counter(x["kind"] for x in parents)
    source_mismatches={kind: {"word_parent_markers": amount,"pdf_parent_candidates":pdf_counts.get(kind,0)} for kind,amount in word_counts.items() if amount != pdf_counts.get(kind,0)}
    if source_mismatches: unresolved["word_pdf_parent_count_mismatch"] = len(source_mismatches)
    gate.update(status="BLOCKED", stage1_ready=False, import_complete=False)
    gate["reasons"].update({key: value for key,value in unresolved.items() if value})
    gate["blocked"].append({"id": None, "label":"康軒雙軌來源驗證", "reasons": [key for key,value in unresolved.items() if value]})
    return {"profile": PROFILE, "curriculum": CURRICULUM, "publisher": PUBLISHER, "volume": volume, "grade": grade, "section_code": section,
            "pdf_pages":len(pages), "source_header_evidence":header_evidence, "parents":parents, "counters":dict(Counter(x["kind"] for x in parents)),
            "docx_summary":parsed["summary"], "optional_reference_regions":side_regions, "fraction_regions":fraction_regions, "native_math_and_shape_inventory":native_metrics, "formula_conversion":formula_metrics, "pdf_visual_audit":visual_metrics, "pdf_visual_error":visual_error, "word_marker_counts":dict(word_counts), "word_structural_matches":structure_matches, "word_pdf_parent_count_mismatches":source_mismatches, "stage1_gate":gate, "db_write_count":0}


_CATALOG_CHAPTER = re.compile(r"^(?:Chapter\s*|第\s*)?(\d+)\s*(?:章)?\s*[.、:]?\s*([\u4e00-\u9fff].*)$", re.I)
_CATALOG_SECTION = re.compile(r"^(\d+)\s*[-－]\s*(\d+)\s*(.*)$")


def parse_catalog_lines(lines: list[str]) -> list[dict]:
    """Strict Kangxuan TOC chapter/section extraction; no invented titles.

    Supports line-wrapped titles and leaders with printed page numbers.
    Reject missing/conflicting/duplicated chapters or sections. No answer or
    non-TOC material is considered a formal outline.
    """
    chapters = {}
    current = None
    pending = None
    def clean(title):
        return re.sub(r"[.．·…⋯\s]+\d+$", "", title).strip(" .．·…⋯")
    for raw in lines:
        line = normalize(raw)
        if not line: continue
        sec = _CATALOG_SECTION.match(line)
        if sec:
            ci, si = int(sec[1]), int(sec[2]); title = clean(sec[3]); key = f"{ci}-{si}"
            page_match=re.search(r"[.．·…⋯\s]+(\d+)$",sec[3]); page_number=int(page_match[1]) if page_match else None
            if ci not in chapters: raise ValueError(f"junior_catalog_missing_chapter:{ci}")
            if any(row["section_code"] == key for row in chapters[ci]["sections"]): raise ValueError(f"junior_catalog_duplicate_section:{key}")
            item = {"section_code": key, "section_index": si, "section_title": title, "page": page_number}
            chapters[ci]["sections"].append(item); pending = item if not title else None; current = ci; continue
        chapter = _CATALOG_CHAPTER.match(line)
        if chapter and not line.startswith("1-1"):
            ci = int(chapter[1]); title = clean(chapter[2]);
            if ci in chapters: raise ValueError(f"junior_catalog_duplicate_chapter:{ci}")
            chapters[ci] = {"chapter_index": ci, "chapter_title": title, "sections": []}; current = ci; pending = None; continue
        m = re.fullmatch(r"(?:Chapter\s*|第\s*)(\d+)\s*(?:章)?", line, re.I)
        if m:
            ci = int(m[1]);
            if ci in chapters: raise ValueError(f"junior_catalog_duplicate_chapter:{ci}")
            chapters[ci] = {"chapter_index":ci,"chapter_title":"","sections":[]}; current=ci;pending=chapters[ci];continue
        if pending is not None and re.match(r"^[\u4e00-\u9fff]",line):
            pending["section_title" if "section_code" in pending else "chapter_title"] = clean(line); pending=None
    result = list(chapters.values())
    if not result or any(not ch["chapter_title"] or not ch["sections"] or any(not sec["section_title"] for sec in ch["sections"]) for ch in result):
        raise ValueError("junior_catalog_unresolved_titles")
    if [ch["chapter_index"] for ch in result] != list(range(1,len(result)+1)):
        raise ValueError("junior_catalog_nonsequential_chapters")
    for ch in result:
        if [sec["section_index"] for sec in ch["sections"]] != list(range(1,len(ch["sections"])+1)):
            raise ValueError("junior_catalog_nonsequential_sections")
    return result



def catalog_pdf_layout_lines(page) -> list[str]:
    spans=[]
    for block in page.get_text("dict",flags=0).get("blocks",[]):
        for line in block.get("lines",[]):
            for span in line.get("spans",[]):
                text=normalize(span.get("text", ""))
                if text: spans.append((span["bbox"][1],span["bbox"][0],span.get("size",0),text))
    big_numbers=[x for x in spans if x[2]>45 and re.fullmatch(r"[1-9]",x[3])]
    chapter_titles=[x for x in spans if 20 < x[2] < 45 and re.search(r"[\u4e00-\u9fff]",x[3])]
    layout=[]
    for number in big_numbers:
        y,x,_,label=number
        near=[item for item in chapter_titles if item[1]>x and abs(item[0]-y)<55]
        if len(near)==1:
            title=near[0];layout.append((title[0], f"Chapter {label} {title[3]}"))
    for y,x,size,label in spans:
        if not re.fullmatch(r"\d+\s*[-－]\s*\d+",label): continue
        near=sorted([item for item in spans if item[1]>x and abs(item[0]-y)<5 and item[2]<20],key=lambda z:z[1])
        if near:
            title=" ".join(item[3] for item in near)
            layout.append((y,label+" "+title))
    # In plain/synthetic PDFs text extraction can contain complete labels.
    if not layout: return page.get_text(sort=True).splitlines()
    return [line for _,line in sorted(layout)]
