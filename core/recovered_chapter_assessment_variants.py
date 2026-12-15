"""Seeded variants for assessment IDs recovered from the chapter worksheet bank."""
from random import Random
from math import sin as float_sin, cos as float_cos, pi as float_pi
from html import escape
from urllib.parse import quote

from sympy import Integer as I, Rational as Q, cos, latex, pi, sin, sqrt, symbols, tan


def _math(value):
    return rf"\({latex(value)}\)"


def _plot(a, b, phase):
    points = []
    for t in range(241):
        angle = t * float_pi / 120
        y = a * (float_sin if phase == "sin" else float_cos)(b * angle)
        points.append(f"{45+t*1.35:.2f},{108-y*35:.2f}")
    labels = "".join(f'<text x="29" y="{112-i*35}">{i}</text>' for i in [-2,-1,1,2])
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="430" height="222" viewBox="0 0 430 222">'
           '<rect width="430" height="222" fill="white"/><path d="M45 16V196 M45 108H380" stroke="#374151"/>'
           '<path d="M126 103v10 M207 103v10 M288 103v10 M369 103v10 '
           'M40 38h10 M40 73h10 M40 143h10 M40 178h10" stroke="#374151"/>'
           '<g font-size="13" fill="#111827"><text x="36" y="125">0</text><text x="120" y="128">π/2</text>'
           '<text x="205" y="128">π</text><text x="275" y="128">3π/2</text><text x="365" y="128">2π</text>'
           '<text x="394" y="112">x</text><text x="48" y="15">y</text>' + labels + '</g>'
           '<polyline fill="none" stroke="#1d4ed8" stroke-width="2.6" points="' + escape(" ".join(points)) + '"/></svg>')
    return {"image_base64": "data:image/svg+xml," + quote(svg)}


def _task(kind, r, position=None):
    x = symbols("x")
    a,b,c = (r.randint(2, 9) for _ in range(3))
    if kind == "slope_from_two_points_choice":
        u,v = r.randint(-7,7),r.randint(-7,7)
        y = r.choice([-1, 1])*b
        return f"通過 A({u}, {v}) 與 B({u+a}, {v+y}) 的直線，斜率為何？", Q(y,a), [Q(a,y),Q(-y,a),Q(a+y,a), I(y), Q(y,a)+3], rf"\(\dfrac{{{v+y}-({v})}}{{{u+a}-({u})}}={latex(Q(y,a))}\)", {}
    if kind == "combine_product_and_scaled_polynomial_choice":
        f,g,h=x+a,b*x+c,c*x+a
        ans=(f*g+b*h).expand()
        return rf"若 \(f(x)={latex(f)}\)、\(g(x)={latex(g)}\)、\(h(x)={latex(h)}\)，求 \(f(x)g(x)+{b}h(x)\)。", ans, [(f*g+h).expand(), (f*g-b*h).expand(), (f+g+b*h).expand()], "先用分配律展開乘積，再加上第三項並合併同類項。", {}
    if kind == "compute_sector_area_from_given_angle_choice":
        n=r.choice([3,4,5,6,8,9,12])
        angle=rf"{360//n}^\circ" if position==1 or position is None and r.randrange(2) else latex(2*pi/n)
        ans=I(a)**2*pi/n
        return rf"半徑 \( {a} \) 公分、圓心角 \( {angle} \) 的扇形，面積是多少平方公分？", ans, [ans/2,ans*2,a*pi/n,ans*(a+2)], "扇形面積是整個圓的面積乘上圓心角占整周的比例。", {}
    if kind == "solve_radius_from_sector_area_choice":
        n=r.choice([3,4,5,6,8,9,12])
        area=I(a)**2*pi/n
        return rf"扇形的圓心角為 \( {360//n}^\circ \)，面積為 \( {latex(area)} \) 平方公分。半徑是多少公分？", I(a), [I(a)+1,I(a)*2,I(a)**2,I(a)+3], "用扇形面積除以圓心角占整周的比例，再除以 π，得到半徑平方。", {}
    if kind == "largest_negative_coterminal_angle_choice":
        offset=r.choice([15,40,60,75,110,145,200,280])
        angle=360*a+offset
        ans=I(offset-360)
        return rf"\( {angle}^\circ \) 的最大負同界角是多少度？", ans, [ans-360,-I(offset),I(offset)], "先化到 0°～360°，再減去一周。", {}
    if kind == "right_triangle_trig_value_expression_choice":
        p,q,h=r.choice([(3,4,5),(5,12,13),(8,15,17),(7,24,25)])
        return rf"直角三角形中，銳角 \(\theta\) 的對邊長為 {p}，鄰邊長為 {q}。求 \({a}\sin\theta\cos\theta\)。", Q(a*p*q,h*h), [Q(a*p,h),Q(p*q,h*h),Q(a*q,h)], "用畢氏定理求斜邊，再將對邊／斜邊與鄰邊／斜邊相乘。", {}
    if kind == "evaluate_exact_special_angle_expression_choice":
        ans=Q(a,2)+b+Q(c,2)
        return rf"求 \( {a}\cos 60^\circ + {b}\sqrt{{3}}\tan 30^\circ + {c}\sin^2 45^\circ \) 的值。", ans, [ans+1,ans-1,ans+2], r"代入 \(\cos 60^\circ=\frac{1}{2}\)、\(\tan 30^\circ=\frac{1}{\sqrt{3}}\)、\(\sin^2 45^\circ=\frac{1}{2}\)。", {}
    if kind == "opposite_trig_binomial_square_choice":
        d=Q(a,a+b)
        ans=2-d*d
        return rf"若 \(\sin\theta-\cos\theta={latex(d)}\)，求 \((\sin\theta+\cos\theta)^2\)。", ans, [1-d*d,1+d*d,2+d*d], "兩個平方相加為 2(sin²θ＋cos²θ)＝2。", {}
    if kind in {"solve_right_triangle_projection_choice","solve_horizontal_length_with_tangent_choice"}:
        deg=r.choice([30,45,60])
        if kind.startswith("solve_right"):
            stem=rf"一把長 {a} 公尺的梯子靠著垂直的牆，與水平地面夾角為 \( {deg}^\circ \)。梯頂離地幾公尺？"
            ans=a*sin(deg*pi/180)
        else:
            stem=rf"直角三角形 ABC 中，\(\angle C=90^\circ\)、\(\angle B={deg}^\circ\)，且 BC＝{a} 公尺。AC 長多少公尺？"
            ans=a*tan(deg*pi/180)
        return stem,ans,[ans/2,ans*2,ans+1], "梯頂高度＝梯長乘以正弦。" if kind.startswith("solve_right") else "AC 是對邊，BC 是鄰邊，所以 AC＝BC·tan B。", {}
    if kind == "identify_quadrant_from_trig_signs_choice":
        i=r.randrange(4)
        s,t=[("> ","> "),("> ","< "),("< ","> "),("< ","< ")][i]
        return rf"若 \(\sin\theta {s}0\)、\(\tan\theta {t}0\)，則 \(\theta\) 位於哪一象限？", I(i+1), [I(k) for k in range(1,5)], "正弦的符號由 y 座標決定，正切的符號由 y/x 決定。", {}
    if kind in {"evaluate_expression_from_given_ratio_and_quadrant_choice","evaluate_linear_trig_from_given_ratio_choice"}:
        p,q,h=r.choice([(3,4,5),(5,12,13),(8,15,17),(7,24,25)])
        if kind.startswith("evaluate_expression"):
            ans=-Q(q+h,p)
            return rf"若 \(-\frac{{\pi}}{{2}}<\theta<0\) 且 \(\tan\theta=-{latex(Q(p,q))}\)，求 \(\frac{{\cos\theta+1}}{{\sin\theta}}\)。", ans, [-ans, ans+1, ans-1], "第四象限正弦為負、餘弦為正；用畢氏定理求兩者後代入。", {}
        ans=Q(a*p-b*q,h)
        return rf"若 \(\tan\theta=-{latex(Q(p,q))}\) 且 \(\sin\theta>0\)，求 \( {a}\sin\theta+{b}\cos\theta \)。", ans, [-ans, ans+1, ans-1, ans+2], "第二象限正弦為正、餘弦為負；用畢氏定理求兩者後代入。", {}
    if kind == "evaluate_reciprocal_sum_from_trig_sum_choice":
        d=r.choice([Q(1,2),Q(2,3),Q(3,4),sqrt(2)/3,sqrt(3)/2])
        ans=(2*d/(d*d-1)).simplify()
        return rf"若 \(\sin\theta+\cos\theta={latex(d)}\)，求 \(\frac{{1}}{{\sin\theta}}+\frac{{1}}{{\cos\theta}}\)。", ans, [-ans,ans/2,ans*2], "先平方求出 sinθ·cosθ，再將兩個倒數通分。", {}
    if kind == "reduce_periodic_special_angles_choice":
        if position==15 or position is None and r.randrange(2):
            u=r.choice([60,120,240,300])+360*a
            v=r.choice([30,150,210,330])-360*b
            w=r.choice([30,-30])+180*c
            ans=(cos(u*pi/180)+sin(v*pi/180)*sqrt(3)*tan(w*pi/180)).simplify()
            return rf"求 \(\cos {u}^\circ + \sin({v}^\circ)\sqrt{{3}}\tan({w}^\circ)\) 的值。",ans,[ans-1,ans+1,ans+2],"先用正弦與餘弦的 360°、正切的 180° 週期化簡角度，再計算。",{}
        u=r.choice([30,150,210,330])+360*a
        v=r.choice([60,120,240,300])-360*b
        ans=sin(u*pi/180)+cos(v*pi/180)
        return rf"求 \(\sin {u}^\circ +\cos({v}^\circ)\) 的值。", ans, [ans-1,ans+1,ans+2], "各角度加減 360° 的整數倍，化成常用角再代入。", {}
    if kind == "identify_sine_from_plot_period_amplitude_choice":
        a,b,phase=r.randint(1,2),r.randint(1,2),r.choice(["sin","cos"])
        options=[(j,k,s) for j,k,s in [(a,b,phase),(a,b,"cos" if phase=="sin" else "sin"),(3-a,b,phase),(a,3-b,phase)]]
        fmt=lambda pair: rf"\(y={'' if pair[0]==1 else pair[0]}\{pair[2]}({'' if pair[1]==1 else pair[1]}x)\)"
        return "下圖是哪個函數的圖形？",fmt(options[0]),list(map(fmt,options[1:])),"由波峰高度讀振幅，由相鄰波峰距離讀週期，再看 x＝0 時的函數值。",_plot(a,b,phase)
    if kind == "count_sine_horizontal_intersections_choice":
        n=r.randint(1,3); shift=r.randint(-4,4); amplitude=r.randint(2,5)
        return rf"在 \(0\le x\le {latex(2*n*pi)}\) 內，\(y={amplitude}\sin x+({shift})\) 與 \(y={shift}\)、\(y={shift+1}\) 的交點個數依序為何？", f"{2*n+1}、{2*n}",[f"{2*n}、{2*n}",f"{2*n+1}、{2*n+1}",f"{2*n}、{2*n+1}"],"第一條線對應 sin x＝0，兩端點都計；第二條線在每個完整週期內相交兩次。",{}
    if kind == "classify_trig_equation_feasibility_choice":
        invalid=rf"\(\cos x=-{latex(Q(a+b,b))}\)"
        return "下列哪個方程式沒有實數解？",invalid,[rf"\(\sin x={latex(Q(a,a+b))}\)",rf"\(\cos x={latex(Q(b,a+b))}\)",rf"\(\tan x={c}\)"],"正弦、餘弦值只在 [−1,1]；正切可以取任何實數。",{}
    if kind == "compose_trig_period_lengths_choice":
        n=r.randint(1,6)
        ans=(Q(2,a)+Q(n,b))*pi
        return rf"\(y=\sin({a}x)\) 的最小正週期為 p，\(y={c}\tan({b}x)\) 的最小正週期為 q。求 \(p+{n}q\)。",ans,[ans+pi,ans+2*pi,ans/2],"sin(ax) 的週期為 2π/a；tan(bx) 的週期為 π/b。",{}
    if kind == "solve_trig_value_quadratic_constraint_choice":
        p,q=r.sample(range(2,10),2)
        return rf"若 \(\tan^2\theta-{p+q}\tan\theta+{p*q}=0\)，求所有可能的 \(\tan\theta\)。",f"可能值：{p} 或 {q}",[f"可能值：{p}",f"可能值：{-p} 或 {-q}",f"可能值：{p} 或 {-q}"],rf"令 \(t=\tan\theta\)，將多項式因式分解為 \((t-{p})(t-{q})\)。",{}
    return None


def generate(skill_id, kind, seed, *, position=None):
    r=Random(seed)
    task=_task(kind,r,position)
    if task is None:
        return None
    stem,answer,wrong,steps,extra=task
    options=list(dict.fromkeys([answer,*wrong]))[:4]
    if len(options)!=4:
        raise ValueError(f"non-distinct choices: {kind}")
    r.shuffle(options)
    label="ABCD"[options.index(answer)]
    return {"skill_id":skill_id,"problem_type_id":kind,"generator_key":f"recovered.assessment.{kind}",
            "component_id":f"recovered_assessment_{kind}", "question_text":stem,
            "choices":[{"key":k,"label":k,"text":v if isinstance(v,str) else _math(v),"value":str(v)} for k,v in zip("ABCD",options)],
            "answer":label,"correct_answer":label,"answer_type":"single_choice",
            "answer_input_type":"single_choice","presentation_mode":"single_choice",
            "answer_contract":{"answer_type":"single_choice","checker_key":"choice_label_checker",
                               "equivalence_type":"choice_label","presentation_mode":"single_choice"},
            "reference_solution":steps, **extra}
