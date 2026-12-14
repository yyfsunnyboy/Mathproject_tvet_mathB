"""Chapter worksheet routing: an original's position is a syllabus anchor, not its prompt."""
from dataclasses import dataclass
from importlib import import_module

from core.b1_practice_stages import is_staged_skill
from core.legacy_generator_adapter import invoke_skill_generate, normalize_runtime_value
from core.practice_type_mastery import get_skill_type_progress, normalize_type_id
from core.practice_type_rotation import get_practice_type_pool


@dataclass(frozen=True)
class GeneratorSlot:
    skill_id: str
    mastery_id: str
    runtime_type: str
    component_id: str | None = None
    recovered: bool = False
    b4_variant: bool = False
    source_id: int | None = None
    b4_source: tuple | None = None
    source_position: int | None = None


def _assessment_types(skill_id):
    if not is_staged_skill(skill_id):
        return ()
    return next((s["types"] for s in get_skill_type_progress(0, skill_id)["stages"]
                 if s["id"] == "assessment"), ())


def _b4_slot(row, assessment, skill_id):
    from core.b4_curriculum_variants import is_assessment_variant
    from core.b4_practice_policy import b4_staged_originals, b4_staged_route

    originals=b4_staged_originals(skill_id)
    for mastery_id in assessment:
        is_variant = is_assessment_variant(skill_id, mastery_id, include_existing=True)
        if mastery_id in originals:
            if row.id in originals[mastery_id][1] and is_variant:
                return GeneratorSlot(skill_id, mastery_id, mastery_id, b4_variant=True)
            continue
        runtime_type, components=b4_staged_route(skill_id, mastery_id)
        cid=f"src_{row.id}"
        if cid in components:
            if is_variant:
                return GeneratorSlot(skill_id, mastery_id, mastery_id, b4_variant=True)
            return GeneratorSlot(skill_id, mastery_id, components[cid], cid)
    return None


def resolve_slot(row):
    """Resolve only a proven assessment route. Never substitute nearby or fixed textbook content."""
    metadata=getattr(row, "assessment", None)
    if metadata:
        skill_id=metadata["skill_id"]
        mastery_id=metadata["type_id"]
        if mastery_id in _assessment_types(skill_id):
            return GeneratorSlot(skill_id, mastery_id, mastery_id, recovered=True, source_position=-row.id)
        return None
    skill_id=str(getattr(row, "skill_id", "") or "")
    from core.chapter_assessment_registry import b4_owner, b4_source
    from core.legacy_chapter_source_variants import FIXED, MISSING

    row_id=getattr(row,"id",None)
    if row_id in MISSING and not skill_id.startswith("vh_數學B4_"):
        suffix,kind=MISSING[row_id]
        skill_id=f"vh_{row.source_volume}_{suffix}"
        if kind in _assessment_types(skill_id):
            return GeneratorSlot(skill_id, kind, kind, source_id=row_id)
        return None
    if skill_id.startswith("vh_數學B4_"):
        src=b4_source(row)
        owner=b4_owner(row,src)
        assessment=_assessment_types(owner)
        if src:
            kind,chapter,position=src
            if kind in assessment:
                return GeneratorSlot(owner,kind,kind,b4_source=(chapter,position))
            return None
        return _b4_slot(row,assessment,owner) if assessment else None
    assessment=_assessment_types(skill_id)
    if not assessment:
        return None
    for runtime_type, candidates in get_practice_type_pool(skill_id).items():
        mastery_id=normalize_type_id(runtime_type)
        if mastery_id not in assessment:
            continue
        for candidate in candidates:
            if candidate.get("textbook_example_id") == row.id:
                if row_id in FIXED:
                    return GeneratorSlot(skill_id,mastery_id,runtime_type,source_id=row_id)
                return GeneratorSlot(skill_id, mastery_id, runtime_type, candidate["component_id"])
    return None


def generate_slot(slot, seed, *, shared_seed=None):
    if slot.b4_source:
        from core.b4_chapter_assessment_variants import generate
        data=generate(slot.skill_id,*slot.b4_source,seed,shared_seed=shared_seed)
    elif slot.source_id:
        from core.legacy_chapter_source_variants import generate
        data=generate(slot.skill_id,slot.mastery_id,slot.source_id,seed,shared_seed=shared_seed)
    elif slot.recovered:
        from core.recovered_chapter_assessment_variants import generate
        data=generate(slot.skill_id, slot.mastery_id, seed, position=slot.source_position)
    elif slot.b4_variant:
        from core.b4_curriculum_variants import generate
        data=generate(slot.skill_id, slot.mastery_id, seed)
    else:
        mod=import_module(f"skills.{slot.skill_id}")
        data=normalize_runtime_value(invoke_skill_generate(
            mod, level=1, seed=seed, component_id=slot.component_id,
            problem_type_id=slot.runtime_type, skill_id=slot.skill_id,
        ))
    if not isinstance(data, dict):
        raise ValueError("Assessment generator did not return a question")
    actual_component=data.get("component_id", data.get("generator_key"))
    if slot.component_id and actual_component != slot.component_id:
        raise ValueError("Assessment generator returned a different component")
    return {**data, "mastery_problem_type_id":slot.mastery_id,
            "practice_stage":"assessment", "practice_stage_review":True}



def legacy_source_by_number(original, originals):
    """Use official source position and reviewed statement; never map by title alone."""
    import re
    from difflib import SequenceMatcher
    from unicodedata import normalize
    from core.chapter_self_practice import _ASSESSMENT, _chapter

    def stem(value):
        value=normalize("NFKC",value)
        value=re.sub(r"\(A\).*","",value,flags=re.S)
        value=re.sub(r"\\(?:left|right|overline|quad|mathrm)","",value)
        return re.sub(r"[\\(){}\s。，．,；;.!_=]","",value)

    ranked=[]
    source=stem(original.problem_text)
    for row in originals:
        if (row.problem_type!="self_assessment" or row.source_volume!=original.source_volume
                or _chapter(row.source_chapter)!=original.chapter_number):
            continue
        label=_ASSESSMENT.fullmatch(normalize("NFKC",row.source_description or "").strip())
        if not label or int(label[2]) != -original.id:
            continue
        score=SequenceMatcher(None,source,stem(row.problem_text)).ratio()
        if score>=0.79:
            ranked.append((score,row))
    verified_low_similarity = {(2, 3, 10): 11807, (2, 4, 8): 11892,
                               (3, 1, 10): 11952, (3, 3, 4): 12119,
                               (3, 3, 18): 12116, (3, 3, 19): 12125}
    known_id=verified_low_similarity.get((int(original.source_volume[-1]),original.chapter_number,-original.id))
    if known_id is not None:
        found=[r for r in originals if r.id==known_id and r.source_volume==original.source_volume
               and _chapter(r.source_chapter)==original.chapter_number and r.problem_type=="self_assessment"]
        if len(found)==1:
            return found[0]
    ranked.sort(key=lambda entry: entry[0],reverse=True)
    if ranked and (len(ranked)==1 or ranked[0][0]-ranked[1][0]>=0.04):
        return ranked[0][1]
    return None


def _render_variant(row, context):
    import hashlib
    import hmac
    import json
    import re
    import secrets

    from flask import current_app, redirect, render_template, request, session, url_for

    from core.chapter_self_practice import _chapter
    from core.gencode.answer_grading import grade_answer_for_current_question
    from core.routes.practice import (
        _canonicalize_route_payload, _choice_display_label_and_text, _choice_item_label_text,
        _prepare_runtime_session_payload, _question_delivery_errors,
    )
    from core.practice_student_payload import student_question_payload

    context = {**context,"source_label":"評量變題","generated_round":True}
    key=f"{context['volume'][-2:]}-{_chapter(context['chapter'])}"
    rounds=dict(session.get("chapter_assessment_rounds") or {})
    if not rounds.get(key) or request.method=="POST" and request.form.get("action")=="restart":
        rounds[key]=secrets.token_hex(12)
        session["chapter_assessment_rounds"]=rounds
        if request.method=="POST" and request.form.get("action")=="restart":
            return redirect(url_for("practice.chapter_self_practice", volume=context["volume"],chapter=context["chapter"]))
    slot=resolve_slot(row)
    def unavailable():
        return render_template("chapter_self_practice.html",**context,unavailable=True,
                unavailable_message="這個評量題型目前無法產生已核對的變題。")
    if not slot:
        return unavailable()
    token=hashlib.sha256(f"{key}:{context['pos']}:{rounds[key]}".encode()).hexdigest()
    seed=int(token[:8],16)%1_000_000_000
    shared_seed=int(hashlib.sha256(f"{key}:{rounds[key]}".encode()).hexdigest()[:8],16)
    for retry in range(5):
        try:
            raw=generate_slot(slot,seed+7919*retry,shared_seed=shared_seed)
            candidate=_prepare_runtime_session_payload(_canonicalize_route_payload(raw),slot.skill_id,[])
            if _question_delivery_errors(candidate):
                continue
            public=student_question_payload(candidate)
            choices=[dict(zip(("key","text"),_choice_item_label_text(opt,i)))
                     for i,opt in enumerate(public.get("choices") or ())]
            if len(choices)==4 and len({opt["text"] for opt in choices})==4:
                break
        except (ValueError, RuntimeError, LookupError, ImportError, TypeError):
            current_app.logger.warning("Rejected a chapter variant for %s/%s (try %s)",key,context["pos"],retry+1)
    else:
        return unavailable()
    signature=hmac.new(str(current_app.secret_key).encode(), json.dumps([token,public.get("question_text"),choices,candidate.get("correct_answer")],
                          ensure_ascii=False,default=str).encode(),hashlib.sha256).hexdigest()
    image=public.get("image_base64") or ""
    def safe_media(src):
        return isinstance(src,str) and src.startswith(("data:image/png;base64,","data:image/jpeg;base64,","data:image/webp;base64,","/uploads/","/static/"))
    assets=[]
    for group in ("image_assets","visual_aids"):
        items=public.get(group) or []
        if isinstance(items,(dict,str)):
            items=[items]
        for raw_asset in items:
            if isinstance(raw_asset,dict):
                url=raw_asset.get("url") or raw_asset.get("image_base64") or raw_asset.get("src")
            else:url=raw_asset
            if safe_media(url) and url!=image and url not in {asset["url"] for asset in assets}:
                assets.append({"url":url})
    visual_spec=(public.get("visual_spec") or public.get("diagram_spec")) if not image and not assets else None
    if not (image.startswith(("data:image/png;base64,","data:image/jpeg;base64,","/uploads/"))
            or (slot.recovered or slot.b4_source or slot.source_id) and image.startswith("data:image/svg+xml,")):
        image=None
    submitted=[]
    feedback=solution=None
    multi=public.get("answer_type") in {"multi_choice","multiple_select"}
    if request.method=="POST":
        submitted=request.form.getlist("answer")
        if not hmac.compare_digest(request.form.get("row",""),signature):
            feedback="題目已換新，請依目前這一題作答。"
            submitted=[]
        elif request.form.get("action")=="reference":
            answer=candidate.get("correct_answer")
            steps=(candidate.get("reference_solution") or candidate.get("solution_steps") or candidate.get("detailed_solution")
                   or candidate.get("solution") or "")
            if isinstance(steps,(list,tuple)):
                steps="\n".join(map(str,steps))
            if not isinstance(steps,str):
                steps=""
            solution="\n".join(part for part in (steps,"參考答案："+_choice_display_label_and_text(answer,candidate["choices"])) if part)
        elif not submitted or not multi and len(submitted)!=1:
            feedback="請先作答。"
        elif len(set(submitted))!=len(submitted) or set(submitted)-{opt["key"] for opt in choices}:
            feedback="請選擇畫面上的選項。"
        else:
            answer=",".join(submitted) if multi else submitted[0]
            result=grade_answer_for_current_question(answer,candidate,slot.skill_id) or {}
            feedback={"correct":"答對了！","incorrect":"還不對，可以再試一次。","parse_error":"請檢查作答格式。"}.get(
                result.get("status"),"暫時無法判分，請稍後再試。")
    context["submitted"]=submitted
    stem=public.get("question_text") or public.get("new_question_text") or ""
    stem=re.sub(r"<br\s*/?>","\n",stem,flags=re.I)
    return render_template("chapter_self_practice.html",**context,row_id=signature,stem=stem,
                           variant_image=image,assets=assets,visual_spec=visual_spec,choices=choices,multi=multi,
                           can_check=True,feedback=feedback,solution=solution)
