import hashlib

from core import textbook_source_dependency as dep
from core.gencode.pipeline_orchestrator import _phase1_from_descriptive_domain_analyzer


def test_reviewed_continuation_uses_givens_and_its_own_verified_figure(monkeypatch):
    stem = r"Use example, find shaded arch area."
    example = r"Diagram " + "\u5982\u5716" + r", radius \(5\sqrt{2}\)." + "\n(1) Do not copy the question below."
    sha = lambda text: hashlib.sha256(text.encode()).hexdigest()
    monkeypatch.setattr(dep, "_MATH3A_ARCH_STEM", sha(stem))
    monkeypatch.setattr(dep, "_MATH3A_ARCH_EXAMPLE_STEM", sha(example))
    asset = {"path": "uploads/question_assets/correct-b.png", "sha256": dep._MATH3A_ARCH_FIGURE}
    notes = {"question_anchor": {"anchor_id": dep._MATH3A_ARCH_ANCHOR}, "image_assets": [asset]}
    row = {"id": 9, "source_description": "continuation", "problem_text": stem, "notes": notes}
    previous = {
        "id": 8, "source_description": "\u4f8b\u984c8", "problem_text": example,
        "notes": {"assets": [{"path": "other-panel.png"}]},
    }
    def assets(n):
        return [{"path": a["path"]} for a in n.get("image_assets", [])]
    assert dep.has_source_dependency_signal(stem, notes)
    result = dep.resolve_source_dependency(row, [previous], image_assets_for=assets)
    assert result["status"] == dep.STATUS_RESOLVED
    assert "5" in result["context_text"] and "Do not copy" not in result["context_text"]
    assert result["image_assets"] == [{"path": asset["path"]}]
    assert dep.merge_image_assets([asset], result) == [asset]
    assert dep.generation_contract(result)["self_contained_required"]
    wrong = dep.resolve_source_dependency(row, [{**previous, "problem_text": example + "changed"}],
                                          image_assets_for=assets)
    assert wrong["status"] == dep.STATUS_BLOCKED
    missing = dep.resolve_source_dependency({**row, "notes": {**notes, "image_assets": []}}, [previous],
                                            image_assets_for=assets)
    assert missing["reason"] == "example_figure_missing"


def test_math3a_radian_source_does_not_use_statistics_classifier(monkeypatch):
    from core.domain.statistics import descriptive_statistics_analyzer as analyzer
    called = []
    monkeypatch.setattr(analyzer, "analyze_textbook_row", lambda *a, **k: called.append(True))
    for skill in ("gh_DefinitionOfRadianMeasure", "gh_ArcLengthAndAreaOfASector", "gh_TrigonometricRatiosInRadians"):
        assert _phase1_from_descriptive_domain_analyzer(
            skill_id=skill,
            textbook_row={"id": 12, "source_curriculum": "general", "source_volume": "\u6578\u5b783A",
                          "source_chapter": "\u55ae\u51431 \u5f27\u5ea6\u91cf"},
            source_hash="", presentation_mode="short_answer",
        ) is None
    assert called == []
    assert _phase1_from_descriptive_domain_analyzer(
        skill_id="unregistered_test_statistics_skill", textbook_row={"id": 12},
        source_hash="", presentation_mode="short_answer",
    ) is None
    assert called == [True]
