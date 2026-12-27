"""Reviewed Kangxuan V3 replacement contract; currently scratch-only.

The ordinary preview remains fail-closed. A separate explicitly approved test
artifact is required; no production configuration can enable this route without
removing the scratch guard in a separately reviewed change.
"""
from __future__ import annotations
import hashlib
import json
import re
import sqlite3
import tempfile
import uuid
from fractions import Fraction
from pathlib import Path
from typing import Any

from core.junior_kangxuan_profile import inspect_pair, validate_profile
from core.question_image_assets import build_question_asset_dir

MODES={"objective","mixed_objective_reference","reference_only"}
STAGES={"basic","advanced","assessment"}
TYPES={"number","boolean","relation","short_text","unordered_numeric_set","ordered_numeric_list","unordered_choice_set","scientific_notation","power_notation","fraction_notation","decimal_notation","factor_pair_list","prime_factorization","fixed_digit_string","reduced_fraction","comparison_chain","algebraic_expression","algebraic_shorthand","algebraic_simplified","equation_expression","matching_expression_set","solution_pairs_predicate","linear_inequality_expression","inequality_relation"}
SKILL_TEST_TABLES=("progress","practice_attempts","student_problem_type_mastery","student_abilities","mistake_logs","questions")


def _fail(reason: str):
    raise ValueError("junior_reviewed_"+reason)


def _json(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"))


def _digest(value):
    return hashlib.sha256(value).hexdigest()


def _numeric(value):
    if isinstance(value,bool) or not isinstance(value,(str,int,float)):return False
    try:Fraction(str(value));return True
    except (ValueError,ZeroDivisionError):return False


def _prime_factorization(value):
    if not isinstance(value,str) or not re.fullmatch(r"[1-9]\d*(?:\^[1-9]\d*)?(?:\*[1-9]\d*(?:\^[1-9]\d*)?)*",value):return False
    parts=value.split("*");bases=[]
    import math
    for token in parts:
        terms=token.split("^");base=int(terms[0]);power=int(terms[1]) if len(terms)>1 else 1
        if not 2<=base<=1000000 or power>100 or (len(terms)>1 and power==1) or any(base % j==0 for j in range(2,math.isqrt(base)+1)):return False
        bases.append(base)
    return bases==sorted(set(bases))


def _factor_pair_list(value):
    return isinstance(value,list) and bool(value) and all(isinstance(pair,list) and len(pair)==2 and all(isinstance(n,int) and not isinstance(n,bool) and n>0 for n in pair) and pair[0]<=pair[1] for pair in value) and value==sorted(value) and len({tuple(pair) for pair in value})==len(value) and len({pair[0]*pair[1] for pair in value})==1


def _comparison_chain(value):
    if not isinstance(value,str):return False
    parts=re.split(r"([<>=])",value)
    if len(parts)<3 or len(parts)%2!=1:return False
    def rational(token):
        token=token.strip();mixed=re.fullmatch(r"(-?)(\d+)\s+(\d+)/([1-9]\d*)",token)
        if mixed:return (-1 if mixed[1] else 1)*(Fraction(mixed[2])+Fraction(int(mixed[3]),int(mixed[4])))
        return Fraction(token)
    try:nums=[rational(v) for v in parts[::2]]
    except (ValueError,ZeroDivisionError,TypeError):return False
    return all((a<b if op=="<" else a>b if op==">" else a==b) for a,op,b in zip(nums,parts[1::2],nums[1:]))


def _algebraic_expression(value):
    # Source review validation only; never evaluate arbitrary expressions.
    if not isinstance(value,str) or not 1<=len(value)<=200:return False
    if not re.fullmatch(r"[0-9a-z+*/^(). -]+",value) or not re.search(r"[0-9a-z]",value):return False
    depth=0
    for c in value:
        if c=="(":depth+=1
        elif c==")":depth-=1
        if depth<0:return False
    return depth==0 and not re.search(r"(?:[+*/^.-]$|^[*/^]|[*/^]{2,})",value.strip())


def _linear_inequality_expression(value):
    # Structural source contract only: one or two real inequality operators,
    # exactly one variable symbol across reviewed algebraic sides; no eval.
    if not isinstance(value,str) or not 1<=len(value)<=200:return False
    parts=re.split(r"(<=|>=|<|>|≤|≥)",value)
    return (len(parts) in (3,5) and all(_algebraic_expression(x.strip()) for x in parts[::2])
            and len(set(re.findall(r"[a-z]",value)))==1)


def _solution_pairs_predicate(value):
    if not isinstance(value,dict) or set(value)!={"equation","count"}:return False
    eq=value["equation"];count=value["count"]
    if not isinstance(eq,dict) or set(eq)!={"a","b","c"}:return False
    if not all(_numeric(v) for v in eq.values()):return False
    return isinstance(count,int) and not isinstance(count,bool) and 1<=count<=20 and (Fraction(str(eq["a"]))!=0 or Fraction(str(eq["b"]))!=0)


def _validate_fields(item):
    mode=item.get("grading_proposal")
    fields=item.get("answer_fields")
    if mode not in MODES or not isinstance(fields,list):_fail("invalid_answer_contract")
    if mode=="reference_only":
        if fields or not item.get("reference_answer"):_fail("reference_contract")
    elif not fields:_fail("missing_objective_fields")
    if mode=="mixed_objective_reference" and not item.get("reference_answer"):_fail("missing_reference_component")
    labels=set()
    for field in fields:
        if not isinstance(field,dict):_fail("invalid_answer_field")
        label=field.get("field_id");kind=field.get("answer_type");value=field.get("expected")
        if not isinstance(label,str) or not label or label in labels or kind not in TYPES:_fail("invalid_field_identity")
        labels.add(label)
        notation_match=re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)\*10\^([+-]?\d+)",value) if isinstance(value,str) else None
        valid=(_numeric(value) if kind=="number" else isinstance(value,bool) if kind=="boolean" else
               value in ("<",">","=") if kind=="relation" else
               value in ("<",">","<=",">=","≤","≥") if kind=="inequality_relation" else isinstance(value,str) and bool(value.strip()) if kind=="short_text" else
               isinstance(value,list) and bool(value) and all(isinstance(v,str) and re.fullmatch(r"[A-Z]",v) for v in value) and len(set(value))==len(value) if kind=="unordered_choice_set" else
               bool(notation_match) and 1<=Fraction(notation_match[1])<10 if kind=="scientific_notation" else
               isinstance(value,str) and bool(re.fullmatch(r"(?:\d+|\(-\d+\))\^[1-9]\d*",value)) if kind=="power_notation" else
               isinstance(value,str) and bool(re.fullmatch(r"[+-]?\d+/[1-9]\d*",value)) if kind=="fraction_notation" else
               isinstance(value,str) and bool(re.fullmatch(r"[+-]?\d+\.\d+",value)) if kind=="decimal_notation" else
               _factor_pair_list(value) if kind=="factor_pair_list" else
               (_solution_pairs_predicate(value) and field.get("constraint")==value) if kind=="solution_pairs_predicate" else
               _prime_factorization(value) if kind=="prime_factorization" else
               isinstance(value,str) and bool(re.fullmatch(r"[0-9]+",value)) if kind=="fixed_digit_string" else
               isinstance(value,str) and bool(re.fullmatch(r"-?\d+/[1-9]\d*",value)) and str(Fraction(value))==value if kind=="reduced_fraction" else
               _comparison_chain(value) if kind=="comparison_chain" else
               _linear_inequality_expression(value) if kind=="linear_inequality_expression" else
               _algebraic_expression(value) if kind in ("algebraic_expression","algebraic_shorthand","algebraic_simplified") else
               isinstance(value,str) and value.count("=")==1 and all(_algebraic_expression(v) for v in value.split("=")) if kind=="equation_expression" else
               isinstance(value,list) and bool(value) and all(_algebraic_expression(v) for v in value) and len(set(value))==len(value) if kind=="matching_expression_set" else
               isinstance(value,list) and bool(value) and all(_numeric(x) for x in value))
        if not valid:_fail("invalid_field_expected")
        if kind=="unordered_numeric_set" and len(set(map(lambda v:Fraction(str(v)),value)))!=len(value):_fail("duplicate_set_answer")
    # The earlier review proposal and typed projection must agree byte-for-byte
    # in value grouping; source-specific ordering is supplied by reviewer.
    expected=item.get("expected_answers")
    if mode=="objective":
        if expected != [f["expected"] for f in fields]:_fail("objective_projection_mismatch")
    elif mode=="reference_only":
        if expected!=item["reference_answer"]:_fail("reference_projection_mismatch")
    else:
        if not isinstance(expected,dict) or "graded" not in expected:_fail("mixed_projection_missing")
        graded=expected["graded"];values=list(graded.values()) if isinstance(graded,dict) else graded
        if values != [f["expected"] for f in fields] or item["reference_answer"] != {k:v for k,v in expected.items() if k!="graded"}:
            _fail("mixed_projection_mismatch")


def _scratch_guard(project_root, database_path, configured_root):
    root=Path(project_root).resolve(); db=Path(database_path).resolve()
    if not configured_root or root!=Path(configured_root).resolve():_fail("scratch_root_required")
    # Deliberately require a named ephemeral scratch directory, not a project
    # checkout or an existing service database, even if configuration is wrong.
    if not root.name.startswith("kangxuan-reviewed-scratch-") or db!=root/"instance"/"kumon_math.db":
        _fail("scratch_database_required")
    if not db.is_file():_fail("scratch_database_missing")
    return root,db


def _target_source_scope(scope):
    """Only the verified legacy alias of Kangxuan eighth-grade 2-down chapter 3.

    Include both source chapter spellings in the fingerprint, protection and
    replacement transaction, never in another volume or section. New rows
    retain the exact canonical catalog chapter from _scope.
    """
    curriculum,volume,chapter,section=scope
    if (curriculum,volume,chapter)==("junior_high","數學2下","3 三角形的基本性質") and section in {
        "3-1 三角形與多邊形的內角與外角","3-2 尺規作圖","3-3 三角形的全等性質",
        "3-4 中垂線與角平分線的性質","3-5 三角形的邊角關係"}:
        return "source_curriculum=? AND source_volume=? AND source_chapter IN (?,?) AND source_section=?",(curriculum,volume,chapter,"單元3 三角形的基本性質",section)
    return "source_curriculum=? AND source_volume=? AND source_chapter=? AND source_section=?",tuple(scope)


def _scope(connection, volume, grade, section_code):
    rows=connection.execute("SELECT skill_id,chapter,section,paragraph FROM skill_curriculum WHERE curriculum=? AND volume=? AND grade=?",
                            ("junior_high",volume,grade)).fetchall()
    target=[r for r in rows if str(r[2]).split()[0:1]==[section_code] and str(r[0]).startswith("jh_")]
    if not target or len({(r[1],r[2]) for r in target})!=1:_fail("catalog_scope_ambiguous")
    chapter,section=target[0][1:3];skills={r[0]:r[3] for r in target}
    if len(skills)!=len(target):_fail("duplicate_skill_binding")
    marks=",".join("?" for _ in skills)
    all_links=connection.execute(f"SELECT skill_id,curriculum,volume,grade,chapter,section FROM skill_curriculum WHERE skill_id IN ({marks})",tuple(skills)).fetchall()
    if len(all_links)!=len(skills) or any(tuple(r[1:])!=("junior_high",volume,grade,chapter,section) for r in all_links):
        _fail("cross_scope_skill_id")
    scope=("junior_high",volume,chapter,section)
    scope_sql,scope_args=_target_source_scope(scope)
    if connection.execute(f"SELECT COUNT(*) FROM textbook_examples WHERE skill_id IN ({marks}) AND NOT ({scope_sql})",tuple(skills)+scope_args).fetchone()[0]:
        _fail("skill_used_by_other_textbook_scope")
    if connection.execute(f"SELECT COUNT(*) FROM textbook_examples WHERE {scope_sql} AND skill_id NOT IN ({marks})",scope_args+tuple(skills)).fetchone()[0]:
        _fail("old_section_skill_scope_mismatch")
    return scope,skills


def _preflight(preview,artifact,scope,skills,target_mode="scratch"):
    expected_authorization, status, review_mode={
        "scratch":("scratch_test_only","scratch_verified","checked_against_original_word_pdf"),
        "production":("production_review_candidate","reviewed_candidate","checked_against_original_word_pdf"),
        "production_clone":("production_review_candidate","reviewed_candidate","checked_against_original_word_pdf"),
        "draft":("unreviewed_production_evidence","unreviewed","not_reviewed"),
        "production_ai_source":("ai_reviewed_production_candidate","ai_reviewed_candidate","not_reviewed"),
    }[target_mode]
    if artifact.get("schema_version")!=1 or artifact.get("authorization")!=expected_authorization:
        _fail("explicit_scratch_review_required")
    reviewed=artifact.get("source_review")
    parents=preview.get("parents",[])
    if not isinstance(reviewed,dict) or set(reviewed)!={str(p["ordinal"]) for p in parents} or not parents:
        _fail("review_parent_count_mismatch")
    if preview.get("word_pdf_parent_count_mismatches") or preview["native_math_and_shape_inventory"].get("exact_scope_parents")!=len(parents) or preview["native_math_and_shape_inventory"].get("fraction_atom_mismatches"):
        _fail("source_reconciliation_unresolved")
    if preview.get("formula_conversion",{}).get("formula_failures"):_fail("formula_failure")
    source_ids=set();diagnostics=[];formal=[];chapter_positions=[]
    for p in parents:
        item=reviewed[str(p["ordinal"])]
        source=p["notes"]["source_evidence"];a=p["notes"]["question_anchor"]
        if not isinstance(item,dict) or item.get("source_anchor_id")!=a["anchor_id"] or a["anchor_id"] in source_ids:
            _fail("review_anchor_mismatch")
        source_ids.add(a["anchor_id"])
        if (item.get("source_pdf_sha256")!=source["pdf_sha256"] or item.get("source_docx_sha256")!=source["docx_sha256"] or
            item.get("source_kind")!=p["kind"] or item.get("pdf_pages")!=p["pdf_pages"] or
            item.get("word_body_scope")!=p["private_word_scope_review"]["body_range"]):
            _fail("source_pin_mismatch")
        if item.get("manual_math_review")!=review_mode or item.get("review_status")!=status:
            _fail("parent_review_missing")
        if item.get("chapter_position")!=p.get("chapter_assessment_order"):
            _fail("chapter_position_mismatch")
        _validate_fields(item)
        if p.get("required_visual_unresolved"):_fail("required_visual_unresolved")
        candidates=p.get("vector_figure_candidates",[])
        figures=item.get("reviewed_figures",[])
        if len(figures)!=len(candidates):_fail("figure_count_mismatch")
        for f,c in zip(figures,candidates):
            if (f.get("pdf_page")!=c["pdf_page"] or f.get("bbox")!=c["crop_bbox"] or
                f.get("review_status")!=status or not isinstance(f.get("sha256"),str)):
                _fail("figure_review_mismatch")
        if p["kind"]=="pretest":
            if item.get("stage_proposal")!="prerequisite_diagnostic" or p.get("chapter_assessment_order") is not None:
                _fail("diagnostic_mastery_forbidden")
            diagnostics.append((p,item));continue
        if item.get("actual_existing_skill_id") not in skills or item.get("stage_proposal") not in STAGES:
            _fail("invalid_exact_skill_binding")
        if p.get("chapter_assessment_order") is not None:
            if item["stage_proposal"]!="assessment":_fail("assessment_stage_mismatch")
            chapter_positions.append(p["chapter_assessment_order"])
        formal.append((p,item))
    if chapter_positions!=list(range(1,len(chapter_positions)+1)):_fail("chapter_order_gap")
    return formal,diagnostics


def _persist_bytes(root, relative, data, created):
    dest=(root/relative).resolve()
    if not dest.is_relative_to(root):_fail("asset_outside_scratch")
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():
        if dest.read_bytes()!=data:_fail("content_address_collision")
    else:
        # create exclusively (no overwrite of previous accepted source assets)
        with dest.open("xb") as fh:fh.write(data)
        created.append(dest)
    return dest


def _reviewed_crop_scale(scope):
    # Fifth-volume source reviews explicitly inspected these original PDF crop
    # frames at 144 dpi. Preserve the exact reviewed bytes, rather than silently
    # rerendering at 216 dpi. Every scope retains strict candidate SHA checks.
    # All earlier volumes and 3-up 1-1 keep their established 216 dpi.
    known_144_dpi = {
        ("1 相似形", "1-2 比例線段"),
        ("1 相似形", "1-3 縮放與相似"),
        ("1 相似形", "1-4 相似三角形的應用"),
        ("2 圓", "2-1 點、直線與圓之間的位置關係"),
        ("2 圓", "2-2 圓心角、圓周角與弧的關係"),
        ("3 幾何與證明", "3-1 證明與推理"),
        ("3 幾何與證明", "3-2 三角形的外心、內心與重心"),
    }
    return 2 if tuple(scope[:2]) == ("junior_high", "數學3上") and tuple(scope[2:]) in known_144_dpi else 3


def _render_approved_assets(root,pdf,formal,diagnostics,scope,created):
    import fitz
    scale = _reviewed_crop_scale(scope)
    assetdir=build_question_asset_dir(scope[0],"kangxuan",scope[1],scope[2],scope[3])
    mapped={}
    with fitz.open(pdf) as doc:
        for p,item in formal+diagnostics:
            aid=p["notes"]["question_anchor"]["anchor_id"];assets=[]
            for i,f in enumerate(item["reviewed_figures"]):
                pg=int(f["pdf_page"]);bbox=fitz.Rect(f["bbox"])
                if pg<1 or pg>len(doc) or bbox.is_empty or not doc[pg-1].rect.contains(bbox):_fail("invalid_crop")
                pix=doc[pg-1].get_pixmap(matrix=fitz.Matrix(scale,scale),clip=bbox,alpha=False)
                data=pix.tobytes("png");sha=_digest(data)
                if sha!=f["sha256"]:_fail("crop_digest_mismatch")
                relative=f"{assetdir}/{aid}_{i+1}_{sha[:16]}.png"
                _persist_bytes(root,relative,data,created)
                assets.append({"asset_type":"pdf_visual_crop","asset_slot":f"pdf_visual_{i+1:02d}","source":"pdf","path":relative,
                    "display_path":relative,"page_index":pg-1,"source_page":pg,"bbox":list(bbox),"needs_crop_review":False,"needs_image_conversion":False,
                    "visual_classification":"required","visual_status":"accepted","visual_review_reasons":[],"question_anchor":aid,"width":pix.width,
                    "height":pix.height,"file_size":len(data),"sha256":sha,"dpi":72*scale})
            mapped[aid]=assets
    return mapped


def _hash_rows(connection,table,where="",params=()):
    # Sort encoded rows rather than depending on rowid or DB read order.
    rows=connection.execute(f'SELECT * FROM "{table}"'+(" WHERE "+where if where else ""),params).fetchall()
    return len(rows),_digest("\n".join(sorted(repr(tuple(r)) for r in rows)).encode())


def _table_exists(connection,table):
    return bool(connection.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(table,)).fetchone())


def _protect_scope(connection,scope,skills):
    marks=",".join("?" for _ in skills);args=tuple(skills)
    predicates={t:(f"skill_id NOT IN ({marks}) OR skill_id IS NULL",args) for t in SKILL_TEST_TABLES if _table_exists(connection,t)}
    # Source coordinates—not skill membership—define textbook scope.
    target,target_args=_target_source_scope(scope)
    predicates["textbook_examples"]=("NOT ("+target+")",target_args)
    if _table_exists(connection,"gencode_component_tracker"):
        predicates["gencode_component_tracker"]=(f"NOT (gencode_status='failed' AND skill_id IN ({marks}) AND textbook_example_id IN (SELECT id FROM textbook_examples WHERE {target}))",args+target_args)
    # Explicit coordinates on these records must be absent or match this scope.
    for t in ("mistake_notebook_entries","exam_analysis"):
        if not _table_exists(connection,t):continue
        c=connection.execute(f'SELECT COUNT(*) FROM "{t}" WHERE skill_id IN ({marks}) AND ((curriculum IS NOT NULL AND curriculum<>?) OR (volume IS NOT NULL AND volume<>?) OR (chapter IS NOT NULL AND chapter<>?) OR (section IS NOT NULL AND section<>?))',args+scope).fetchone()[0]
        if c:_fail("cross_scope_history")
        predicates[t]=(f"skill_id NOT IN ({marks}) OR skill_id IS NULL",args)
    if _table_exists(connection,"quiz_attempts"):
        predicates["quiz_attempts"]=(f"question_id NOT IN (SELECT id FROM questions WHERE skill_id IN ({marks}))",args)
    return {t:_hash_rows(connection,t,*predicates.get(t,("",()))) for (t,) in connection.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}


def preview_fingerprint(preview):
    """Pin precisely what the reviewer saw, even if parser code later changes."""
    rows=[{"anchor":p["notes"]["question_anchor"],"stem":p["student_stem"],"kind":p["kind"],
           "chapter_order":p.get("chapter_assessment_order"),"word_scope":p["private_word_scope_review"]["body_range"],
           "figures":p.get("vector_figure_candidates",[])} for p in preview["parents"]]
    return _digest(_json(rows).encode())


def old_scope_fingerprint(connection,scope,skills):
    """Bind review to current exact section and its test rows, not other users."""
    marks=",".join("?" for _ in skills);args=tuple(skills)
    target,target_args=_target_source_scope(scope)
    bound={"textbook_examples":_hash_rows(connection,"textbook_examples",target,target_args),
           "skill_curriculum":_hash_rows(connection,"skill_curriculum",f"skill_id IN ({marks})",args)}
    for t in (*SKILL_TEST_TABLES,"mistake_notebook_entries","exam_analysis"):
        if _table_exists(connection,t):bound[t]=_hash_rows(connection,t,f"skill_id IN ({marks})",args)
    # A review token also pins legacy tracker/job/cross-catalog links. A failed
    # tracker cannot silently become usable or acquire references after review.
    for t in ("gencode_component_tracker","gencode_v3_healer_telemetry_events","b4_textbook_catalog_members"):
        if _table_exists(connection,t):bound[t]=_hash_rows(connection,t,f"textbook_example_id IN (SELECT id FROM textbook_examples WHERE {target})",target_args)
    if _table_exists(connection,"gencode_v3_orchestrator_jobs"):
        bound["gencode_v3_orchestrator_jobs"]=_hash_rows(connection,"gencode_v3_orchestrator_jobs",f"skill_id IN ({marks})",args)
    if _table_exists(connection,"b4_textbook_catalog_generator_sources"):
        bound["b4_textbook_catalog_generator_sources"]=_hash_rows(connection,"b4_textbook_catalog_generator_sources",f"generator_skill IN ({marks})",args)
    return _digest(_json(bound).encode())


def _cleanup_test_scope(connection,scope,skills,old_ids):
    marks=",".join("?" for _ in skills);args=tuple(skills);removed={}
    # Where old generator links exist, a reviewed component-retirement policy
    # is required. Never silently orphan generated programs or other volumes.
    if old_ids:
        ph=",".join("?" for _ in old_ids)
        for t in ("gencode_v3_healer_telemetry_events","b4_textbook_catalog_members"):
            if _table_exists(connection,t) and connection.execute(f'SELECT COUNT(*) FROM "{t}" WHERE textbook_example_id IN ({ph})',tuple(old_ids)).fetchone()[0]:
                _fail("existing_generator_or_catalog_links")
    if _table_exists(connection,"gencode_v3_orchestrator_jobs") and connection.execute(f"SELECT COUNT(*) FROM gencode_v3_orchestrator_jobs WHERE skill_id IN ({marks})",args).fetchone()[0]:
        _fail("existing_generator_jobs")
    if old_ids and _table_exists(connection,"gencode_component_tracker"):
        ph=",".join("?" for _ in old_ids)
        trackers=connection.execute(f"SELECT textbook_example_id,skill_id,component_id,gencode_status FROM gencode_component_tracker WHERE textbook_example_id IN ({ph})",tuple(old_ids)).fetchall()
        for old_id,skill,component,status in trackers:
            if status!="failed" or skill not in skills or component!=f"src_{old_id}":_fail("existing_generator_or_catalog_links")
            if connection.execute("SELECT skill_id FROM textbook_examples WHERE id=?",(old_id,)).fetchone()!=(skill,):_fail("cross_scope_generator_tracker")
            if _table_exists(connection,"b4_textbook_catalog_generator_sources") and connection.execute("SELECT 1 FROM b4_textbook_catalog_generator_sources WHERE component_id=? AND generator_skill=?",(component,skill)).fetchone():_fail("published_generator_catalog_reference")
            if _table_exists(connection,"gencode_v3_healer_telemetry_events") and connection.execute("SELECT 1 FROM gencode_v3_healer_telemetry_events WHERE component_id=? AND skill_id=?",(component,skill)).fetchone():_fail("generator_telemetry_reference")
            package=Path(__file__).resolve().parents[1]/"agent_skills_v3"/skill
            if (package/"components"/component).exists():_fail("existing_generator_component_files")
            manifest=package/"component_manifest.json"
            if manifest.is_file() and component in manifest.read_text(encoding="utf-8"):_fail("existing_generator_manifest_reference")
        if trackers:
            removed["gencode_component_tracker"]=connection.execute(f"DELETE FROM gencode_component_tracker WHERE gencode_status='failed' AND textbook_example_id IN ({ph})",tuple(old_ids)).rowcount
    if _table_exists(connection,"mistake_notebook_entries") and _table_exists(connection,"practice_attempts"):
        query=f"SELECT COUNT(*) FROM mistake_notebook_entries WHERE (skill_id NOT IN ({marks}) OR skill_id IS NULL) AND (source_attempt_id IN (SELECT id FROM practice_attempts WHERE skill_id IN ({marks})) OR resolved_attempt_id IN (SELECT id FROM practice_attempts WHERE skill_id IN ({marks})))"
        if connection.execute(query,args*3).fetchone()[0]:_fail("cross_scope_attempt_reference")
    if _table_exists(connection,"student_problem_type_mastery") and _table_exists(connection,"practice_attempts"):
        query=f"SELECT COUNT(*) FROM student_problem_type_mastery WHERE skill_id NOT IN ({marks}) AND (last_attempt_id IN (SELECT id FROM practice_attempts WHERE skill_id IN ({marks})) OR mastery_attempt_id IN (SELECT id FROM practice_attempts WHERE skill_id IN ({marks})))"
        if connection.execute(query,args*3).fetchone()[0]:_fail("cross_scope_mastery_reference")
    def delete(t,where,params):
        if _table_exists(connection,t):removed[t]=connection.execute(f'DELETE FROM "{t}" WHERE '+where,params).rowcount
    delete("mistake_notebook_entries",f"skill_id IN ({marks})",args)
    delete("quiz_attempts",f"question_id IN (SELECT id FROM questions WHERE skill_id IN ({marks}))",args)
    delete("exam_analysis",f"skill_id IN ({marks})",args)
    for t in SKILL_TEST_TABLES:delete(t,f"skill_id IN ({marks})",args)
    target,target_args=_target_source_scope(scope)
    delete("textbook_examples",target,target_args)
    return removed


def _row_payload(p,item,scope,paragraph,assets,digest,target_mode="scratch",source_review_provenance=None):
    a=p["notes"]["question_anchor"];fields=item["answer_fields"]
    note={"question_anchor":a,"source_evidence":{k:v for k,v in p["notes"]["source_evidence"].items() if k not in ("word_evidence","word_structural_evidence")},
      "source_type":p["source_type"],"source_kind":p["kind"],"source_order":p["ordinal"],"publisher":"kangxuan",
      "skill_binding":{"source":"reviewed_kangxuan_scope","skill_id":item["actual_existing_skill_id"],"diagnostic_concept":item.get("diagnostic_concept") or paragraph},
      "stage_hint":item["stage_proposal"],"chapter_assessment_order":p.get("chapter_assessment_order"),"mastery_scope":"section",
      "reviewed_answer_contract":{"grading_mode":item["grading_proposal"],"fields":[{k:v for k,v in f.items() if k!="expected"} for f in fields]},
      "needs_image":bool(assets),"image_assets":assets,"needs_review":False,"import_confidence":1.0,
      "junior_review_artifact_sha256":digest,"review_status":"scratch_verified" if target_mode=="scratch" else "reviewed_candidate_approved","review_target":target_mode,"generator_status":"not_generated",
      "reviewed_stem_sha256":_digest(p["student_stem"].encode()),
      # Imported source practice is nonautomatic until Gencode review.
      "auto_grade":False}
    if source_review_provenance:
        note["source_review_provenance"]=source_review_provenance
        note["review_status"]="ai_reviewed_candidate_approved"
    desc=f"{p['label']} [{p['source_type']} | anchor_id={a['anchor_id']}]"
    return (item["actual_existing_skill_id"],*scope,desc,paragraph,p["student_stem"],p["source_type"],
            _json([f["expected"] for f in fields]) if fields else None,_json(item["reference_answer"]) if item.get("reference_answer") is not None else item.get("reviewed_solution"),
            _json(note),1,1.0)


def reviewed_replace_scratch(*,project_root, database_path,configured_root,docx,pdf,volume,grade,artifact_bytes,artifact_sha256,force_failure=False,approval_context=None):
    root,dbpath=_scratch_guard(project_root,database_path,configured_root)
    return _reviewed_replace(root=root,dbpath=dbpath,docx=docx,pdf=pdf,volume=volume,grade=grade,artifact_bytes=artifact_bytes,artifact_sha256=artifact_sha256,force_failure=force_failure,approval_context=approval_context)


def reviewed_replace_production(*,project_root,database_path,settings,docx,pdf,volume,grade,artifact_bytes,artifact_sha256,approval_context,signed_token,secret_key,token_max_age):
    from itsdangerous import URLSafeTimedSerializer,BadSignature
    from core.junior_kangxuan_target import production_guard
    if not isinstance(approval_context,dict) or approval_context.get("mode")!="signed_production_review":_fail("signed_production_review_required")
    try:claims=URLSafeTimedSerializer(secret_key,salt="junior-kangxuan-v3-review-v1").loads(signed_token,max_age=int(token_max_age))
    except BadSignature:_fail("production_signature_invalid")
    if not isinstance(claims,dict) or claims.get("actor_id")!=approval_context.get("reviewer_id") or claims.get("task_id")!=approval_context.get("task_id") or claims.get("artifact_sha256")!=artifact_sha256 or claims.get("old_scope_sha256")!=approval_context.get("old_scope_sha256") or claims.get("preview_sha256")!=approval_context.get("preview_sha256") or claims.get("policy_sha256")!=approval_context.get("policy_sha256") or _digest(signed_token.encode())!=approval_context.get("signed_token_sha256"):
        _fail("production_signature_claim_mismatch")
    root,dbpath,target=production_guard(project_root,database_path,**settings,actor=claims["actor_id"],scope=claims["scope"],artifact_sha256=artifact_sha256,expected_digest=claims["policy_sha256"])
    if claims.get("target_mode")!=target["target_mode"]:_fail("production_target_mode_mismatch")
    if _digest(Path(docx).read_bytes())!=claims.get("docx_sha256") or _digest(Path(pdf).read_bytes())!=claims.get("pdf_sha256"):_fail("production_source_changed")
    if target["policy"].get("schema_version")==3:
        from core.junior_ai_source_review import verify_ai_source_evidence
        artifact=json.loads(artifact_bytes);preview=inspect_pair(Path(docx),Path(pdf),volume=volume)
        proof=verify_ai_source_evidence(root,artifact,artifact_sha256,claims["scope"],preview,preview_fingerprint(preview),claims["docx_sha256"],claims["pdf_sha256"],target["policy"])
        if claims.get("actual_source_review")!=proof:_fail("ai_source_review_context_changed")
        approval_context={**approval_context,"source_review_provenance":proof}
    elif json.loads(artifact_bytes).get("authorization")=="ai_reviewed_production_candidate":_fail("ai_source_policy_required")
    def recheck():
        checked=production_guard(root,dbpath,**settings,actor=claims["actor_id"],scope=claims["scope"],artifact_sha256=artifact_sha256,expected_digest=claims["policy_sha256"])
        if checked[2]["policy"].get("schema_version")==3:
            if _digest(Path(docx).read_bytes())!=claims["docx_sha256"] or _digest(Path(pdf).read_bytes())!=claims["pdf_sha256"]:_fail("production_source_changed")
            if verify_ai_source_evidence(root,artifact,artifact_sha256,claims["scope"],preview,preview_fingerprint(preview),claims["docx_sha256"],claims["pdf_sha256"],checked[2]["policy"])!=proof:_fail("ai_source_review_context_changed")
        return checked
    return _reviewed_replace(root=root,dbpath=dbpath,docx=docx,pdf=pdf,volume=volume,grade=grade,artifact_bytes=artifact_bytes,artifact_sha256=artifact_sha256,approval_context=approval_context,target_mode=target["target_mode"],policy_recheck=recheck)


def _reviewed_replace(*,root,dbpath,docx,pdf,volume,grade,artifact_bytes,artifact_sha256,force_failure=False,approval_context=None,target_mode="scratch",policy_recheck=None):
    if _digest(artifact_bytes)!=artifact_sha256:_fail("artifact_digest_mismatch")
    artifact=json.loads(artifact_bytes)
    if not isinstance(artifact,dict):_fail("artifact_not_object")
    if validate_profile("junior_high","kangxuan",volume)!=int(grade):_fail("grade_mismatch")
    preview=inspect_pair(Path(docx),Path(pdf),volume=volume)
    if approval_context is not None and approval_context.get("preview_sha256")!=preview_fingerprint(preview):
        _fail("reviewed_preview_changed")
    created=[];connection=sqlite3.connect(dbpath);lock=None
    try:
        connection.execute("PRAGMA foreign_keys=ON")
        scope,skills=_scope(connection,volume,int(grade),preview["section_code"])
        source_mode=target_mode
        if target_mode=="production" and approval_context and approval_context.get("source_review_provenance",{}).get("mode")=="ai_source_evidence":source_mode="production_ai_source"
        formal,diagnostics=_preflight(preview,artifact,scope,skills,source_mode)
        if target_mode!="scratch":
            from core.junior_kangxuan_target import acquire_scope_lock
            if list(scope)!=policy_recheck()[2]["policy"]["scope"]:_fail("production_actual_scope_mismatch")
            lock=acquire_scope_lock(root,scope)
        # Explicit chapter scope is catalog authoritative, artifact exact pin.
        if artifact.get("scope")!=list(scope):_fail("review_scope_mismatch")
        # Validate figure bytes BEFORE deletion and mount by hash.
        assets=_render_approved_assets(root,Path(pdf),formal,diagnostics,scope,created)
        diag={"artifact_sha256":artifact_sha256,"scope":scope,"prerequisite_diagnostics":[{"source":p["notes"]["question_anchor"],"stem":p["student_stem"],"answer_fields":i["answer_fields"],"reference_answer":i.get("reference_answer"),"assessment_mastery_credit":False,"assets":assets[p["notes"]["question_anchor"]["anchor_id"]]} for p,i in diagnostics]}
        diag_rel=f"instance/junior_reviewed_diagnostics/{preview['section_code']}_{artifact_sha256}.json"
        _persist_bytes(root,diag_rel,_json(diag).encode(),created)
        # Back up prior committed DB before any replacement; unique label.
        from core.textbook_importer_v3_pipeline import ensure_db_backup,_require_verified_replace_backup
        backup=ensure_db_backup(project_root=root,label="junior_"+uuid.uuid4().hex,online=True);_require_verified_replace_backup(backup)
        connection.execute("BEGIN IMMEDIATE")
        baseline_fk=connection.execute("PRAGMA foreign_key_check").fetchall()
        if baseline_fk:_fail("baseline_fk_violation")
        protected_before=_protect_scope(connection,scope,skills)
        if approval_context is not None:
            if approval_context.get("mode")!=("signed_scratch_review" if target_mode=="scratch" else "signed_production_review") or approval_context.get("old_scope_sha256")!=old_scope_fingerprint(connection,scope,skills):
                _fail("stale_review_scope")
            receipt={"artifact_sha256":artifact_sha256,"scope":list(scope),"approval":approval_context,"target_mode":target_mode,
                     "anchors":{p["notes"]["question_anchor"]["anchor_id"]:{"skill_id":item["actual_existing_skill_id"],"stem_sha256":_digest(p["student_stem"].encode())} for p,item in formal}}
            receipt_rel=f"instance/junior_review_receipts/{artifact_sha256}.json"
            prior_receipt=root/receipt_rel
            if prior_receipt.is_file():
                prior=json.loads(prior_receipt.read_text(encoding="utf-8"))
                if any(prior.get(k)!=receipt[k] for k in ("artifact_sha256","scope","anchors","target_mode")):_fail("receipt_drift")
            else:_persist_bytes(root,receipt_rel,_json(receipt).encode(),created)
        columns="skill_id,source_curriculum,source_volume,source_chapter,source_section,source_description,source_paragraph,problem_text,problem_type,correct_answer,detailed_solution,notes,difficulty_level,difficulty_h"
        target,target_args=_target_source_scope(scope)
        old=connection.execute(f"SELECT id,notes FROM textbook_examples WHERE {target}",target_args).fetchall()
        current_anchors=set();same=True
        for _,raw in old:
            try:n=json.loads(raw or "{}")
            except Exception:n={}
            if n.get("junior_review_artifact_sha256")!=artifact_sha256:same=False
            current_anchors.add(n.get("question_anchor",{}).get("anchor_id"))
        wanted={p["notes"]["question_anchor"]["anchor_id"] for p,_ in formal}
        if same and len(old)==len(formal) and current_anchors==wanted:
            expected_rows=[_row_payload(p,item,scope,skills[item["actual_existing_skill_id"]],assets[p["notes"]["question_anchor"]["anchor_id"]],artifact_sha256,target_mode,(approval_context or {}).get("source_review_provenance")) for p,item in formal]
            actual_rows=connection.execute(f"SELECT {columns} FROM textbook_examples WHERE source_curriculum=? AND source_volume=? AND source_chapter=? AND source_section=?",scope).fetchall()
            if sorted(map(repr,actual_rows))!=sorted(map(repr,expected_rows)):_fail("existing_reviewed_row_drift")
            connection.rollback()
            return {"ok":True,"status":"idempotent_reuse","source_rows":len(formal),"diagnostic_parents":len(diagnostics),"deleted":{},"backup":backup,"protected_tables":len(protected_before),"asset_count":sum(len(x) for x in assets.values()),"diagnostic_artifact":diag_rel}
        removed=_cleanup_test_scope(connection,scope,skills,[r[0] for r in old])
        if force_failure:_fail("injected_after_delete")
        for p,item in formal:
            aid=p["notes"]["question_anchor"]["anchor_id"]
            payload=_row_payload(p,item,scope,skills[item["actual_existing_skill_id"]],assets[aid],artifact_sha256,target_mode,(approval_context or {}).get("source_review_provenance"))
            connection.execute(f"INSERT INTO textbook_examples ({columns}) VALUES ({','.join('?' for _ in payload)})",payload)
        new=connection.execute("SELECT id,notes FROM textbook_examples WHERE source_curriculum=? AND source_volume=? AND source_chapter=? AND source_section=?",scope).fetchall()
        observed=[json.loads(n)["question_anchor"]["anchor_id"] for _,n in new]
        if len(new)!=len(formal) or set(observed)!=wanted or len(set(observed))!=len(observed):_fail("replacement_anchor_count")
        if _protect_scope(connection,scope,skills)!=protected_before:_fail("protected_scope_changed")
        if connection.execute("PRAGMA foreign_key_check").fetchall():_fail("foreign_key_violation")
        if policy_recheck:policy_recheck()
        connection.commit()
        return {"ok":True,"status":"scratch_replaced" if target_mode=="scratch" else "production_clone_replaced" if target_mode=="production_clone" else "production_replaced","source_rows":len(formal),"diagnostic_parents":len(diagnostics),"deleted":removed,"backup":backup,
                "protected_tables":len(protected_before),"asset_count":sum(len(x) for x in assets.values()),"diagnostic_artifact":diag_rel,"fk_check":0,
                "source_anchors":len(wanted),"new_ids":[i for i,_ in new]}
    except BaseException:
        connection.rollback()
        for path in reversed(created):
            if path.is_relative_to(root) and path.is_file():path.unlink()
        raise
    finally:
        connection.close()
        if lock is not None and lock.is_file():lock.unlink()
