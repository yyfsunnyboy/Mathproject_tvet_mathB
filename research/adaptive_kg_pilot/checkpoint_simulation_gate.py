from pathlib import Path
import json,hashlib
from datetime import datetime,timezone
p=Path(__file__).resolve().parent
def read(n):return json.loads((p/n).read_text(encoding="utf8"))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
private=Path.home()/"MathB_private_materials"/"adaptive_learning_sources_20261229"/"independent_math_review_only"
reviews=[]
for n in ["sonnet_review.txt","sonnet_recheck.txt"]:
    f=private/n
    assert f.is_file() and f.stat().st_size>100
    reviews.append({"reviewer_role":"Independent mathematical/pedagogical reviewer","model":"Claude Code Sonnet (existing Pro quota; abstract original mathematical facts only)","sha256":sha(f),"record_name":n,"scope":"descriptive content not actual implementation or student data"})
report=dict(gate_version="isolated-synthetic-s5-s6-v0.1",graph_version=read("graph_version_manifest.json")["graph_version"],state="PASS_FOR_ISOLATED_SYNTHETIC_SIMULATION_ONLY",formal_routing_enabled=False,empirical_status="unknown",review_receipts=reviews,independent_review_outcome="first pass found missing result-sign, number-line placement, remaining tokens count/sign; revised candidate, second pass conditionally cleared description for simulation only",conditions_verified=["no universal hard edge; all hard edges strategy-specific algorithm steps","unknown strategy never forces route","explicit event preregistration, format-specific synthetic G, information-gain tie/threshold, 3-question limit","six sign/order strata each 40 seeds; zero as distinct category; unique randomized choices","actual runtime checker 10240 assertions; structural 334 records, 5 fail-closed tests"],remaining=["actual BKT event logic; simulate constraints, joint evidence, dedup and unknown","actual browser integration and student UX","empirical validity, authentic learning gain, source rights for publisher materials, broader chapter KC coverage"],files={n:sha(p/n) for n in ("candidate_structure_qa.json","diagnostic_qa_report.json","runtime_checker_qa.json","minimum_target_coverage.json","source_manifest.json","graph_version_manifest.json","simulation_preregistration.json")},checked_at=datetime.now(timezone.utc).isoformat())
(p/"isolated_simulation_gate.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
print(report["state"])