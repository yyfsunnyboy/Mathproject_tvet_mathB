"""Release structures are scoped to the reviewed Math3A Unit 03 source IDs."""
import ast
from importlib import import_module
import json
from pathlib import Path

from core.gencode.checker_registry import CHECKER_CAPABILITIES
from scripts.build_math3a_u03_release_bundle import CHECKER, ROOT, compile_sources, write_wrappers


def test_u03_manifest_and_facades_match_verified_scope(tmp_path):
    assert write_wrappers(tmp_path) == 43
    by_skill, ops, cases, bindings = compile_sources()
    checker = CHECKER_CAPABILITIES[CHECKER]
    assert checker["runtime_available"]
    assert len(ops) == 35
    assert sum(map(len, cases.values())) == 86
    seen = set()
    for skill, entries in by_skill.items():
        facade = import_module(f"skills.{skill}")
        house = ROOT / "agent_skills_v3" / skill
        manifest = json.loads((house / "component_manifest.json").read_text(encoding="utf8"))
        assert manifest["skill_id"] == skill and manifest["component_count"] == len(entries)
        slots = {x["component_id"]: x for x in manifest["components"]}
        assert set(slots) == set(facade.GENERATOR_KEYS) == {e["component_id"] for e in entries}
        assert {x["domain_operation"] for x in slots.values()} == set(bindings[skill]["allowed_operations"])
        assert facade.check("1", "1", {"component_id": "src_0"}) is False
        for entry in entries:
            cid = entry["component_id"]
            src = entry["textbook_example_id"]
            assert src not in seen and src == slots[cid]["textbook_example_id"]
            seen.add(src)
            gen = house / slots[cid]["generate_py"]
            assert ast.parse(gen.read_text(encoding="utf8"))
            assert gen.read_text(encoding="utf8") == (tmp_path / gen.relative_to(ROOT)).read_text(encoding="utf8")
    assert len(seen) == 43
