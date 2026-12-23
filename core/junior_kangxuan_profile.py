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


def normalize(value: str) -> str:
    return unicodedata.normalize("NFKC", value or "").strip()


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
    markers=[]
    for i,node in enumerate(root.find("w:body",ns)):
        style = node.find("w:pPr/w:pStyle",ns)
        style_id = style.get(q("val")) if style is not None else ""
        title = "".join(node.xpath(".//w:t/text()", namespaces=ns)).strip()
        labels = [desc.get("descr", "") for desc in node.xpath(".//wp:docPr", namespaces=ns)]
        if "例題標" in style_names.get(style_id, ""):
            markers.append({"body_index":i,"kind":"textbook_example","title":title,"style_id":style_id})
        for label in labels:
            kind = next((kind for value,kind in (("隨堂練習","in_class_practice"),("動動腦","thinking")) if value in label),None)
            if kind:
                markers.append({"body_index":i,"kind":kind,"label_art":label})
    # Real Kangxuan practice content is a Word table; a following ordinary
    # textbook paragraph (not an answer/heading) supplies a strong end cue.
    # Only accept source-derived exact Chinese prefixes rather than page-specific
    # coordinates or numerical guesses.
    children=list(root.find("w:body",ns))
    for index,marker in enumerate(markers):
        if marker["kind"]!="in_class_practice":continue
        boundary=markers[index+1]["body_index"] if index+1<len(markers) else len(children)
        saw_table=False
        for child_index in range(marker["body_index"]+1,boundary):
            node=children[child_index]
            if node.tag==q("tbl"):
                saw_table=True
                table_text="".join(node.xpath(".//w:t/text()",namespaces=ns))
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


def pdf_layout_lines(page, *, word_markers=None, side_regions=None) -> list[str]:
    """Use actual Kangxuan typography; text-only result remains provisional.

    The badge in some headings and the numeric parent markers are independent
    PDF spans. Identify by font family, relative column and size, not hardcoded
    page numbers. The right-hand concept-check column is separate from summary.
    """
    import fitz
    rows=[]
    for block in page.get_text("dict",flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES).get("blocks",[]):
        for line in block.get("lines",[]):
            x0,y0,x1,y1=line.get("bbox",(0,0,0,0))
            if y0 < 30 or y1 > page.rect.height-24: continue
            spans=line.get("spans",[]);text="".join(span.get("text","") for span in spans)
            if text.strip(): rows.append({"y":y0,"x":x0,"bbox":(x0,y0,x1,y1),"direction":line.get("dir",(1,0)),"text":text,"spans":spans})
    rows.sort(key=lambda row:(round(row["y"],1),row["x"]))
    has_self_check=any("自我檢核" in normalize(row["text"]).replace(" ","") for row in rows)
    has_pretest=any(_AUR.search(row["text"]) for row in rows)
    result=["@kangxuan-layout"]; aur_index=0; used=set()
    # The solution label is a separate small grey glyph. Its text lies
    # slightly lower than the first actual solution line, so geometrically
    # order it before the neighbouring answer line instead of leaking that line.
    solution_rows=[row for row in rows if normalize(row["text"])=="解" and
                   any("W7" in span.get("font","") and 9<span.get("size",0)<12 for span in row["spans"])]
    for row in solution_rows: row["y"]-=15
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
        meta={"axis_bbox":list(rect),"tick_count":len(ticks),"verified":False}
        rows.append({"y":rect.y0,"x":rect.x0,"bbox":tuple(rect),"direction":(1,0),
                     "text":"@kangxuan-vector:"+json.dumps(meta,separators=(",",":")),"spans":[]})
    # Indices in used and thinking markers refer to the old order; preserve
    # excluded rows by identity, then sort and rebuild exclusions.
    removed={id(rows[i]) for i in used}
    rows.sort(key=lambda row:(round(row["y"],1),row["x"]))
    used={i for i,row in enumerate(rows) if id(row) in removed}
    history_rows=[row for row in rows if re.search(r"數學史|數學好好玩",normalize(row["text"]))]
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
            result.append(text);continue
        if has_pretest and x < page.rect.width*.48 and not _AUR.search(text): continue
        if has_self_check and x < page.rect.width*.60: continue
        if re.fullmatch(r"\d+",text) and any("Arial-Bold" in sp.get("font","") and sp.get("size",0)>20 and sp.get("color")==0xffffff for sp in spans):continue
        if re.match(r"^解答詳見",text):continue
        if re.match(r"^P\.\s*\d+",text) and all(span.get("size",0)<11 for span in spans):continue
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


def parse_student_pdf_lines(pages: list[list[str]], example_titles: list[str] | None = None, nonquestion_prefixes: list[str] | None = None) -> list[dict[str, Any]]:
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

    for page, lines in enumerate(pages, 1):
        # Do not append the next page's exposition to the previous parent.
        # Unverified cross-page continuations remain a review blocker.
        current = None; hidden = False
        geometric_pretest = any(line.startswith("@kangxuan-pretest:") for line in lines)
        physical_layout = "@kangxuan-layout" in lines
        for no, raw in enumerate(lines, 1):
            line = normalize(raw)
            if not line or line == "@kangxuan-layout":
                continue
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
            if _SIDEBAR.match(line):
                current = None; bucket = None; hidden = True; continue
            found = False
            # Example badge number is often a graphic/OLE, with title and
            # optional lesson code left in the PDF text layer. Match Word
            # heading titles conservatively rather than guess by numeric dose.
            compact = _compact(line)
            for ex_title in examples:
                comparable = re.sub(r"\d+$", "", compact)
                if comparable and len(comparable) >= 4 and (ex_title.startswith(comparable) or comparable.startswith(ex_title)):
                    start("例題", "textbook_example", "basic", page, no, kind="textbook_example")
                    bucket = None; found = True; break
            if found: continue
            for pattern, source_type, stage in _LABELS:
                match = re.match(r"^(" + pattern + r")(?:\s*(\d+))?\s*[:：.、]?\s*(.*)$", line)
                if match:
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
            if _SOLUTION.match(line) and current is not None and current["kind"] == "textbook_example":
                hidden = True; continue
            if line.startswith("@kangxuan-vector:"):
                if current is not None and not hidden:
                    candidate=json.loads(line.removeprefix("@kangxuan-vector:"))
                    candidate["pdf_page"]=page
                    current.setdefault("vector_figure_candidates",[]).append(candidate)
                continue
            if current is not None and not hidden:
                current["stem_lines"].append(line)
                if page not in current["pdf_pages"]: current["pdf_pages"].append(page)
    assessment_order=0
    for parent in parents:
        parent["student_stem"] = "\n".join(parent.pop("stem_lines"))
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
    if source_pair_stem(docx.stem) != source_pair_stem(pdf.stem) or classify_textbook_source(pdf.stem) != source:
        raise ValueError("junior_source_section_mismatch")
    parsed = parse_docx_structure(docx.read_bytes(), include_blocks=True)
    paragraphs = [item for block in parsed.get("blocks", []) for item in ([block] if block.get("type") == "paragraph" else [p for row in block.get("rows", []) for cell in row.get("cells", []) for p in cell.get("paragraphs", [])])]
    word_markers = extract_word_markers(docx)
    side_regions=[]
    with fitz.open(pdf) as document:
        pages = [pdf_layout_lines(page,word_markers=word_markers,side_regions=side_regions) for page in document]
    parents = parse_student_pdf_lines(pages, [marker.get("title", "") for marker in word_markers if marker["kind"] == "textbook_example"], [marker["following_prose_prefix"] for marker in word_markers if marker.get("following_prose_prefix")])
    align_word_evidence(parents, paragraphs)
    structure_matches=align_word_structure(parents,word_markers)
    formula_metrics = extract_formula_and_answer_evidence(docx, parents)
    formula_metrics["non_mathtype_ole_review_required"]=parsed["summary"].get("non_mathtype_ole_skipped",0)
    pdf_sha = hashlib.sha256(pdf.read_bytes()).hexdigest()
    rows = []
    for item in parents:
        anchor = build_question_anchor(question_label=item["label"], problem_text=item["student_stem"], source_order=item["ordinal"], curriculum=CURRICULUM,
            publisher=PUBLISHER, volume=volume, chapter=str(source["chapter"]), section=section, source_type=item["source_type"], question_number=str(item["type_ordinal"]))
        # Provisional anchor only. Word answers deliberately not leaked into student stems.
        item["notes"] = {"question_anchor": anchor, "source_evidence": {"profile": PROFILE, "pdf_sha256": pdf_sha,
            "docx_sha256": parsed["sha256"], "pdf_pages": item["pdf_pages"], "word_evidence": item.get("word_evidence"), "word_structural_evidence": item.get("word_structural_evidence")},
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
    except Exception as exc:
        visual={"errors":1,"questions_scanned":len(parents),"questions_matched":0,"rows":[]}
        visual_error=type(exc).__name__
    visual_metrics={key:value for key,value in visual.items() if key!="rows"}
    gate = evaluate_stage1_gate(rows)
    # The lexical preview deliberately cannot certify the required formula,
    # figure, answer or Skill bindings. Do not permit an empty or uncertain pass.
    unresolved = {"dual_source_formula_answer_visual_verification_required": len(parents) or 1,
                  "skill_binding_unverified": len(parents) or 1,
                  "word_alignment_unresolved": sum("word_evidence" not in x for x in parents),
                  "vector_figure_crop_unverified":sum(len(x.get("vector_figure_candidates",[])) for x in parents)}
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
            "pdf_pages":len(pages), "parents":parents, "counters":dict(Counter(x["kind"] for x in parents)),
            "docx_summary":parsed["summary"], "optional_reference_regions":side_regions, "formula_conversion":formula_metrics, "pdf_visual_audit":visual_metrics, "pdf_visual_error":visual_error, "word_marker_counts":dict(word_counts), "word_structural_matches":structure_matches, "word_pdf_parent_count_mismatches":source_mismatches, "stage1_gate":gate, "db_write_count":0}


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
