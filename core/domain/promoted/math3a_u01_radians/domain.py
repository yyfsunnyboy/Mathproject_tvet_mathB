from copy import deepcopy
import json
from pathlib import Path
from .candidates.gh_math3a_u01_review_dispatch import build as build, planned_type

_ROWS=json.loads(Path(__file__).with_name('source_rows.json').read_text(encoding='utf8'))

def build_source(*, seed, domain_operation, constraints):
    key=str(constraints.get('source_id',''))
    if key not in _ROWS or domain_operation != planned_type(int(key)):
        raise ValueError('invalid_math3a_source_identity')
    row=_ROWS[key]
    if constraints.get('skill_id',row['skill_id'])!=row['skill_id']:
        raise ValueError('invalid_math3a_skill_identity')
    return {'domain_operation':domain_operation, 'payload':build(deepcopy(row),0 if seed is None else seed)}

def adapt_source(matrix, *, domain_operation, **kwargs):
    if matrix.get('domain_operation')!=domain_operation:
        raise ValueError('invalid_math3a_operation_identity')
    return matrix['payload']
