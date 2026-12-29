"""Apply Claude Sonnet content review. All edges stay disabled until re-review."""
from pathlib import Path
import json
OUT=Path(__file__).resolve().parent
def rd(n):return [json.loads(l) for l in (OUT/n).read_text(encoding="utf8").splitlines() if l]
def wr(n,rows):(OUT/n).write_text("".join(json.dumps(x,ensure_ascii=False,sort_keys=True)+"\n" for x in rows),encoding="utf8")
p="mathb.kc.integer."
def k(s):return p+s
nodes=rd("kc_nodes.jsonl");edges=rd("edge_candidates.jsonl");maps=rd("standard_kc_map.jsonl")
new=[
 ("result-sign","依量值關係選結果符號","已知一正一負及兩量值關係時，選負、正或零","給定哪個量值較大或等量，選結果符號","N-7-3"),
 ("line-place","在數線標定給定整數","根據刻度和已知整數找到對應點","給整數，從数線上候選點選位置","N-7-5"),
 ("cancel-count","配對後剩餘枚數","已知起始數量及被取消對數後，計算剩餘個數","給定已配成的零對及較多側，回答剩餘枚數","N-7-3"),
 ("cancel-sign","辨認未配對單位符號","已知剩餘單位種類，將其轉成正、負或零結果","已配對完畢，根據剩餘正負籌碼選結果符號","N-7-3"),
]
def add_edge(a,b,rel,strat,reason,proof,counter):
    e=dict(edge_id=f"{a}--{b}--{strat}",from_kc_id=k(a),to_kc_id=k(b),relation_type=rel,strategy_scope=[strat] if strat!="all" else "all",direction_reason=reason,math_evidence=proof,source_refs=["mathb-original-math","moe-math-1070066476B"],counterexample=counter,rights_status="allowed",validation_status="candidate",graph_version="jh1-integer-add-candidate-v0.3",empirical_status="unknown",routing_enabled=False)
    if not any(x["edge_id"]==e["edge_id"] for x in edges):edges.append(e)
for sid,label,definition,observable,code in new:
    if not any(x["kc_id"]==k(sid) for x in nodes):
        nodes.append(dict(kc_id=k(sid),name=label,definition=definition,observable_behavior=observable,aliases=[],curriculum_scope="TW108 七年級整數部分",source_refs=["mathb-original-math","moe-math-1070066476B"],rights_status="allowed",version="jh1-integer-add-candidate-v0.3",status="candidate"))
        for c in (code,"n-IV-2"):
            maps.append(dict(standard_id="tw108-"+c,kc_id=k(sid),coverage_scope="partial",mapping_reason="自主可觀察技能；策略限定，尚未實證",evidence_refs=["moe-math-1070066476B","mathb-original-math"],version="jh1-integer-add-candidate-v0.3"))
# Read-location and placement are not interchangeable; preserve the old record as a
# correction in independent_review_summary rather than silent hard-edge reuse.
edges=[e for e in edges if not (e["from_kc_id"]==k("line-locate") and e["to_kc_id"]==k("unlike-add") and e["relation_type"]=="hard_prerequisite")]
add_edge("line-locate","line-place","soft_prerequisite","number-line","讀點有助於學會放置但不能等同","知悉刻度和點的對應","能讀取近原點坐標，不一定會在較長刻度定位")
add_edge("line-place","unlike-add","hard_prerequisite","number-line","具名數線演算法要定位第一加數","起點為 a，再依 b 位移","純符號與籌碼策略不需數線")
add_edge("result-sign","unlike-add","hard_prerequisite","sign-magnitude","具名演算法需依量值關係選結果符號","量值大者的符號；等量為零","數線終點自然決定符號")
add_edge("cancel-count","unlike-add","hard_prerequisite","zero-pair","配對消去後要算剩餘個數","消去 min(p,n) 對，剩餘 |p-n| 個","數線位移不需計算配對後枚數")
add_edge("cancel-sign","unlike-add","hard_prerequisite","zero-pair","剩餘單位要轉成數值符號","剩正得正、剩負得負、無剩為零","數線終點自然決定符號")
for e in edges:
    e["graph_version"]="jh1-integer-add-candidate-v0.3"
    if e["relation_type"]=="hard_prerequisite":
        e["semantic_limit"]="necessary step within the named algorithm, not evidence of necessary prior learning; never force remediation from one target error"
    if e["from_kc_id"]==k("cancel-pair") and e["to_kc_id"]==k("unlike-add"):
        e["direction_reason"]="辨認一正一負配成零，是具名配對法的操作步驟；須另測剩餘數量及符號"
    if e["from_kc_id"] in (k("unlike-add"),k("subtract")) and e["to_kc_id"] in (k("subtract"),k("mixed-add-sub")):
        e["validation_note"]="outside minimum target; incomplete prerequisite set, pending later expansion; routing disabled"
wr("kc_nodes.jsonl",nodes);wr("edge_candidates.jsonl",edges);wr("standard_kc_map.jsonl",maps)
f=OUT/"graph_version_manifest.json";m=json.loads(f.read_text(encoding="utf8"));m["previous_version"]=m["graph_version"];m["graph_version"]="jh1-integer-add-candidate-v0.3";f.write_text(json.dumps(m,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
print(len(nodes),len(edges))