from random import Random
from fractions import Fraction as F
from math import sqrt,cos,sin,pi,tan,isqrt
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
def graph(pts,edges,regions=None,labels=None,nolabel=(),circles=()):
 pts=dict(pts);nolabel=list(nolabel)
 for i,(c,rr) in enumerate(circles):
  for j,d in enumerate(((rr,0),(-rr,0),(0,rr),(0,-rr))):
   key=f"_bound{i}_{j}";pts[key]=plus(c,d);nolabel.append(key)
 W,H=800,560;xs=[v[0] for v in pts.values()];ys=[v[1] for v in pts.values()];scale=min(570/(max(xs)-min(xs) or 1),400/(max(ys)-min(ys) or 1))
 p={k:(float(400+(v[0]-(min(xs)+max(xs))/2)*scale),float(270-(v[1]-(min(ys)+max(ys))/2)*scale)) for k,v in pts.items()}
 z=[]
 def tx(x,y,s,size=30):
  return f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="middle" font-size="{size}" fill="#263d40" font-family="sans-serif">{s}</text>'
 for c,rr in circles:
  x=400+(c[0]-(min(xs)+max(xs))/2)*scale;y=270-(c[1]-(min(ys)+max(ys))/2)*scale
  z.append(f'<circle cx="{float(x):.2f}" cy="{float(y):.2f}" r="{float(rr*scale):.2f}" fill="none" stroke="#395d73" stroke-width="3"/>')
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
def radical(n,c=1):
 n=int(n);a=1;d=2
 while d*d<=n:
  while n%(d*d)==0:n//=d*d;a*=d
  d+=1
 c=F(c)*a
 return fs(c) if n==1 else ('' if c==1 else fs(c)+'*')+f'sqrt({n})'
def inc(p):
 A,B,C=(p[k] for k in 'ABC');a,b,c=dist(B,C),dist(A,C),dist(A,B);return mul(plus(plus(mul(A,a),mul(B,b)),mul(C,c)),1/(a+b+c))
def ctr(p):return tuple(sum(p[k][j] for k in 'ABC')/3 for j in (0,1))
def pol(a,r=1):return (r*cos(a*pi/180),r*sin(a*pi/180))
def tri_iso(r):
 b,h,s=r.choice([(3,4,5),(4,3,5),(5,12,13),(8,15,17),(12,5,13),(7,24,25),(15,8,17)])
 m=r.randint(1,3);b*=m;h*=m;s*=m
 p=dict(A=(0,h),B=(-b,0),C=(b,0),D=(0,0))
 return b,h,s,p
def triangle(a,b,c): # AB=a, BC=b, AC=c, altitude from A
 x=(a*a+b*b-c*c)/(2*b);y=sqrt(a*a-x*x)
 return dict(A=(x,y),B=(0,0),C=(b,0))
def multi(stem,g,steps,vals,labels,diagram=None):
 return res(stem,'multi_field',{k:fs(v) for k,v in vals.items()},g,steps,fields=[dict(key=k,label=labels[k],mode='number') for k in vals],diagram=diagram)
def circ_fig(p,edges,center=None,R=None,labels=None):
 return graph(p,edges,labels=labels,circles=[(center,R)] if center is not None else ())
def gen_survey(r):
 h,x,y=r.choice([(8,6,15),(12,5,9),(15,8,20),(20,15,21)]);s=r.randint(1,4);h*=s;x*=s;y*=s
 p=dict(A=(x,h),B=(0,0),C=(x+y,0),H=(x,0));a=isqrt(x*x+h*h);c=isqrt(y*y+h*h);assert a*a==x*x+h*h and c*c==y*y+h*h
 return h,x,y,a,c,p
def generate(kind,seed):
 r=Random(seed)
 if kind=='32_b01':
  theta=r.randint(38,82);p=dict(A=(0,1),B=pol(270-theta),C=pol(270+theta),O=(0,0))
  z=res(f'銳角 △ABC 中，O 為外心，∠BAC = {theta}°。求小於 180° 的圓心角 ∠BOC。','number',str(2*theta),dict(points=pts_g(p),angle=theta),['同一劣弧 BC 所對的圓心角，是圓周角的兩倍。'],diagram=circ_fig(p,['AB','BC','AC','OB','OC'],p['O'],1))
 elif kind=='32_b02':
  s=r.randint(3,14);p=dict(A=(0,0),B=(s,0),C=(s,s),O=(s/2,s/2))
  z=res(f'等腰直角 △ABC 中，∠B=90°，AB=BC={s} 公分。求三角形外接圓面積（以含 π 的精確式作答）。','expression',fs(F(s*s,2))+'*pi',dict(points=pts_g(p),s=s),['斜邊 AC 是外接圓直徑；半徑為斜邊的一半。'],diagram=circ_fig(p,['AB','BC','AC'],p['O'],s/sqrt(2)))
 elif kind=='32_b03':
  b,h,s,p=tri_iso(r);R=F(s*s,2*h);p['O']=(0,float(h-R))
  z=res(f'等腰 △ABC 中，AB = AC = {s} 公分，BC = {b*2} 公分。O 是三角形外心，D 為 BC 中點，如圖。求 AO 長度。','number',fs(R),dict(points=pts_g(p),side=s,base=2*b),['AD 為高，AD²=AB²−BD²。','令 AO=OB，使用直角三角形 ODB 及 AO、OD 的位置關係求 AO。'],diagram=graph(p,['AB','BC','AC','AD','OB','OC'],labels={'D':(22,33),'O':(34,-4)}))
 elif kind=='32_b04':
  a=r.choice(list(range(38,131,2)));h=5/tan(a*pi/360);p=dict(A=(0,h),B=(-5,0),C=(5,0));p['I']=inc(p)
  z=res(f'在 △ABC 中，∠BAC={a}°，I 為內心。求 ∠BIC 的度數。','number',str(90+a//2),dict(points=pts_g(p),angle=a),['∠IBC 與 ∠ICB 各為原底角的一半；兩者和為 (180°−∠A)/2。'],diagram=graph(p,['AB','BC','AC','BI','CI','AI']))
 elif kind=='32_b05':
  a,b,c=r.choice([(3,4,5),(4,5,6),(5,7,8),(5,6,7),(4,6,7)]);ratio=[a,b,c];factor=r.randint(3,12);part=r.randrange(3);S0=ratio[part]*factor;p=triangle(a,b,c);p['I']=inc(p)
  names=['AIB','BIC','AIC']
  z=res(f'△ABC 的內心為 I，AB：BC：AC = {a}：{b}：{c}。已知 △{names[part]} 面積為 {S0}，求 △ABC 面積。','number',str(factor*sum(ratio)),dict(points=pts_g(p),ratios=ratio,part=part,area=S0),['內心到三邊距離相等，各小三角形面積比等於相對應底邊比。'],diagram=graph(p,['AB','BC','AC','AI','BI','CI']))
 elif kind=='32_b06':
  s=r.randint(3,18);p=dict(A=(0,s*sqrt(3)/2),B=(-s/2,0),C=(s/2,0));p['I']=inc(p);rr=s*sqrt(3)/6
  z=res(f'正三角形 ABC 的邊長為 {s} 公分。求其內切圓面積（以含 π 的精確式作答）。','expression',fs(F(s*s,12))+'*pi',dict(points=pts_g(p),side=s),['正三角形高=邊長×√3/2，內切圓半徑為高的1/3。'],diagram=circ_fig(p,['AB','BC','AC'],p['I'],rr))
 elif kind=='32_b07':
  s=r.randint(2,16);p=dict(A=(0,0),B=(s,0),C=(s,s*sqrt(3)));p['I']=inc(p);rr=s*(sqrt(3)-1)/2;c=F(s,2)
  z=res(f'直角 △ABC 中，∠A=60°、∠B=90°，AB={s} 公分。求內切圓半徑，答案用最簡根式表示。','expression',radical(3,c)+'-'+fs(c),dict(points=pts_g(p),short=s),['30°–60°–90°三邊比為 1：√3：2。','直角三角形的內切圓半徑等於兩股和減斜邊，再除以2。'],diagram=circ_fig(p,['AB','BC','AC'],p['I'],rr))
 elif kind=='32_b08':
  b,h,s,p=tri_iso(r);p['G']=ctr(p)
  z=res(f'等腰 △ABC 中，AB=AC={s} 公分、BC={2*b} 公分。G 是重心，D 是 BC 中點。求 CG 長度，答案用最簡根式表示。','expression',radical(9*b*b+h*h,F(1,3)),dict(points=pts_g(p),side=s,base=2*b),['使用畢氏定理求 AD；重心使 GD=AD/3。','在直角 △CDG 中求 CG。'],diagram=graph(p,['AB','BC','AC','AD','CG']))
 elif kind in ('32_b09a','32_b09b'):
  w=r.randint(3,8);h=3*r.randint(2,7);x=r.randint(-2,2);p=dict(A=(-w,0),B=(w,0),C=(x,h),F=(0,0));p['D']=avg(p['B'],p['C']);p['E']=avg(p['A'],p['C']);p['G']=ctr(p);p['H']=plus(p['G'],sub(p['G'],p['C']));# G-C displacement twice GF -> H beyond F
  g=dict(points=pts_g(p),quad=2*w*h//3)
  stem='△ABC 的中線 AD、BE、CF 交於重心 G。H 在線段 CF 延長線上，F 在 G、H 之間，且 CG = GH。'
  dia=graph(p,['AB','BC','AC','AD','BE','CH','AH','BH'],labels={'G':(-25,0),'F':(25,-9),'D':(25,0),'E':(-25,0)})
  if kind=='32_b09a':
   cor='CG = 2GF，而 GH = CG；GH = GF + FH，故 GF = FH。'
   z=choose(r,stem+'哪一個推理能證明 GF = FH？',g,['重心將中線由頂點起分為2：1。'],cor,['CG = GF，亦即重心必為中線中點。','CF = GH，便能直接推出 GF = FH。','只因 G、F、H 共線，便能證明 GF = FH。'],dia)
  else:
   S=F(w*h,3);z=multi(stem+f'四邊形 AHBG 的面積為 {g["quad"]}。求 △ABG 與 △ABC 面積。',g,['由重心性質得 GF=FH，故以 AB 為共同底的 ABG、ABH 等面積。','△ABC 面積為 △ABG 的3倍。'],dict(ABG=S,ABC=3*S),dict(ABG='△ABG 面積',ABC='△ABC 面積'),dia)
 elif kind=='32_b10':
  a,b,c=r.choice([(3,4,5),(5,12,13),(8,15,17),(7,24,25)]);f=r.randint(1,4);a*=f;b*=f;c*=f;p=dict(A=(0,a),B=(0,0),C=(b,0),D=(b/2,0));p['G']=ctr(p)
  z=res(f'直角 △ABC 中，∠B=90°，AB={a}、AC={c}。G 為重心，AG 延長交 BC 於 D。求 AG 長度，答案用最簡根式表示。','expression',radical(4*a*a+b*b,F(1,3)),dict(points=pts_g(p),leg=a,hyp=c),['先用畢氏定理求 BC。','D 是 BC 中點，由 △ABD 求 AD，再乘2/3。'],diagram=graph(p,['AB','BC','AC','AD']))
 elif kind=='32_m01':
  k=r.randint(2,10);b=k/sqrt(2);h=3*b;p=dict(A=(0,h),B=(-b,0),C=(b,0));p['D']=avg(p['A'],p['C']);p['E']=avg(p['A'],p['B']);p['G']=ctr(p)
  z=res(f'等腰 △ABC 中 AB=AC，中線 BD 與 CE 垂直相交於 G。若 BC = {k}√2 公分，求 CE 長度。','expression',fs(F(3*k,2)),dict(points=pts_g(p),base_sqrt2=k),['兩條底角頂點的中線相等，重心使 BG=CG。','直角等腰 △BGC 的斜邊為 BC，可求 CG，再乘 3/2。'],diagram=graph(p,['AB','BC','AC','BD','CE']))
 elif kind=='32_m02':
  k=r.randint(2,10);R=5*k;L=r.choice([4*k,5*k,6*k]);h=F(L*L,2*R);d2=F(L*L)-h*h;d=sqrt(d2);p=dict(A=(0,float(h)),B=(-d,0),C=(d,0),D=(0,0),O=(0,float(h-R)));co=radical(d2.numerator*d2.denominator,h/d2.denominator)
  assert h<R and d>h
  z=res(f'鈍角等腰 △ABC 中，AB = AC = {L} 公分。其外接圓面積為 {R*R}π 平方公分。外心 O 與 A 在 BC 的兩側，D 為 BC 中點。求 △ABC 面積，答案用最簡根式表示。','expression',co,dict(points=pts_g(p),side=L,R2=R*R),['外接圓半徑 R 已知，令 AD=h。','由 AB²=BD²+h² 與 R²=BD²+(R−h)² 得 h=AB²/(2R)。','再求 BD，面積=BD×AD。'],diagram=graph(p,['AB','BC','AC','AO','OB','OC'],labels={'D':(23,25),'O':(28,8)}))
 elif kind=='ch3_c04':
  correct=r.choice([True,False]);shape=r.choice(['銳角','直角','鈍角']);loc={'銳角':'內部','直角':'斜邊中點','鈍角':'外部'}[shape];claim=loc if correct else r.choice([x for x in ['內部','直角頂點','外部','斜邊中點'] if x!=loc])
  z=truth(f'{shape}三角形的外心必位在三角形的{claim}。',dict(shape=shape,claim=claim),correct,['依三角形種類判斷外心位置。'])
 elif kind=='ch3_c05':
  claim=r.choice(['三個頂點','三條邊']);z=truth(f'任意三角形的外心到{claim}距離相等。',dict(claim=claim),claim=='三個頂點',['外心到頂點等距，內心到三邊等距。'])
 elif kind=='ch3_c06':
  claim=r.choice(['內心與重心一定在三角形內部','內心與重心可能在鈍角三角形外部','外心與重心一定在三角形內部']);z=truth(claim+'。',dict(claim=claim),claim.startswith('內心與重心一定'),['內心與重心必在三角形內，外心可能在外。'])
 elif kind=='ch3_c07':
  claim=r.choice([True,False]);z=truth('三角形三條中線將面積分成六個'+('相等' if claim else '一定不相等')+'的三角形。',dict(claim_equal=claim),claim,['三條中線的六個小三角形有相等面積。'])
 elif kind=='ch3_c08':
  claim=r.choice(['三邊垂直平分線','三條角平分線','三條中線']);z=truth(f'任意三角形的外心是{claim}的交點。',dict(claim=claim),claim=='三邊垂直平分線',['外心由邊的垂直平分線決定。'])
 elif kind=='ch3_u01':
  db=2*r.randint(3,10);ef=r.randint(3,10);ac=3*ef;p=dict(A=(0,ac/2),B=(-db/2,0),C=(0,-ac/2),D=(db/2,0),E=(0,ef/2),F=(0,-ef/2))
  ans=F(db*ac,2);z=choose(r,f'菱形 ABCD 中，E、F 分別是 △ABD、△CBD 的重心。若 BD={db}、EF={ef}，則菱形面積為何？',dict(points=pts_g(p),BD=db,EF=ef),['重心距底邊為相應高的1/3，所以 AC=3EF。','菱形面積為兩對角線乘積的一半。'],fs(ans),list(map(fs,[ans*2,ans/3,ans+db])),graph(p,['AB','BC','CD','DA','AC','BD']))
 elif kind=='ch3_u02':
  shift=r.randint(-20,20);angles=[80,155,230,305,15];p={k:pol(a+shift) for k,a in zip('ABCDE',angles)};p.update(O=(0,0),F=pol(35+shift,r.choice([.35,.45,.55])))
  valid=['△ABE','△ABC','△ADE','△BCD','△CDE'];bad='△'+r.choice(['ACF','BEF','ADF','BCF']);options=r.sample(valid,3)
  z=choose(r,'圓 O 上有 A、B、C、D、E 五點，F 嚴格在圓的內部。下列哪個三角形的外心不是 O？',dict(points=pts_g(p)),['外心等距於三個頂點；圓上的三點有共同外心 O，內點 F 到 O 距離更短。'],bad,options,circ_fig(p,['AB','BC','CD','DE','EA','AF','BF','CF','DF','EF'],p['O'],1))
 elif kind=='ch3_u03':
  options=['銳角三角形的外心在三角形內部','直角三角形的外心在斜邊中點','鈍角三角形的外心在三角形外部'];correct=r.choice(options)
  bad=['鈍角三角形的外心一定在三角形內部','銳角三角形的外心一定在三角形外部','直角三角形的外心必為直角頂點']
  z=choose(r,'關於三角形的外心，下列何者一定正確？',dict(),['銳角外心在內、直角在斜邊中點、鈍角在外。'],correct,bad)
 elif kind=='ch3_u04':
  w=r.randint(4,9);h=r.randint(5,12);dx=r.randint(-2,2);p=dict(A=(dx,h),B=(-w,0),C=(w,0),D=(0,0));p['E']=avg(p['A'],p['C']);p['F']=avg(p['A'],p['B']);p['G']=ctr(p);p['H']=sub(mul(p['D'],2),p['G'])
  z=choose(r,'△ABC 的重心為 G，D、E、F 分別是 BC、AC、AB 中點。H 在 AD 延長線上，且 GD=DH。以下哪個區域的面積不等於 △ABC 面積的三分之一？',dict(points=pts_g(p)),['重心三中線六等分面積，等高同底比例可比較。','△BCE 的底為 AC 的一半，面積是全三角形的一半。'],'△BCE',['△ABG','△CGH','四邊形 BFGD'],graph(p,['AB','BC','AC','AH','BE','CF','BH','CH'],labels={'G':(26,-4),'D':(25,1)}))
 elif kind=='ch3_u05':
  p=dict(F=(0,0),C=(1,0),D=(1,1),E=(0,1),A=pol(r.randint(105,120)),B=pol(r.randint(150,165)))
  yes=r.choice(['ACE','BCE','ABE']);no=r.choice(['BDE','ACD','BCD']);order=r.choice([True,False]);u,v=(yes,no) if order else (no,yes)
  corr='只有第一個敘述正確' if order else '只有第二個敘述正確'
  z=choose(r,f'F 是鈍角 △ABC 的外心，CDEF 為正方形，D、E 位於 △ABC 外。有人說：(1) F 是 △{u} 的外心；(2) F 是 △{v} 的外心。何者正確？',dict(points=pts_g(p),triangles=[u,v]),['FA=FB=FC，正方形使 FC=FE 而 FD 是對角線、較長。','逐一判斷到三頂點是否等距。'],corr,[x for x in ['只有第一個敘述正確','只有第二個敘述正確','兩個敘述都正確','兩個敘述都不正確'] if x!=corr],graph(p,['AB','BC','AC','CD','DE','EF','FC']))
 elif kind=='ch3_k01':
  R=r.randint(3,12);p=dict(A=pol(90,R),B=pol(210,R),C=pol(330,R),O=(0,0))
  z=res(f'圓 O 的直徑為 {2*R} 公分；其內接正三角形 ABC 的三邊均等長。求 △ABC 面積，答案用最簡根式表示。','expression',radical(3,F(3*R*R,4)),dict(points=pts_g(p),diameter=2*R),['正三角形邊長=外接圓半徑×√3。','面積=邊長²×√3/4。'],diagram=circ_fig(p,['AB','BC','AC'],p['O'],R))
 elif kind=='ch3_k02':
  theta=2*r.randint(25,80);major=r.choice([True,False]);B=pol(-theta/2);C=pol(theta/2);A=pol(180 if major else 0);p=dict(A=A,B=B,C=C,O=(0,0));ans=theta//2 if major else 180-theta//2
  z=res(f'△ABC 的外心為 O，較小的 ∠BOC={theta}°。A 位於 BC 的'+('優弧' if major else '劣弧')+'上。求 ∠BAC 度數。','number',str(ans),dict(points=pts_g(p),theta=theta,major=major),['圓周角為其所對、不含頂點 A 的弧度數的一半。'],diagram=circ_fig(p,['AB','AC','BC','OB','OC'],p['O'],1))
 elif kind=='ch3_k03':
  s=r.randint(3,15);p=dict(A=(0,0),B=(s,0),C=(s,s*sqrt(3)));p['G']=ctr(p)
  z=res(f'直角 △ABC 中，∠B=90°、∠A=60°，AB={s} 公分，G 為重心。求 BG 長度。','number',fs(F(2*s,3)),dict(points=pts_g(p),short=s),['AC=2AB，直角頂點到斜邊中點的距離為 AC/2。','重心在由頂點出發的中線2/3處。'],diagram=graph(p,['AB','BC','AC','BG']))
 elif kind=='ch3_k04':
  b,h,s,p=tri_iso(r);p['G']=ctr(p)
  z=res(f'等腰 △ABC 中，AB=AC={s}、BC={2*b}。重心 G 在中線 AD 上，D 是 BC 中點。求 △BGD 的面積。','number',fs(F(b*h,6)),dict(points=pts_g(p),side=s,base=2*b),['用畢氏定理求 AD，GD=AD/3。','△BGD 面積=BD×GD/2。'],diagram=graph(p,['AB','BC','AC','AD','BG']))
 elif kind=='ch3_k05':
  b,h,s,p0=tri_iso(r);p=dict(A=(b,h),O=(0,0),B=(2*b,0));rr=F(b*h,b+s)
  # Cartesian orientation explicitly labeled in stem, vertices displayed as given.
  p['I']=(b,float(rr));z=multi(f'坐標平面上，△OAB 的三個頂點為 O(0,0)、A({b},{h})、B({2*b},0)。求它的內心 I 坐標。',dict(points=pts_g(p),b=b,h=h),['等腰三角形內心在對稱軸 x=b 上。','內心到 x 軸的距離為內切圓半徑=面積/半周長。'],dict(x=b,y=rr),dict(x='內心 x 坐標',y='內心 y 坐標'),graph(p,['OA','OB','AB','AI','OI','BI']))
 elif kind=='ch3_e01':
  t=r.randint(2,5);cang=r.choice([35,40,45,50,55,60,65]);D=(3*t,0);G=(2*t,0);A=(0,0);dangle=150-cang;length=3*t*sin(dangle*pi/180)/sin(cang*pi/180);C=mul(pol(30),length);B=sub(mul(D,2),C);E=proj(G,A,C);p=dict(A=A,B=B,C=C,D=D,G=G,E=E)
  z=res(f'△ABC 中，D 為 BC 中點，G 為重心。以 G 為圓心、GD 為半徑的圓與邊 AC 相切於 E。若 ∠ACB={cang}°，求 ∠ADC。','number',str(dangle),dict(points=pts_g(p),angleC=cang),['AG=2GD=2GE，直角 △AGE 中，∠GAE=30°。','△ADC 的內角和為180°。'],diagram=circ_fig(p,['AB','BC','AC','AD','GE'],G,t))
 elif kind=='ch3_l01':
  b=r.randint(205,235);c=r.randint(305,335);p=dict(A=pol(90),B=pol(b),C=pol(c),D=pol(270),O=(0,0));p['H']=proj(p['A'],p['B'],p['C'])
  cor='∠AHB=∠ACD=90°，∠ABH=∠ADC（同弧 AC 所對圓周角），由 AA 得 △ABH∼△ADC。'
  bad=['∠ABH=∠ACD，因為兩者是對頂角。','僅知 AH ⟂ BC，即可使用 SSS 判定兩三角形相似。','因 AD 是直徑，故 AB 與 CD 必平行。']
  z=choose(r,'△ABC 內接於圓 O，AD 是圓的直徑，AH 垂直 BC 於 H（H 在 BC 內）。哪個證明可建立 △ABH 與 △ADC 相似？',dict(points=pts_g(p)),['直徑所對圓周角為90°，再利用同弧所對圓周角相等。'],cor,bad,circ_fig(p,['AB','BC','AC','AD','AH','CD'],p['O'],1))
 elif kind in ('ch3_l02','ch3_l03'):
  h,x,y,a,c,p=gen_survey(r);bc=x+y
  if kind=='ch3_l02':z=res(f'三個測量點 A、B、C 組成三角形，AB={a} 公尺、BC={bc} 公尺、AC={c} 公尺。由 A 向 BC 作垂線，垂足 H 在 BC 之內，求 AH 的長度。','number',str(h),dict(points=pts_g(p),AB=a,AC=c,BC=bc),['令 BH=x，CH=BC−x。','兩個直角三角形的 AH² 相同，相減求 x，再用畢氏定理。'],diagram=graph(p,['AB','BC','AC','AH']))
  else:
   pv=r.choice(['3.14','3.1416']);area=F(pv)*F(a*c,2*h)**2;ans=(area+F(1,2)).numerator//(area+F(1,2)).denominator
   z=res(f'三個觀測點 A、B、C 在同一圓周上，AB={a} 公尺、AC={c} 公尺、BC={bc} 公尺。由 A 向 BC 作高 AH={h} 公尺，求此圓面積約多少平方公尺？取 π={pv}，四捨五入至整數。','number',str(ans),dict(points=pts_g(p),AB=a,AC=c,BC=bc,altitude=h,pi_value=pv),['由 AA 相似三角形推得外接圓直徑=AB×AC/AH。','直徑除以2得半徑，再求面積。'],diagram=graph(p,['AB','BC','AC','AH']))
 else:raise KeyError(kind)
 return dict(kind=kind,seed=seed,**z)
