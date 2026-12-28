"""Scoped exact grade for Kangxuan 1-down ratios and proportional equations."""
from fractions import Fraction
from math import gcd
import ast
import re
from core.checkers.math_input_normalization import latex_to_plain, parse_exact_number

def check_ratio(student, expected, simplest=False):
    def parts(v):
        raw=latex_to_plain(v).strip().replace("：",":")
        terms=raw.split(":")
        if len(terms) not in (2,3):return None
        vals=tuple(parse_exact_number(x.strip(),allow_repeating=False) for x in terms)
        if any(x is None for x in vals) or vals[-1]==0:return None
        if simplest:
            if not all(re.fullmatch(r"[+-]?\d+", x.strip()) for x in terms):return None
            common=0
            for v in vals:common=gcd(common,abs(v.numerator))
            if common!=1:return None
        return vals
    a,b=parts(student),parts(expected)
    if not a or not b or len(a)!=len(b):return False
    if len(a)==3 and all(x>0 for x in b) and not all(x>0 for x in a):return False
    return all(x*b[-1]==y*a[-1] for x,y in zip(a,b))


def check_proportional_equation(student, expected):
    """Compare exact polynomials; allow inverse variables as denominators only.
    Never evaluate submitted expressions as code, never sample points.
    """
    from sympy import Rational, Symbol, pi, Poly, cancel, fraction
    x,y=Symbol("x"),Symbol("y")
    def parse(text, inverse):
        text=latex_to_plain(text).replace("π","pi").replace("×","*").replace("·","*").replace("÷","/").replace("−","-")
        text=re.sub(r"\s+","",text)
        if text.count("=")!=1 or len(text)>120:raise ValueError
        def side(s):
            tokens=re.findall(r"\d+(?:\.\d+)?|\.\d+|pi|x|y|[+*/()\-]",s)
            if "".join(tokens)!=s or not tokens or len(tokens)>65:raise ValueError
            parts=[]
            for token in tokens:
                if parts and ((re.fullmatch(r"(?:\d+(?:\.\d+)?|\.\d+|pi|x|y|\))",parts[-1]) and token in ("x","y","pi","(")) or (parts[-1] in ("x","y","pi",")") and re.fullmatch(r"\d+(?:\.\d+)?|\.\d+",token))):
                    parts.append("*")
                parts.append(token)
            source="".join(parts)
            tree=ast.parse(source,mode="eval")
            def walk(n):
                if isinstance(n,ast.Constant) and type(n.value) in (int,float):
                    return Rational(ast.get_source_segment(source,n))
                if isinstance(n,ast.Name) and n.id in ("x","y","pi"):
                    return {"x":x,"y":y,"pi":pi}[n.id]
                if isinstance(n,ast.UnaryOp) and type(n.op) in (ast.UAdd,ast.USub):
                    return walk(n.operand)*(1 if isinstance(n.op,ast.UAdd) else -1)
                if isinstance(n,ast.BinOp) and type(n.op) in (ast.Add,ast.Sub,ast.Mult,ast.Div):
                    l,r=walk(n.left),walk(n.right)
                    if isinstance(n.op,ast.Add):return l+r
                    if isinstance(n.op,ast.Sub):return l-r
                    if isinstance(n.op,ast.Mult):return l*r
                    if r==0:raise ValueError
                    if r.has(x,y):
                        if not inverse:raise ValueError
                        den=Poly(r,x,y)
                        if len(den.terms())!=1:raise ValueError
                    return l/r
                raise ValueError
            return walk(tree.body)
        left,right=text.split("=")
        num,den=fraction(cancel(side(left)-side(right)))
        poly=Poly(num,x,y)
        if poly.is_zero:raise ValueError
        return poly
    try:
        inverse="x*y=" in str(expected).replace(" ","")
        a,b=parse(student,inverse),parse(expected,inverse)
        if a.monoms()!=b.monoms():return False
        ratio=cancel(a.LC()/b.LC())
        return bool(ratio.is_number and ratio!=0 and all(cancel(u-ratio*v)==0 for u,v in zip(a.coeffs(),b.coeffs())))
    except (ValueError,TypeError,SyntaxError,ZeroDivisionError,OverflowError,RecursionError):
        return False
    except Exception:
        return False
