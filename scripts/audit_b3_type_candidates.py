"""Read-only B3 source inventory and response-mode split candidates.

Does not import Flask or open any database. The proposed IDs are review rows,
not mastery keys, official curriculum bindings, or stage assignments. Archived
chapter 1/2 labels support per-item hints only, not per-type stage counts.
"""
from __future__ import annotations

import argparse
import ast
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODES = {"short_answer": "written", "single_choice": "choice"}
SKILL_PATTERN = re.compile(r"vh_數學B3_(?:SubSection|PlainHeading)_([1-4])_\d+_\d+")


def _archived_labels(root: Path):
    for chapter in (1, 2):
        path = root / "reports" / f"b3_ch{chapter}_family_coverage.json"
        for row in json.loads(path.read_text(encoding="utf-8"))["rows"]:
            yield int(row["source_id"]), (
                row["skill_id"], row.get("source_label") or row.get("label") or "",
            )


def _stage_hint(label: str) -> str:
    if any(token in label for token in ("統測", "自我評量", "綜合練習")):
        return "評量"
    if "進階題" in label:
        return "進階"
    if "基礎題" in label or "隨堂" in label or re.match(r"^例\s*\d", label):
        return "基礎"
    return "待核對"


def inventory(root: Path = ROOT):
    records = []
    archived = dict(_archived_labels(root))
    modes_by_type = defaultdict(set)
    source_ids = set()
    for path in sorted((root / "skills").glob("vh_數學B3_*.py")):
        matched = SKILL_PATTERN.fullmatch(path.stem)
        if not matched:
            raise ValueError(f"Unexpected B3 skill filename: {path.name}")
        assignments = {
            target.id: node.value
            for node in ast.parse(path.read_text(encoding="utf-8-sig")).body
            if isinstance(node, ast.Assign)
            for target in node.targets
            if isinstance(target, ast.Name)
        }
        skill = ast.literal_eval(assignments["SKILL_ID"])
        if skill != path.stem:
            raise ValueError(f"Skill ID mismatch: {path.name}")
        for spec in ast.literal_eval(assignments["GENERATOR_SPECS"]):
            number = int(spec["textbook_example_id"])
            if number in source_ids:
                raise ValueError(f"Duplicate textbook source #{number}")
            source_ids.add(number)
            component = spec["component_id"]
            expected = root / "agent_skills_v3" / skill / "components" / component / "generate.py"
            if not expected.is_file():
                raise ValueError(f"Missing component: {expected.relative_to(root)}")
            typ = spec["problem_type_id"]
            mode = spec.get("response_mode") or spec["presentation_mode"]
            if mode not in MODES:
                raise ValueError(f"Unreviewed response mode for #{number}: {mode}")
            modes_by_type[skill, typ].add(mode)
            archived_skill, label = archived.get(number, ("", ""))
            if archived_skill and archived_skill != skill:
                raise ValueError(f"Archived Skill mismatch for #{number}: {archived_skill}, {skill}")
            records.append({
                "chapter": int(matched[1]),
                "source_id": number,
                "skill": skill,
                "component": component,
                "task_key": spec["line_type"],
                "response_mode": mode,
                "source_kind_unverified": spec["source_kind"],
                "existing_type_id": typ,
                "archived_source_label_ch1_ch2": label,
                "item_stage_hint_only": _stage_hint(label),
            })
    if missing := archived.keys() - source_ids:
        raise ValueError(f"Archived source missing from current facades: {sorted(missing)}")
    for row in records:
        typ = row["existing_type_id"]
        mixed = len(modes_by_type[row["skill"], typ]) > 1
        row["candidate_mode_split"] = f"{typ}__{MODES[row['response_mode']]}" if mixed else typ
        row["review_status"] = "RESPONSE_SPLIT_CANDIDATE" if mixed else "VERIFY_TASK_AND_SOURCE"
    return sorted(records, key=lambda row: (row["chapter"], row["source_id"]))


def summary(records):
    for ch in sorted({row["chapter"] for row in records}):
        rows = [r for r in records if r["chapter"] == ch]
        existing = {(r["skill"], r["existing_type_id"]) for r in rows}
        candidate = {(r["skill"], r["candidate_mode_split"]) for r in rows}
        yield ch, len({r["skill"] for r in rows}), len(rows), len(existing), len(candidate)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--tsv", type=Path)
    args = cli.parse_args()
    rows = inventory()
    if not rows:
        raise SystemExit("No B3 entries found")
    print("chapter\tskills\ttemplates\told_ids\tmode_split_only")
    for values in summary(rows):
        print(*values, sep="\t")
    if args.tsv:
        with args.tsv.open("w", encoding="utf-8-sig", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=list(rows[0]), delimiter="\t")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
