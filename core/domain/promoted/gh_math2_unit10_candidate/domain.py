"""Candidate aggregate for exact-source U10 runtime rehearsal only."""
from . import acute, figures, multipick

DOMAIN_KEY=acute.DOMAIN_KEY
_DELEGATES={op:pkg for pkg in (figures,multipick) for op in pkg.OPERATIONS.values()}

def build(*,domain_operation,**kw):
    module=_DELEGATES.get(domain_operation)
    matrix=module.build_matrix(domain_operation=domain_operation,**kw) if module else acute.build_acute_ratio_matrix(domain_operation=domain_operation,**kw)
    return dict(matrix,domain=DOMAIN_KEY)

def validate(matrix):
    module=_DELEGATES.get(matrix.get("domain_operation"))
    return module.validate_matrix(dict(matrix,domain=module.DOMAIN_KEY)) if module else acute.validate_acute_ratio_matrix(matrix)

def adapt(matrix,*,domain_operation,**kw):
    module=_DELEGATES.get(domain_operation)
    payload=module.adapt_matrix(dict(matrix,domain=module.DOMAIN_KEY),domain_operation=domain_operation,**kw) if module else acute.adapt_acute_ratio_matrix(matrix,domain_operation=domain_operation,**kw)
    return dict(payload,fixed_domain_key=DOMAIN_KEY)
