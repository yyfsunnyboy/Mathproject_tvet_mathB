"""Audited B2 student mastery identity, independent of generator implementation."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

PREFIX = "vh_數學B2_"
ROOT = Path(__file__).resolve().parents[1]
_TYPE_ID = re.compile(r"[a-z][a-z0-9_]{0,95}")
_SOURCE_ID = re.compile(r"src_([1-9][0-9]*)")


@lru_cache(maxsize=8)
def load_b2_mastery_overrides(project_root: Path = ROOT) -> dict[str, str]:
    """Keyed by globally unique B2 textbook component ID, never by arbitrary payload text."""
    mapping: dict[str, str] = {}
    for name in ("b2_mastery_ch12.json", "b2_mastery_ch34.json"):
        path = project_root / "core" / "data" / name
        if not path.exists():
            continue  # Static inventory can inspect historical/staging trees without these files.
        records = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(records, dict):
            raise ValueError(f"Invalid B2 mastery map: {name}")
        for eid, type_id in records.items():
            cid = f"src_{eid}"
            if cid in mapping or not _SOURCE_ID.fullmatch(cid) or not isinstance(type_id, str) or not _TYPE_ID.fullmatch(type_id):
                raise ValueError(f"Invalid or duplicate B2 mastery mapping for {cid}: {name}")
            mapping[cid] = type_id
    return mapping


def resolve_b2_mastery_type(
    skill_id: str, component_id: str, generator_type: str, *, project_root: Path = ROOT,
) -> str:
    if skill_id.startswith(PREFIX):
        return load_b2_mastery_overrides(project_root).get(component_id, generator_type)
    return generator_type


def apply_b2_mastery_specs(skill_id: str, specs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not skill_id.startswith(PREFIX):
        return specs
    result = []
    for row in specs:
        if not isinstance(row, dict):
            result.append(row)
            continue
        cid = str(row.get("component_id") or row.get("generator_key") or "").strip()
        original = str(row.get("problem_type_id") or "").strip()
        current = resolve_b2_mastery_type(skill_id, cid, original)
        result.append({**row, "problem_type_id": current} if current != original else row)
    return result


def apply_b2_mastery_payload(skill_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Adjust the public practice ID, leaving mathematical operation/checker untouched."""
    if not skill_id.startswith(PREFIX):
        return payload
    metadata = payload.get("metadata")
    metadata = metadata if isinstance(metadata, dict) else {}
    cid = str(payload.get("component_id") or metadata.get("component_id") or "").strip()
    original = str(payload.get("problem_type_id") or metadata.get("problem_type_id") or "").strip()
    current = resolve_b2_mastery_type(skill_id, cid, original)
    if current == original:
        return payload
    return {
        **payload,
        "problem_type_id": current,
        "metadata": {**metadata, "problem_type_id": current},
    }
