
import json
from hashlib import sha256
from pathlib import Path

from flask import current_app, has_app_context

from .candidates.gh_math3a_u02_review_dispatch import planned_type
from .candidates.math3a_u02_trig_graphs import checkers, source_contracts

PINS = json.loads(Path(__file__).with_name('verified_source_pins.json').read_text(encoding='utf-8'))


def _resolve_source(sid):
    from models import TextbookExample, db
    if not has_app_context():
        raise ValueError('Math3A U02 source resolution requires an app context')
    if str(sid) not in PINS['sources']:
        raise ValueError('Math3A U02 unknown source')
    row = db.session.get(TextbookExample, sid)
    if row is None or (row.source_curriculum, row.source_volume, row.source_chapter) != (
            PINS['curriculum'], PINS['volume'], PINS['chapter']):
        raise ValueError('Math3A U02 source outside reviewed book and unit')
    return row


def _figure_loader(row):
    from core.question_image_assets import (
        extract_raw_image_assets_from_notes, normalize_question_asset_relpath, parse_notes_dict,
        production_question_asset_relpath,
    )
    from core.textbook_pdf_visual_acceptance import student_asset_is_accepted

    assets = [asset for asset in extract_raw_image_assets_from_notes(row.notes)
              if student_asset_is_accepted(asset, notes=parse_notes_dict(row.notes))]
    root = Path(current_app.root_path).resolve()
    approved = tuple((root / name).resolve() for name in ('static/question_assets', 'uploads/question_assets'))

    def load(sid, index, digest):
        if sid != row.id:
            raise ValueError('Math3A U02 figure source mismatch')
        matches = [asset for asset in assets if asset.get('sha256') == digest]
        if len(matches) != 1:
            raise ValueError('Math3A U02 expected one reviewed figure')
        asset = matches[0]
        for saved in (asset.get('display_path'), asset.get('path')):
            for rel in dict.fromkeys((production_question_asset_relpath(saved), normalize_question_asset_relpath(saved))):
                if not rel:
                    continue
                path = (root / rel).resolve()
                if not any(path.is_relative_to(base) for base in approved):
                    continue
                try:
                    if path.stat().st_size > 16 * 1024 * 1024:
                        continue
                    raw = path.read_bytes()
                except OSError:
                    continue
                if sha256(raw).hexdigest() == digest:
                    return raw
        raise ValueError('Math3A U02 exact reviewed figure missing')

    return load


def build_source(*, seed, domain_operation, constraints):
    sid = constraints.get('source_id')
    if type(sid) is not int or str(sid) not in PINS['sources'] or domain_operation != planned_type(sid):
        raise ValueError('Math3A U02 source-operation mismatch')
    row = _resolve_source(sid)
    if constraints.get('skill_id', row.skill_id) != row.skill_id:
        raise ValueError('Math3A U02 Skill mismatch')
    result = source_contracts.build_verified_row(
        row.to_dict(), 0 if seed is None else seed, pin=PINS['sources'][str(sid)], load_figure=_figure_loader(row))
    result.update(skill_id=row.skill_id, textbook_example_id=sid, component_id=f'src_{sid}',
                  problem_type_id=domain_operation, correct_answer=result['answer'])
    if sid in source_contracts.DRAWING_ORIGINAL:
        result['question_text'] += '\n教材原題：作圖不自動評分，只評分週期、最大值、最小值。'
        result['fixed_textbook_practice'] = 'graded'
    result['answer_contract']['source_checker'] = result['answer_contract']['checker']
    result['answer_contract']['checker'] = result['answer_contract']['checker_key'] = 'math3a_u02_verified_answer_checker'
    return {'domain_operation': domain_operation, 'payload': result}


def grade_verified(payload, submitted):
    # Receives the server-stored question, never client-supplied contracts.
    contract = payload.get('answer_contract') or {}
    sid = payload.get('textbook_example_id')
    pin = PINS['sources'].get(str(sid))
    if (contract.get('checker_key') != 'math3a_u02_verified_answer_checker'
            or not pin or type(sid) is not int
            or payload.get('skill_id') != pin['skill']
            or payload.get('component_id') != f'src_{sid}'
            or payload.get('problem_type_id') != planned_type(sid)):
        raise ValueError('Math3A U02 rubric provenance mismatch')
    row = _resolve_source(sid)
    if (row.skill_id != pin['skill'] or row.source_description != pin['source_label']
            or sha256(row.problem_text.encode('utf-8')).hexdigest() != pin['stem_sha256']):
        raise ValueError('Math3A U02 reviewed rubric is stale')
    inputs = (str, dict, list, tuple)
    if not isinstance(submitted, inputs) or len(str(submitted)) > 2048:
        return False
    rubric = dict(payload, answer=payload['correct_answer'])
    rubric['answer_contract'] = dict(contract, checker=contract['source_checker'])
    return bool(checkers.grade(rubric, submitted))


def adapt_source(matrix, *, domain_operation, **kwargs):
    if matrix['domain_operation'] != domain_operation:
        raise ValueError('Math3A U02 operation identity changed')
    return matrix['payload']
