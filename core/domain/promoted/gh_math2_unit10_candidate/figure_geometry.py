from fractions import Fraction as F
from itertools import product
import math, random
import sympy as S

TRIPLES = [(3,4,5),(5,12,13),(8,15,17),(7,24,25),(20,21,29),(12,35,37)]
def int_right(a,b):
    h=math.isqrt(a*a+b*b)
    assert h*h==a*a+b*b
    return h

def draw_spec(points, lines, right_angles, labels):
    # Scratch proposal; these typed points are not supported by current native v1 renderer.
    return dict(version=2,type="point_segments",points=points,segments=lines,
                right_angles=right_angles,labels=labels)

def triangle(t, transform=0):
    a,b,c=t
    points={"A":(0,0),"C":(b,0),"B":(b,a)}
    for _ in range(transform): points={k:(-y,x) for k,(x,y) in points.items()}
    return draw_spec(points,[("A","B"),("B","C"),("C","A")],[("A","C","B")],
                     {("B","C"):a,("C","A"):b,**({("A","B"):c} if transform<2 else {})})

def make(i, seed):
    rng=random.Random(seed)
    u,v=rng.sample(TRIPLES,2)
    if i==2101219:
        triples=rng.sample(TRIPLES,3)
        diagrams=[triangle(t,j) for j,t in enumerate(triples)]
        ans=[x for a,b,c in triples for x in (F(a,c),F(b,c),F(a,b))]
        return diagrams,ans
    if i==2101217:
        # Shared BD uses a common multiple to keep both legs exact.
        ad,bd0,ab0=u
        bc0,cd0,bd1=v
        ad,bd,ab=ad*bd1,bd0*bd1,ab0*bd1
        bc,cd=bc0*bd0,cd0*bd0
        points={"B":(0,0),"C":(bc,0),"D":(bc,cd),
                "A":(bc-ad*cd/bd,cd+ad*bc/bd)}
        return [draw_spec(points,[("A","B"),("A","D"),("B","D"),("B","C"),("C","D")],
                [("A","D","B"),("B","C","D")],{("A","B"):ab, "sin_A":F(bd,ab),"cos_B":F(bc,bd)})],[bd,bc,cd]
    if i in (2101221,2101242):
        # Shared AD uses a common multiple; both acute base angles and AB fixed by it.
        h0,bd0,ab0=u
        h1,dc0,ac0=v
        h=h0*h1; bd=bd0*h1; dc=dc0*h0; ab=ab0*h1; ac=ac0*h0
        points={"B":(0,0),"D":(bd,0),"C":(bd+dc,0),"A":(bd,h)}
        labels={("A","B"):ab}
        if i==2101221: labels.update(cos_B=F(bd,ab),tan_C=F(h,dc))
        else: labels.update(sin_B=F(h,ab),sin_C=F(h,ac))
        return [draw_spec(points,[("A","B"),("A","D"),("A","C"),("B","C")],
                [("A","D","C")],labels)],[bd+dc]
    theta=rng.choice([15,S.Rational(45,2),30])
    t=S.pi*theta/180
    # Diagram supplied: A,D,C collinear, BC perpendicular to base, angle BDC is twice BAD.
    # Then angle ABD = BAD; AD = BD; tan(BAD)=BC/(BD+DC).
    t2=2*t
    ac=S.cot(t); dc=S.cot(t2)
    return [draw_spec({"A":(0,0),"B":(ac,1),"C":(ac,0),"D":(ac-dc,0)},
          [("A","B"),("A","C"),("B","C"),("B","D")],[("A","C","B")],{"BAD":theta,"BDC":2*theta})], [S.radsimp(1/(S.csc(t2)+S.cot(t2)))]

def verify(i, diagrams, answers):
    for spec in diagrams:
        for a,b,c in spec["right_angles"]:
            x,y=spec["points"][a]; u,v=spec["points"][b]; p,q=spec["points"][c]
            assert abs(float((x-u)*(p-u)+(y-v)*(q-v))) < 1e-7
    if i==2101219:
        expected=[]
        for spec in diagrams:
            t=spec["labels"]
            a,b=t["B","C"],t["C","A"]
            expected.extend((F(a,int_right(a,b)),F(b,int_right(a,b)),F(a,b)))
        assert expected==answers
    else:
        d=diagrams[0]; g=d["labels"]
        if i==2101217:
            bd=g["A","B"]*g["sin_A"]; bc=bd*g["cos_B"]
            assert [bd,bc,math.isqrt(int(bd*bd-bc*bc))]==answers
        elif i==2101221:
            ab=g["A","B"]; bd=ab*g["cos_B"]; ad=math.isqrt(int(ab*ab-bd*bd))
            assert [bd+ad/g["tan_C"]]==answers
        elif i==2101242:
            ab=g["A","B"]; ad=ab*g["sin_B"]; ac=ad/g["sin_C"]
            assert [math.isqrt(int(ab*ab-ad*ad))+math.isqrt(int(ac*ac-ad*ad))]==answers
        else:
            assert S.simplify(S.tan(S.pi*g["BAD"]/180)-answers[0])==0
