from pathlib import Path
import sqlite3
from unittest.mock import patch

from core.gencode.services.gencode_status_query_service import build_admin_examples_gencode_status_map
from scripts.reconcile_math2_u11_publication import (
    DOMAIN, ROOT, SKILLS, approval_is_exact, manifest_candidate, read,
)


def test_never_emit_from_unapproved_or_inexact_package(tmp_path):
    from hashlib import sha256

    path = tmp_path / "domain.py"
    path.write_bytes(b"actual")
    hashes = {"domain.py": sha256(b"actual").hexdigest()}
    reviewed = dict(domain_key=DOMAIN, proposal_revision="2", package_name="u11",
                    review={"approved_by": "fixture-reviewer"}, files=hashes)
    entry = dict(bundle_sha256="fixture-digest", proposal_revision="2",
                 approved_by="fixture-reviewer", package_name="u11",
                 package_files=hashes, skill_bindings=dict.fromkeys(SKILLS))
    preflight = dict(passed=False, bundle=reviewed, bundle_sha256="fixture-digest")
    assert not approval_is_exact(preflight, entry, tmp_path)
    preflight["passed"] = True
    assert approval_is_exact(preflight, entry, tmp_path)
    path.write_bytes(b"drift")
    assert not approval_is_exact(preflight, entry, tmp_path)
    assert not approval_is_exact(preflight, dict(entry, bundle_sha256="wrong"), tmp_path)


def test_status_map_uses_only_exact_four_manifest_replacements():
    import json
    import pytest

    manifests = {}
    rows = []
    for skill, count in SKILLS.items():
        path = ROOT / "agent_skills_v3" / skill / "component_manifest.json"
        examples = [r["textbook_example_id"] for r in read(path)["components"]]
        assert len(examples) == count
        manifests[path.resolve()] = json.dumps(manifest_candidate(path, skill, examples))
        rows.extend((i, skill) for i in examples)
        with pytest.raises(ValueError):
            manifest_candidate(path, skill, examples[:-1])

    original = Path.read_text

    def read_patch(self, *args, **kwargs):
        if self.resolve() in manifests:
            return manifests[self.resolve()]
        return original(self, *args, **kwargs)

    # Read-time manifest replacements only, no approval or tracker write.
    with sqlite3.connect(":memory:") as conn:
        with patch.object(Path, "read_text", read_patch):
            result = build_admin_examples_gencode_status_map(
                conn, [*rows, (2101248, "gh_GeneralizedAngle")], project_root=ROOT)
    assert all(result[i]["teacher_status"]["status_key"] == "published" for i, _ in rows)
    assert not result[2101248]["production_runtime_ready"]
