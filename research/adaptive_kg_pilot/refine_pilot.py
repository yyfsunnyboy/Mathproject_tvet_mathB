"""Reproducible candidate refinement for minimum unlike-sign addition pilot.
No production DB, source stems, or routing; official PDFs stay private.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,re,sys
from fractions import Fraction
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
sys.path.insert(0,str(ROOT))
from core.domain.promoted.junior_kangxuan_12_integer_add_subtract import domain as d12
from core.domain.promoted.junior_kangxuan_11_numbers import domain as d11
now=datetime.now(timezone.utc).isoformat()
def readj(name):return json.loads((OUT/name).read_text(encoding="utf8"))
def readl(name):return [json.loads(x) for x in (OUT/name).read_text(encoding="utf8").splitlines() if x]
def writej(name,obj):(OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
def writel(name,rows):(OUT/name).write_text("".join(json.dumps(x,ensure_ascii=False,sort_keys=True)+"\n" for x in rows),encoding="utf8")
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
file=Path.home()/"MathB_private_materials"/"adaptive_learning_sources_20261229"/"moe_1070066476B_math.pdf"
assert sha(file)=="a9fd74c24933b16e256fcbcfe77ccf24e687dc5c5795b45215859d3a1439ef21"
srcs=[x for x in readj("source_manifest.json") if x["source_id"]!="moe-math-1070066476B"]
srcs.append(dict(source_id="moe-math-1070066476B",publisher="教育部",uri="https://edu.law.moe.gov.tw/Download.ashx?FileID=31051&id=GL001788&type=LAW",document_version="107年6月版；107年7月26日臺教授國部字第1070066476B號令",publication_date="2018-07-26",retrieved_at=now,sha256=sha(file),rights_status="reference_only",allowed_use="僅記錄官方代碼與自主概念摘要；不複製領綱全文",rights_evidence="教育部主管法規共用系統 GL001788；本試點不以來源公開等同全文授權",locator="PDF第1頁版本、第12頁 n-IV-2、第38頁 N-7-3/4/5/6/8；法規 https://edu.law.moe.gov.tw/LawContent.aspx?id=GL001788",verification="official attachment fetched; 82 pages; exact sha256 and relevant codes verified locally"))
for src in srcs:
    if src["source_id"]=="k12ea-basic-content":
        src["locator"]="七年級：NC-7-3-1、2、3a（整數加減等）、NC-7-3-3b（乘除與混合）、NC-7-4-1、2（運算性質）、NC-7-5-1、2、3（數線、量值、距離）"
        src["verification"]="2026-12-29 actual public HTML indicator listing read; associated material not downloaded or copied; individual sub-indicator definitions unverified, grouped codes only"
writej("source_manifest.json",srcs)
standards=[x for x in readl("curriculum_standards.jsonl") if x["source_ref"]!="k12ea-basic-content"]
for x in standards:
    x["source_ref"]="moe-math-1070066476B"; x["version"]="1070066476B"
for code,topic in (("NC-7-3-1/2/3a","帶符號數、相反數及加減"),("NC-7-3-3b","乘除與混合算式"),("NC-7-4-1/2","運算性質"),("NC-7-5-1/2/3","數線、量值及距離")):
    standards.append(dict(standard_id="tw-basic-"+code,official_code=code,standard_kind="grouped_basic_learning_indicator",grade_or_stage=7,curriculum="TW108",topic=topic,source_ref="k12ea-basic-content",version="public-list-2026-12-29",coverage_scope="grouped title verified only; do not infer separate sub-indicator definitions"))
writel("curriculum_standards.jsonl",standards)
nodes=readl("kc_nodes.jsonl")
for n in nodes:
    if "moe-math-1070066476B" not in n["source_refs"]:n["source_refs"].append("moe-math-1070066476B")
writel("kc_nodes.jsonl",nodes)
maps=readl("standard_kc_map.jsonl")
maps=[x for x in maps if not x["standard_id"].startswith("tw-basic-")]
for m in maps:
    if "moe-math-1070066476B" not in m["evidence_refs"]:m["evidence_refs"].append("moe-math-1070066476B")
    if m["standard_id"] in ("tw108-N-7-3","tw108-N-7-5"):
        code="NC-7-3-1/2/3a" if m["standard_id"].endswith("3") else "NC-7-5-1/2/3"
        extra=dict(m,standard_id="tw-basic-"+code,coverage_scope="grouped indicator only",mapping_reason="群組標題與自主 KC 語義相容，未聲稱個別子指標完整對應",evidence_refs=["k12ea-basic-content","mathb-original-math"])
        # extra relationship collected separately below to avoid mutating iteration
        m["_group"]=extra
extra=[m.pop("_group") for m in maps if "_group" in m]
writel("standard_kc_map.jsonl",maps+extra)
edges=readl("edge_candidates.jsonl")
for e in edges:
    if "moe-math-1070066476B" not in e["source_refs"]:e["source_refs"].append("moe-math-1070066476B")
writel("edge_candidates.jsonl",edges)
# Scope is explicit: every current 1-1/1-2 registry operation receives a disposition;
# only direct one-positive/one-negative sums can be the first target KC evidence.
direct={
    "junior_kx_12_src05":("part_1",),
    "junior_kx_12_src06":("part_1",),
    "junior_kx_12_src07":("part_1","part_2"),
    "junior_kx_12_src08":("part_1","part_2"),
    "junior_kx_12_src10":("part_3","part_4"),
    "junior_kx_12_src35":("part_1",),
    "junior_kx_wb_1up_12_b02":("f2",),
}
inventory=readj("scope_inventory.json")
def expr_from(q,op,field):
    if op.endswith(("src05","src06")):
        return q["question"].split("再填 ")[-1].split(" 的結果")[0]
    if op.startswith("junior_kx_wb"):
        return next(p["label"] for p in q["answer_contract"]["parts"] if p["key"]==field)
    match=dict(re.findall(r"\((\d+)\)\s+([^；\n]+)",q["question"]))
    return match[field.split("_")[1]]
def parse_two(expr):
    expr=expr.strip().rstrip("。").replace("−","-").replace(" ","").replace("(","").replace(")","")
    m=re.fullmatch(r"([+-]?\d+)\+([+-]?\d+)",expr)
    assert m,expr
    a,b=map(int,m.groups()); assert a*b<0,(a,b)
    return a,b
def mastery(op):
    return d12.mastery_for(int(op[-2:])) if op.startswith("junior_kx_12_src") else op
mapped=[]; dispositions=[]; coverage=dict(positive=0,negative=0,zero=0); total=0
for section in inventory["sections"][:2]:
    mod=d11 if section["section"]=="1-1" else d12
    for row in section["operations"]:
        op=row["operation_id"]
        q=mod.adapt(mod.build(seed=42,domain_operation=op),domain_operation=op)
        parts=q.get("answer_contract",{}).get("parts",[])
        keys=tuple(x["key"] for x in parts) or ("answer",)
        fs=direct.get(op,())
        assert set(fs)<=set(keys)
        for field in keys:
            dispositions.append(dict(section=section["section"],problem_type_id=op,component_id=q.get("component_id"),field=field,disposition="candidate_target" if field in fs else "excluded_from_minimum_target",reason="direct two opposite-sign integer summands" if field in fs else "not isolated unlike-sign sum; could be prerequisite, mixed operation, contextual reasoning, or other objective",routing_enabled=False))
        if not fs: continue
        baseline_fields=keys
        for seed in range(80):
            v=mod.adapt(mod.build(seed=seed,domain_operation=op),domain_operation=op)
            assert v["component_id"]==q["component_id"] and tuple(p["key"] for p in v["answer_contract"]["parts"])==baseline_fields
            for f in fs:
                a,b=parse_two(expr_from(v,op,f)); expected=a+b
                assert Fraction(v["answer"][f])==expected,(op,seed,f)
                coverage["positive" if expected>0 else "negative" if expected<0 else "zero"]+=1
                total+=1
        for f in fs:
            mapped.append(dict(problem_type_id=op,mastery_type_id=mastery(op),component_id=q["component_id"],answer_field=f,primary_kc_ids=["mathb.kc.integer.unlike-add"],other_kc_ids=[],strategy_id="unspecified",applicability_condition="only the direct result field; no strategy inferred; submit-correlated fields not independent attempts",solution_evidence_ref="promoted generator via build/adapt; independently parse and sum two signed operands",test_seed_refs=["0–79"],contract_version="candidate-refinement-v0.2",status="candidate",routing_enabled=False))
writel("item_kc_map.jsonl",mapped)
writel("minimum_scope_disposition.jsonl",dispositions)
writej("minimum_target_coverage.json",dict(operations_considered=len({x["problem_type_id"] for x in dispositions}),fields_considered=len(dispositions),operations_mapped=len(direct),canonical_masteries=len({x["mastery_type_id"] for x in mapped}),mapped_fields=len(mapped),independent_arithmetic_field_checks=total,result_sign_counts=coverage,limitations="candidate mapping; no claim all 1-1/1-2 mastery covered. Original generators/checkers not modified. Mathematical oracle compares emitted answers, not student input grading."))
manifest=readj("graph_version_manifest.json")
manifest["counts"]["candidate_field_links"]=len(mapped)
manifest["hashes"]={p.name:sha(p) for p in sorted(OUT.glob("*.jsonl"))}
manifest["source_manifest_hash"]=sha(OUT/"source_manifest.json")
manifest["blocking"]=["independent QA and executable schema","self-authored single-KC diagnostic catalog and checker testing","minimum-scope event routing constraints; remaining 1-1/1-2 types explicitly excluded"]
manifest["previous_version"]="jh1-integer-add-candidate-v0.1"
manifest["graph_version"]="jh1-integer-add-candidate-v0.2"
manifest["validation_report_ref"]="minimum_target_coverage.json"
manifest["created_at"]=now
writej("graph_version_manifest.json",manifest)
print(json.dumps(readj("minimum_target_coverage.json"),ensure_ascii=False))