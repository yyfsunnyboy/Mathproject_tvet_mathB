from pathlib import Path
import hashlib, json, subprocess, sys
from datetime import datetime, timezone
from itertools import product
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
VERSION="jh1-integer-add-candidate-v0.1"
now=datetime.now(timezone.utc).isoformat()
def jsonfile(name,data):
    (OUT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
def jsonl(name,rows):
    (OUT/name).write_text("".join(json.dumps(x,ensure_ascii=False,sort_keys=True)+"\n" for x in rows),encoding="utf8")
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
store=ROOT/"configs/gencode_promoted_capabilities.json"
raw=json.loads(store.read_text(encoding="utf8"))["domains"]
prefix="junior_high.kangxuan_"
domains=[prefix+s for s in ("11_numbers","12_integer_add_subtract","13_signed_four_operations","14_power_and_scientific_notation")]
inventory=[]
for i,d in enumerate(domains,1):
    e=raw[d]; ops=set(e["operations"]); owners={}
    for skill,b in e["skill_bindings"].items():
        for op in b["allowed_operations"]:
            assert op not in owners and op in ops
            owners[op]=skill
    assert set(owners)==ops
    inventory.append(dict(section=f"1-{i}",domain_key=d,skill_count=len(e["skill_bindings"]),operation_count=len(ops),workbook_count=sum(o.startswith("junior_kx_wb_") for o in ops),operations=[dict(operation_id=o,skill_id=owners[o],source_kind="workbook" if o.startswith("junior_kx_wb_") else "textbook",checker_keys=e["operations"][o]["checker_keys"]) for o in sorted(ops)]))
jsonfile("scope_inventory.json",dict(repository_commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),registry_sha256=sha(store),scope="國一上第一章; first closed loop 1-1/1-2 異號整數加法",sections=inventory,counts=dict(skill_cards=sum(s["skill_count"] for s in inventory),registered_operations=sum(s["operation_count"] for s in inventory),workbook_operations=sum(s["workbook_count"] for s in inventory)),note="registered operations ≠ mastery denominator; no student records or source texts"))
handbook="https://stv.naer.edu.tw/data/course_outline/%E6%95%B8%E5%AD%B8%E9%A0%98%E5%9F%9F%E8%AA%B2%E7%A8%8B%E6%89%8B%E5%86%8A%EF%BC%88113%E5%B9%B43%E6%9C%88%E6%9B%B4%E6%96%B0%E7%89%88%EF%BC%89_0326.pdf"
refs=[
  dict(source_id="naer-math-handbook-11303",publisher="國家教育研究院",uri=handbook,document_version="113年3月修訂",publication_date="2024-03",retrieved_at=now,sha256=None,rights_status="reference_only",allowed_use="官方課綱編碼、概念核對與自主數學定義",rights_evidence="未取得全文重製或商用授權；不複製原文及圖表",locator="PDF 407–410頁 N-7-3/4/5；414頁 N-7-8",verification="official indexed page excerpts verified; PDF byte hash pending"),
  dict(source_id="naer-curriculum-index",publisher="國家教育研究院",uri="https://www.naer.edu.tw/PageSyllabus?fid=52",document_version="十二年國教",publication_date=None,retrieved_at=now,sha256=None,rights_status="reference_only",allowed_use="正式課綱入口及版本追溯",rights_evidence="僅引用連結；不轉載",locator="正式發布課綱索引",verification="index verified; formal math PDF version/hash pending"),
  dict(source_id="k12ea-basic-content",publisher="教育部國民及學前教育署",uri="https://exam.k12ea.gov.tw/tbt_html/index.php?mod=EbookNoSignIn%2Febooklist_public",document_version=None,publication_date=None,retrieved_at=now,sha256=None,rights_status="reference_only",allowed_use="比對能力指標名稱，未取得全文授權",rights_evidence="只引用入口，不匯入教材或圖譜",locator="七年級數學",verification="index verified; specific indicator contents pending"),
  dict(source_id="mathb-original-math",publisher="MathB",uri="internal:independent-math-derivation",document_version=VERSION,publication_date="2026-12-29",retrieved_at=now,sha256=None,rights_status="allowed",allowed_use="自主數學定義與原創診斷例",rights_evidence="自撰公知數學概念及程式造例，未使用出版原題",locator="kc_nodes.jsonl / edge_candidates.jsonl"),
]
jsonfile("source_manifest.json",refs)
standards=[]
for code,topic in [("N-7-3","帶正負的數與運算"),("N-7-4","運算性質"),("N-7-5","數線、次序、距離"),("n-IV-2","帶符號數的理解、表示及應用")]:
    standards.append(dict(standard_id="tw108-"+code,official_code=code,standard_kind="performance" if code.startswith("n-") else "content",grade_or_stage="IV" if code.startswith("n-") else 7,curriculum="TW108",topic=topic,source_ref="naer-math-handbook-11303",version="11303",coverage_scope="partial: signed integers only"))
jsonl("curriculum_standards.jsonl",standards)
specs=[
 ("sign","正負與零","區分正、負與零","對獨立給定的整數分類","N-7-3"),
 ("opposite","相反數","找出與給定整數相加為零的數","給定整數求相反數","N-7-3"),
 ("magnitude","非負量值","求一數離零的距離","給定整數求絕對值","N-7-5"),
 ("magnitude-compare","量值比較","比較兩個已給出的非負量值","僅比較兩個非負整數","N-7-5"),
 ("natural-sub","非負整數差","由較大非負整數減去較小者","獨立計算 a-b，a≥b≥0","N-7-3"),
 ("line-locate","數線定位","由刻度辨讀整數座標","辨讀含負數之整數座標","N-7-5"),
 ("line-direction","數線移動方向","辨認正步數向右、負步數向左","給定有向步數選方向","N-7-5"),
 ("line-move","有向步移","依指定出發點及方向移動指定步數","求整數數線上的終點","N-7-5"),
 ("cancel-pair","正負抵銷","一正單位與一負單位配成零的理解","判斷若干正負配對的淨量","N-7-3"),
 ("unlike-add","異號整數相加","求一正一負整數的和，含和為零","獨立作答異號兩整數和，不限制策略","N-7-3"),
 ("same-add","同號整數相加","求同為正或同為負的兩整數和","獨立計算同號加法","N-7-3"),
 ("subtract","帶符號整數相減","使 a-b 與 a+(-b) 結果一致","求兩個帶符號整數的差","N-7-3"),
 ("mixed-add-sub","整數加減混合","依括號及加減次序求值","求至少三項加減算式","N-7-3"),
 ("distance","數線兩點距離","求數線上兩點的非負距離","獨立計算兩座標的距離","N-7-5"),
]
nodes=[]; maps=[]
def kid(s):return "mathb.kc.integer."+s
for short,label,definition,observable,code in specs:
    nodes.append(dict(kc_id=kid(short),name=label,definition=definition,observable_behavior=observable,aliases=[],curriculum_scope="TW108 七年級整數部分",source_refs=["naer-math-handbook-11303","mathb-original-math"],rights_status="allowed",version=VERSION,status="candidate"))
    for c in (code,"n-IV-2"):
        maps.append(dict(standard_id="tw108-"+c,kc_id=kid(short),coverage_scope="partial",mapping_reason="自主可觀察能力對應官方整數範圍，不代表整條課綱已覆蓋",evidence_refs=["naer-math-handbook-11303","mathb-original-math"],version=VERSION))
jsonl("kc_nodes.jsonl",nodes)
jsonl("standard_kc_map.jsonl",maps)
edges=[]
def edge(a,b,kind,strategy,reason,proof,counter):
    edges.append(dict(edge_id=f"{a}--{b}--{strategy}",from_kc_id=kid(a),to_kc_id=kid(b),relation_type=kind,strategy_scope="all" if strategy=="all" else [strategy],direction_reason=reason,math_evidence=proof,source_refs=["mathb-original-math","naer-math-handbook-11303"],counterexample=counter,rights_status="allowed",validation_status="candidate",graph_version=VERSION,empirical_status="unknown",routing_enabled=False))
edge("magnitude","unlike-add","hard_prerequisite","sign-magnitude","此算法先取兩個非負量值","a+(-b) 可由 a,b 的量值計算","用正負配對抵銷，不必顯式取絕對值")
edge("magnitude-compare","unlike-add","hard_prerequisite","sign-magnitude","此算法依量值比較選結果符號","a>b 得正，a<b 得負，相等得零","一步一步沿數線移動，不需比較兩個絕對值")
edge("natural-sub","unlike-add","hard_prerequisite","sign-magnitude","此算法由較大量值扣掉較小量值","結果量值為 max(a,b)-min(a,b)","可配對抵銷或有向步移，不用寫減法")
edge("line-locate","unlike-add","hard_prerequisite","number-line","從第一加數位置開始","-m+n 是從 -m 向右 n 個單位","純符號算法不需數線定位")
edge("line-direction","unlike-add","hard_prerequisite","number-line","決定第二加數所指方向","加正數往右；加負數往左","正負籌碼抵銷不靠左右方向")
edge("line-move","unlike-add","hard_prerequisite","number-line","起點加有向步數得終點","以逐步平移計算有向步數","純符號算法不需移動")
edge("cancel-pair","unlike-add","hard_prerequisite","zero-pair","消去一正一負單位不改總和","(1)+(-1)=0；剩餘單位決定總和","數線算法無需實際配對")
edge("sign","unlike-add","soft_prerequisite","all","正負理解有助於選策略","負數與正數表徵方向或相反量","學生可能使用熟記算法成功；不能由錯答推論符號概念不足")
edge("opposite","unlike-add","soft_prerequisite","zero-pair","相反數引入成對總量為零","a+(-a)=0","能操作單位配對者不一定能命名相反數")
edge("unlike-add","subtract","soft_prerequisite","rewrite-subtraction","相減可改為相反數的相加","a-b=a+(-b)","數線左移也能求差")
edge("subtract","mixed-add-sub","soft_prerequisite","sequential","混合式可分步求差","a-b+c 可逐次計算","部分算式能先抵銷，不必獨立求差")
jsonl("edge_candidates.jsonl",edges)
# Start target mapping from the exact registered operations, not guessed skill-wide labels.
# 5/6 request number-line work, but only final numeric result is graded; strategy evidence not observed.
target=[]
sys.path.insert(0,str(ROOT))
from core.domain.promoted.junior_kangxuan_12_integer_add_subtract import domain as d12
for order in (5,6,7,8):
    op=f"junior_kx_12_src{order:02}"
    section=inventory[1]; assert op in {x["operation_id"] for x in section["operations"]}
    q=d12.generate(order,42)
    fields=[part["key"] for part in q["answer_contract"]["parts"]]
    for seed in range(80):
        generated=d12.generate(order,seed)
        assert generated["component_id"]==d12.anchor(order)
        assert [part["key"] for part in generated["answer_contract"]["parts"]]==fields
        assert all(part["checker"]=="rational_checker" for part in generated["answer_contract"]["parts"])
    for field in fields:
        target.append(dict(problem_type_id=op,mastery_type_id=d12.mastery_for(order),component_id=d12.anchor(order),answer_field=field,primary_kc_ids=[kid("unlike-add")],other_kc_ids=[],strategy_id="unspecified",applicability_condition="op 5/6 requests number-line work but grades outcome; op 7/8 final arithmetic results do not identify strategy; correlated fields require explicit event deduplication",solution_evidence_ref="core/domain/promoted/junior_kangxuan_12_integer_add_subtract/domain.py#generate",test_seed_refs=["seeds 0-79: component/field/checker shape verified"],contract_version=VERSION,status="candidate",routing_enabled=False))
jsonl("item_kc_map.jsonl",target)
# Independent arithmetic identities, not empirical prerequisite proof.
counts=dict(sign_magnitude=0,number_line=0,zero_pair=0)
for a,b in product(range(-20,21),repeat=2):
    if a*b>=0:continue
    expected=a+b
    x,y=abs(a),abs(b)
    sign=(1 if a>0 else -1) if x>y else ((1 if b>0 else -1) if y>x else 0)
    assert sign*abs(x-y)==expected
    counts["sign_magnitude"]+=1
    p=a
    for _ in range(abs(b)):p+=1 if b>0 else -1
    assert p==expected; counts["number_line"]+=1
    positive=max(a,0)+max(b,0); negative=max(-a,0)+max(-b,0)
    while positive and negative:positive-=1;negative-=1
    assert positive-negative==expected;counts["zero_pair"]+=1
assert all(e["validation_status"]=="candidate" and not e["routing_enabled"] for e in edges)
assert all(e["from_kc_id"] in {n["kc_id"] for n in nodes} and e["to_kc_id"] in {n["kc_id"] for n in nodes} for e in edges)
jsonfile("candidate_math_checks.json",dict(strategy_identity_checks=counts,total=sum(counts.values()),limits="Arithmetic identity tests only, not independent reviewer or proof of student prerequisite; S5 not passed. All edges disabled." ))
jsonfile("graph_version_manifest.json",dict(graph_version=VERSION,schema_version="draft-0.2",source_snapshot_hash=sha(store),counts=dict(nodes=len(nodes),edges=len(edges),candidate_field_links=len(target)),hashes={p.name:sha(p) for p in OUT.glob("*.jsonl")},created_at=now,previous_version=None,status="candidate",routing_enabled=False,validation_report_ref="candidate_math_checks.json",blocking=["formal source PDF hash/rights and supporting indicator verification","field-level Q-matrix all in-scope mastery types, including workbook","independent QA and executable schema","single-KC diagnostic item catalog and simulation"] ))
print(json.dumps({"inventory":[(s["section"],s["skill_count"],s["operation_count"],s["workbook_count"]) for s in inventory],"nodes":len(nodes),"edges":len(edges),"target_mappings":len(target),"arithmetic_checks":sum(counts.values())},ensure_ascii=False))