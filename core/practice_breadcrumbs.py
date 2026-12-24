"""Resolve student navigation from catalog entries, not from display text."""
import re

from flask import request, session, url_for

from models import SkillCurriculum, db

_LABELS = {"general": "普高", "vocational": "技高", "junior_high": "國中"}
_NUMBER = re.compile(r"^(?:單元|第)?\s*([0-9]+)(?=\s|章|節|$)")


def catalog_scope(curriculum, volume=None, chapter=None):
    if curriculum not in _LABELS or not volume:
        return (curriculum, None, None)
    rows = db.session.query(SkillCurriculum.chapter).filter_by(
        curriculum=curriculum, volume=volume,
    ).distinct().all()
    if not rows:
        return (curriculum, None, None)
    chapters = {r[0] for r in rows}
    if chapter in chapters:
        return (curriculum, volume, chapter)
    if chapter and str(chapter).isdigit():
        matches = [c for c in chapters if (m := _NUMBER.match(c or "")) and m[1] == str(chapter)]
        if len(matches) == 1:
            return (curriculum, volume, matches[0])
    return (curriculum, volume, None)


def skill_scope(skill_id, preferred=None, source=None):
    rows = db.session.query(
        SkillCurriculum.curriculum, SkillCurriculum.volume, SkillCurriculum.chapter,
    ).filter_by(skill_id=skill_id).distinct().all()
    scopes = {tuple(row) for row in rows if row[0] in _LABELS}
    for scope in (source, preferred):
        if scope in scopes:
            return scope
    if not scopes:
        return (None, None, None)
    same_system = {s for s in scopes if s[0] == session.get("current_curriculum")}
    scopes = same_system or scopes
    prefix = []
    for i in range(3):
        values = {s[i] for s in scopes}
        if len(values) != 1:
            break
        prefix.append(values.pop())
    return tuple((prefix + [None] * 3)[:3])


def practice_breadcrumbs(scope, label, current_url):
    curriculum, volume, chapter = scope
    if curriculum not in _LABELS:
        return [{"label": "課程首頁", "url": url_for("dashboard")},
                {"label": label, "url": current_url}]
    params = {"view": "curriculum", "curriculum": curriculum}
    crumbs = [{"label": _LABELS[curriculum], "url": url_for("dashboard", **params)}]
    if volume:
        params["volume"] = volume
        crumbs.append({"label": volume, "url": url_for("dashboard", **params)})
    if volume and chapter:
        params["chapter"] = chapter
        crumbs.append({"label": chapter, "url": url_for("dashboard", **params)})
    return [*crumbs, {"label": label, "url": current_url}]


def skill_breadcrumbs(skill_id, label, source_row=None):
    requested = tuple(request.args.get("nav_" + key) for key in ("curriculum", "volume", "chapter"))
    source = ((source_row.source_curriculum, source_row.source_volume, source_row.source_chapter)
              if source_row is not None else None)
    scope = skill_scope(skill_id, requested, source)
    params = {f"nav_{key}": value for key, value in zip(("curriculum", "volume", "chapter"), scope) if value}
    for key in ("review_stage", "chapter_review", "textbook_example_id", "classroom", "component_id"):
        if request.args.get(key):
            params[key] = request.args[key]
    return practice_breadcrumbs(scope, label, url_for("practice.practice", skill_id=skill_id, **params))


def chapter_breadcrumbs(curriculum, volume, chapter, pos=None, *, section=None):
    return practice_breadcrumbs(
        catalog_scope(curriculum, volume, chapter), "本節自我評量" if section else "本章自我評量",
        url_for("practice.chapter_self_practice", volume=volume, chapter=chapter, item=pos, section=section),
    )
