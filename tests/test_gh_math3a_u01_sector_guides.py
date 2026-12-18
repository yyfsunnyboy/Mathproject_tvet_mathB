import json
from pathlib import Path

from agent_domains_candidate import (
    gh_math3a_u01_motion_v3 as motion,
    gh_math3a_u01_sector_figure_v3 as figure,
    gh_math3a_u01_sector_text_v3 as text,
)
from agent_domains_candidate.gh_math3a_u01_sector_guides import GUIDES, reference_steps


def test_non_mastery_sector_guides_are_linked_to_existing_baseline_and_reference():
    coverage = json.loads(Path("configs/general_high_math3a_u01_pilot_coverage.json").read_text(encoding="utf-8"))
    sector = next(v for v in coverage.values() if isinstance(v, dict) and "gh_ArcLengthAndAreaOfASector" in v)
    sector = sector["gh_ArcLengthAndAreaOfASector"]
    bridges = {row["target_source_id"]: row for row in coverage["prerequisite_bridges"]}
    for source, generator in {2101347: text, 2101353: text, 2101368: motion, 2101369: figure}.items():
        guide = GUIDES[source]
        assert any(source in ids for ids in sector[guide.stage].values())
        assert all(source in bridges[target]["related_learning_ids"] for target in guide.target_source_ids)
        added = reference_steps(source)
        q = generator.generate_candidate(source, seed=0)
        assert len(added) == 2 and q["reference_solution"][-2:] == added
        assert all(step not in str(q.get("answer")) + q["question_text"] for step in added)
        assert q["component_id"] == f"src_{source}"
    assert not reference_steps(2101378)
