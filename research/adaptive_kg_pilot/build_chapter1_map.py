"""Chapter 1 candidate Q-matrix: explicit operation-level semantic review.

No source prose is saved. Registry dispatch proves identity and field shape;
semantic review/empirical validation remain separate. Stable KCs from v0.3
are retained. Mixed/strategy-dependent outcomes are joint evidence only.
"""
from pathlib import Path
from collections import Counter, defaultdict
from itertools import chain
import json, hashlib, sys
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from core.gencode.registered_operation_dispatch import dispatch_registered_operation
from core.registry.promoted_capability_store import load_store

VERSION="jh1-chapter1-candidate-v0.5"
P="mathb.kc.integer."
def jl(name):return [json.loads(x) for x in (OUT/name).read_text(encoding="utf8").splitlines()]
def write(name,rows):
    (OUT/name).write_text("".join(json.dumps(x,ensure_ascii=False,sort_keys=True)+"\n" for x in rows),encoding="utf8")
nodes={r["kc_id"].removeprefix(P):r for r in jl("kc_nodes.jsonl")}
for key in ("opposite","magnitude","sign"):
    nodes[key]=dict(nodes[key],version=VERSION,extension_note="原試點整數域保留；全章可觀察有理數域，須依實際 operand stratum 分開存證，不能用整數題推論分數/小數掌握。")
# Independent mathematical descriptions; official PDF page 38 verified.
new=[
 ("signed-context","正負情境表徵","將給定有向量轉成帶符號數；量值本身已給定","N-7-3"),
 ("integer-class","整數分類","區分整數、有理非整數與零","N-7-3"),
 ("rational-order","有理數大小","比較或排列給定的有理數（含零及負數）","N-7-5"),
 ("rational-line","有理數數線讀取","依等距刻度讀取分數、小數、帶符號位置","N-7-5"),
 ("line-convention","數線三要素","辨別原點、單位長、正方向的必要性","N-7-5"),
 ("order-reason","次序關係推理","用等號、次序遞移、相等情況判定數大小","N-7-5"),
 ("magnitude-enumerate","依量值列舉有限整數","按指定離零距離／範圍列舉數線候選；非形式絕對值方程不等式","N-7-5"),
 ("magnitude-property","絕對值與相反數性質","判別非負、零、正負配對及距離性質","N-7-5"),
 ("zero-add","加減零不變","運用加或減零的單位元性質；相反抵銷另立 KC","N-7-3"),
 ("zero-special","零的性質","零非正非負、零乘積、零不可作除數、非零底數的零次方需另依課綱界定","N-7-3"),
 ("minus-meaning","辨別負號語意","區分數的符號、一元相反數運算、二元相減三種語意","N-7-3"),
 ("operation-order","四則運算順序","辨別括號、冪、乘除、加減的求值次序；結果正誤不能直接證明步驟","N-7-3"),
 ("add-property","加減運算規律","識別加減法交換／結合與去括號等價性","N-7-4"),
 ("paren-sign","加減括號與負號","辨別負號作用於和或差、去括號的等值形式","N-7-4"),
 ("distance-inverse","已知距離求可能位置","已知端點與非負距離求兩側可能坐標","N-7-5"),
 ("midpoint","數線中點","由兩端點求平均位置；含相反數對稱情形","N-7-5"),
 ("multiply","帶符號整數相乘","計算兩個或多個帶符號整數的乘積，包括零","N-7-3"),
 ("multiply-sign","乘積符號","從非零因數正負與負因數個數判斷乘積符號","N-7-3"),
 ("divide","帶符號數相除","在除數非零情況下計算帶符號數的商","N-7-3"),
 ("divide-property","除法規律與零","判別非零除數、零被除數、符號及非交換性","N-7-3"),
 ("order-mixed","四則混合求值","依括號、乘除及加減的優先順序求值","N-7-3"),
 ("distributive","分配律等價","識別與運用乘法對加減的分配律；非任意除法分配","N-7-4"),
 ("context-mixed","情境四則建模","從量、次數、計分或價格條件建構整數四則算式","N-7-3"),
 ("power-notation","乘方表示","將重複乘同底數改寫成底數與非負整數指數","N-7-6"),
 ("power-eval","非負整數指數求值","依底數、括號、外部負號及非負指數計算冪","N-7-6"),
 ("power-sign","冪的符號與奇偶","判斷括號內負底數奇偶冪與式外負號","N-7-6"),
 ("power-mixed","含冪的混合算式","先依冪次/括號求值再依四則順序","N-7-6"),
 ("ten-negative","十的負整數次方","僅以十為底，理解倒數與小數換算","N-7-8"),
 ("scientific-represent","標準科學記號","正數改寫为 1≤a<10 的 a×10^n","N-7-8"),
 ("scientific-place","科學記號與位數","從正／負指數判別整數位數或首個非零小數位置","N-7-8"),
 ("scientific-order","科學記號大小比較","正數標準科學記號先比較指數，同指數比較係數","N-7-8"),
 ("scientific-context","情境與科學記號","在已知單位換算或數量條件下求正數並表成標準科學記號；不教科學記號四則律","N-7-8"),
]
for key,name,definition,standard in new:
    nodes[key]=dict(kc_id=P+key,name=name,definition=definition,observable_behavior=definition,
                   curriculum_scope="TW108 七年級國一上第一章",aliases=[],source_refs=["moe-math-1070066476B","mathb-original-math"],
                   rights_status="allowed",version=VERSION,status="candidate",standard_code=standard)
# Exact projection. D=direct objective outcome (not strategy mastery);
# J=joint evidence only; F=field-level reviewed subset, full item not single-KC.
groups={}
def assign(mode,kcs,ops):
    ks=kcs.split()
    assert all(k in nodes for k in ks),ks
    for short in ops.split():
        assert short not in groups,short
        groups[short]=(mode,ks)
assign("F","signed-context","11_src04 11_src05 wb_1up_11_b01")
assign("F","sign integer-class","11_src06")
assign("D","integer-class","11_src24")
assign("J","rational-order sign","11_src27 wb_1up_11_b10a")
assign("J","signed-context subtract","11_src31 wb_1up_11_b02")
assign("D","sign","wb_1up_ch1_c01")
assign("D","line-locate","11_src08")
assign("D","rational-line","11_src10 11_src32 wb_1up_11_b03 wb_1up_ch1_u01")
assign("D","line-convention","11_src25")
assign("J","rational-line rational-order","wb_1up_11_b04")
assign("D","rational-order","11_src11 wb_1up_11_b05")
assign("D","order-reason","11_src12 11_src13 11_src26 11_src28")
assign("J","rational-order magnitude opposite","11_src35 wb_1up_ch1_c02 wb_1up_ch1_k01")
assign("J","rational-order order-reason","wb_1up_11_m01")
assign("F","opposite","11_src14 11_src34")
assign("D","magnitude","11_src16")
assign("D","magnitude-property","11_src17 11_src29 11_src30 11_src37 wb_1up_11_b10b wb_1up_11_b10d wb_1up_ch1_c04a")
assign("F","magnitude magnitude-compare rational-order","11_src18 11_src19")
assign("D","magnitude-enumerate","11_src20 11_src21 11_src22 11_src36 wb_1up_11_b09")
assign("J","magnitude-enumerate sign","11_src23")
assign("F","opposite magnitude","wb_1up_11_b06")
assign("J","opposite magnitude sign","wb_1up_11_b07 wb_1up_ch1_u02")
assign("J","magnitude-enumerate opposite","wb_1up_11_b08")
assign("J","opposite sign","wb_1up_11_b10c")
assign("J","magnitude-enumerate line-locate","wb_1up_11_m02")
assign("D","opposite","wb_1up_ch1_c03 wb_1up_ch1_c04b")
assign("J","magnitude-enumerate subtract","wb_1up_ch1_k02")
assign("D","same-add","12_src01 12_src02 12_src03 12_src04")
assign("D","unlike-add","12_src05 12_src06 12_src07 12_src08")
assign("J","unlike-add add-property","12_src09")
assign("F","zero-add unlike-add","12_src10")
assign("D","mixed-add-sub","12_src11 12_src12 12_src16 12_src17")
assign("J","same-add magnitude natural-sub","12_src31")
assign("D","line-move","wb_1up_12_b01")
assign("F","same-add unlike-add mixed-add-sub","wb_1up_12_b02")
assign("J","unlike-add magnitude rational-order","wb_1up_ch1_u03")
assign("D","subtract","12_src13 12_src14 12_src36 wb_1up_12_b03a")
assign("D","add-property","12_src15 12_src33")
assign("J","subtract mixed-add-sub","wb_1up_12_b03b wb_1up_ch1_c05a")
assign("J","magnitude mixed-add-sub","12_src18 12_src19 12_src20 wb_1up_ch1_k04b")
assign("D","paren-sign","12_src21 12_src22 12_src23 12_src32")
assign("J","paren-sign mixed-add-sub","12_src24 wb_1up_ch1_k04c 12_src38")
assign("F","unlike-add subtract mixed-add-sub magnitude paren-sign","12_src35 wb_1up_12_b04")
assign("J","mixed-add-sub context-mixed","wb_1up_12_m02")
assign("D","zero-add","wb_1up_ch1_c04c")
assign("D","distance","12_src25 12_src26 wb_1up_12_b05a")
assign("D","distance-inverse","12_src27 12_src28 wb_1up_12_b05b")
assign("D","midpoint","12_src29 12_src30 12_src34")
assign("F","distance midpoint","12_src37")
assign("J","midpoint rational-line","wb_1up_12_b05c")
assign("J","distance-inverse line-locate","wb_1up_12_m01a wb_1up_12_m01b")
assign("D","multiply","13_src01 13_src02 13_src03 13_src04 wb_1up_13_b01a")
assign("D","multiply-sign","13_src05 13_src22 13_src23 13_src29")
assign("J","multiply multiply-sign distributive","wb_1up_13_b02")
assign("J","multiply-sign multiply rational-order","wb_1up_13_m02a wb_1up_13_m02b wb_1up_ch1_k05")
assign("D","divide","13_src06 13_src07")
assign("D","divide-property","13_src08 13_src24 13_src25 13_src26 13_src27")
assign("J","divide multiply order-mixed","wb_1up_13_b01b")
assign("J","order-mixed multiply divide same-add unlike-add subtract","13_src09 13_src10 13_src11 13_src12 13_src28 wb_1up_13_b04 wb_1up_ch1_k04d")
assign("J","order-mixed magnitude multiply divide subtract","13_src13 13_src14 13_src31")
assign("J","distributive multiply order-mixed","13_src15 13_src16 13_src17 13_src18 wb_1up_13_b05 wb_1up_ch1_k04a")
assign("D","distributive","13_src19 wb_1up_ch1_c05b wb_1up_ch1_c05c wb_1up_ch1_u04")
assign("J","context-mixed order-mixed multiply subtract","13_src20 13_src21 13_src30 wb_1up_13_b03 wb_1up_13_b06 wb_1up_13_b07 wb_1up_13_m01 wb_1up_ch1_e01 wb_1up_ch1_l01 wb_1up_ch1_l02")
assign("J","order-mixed multiply-sign divide-property rational-order","wb_1up_ch1_u05")
assign("D","power-notation","14_src01 wb_1up_14_b01")
assign("D","power-eval","14_src02 14_src03 14_src04 14_src05 wb_1up_14_b02 wb_1up_ch1_c04d")
assign("D","power-sign","14_src06 14_src17 14_src18 wb_1up_14_b03")
assign("J","power-eval power-sign order-mixed power-mixed","14_src07 14_src08 14_src23 14_src27 wb_1up_14_b04 wb_1up_ch1_k04e")
assign("J","power-notation power-eval power-sign","14_src22")
assign("J","power-eval context-mixed","wb_1up_14_m01")
assign("D","ten-negative","14_src09 14_src19 14_src24 wb_1up_14_b05a wb_1up_14_b05b wb_1up_ch1_u06")
assign("D","scientific-represent","14_src10 14_src11 14_src25 wb_1up_14_b06 wb_1up_ch1_c06")
assign("J","scientific-represent scientific-context","14_src12 wb_1up_14_b07a wb_1up_14_b07b wb_1up_14_b08")
assign("D","scientific-place","14_src13 14_src14 14_src20 14_src21 wb_1up_14_b09 wb_1up_14_m02a wb_1up_14_m02b")
assign("D","scientific-order","14_src15 14_src16 14_src26 wb_1up_14_b10 wb_1up_ch1_k03")
# Explicit field overrides: anything not listed on an F item remains joint.
F={
 "11_src04":{"part_1":"signed-context","part_2":"signed-context"},
 "11_src05":{"part_1":"signed-context"},
 "wb_1up_11_b01":{"part_1":"signed-context","part_2":"signed-context"},
 "11_src06":{"part_1":"sign","part_2":"integer-class","part_3":"sign"},
 "11_src14":{"part_1":"opposite","part_2":"opposite"},
 "11_src34":{"part_1":"opposite","part_2":"opposite","part_3":"opposite"},
 "11_src18":{"part_1":"magnitude","part_2":"magnitude"},
 "11_src19":{"part_1":"magnitude","part_2":"magnitude"},
 "12_src10":{"part_1":"zero-add","part_2":"zero-add","part_3":"unlike-add","part_4":"unlike-add"},
 "wb_1up_12_b02":{"f1":"same-add","f2":"unlike-add","f3":"mixed-add-sub"},
 "12_src35":{"part_1":"unlike-add","part_2":"subtract","part_3":"mixed-add-sub","part_4":"mixed-add-sub"},
 "wb_1up_12_b04":{"f1":"mixed-add-sub"},
 "12_src37":{"part_1":"distance","part_2":"midpoint"},
 # The label roles were checked at seeds 0, 1, 2; nested absolute-value
 # fields remain joint even though they share the named operation.
 "wb_1up_11_b06":{"part_1":"opposite","part_2":"magnitude","part_3":"opposite","part_4":"magnitude"},
}
# Stable group-level edges use generally useful prerequisites, not causal proof.
# No cross-strategy forcing. Candidate unknown edges never set routing_enabled.
soft=[
 ("signed-context","same-add","有向量表徵可支持帶符號加法"),
 ("signed-context","unlike-add","理解符號有助選擇加法表徵"),
 ("line-convention","line-locate","刻度及正方向支持整數讀點"),
 ("line-locate","rational-line","整數刻度支持細分刻度"),
 ("sign","rational-order","正負及零理解支持比較"),
 ("sign","opposite","辨認符號輔助判別相反數"),
 ("line-locate","magnitude","以數線距離解釋絕對值的可選表徵"),
 ("sign","subtract","正負符號理解可支持整數減法讀式"),
 ("opposite","paren-sign","相反數語意有助理解括號前負號"),
 ("same-add","add-property","可用直接加法例子區分計算和規律理解"),
 ("subtract","add-property","可用直接減法例子檢驗非交換性"),
 ("multiply","power-notation","同因數重複相乘支持乘方表示"),
 ("line-locate","rational-order","數線表徵是比較的一種方法"),
 ("magnitude","magnitude-enumerate","離零距離支持有限整數列舉"),
 ("opposite","magnitude-property","相反數配對支持距離性質"),
 ("magnitude","magnitude-property","非負距離支持判定絕對值性質"),
 ("opposite","cancel-pair","相反數配對可支持抵銷理解"),
 ("same-add","mixed-add-sub","同號相加可能出現於多項算式"),
 ("unlike-add","mixed-add-sub","異號相加可能出現於多項算式"),
 ("subtract","mixed-add-sub","差的求值支持多項算式"),
 ("paren-sign","mixed-add-sub","去括號是一種等值改寫策略"),
 ("line-locate","distance","數線兩具體點位置支持距離理解"),
 ("subtract","distance","兩坐標差是求距離的一種方法"),
 ("magnitude","distance","以差的絕對值表達距離"),
 ("distance","distance-inverse","已知距離求兩側位置"),
 ("distance","midpoint","一半距離是中點的一種策略"),
 ("sign","multiply-sign","因數符號理解支持積符號"),
 ("multiply-sign","multiply","多因數符號決定算法"),
 ("multiply","divide","乘除互逆是求商的一種方法"),
 ("sign","divide","符號理解支持商符號"),
 ("divide","divide-property","例子可支援除法性質判斷"),
 ("multiply","order-mixed","乘法常見於混合式"),
 ("divide","order-mixed","除法常見於混合式"),
 ("mixed-add-sub","order-mixed","加減子式常見於四則混合"),
 ("operation-order","order-mixed","理解優先順序可支持求值，不由末答直接推定"),
 ("minus-meaning","subtract","辨識一元或二元負號支持減法讀式"),
 ("minus-meaning","paren-sign","辨識符號作用範圍支持去括號"),
 ("multiply","distributive","乘法分配的數值例"),
 ("add-property","distributive","運算等價概念支持分配律"),
 ("order-mixed","context-mixed","計算已建構算式"),
 ("multiply","power-eval","重複相乘為正整數指數"),
 ("power-notation","power-eval","正確辨認底數與指數"),
 ("multiply-sign","power-sign","負因數奇偶支持冪符號"),
 ("power-sign","power-eval","辨別底數與外部負號"),
 ("power-eval","power-mixed","子式冪次求值"),
 ("order-mixed","power-mixed","四則順序支持含冪算式"),
 ("power-notation","ten-negative","十的非負冪與倒數表徵"),
 ("ten-negative","scientific-represent","小正數科學記號"),
 ("power-eval","scientific-represent","大正數十的冪"),
 ("scientific-represent","scientific-place","標準係數與指數支持位數判斷"),
 ("scientific-represent","scientific-order","同為標準記號後比較"),
 ("rational-order","scientific-order","同指數時比較係數"),
 ("scientific-represent","scientific-context","最後表成標準記號"),
]
edges=jl("edge_candidates.jsonl")
for a,b,reason in soft:
    assert a in nodes and b in nodes and a!=b
    specific={
        ("multiply-sign","power-sign"):["negative-base"],
        ("power-notation","ten-negative"):["base-ten-reciprocal"],
        ("power-eval","scientific-represent"):["base-ten-large-number"],
        ("ten-negative","scientific-represent"):["base-ten-small-number"],
        ("subtract","distance"):["difference-magnitude"],
        ("magnitude","distance"):["difference-magnitude"],
        ("line-locate","rational-order"):["number-line"],
        ("distance","midpoint"):["half-distance"],
    }
    relation="related" if (a,b)==("add-property","distributive") else "soft_prerequisite"
    # Explicit target-content applicability is not an inference about the
    # student's preferred strategy. Both target KCs here define this domain.
    context={
        ("power-notation","ten-negative"):"target_ten_negative",
        ("multiply-sign","power-sign"):"target_negative_base_sign",
    }.get((a,b))
    edges.append(dict(edge_id=f"{a}--{b}--chapter1",from_kc_id=P+a,to_kc_id=P+b,
        relation_type=relation,strategy_scope=specific.get((a,b),"all"),content_scope=context,direction_reason=reason,
        math_evidence=reason,counterexample="題型及策略不同，不是所有學生必須經過的前置課程",
        validation_status="candidate",empirical_status="unknown",routing_enabled=False,
        graph_version=VERSION,rights_status="allowed",source_refs=["mathb-original-math","moe-math-1070066476B"]))
# Actual registry identity and field schema across seeds; no question text saved.
inventory=json.loads((OUT/"scope_inventory.json").read_text(encoding="utf8"))
store=load_store()["domains"]
actual={i["operation_id"].removeprefix("junior_kx_") for s in inventory["sections"] for i in s["operations"]}
assert len(actual)==207 and set(groups)==actual,(sorted(actual-set(groups)),sorted(set(groups)-actual))
rows=[];count=Counter(); field_count=0
for s in inventory["sections"]:
    domain=s["domain_key"]
    registered=store[domain]
    for i in s["operations"]:
        op=i["operation_id"];short=op.removeprefix("junior_kx_");mode,kcs=groups[short]
        assert op in registered["skill_bindings"][i["skill_id"]]["allowed_operations"]
        shapes=[]
        for seed in (0,42,97):
            _,q=dispatch_registered_operation(domain,op,seed=seed)
            contract=q.get("answer_contract") or {}
            parts=[p["key"] for p in contract.get("parts",[])]
            shapes.append((q.get("component_id"),q.get("problem_type_id"),contract.get("answer_type"),tuple(parts)))
        assert len({x[:3] for x in shapes})==1,(op,shapes)
        component,identity,answer_type,parts=shapes[0]
        dynamic=len({x[3] for x in shapes})>1
        if dynamic:
            assert mode=="J",(op,shapes)
            parts=tuple(sorted(set(chain.from_iterable(x[3] for x in shapes))))
        assert identity==op and isinstance(component,str) and component,(op,shapes)
        fields=list(parts) or ["$response"]
        override=F.get(short,{})
        assert set(override)<=set(fields) and all(x in kcs for x in override.values()),short
        fs=[]
        for key in fields:
            kc=override.get(key)
            if mode=="D":
                assert len(kcs)==1
                kc=kcs[0]
            fs.append(dict(field=key,kc_ids=[P+kc] if kc else [P+k for k in kcs],
                evidence_mode="direct_objective_candidate" if kc else "joint_evidence_only"))
        rows.append(dict(problem_type_id=op,component_id=component,skill_id=i["skill_id"],
                         section=s["section"],domain_key=domain,answer_type=answer_type,field_schema="dynamic_joint" if dynamic else "fixed",
                         kc_ids=[P+k for k in kcs],fields=fs,evidence_mode={"D":"direct_objective_candidate","F":"field_candidate_or_joint","J":"joint_evidence_only"}[mode],
                         source_kind=i["source_kind"],routing_enabled=False,
                         verification="registry operation and field shape, three seeds; semantic mapping candidate; independent review pending",
                         graph_version=VERSION,rights_status="unknown",rights_note="Reuse local existing bank; no claim of publisher commercial rights"))
        count[mode]+=1;field_count+=len(fields)
write("chapter1_kc_candidates.jsonl",list(nodes.values()))
write("chapter1_edge_candidates.jsonl",edges)
write("chapter1_item_map_candidates.jsonl",rows)
standards=jl("curriculum_standards.jsonl")
for code,label in [("N-7-6","指數的意義（非負整數指數）"),("N-7-8","標準科學記號與十的負次方"),("n-IV-3","指數與科學記號")]:
    standards.append(dict(standard_id="tw108-"+code,official_code=code,standard_kind="performance" if code.startswith("n-") else "content",grade_or_stage="IV" if code.startswith("n-") else 7,curriculum="TW108",topic=label,source_ref="moe-math-1070066476B",version="1070066476B",locator="PDF p38 official hash a9fd74c24933b16e256fcbcfe77ccf24e687dc5c5795b45215859d3a1439ef21",coverage_scope="chapter1 partial; not general negative powers or science-notation four operations"))
write("chapter1_curriculum_standards.jsonl",standards)
print(json.dumps(dict(operations=len(rows),fields=field_count,kc=len(nodes),candidate_edges=len(edges),dispositions=count,scope="candidate, routing disabled; independent review pending"),ensure_ascii=False))
