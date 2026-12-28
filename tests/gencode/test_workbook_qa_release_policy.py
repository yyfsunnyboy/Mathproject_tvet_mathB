"""Portable regression tests: no private workbook, real authorization, or production DB."""
from pathlib import Path
import copy
import pytest
from core.gencode import workbook_qa_release as gate


def test_unsigned_proposal_includes_runtime_contract_not_approval():
    bundle={"operations":{"generated":{"handler":"one"}},"review":{"status":"pending"}}
    before=gate.unsigned_bundle_sha(bundle)
    changed=copy.deepcopy(bundle);changed["review"]["status"]="synthetic_test"
    assert gate.unsigned_bundle_sha(changed)==before
    changed["operations"]["generated"]["handler"]="two"
    assert gate.unsigned_bundle_sha(changed)!=before


def test_hash_mismatch_and_missing_policy_fail_closed(tmp_path,monkeypatch):
    path=tmp_path/"artifact.json";path.write_text('{"test":true}',encoding="utf8")
    digest=gate.sha(path);assert gate.read_hash(path,digest)=={"test":True}
    path.write_text('{"test":false}',encoding="utf8")
    with pytest.raises(ValueError):gate.read_hash(path,digest)
    monkeypatch.setattr(gate,"WORKBOOK_POLICY",tmp_path/"DOES_NOT_EXIST.json")
    bundle={"domain_key":"junior_high.synthetic","proposal_revision":"synthetic","review":{"status":"owner_authorized_workbook_qa","approved_by":"owner_standing_release_after_independent_qa","approved_revision":"synthetic","policy_sha256":"a"*64}}
    assert gate.workbook_qa_blockers(tmp_path,bundle,{"domains":{}})
