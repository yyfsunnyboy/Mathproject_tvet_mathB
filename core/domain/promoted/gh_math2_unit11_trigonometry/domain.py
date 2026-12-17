
import random
from decimal import Decimal,ROUND_HALF_UP
import sympy as S
KEY="general_high.trigonometry_generalized_angles"
O=("quadrant_of_angles","trig_ratios_from_point","rectangular_polar_conversion","calculator_trig_rounding")
B={"gh_GeneralizedAngle":O[:1],"gh_TrigonometricRatiosOfGeneralizedAngles":(O[1],O[3]),"gh_ConversionBetweenRectangularAndPolarCoordinates":O[2:3]}
O+=("exact_positive_reference_angle","exact_negative_reference_angle","trig_axis_values","quadrant_from_sign_pair","remaining_trig_ratios")
B["gh_TrigonometricRatiosOfGeneralizedAngles"]+=O[4:]
BATCH2={
 "例題4":(O[4],[120]),"例題5":(O[5],[-150]),"例題6":(O[6],[90]),
 "隨堂練習11":(O[7],[["sin","<","cos",">"],["tan",">","cos","<"]]),
 "例題9":(O[8],[4,"cos",4,5]),
}
O+=("exact_revolution_reduction","exact_trig_conversion","compare_sine_with_ties","coterminal_true_false","trig_periodicity_true_false","trig_parity_true_false")
B["gh_GeneralizedAngle"]+=(O[12],)
B["gh_TrigonometricRatiosOfGeneralizedAngles"]+=O[9:11]
B["gh_ConversionFormulasForTrigonometricRatios"]=O[11:12]+O[13:15]
BATCH3={
 "例題7":(O[9],[["sin",420],["cos",-330],["tan",765]]),
 "例題10":(O[10],[["sin",150],["cos",210],["tan",-45],["cos",660]]),
 "例題11":(O[11],[50,140,440]),
 "11習題 觀念澄清1":(O[12],[90,-90]),
 "11習題 觀念澄清4":(O[13],[361,1]),
 "11習題 觀念澄清5":(O[14],[20,-1]),
 "11習題 基礎題8":(O[2],[4,210,-2,"-2*sqrt(3)"]),
}
O+=("two_points_trig_ratios","cosine_from_sine_and_quadrant","quadrant_statement","quadrant_from_signs_statement","shifted_ratios_from_known_sine","cosine_parameter_reference_angle")
B["gh_GeneralizedAngle"]+=O[15:19]  # Isolated source ownership for Q1/Q3; curricular placement pending review.
B["gh_TrigonometricRatiosOfGeneralizedAngles"]+=O[15:17]+O[19:20]+O[11:12]
B["gh_ConversionFormulasForTrigonometricRatios"]+=O[20:21]
BATCH4={
 "11習題 基礎題1":(O[15],[[-3,2],[-2,-1]]),
 "11習題 基礎題3":(O[16],[2,3,5]),
 "11習題 基礎題7":(O[11],[5,179,370]),
 "11習題 觀念澄清2":(O[17],[-321,4]),
 "11習題 觀念澄清3":(O[18],["sin",">","cos","<",4]),
 "11習題 進階題10":(O[19],[2,5,13]),
 "11習題 進階題11":(O[20],[130,50]),
}
O+=("calculator_sine_cosine_pair","compare_cosine_with_ties","rect_polar_axis_reverse","remaining_trig_given_sine")
B["gh_TrigonometricRatiosOfGeneralizedAngles"]+=O[21:22]+O[24:25]
B["gh_ConversionFormulasForTrigonometricRatios"]+=O[22:23]+O[10:11]
B["gh_ConversionBetweenRectangularAndPolarCoordinates"]+=O[23:24]
BATCH5={
 "隨堂練習6":(O[4],[315]),"隨堂練習7":(O[5],[-60]),
 "隨堂練習9":(O[9],[["sin",390],["cos",-315],["tan",1500]]),
 "隨堂練習12":(O[24],[3,"sin",-1,3]),
 "隨堂練習13":(O[10],[["sin",240],["cos",135],["cos",-60],["sin",690]]),
 "隨堂練習14":(O[22],[50,140,440]),
 "隨堂練習16":(O[23],[8,120,-6,0]),
 "例題8":(O[21],[143,-37]),
}
O+=("coterminal_selection","positive_trig_selection","half_angle_quadrant_set","trig_equality_given_linear_combination","exact_mixed_angle_four","robot_same_command","axis_trig_table")
B["gh_GeneralizedAngle"]+=O[25:27]+O[27:28]+O[30:31]
B["gh_TrigonometricRatiosOfGeneralizedAngles"]+=O[26:27]+O[28:30]+O[31:32]
B["gh_ConversionFormulasForTrigonometricRatios"]+=O[29:30]
BATCH6={
 "隨堂練習2":(O[25],[100,460,-100,260,-620]),
 "11習題 基礎題2":(O[26],[["sin",230],["tan",-170],["cos",-350],["sin",1000]]),
 "11習題 進階題13":(O[27],[3]),
 "11習題 進階題9":(O[28],[3,4,5]),
 "11習題 基礎題4":(O[29],[["sin",225],["cos",-60],["tan",150],["cos",675]]),
 "隨堂練習4":(O[30],[-70,5,70,290,110,-250]),
 "隨堂練習8":(O[31],[0,90,180,270]),
}
O+=("compound_exact_trig_subexpressions","compound_shifted_symbolic_trig","robot_heading_and_two_movements")
B["gh_TrigonometricRatiosOfGeneralizedAngles"]+=O[32:33]
B["gh_ConversionFormulasForTrigonometricRatios"]+=O[32:34]
B["gh_GeneralizedAngle"]+=O[34:35]
BATCH7={
 "隨堂練習5":(O[15],[[-12,5],[-3,-3]]),
 "11習題 基礎題5":(O[32],[90,180,360,330,225,210,120]),
 "11習題 基礎題6":(O[33],[1,1,-1,1]),
 "例題2":(O[34],[-6,6,60,8,-120,3]),
}
SOURCES={"隨堂練習3":(O[0],[-100,120,390,300]),"例題3":(O[1],[4,-3]),"例題13":(O[2],[4,300,-2,-2]),"隨堂練習10":(O[3],[-68])}
def quadrant(a):
 assert a%90
 return a%360//90+1

def compute(o,g):
 if o==O[0]:
  assert all(a%90 for a in g)
  return [a%360//90+1 for a in g]
 if o==O[1]:
  x,y=map(S.Integer,g);r=S.sqrt(x*x+y*y);return [y/r,x/r,y/x]
 if o in (O[2],O[23]):
  r,t,x,y=map(S.sympify,g)
  a=S.simplify(S.atan2(y,x)*180/S.pi)%360
  assert a.is_Integer and r>0
  return [r*S.cos(t*S.pi/180),r*S.sin(t*S.pi/180),S.sqrt(x*x+y*y),a]
 if o in O[4:7]:
  t=S.Integer(g[0])*S.pi/180
  return [S.sin(t),S.cos(t),"×" if S.cos(t)==0 else S.tan(t)]
 if o==O[7]:
  signs={1:{"sin":">","cos":">","tan":">"},2:{"sin":">","cos":"<","tan":"<"},
         3:{"sin":"<","cos":"<","tan":">"},4:{"sin":"<","cos":">","tan":"<"}}
  result=[]
  for k,v,h,w in g:
   matches=[n for n,sg in signs.items() if sg[k]==v and sg[h]==w]
   assert len(matches)==1
   result.extend(matches)
  return result
 if o in (O[8],O[24]):
  q,k,n,d=g; given=S.Rational(n,d); other=S.sqrt(1-given**2)
  sg_sin=1 if q in (1,2) else -1
  sg_cos=1 if q in (1,4) else -1
  assert not (q not in (1,2,3,4) or abs(given)>=1 or given==0)
  if k=="cos":
   assert S.sign(given)==sg_cos
   x,y=given,sg_sin*other
  else:
   assert k=="sin" and S.sign(given)==sg_sin
   x,y=sg_cos*other,given
  return [y if k=="cos" else x,y/x]
 if o in O[9:11]:
  return [getattr(S,k)(a*S.pi/180) for k,a in g]
 if o==O[11]:
  # Sign and relative order of sine follow the angle folded into [-90°,90°].
  fold=[90-abs(((a+90)%360)-180) for a in g]
  vals=sorted(set(fold))
  return [1+vals.index(v) for v in fold]
 if o==O[12]:
  return ["A" if (g[0]-g[1])%360==0 else "B"]
 if o==O[13]:
  a,b=g
  return ["A" if (a-b)%360==0 or (a+b-180)%360==0 else "B"]
 if o==O[14]:
  a,sg=g
  return ["A" if sg==1 or a%180==90 else "B"]
 if o==O[15]:
  return [a for xy in g for a in compute(O[1],xy)]
 if o in (O[16],O[19]):
  q,n,d=g;sin=S.Rational(n,d);cos=(1 if q in (1,4) else -1)*S.sqrt(1-sin**2)
  return [cos] if o==O[16] else [-sin,-cos,-sin/cos]
 if o==O[17]: return ["A" if quadrant(g[0])==g[1] else "B"]
 if o==O[18]: return ["A" if compute(O[7],[g[:4]])[0]==g[4] else "B"]
 if o==O[20]:
  assert g[0]+g[1]==180 and 0<g[1]<90
  k=S.Symbol("k")
  return [-k,-S.sqrt(1-k*k)/k]
 if o==O[21]:
  return [Decimal(str(S.N(fn(a*S.pi/180),25))).quantize(Decimal(".1"),rounding=ROUND_HALF_UP) for fn,a in zip((S.sin,S.cos),g)]
 if o==O[22]:
  folded=[min(a%360,(-a)%360) for a in g]
  vals=sorted(set(folded),reverse=True)
  return [1+vals.index(v) for v in folded]
 if o in (O[25],O[30]):
  options=g[(2 if o==O[30] else 1):]
  out=[i for i,v in enumerate(options,1) if (v-g[0])%360==0]
  assert out and (o!=O[30] or len(out)==1)
  return out
 if o==O[26]:
  out=[i for i,(k,t) in enumerate(g,1) if getattr(S,k)(t*S.pi/180)>0]
  assert 0<len(out)<len(g)
  return out
 if o==O[27]:return [1,3] if g[0]<=2 else [2,4]
 if o==O[28]:
  a,b,c=map(S.Integer,g);assert a*a+b*b==c*c and c>0
  return [a/c]
 if o==O[29]: return [getattr(S,k)(t*S.pi/180) for k,t in g]
 if o==O[31]:
  return [v for a in g if a!=90 for v in compute(O[6],[a])]
 if o==O[32]:
  v=[t*S.pi/180 for t in g]
  return [S.simplify(S.sin(v[0])+S.cos(v[1])+S.tan(v[2])),S.simplify(S.sin(v[3])*S.tan(v[4])+S.cos(v[5])*S.tan(v[6]))]
 if o==O[33]:
  k,d,e,f=g
  return [-k,d-e-f]
 if o==O[34]:
  x,y,t,r,u,z=map(S.Integer,g);a=t*S.pi/180;f=(t+u)*S.pi/180
  return [1+(abs(int(x))+int(r)+int(t))%5,r*S.cos(a),r*S.sin(a),r*S.cos(a)+z*S.cos(f),r*S.sin(a)+z*S.sin(f)]
 assert g[0]%180!=90
 return [Decimal(str(S.N(S.tan(g[0]*S.pi/180),25))).quantize(Decimal(".1"),rounding=ROUND_HALF_UP)]
def build(*,seed=None,domain_operation, constraints=None):
 o=domain_operation;b=random.Random(seed)
 if o==O[0]: g=[b.randint(1,89)+b.randrange(-3,6)*90 for i in range(4)]
 elif o==O[1]:g=[b.choice([-7,-5,-3,-2,2,3,4,7]) for i in range(2)]
 elif o==O[2]:g=[b.randint(2,9),b.choice([30,45,120,135,210,225,300,315]),*b.choice([(-2,-2),(-3,3),(5,-5),(2,2),(-6,0),(0,4)])]
 elif o==O[4]:g=[b.choice([120,135,150,210,225,240,300,315,330])]
 elif o==O[5]:g=[-b.choice([30,45,60,120,135,150,210,225,240,300,315,330])]
 elif o==O[6]:g=[90*b.randrange(-8,9)]
 elif o==O[7]:
  def signs_case():
   sg=b.choice([("> ","> ","> "),("> ","< ","< "),("< ","< ","> "),("< ","> ","< ")])
   pair=b.sample([0,1,2],2); names=["sin","cos","tan"]
   return [names[pair[0]],sg[pair[0]].strip(),names[pair[1]],sg[pair[1]].strip()]
  g=[signs_case(),signs_case()]
 elif o in (O[8],O[24]):
  qq=b.randrange(1,5);k=b.choice(["sin","cos"]);n,den=b.choice([(1,3),(3,5),(4,5),(2,5),(5,13),(12,13),(1,4),(7,10)])
  if o==O[24]:k="sin"
  sg=1 if qq in ((1,2) if k=="sin" else (1,4)) else -1
  g=[qq,k,sg*n,den]
 elif o==O[9]:
  g=[["sin",360+b.choice([30,45,60,120,135])],["cos",-360+b.choice([30,45,60,120,135])],["tan",720+b.choice([30,45,60,120,135])]]
 elif o==O[10]:
  g=[["sin",b.choice([120,135,150])],["cos",b.choice([210,225,240])],["tan",-b.choice([30,45,60])],["cos",360+b.choice([300,315,330])]]
 elif o==O[11]:
  a=b.randint(7,79);g=[a,b.choice([180-a,a+5]),360+b.choice([a,a+4,a-3])]
 elif o==O[12]:
  a=b.randint(-450,450);g=[a,a+b.choice([-720,-360,-180,180,360,720])]
 elif o==O[13]:
  a=b.randint(1,145);g=[a+b.choice([360,540,720,900]),a]
 elif o==O[14]:g=[b.randint(1,170),b.choice([-1,1])]
 elif o==O[15]:
  def point():return [b.choice([-5,-4,-3,2,3,4,5]) for i in range(2)]
  a,z=point(),point()
  while a==z:z=point()
  g=[a,z]
 elif o in (O[16],O[19]):
  q=b.randrange(1,5);n,d=b.choice([(1,3),(3,5),(5,13),(12,13),(4,5),(1,2),(4,9)])
  g=[q,n if q<3 else -n,d]
 elif o==O[17]:
  a=b.choice([i for i in range(-720,721) if i%90]); actual=quadrant(a)
  g=[a,b.choice([actual,actual,1+actual%4])]
 elif o==O[18]:
  k,h=b.sample(["sin","cos","tan"],2)
  true=b.randrange(1,5);sin=">" if true<3 else "<";cos=">" if true in (1,4) else "<";sg={"sin":sin,"cos":cos,"tan":">" if sin==cos else "<"}
  g=[k,sg[k],h,sg[h],b.choice([true,true,1+true%4])]
 elif o==O[20]:
  a=b.randrange(5,86);g=[180-a,a]
 elif o==O[21]:g=[b.randint(92,175),-b.randint(10,85)]
 elif o==O[22]:
  a=b.randint(7,79);g=[a,b.choice([180-a,a+5]),360+b.choice([a,-a,a+4,a-3])]
 elif o==O[23]:
  x,y=b.choice([(-b.randint(2,9),0),(0,b.randint(2,9)),(0,-b.randint(2,9)),(b.randint(2,9),0)])
  g=[b.randint(2,9),b.choice([30,45,120,135,210,225,300,315]),x,y]
 elif o==O[25]:
  a=b.randint(10,145);values=[a+360,a-720,-a,a+180];b.shuffle(values);g=[a,*values]
 elif o==O[26]:
  g=[["sin",b.choice([210,230,250])],["tan",b.choice([-170,-150,-130])],["cos",b.choice([-350,-335,-315])],["sin",b.choice([1000,980,945])]];b.shuffle(g)
 elif o==O[27]:g=[b.randrange(1,5)]
 elif o==O[28]:
  a,z,c=b.choice([(3,4,5),(5,12,13),(8,15,17),(7,24,25),(9,40,41),(20,21,29)])
  if b.choice([True,False]):a,z=z,a
  g=[a*b.choice([-1,1]),z*b.choice([-1,1]),c]
 elif o==O[29]:g=[["sin",b.choice([210,225,240])],["cos",-b.choice([30,45,60])],["tan",b.choice([120,135,150])],["cos",360+b.choice([300,315,330])]]
 elif o==O[30]:
  a=-b.randint(10,145);options=[-a,a+360,a+180,a-180];b.shuffle(options);g=[a,b.randint(2,12),*options]
 elif o==O[31]:
  order=[0,180,270];b.shuffle(order);g=order[:1]+[90]+order[1:]
 elif o==O[32]:
  g=[b.choice([0,90,180,270]),b.choice([0,90,180,270]),b.choice([0,180,360]),b.choice([30,150,210,330]),b.choice([45,135,225,315]),b.choice([30,150,210,330]),b.choice([60,120,240,300])]
 elif o==O[33]:g=[b.choice([-3,-2,-1,1,2,3]) for _ in range(4)]
 elif o==O[34]:
  a=b.randint(2,9);x,y=b.choice([(-a,a),(a,-a),(-a,-a),(a,a)])
  t,u=b.choice([(60,-120),(45,90),(30,-60),(120,-60),(135,-90),(150,60)])
  g=[x,y,t,b.randint(3,10),u,b.randint(2,7)]
 else:g=[b.choice([i for i in range(-84,85) if i not in range(-5,6)])]
 if seed==0:g=(constraints or {}).get("u11_source_givens",g)
 return {"domain_operation":o,"givens":g,"answer":list(map(str,compute(o,g))),"validation_facts":{"domain_operation":o}}
def validate(m):return m["answer"]==list(map(str,compute(m["domain_operation"],m["givens"])))
def adapt(m,*,domain_operation,**kw):
 o,g,a=domain_operation,m["givens"],m["answer"]
 if o==O[0]:
  q="各角分別是第幾象限角（填 1–4）？　"+"　".join(f"({i}) "+str(v)+"°" for i,v in enumerate(g,1))
  labels=["第"+str(i)+"個角的象限" for i in range(1,5)];step="先換算到 0° 至 360° 之間的同界角，再看象限。"
 elif o==O[1]:
  q=f"已知 P({g[0]},{g[1]}) 為標準位置角 θ 的終邊上一點，求 sin θ、cos θ、tan θ。"
  labels=["sin θ","cos θ","tan θ"];step="先算 r=√(x²+y²)，再算 y/r、x/r、y/x。"
 elif o in (O[2],O[23]):
  q=f"(1) 已知 P 的極坐標為 [{g[0]}, {g[1]}°]，求其直角坐標。\n(2) 已知 Q 的直角坐標為 ({g[2]},{g[3]})，求其極坐標（角度 0° ≤ θ < 360°）。"
  labels=["P 的 x","P 的 y","Q 的 r","Q 的角度（度）"];step="正向用 r cosθ、r sinθ，反向先求半徑，再用象限決定方向。"
 elif o in O[4:7]:
  t=g[0]
  q=f"利用廣義角三角比的定義，求 sin({t}°)、cos({t}°)、tan({t}°) 的精確值。"
  if o==O[6]:q+="正切沒有定義時請填「未定義」。"
  labels=["sin","cos","tan"];step="利用終邊坐標和單位圓：正弦為 y，餘弦為 x，正切為 y/x；x=0 時正切未定義。"
 elif o==O[7]:
  q="依據三角比的符號判斷各 θ 位於哪個象限（填 1～4）：\n"+"　".join(f"({i}) {k} θ {v} 0 且 {h} θ {w} 0" for i,(k,v,h,w) in enumerate(g,1))
  labels=["(1) 象限","(2) 象限"];step="正弦看 y，餘弦看 x，正切看 y/x 的符號；兩個條件一起縮小到唯一象限。"
 elif o in (O[8],O[24]):
  quad,k,n,den=g;target="sin" if k=="cos" else "cos"
  q=f"已知 θ 是第 {quad} 象限角，且 {k} θ = {n}/{den}，求 {target} θ 和 tan θ 的精確值。"
  labels=[target+" θ","tan θ"];step="由 sin² θ + cos² θ = 1 求另一個比值的大小，用象限決定正負，再求 sin θ / cos θ。"
 elif o in O[9:11]:
  q="求下列各三角比的精確值："+"　".join(f"({i}) {k}({t}°)" for i,(k,t) in enumerate(g,1))
  labels=[f"({i})" for i in range(1,len(g)+1)]
  step="先將角換成同界角，再依象限決定正負，用參考角求精確值。"
 elif o in (O[11],O[22]):
  k="sin" if o==O[11] else "cos"
  q=f"比較 a={k} {g[0]}°、b={k} {g[1]}°、c={k} {g[2]}° 的大小。依 a、b、c 各填名次：最小填 1；相等同名次，下一種大小用下一個整數。"
  labels=["a 的名次","b 的名次","c 的名次"]
  step="先化同界角，再利用 sin(180°−θ)=sin θ 將角化到 −90° 到 90° 的單調區間比較。" if o==O[11] else "用 cos 的同界、偶性把角化至 0°–180°，角愈大餘弦愈小。"
 elif o in O[12:15]:
  if o==O[12]: q=f"判斷敘述對錯：{g[0]}° 是 {g[1]}° 的同界角。";step="兩角之差是 360° 的整數倍才是同界角。"
  elif o==O[13]: q=f"判斷敘述對錯：sin({g[0]}°) = sin({g[1]}°)。";step="先移除整圈，必要時用補角與正弦的對稱關係。"
  else:
   prefix="−" if g[1]<0 else ""
   q=f"判斷敘述對錯：cos(−{g[0]}°) = {prefix}cos({g[0]}°)。";step="餘弦為偶函數，cos(−θ)=cos θ；若右邊多負號，只有餘弦為零才成立。"
  labels=["對錯"]
 elif o==O[15]:
  q="各組已知一點在標準位置角 θ 的終邊上，分別求 sin θ、cos θ、tan θ：\n"+"　".join(f"({i}) P({x},{y})" for i,(x,y) in enumerate(g,1))
  labels=[f"({i}) {k} θ" for i in (1,2) for k in ("sin","cos","tan")];step="對每個點各自算 r=√(x²+y²)，三角比分別為 y/r、x/r、y/x。"
 elif o==O[16]:
  q=f"已知 θ 是第 {g[0]} 象限角，且 sin θ = {g[1]}/{g[2]}，求 cos θ 的精確值。"
  labels=["cos θ"];step="cos² θ = 1−sin² θ，開方後以象限決定符號。"
 elif o==O[17]:
  q=f"判斷敘述對錯：{g[0]}° 是第 {g[1]} 象限角。";labels=["對錯"];step="先換非負同界角再定位象限。"
 elif o==O[18]:
  k,sg,h,sh,claim=g
  q=f"判斷敘述對錯：若 {k} θ {sg} 0 且 {h} θ {sh} 0，則 θ 為第 {claim} 象限角。";labels=["對錯"];step="先由兩個符號確定 x、y 的正負，再核對象限。"
 elif o==O[19]:
  q=f"已知 θ 是第 {g[0]} 象限角，且 sin θ = {g[1]}/{g[2]}，求 (1) sin(180°+θ)、(2) cos(180°−θ)、(3) tan(−θ) 的精確值。"
  labels=["(1)","(2)","(3)"];step="先由象限與 sin 求 cos，再用 sin(180°+θ)=−sinθ、cos(180°−θ)=−cosθ、tan(−θ)=−tanθ。"
 elif o==O[20]:
  q=f"設 cos(−{g[0]}°)=k，將 (1) cos {g[1]}°、(2) tan {g[1]}° 的值用 k 表示。"
  labels=["(1) cos","(2) tan"];step="先用餘弦偶性和補角式得 cos(銳角)=−k，正弦取正根，再以 sin/cos 求正切。"
 elif o==O[21]:
  q=f"求 sin({g[0]}°) 及 cos({g[1]}°) 的值。（各四捨五入到小數點以下第 1 位）";labels=["sin","cos"];step="分別用計算機 DEG 模式計算，再將各值四捨五入到小數點下一位。"
 elif o==O[25]:
  q=f"選出 {g[0]}° 的所有同界角（填選項編號，用逗號分隔）。"+"　".join(f"({i}) {v}°" for i,v in enumerate(g[1:],1))
  labels=["選項"];step="選項角減去指定角；差為 360° 的整數倍者皆選。"
 elif o==O[26]:
  q="選出下列所有正數（填選項編號，用逗號分隔）：　"+"　".join(f"({i}) {k}({t}°)" for i,(k,t) in enumerate(g,1))
  labels=["選項"];step="先減去整周角，判定象限，再依正弦、餘弦或正切的符號選出正數。"
 elif o==O[27]:
  q=f"若 θ 為第 {g[0]} 象限角，且不限於一圈內，θ/2 可能位於哪些象限？（填 1～4，以逗號分隔。）"
  labels=["象限"];step="寫成 θ=α+360°k；除以 2 得 α/2+180°k，k 的奇偶給相對的兩個象限。"
 elif o==O[28]:
  aa,b,c=g
  q=f"已知 ({aa})sin θ + ({b})cos θ = {c}，求 sin θ 的精確值。"
  labels=["sin θ"];step=f"由柯西不等式，上界為 √(({aa})²+({b})²)={c}。取等號時 (sin θ,cos θ) 與 ({aa},{b}) 同向且長度為 1。"
 elif o==O[29]:
  q="求下列各值（填精確比值）：　"+"　".join(f"({i}) {k}({t}°)" for i,(k,t) in enumerate(g,1))
  labels=[f"({i})" for i in range(1,5)];step="將角化成同界角，依象限決定符號並套用參考角的精確值。"
 elif o==O[30]:
  angle,r,*choices=g
  q=f"機器人收到 [θ,r] 後先依有號角 θ 旋轉（正角逆時針），再沿面向前進 r。下列哪個指令與 [{angle}°,{r}] 的移動結果相同？"
  labels=["指令"];step="移動長度相同，旋轉到同一朝向即可；角度差必須為 360° 的整數倍。"
 elif o==O[31]:
  q="求各象限角的三角比，按角度順序各填 sin、cos、tan。90° 已填：sin=1、cos=0、tan 未定義；其他三組若正切未定義請填「未定義」。\n角度順序："+"、".join(str(v)+"°" for v in g)
  labels=[f"{fn} {v}°" for v in g if v!=90 for fn in ("sin","cos","tan")];step="用單位圓四個軸點求 y、x、y/x；x=0 時正切未定義。"
 elif o==O[32]:
  a0,b,c,d,e,f,h=g
  q=f"化簡下列各式，填精確值。\n(1) sin {a0}° + cos {b}° + tan {c}°。\n(2) sin {d}° × tan {e}° + cos {f}° × tan {h}°。";labels=["(1)","(2)"];step="第一式先算軸角；第二式先算參考角三角比再完成乘加。"
 elif o==O[33]:
  k,d,e,f=g
  q=f"設 θ 不是象限角，化簡下列各式。\n(1) ({k})[sin(180°−θ) sin(−θ) + cos(180°+θ) cos(−θ)]。\n(2) ({d})[sin(−θ)/sin(180°+θ)] + ({e})[tan(180°−θ)/tan(180°+θ)] + ({f})[cos(360°−θ)/cos(180°−θ)]。";labels=["(1)","(2)"];step="先用偶奇、補角與週期。第一括號為 −sin² θ−cos² θ=−1；第二小題三個比依序為 1、−1、−1。"
 elif o==O[34]:
  x,y,t,r,u,z=g
  alpha=int(S.atan2(y,x)*180/S.pi);mag=f"{abs(x)}\u221a2"  # All targets have |x| = |y|.
  dirs=[ang for ang in (45,135,-45,-135) if ang!=alpha]
  commands=[(dirs[0],mag),(dirs[1],mag),(dirs[2],mag),(alpha,"-"+mag)]
  commands.insert(int(a[0])-1,(alpha,mag))
  q=f"機器人原在原點、面向 x 軸正向。指令 [θ,r]（r≥0）表示先按 θ 旋轉（逆時針為正），再沿面向前進 r。每個小題從原點開始，除 (3) 接續 (2) 外。\n(1) 使機器人抵達 P({x},{y})，選出正確指令（填編號）："+"　".join(f"({j}) [{v}°,{w}]" for j,(v,w) in enumerate(commands,1))+f"。\n(2) 輸入 [{t}°,{r}] 後，求 A 的直角坐標。\n(3) 接著再輸入 [{u}°,{z}]，求 B 的直角坐標。"
  labels=["(1) 指令編號","(2) A 的 x","(2) A 的 y","(3) B 的 x","(3) B 的 y"]
  step="第 (1) 題由目標點算方向及距離；第 (2) 題用第一次旋轉的方向求位移；第 (3) 題先把第二次旋轉累加到面向角，再把第二段位移加到 A。"
 else:
  q=f"求 tan({g[0]}°) 的值。（四捨五入到小數點以下第 1 位）"
  labels=["值"];step="以 DEG 模式求正切，再取小數點以下一位。"
 tf=o in O[12:15] or o in O[17:19]
 set_answer=o in (O[25],O[26],O[27])
 multi=len(a)>1 and not set_answer and o!=O[30]
 typ,mode,ch,eq=("multi_part","multiple_inputs","multi_part_answer_checker","multi_part_answer") if multi else ("rational","short_answer","rational_checker","rational_equivalent")
 if o==O[16]:typ,mode,ch,eq="numeric_or_radical","short_answer","expression_checker","algebraic_equivalent"
 if tf:typ,mode,ch,eq="single_choice","single_choice","choice_label_checker","choice_label"
 choices=[{"label":"A","value":"○（對）"},{"label":"B","value":"×（錯）"}] if tf else []
 if set_answer:typ,mode,ch,eq="solution_set","short_answer","solution_set_checker","unordered_solution_set"
 if o==O[30]:
  typ,mode,ch,eq="single_choice","single_choice","choice_label_checker","choice_label"
  choices=[{"label":chr(65+i),"value":f"[{x}°,{g[1]}]"} for i,x in enumerate(g[2:])]
  a=[chr(64+int(a[0]))]
 c=dict(presentation_mode=mode,answer_type=typ,checker=ch,checker_key=ch,equivalence=eq,equivalence_type=eq,answer_equivalence=eq)
 if set_answer:c.update(solution_members="numbered_selection",selection_count=4)
 a=["未定義" if v=="×" else v for v in a]
 if multi:c["parts"]=[dict(key=f"part_{i}",label=l,prompt=l,answer_type="text" if v=="未定義" else ("expression" if o==O[20] else "numeric_or_radical"),checker="text_checker" if v=="未定義" else "expression_checker",checker_key="text_checker" if v=="未定義" else "expression_checker",equivalence_type="exact_text" if v=="未定義" else "algebraic_equivalent",expected_answer=v) for i,(l,v) in enumerate(zip(labels,a),1)]
 ans={p["key"]:p["expected_answer"] for p in c["parts"]} if multi else a if set_answer else a[0]
 return dict(question_text=q,question=q,answer=ans,correct_answer=ans,display_answer="、".join(a),answer_type=typ,presentation_mode=mode,answer_contract=c,explanation_steps=[step,"答案："+(("○" if a[0]=="A" else "×") if tf else "、".join(a))],problem_type_id=o,domain_operation=o,fixed_domain_key=KEY,choices=choices,options=choices,math_core={"givens":g,"target":a,"validation_facts":m["validation_facts"]})
def register():
 from core.registry.promoted_capability_store import apply_promoted_entry
 apply_promoted_entry(KEY,dict(capabilities=list(O),domain_module=__name__,entrypoint="build",registry_revision="isolated-u11",
   skill_bindings={k:dict(allowed_operations=list(v),default_curriculum_profile="general_high") for k,v in B.items()},
   operations={op:dict(provided_capabilities=[op],handler="build",validator="validate",payload_adapter=__name__+".adapt",checker_keys=["rational_checker","expression_checker","multi_part_answer_checker","text_checker","choice_label_checker","solution_set_checker"],runtime_contract="u11_exact_v1",supported_answer_types=["rational","multi_part","expression","numeric_or_radical","text","single_choice","choice_label","solution_set"],supported_presentation_modes=["short_answer","multiple_inputs","single_choice"]) for op in O}))

# Unapproved next revision, kept outside the reviewed bundle.
GEO=("polar_plot_read_ab","polar_plot_read_cd","obtuse_projection_diagram")
SOURCE_VISUAL={2101283:(GEO[0],[[3,90],[2,225],[2,45],[3,180]]),
               2101291:(GEO[1],[[3,90],[2,225],[2,45],[3,180]]),
               2101280:(GEO[2],[3,5,4,0,1,2,3])}
O+=GEO
B["gh_ConversionBetweenRectangularAndPolarCoordinates"]+=GEO[:2]
B["gh_TrigonometricRatiosOfGeneralizedAngles"]+=GEO[2:]
_old_build,_old_validate,_old_adapt=build,validate,adapt
def build(seed=0, *, domain_operation, constraints=None, **kwargs):
 import math, random
 o=domain_operation
 if o not in GEO:
  return _old_build(seed=seed,domain_operation=o,constraints=constraints,**kwargs)
 ran=random.Random(seed)
 g=([ran.randint(2,4),ran.randint(2,4),ran.randint(2,4),*ran.sample(range(4),4)] if o==GEO[2]
      else [[ran.randint(1,3),i] for i in ran.sample(range(0,360,45),4)])
 if seed==0:g=(constraints or {}).get("u11_source_givens",g)
 a=( [str(j) for j,i in enumerate(g[3:],1) if i!=2] if o==GEO[2]
      else [str(v) for pair in (g[:2] if o==GEO[0] else g[2:]) for v in pair])
 return dict(domain_operation=o,givens=g,answer=a,validation_facts={"domain_operation":o})
def validate(m):
 o=m["domain_operation"];g=m["givens"]
 if o not in GEO:return _old_validate(m)
 if o==GEO[2]:
  return len(g)==7 and all(type(v) is int and v>0 for v in g[:3]) and sorted(g[3:])==list(range(4)) and m["answer"]==[str(j) for j,i in enumerate(g[3:],1) if i!=2]
 return len(g)==4 and len({t for r,t in g})==4 and all(1<=r<=3 and t in range(0,360,45) for r,t in g) and m["answer"]==[str(v) for pair in (g[:2] if o==GEO[0] else g[2:]) for v in pair]
def adapt(m,*,domain_operation,**kw):
 import math
 o,g,a=domain_operation,m["givens"],m["answer"]
 if o not in GEO:return _old_adapt(m,domain_operation=o,**kw)
 def polar(r,t):return [round(r*math.cos(math.radians(t)),7),round(r*math.sin(math.radians(t)),7)]
 def point(label,xy):return dict(label=label,x=xy[0],y=xy[1])
 def seg(p,q,**opts):return dict(through_points=[p,q],extend=False,**opts)
 if o==GEO[2]:
  u,c,h=g[:3];coords=dict(D=[0,0],A=[u,0],B=[u+c,0],C=[0,h])
  visual=dict(kind="coordinate_plane",x_range=[-1,u+c+1],y_range=[-1,h+1],render_explicit_line_styles=True,show_grid=False,show_cartesian_axes=False,
    points=[point(*i) for i in coords.items()],lines=[seg(*i) for i in (("C","A"),("C","B"),("A","B"))]+[seg("D","C",style="dashed"),seg("D","A",style="dashed"),seg([0,.32],[.32,.32]),seg([.32,.32],[.32,0])])
  expr=["CD = a sin B","CD = b sin A","AD = b cos A","c = a cos B + b cos A"]
  q="如圖，△ABC 的 ∠A 為鈍角，D 在 BA 的延長線上，CD ⟂ BD，BC=a、AC=b、AB=c。選出所有正確的選項（填選項編號，以逗號分隔）。"+"　".join(f"({j}) {expr[i]}" for j,i in enumerate(g[3:],1))
  c=dict(answer_type="solution_set",checker="solution_set_checker",checker_key="solution_set_checker",answer_equivalence="unordered_solution_set",solution_members="numbered_selection",selection_count=4)
  mode="short_answer";ans=a;step="由直角三角形 BCD，CD=a sin B、BD=a cos B。又 ∠CAD=180°−A，故 CD=b sin A、AD=−b cos A，且 AB=BD−AD。"
 else:
  letters="AB" if o==GEO[0] else "CD";mode="multiple_inputs"
  visual=dict(kind="coordinate_plane",x_range=[-4.4,4.4],y_range=[-4.4,4.4],show_grid=False,show_cartesian_axes=False,
    points=[point(name,polar(r,t)) for name,(r,t) in zip("ABCD",g)]+[{**point(f"{t}°",polar(3.9,t)),"label_only":True} for t in range(0,360,45)]+[{**point(str(r),polar(r,338)),"label_only":True} for r in range(1,4)],
    circles=[dict(h=0,k=0,r=r,show_center=False) for r in range(1,4)],lines=[seg([0,0],polar(3.3,t),style="dashed") for t in range(0,360,45)])
  q=f"觀察極坐標圖，寫出 {letters[0]}、{letters[1]} 兩點的極坐標 [r, θ]，其中 0° ≤ θ < 360°。"
  names=[f"{n} 的 {x}" for n in letters for x in ("半徑 r","角度 θ（填度數）")]
  c=dict(answer_type="multi_part",checker="multi_part_answer_checker",checker_key="multi_part_answer_checker",answer_equivalence="multi_part_answer",parts=[dict(key=f"part_{i}",label=n,prompt=n,answer_type="rational",checker="rational_checker",checker_key="rational_checker",expected_answer=v) for i,(n,v) in enumerate(zip(names,a),1)])
  ans={p["key"]:p["expected_answer"] for p in c["parts"]};step="由同心圓讀出到極點的距離 r，再從 0° 的極軸逆時針讀出 θ。"
 c["presentation_mode"]=mode
 return dict(question_text=q,question=q,answer=ans,correct_answer=ans,display_answer="、".join(a),answer_type=c["answer_type"],presentation_mode=mode,answer_contract=c,explanation_steps=[step,"答案："+"、".join(a)],problem_type_id=o,domain_operation=o,fixed_domain_key=KEY,visual_spec=visual,math_core={"givens":g,"target":a,"validation_facts":m["validation_facts"]})

_MORE=("signed_arc_diagram_read","tessellation_scaled_coordinate")
O+=_MORE
B["gh_GeneralizedAngle"]+=_MORE[:1]
B["gh_ConversionBetweenRectangularAndPolarCoordinates"]+=_MORE[1:]
SOURCE_VISUAL.update({2101246:(_MORE[0],[10,-2]),2101281:(_MORE[1],[1,0,1])})
_geo_build,_geo_validate,_geo_adapt=build,validate,adapt
def _tess_values(g):
 import sympy as s
 unit,rot,sign=g
 A=(90+rot)%360; B=(90+rot+sign*150)%360
 xy=[str(s.simplify(unit*f(s.pi*B/180))) for f in (s.cos,s.sin)]
 return [str(unit),str(A),str(unit),str(B),*xy]
def build(seed=0, *, domain_operation, constraints=None, **kwargs):
 import random
 o=domain_operation
 if o not in _MORE:return _geo_build(seed=seed,domain_operation=o,constraints=constraints,**kwargs)
 rng=random.Random(seed)
 g=[rng.randint(2,11),-rng.randint(2,11)] if o==_MORE[0] else [rng.randint(1,8),rng.choice([0,90,180,270]),rng.choice([-1,1])]
 if seed==0:g=(constraints or {}).get("u11_source_givens",g)
 a=[str(30*v) for v in g] if o==_MORE[0] else _tess_values(g)
 return dict(domain_operation=o,givens=g,answer=a,validation_facts={"domain_operation":o})
def validate(m):
 o=m["domain_operation"];g=m["givens"]
 if o not in _MORE:return _geo_validate(m)
 if o==_MORE[0]:return len(g)==2 and 2<=g[0]<=11 and -11<=g[1]<=-2 and m["answer"]==[str(k*30) for k in g]
 return len(g)==3 and g[0]>0 and g[1] in (0,90,180,270) and g[2] in (-1,1) and m["answer"]==_tess_values(g)
def adapt(m,*,domain_operation,**kw):
 import math
 o,g,a=domain_operation,m["givens"],m["answer"]
 if o not in _MORE:return _geo_adapt(m,domain_operation=o,**kw)
 def xy(r,t):return [round(r*math.cos(math.radians(t)),9),round(r*math.sin(math.radians(t)),9)]
 def pt(label,p):return dict(label=label,x=p[0],y=p[1])
 def seg(p,q,color='#1565c0'):return dict(through_points=[p,q],extend=False,color=color)
 if o==_MORE[0]:
  figures=[]
  for i,n in enumerate(g,1):
   end=30*n;n_sign=1 if n>0 else -1
   arc=[xy(.59,t) for t in range(0,end,n_sign*3)]+[xy(.59,end)]
   rays=[seg([0,0],xy(1,t)) for t in range(0,360,30)]
   figures.append(dict(id=f"arc_{i}",label=f"({i})",show_grid=False,fixed_range=True,x_range=[-1.4,1.4],y_range=[-1.4,1.4],points=[pt("O",[0,0]),pt("A",[1.12,0])],
     lines=rays+[seg(p,q,'#c81e1e') for p,q in zip(arc[:-2],arc[1:-1])],arrows=[dict(from_=arc[-2],to=arc[-1],color='#c81e1e',lineWidth=3)]))
   figures[-1]["arrows"][0]["from"]=figures[-1]["arrows"][0].pop("from_")
  v=dict(kind="coordinate_plane_multi_figure",diagram_role="signed_angle_pair",figures=figures,x_range=[-1.4,1.4],y_range=[-1.4,1.4],show_grid=False,render_required=True)
  q="把一周平分為 12 等分，以射線 OA 為始邊。依圖中紅色箭頭的旋轉方向和轉過的格數，寫出兩個廣義角的角度。"
  labels=["(1) 廣義角（度）","(2) 廣義角（度）"];step="每格為 30°；逆時針為正、順時針為負。以轉過格數乘上帶正負號的 30°。"
 else:
  unit,rot,sign=g
  dirs=sorted((t+rot)%360 for t in (30,90,150,240,300)) if sign==1 else sorted((180-t+rot)%360 for t in (30,90,150,240,300))
  ring=[(x,xy(unit,x)) for x in dirs]
  lines=[];colors=['#1d4ed8','#64748b','#166534','#7c3aed','#b45309']
  for i,((t,p),(u,w)) in enumerate(zip(ring,ring[1:]+ring[:1])):
   steps=[p,w] if (u-t)%360==60 else [p,[round(p[0]+w[0],9),round(p[1]+w[1],9)],w]
   lines.extend(seg(l,r,colors[i]) for l,r in zip([[0,0],*steps],[*steps,[0,0]]))
  A=xy(unit,90+rot); target=(90+rot+sign*150)%360;Bpoint=xy(unit,target);edge=unit*1.67
  v=dict(kind="coordinate_plane",x_range=[-edge,edge],y_range=[-edge,edge],show_grid=False,render_required=True,render_explicit_line_styles=True,
         points=[pt("O",[0,0]),pt("A",A),pt("B",Bpoint)],lines=lines)
  ax,ay=map(round,A)
  q=f"將正三角形與正方形的平面鑲嵌中一個頂點 O 置於原點。圖中 O 周圍依原鑲嵌方式相接三個正三角形和兩個正方形，各邊等長；已知 A({ax},{ay})。求 A、B 的極坐標，並求 B 的直角坐標（極角取 0° ≤ θ < 360°）。"
  labels=["(1) A 的 r","(1) A 的 θ（度）","(2) B 的 r","(2) B 的 θ（度）","(3) B 的 x","(3) B 的 y"]
  step="OA、OB 均為鑲嵌的邊長。從 A 的射線算出到 B 夾過一個 60° 與一個 90° 的角；讀圖定方向，再以 B=(r cosθ, r sinθ) 換成直角坐標。"
 c=dict(answer_type="multi_part",checker="multi_part_answer_checker",checker_key="multi_part_answer_checker",answer_equivalence="multi_part_answer",presentation_mode="multiple_inputs",parts=[dict(key=f"part_{i}",label=n,prompt=n,answer_type="numeric_or_radical",checker="expression_checker",checker_key="expression_checker",expected_answer=x) for i,(n,x) in enumerate(zip(labels,a),1)])
 ans={p["key"]:p["expected_answer"] for p in c["parts"]}
 return dict(question_text=q,question=q,answer=ans,correct_answer=ans,display_answer="、".join(a),answer_type=c["answer_type"],presentation_mode="multiple_inputs",answer_contract=c,explanation_steps=[step,"答案："+"、".join(a)],problem_type_id=o,domain_operation=o,fixed_domain_key=KEY,visual_spec=v,math_core={"givens":g,"target":a,"validation_facts":m["validation_facts"]})
