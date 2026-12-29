"""Structural candidate gate; never promotes or enables routing."""
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
import hashlib,json
from jsonschema import Draft202012Validator
OUT=Path(__file__).resolve().parent
def readj(n):return json.loads((OUT/n).read_text(encoding="utf8"))
def readl(n):return [json.loads(x) for x in (OUT/n).read_text(encoding="utf8").splitlines() if x]
def writej(n,v):(OUT/n).write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf8")
def writel(n,v):(OUT/n).write_text("".join(json.dumps(x,ensure_ascii=False,sort_keys=True)+"\n" for x in v),encoding="utf8")
def digest(n):return hashlib.sha256((OUT/n).read_bytes()).hexdigest()
def obj(props):return dict(type="object",properties=props,required=list(props),additionalProperties=True)
S={"type":"string","minLength":1}; N={"type":["string","null"]}; ARR={"type":"array","items":S}; F={"const":False}; C={"const":"candidate"}
schemas={
 "source_manifest.json":dict(type="array",items=obj(dict(source_id=S,publisher=S,uri=S,document_version=N,publication_date=N,retrieved_at=S,sha256={"anyOf":[{"type":"null"},{"type":"string","pattern":"^[0-9a-f]{64}$"}]},rights_status={"enum":["allowed","reference_only","unknown","excluded"]},allowed_use=S,rights_evidence=S,locator=S))),
 "curriculum_standards.jsonl":obj(dict(standard_id=S,official_code=S,standard_kind=S,grade_or_stage={"type":["integer","string"]},curriculum=S,topic=S,source_ref=S,version=S)),
 "kc_nodes.jsonl":obj(dict(kc_id=S,name=S,definition=S,observable_behavior=S,aliases=ARR,curriculum_scope=S,source_refs=ARR,rights_status={"const":"allowed"},version=S,status=C)),
 "standard_kc_map.jsonl":obj(dict(standard_id=S,kc_id=S,coverage_scope=S,mapping_reason=S,evidence_refs=ARR,version=S)),
 "edge_candidates.jsonl":obj(dict(edge_id=S,from_kc_id=S,to_kc_id=S,relation_type={"enum":["hard_prerequisite","soft_prerequisite","alternative","related"]},strategy_scope={"anyOf":[{"const":"all"},{"type":"array","items":S,"minItems":1,"uniqueItems":True}]},direction_reason=S,math_evidence=S,source_refs=ARR,counterexample=S,rights_status={"const":"allowed"},validation_status=C,graph_version=S,routing_enabled=F,empirical_status={"const":"unknown"})),
 "item_kc_map.jsonl":obj(dict(problem_type_id=S,mastery_type_id=S,component_id=S,answer_field=S,primary_kc_ids={"type":"array","items":S,"minItems":1,"uniqueItems":True},other_kc_ids=ARR,strategy_id=S,applicability_condition=S,solution_evidence_ref=S,test_seed_refs=ARR,contract_version=S,status=C,routing_enabled=F)),
 "minimum_scope_disposition.jsonl":obj(dict(section={"enum":["1-1","1-2"]},problem_type_id=S,component_id=S,field=S,disposition={"enum":["candidate_target","excluded_from_minimum_target"]},reason=S,routing_enabled=F)),
 "diagnostic_catalog.jsonl":obj(dict(item_id=S,primary_kc_ids={"type":"array","items":S,"minItems":1,"maxItems":1},title=S,answer_kind={"enum":["number","choice"]},attribution_status={"const":"candidate_single_objective"},source_ref=S,routing_enabled=F)),
}
for name,schema in schemas.items():Draft202012Validator.check_schema(schema)
writej("candidate_schema.json",{"$schema":"https://json-schema.org/draft/2020-12/schema",**{"datasets":schemas,"note":"Per-file schema for candidate records. No promotion or runtime routing."}})
manifest=readj("graph_version_manifest.json"); version=manifest["graph_version"]
nodes=readl("kc_nodes.jsonl")
for x in nodes:x["version"]=version
writel("kc_nodes.jsonl",nodes)
maps=readl("standard_kc_map.jsonl")
for x in maps:x["version"]=version
writel("standard_kc_map.jsonl",maps)
edges=readl("edge_candidates.jsonl")
for x in edges:x["graph_version"]=version
writel("edge_candidates.jsonl",edges)
datasets={n:readl(n) if n.endswith(".jsonl") else readj(n) for n in schemas}
count=0
for n,d in datasets.items():
    v=Draft202012Validator(schemas[n])
    rows=d if n.endswith(".jsonl") else [d]
    for idx,x in enumerate(rows):
        err=list(v.iter_errors(x))
        assert not err,(n,idx,[e.message for e in err])
        count+=1
def unique(rows,key):
    ids=[key(x) for x in rows];assert len(set(ids))==len(ids);return set(ids)
srcs=unique(datasets["source_manifest.json"],lambda x:x["source_id"])
standards=unique(datasets["curriculum_standards.jsonl"],lambda x:x["standard_id"])
kc=unique(nodes,lambda x:x["kc_id"])
unique(maps,lambda x:(x["standard_id"],x["kc_id"]))
unique(edges,lambda x:x["edge_id"])
items=datasets["item_kc_map.jsonl"]; unique(items,lambda x:(x["problem_type_id"],x["answer_field"]))
disp=datasets["minimum_scope_disposition.jsonl"];unique(disp,lambda x:(x["problem_type_id"],x["field"]))
diag=datasets["diagnostic_catalog.jsonl"];unique(diag,lambda x:x["item_id"])
assert all(s["source_ref"] in srcs for s in datasets["curriculum_standards.jsonl"])
assert all(set(n["source_refs"])<=srcs for n in nodes)
assert all(m["standard_id"] in standards and m["kc_id"] in kc and set(m["evidence_refs"])<=srcs for m in maps)
assert all(e["from_kc_id"] in kc and e["to_kc_id"] in kc and e["from_kc_id"]!=e["to_kc_id"] and set(e["source_refs"])<=srcs for e in edges)
assert all(set(i["primary_kc_ids"]+i["other_kc_ids"])<=kc for i in items)
assert all(set(x["primary_kc_ids"])<=kc and x["source_ref"] in srcs for x in diag)
assert {(i["problem_type_id"],i["answer_field"],i["component_id"]) for i in items}=={(d["problem_type_id"],d["field"],d["component_id"]) for d in disp if d["disposition"]=="candidate_target"}
expected={x["operation_id"] for s in readj("scope_inventory.json")["sections"][:2] for x in s["operations"]}
assert {d["problem_type_id"] for d in disp}==expected
diagnosed={x["primary_kc_ids"][0] for x in diag}
hard=[x for x in edges if x["relation_type"]=="hard_prerequisite"]
assert all(x["strategy_scope"]!="all" for x in hard)
assert all(x["from_kc_id"] in diagnosed and x["to_kc_id"] in diagnosed for x in hard)
for strategy in ("sign-magnitude","number-line","zero-pair"):
    adj=defaultdict(list)
    for e in hard:
        if strategy in e["strategy_scope"]:adj[e["from_kc_id"]].append(e["to_kc_id"])
    def visit(n,seen):
        assert n not in seen,(strategy,n)
        for other in adj[n]:visit(other,seen|{n})
    for n in kc:visit(n,set())
# Verify fail-closed behavior on intentionally corrupted records.
v=Draft202012Validator(schemas["edge_candidates.jsonl"])
assert not v.is_valid(dict(edges[0],routing_enabled=True))
assert not v.is_valid(dict(edges[0],relation_type="hard_magic"))
v=Draft202012Validator(schemas["item_kc_map.jsonl"])
assert not v.is_valid(dict(items[0],component_id=None))
assert not v.is_valid(dict(items[0],primary_kc_ids=[]))
v=Draft202012Validator(schemas["diagnostic_catalog.jsonl"])
assert not v.is_valid(dict(diag[0],primary_kc_ids=list(kc)[:2]))
report=dict(structural_records_passed=count,distinct_sources=len(srcs),candidate_edges=len(edges),strategy_scoped_hard_edges=len(hard),diagnostic_item_types=len(diag),full_scope_operations=len(expected),field_dispositions=len(disp),mapped_target_fields=len(items),negative_schema_tests=5,validation="PASS structural candidate only",limitations="Independent QA and empirical attribution not passed by schema tests; no promotion.")
writej("candidate_structure_qa.json",report)
manifest["counts"].update(nodes=len(nodes),edges=len(edges),candidate_field_links=len(items),diagnostic_item_types=len(diag),field_dispositions=len(disp))
manifest["hashes"]={p.name:digest(p.name) for p in sorted(OUT.glob("*.jsonl"))}
manifest["source_manifest_hash"]=digest("source_manifest.json")
manifest["schema_hash"]=digest("candidate_schema.json")
manifest["created_at"]=datetime.now(timezone.utc).isoformat()
manifest["validation_report_ref"]="candidate_structure_qa.json"
manifest["routing_enabled"]=False
manifest["status"]="candidate"
writej("graph_version_manifest.json",manifest)
print(json.dumps(report,ensure_ascii=False))