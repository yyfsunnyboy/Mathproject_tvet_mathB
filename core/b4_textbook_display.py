"""Restore reviewed B4 table layout without modifying the textbook source or key."""
from __future__ import annotations

from html import escape
import re


_AGE_HEAD = ("年齡（歲）", "歸類畫記", "次數（人）")


def reviewed_b4_table_display(skill_id: str, stem: str) -> tuple[str, dict]:
    if skill_id == "vh_數學B4_FrequencyDistributionTableConstruction":
        lines = stem.splitlines()
        if len(lines) >= 9 and tuple(lines[-8:-5]) == _AGE_HEAD:
            classes = lines[-5:]
            if classes[-1] == "總計" and all(re.fullmatch(r"\d+～\d+", key) for key in classes[:-1]):
                return "\n".join(lines[:-8]), _table(_AGE_HEAD, [(key, "", "") for key in classes])
    if skill_id == "vh_數學B4_ApplicationsOfExpectation":
        lines = stem.splitlines()
        if len(lines) >= 13 and lines[-12] == "折扣" and lines[-6] == "籤的數量（支）":
            discounts, counts = lines[-11:-6], lines[-5:]
            if all(re.fullmatch(r"[1-9]折", value) for value in discounts) and all(
                re.fullmatch(r"[1-9]\d*", n) for n in counts
            ):
                return "\n".join(lines[:-12]), _table(["折扣", *discounts], [("籤的數量（支）", *counts)])
    return stem, {}


def _table(headers, rows):
    content = "".join(f"<th scope='col'>{escape(value)}</th>" for value in headers)
    body = "".join(
        "<tr>" + "".join(f"<td>{escape(value) or '&nbsp;'}</td>" for value in row) + "</tr>"
        for row in rows
    )
    return {
        "type": "table", "interaction_mode": "readonly", "headers": list(headers),
        "rows": [list(row) for row in rows], "blank_cells": [],
        "html": f"<table class='math-table-readonly'><thead><tr>{content}</tr></thead><tbody>{body}</tbody></table>",
    }
