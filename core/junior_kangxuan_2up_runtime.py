"""Explicit Kangxuan 2-up runtime bindings; approved source+bundle only.

Keep this list scoped to candidate modules implemented and tested. Reuse the
existing junior reviewed capability verification; no inferred Skill IDs, no
fallback to first-volume domains, and no unapproved generator exposure.
"""
from importlib import import_module
from flask import g, has_request_context

_MODULES=("core.junior_kangxuan_2up_11_candidate","core.junior_kangxuan_2up_12_candidate","core.junior_kangxuan_2up_13_candidate","core.junior_kangxuan_2up_21_candidate","core.junior_kangxuan_2up_22_candidate","core.junior_kangxuan_2up_23_candidate","core.junior_kangxuan_2up_31_candidate","core.junior_kangxuan_2up_32_candidate","core.junior_kangxuan_2up_41_candidate","core.junior_kangxuan_2up_42_candidate","core.junior_kangxuan_2up_43_candidate","core.junior_kangxuan_2up_51_candidate")


def domains():
    return tuple(import_module(name) for name in _MODULES)


def domain_for_skill(skill):
    return next((d for d in domains() if skill in d.SKILLS),None)


def _fresh_catalog(domain):
    from core.junior_kangxuan_11_runtime import _approved_runtime, _extend_approved_catalog
    from models import TextbookExample
    if not _approved_runtime(domain.DOMAIN_KEY,domain.OPERATIONS,domain.SKILLS):return {}
    curriculum,volume,chapter,section=domain.SCOPE
    legacy=domain.resolve_catalog(TextbookExample.query.filter_by(source_curriculum=curriculum,source_volume=volume,source_chapter=chapter,source_section=section).all())
    return _extend_approved_catalog(legacy,domain.DOMAIN_KEY,domain.OPERATIONS,domain.SKILLS)


def catalog(section):
    if not has_request_context():return {}
    domain=next((d for d in domains() if d.SCOPE[3]==section),None)
    if domain is None:return {}
    cache=getattr(g,"junior_2up_stage_catalog",None)
    if cache is None:cache={};g.junior_2up_stage_catalog=cache
    if section not in cache:cache[section]=_fresh_catalog(domain)
    return cache[section]


def card_catalog(skill):
    domain=domain_for_skill(skill)
    return catalog(domain.SCOPE[3]) if domain else {}


def worksheet_scope(volume,chapter,section=None):
    for domain in domains():
        _,book,unit,label=domain.SCOPE
        if book!=volume or unit!=chapter or (section and section!=label):continue
        slots=sorted((row for row in catalog(label).values() if row["worksheet_order"] is not None),key=lambda r:r["worksheet_order"])
        if slots:return label,slots
    return None,[]
