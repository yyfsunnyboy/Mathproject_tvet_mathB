"""Default student grading must not depend on unapproved Math3A revision checkers."""
import json
import sys
from pathlib import Path

import pytest

from core import math3a_external_qa_runtime_adapter as adapter

ROOT = Path(__file__).resolve().parents[1]
REVISION_ROOT = ROOT / "reports" / "math3a_external_qa_candidate_revisions"


@pytest.fixture(autouse=True)
def _clear_candidate_switch(monkeypatch):
    monkeypatch.delenv(adapter.CANDIDATE_GRADING_ENV, raising=False)
    adapter._CANDIDATE_CHECKERS.clear()
    yield
    adapter._CANDIDATE_CHECKERS.clear()


def _watch_candidate_reads(monkeypatch):
    opened = []
    original = Path.read_text
    original_bytes = Path.read_bytes

    def read_text(path, *args, **kwargs):
        if "math3a_external_qa_candidate_revisions" in str(path):
            opened.append(str(path))
        return original(path, *args, **kwargs)

    def read_bytes(path, *args, **kwargs):
        if "math3a_external_qa_candidate_revisions" in str(path):
            opened.append(str(path))
        return original_bytes(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", read_text)
    monkeypatch.setattr(Path, "read_bytes", read_bytes)
    return opened


@pytest.mark.parametrize("unit", ["u05", "u10"])
def test_default_grading_keeps_released_result_without_reading_pending_revision(monkeypatch, unit):
    opened = _watch_candidate_reads(monkeypatch)
    released = {"correct": False, "per_part_results": [], "result": "還不對，可以再試一次。"}
    question = {"problem_type_id": f"m3a_{unit}_worksheet_01_task", "correct_answer": "2^{3x}"}
    assert adapter.adapt_grade(unit, question, "2^{3x}", released) is released
    assert opened == []
    assert not any(name.startswith("_math3a_external_qa_candidate_") and name.endswith(f"{unit}_checkers")
                   and sys.modules.get(name) is not None and unit in adapter._CANDIDATE_CHECKERS
                   for name in list(sys.modules))


@pytest.mark.parametrize("value", ["", "1", "true", "enabled", "ISOLATED-TEST"])
def test_only_the_explicit_isolated_test_value_enables_candidate_grading(monkeypatch, value):
    monkeypatch.setenv(adapter.CANDIDATE_GRADING_ENV, value)
    released = {"correct": False, "result": "還不對，可以再試一次。"}
    assert adapter.candidate_grading_enabled() is False
    assert adapter.adapt_grade("u05", {"correct_answer": "2^{3x}"}, "2^{3x}", released) is released


@pytest.mark.parametrize("unit", ["u05", "u10"])
def test_disabled_loader_refuses_pending_candidate(unit):
    with pytest.raises(RuntimeError, match="disabled"):
        adapter._candidate_checker(unit)


def test_rejected_source_stays_rejected_when_isolated_candidate_is_enabled(monkeypatch):
    monkeypatch.setenv(adapter.CANDIDATE_GRADING_ENV, adapter.ISOLATED_TEST_VALUE)
    opened = _watch_candidate_reads(monkeypatch)
    assert adapter.adapt_grade("u05", {"correct_answer": "2^{3x}"}, "2^{3x}", None) is None
    assert opened == []


@pytest.mark.parametrize(("enabled", "expected"), [(False, False), (True, True)])
def test_u05_equivalent_answer_uses_candidate_only_when_explicitly_enabled(monkeypatch, enabled, expected):
    from core.domain.promoted.math3a_u05_exponential_functions.candidates import source_contracts as u05

    if enabled:
        monkeypatch.setenv(adapter.CANDIDATE_GRADING_ENV, adapter.ISOLATED_TEST_VALUE)
    question = u05.build("pr3", 4)
    released = {"correct": False, "per_part_results": [], "result": "還不對，可以再試一次。"}
    assert adapter.adapt_grade("u05", question, {"f": "2^{3x}"}, released)["correct"] is expected
    wrong = adapter.adapt_grade("u05", question, {"f": "2^{2x}"}, released)
    assert wrong["correct"] is False


@pytest.mark.parametrize(("enabled", "expected"), [(False, False), (True, True)])
def test_u10_shorthand_exclusion_uses_candidate_only_when_explicitly_enabled(monkeypatch, enabled, expected):
    from core.domain.promoted.math3a_u10_linear_systems.candidates import source_contracts as u10

    if enabled:
        monkeypatch.setenv(adapter.CANDIDATE_GRADING_ENV, adapter.ISOLATED_TEST_VALUE)
    question = u10.build("ex8", 0)
    released = {"correct": False, "per_part_results": [], "result": "還不對，可以再試一次。"}
    shorthand = {"range": "k≠-1,2", "x": "4/(k+1)", "y": "1/(k+1)"}
    assert adapter.adapt_grade("u10", question, shorthand, released)["correct"] is expected
    missing = {"range": "k≠-1", "x": "4/(k+1)", "y": "1/(k+1)"}
    assert adapter.adapt_grade("u10", question, missing, released)["correct"] is False


@pytest.mark.parametrize("unit", ["u05", "u10"])
def test_revision_bundles_record_human_approval(unit):
    package = adapter._CANDIDATE_PACKAGES[unit]
    bundle = json.loads((REVISION_ROOT / package / "revision_0002" / "promotion_bundle.json").read_text(encoding="utf-8"))
    assert bundle["proposal_revision"] == 2
    assert bundle["review"]["status"] == "human_approved"
    assert bundle["review"]["approved_by"] == "admin"
    assert bundle["review"]["approved_revision"] == 2
    catalog = json.loads((ROOT / "configs/gencode_promoted_capabilities.json").read_text(encoding="utf-8"))
    entry = next(item for item in catalog["domains"].values() if item.get("package_name") == package)
    assert entry["proposal_revision"] == 2
    assert entry["approved_by"] == "admin"
    for relative, digest in bundle["files"].items():
        promoted = ROOT / "core/domain/promoted" / package / relative
        import hashlib
        assert hashlib.sha256(promoted.read_bytes()).hexdigest() == digest, (package, relative)
