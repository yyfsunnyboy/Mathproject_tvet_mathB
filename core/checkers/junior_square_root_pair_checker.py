"""Exact two-real-root notation, restricted numeric expression AST (no eval)."""
import ast
import re
from sympy import Rational, sqrt, simplify
from core.checkers.math_input_normalization import latex_to_plain


def _normalized(value):
    s=str(value or "").replace(r"\pm","\u00b1").replace("+/-","\u00b1").replace("+-","\u00b1")
    s=latex_to_plain(s).replace("\u3001",",").replace(";",",")
    return s


def _exact(text):
    if not text or len(text)>160 or re.search(r"\d\s+\d",text):raise ValueError("invalid_root")
    s=re.sub(r"\s+","",text).replace("{","(").replace("}",")")
    s=re.sub(r"\u221a(\d+(?:\.\d+)?)",r"sqrt(\1)",s)
    s=s.replace("\u221a(","sqrt(").replace("^","**")
    s=re.sub(r"(?<=[0-9)])(?=sqrt\(|\()", "*", s)
    if not re.fullmatch(r"(?:sqrt|[0-9+*/().-])+",s):raise ValueError("invalid_root_tokens")
    node=ast.parse(s,mode="eval")
    if sum(1 for _ in ast.walk(node))>50:raise ValueError("root_expression_too_long")
    def visit(n):
        if isinstance(n,ast.Constant) and type(n.value) in (int,float):
            literal=ast.get_source_segment(s,n)
            if not re.fullmatch(r"(?:\d+(?:\.\d*)?|\.\d+)",literal) or len(literal)>12:raise ValueError("invalid_number")
            return Rational(literal)
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.UAdd,ast.USub)):
            x=visit(n.operand);return -x if isinstance(n.op,ast.USub) else x
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=="sqrt" and len(n.args)==1 and not n.keywords:
            x=visit(n.args[0])
            if not x.is_Rational or x<0:raise ValueError("invalid_radicand")
            return sqrt(x)
        if isinstance(n,ast.BinOp):
            a,b=visit(n.left),visit(n.right)
            if isinstance(n.op,ast.Add):return a+b
            if isinstance(n.op,ast.Sub):return a-b
            if isinstance(n.op,ast.Mult):return a*b
            if isinstance(n.op,ast.Div):
                if b==0:raise ValueError("zero_denominator")
                return a/b
            if isinstance(n.op,ast.Pow) and b.is_Integer and abs(b)<=8:
                if a==0 and b<0:raise ValueError("zero_denominator")
                return a**b
        raise ValueError("unsupported_root_expression")
    return simplify(visit(node.body))


def _pair(value):
    if isinstance(value,(list,tuple)):
        entries=[_normalized(x) for x in value]
    else:
        s=_normalized(value).strip()
        if s.startswith("\u00b1") and s.count("\u00b1")==1:
            x=_exact(s[1:]);return (x,-x)
        entries=s.split(",")
    if len(entries)!=2:return None
    return tuple(_exact(x.strip()) for x in entries)


def check_square_root_pair(student,expected):
    try:
        actual,target=_pair(student),_pair(expected)
        if not actual or not target:return False
        if target[0]==0 or simplify(target[0]+target[1])!=0:return False
        return any(all(simplify(a-b)==0 for a,b in zip(actual,order)) for order in (target,target[::-1]))
    except (ValueError,TypeError,SyntaxError,ZeroDivisionError,OverflowError,AttributeError):
        return False
