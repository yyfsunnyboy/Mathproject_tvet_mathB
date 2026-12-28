from random import Random
from fractions import Fraction as F
from math import sqrt,cos,sin,pi
def fs(v):return str(F(v))
def avg(a,b):return ((a[0]+b[0])/2,(a[1]+b[1])/2)
def sub(a,b):return (a[0]-b[0],a[1]-b[1])
def plus(a,b):return (a[0]+b[0],a[1]+b[1])
def mul(a,s):return (a[0]*s,a[1]*s)
def dot(a,b):return a[0]*b[0]+a[1]*b[1]
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def dist(a,b):return sqrt(dot(sub(a,b),sub(a,b)))
def proj(p,a,b):
 d=sub(b,a);return plus(a,mul(d,dot(sub(p,a),d)/dot(d,d)))
def intersect(a,b,c,d):
 u=sub(b,a);v=sub(d,c);return plus(a,mul(u,cross(sub(c,a),v)/cross(u,v)))
def res(stem,mode,a,g,steps,choices=None,diagram=None,fields=None):
 return dict(stem=stem,answer_mode=mode,answer=a,givens=g,reference_steps=steps,choices=choices,diagram=diagram,fields=fields)
def choose(r,stem,g,steps,corr,wrong,diagram=None):
 arr=[corr]+list(wrong);assert len(arr)==len(set(arr))==4;r.shuffle(arr)
 return res(stem,'single_choice','ABCD'[arr.index(corr)],dict(g,choice_texts=arr),steps,choices=[dict(label=x,text=y) for x,y in zip('ABCD',arr)],diagram=diagram)
def truth(stem,g,v,steps):return res(stem+'（A 正確，B 錯誤）','yes_no','A' if v else 'B',g,steps,choices=[dict(label='A',text='正確'),dict(label='B',text='錯誤')])
def graph(pts,edges,regions=None,labels=None,nolabel=()):
 W,H=800,560;xs=[v[0] for v in pts.values()];ys=[v[1] for v in pts.values()];scale=min(570/(max(xs)-min(xs) or 1),400/(max(ys)-min(ys) or 1))
 p={k:(float(400+(v[0]-(min(xs)+max(xs))/2)*scale),float(270-(v[1]-(min(ys)+max(ys))/2)*scale)) for k,v in pts.items()}
 z=[]
 def tx(x,y,s,size=30):
  return f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="middle" font-size="{size}" fill="#263d40" font-family="sans-serif">{s}</text>'
 for name,vertices,fill in regions or []:
  ps=[p[v] for v in vertices];z.append('<polygon points="'+' '.join(f'{x:.2f},{y:.2f}' for x,y in ps)+f'" fill="{fill}" stroke="none"/>')
  if name:z.append(tx(sum(x for x,y in ps)/len(ps),sum(y for x,y in ps)/len(ps)+10,name,32))
 for e in edges:
  a,b=p[e[0]],p[e[1]];z.append(f'<line x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}" stroke="#263d40" stroke-width="3"'+(' stroke-dasharray="8 7"' if len(e)>2 else '')+'/>')
 center=(sum(x for x,y in p.values())/len(p),sum(y for x,y in p.values())/len(p))
 for k,(x,y) in p.items():
  if k in nolabel:continue
  z.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5" fill="#263d40"/>')
  dx,dy=(x-center[0],y-center[1]);d=sqrt(dx*dx+dy*dy) or 1;off=(32*dx/d,32*dy/d)
  if k in (labels or {}):off=labels[k]
  z.append(tx(x+off[0],y+off[1]+9,k))
 return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'+''.join(z)+'</svg>'
def pts_g(p):return {k:[float(x),float(y)] for k,(x,y) in p.items()}
def generate(kind,seed):
 r=Random(seed)
 if kind in ('31_b01','31_b02a','31_b02b'):
  w=r.randint(3,7);h=r.randint(w+1,w+7);A=(0,h);B=(-w,0);C=(w,0);s=dist(A,B)
  if kind=='31_b01':
   D=plus(A,mul(sub(C,A),s/(s+2*w)));E=plus(A,mul(sub(B,A),s/(s+2*w)));p=dict(A=A,B=B,C=C,D=D,E=E)
   cor='∠DBC = ∠ECB，BC 共用，∠BCD = ∠CBE，由 ASA 得 △DBC ≅ △ECB，故 BD = CE。'
   bad=['僅用 ∠DBC = ∠ECB 便可判兩三角形全等。','因 AB = AC，所以任意從 B、C 畫的線段都一樣長。','要先假設 BD = CE，再使用 SSS 證明它們相等。']
   z=choose(r,'在等腰三角形 ABC 中，AB = AC，B、C 的內角平分線分別與 AC、AB 交於 D、E。下列哪個論證能證明 BD = CE？',dict(points=pts_g(p),proof='base_bisectors'),['兩底角相等，角平分線所得半角亦相等。','BC 是共用邊，用 ASA 比較兩三角形。'],cor,bad,graph(p,['AB','AC','BC','BD','CE']))
  else:
   D=proj(B,A,C);E=proj(C,A,B);p=dict(A=A,B=B,C=C,D=D,E=E);stem='三角形 ABC 中，BD、CE 分別為 AC、AB 上的高，且 BD = CE。要證明 AB = AC，'
   if kind=='31_b02a':
    cor='∠BAD = ∠CAE，∠ADB = ∠AEC = 90°，BD = CE，由 AAS 全等可得 AB = AC。'
    bad=['∠ADB = ∠AEC，因此只由一組角相等便可全等。','BD = CE 已知，所以不用任何其他條件即可直接套 SSS。','先使用 AB = AC 作為已知條件，再用 RHS 全等。']
    z=choose(r,stem+'哪一個利用全等性質的論證有效？',dict(points=pts_g(p),proof='altitude_congruence'),['比較直角三角形 ABD 與 ACE，兩角與一對對應邊相等。'],cor,bad,graph(p,['AB','AC','BC','BD','CE']))
   else:
    cor='1/2 × AC × BD = 1/2 × AB × CE，代入 BD = CE，得 AC = AB。'
    bad=['1/2 × AB × BD = 1/2 × AC × CE，因 BD、CE 是各自這兩邊的高。','1/2 × BC × BD = 1/2 × BC × CE，所以必有 AB = AC。','AB × AC = BD × CE，直接得兩邊相等。']
    z=choose(r,stem+'哪一個利用同一三角形面積的等式與理由正確？',dict(points=pts_g(p),proof='altitude_area'),['同一三角形面積可用任一邊乘對應高的一半。'],cor,bad,graph(p,['AB','AC','BC','BD','CE']))
 elif kind=='31_b03':
  u=r.randint(4,10);v=r.randint(3,9);p0=r.randint(1,u-1);A=(0,0);B=(u,0);C=(p0,v);D=(0,-u);E=(-v,p0);p=dict(A=A,B=B,C=C,D=D,E=E)
  cor='AD = AB，AC = AE，且 ∠DAC = ∠BAE，由 SAS 得 △DAC ≅ △BAE，故 CD = BE。'
  bad=['AD ⟂ AB、AE ⟂ AC，故 △DAC 與 △BAE 的所有角都相等。','AD = AE，AC = AB，直接用 SSS（這兩組並非已知）。','只用 CD、BE 都連到 A 附近，便可判斷長度相等。']
  z=choose(r,'如圖，在 △ABC 外側作 AD ⟂ AB、AE ⟂ AC，且 AD = AB、AE = AC。連接 CD、BE。哪個推理可以證明 CD = BE？',dict(points=pts_g(p),proof='perpendicular_equal_rotations'),['∠DAC 與 ∠BAE 都是 ∠BAC 加 90°。','兩組相對應邊和夾角相等，用 SAS。'],cor,bad,graph(p,['AB','AC','BC','AD','AE','CD','BE']))
 elif kind in ('31_b04a','31_b04b'):
  s=r.randint(1,4)*5;ux,uy=r.choice([(F(3,5),F(4,5)),(F(4,5),F(3,5))]);b=5*s;c=2*b*ux;d=c*c/b;A=(0,0);C=(c,0);B=(c-b*ux,-b*uy);D=(d*ux,d*uy);ab=b;cd=ab*c/b;p=dict(A=A,B=B,C=C,D=D)
  stem=f'如圖，BC ∥ AD，AB = {fs(ab)}，BC = {fs(b)}，AC = {fs(c)}，AD = {fs(d)}。'
  g=dict(points=pts_g(p),AB=fs(ab),BC=fs(b),AC=fs(c),AD=fs(d))
  if kind=='31_b04a':
   cor='BC：CA = CA：AD，且 ∠BCA = ∠CAD，所以由 SAS 得 △ABC ∼ △DCA。'
   bad=['BC：AD = AB：AC，所以由 SSS 得兩個三角形相似。','只有 BC ∥ AD，不必比較任何邊長就能用 AA。','有 AC 為共用邊，即可直接判定兩三角形全等。']
   z=choose(r,stem+'以下哪個三角形相似的論證正確？',g,['平行線的內錯角相等，已知兩組對應邊比相等。'],cor,bad,graph(p,['AB','BC','AC','AD','CD']))
  else:z=res(stem+'求 CD 的長。','number',fs(cd),g,['△ABC ∼ △DCA（兩組對應邊比與夾角）。','AB：CD＝BC：CA，解出 CD。'],diagram=graph(p,['AB','BC','AC','AD','CD']))
 elif kind in ('31_b05a','31_b05b'):
  ss=r.choice([10,12,13,15,17]);bb=r.randint(3,ss-2);A=(0,sqrt(ss*ss-bb*bb/4));B=(-bb/2,0);C=(bb/2,0);D=plus(B,mul(sub(A,B),F(bb*bb,ss*ss)));p=dict(A=A,B=B,C=C,D=D)
  stem=f'等腰 △ABC 中，AB = AC = {ss}、BC = {bb}。點 D 在線段 AB 內且 CD = BC。'
  g=dict(points=pts_g(p),side=ss,base=bb)
  if kind=='31_b05a':
   cor='∠ABC = ∠CBD = ∠BDC，並有 ∠ACB = ∠ABC，因此由 AA 得 △ABC ∼ △CBD。'
   bad=['只用 AB = AC，即可判 △ABC 與 △CBD 全等。','∠ABC 是兩三角形的共用角，因此一組角相等已足夠相似。','CD = BC，故 △CBD 一定是正三角形。']
   z=choose(r,stem+'哪個相似性質的證明正確？',g,['兩個等腰三角形各有相等底角；找出兩組對應角。'],cor,bad,graph(p,['AB','AC','BC','CD']))
  else:z=res(stem+'求 AD 長度。','number',fs(ss-F(bb*bb,ss)),g,['由 AA，△ABC ∼ △CBD，AB：CB = BC：BD。','AD = AB−BD。'],diagram=graph(p,['AB','AC','BC','CD']))
 elif kind=='31_b06':
  w,h=r.randint(5,10),r.randint(4,8);dx=r.randint(1,4);A=(dx,h);B=(0,0);C=(w,0);D=(w+dx,h);O=intersect(A,C,B,D);p=dict(A=A,B=B,C=C,D=D,O=O)
  cor='同高三角形的面積比等於底長比；由兩組等面積條件得 AO/CO = CO/AO、BO/DO = DO/BO，所以兩對角線互相平分。'
  bad=['四邊形只要有一組對邊平行就一定是平行四邊形。','兩條對角線相交就表示兩條對角線互相平分。','四個小三角形的兩組面積相等，故不用推理即可斷言四邊都相等。']
  z=choose(r,'凸四邊形 ABCD 的對角線交於 O，且 ∠BAC = ∠DCA；△AOB 與 △COD 等面積、△AOD 與 △BOC 等面積。哪個論證能證明 ABCD 是平行四邊形？',dict(points=pts_g(p)),['△AOB 與 △BOC 對 AC 同高，△COD 與 △AOD 也對 AC 同高，因此 AO/CO = CO/AO。','同理以 BD 為底，得 BO/DO = DO/BO；所以 AO=CO、BO=DO，對角線互相平分。'],cor,bad,graph(p,['AB','BC','CD','DA','AC','BD']))
 elif kind=='31_b07':
  div=2*r.randint(2,7);rem=r.randint(0,div-1);par='偶數' if rem%2==0 else '奇數';opposite='奇數' if par=='偶數' else '偶數'
  cor=f'{par}，因 n = {div}k+{rem}，第一項為偶數，奇偶性由餘數決定。'
  bad=[f'{opposite}，因為 {div} 是偶數。',f'{opposite}，因商 k 可為任意正整數。','無法判定，因為沒有告知商 k 的值。']
  z=choose(r,f'正整數 n 除以 {div} 餘 {rem}。n 為奇數或偶數？哪個理由正確？',dict(divisor=div,remainder=rem),['依除法算法，整數 n 等於除數乘商再加餘數。'],cor,bad)
 elif kind=='31_b08':
  a,b,c=r.choice([(3,4,5),(5,12,13),(7,24,25),(8,15,17),(9,40,41)]);k=r.randint(1,4);a*=k;b*=k;c*=k
  cor='由 a² = c²−b² = (c+b)(c−b)，且 c−b 為正整數，故 c+b 為 a² 的因數。'
  bad=['由 a² = c²+b²，可知 c+b 一定是 a² 的因數。','因 (c+b)(c−a) = a²，故 c+b 是因數。','僅知 c+b 為整數，就能得到它是 a² 的因數。']
  z=choose(r,f'一個直角三角形三邊長為正整數 a、b、c（c 是斜邊），例如 a={a}、b={b}、c={c}。下列哪個一般性推理可證明 c+b 是 a² 的因數？',dict(a=a,b=b,c=c),['畢氏定理與平方差公式，因 c＞b，c−b 為正整數。'],cor,bad)
 elif kind in ('31_m01a','31_m01b'):
  s=r.randint(7,14);e=r.randint(2,s-2);A=(0,0);B=(s,0);C=(s,s);D=(0,s);E=(s,e);F0=(s-e,s);G=intersect(A,E,B,F0);p=dict(A=A,B=B,C=C,D=D,E=E,F=F0,G=G)
  stem='正方形 ABCD 中，E 在線段 BC、F 在線段 CD 內，且 BE = CF。AE、BF 交於 G。'
  g=dict(points=pts_g(p),s=s,e=e)
  if kind=='31_m01a':
   cor='AB = BC、BE = CF、∠ABE = ∠BCF = 90°，由 SAS；△ABE ≅ △BCF。'
   bad=['正方形四邊相等，所以 AE、BF 必定也是互相平行的。','只用 BE = CF 就能套用 SSS 全等。','兩個三角形都是直角三角形，所以無條件全等。']
   z=choose(r,stem+'哪個論證可證明 △ABE ≅ △BCF？',g,['兩組邊與夾角相等，用 SAS。'],cor,bad,graph(p,['AB','BC','CD','DA','AE','BF']))
  else:z=res(stem+'求 ∠AGF 的度數。','number','90',g,['△ABE 與 △BCF 全等，兩線所成的角互補於對應銳角。','其交角為 90°。'],diagram=graph(p,['AB','BC','CD','DA','AE','BF'],labels={'G':(-30,0)}))
 elif kind=='31_m02':
  a,b=r.sample(range(4,12),2);h=r.randint(4,9);dx=(b-a)/2;A=(dx,h);D=(dx+a,h);B=(0,0);C=(b,0);O=intersect(A,C,B,D);p=dict(A=A,B=B,C=C,D=D,O=O)
  ans='甲 ＜ 乙 ＝ 丁 ＜ 丙' if a<b else '丙 ＜ 乙 ＝ 丁 ＜ 甲'
  other='丙 ＜ 乙 ＝ 丁 ＜ 甲' if a<b else '甲 ＜ 乙 ＝ 丁 ＜ 丙'
  z=choose(r,f'梯形 ABCD 的兩底 AD = {a}、BC = {b} 互相平行，兩條對角線交於 O。圖中甲、乙、丙、丁依序為 △AOD、△COD、△BOC、△AOB 的面積。比較四個面積的大小。',dict(points=pts_g(p),top=a,bottom=b),['△AOD 與 △COB 相似，面積依底長平方比。','另兩區域面積相等，分別為兩底長乘積的比例。'],ans,[other,'甲 ＝ 乙 ＝ 丙 ＝ 丁','甲 ＝ 丙 ＜ 乙 ＝ 丁'],graph(p,['AB','BC','CD','DA','AC','BD'],regions=[('甲','AOD','#e9dbf4'),('乙','COD','#e0eff4'),('丙','BOC','#eaf2d8'),('丁','AOB','#e0eff4')],labels={'O':(-24,17)}))
 elif kind=='ch3_c01':
  claim=r.choice(['奇數','偶數']);z=truth('任意兩個奇數相加，所得的和一定是'+claim+'。',dict(claim=claim),claim=='偶數',['(2m+1)+(2n+1)=2(m+n+1)。'])
 elif kind=='ch3_c02':
  claim=r.choice(['奇數','偶數']);z=truth('任意兩個偶數相乘，所得的積一定是'+claim+'。',dict(claim=claim),claim=='偶數',['(2m)(2n)=2(2mn)。'])
 elif kind=='ch3_c03':
  x=r.randrange(3);claims=['兩條相交直線形成一對相等的對頂角，就能說明這兩條直線平行。','兩直線被同一條截線所截，若一對內錯角相等，則這兩直線平行。','兩直線被同一條截線所截，若一對同位角相等，則這兩直線平行。']
  z=truth(claims[x],dict(statement=claims[x]),x!=0,['對頂角相等是相交直線的性質，並不能證明平行；同位角或內錯角相等才是平行判別。'])
 elif kind=='ch3_k06':
  s=r.randint(6,14);t=r.randint(1,s-1);A=(s/2,s*sqrt(3)/2);B=(0,0);C=(s,0);D=(t,0);E=(s+t/2,t*sqrt(3)/2);p=dict(A=A,B=B,C=C,D=D,E=E)
  z=res(f'正三角形 ABC 的邊長為 {s}，點 D 在 BC 上且 BD = {t}。在 AD 的 C 側作正三角形 ADE，如圖，E 位於 C 的外側。求 ∠BCE 的度數。','number','120',dict(points=pts_g(p),s=s,t=t),['把 AD 繞 A 逆時針轉 60° 得 AE；同樣將 AB 轉 60° 得 AC。','所以 CE 是 BD 旋轉 60° 所得向量，與 CB 形成 120°。'],diagram=graph(p,['AB','BC','AC','AD','AE','DE','CE']))
 else:raise KeyError(kind)
 return dict(kind=kind,seed=seed,**z)
