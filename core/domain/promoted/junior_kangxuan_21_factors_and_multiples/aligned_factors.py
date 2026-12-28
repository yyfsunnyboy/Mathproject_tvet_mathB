
"""Local source-mode correction: no source text copied."""
from . import chapter2_factors_generators as G
from random import Random
KINDS=G.KINDS
def generate(kind,seed):
    q=G.generate(kind,seed)
    if kind=="21_b01":
        n=q["givens"]["N"];pairs=[(d,n//d) for d in G.divisors(n) if d<=n//d]
        values=sorted({a+b for a,b in pairs})
        q.update(stem=f"兩個正整數的乘積為 {n}。請列出這兩個數相加後的所有不同可能值。",
                 answer_mode="set",answer=list(map(str,values)),fields=None,
                 reference_steps=[f"逐一找出因數對後相加，所有可能的和是 {'、'.join(map(str,values))}。"])
    if kind=="21_b02":
        # Ordered divisors with seven positions imply a prime sixth power.
        n=int(q["answer"]["N"])
        ds=G.divisors(n);row=[str(ds[0]),str(ds[1]),"□","□","□",str(ds[-2]),"N"]
        q.update(stem="某正整數 N 的全部正因數由小到大如下："+ "、".join(row)+"。請列出 N 的全部正因數。",
                 answer_mode="set",answer=list(map(str,ds)),fields=None,table_data=None,
                 givens=dict(N=n,row=row),reference_steps=[f"已知因數成對相乘為 N，故 N={ds[1]}×{ds[-2]}={n}。"])
    return q
