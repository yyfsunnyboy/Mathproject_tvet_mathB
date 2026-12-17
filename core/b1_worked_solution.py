"""Deterministic worked steps from the issued B1 3-2 question (no new seed or AI)."""
import ast
import re
import sympy as sp

SKILLS = {"vh_數學B1_RemainderTheorem", "vh_數學B1_FactorTheorem"}
X,A,B,C,K = sp.symbols("x a b c k")
symbols = {str(s):s for s in (X,A,B,C,K)}
P = sp.latex
R = lambda v: sp.Rational(str(v))
M = lambda t: "$"+str(t)+"$"


def expression(tex):
    """Decode only generated polynomial tokens, with no unrestricted evaluation."""
    tex = re.sub(r"\\(?:left|right)", "", tex).replace("−","-")
    tex = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"((\1)/(\2))", tex)
    tex = tex.replace("^","**").replace("{","(").replace("}",")").replace(r"\times","*").replace(r"\cdot","*")
    tex = re.sub(r"\s+", "", tex)
    if len(tex)>300 or re.search(r"[^0-9xabck()+\-*/]",tex):
        raise ValueError("unsupported equation")
    tex = re.sub(r"(?<=[0-9xabck)])(?=[xabck(])","*",tex)
    def walk(n):
        if isinstance(n,ast.Constant) and type(n.value) is int: return sp.Integer(n.value)
        if isinstance(n,ast.Name) and n.id in symbols: return symbols[n.id]
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.UAdd,ast.USub)):
            return -walk(n.operand) if isinstance(n.op,ast.USub) else walk(n.operand)
        if isinstance(n,ast.BinOp):
            a,b=walk(n.left),walk(n.right)
            if isinstance(n.op,ast.Add):return a+b
            if isinstance(n.op,ast.Sub):return a-b
            if isinstance(n.op,ast.Mult):return a*b
            if isinstance(n.op,ast.Div) and b.is_Rational and b:return a/b
            if isinstance(n.op,ast.Pow) and b.is_Integer and 0<=b<=150:return a**b
        raise ValueError("unsupported expression node")
    return walk(ast.parse(tex,mode="eval").body)


def substituted(poly,x):
    """Show numeric products and powers before evaluating them."""
    pieces=[]
    for (degree,), coefficient in sp.Poly(poly,X).terms():
        base=rf"\left({P(x)}\right)"
        power="" if degree==0 else (base if degree==1 else f"{base}^{{{degree}}}")
        n=P(abs(coefficient))
        term=power if degree and abs(coefficient)==1 else n+(r"\cdot "+power if power else "")
        pieces.append(("-" if coefficient<0 else "+" if pieces else "")+term)
    return "".join(pieces)


def b1_worked_solution(q):
    if q.get("skill_id") not in SKILLS:return None
    kind=q.get("problem_type_id","")
    family=kind.removesuffix("_written").removesuffix("_choice")
    core=q.get("math_core") or {}
    g=core.get("givens") or (q.get("metadata") or {}).get("givens") or {}
    stem=str(q.get("question_text") or q.get("question") or "")
    if not g or (g.get("question_text") and g["question_text"]!=stem):return None
    toks=re.findall(r"\$([^$\n]+)\$",stem)
    def t(i):return expression(toks[i])
    def vals(*keys):return [R(g[k]) for k in keys]
    def eval_at(f,v):return f.subs(X,v)
    def zero(d):
        z=sp.solve(d,X)
        if len(z)!=1:raise ValueError("expected one root")
        return z[0]
    def f_given():
        return expression(next(t[5:] for t in toks if t.startswith("f(x)=")))
    def equation(u,v):return M(P(u)+"="+P(v))
    def call(x):return f"f({P(x)})"
    def equal(v,w):return M(str(v)+"="+P(w))
    def calculated(f,x):return M(call(x)+"="+substituted(f,x)+"="+P(eval_at(f,x)))
    choice=kind.endswith("_choice")
    out={"kind":"b1_remainder_factor"}
    try:
        if family=="remainder_theorem_state_symbolic":
            steps=["由餘式定理，除以 "+M("x-c")+" 的餘式就是 "+M("f(c)")+"。"]
            # Each symbolic generator supplies one ordered root per issued monic
            # divisor x-c. The leading f(x) in the stem is not a divisor.
            for i, root in enumerate(map(R, g["roots"]), 1):
                steps.append(f"第 {i} 小題：令 "+M(P(X-root)+"=0")+"，解得 "+equal("x",root)+"，所以餘式為 "+M(call(root))+"。")
        elif family in {"remainder_theorem_direct_eval","remainder_theorem_high_deg_value","remainder_theorem_parity_eval"}:
            roots=[R(v) for v in (g["roots"] if "roots" in g else [g["c"]])]
            parts=g.get("polynomials") or [g["f"]]*len(roots)
            fs=[sum(R(c)*X**int(deg) for deg,c in cs.items()) for cs in parts]
            if len(fs)!=len(roots):return None
            steps=["餘式定理：先把除式設為 0，再將求出的值代入被除式。"]
            if family=="remainder_theorem_high_deg_value":
                c=roots[0]
                cs=sp.Poly(fs[0],X).all_coeffs()
                products,sums=[0],[cs[0]]
                for a in cs[1:]:
                    products.append(c*sums[-1])
                    sums.append(a+products[-1])
                out["table"]={"root":str(c),"rows":[[str(v) for v in row] for row in (cs,products,sums)]}
                steps += ["綜合除法：先抄下首項係數，後面每欄把前一個結果乘以 "+M(P(c))+" 再加上該欄係數。",
                          "最後一格 "+M(P(sums[-1]))+" 是餘式，也就是 "+equal(call(c),sums[-1])+"。"]
            else:
                if family=="remainder_theorem_parity_eval" and roots==[-1]:
                    steps.append("代入 −1：奇次方為 −1、偶次方為 1。")
                steps += ["計算 "+calculated(f,x)+"，因此所求餘式為 "+M(P(eval_at(f,x)))+"。" for f,x in zip(fs,roots)]
        elif family=="division_algorithm_reconstruct_eval":
            d,q1,r0=t(1),t(2),t(3)
            d2,r2,x=t(-3),t(-2),expression(toks[-1][2:-1])
            if eval_at(d2,x)!=0:return None
            steps=["第 1 小題：被除式＝除式 × 商式＋餘式，得到 "+M(f"f(x)=({P(d)})({P(q1)})+({P(r0)})={P(sp.expand(d*q1+r0))}")+"。",
                   "第 2 小題：在 "+equal("x",x)+" 時，第二個除式為 0，所以被除式等於餘式。",
                   "因此 "+M(call(x)+"="+substituted(r2,x)+"="+P(eval_at(r2,x)))+"。"]
        elif family=="polynomial_remainder_param_solve":
            d,f,rem=t(0),t(1),t(2)
            quotient,r=sp.div(f,d,X)
            a,b=vals("a","b")
            steps=["做多項式除法，商式為 "+M(P(quotient))+"，被除式減去「除式 × 商式」後的餘式為 "+M(P(r))+"。",
                   "與題目的餘式比較一次項與常數項："+equation(r.coeff(X),rem.coeff(X))+"、"+equation(r.coeff(X,0),rem.coeff(X,0))+"。",
                   "解得 "+equal("a",a)+"、"+equal("b",b)+"。"]
        elif family=="polynomial_remainder_of_square_divisibility":
            p,q2,b,c=vals("p","q","b","c")
            rp,rq=[sp.rem(X**2+B*X+C,(X-root)**2,X) for root in (p,q2)]
            steps=["以各二次式相除，減去二次除式即可抵消首項，得到兩個一次餘式 "+M(P(rp))+" 與 "+M(P(rq))+"。",
                   "第一個餘式在 "+equal("x",q2)+" 為 0，第二個在 "+equal("x",p)+" 為 0："
                   +equation(eval_at(rp,q2),0)+"、"+equation(eval_at(rq,p),0)+"。",
                   "聯立得到 "+equal("b",b)+"、"+equal("c",c)+"。"]
        elif family=="remainder_theorem_find_params":
            f=f_given()
            p,q2,a,b=vals("c1","c2","a","b")
            r1,r2=vals("r1","r2") if "r1" in g else (t(2),t(4))
            u,v=eval_at(f,p),eval_at(f,q2)
            if u.subs({A:a,B:b})!=r1 or v.subs({A:a,B:b})!=r2:return None
            steps=["由餘式定理，"+equal(call(p),r1)+"、"+equal(call(q2),r2)+"。",
                   "代回得到 "+equation(u,r1)+"、"+equation(v,r2)+"。兩式相減可消去 "+M("b")+"。",
                   "求得 "+equal("a",a)+"、"+equal("b",b)+"。"+("所以 "+equal("a-b",a-b)+"。" if choice else "")]
        elif family=="remainder_theorem_find_single_param":
            f=f_given()
            c,r,a=vals("c","remainder","a")
            steps=["令除式等於 0，得 "+equal("x",c)+"；所以 "+equal(call(c),r)+"。",
                   "代入多項式得到方程式 "+equation(eval_at(f,c),r)+"，解得 "+equal("a",a)+"。"]
        elif family=="remainder_theorem_quadratic_divisor":
            p,q2,r1,r2=vals("c","d","r1","r2")
            a=(r1-r2)/(p-q2)
            b=r1-a*p
            steps=["二次除式的餘式次數小於 2，設為 "+M("r(x)=ax+b")+"。把除式兩根代入後，除式 × 商式部分為 0。",
                   "代入兩根，得到 "+equation(A*p+B,r1)+"、"+equation(A*q2+B,r2)+"。",
                   "相減求得 "+equal("a",a)+"，代回得 "+equal("b",b)+"；因此餘式為 "+M(P(a*X+b))+"。"]
        elif family=="remainder_theorem_combined_ops":
            r1,r2=vals("r1","r2")
            if choice:
                c=R(g["c"])
                v=r1*r2
                op=rf"({P(r1)})\times({P(r2)})"
            else:
                c=zero(t(2))
                n=int(g["n"])
                v=r1**n+r2**n
                op=f"({P(r1)})^{{{n}}}+({P(r2)})^{{{n}}}"
            steps=["兩個除式的根相同，均為 "+M(P(c))+"。由餘式定理，"+equal(call(c),r1)+"、"+equal(f"g({P(c)})",r2)+"。",
                   "不必展開，將這兩個值代進題目所求的運算，得到餘式 "+equal(op,v)+"。"]
        elif family=="remainder_theorem_shifted_eval":
            c,r=vals("c","rem")
            t0=zero(t(-1))
            u=eval_at(expression(toks[-2][2:-1]),t0)
            if u!=c:return None
            steps=["原餘式條件給出 "+equal(call(c),r)+"。",
                   "新除式等於 0 時，"+equal("x",t0)+"。將此值代進新函數的括號，需計算 "+M(call(c))+"，因此餘式仍為 "+M(P(r))+"。"]
        elif family=="remainder_theorem_power_composition":
            c,v0,r=vals("root","inner_val","remainder")
            inner=re.search(r"^\{\s*\((.+)\)\s*\}\s*\^",toks[0])
            steps=["令除式等於 0 得 "+equal("x",c)+"。先代入冪次的底數，得到 "+M(P(v0))+"。",
                   "再取 "+str(g["k"])+" 次方，得到餘式 "+equal(f"({P(v0)})^{{{g['k']}}}",r)+"。"]
            if inner:
                f=expression(inner[1])
                steps[0]="令除式等於 0 得 "+equal("x",c)+"。先算冪次的底數："+equal(substituted(f,c),v0)+"。"
        elif family=="factor_theorem_check_linear":
            f=f_given()
            steps=["因式定理：一次除式的根代入被除式，結果等於 0 才是因式。"]
            for i,tok in enumerate(toks[-2:],1):
                c=zero(expression(tok))
                verdict="是" if eval_at(f,c)==0 else "不是"
                steps.append(f"第 {i} 小題：令 "+M(tok+"=0")+" 得 "+equal("x",c)+"；"+calculated(f,c)+"，所以"+verdict+"因式。")
        elif family=="factor_theorem_linear_param_solve":
            grouped=toks[0].startswith("f(x)=")
            f=f_given()
            c=zero(t(1 if grouped else 0))
            key="a" if grouped else "k"
            steps=["整除表示餘式為 0。取一次因式的根 "+equal("x",c)+"。",
                   "代回得 "+equation(eval_at(f,c),0)+"，解得 "+equal(key,R(g[key]))+"。"]
        elif family=="factor_theorem_quadratic_factor_params":
            d=t(0)
            f=expression(toks[1][5:] if toks[1].startswith("f(x)=") else toks[1])
            p,q2=sp.solve(d,X)
            a,b=vals("a","b")
            steps=["二次因式可分解為 "+M(P(sp.factor(d)))+"，兩個根是 "+M(P(p))+"、"+M(P(q2))+"。",
                   "兩根代入被除式都應為 0，得到 "+equation(eval_at(f,p),0)+"、"+equation(eval_at(f,q2),0)+"。",
                   "聯立求得 "+equal("a",a)+"、"+equal("b",b)+"。"+("所以 "+equal("a+b",a+b)+"。" if choice else "")]
        elif family=="factor_theorem_reconstruct_poly":
            p,q2,s,v=vals("r1","r2","s","v")
            fac=(X-p)*(X-q2)
            d=eval_at(fac,s)
            k=v/d
            steps=["兩個零點為 "+M(P(p))+"、"+M(P(q2))+"，且是二次多項式，設 "+M("f(x)=k"+P(fac))+"。",
                   "代入 "+equal("x",s)+" 得 "+equal(P(d)+"k",v)+"，解出 "+equal("k",k)+"。",
                   "因此 "+equal("f(x)",sp.expand(k*fac))+"。"]
        elif family=="factor_theorem_evaluate_from_factor_and_remainder":
            p,q2,a,b=vals("p","q","a","b")
            steps=["兩根代入時「除式 × 商式」都是 0，所以被除式等於餘式 "+M("r(x)="+P(A*X+b))+"。",
                   "題給因式所對應的根是 "+M(P(q2))+"，故 "+equation(A*q2+b,0)+"，解得 "+equal("a",a)+"。",
                   "另一根 "+M(P(p))+" 代入餘式，得到 "+equal(call(p),a*p+b)+"。"]
        else:
            return None
    except (KeyError,ValueError,IndexError,ArithmeticError,TypeError,SyntaxError,StopIteration):
        return None
    out["steps"]=steps
    return out
