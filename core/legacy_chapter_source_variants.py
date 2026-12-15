"""Verified assessment generators for legacy components that otherwise stay fixed."""
from itertools import combinations
from random import Random
from urllib.parse import quote
from sympy import Integer as I, Rational as Q, Matrix, latex, pi, sin, cos, tan, sqrt, symbols

x,y,k=symbols("x y k")
def tex(e):return rf"\({latex(e)}\)"
def pair(p):return rf"\(\left({latex(p[0])},{latex(p[1])}\right)\)"
def equation(e):return rf"\({latex(e)}=0\)"
def dot(a,b):return sum(i*j for i,j in zip(a,b))
def add(a,b):return tuple(i+j for i,j in zip(a,b))
def mul(m,a):return tuple(m*i for i in a)
def sub(a,b):return add(a,mul(-1,b))
def norm(a):return sqrt(dot(a,a))
def circ(h,k,r2):return rf"\({latex((x-h)**2+(y-k)**2)}={latex(r2)}\)"
def lt(expr,v):return rf"\({expr}<{latex(v)}\)"
def svg_plot(lines=(),fill=(),limit=8,points=()):
    scale=165/limit
    coord=lambda p:(190+scale*float(p[0]),190-scale*float(p[1]))
    def pts(seq):return " ".join(f"{a:.2f},{b:.2f}" for a,b in map(coord,seq))
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="380" height="380" viewBox="0 0 380 380">',
         '<rect width="380" height="380" fill="white"/><defs><clipPath id="inside"><rect x="22" y="22" width="336" height="336"/></clipPath></defs>',
         '<path d="M24 190H356M190 24V356" stroke="#374151"/><g clip-path="url(#inside)">']
    if fill:out.append(f'<polygon points="{pts(fill)}" fill="#bfdbfe"/>')
    out.append('<path d="M24 190H356M190 24V356" stroke="#374151"/>')
    for line in lines:out.append(f'<polyline points="{pts(line)}" fill="none" stroke="#1d4ed8" stroke-width="2.5"/>')
    out.append("</g><g font-size='14' fill='#111827'><text x='350' y='181'>x</text><text x='196' y='35'>y</text><text x='175' y='208'>O</text>")
    for p,label in points:
        px,py=coord(p);out.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" r="3"/><text x="{px+5:.2f}" y="{py-6:.2f}">{label}</text>')
    return {"image_base64":"data:image/svg+xml,"+quote("".join(out)+"</g></svg>")}


# Source rows keep their original position. Types already in the assessment
# denominator retain their published mastery ids; only missing ones use these ids.
MISSING={
 4606:("PointSlopeForm","assess_line_parameter_point_and_slope_choice"),
 4599:("GeneralFormOfLinearEquation","assess_perpendicular_bisector_model_choice"),
 4608:("DistanceBetweenTwoParallelLines","assess_distance_between_parallel_lines_choice"),
 11719:("SubSection_2_1_2","assess_cosine_law_side_from_sas_choice"),
 11726:("SubSection_2_2_4","assess_sas_triangle_area_choice"),
 11727:("SubSection_2_1_2","assess_cosine_law_side_from_sas_choice"),
 11722:("SubSection_2_2_4","assess_sine_law_distance_asa_choice"),
 11725:("SubSection_2_2_3","assess_height_interval_from_angle_choice"),
 11816:("SubSection_3_1_3","assess_vector_difference_in_parallelogram_choice"),
 11807:("SubSection_3_2_2","assess_vector_linear_combo_from_points_choice"),
 11808:("SubSection_3_2_2","assess_vector_coordinate_linear_combo_choice"),
 11811:("SubSection_3_3_3","assess_dot_product_after_vector_addition_choice"),
 11891:("SubSection_4_1_1","assess_circle_from_diameter_endpoints_choice"),
 11892:("SubSection_4_1_2","assess_circle_from_three_points_choice"),
 11877:("SubSection_4_1_1","assess_circle_translation_and_dilation_choice"),
 11962:("SubSection_1_1_2","assess_arithmetic_recurrence_term_choice"),
 11965:("SubSection_1_1_5","assess_arithmetic_sum_time_context_choice"),
 11967:("SubSection_1_1_5","assess_arithmetic_sum_solve_difference_choice"),
 11954:("SubSection_1_2_1","assess_geometric_term_from_equal_index_gaps_choice"),
 11955:("SubSection_1_2_1","assess_geometric_term_from_consecutive_difference_choice"),
 11969:("SubSection_1_2_4","assess_geometric_sum_growth_context_choice"),
 12022:("SubSection_2_1_1","assess_linear_equation_distribute_both_sides_choice"),
 12029:("SubSection_2_2_3","assess_quadratic_no_real_roots_parameter_choice"),
 12118:("SubSection_3_1_2","assess_system_unit_price_total_choice"),
 12119:("SubSection_3_1_2","assess_system_headcount_and_total_cost_choice"),
 12122:("SubSection_3_1_3","assess_coincident_lines_parameter_choice"),
 12111:("SubSection_3_3_1","assess_inequalities_from_shaded_strip_choice"),
 12112:("SubSection_3_3_1","assess_inequalities_from_shaded_triangle_choice"),
 12114:("SubSection_3_3_3","assess_linear_extrema_sum_choice"),
 12116:("SubSection_3_3_4","assess_linear_max_profit_choice"),
 12269:("SubSection_4_2_1","assess_reciprocal_base_exp_relation_choice"),
}

FIXED=frozenset(MISSING)|{
 11644,11665,11743,11840,11865,12054,12065,12096,
 4500,4505,4506,4508,4603,4593,4595,4714,
 11716,11729,11723,11806,11817,11818,11820,11821,11822,11823,11812,11813,11814,11815,
 11876,11886,11888,11889,11890,11893,11879,11881,11883,11894,11895,
 12023,12120,12121,12123,12124,12108,12109,12110,12113,12115,12125,12250,12257,12265,
}

def lines_b1(n,r):
    a,b,c=(r.randint(2,7) for _ in range(3));extra={}
    if n==4500:
        b=r.randint(30,56);a=r.randint(3,8)*50
        extra=svg_plot([[(0,6),(6,0)]],points=[((0,6),f'(0,{b})'),((6,0),f'({a},0)')])
        stem=f"圖中 x 為行駛公里數，y 為剩餘油量（公升）。油量隨里程做線性變化，直線通過 (0, {b})、({a}, 0)。哪個是關係式？"
        return stem,(rf"\(y={latex(b-Q(b,a)*x)}\)",[rf"\(y={latex(b+Q(b,a)*x)}\)",rf"\(y={latex(a-Q(a,b)*x)}\)",rf"\(y={latex(-b-Q(b,a)*x)}\)"]),"用兩截點算斜率；油量的 y 截距是起始油量。",extra
    if n in {4505,4506,4508}:
        h=-a;l=b
        if n==4508:
            return rf"求 \({latex((c*x-a)**2)}>0\) 的解。",(rf"所有實數，但 \(x\ne {latex(Q(a,c))}\)",[rf"解為 \(x>{latex(Q(a,c))}\)",rf"解為 \(x<{latex(Q(a,c))}\)","所有實數"]),"完全平方非負，唯有底數為 0 時不大於 0。",extra
        inner=rf"\({h}\le x\le {l}\)";outside=rf"\(x<{h}\) 或 \(x>{l}\)"
        n2=x*x+(a-b)*x-a*b
        stem=rf"求不等式 \({latex(n2)}>0\) 的解。" if n==4505 else rf"求不等式 \({latex(n2+c*x)}\le {c}x\) 的解。"
        options=(outside,[inner,rf"\({h}<x<{l}\)","所有實數"]) if n==4505 else (inner,[outside,rf"\({h}<x<{l}\)","無實數解"])
        return stem,("解集："+options[0],["解集："+v for v in options[1]]),"移項、因式分解後，利用兩根分隔正負區間。",extra
    if n==4603:
        x0=Q(c,2)
        ys=[[(t,a*t+b) for t in [-8,8]],[(t,-c*t-a) for t in [-8,8]]]
        extra=svg_plot(ys,points=[((0,b),"L₁"),((0,-a),"L₂")])
        opts=[rf"\(m_1>0,\ b_2<0\)",rf"\(m_1<0,\ b_2<0\)",rf"\(m_1>0,\ b_2>0\)",rf"\(m_1<0,\ b_2>0\)"]
        if r.randrange(2):
            extra=svg_plot(ys[::-1],points=[((0,b),"L₂"),((0,-a),"L₁")])
            ans=opts[3];wrong=opts[:3]
        else:ans=opts[0];wrong=opts[1:]
        return "圖示兩條直線 L₁、L₂。m₁ 是 L₁ 的斜率，b₂ 是 L₂ 的 y 截距。何者正確？",(ans,wrong),"上升直線的斜率為正；y 軸交點決定截距正負。",extra
    if n==4606:
        u,v=r.sample(list(range(1,9)),2)
        while a*u==b*v:
            u+=1
        c0=a*u-b*v
        return rf"直線 \(Ax+By={c0}\) 通過 {pair((u,v))}，且斜率為 \({latex(Q(a,b))}\)。求 \(A+B\)。",a-b,"由斜率求 A 與 B 的比例，再代入已知點。",extra
    if n==4593:
        return rf"若直線 \(tx-{a}y+{c}=0\) 和 \({b}x+{c}y-{a}=0\) 垂直，求 \(t\)。",Q(a*c,b),"垂直直線的法向量內積為 0。",extra
    if n==4595:
        choices=[(a,-b),(b,a),(-a,-c),(a,b+c)]
        vals=[Q(-a0,b0) for a0,b0 in choices]
        return "以下直線中，哪一條的斜率最大？",(equation(choices[0][0]*x+choices[0][1]*y+c),
          [equation(u*x+v*y+c+i) for i,(u,v) in enumerate(choices[1:],1)]),"一般式 Ax＋By＋C＝0，斜率為 −A/B。",extra
    if n==4599:
        mid=(c,-a); d=(b,a); A=sub(mid,d); B=add(mid,d)
        main=dot(d,(x-mid[0],y-mid[1])); slope=dot((-a,b),(x-mid[0],y-mid[1]))
        return f"城市 A 在 {pair(A)}，B 在 {pair(B)}。到兩城市距離相等的所有點組成哪一條直線？",(equation(main),[equation(main+c),equation(slope),equation(slope-c)]),"等距點在 AB 的垂直平分線上，直線通過中點、法向量平行 AB。",extra
    if n==4608:
        u,v,z=r.choice([(3,4,5),(5,12,13),(8,15,17)])
        return rf"求平行線 \({u}x+{v}y-{a}=0\)、\({b*u}x+{b*v}y+{b*c}=0\) 的距離。",Q(a+c,z),"先將第二線除以共同倍率，距離是常數差絕對值除以法向量長。",extra
    if n==4714:
        p,q,s=x+a,x+b,2*x+c
        ps=[(p*q).expand(),(q*s).expand(),(s*p).expand()]
        stem=rf"長方體相鄰三個面的面積（平方單位）分別為 {tex(ps[0])}、{tex(ps[1])}、{tex(ps[2])}，其中 x>0。體積是多少立方單位？"
        return stem,(tex((p*q*s).expand()),[tex(t) for t in (p*q*s+p,p*q*s+p+q,p*q*s-s)]),"把三面面積因式分解，找出各邊長，三邊相乘。",extra
    raise ValueError(n)


def trig(n,r):
    a,b,c=(r.randint(3,9) for _ in range(3));extra={}
    if n==11716:
        radius=b+3
        return rf"△ABC 的外接圓面積為 \({radius**2}\pi\)，且 BC＝{a}。求 \(\sin A\)。",Q(a,2*radius),"由圓面積求半徑 R，再用延伸正弦定理 a＝2R·sin A。",extra
    if n in {11719,11726,11727}:
        deg=r.choice([30,45,60,120])
        intro=rf"三角形兩邊長為 {a} 公尺、{b} 公尺，夾角為 \({deg}^\circ\)。"
        if n==11726:return intro+"求面積。",a*b*sin(deg*pi/180)/2,"面積等於兩邊乘積及夾角正弦的一半。",extra
        return intro+"求第三邊長。",sqrt(a*a+b*b-2*a*b*cos(deg*pi/180)),"用餘弦定理求第三邊的平方，再取正平方根。",extra
    if n in {11729,11723}:
        deg=r.choice([30,45,60]);height=a*20+b
        intro=(rf"從地面觀測大樓頂端的仰角為 \({deg}^\circ\)。" if n==11729 else
               rf"從大樓頂端看地面某點的俯角為 \({deg}^\circ\)。")
        return intro+f"大樓高 {height} 公尺，求地面點到大樓底部的水平距離。",height/tan(deg*pi/180),"以地面角的正切＝高度÷水平距離，俯角等於對應仰角。",extra
    if n==11722:
        A,C=r.choice([(30,45),(75,45),(45,60),(30,60)])
        B=180-A-C
        return rf"在 △ABC 中，AB＝{a*b} 公尺、\(\angle A={A}^\circ\)、\(\angle C={C}^\circ\)。求 AC。",a*b*sin(B*pi/180)/sin(C*pi/180),"先算 ∠B，再由正弦定理 AC/sin B＝AB/sin C。",extra
    if n==11725:
        deg=r.choice([18,25,32,39,50,56,70,76]); size=2*a
        ticks=[0,size/2,size*sqrt(2)/2,size*sqrt(3)/2,size]
        opt=[f"{tex(u)} 至 {tex(v)} 公尺" for u,v in zip(ticks,ticks[1:])]
        j=sum(deg>t for t in [30,45,60])
        return rf"一根 {size} 公尺的梯子與水平地面的夾角為 \({deg}^\circ\)，頂端靠牆。梯頂離地高度落在哪個範圍？",(opt[j],[v for i,v in enumerate(opt) if i!=j]),"高度＝梯長×sinθ；0° 至 90° 內，角度越大正弦值越大。",extra
    raise ValueError(n)


def vectors(n,r):
    p=(r.randint(2,7),r.randint(-5,-1));q=(r.randint(1,6),r.randint(2,6))
    a,b,c=(r.randint(2,6) for _ in range(3));extra={}
    if n in {11806,11816}:
        labels=r.sample(list("ABCDEFGHJKLMNP"),4);A,B,C,D=labels
        extra=svg_plot([[(0,0),(p[0],0),(p[0],q[1]),(0,q[1]),(0,0)]],
                        points=[((0,0),A),((p[0],0),B),((p[0],q[1]),C),((0,q[1]),D)])
        uv=lambda u,v:rf"\(\overrightarrow{{{u}{v}}}\)"
        if n==11806:
            return f"依序取矩形四個頂點 {A}、{B}、{C}、{D}，下列哪個向量等於 {uv(A,B)}？",(uv(D,C),[uv(C,D),uv(A,D),uv(B,A)]),"平行且等長同向，才是相等向量。",extra
        return f"圖中四點依序構成平行四邊形。{uv(A,B)} 減去 {uv(A,D)} 等於哪個向量？",(uv(D,B),[uv(B,D),uv(A,C),uv(C,A)]),f"把減法視為加相反向量，得到由 {D} 指向 {B} 的向量。",extra
    if n==11817:
        return rf"平行四邊形 ABCD 的對角線交於 M。E 在 AD 上且 AE＝AD/{a}，F 在 AB 上且 AF＝AB/{b}。若 \(\overrightarrow{{AM}}=\alpha\overrightarrow{{AE}}+\beta\overrightarrow{{AF}}\)，求 \((\alpha,\beta)\)。",(pair((Q(a,2),Q(b,2))),[pair(t) for t in [(a,b),(a,Q(b,2)),(Q(a,2),b)]]),"AM 為 AB 與 AD 的和的一半，再換成 AE、AF。",extra
    if n==11818:
        uv=lambda z:rf"\vec{{{z}}}"
        stem=rf"\(\overrightarrow{{DE}}={a}{uv('a')}\)、\(\overrightarrow{{DF}}={b}{uv('b')}-{uv('a')}\)、\(\overrightarrow{{FG}}=-{uv('b')}+{c}{uv('c')}\)。求 \(\overrightarrow{{GE}}\)。"
        cart=lambda A,B,C:rf"\({A}{uv('a')}{B:+d}{uv('b')}{C:+d}{uv('c')}\)"
        return stem,(cart(a+1,1-b,-c),[cart(a-1,1-b,c),cart(a+1,b-1,c),cart(-a-1,b-1,c)]),"GE＝DE−DG，DG＝DF＋FG。",extra
    if n==11820:
        A=p;B=add(p,mul(a,q));C=sub(p,q)
        return rf"\(A={pair(A)[2:-2]}\)、\(B={pair(B)[2:-2]}\)、C=(u,v) 且 \( \overrightarrow{{AB}}=-{a}\overrightarrow{{AC}}\)。求 u−v。",C[0]-C[1],"先由 B−A 算 AB，再求 AC 與 C。",extra
    if n in {11821,11807}:
        if n==11821:
            stem=rf"已知 \(\overrightarrow{{PQ}}={pair(p)[2:-2]}\)、\(\overrightarrow{{QR}}={pair(q)[2:-2]}\)、\(\overrightarrow{{RS}}=({a},{b})\)。求 \(\overrightarrow{{SP}}\)。"
            v=mul(-1,add(add(p,q),(a,b)))
        else:
            C=(a,b)
            stem=rf"\(A={pair(p)[2:-2]}\)、\(B={pair(q)[2:-2]}\)、C=({a},{b})。求 \(\overrightarrow{{AB}}+{c}\overrightarrow{{BC}}+{c+1}\overrightarrow{{CA}}\)。"
            v=add(sub(q,p),add(mul(c,sub(C,q)),mul(c+1,sub(p,C))))
        return stem,(pair(v),[pair(add(v,s)) for s in [(1,0),(0,-1),(1,1)]]),"向量加減逐一處理 x、y 分量，並注意方向。",extra
    if n==11822:
        return rf"△ABC 中 \(\overrightarrow{{AB}}={pair(p)[2:-2]}\)、\(\overrightarrow{{AC}}={pair(q)[2:-2]}\)。求三角形周長。",norm(p)+norm(q)+norm(sub(q,p)),"先求 BC＝AC−AB，再求三向量的長度總和。",extra
    if n==11823:
        v=sub(mul(a,p),mul(a+1,q))
        return rf"已知 \(\vec a={pair(p)[2:-2]}\)、\(\vec b={pair(q)[2:-2]}\)，且 \({a}(\vec c+\vec a)={a+1}(\vec c+\vec b)\)。求 \(\vec c\)。",(pair(v),[pair(add(v,s)) for s in [(1,0),(0,-1),(1,1)]]),"移項使 c 的係數為 1，再分別計算兩分量。",extra
    if n==11808:
        v=sub(mul(a,p),mul(b,q))
        return rf"\(\vec a={pair(p)[2:-2]}\)、\(\vec b={pair(q)[2:-2]}\)。若 \({a}\vec a-{b}\vec b=(r,s)\)，求 \(s-{c}r\)。",v[1]-c*v[0],"先逐一算線性組合的分量，再代入。",extra
    if n==11811:
        return rf"\(\overrightarrow{{AB}}={pair(p)[2:-2]}\)、\(\overrightarrow{{BC}}={pair(q)[2:-2]}\)。求 \(\overrightarrow{{AB}}\cdot\overrightarrow{{AC}}\)。",dot(p,add(p,q)),"AC＝AB＋BC，對應分量乘積相加。",extra
    if n==11812:
        C=(c,-a);M=mul(Q(1,2),add(q,C))
        return rf"\(A={pair(p)[2:-2]}\)、\(B={pair(q)[2:-2]}\)、C=({c},{-a})。D 是 BC 的中點。求 \(\overrightarrow{{AB}}\cdot\overrightarrow{{AD}}\)。",dot(sub(q,p),sub(M,p)),"先求中點 D，再以向量分量求內積。",extra
    if n==11813:
        return rf"向量 \((1,k+{a})\) 與 \(({b}k,{c})\) 的內積為 \({(b+c)*a+a*c}\)。求 k。",I(a),"將兩對應分量相乘相加，即得 k 的一次方程式。",extra
    if n==11814:
        ans=Q(a*a-b*b,2*a)
        return rf"若向量 \(\vec a=({a},{b})\)、\(\vec b=(x,{b})\)，且 \(\vec a\) 與 \(\vec a-2\vec b\) 垂直，求 x。",ans,"垂直向量的內積是 0，代入後解出 x。",extra
    if n==11815:
        u=(0,a);v=(0,0)
        while dot(u,u)==dot(v,v) or v==(0,0):v=(r.randint(1,7),r.randint(-5,7))
        j=0 if dot(u,u)>dot(v,v) else 2
        choices=["銳角","直角","鈍角","平角"]
        return rf"\(\vec a=(0,{a})\)、\(\vec b={pair(v)[2:-2]}\)。兩向量 \(\vec a+\vec b\) 與 \(\vec a-\vec b\) 的夾角為何？",(choices[j],[e for i,e in enumerate(choices) if i!=j]),"內積為 |a|²−|b|²；正為銳角，負為鈍角。",extra
    raise ValueError(n)


def circles(n,r):
    a,b,c=(r.randint(2,7) for _ in range(3));h=a;k0=-b;rr=c*c;extra={}
    base=(x-h)**2+(y-k0)**2-rr
    if n==11876:
        return rf"圓方程式為 {equation(base.expand())}，圓心 \((h,k)\)、半徑 r。求 \(h-k-r\)。",I(h-k0-c),"配方得圓心和半徑，再代入。",extra
    if n==11886:
        u,v=-a,b; line1=2*x+3*y-2*u-3*v;line2=3*x+2*y-3*u-2*v
        R=u*u+v*v
        return f"以原點為圓心且通過兩直線 {equation(line1)}、{equation(line2)} 的交點。此圓方程式為何？",(circ(0,0,R),[circ(0,0,R+j) for j in [-1,1,2]]),"解聯立求交點，再求該點到原點距離的平方。",extra
    if n==11888:
        return f"圓方程式為 {equation((b*base).expand())}。求圓面積。",pi*rr,"先除二次項係數，再配方求半徑平方。",extra
    if n==11889:
        return rf"設圓 \((x+{a})(x-{a})+(y+{b})(y-{b})=0\)。何者正確？",(f"圓心為原點，半徑為 {tex(sqrt(a*a+b*b))}",[f"圓心為原點，半徑為 {a*a+b*b}",f"圓心橫坐標為 {a}、縱坐標為 {b}，半徑為 {tex(sqrt(a*a+b*b))}","不構成圓"]),"用平方差展開看出圓心和半徑平方。",extra
    if n==11890:
        f,s,t=r.choice([(3,4,5),(5,12,13),(8,15,17)])
        d=f*h+s*k0+t*c
        return rf"圓心是 {pair((h,k0))}，圓與 \({f}x+{s}y={d}\) 相切。求圓方程式。",(circ(h,k0,rr),[circ(h,k0,rr-1),circ(-h,-k0,rr),circ(h,k0,rr+1)]),"半徑為圓心到切線的距離。",extra
    if n==11891:
        d=(b,c);A=sub((h,k0),d);B=add((h,k0),d);R=dot(d,d)
        return f"圓的一條直徑兩端點是 {pair(A)} 與 {pair(B)}。求圓方程式。",(circ(h,k0,R),[circ(h,k0,4*R),circ(-h,-k0,R),circ(h,k0,R+1)]),"圓心為兩端中點，半徑為直徑的一半。",extra
    if n==11892:
        d,e,f=-2*h,-2*k0,h*h+k0*k0-rr
        p,q,z=(h+c,k0),(h,k0+c),(h-c,k0)
        return rf"通過 {pair(p)}、{pair(q)}、{pair(z)} 的圓為 \(x^2+y^2+dx+ey+f=0\)，求 d＋e＋f。",I(d+e+f),"三點代入一般式，解出 d、e、f。",extra
    if n==11893:
        return rf"若 \({latex((base+rr).expand()+k+c)}=0\) 是一個半徑大於 0 的圓，求 k 的範圍。",(lt("k",-c),[lt("k",c),rf"\(k>-{c}\)",rf"\(k=-{c}\)"]),"配方得半徑平方 −k−c，必須大於 0。",extra
    if n==11877:
        d,e=r.randint(1,3),r.randint(1,3);f=Q(3,2) if r.randrange(2) else 2;R=rr*f*f
        return f"暴風圈原為 {circ(h,k0,rr)}，圓心向西移 {d}、向北移 {e}，半徑變成 {tex(f)} 倍。求新圓。",(circ(h-d,k0+e,R),[circ(h+d,k0-e,R),circ(h-d,k0+e,rr),circ(h+d,k0+e,rr)]),"西減 x、北加 y；半徑變成 f 倍，平方變成 f² 倍。",extra
    if n==11879:
        return rf"圓 \( (x-t)^2+(y+t)^2={rr}\) 被直線 \({a}x+{a+1}y+{b}=0\) 截出一條直徑，求 t。",I(b),"直徑所在直線通過圓心 (t,−t)，代入。",extra
    if n==11881:
        d=r.randint(1,c-1);z=3*h+4*k0+5*d
        return rf"圓 {circ(h,k0,rr)} 與直線 \(3x+4y={z}\) 交於 A、B。圓心為 M，求 △MAB 面積。",d*sqrt(rr-d*d),"先求圓心到直線的距離 d。弦長為兩倍的 √(r²−d²)，三角形高為 d。",extra
    if n==11883:
        return rf"圓 \({latex((base+rr).expand()+k)}=0\) 與 y 軸相切，求 k。",I(-h*h),"圓心至 y 軸距離為 |h|，因此半徑平方 h²＝−k。",extra
    if n in {11894,11895}:
        d=c+r.randint(1,5);t=sqrt(d*d-rr)
        if n==11894:
            return f"從原點向圓 {circ(d,0,rr)} 作切線，求原點到切點的距離。",t,"圓心、切點、外點形成直角三角形。",extra
        A=(h+d,k0)
        return f"由 A{pair(A)} 向圓 {circ(h,k0,rr)} 作兩切線，切點 P、Q，圓心 M。求四邊形 APMQ 面積。",c*t,"兩個直角三角形各為半徑乘切線長的一半。",extra
    raise ValueError(n)



def sequences(n,r):
    a,b,c=(r.randint(2,8) for _ in range(3))
    j=r.randint(5,12);extra={}
    if n==11962:
        return rf"數列由 \(a_1={-a}\)、\(a_n=a_{{n-1}}+{b}\)（n≥2）定義。求 \(a_{{{j}}}\)。",-a+(j-1)*b,"遞迴中每次加同樣的值，從首項加 j−1 次。",extra
    if n==11965:
        t=200+a*15; gap=5*b
        return f"某選手跑 {j} 公里，第一公里花 {t} 秒，此後每一公里比前一公里多 {gap} 秒。全程共花幾秒？",Q(j*(2*t+(j-1)*gap),2),"用等差級數求和：項數乘以首末項平均。",extra
    if n==11967:
        S=Q(j*(2*a+(j-1)*b),2)
        return f"某等差級數首項為 {a}，前 {j} 項和為 {S}。求公差。",I(b),"在等差級數和公式中代入項數、首項與總和，解公差。",extra
    if n==11954:
        h=r.randint(1,4);ratio=r.choice([2,3,4]);middle=a*ratio
        return rf"等比數列中 \(b_{{{h}}}={a}\)、\(b_{{{h+j}}}={middle}\)。求 \(b_{{{h+2*j}}}\)。",I(middle*ratio),"三個項目的索引等距，下一組項比等於上一組。",extra
    if n==11955:
        h=r.randint(2,5);gap=r.randint(2,4)
        return rf"某等比數列第 {h} 項為 {a}，第 {h+1} 項比第 {h} 項多 {a*(b-1)}。求第 {h+gap} 項。",a*b**gap,"用相鄰兩項求公比，再乘上公比的對應次方。",extra
    if n==11969:
        ratio=r.randint(2,4);j=r.randint(4,8)
        return f"新生物觀察計畫第一天記錄 {a*10} 隻新個體，其後每天記錄到的新個體都是前一天的 {ratio} 倍。前 {j} 天合計記錄幾隻？",a*10*(ratio**j-1)//(ratio-1),"新個體數構成等比級數，用公式求前 n 項和。",extra
    raise ValueError(n)


def algebra(n,r):
    a,b,c=(r.randint(2,8) for _ in range(3));extra={}
    if n==12022:
        if b==a+2*c:
            b+=1
        v=r.choice([-7,-4,-3,1,2,5,8]); correction=a*(v+c)+b-(b*v+c*(-2*v+a))
        return rf"求 \( {a}(x+{c})+{b}={b}x+{c}(-2x+{a})+({correction}) \) 的解。",I(v),"去括號後移項，將 x 項與常數項分開。",extra
    if n==12023:
        u,v=Q(1,a),-b
        eq=(a*(x-u)*(x-v)).expand()
        fmt=lambda p,q:rf"\(x={latex(p)}\) 或 \(x={latex(q)}\)"
        return f"求二次方程式 {equation(eq)} 的所有實根。",(fmt(u,v),[fmt(-u,v),fmt(u,-v),fmt(u+1,v)]),"將二次式因式分解，再分別令兩個因式等於 0。",extra
    if n==12029:
        return rf"若 \(x^2-{2*a}x-k=0\) 沒有實根，求 k 的範圍。",(lt("k",-a*a),[lt("k",a*a),rf"\(k>-{a*a}\)",rf"\(k> {a*a}\)"]),"令判別式小於 0。",extra
    if n==12118:
        p,q=10*a,10*b
        return f"買 {a} 公斤橘子與 {a+1} 公斤香蕉共 {a*p+(a+1)*q} 元；買 {a+1} 公斤橘子與 {a} 公斤香蕉共 {(a+1)*p+a*q} 元。各買 1 公斤共多少元？",p+q,"將兩次總價相加，得到兩種水果各買同樣公斤數的總價。",extra
    if n==12119:
        u,v=r.randint(2,9),r.randint(1,7); p,q=20*a,30*a+10*b
        return f"兩人車每輛 {p} 元，三人車每輛 {q} 元。一共有 {2*u+3*v} 人，每輛都坐滿，共 {p*u+q*v} 元。兩人車、三人車各租幾輛？",(pair((u,v)),[pair((u+1,v)),pair((u,v+1)),pair((u-1,v+1))]),"用人數和租金列兩方程式，再求整數解。",extra
    if n==12120:
        p,q=r.randint(2,5),r.randint(2,9)
        return rf"已知 \(x={a},y={-b}\) 是方程組 \(px-2qy={p*a+2*q*b},\ 2px+qy={2*p*a-q*b}\) 的解。求 p−q。",I(p-q),"把已知 x、y 代入，解 p、q 的二元一次方程組。",extra
    if n==12121:
        p,q=r.randint(2,5),r.randint(2,9)
        return rf"方程組 \(x+2y={a+2*b},\ px+qy={p*a+q*b}\) 與方程組 \(2x-y={2*a-b},\ (p+q)x-qy={(p+q)*a-q*b}\) 有相同的解。求 \((p+q)^2\)。",I((p+q)**2),"先用兩組中係數已知的方程求共同解，再代入另兩式求參數。",extra
    if n==12122:
        sign=r.choice([1,-1]);sc=r.randint(2,6)
        return rf"若兩直線 \(kx+{a}y={b}\) 與 \({sc*a}x+{sc}ky={sc*sign*b}\) 重合，求 k。",I(sign*a),"重合兩線的 x、y、常數係數比例相同。",extra
    if n==12123:
        return rf"聯立方程式 \({a*a}x+ty={b},\ tx+{b*b}y={b*b+c*a}\) 沒有解。t 的可能值是什麼？",(f"可能值：{a*b} 或 {-a*b}",[f"可能值：{a*b}",f"可能值：{-a*b}",f"可能值：{a*b+1} 或 {-a*b-1}"]),"無解須兩線平行且不重合，令係數行列式為 0，再檢查常數比例。",extra
    if n==12124:
        end=3*(a+b+c)
        return rf"x、y 是正整數，滿足 \({a}x+{b}y\le {end}\) 的有序對有幾組？",sum(max(0,(end-a*i)//b) for i in range(1,end//a+1)),"固定每個可能的正整數 x，計算允許的正整數 y 個數後相加。",extra
    if n==12108:
        p0=(a+1,-b)
        return rf"下列哪個點與 {pair(p0)} 在直線 \(x-y-{a}=0\) 同側？",(pair((a+b,1)),[pair((0,0)),pair((1,a)),pair((a,0))]),"代入直線左側的式子，符號相同且不為 0 即同側。",extra
    if n==12109:
        A=(-a,b);B=(b,-c);u=a*a+b*b;v=-(a*b+b*c)
        return rf"\(A={pair(A)[2:-2]}\)、\(B={pair(B)[2:-2]}\) 在直線 \({a}x-{b}y+k=0\) 異側，求 k 的範圍。",(rf"範圍：\({v}<k<{u}\)",[rf"範圍：\(k<{v}\) 或 \(k>{u}\)",rf"範圍：\({v}\le k\le {u}\)",rf"範圍：\(k>{u}\)"]),"兩點代入左式後的乘積要小於零，k 必須嚴格介於兩個根。",extra
    if n==12110:
        a,b=r.randint(2,5),r.randint(2,5)
        labels=r.sample(list("PQRS"),4)
        uv=[(-4,-4),(-4,4),(4,-4),(4,4)]
        marks=[((Q(a+b+u+v,2),Q(a-b+u-v,2)),l) for (u,v),l in zip(uv,labels)]
        return rf"圖中哪個標記區域符合 \(x+y\le {a}\) 與 \(x-y\le {b}\)？",(labels[0],labels[1:]),"分別找出滿足兩個不等式的半平面，取其交集。",svg_plot([((-8,a+8),(8,a-8)),((-8,-8-b),(8,8-b))],limit=10,points=marks)
    if n==12111:
        a,b=r.randint(1,5),r.randint(1,5);V=8
        fill=[(-V,V-a),(V,-V-a),(V,b-V),(-V,b+V)]
        extra=svg_plot([[(-V,V-a),(V,-V-a)],[(-V,b+V),(V,b-V)]],fill,points=[((0,-a),str(-a)),((0,b),str(b))])
        return "兩條實線間的藍色帶狀區域，包含邊線，應用何不等式表示？",(rf"\({-a}\le x+y\le {b}\)",[rf"\(x+y\ge {b}\)",rf"\(x+y\le {-a}\)",rf"\({-a}<x+y<{b}\)"]),"兩條線以截距確定常數，帶狀區域的 x+y 介於兩常數，實線為含等號。",extra
    if n==12112:
        a,b=r.randint(2,6),r.randint(2,6)
        extra=svg_plot([((0,b),(a,0))],[(0,0),(a,0),(0,b)],points=[((a,0),str(a)),((0,b),str(b))])
        expr=rf"\frac{{x}}{{{a}}}+\frac{{y}}{{{b}}}"
        return "圖中藍色三角區域包含邊界。下列何者表示該區域？",(rf"\(x\ge0,\ y\ge0,\ {expr}\le1\)",[rf"\(x\ge0,\ y\ge0,\ {expr}\ge1\)",rf"\(x\le0,\ y\ge0,\ {expr}\le1\)",rf"\(x\ge0,\ y\le0,\ {expr}\le1\)"]),"區域在第一象限，斜邊由兩軸截距得到；原點在區域內，取 ≤。",extra
    if n==12113:
        return rf"求 \(0\le x\le {a},\quad y\ge 0,\quad x+y\le {a+b}\) 的可行區域面積。",Q(a*(a+2*b),2),"可行區域為梯形，兩垂直平行邊長是 a+b、b，相距 a。",extra
    if n==12114:
        u=r.randint(1,4);H=u+2*r.randint(1,3)
        vertices=[(u,u),(H,H),(Q(H+u,2),H)]
        vals=[a*p-b*t for p,t in vertices]
        extra=svg_plot([[(-12,-12),(12,12)],[(-12,-24-u),(12,24-u)],[(-12,H),(12,H)]],vertices,limit=H+3)
        return rf"在 \(x\le y,\ y\le {H},\ y\le2x-{u}\) 下，若 \(f(x,y)={a}x-{b}y\) 的最大、最小值分別為 M、m，求 M＋m。",max(vals)+min(vals),"求出可行三角形的三個頂點，再將各點代入目標函數。",extra
    if n in {12115,12116,12125}:
        x0,y0=a,b
        U,V=x0+2*y0,2*x0+y0
        if n==12125:
            text=f"甲、乙兩型屋，每棟地價成本分別為 100、200 萬；建築成本分別為 200、100 萬。地價上限 {U*100} 萬、建築上限 {V*100} 萬。設兩型屋推出整數 x、y 棟。"
        else:
            text=f"每份 A 點心用 1 份麵粉、2 份奶油；每份 B 用 2 份麵粉、1 份奶油。麵粉共 {U} 份、奶油共 {V} 份。設 A、B 產量為 x、y。"
        if n==12116:
            p1,p2=10*c,10*(c+1)
            corners=[(0,0),(Q(V,2),0),(0,Q(U,2)),(x0,y0)]
            return text+f"若每份 A、B 的利潤分別是 {p1}、{p2} 元，產量可取非負實數，求最大利潤。",max(p1*i+p2*j for i,j in corners),"找出可行區域頂點，逐一代入利潤函數。",extra
        opts=lambda U,V,sg1,sg2:rf"\(x,y\ge0,\ x+2y{sg1}{U},\ 2x+y{sg2}{V}\)"
        return text+"哪些限制條件正確？",(opts(U,V,r"\le",r"\le"),[opts(V,U,r"\le",r"\le") if U!=V else opts(U+1,V,r"\le",r"\le"),opts(U,V,r"\ge",r"\le"),opts(U,V,r"\le",r"\ge")]),"每種資源各寫一式，使用量不超過該資源上限。",extra
    if n==12269:
        return rf"設 \(f(x)={a}^x\)、\(g(x)=({latex(Q(1,a))})^x\)。下列何者錯誤？",(f"兩圖形都隨 x 增大而上升",["兩圖形在 y 軸的截距都是 1","兩圖形關於 y 軸對稱",rf"兩函數在橫坐標為 {b} 的地方，函數值互為倒數"]),"底數一大於 1、一小於 1；且 g(x)＝f(−x)。",extra
    if n==12250:
        valid=rf"\(\log_{{{a}}}{b}\)"
        return "以下哪個對數在實數範圍有定義？",(valid,[rf"\(\log_{{1}}{a}\)",rf"\(\log_{{-{b}}}{a}\)",rf"\(\log_{{{c}}}({-a})\)"]),"對數底數須大於 0 且不等於 1，真數須大於 0。",extra
    if n==12257:
        if b+c==b*c:c+=1
        return "下列對數運算何者不正確？",(rf"\(\log_{{{a}}}({b}+{c})=\log_{{{a}}}{b}+\log_{{{a}}}{c}\)",[
                rf"\(\log_{{{a}}}({b}\cdot{c})=\log_{{{a}}}{b}+\log_{{{a}}}{c}\)",
                rf"\(\log_{{{a}}}({b}/{c})=\log_{{{a}}}{b}-\log_{{{a}}}{c}\)",
                rf"\(\log_{{{a}}}({b}^2)=2\log_{{{a}}}{b}\)"]),"乘法可變成對數相加，真數相加不能拆成兩個對數。",extra
    if n==12265:
        a,b=r.sample(range(1,5),2)
        return rf"若 \(\log_{{10}}3\approx0.4771\)、\(\log_{{10}}5\approx0.6990\)，求 \(\log_{{10}}{3**a*5**b}\) 的近似值。",Q(4771*a+6990*b,10000),"將真數分解為 3 和 5 的冪，取對數後做線性組合。",extra
    raise ValueError(n)


def exam_source_tasks(n, r):
    """Seeded versions of existing assessment components shared by Skill practice."""
    a,b,c=r.randint(2,8),r.randint(2,8),r.randint(2,8)
    extra={}
    if n==11644:
        px,py=r.choice([-1,1])*a,r.choice([-1,1])*b
        u,v=r.randint(2,7),r.randint(2,7)
        signs=(u*py-v*px, (u*px+v*py*sqrt(px**2+py**2)/px))
        if 0 in signs:
            return exam_source_tasks(n,r)
        quadrant={(True,True):0,(False,True):1,(False,False):2,(True,False):3}
        correct=quadrant[tuple(bool(x>0) for x in signs)]
        opts=["第一象限","第二象限","第三象限","第四象限"]
        stem=rf"角 \(\theta\) 的終邊通過 \(P({px},{py})\)。點 \(Q({u}\sin\theta-{v}\cos\theta,{u}\cos\theta+{v}\tan\theta)\) 在哪一個象限？"
        return stem,(opts[correct],[v for i,v in enumerate(opts) if i!=correct]),"由終邊點求三角函數值，代入後判斷 Q 兩個座標的正負。",extra
    if n==11665:
        t=r.randint(15,75)
        left,right=r.choice([(5,25),(10,30),(15,20)])
        index=r.randrange(4)
        # Keep 2θ relative to an appropriate multiple of 180 in a monotone arc.
        boundary=t+100 if index in (0,1) else t+36
        center=180 if index in (0,3) else 360
        phase=2*boundary-center
        if index==2:
            lo,hi=boundary+5,boundary+20
        elif index==3:
            lo,hi=boundary-25,boundary-5
        else:
            lo,hi=boundary-left,boundary+right
        opts=["遞減，從正變負","遞增，從負變正","遞增，且全為正","遞減，且全為正"]
        stem=rf"當 \(\theta\) 由 \({lo}^\circ\) 增加到 \({hi}^\circ\)，\(\sin(2\theta{(-phase):+d}^\circ)\) 如何變化？"
        return stem,(opts[index],[v for i,v in enumerate(opts) if i!=index]),"先求 2θ 減去相位後的角度範圍，再用正弦圖形判斷單調性與正負。",extra
    if n==11743:
        dx,dy=r.randint(2,5),r.randint(1,4)
        A=(-dx,-dy); B=(-dx+1,1); C=(0,0)
        starts=[(-dx,-dy-1),(-dx,-dy+1),(-dx+1,-dy),(-dx-1,-dy)]
        offsets=[(dx,dy),(dx,-dy),(dy,-dx),(-dx,dy)]
        pts=[]
        for index,(start,offset) in enumerate(zip(starts,offsets)):
            pts.append((start,add(start,offset),str(index+1)))
        # Give every arrow both diagram and coordinates: overlaps don't obscure the task.
        stem=rf"地圖上 \(A({A[0]},{A[1]})\)、\(B({B[0]},{B[1]})\)、\(C(0,0)\)。哪一段位移等於 \(\overrightarrow{{AB}}+\overrightarrow{{BC}}\)？"
        options=[f"從 {pair(P)} 到 {pair(Q)}" for P,Q,_ in pts]
        return stem,(options[0],options[1:]),"路徑相加可消去中繼點 B，只要比較 A 到 C 的總位移。",extra
    if n==11840:
        sign=r.choice([-1,1]);h=sign*a
        c0=b*b-h*h
        stem=rf"圓 \({latex(x*x+y*y-2*h*x-c0)}+2ty=0\) 的圓心在 \(x\) 軸上。此圓的面積為何？"
        return stem,(tex(b*b*pi),[tex((b-1)**2*pi),tex((b+1)**2*pi),tex((b+2)**2*pi)]),"由圓心的 y 座標得 t＝0，再配方求半徑平方。",extra
    if n==11865:
        h=r.randint(2,5)
        d=r.randint(1,5)
        m=r.choice([1,2,3,4])
        t=h+d
        # At x=t, choose radius squared from distance squared plus offsets.
        adjustments={1:(0,-1),2:(1,-1),3:(1,0),4:(1,4)}[m]
        r1=d*d+adjustments[0]
        r2=t*t+adjustments[1]
        stem=rf"直線 \(x={t}\) 與兩圓 {circ(h,0,r1)}、{circ(0,0,r2)}，合計有幾個不同的交點？"
        return stem,(I(m),[I(i) for i in range(1,5) if i!=m]),"把 x 代入兩個圓的方程，依 y² 的正負判斷交點數，同時檢查是否有重複的交點。",extra
    if n==12054:
        u,v=r.randint(2,5),r.randint(2,5)
        p,q=r.randint(2,6),r.randint(2,6)
        stem=(rf"兩組方程式 \(x+{p}y={a},\ ax+{p*u}y={a*u}\) 與 "
              rf"\({q}x+y={b},\ {q*v}x+by={b*v}\) 都是相依方程組。"
              rf"此處 \(a,b\) 為待求的係數，求 \({c}a-b\)。")
        return stem,I(c*u-v),"相依表示兩式的對應係數與常數同倍數。第一組倍數由 y 的係數決定，第二組由 x 的係數決定。",extra
    if n==12065:
        calorie=(10*a+60,10*b+60);sugar=(c,c+2)
        ok=(r.randint(1,3),r.randint(1,3))
        caps=[sum(x*y for x,y in zip(ok,pair)) for pair in (calorie,sugar)]
        others=[(ok[0]+i,ok[1]+j) for i,j in [(1,0),(0,1),(1,1)]]
        stem=f"每份甲食品含 {calorie[0]} 大卡、糖 {sugar[0]} 克；每份乙食品含 {calorie[1]} 大卡、糖 {sugar[1]} 克。若一餐上限為 {caps[0]} 大卡和糖 {caps[1]} 克，哪個搭配符合兩個限制？"
        return stem,(pair(ok),[pair(item) for item in others]),"按「甲份數、乙份數」的順序，代入熱量及糖量的兩個不等式。",extra
    if n==12096:
        supply=(a+3,b+5)
        demand=(c,r.randint(2,4))
        while sum(demand)>sum(supply):
            demand=(demand[0]-1,demand[1])
        costs=tuple(r.sample(range(2,11),4))
        values=[]
        for i in range(demand[0]+1):
            for j in range(demand[1]+1):
                if i+j<=supply[0] and sum(demand)-i-j<=supply[1]:
                    values.append(10*(i*costs[0]+j*costs[1]+(demand[0]-i)*costs[2]+(demand[1]-j)*costs[3]))
        stem=(f"甲、乙兩倉分別有 {supply[0]}、{supply[1]} 件貨品，要送到東店 {demand[0]} 件、西店 {demand[1]} 件。"
              f"甲倉送東、西店每件分別 {10*costs[0]}、{10*costs[1]} 元，乙倉則分別 {10*costs[2]}、{10*costs[3]} 元。"
              "只運送兩店需要的件數。最低運費是多少元？")
        return stem,I(min(values)),"令甲倉送兩店的件數為 x、y，乙倉補足需求。列出兩倉庫存限制及總運費，求可行的最小值。",extra
    raise ValueError(n)


def generate(skill,kind,source_id,seed,*,shared_seed=None):
    if source_id not in FIXED:
        return None
    r=Random(shared_seed if shared_seed is not None and source_id in {11719,11726,12115,12116} else seed)
    if source_id in {11644,11665,11743,11840,11865,12054,12065,12096}: task=exam_source_tasks
    elif source_id<7000: task=lines_b1
    elif source_id<=11729:task=trig
    elif 11806<=source_id<=11823:task=vectors
    elif source_id<11900:task=circles
    elif source_id<12000:task=sequences
    else:task=algebra
    stem,answer,steps,extra=task(source_id,r)
    if isinstance(answer,tuple):
        answer,wrong=answer
    else:
        jump=Q(1,10) if source_id==12265 else I(max(1,abs(int(answer))//7))
        wrong=[answer+jump*j for j in [-1,1,2,-2] if source_id!=11716 or 0<answer+jump*j<1]
        if source_id==11716:wrong=[answer/2,answer/3,(1+answer)/2,1-answer]
    opts=[answer]+list(dict.fromkeys(t for t in wrong if t!=answer))[:3]
    if len(opts)!=4:raise ValueError(f"invalid distinct options: {source_id}")
    Random(seed).shuffle(opts)
    right="ABCD"[opts.index(answer)]
    return dict(skill_id=skill,problem_type_id=kind,generator_key=f"legacy.chapter_variant.{source_id}",
                component_id=f"legacy_chapter_variant_{source_id}",question_text=stem,
                choices=[{"label":key,"text":v if isinstance(v,str) else tex(v),"value":str(v)} for key,v in zip("ABCD",opts)],
                answer=right,correct_answer=right,answer_type="single_choice",presentation_mode="single_choice",
                answer_contract=dict(answer_type="single_choice",checker_key="choice_label_checker",equivalence_type="choice_label"),
                reference_solution=steps,**extra)
