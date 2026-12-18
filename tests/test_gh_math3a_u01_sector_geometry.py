import math

import pytest

from agent_domains_candidate.gh_math3a_u01_sector_geometry import SOURCE_IDS, sector_variant


def _simpson(f, start, end, n=4096):
    h = (end - start) / n
    return h / 3 * (
        f(start) + f(end) + sum((2 if i % 2 == 0 else 4) * f(start+i*h) for i in range(1,n))
    )


def _oracle(source, givens):
    g = {k: float(v) for k,v in givens.items()}
    disk = lambda r, x: math.sqrt(max(0, r*r-x*x))
    if source == 2101374:
        r, angle = g['radius'], g['central_angle']
        d = r*math.cos(angle/2)
        return 2*_simpson(lambda x:disk(r,x),d,r),r*angle+2*disk(r,d)
    if source == 2101375:
        s = g['equilateral_side']
        cap = 2*_simpson(lambda x:disk(s,x),s*math.cos(math.pi/6),s)
        return math.sqrt(3)*s*s/4+3*cap, 3*s*math.acos(.5)
    if source == 2101376:
        r, angle = g['radius_cm'], g['minor_central_angle']
        d = r*math.cos(angle/2)
        return math.pi*r*r-2*_simpson(lambda x:disk(r,x),d,r),(2*math.pi-angle)*r+2*disk(r,d)
    if source == 2101377:
        u,v,t = g['inner_radius'],g['outer_radius'],g['inner_arc_length']
        angle = t/u
        return _simpson(lambda rho: rho*angle,u,v),t+v*angle+2*(v-u)
    if source == 2101378:
        r, angle = g['radius'],g['central_angle']
        slope = math.tan(angle)
        s = r/math.hypot(1+1/slope,1)
        square_right = s+s/slope
        return (
            _simpson(lambda x:slope*x-s,s/slope,r*math.cos(angle))
            + _simpson(lambda x:disk(r,x)-s,
                       r*math.cos(angle),square_right)
            + _simpson(lambda x:disk(r,x),square_right,r),
            None,
        )
    if source == 2101379:
        r = g['radius']
        angle = 2*math.pi*3/g['equal_divisions']
        d = r*math.cos(angle/2)
        return math.pi*r*r-4*_simpson(lambda x:disk(r,x),d,r),4*disk(r,d)+(2*math.pi-2*angle)*r
    r,w = g['radius'],g['base_width']
    d = (2*r-w)/2
    return 2*_simpson(lambda x:disk(r,x),d,r),None


@pytest.mark.parametrize('source', SOURCE_IDS)
def test_sector_candidate_geometry(source):
    stems = set()
    for seed in range(48):
        q = sector_variant(source, seed=seed)
        assert q == sector_variant(source, seed=seed)
        stems.add(tuple(q.givens.values()))
        area, perimeter = _oracle(source,q.givens)
        assert float(q.answers['area']) == pytest.approx(area,rel=2e-5)
        if perimeter is None:
            assert set(q.answers)=={'area'}
        else:
            assert float(q.answers['perimeter']) == pytest.approx(perimeter,rel=1e-9)
        assert q.prerequisite_source_id == (2101364 if source==2101369 else None)
    assert len(stems) >= 12
