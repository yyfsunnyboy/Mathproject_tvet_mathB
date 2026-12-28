from random import Random
from fractions import Fraction as F
from math import isqrt,ceil,cos,sin,pi
def fs(v):return str(F(v))
def simp(n,co=1):
 n=int(n);a=1;d=2
 while d*d<=n:
  while n%(d*d)==0:n//=d*d;a*=d
  d+=1
 c=F(co)*a
 return fs(c) if n==1 else ('' if c==1 else fs(c)+'*')+f'sqrt({n})'
def num(k,l):return dict(key=k,label=l,mode='number')
def expr(k,l):return dict(key=k,label=l,mode='expression')
def field(k,l,labels):return dict(key=k,label=l,mode='single_choice',choices=[dict(label=x,value=x,text=y) for x,y in zip('ABCD',labels)])
def res(stem,mode,a,g,steps,fields=None,choices=None,diagram=None):
 return dict(stem=stem,answer_mode=mode,answer=a,givens=g,reference_steps=steps,fields=fields,choices=choices,diagram=diagram)
def choose(r,stem,g,steps,correct,others,diagram=None):
 arr=[correct]+list(others);assert len(set(arr))==len(arr);r.shuffle(arr)
 return res(stem,'single_choice','ABCD'[arr.index(correct)],dict(g,choice_texts=arr),steps,choices=[dict(label=x,text=y) for x,y in zip('ABCD',arr)],diagram=diagram)
def mf(stem,g,steps,arr,diagram=None):
 return res(stem,'multi_field',{k:str(v) for k,l,m,v in arr},g,steps,[num(k,l) if m=='number' else expr(k,l) if m=='expression' else field(k,l,m) for k,l,m,v in arr],diagram=diagram)
def svg(s,w=800,h=520):return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'+''.join(s)+'</svg>'
def line(a,b,dash=False,color='#263d40',width=3):
 return f'<line x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}" stroke="{color}" stroke-width="{width}"'+(' stroke-dasharray="8 7"' if dash else '')+'/>'
def txt(p,s,size=30,color='#263d40',anchor='middle'):
 return f'<text x="{p[0]:.2f}" y="{p[1]:.2f}" text-anchor="{anchor}" font-size="{size}" fill="{color}" font-family="sans-serif">{s}</text>'
def polygon(ps,fill='#e6f2f2'):
 return '<polygon points="'+' '.join(f'{p[0]:.2f},{p[1]:.2f}' for p in ps)+f'" fill="{fill}" stroke="#263d40" stroke-width="3"/>'
def circle(p,r=5):return f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="{r}" fill="#263d40"/>'
def ell(p,rx,ry,fill='none',dash=False):
 return f'<ellipse cx="{p[0]:.2f}" cy="{p[1]:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" fill="{fill}" stroke="#263d40" stroke-width="3"'+(' stroke-dasharray="8 7"' if dash else '')+'/>'
def projection(points):
 z={k:(x+0.49*y,-h-0.38*y) for k,(x,y,h) in points.items()}
 xs=[v[0] for v in z.values()];ys=[v[1] for v in z.values()];scale=min(570/(max(xs)-min(xs) or 1),360/(max(ys)-min(ys) or 1))
 return {k:(400+(v[0]-(min(xs)+max(xs))/2)*scale,255+(v[1]-(min(ys)+max(ys))/2)*scale) for k,v in z.items()}
def prism_points(a,b,h):
 return {'A':(0,0,0),'B':(a,0,0),'C':(0,b,0),'D':(0,0,h),'E':(a,0,h),'F':(0,b,h)}
def prism(a,b,h):
 points=prism_points(a,b,h);p=projection(points)
 z=[polygon([p[v] for v in 'ABED'],'#e9f5f7'),polygon([p[v] for v in 'BCFE'],'#d6e8ed'),polygon([p[v] for v in 'DEF'],'#f5fbff'),line(p['A'],p['C'],True),line(p['C'],p['F'],True)]
 offsets={'A':(-24,25),'B':(28,23),'C':(18,29),'D':(-25,-12),'E':(24,-8),'F':(20,-18)}
 for k in p:z.extend([circle(p[k]),txt((p[k][0]+offsets[k][0],p[k][1]+offsets[k][1]),k)])
 return svg(z)
def box_points(a,b,h):
 return dict(A=(0,0,0),B=(a,0,0),C=(a,b,0),D=(0,b,0),E=(0,0,h),F=(a,0,h),G=(a,b,h),H=(0,b,h))
def box(a,b,h,hole=None,diagonal=False):
 pts=box_points(a,b,h);p=projection(pts)
 z=[polygon([p[x] for x in 'ABFE'],'#e8f5f3'),polygon([p[x] for x in 'BCGF'],'#e4edf9'),polygon([p[x] for x in 'EFGH'],'#f8fbfd')]
 for u,v in [('A','D'),('C','D'),('D','H')]:z.append(line(p[u],p[v],True))
 if diagonal:z.append(line(p['A'],p['G'],True,'#a72b39',4))
 if hole:
  q=((p['E'][0]+p['G'][0])/2,(p['E'][1]+p['G'][1])/2);s=(p['F'][0]-p['E'][0])/a
  # Exact projected circle via parametric path (isometric oblique projection).
  points=[(q[0]+s*hole*(cos(i*pi/40)+.49*sin(i*pi/40)),q[1]-.38*s*hole*sin(i*pi/40)) for i in range(80)]
  z.append(polygon(points,'#b2d3d8'));z.append(txt((q[0],q[1]-42),f'半徑 {hole}'))
 else:
  offs={'A':(-24,25),'B':(-10,34),'C':(24,20),'D':(-10,24),'E':(-20,-10),'F':(16,27),'G':(25,-8),'H':(-9,-12)}
  for k in p:z.extend([circle(p[k]),txt((p[k][0]+offs[k][0],p[k][1]+offs[k][1]),k)])
 return svg(z)
def cylinder(r,h,inner=None):
 rx=min(185,40*r);ry=rx*.27;dy=max(110,min(245,26*h))
 top=(400,135);bot=(400,135+dy);x1=400-rx;x2=400+rx
 z=[f'<path d="M {x1} {top[1]} L {x1} {bot[1]} A {rx} {ry} 0 0 0 {x2} {bot[1]} L {x2} {top[1]} Z" fill="#e4f1f7" stroke="#263d40" stroke-width="3"/>',ell(top,rx,ry,'#d1e7ee')]
 if inner:
  z.append(ell(top,rx*inner/r,ry*inner/r,'white'));z.append(line(top,(400+rx*inner/r,135),False,'#3766a0'));z.append(txt((400+rx*inner/r/2,118),str(inner)))
  z.append(line(top,(400-rx,135),False,'#3766a0'));z.append(txt((400-rx/2,118),str(r)))
 else:z.append(line(top,(400+rx,135)));z.append(txt((400+rx/2,117),str(r)))
 z.append(line((x2+30,top[1]),(x2+30,bot[1])));z.append(txt((x2+62,135+dy/2),str(h)))
 return svg(z)
def cone_net(s,deg):
 rr=155;origin=(220,220);theta=deg*pi/180;a=(220+rr,220);b=(220+rr*cos(theta),220+rr*sin(theta))
 z=[f'<path d="M 220 220 L {a[0]} {a[1]} A {rr} {rr} 0 {int(deg>180)} 1 {b[0]:.3f} {b[1]:.3f} Z" fill="#e6f4ed" stroke="#263d40" stroke-width="3"/>',txt((315,204),str(s)),txt((220,182),f'{deg}°'),ell((600,254),80,80,'#e6f4ed'),txt((600,380),'底面圓')]
 return svg(z)
def net(r):
 # four squares across, up/down from the second; rotate or reflect geometry and shuffle labels.
 coords=[(0,1),(1,1),(2,1),(3,1),(1,0),(1,2)]
 twist=r.randrange(4);flip=r.choice([-1,1])
 def transform(p):
  x,y=p;x*=flip
  for i in range(twist):x,y=-y,x
  return x,y
 coords=list(map(transform,coords));mnx=min(x for x,y in coords);mny=min(y for x,y in coords);coords=[(x-mnx,y-mny) for x,y in coords]
 labels=list('甲乙丙丁戊己');r.shuffle(labels);i=r.randrange(6);opp=[2,3,0,1,5,4][i];options=[labels[j] for j in range(6) if j not in (i,opp)]
 z=[];dx=(max(x for x,y in coords)+1)*100;dy=(max(y for x,y in coords)+1)*100
 for (x,y),s in zip(coords,labels):
  x=400-dx/2+x*100;y=260-dy/2+y*100
  z.append(f'<rect x="{x}" y="{y}" width="100" height="100" fill="#e5f0f8" stroke="#263d40" stroke-width="3"/>');z.append(txt((x+50,y+60),s,36))
 return choose(r,f'將圖中的正方體展開圖摺回正方體，與「{labels[i]}」面相對的是哪一面？',dict(coords=coords,labels=labels,target=labels[i]),['沿共同邊摺起；相對的兩面不共用任何邊。'],labels[opp],r.sample(options,3),svg(z))
def pyramid(base,leg):
 pts={'A':(0,0,0),'B':(base,0,0),'C':(base/2,base*3**.5/2,0),'D':(base/2,base*3**.5/6,(leg*leg-base*base/3)**.5)}
 p=projection(pts);z=[polygon([p[v] for v in 'ABD'],'#e9f5f7'),polygon([p[v] for v in 'BCD'],'#d4e6e9'),line(p['A'],p['C'],True)]
 for k,v in p.items():z.extend([circle(v),txt((v[0]+(-23 if k=='A' else 22),v[1]+(-17 if k=='D' else 30)),k)])
 return svg(z)
def generate(kind,seed):
 r=Random(seed)
 if kind=='31_b01':
  p=prism_points(4,3,5)
  # Triangular prism A,B,C below, D,E,F above; ABC is right at A. Plane identities explicit.
  pool=[('AB','AD','垂直','line','line'),('BC','EF','平行','line','line'),('AB','CF','歪斜','line','line'),('BC','AD','歪斜','line','line'),('AD','ABC','垂直','line','plane'),('BC','DEF','平行','line','plane'),('AB','ADE','位於平面上','line','plane'),('ABC','DEF','平行','plane','plane'),('ABC','ABED','垂直','plane','plane'),('ABED','ACFD','垂直','plane','plane')]
  u,v,correct,ut,vt=r.choice(pool)
  name=lambda t,x:('線段 '+x if t=='line' else '平面 '+x)
  others=[x for x in (['垂直','平行','歪斜'] if ut==vt=='line' else ['垂直','平行','位於平面上'] if vt=='plane' and ut=='line' else ['垂直','平行','相交但不垂直']) if x!=correct]
  z=choose(r,f'如圖，直三角柱的兩個底面 ABC、DEF 互相平行，∠BAC = 90°，且側稜垂直於底面。判斷{name(ut,u)}與{name(vt,v)}的關係。',dict(points=p,u=u,v=v,ut=ut,vt=vt),['利用直角底面與側稜的垂直關係；平行須方向一致且不重合；歪斜線不共平面。'],correct,others,prism(4,3,5))
 elif kind=='31_b02':z=net(r)
 elif kind=='31_b03':
  a,b,c=r.choice([(3,4,5),(5,12,13),(6,8,10),(8,15,17)]);h=r.randint(3,12)
  z=mf(f'直三角柱的底面是直角三角形，兩股長分別為 {a}、{b} 公分，柱高 {h} 公分。求其體積與表面積。',dict(a=a,b=b,h=h),['底面積＝兩股乘積的一半。','斜邊用畢氏定理，側面積＝底面周長×柱高。'],[('volume','體積（立方公分）','number',F(a*b*h,2)),('area','表面積（平方公分）','number',a*b+(a+b+c)*h)],prism(a,b,h))
 elif kind=='31_b04':
  a,b,c=[r.randint(2,12) for _ in range(3)]
  z=res(f'長方體的長、寬、高分別為 {a}、{b}、{c} 公分。從頂點 A 到相對頂點 G，沿內部直線前進的距離最短是多少公分？答案化為最簡根式。','expression',simp(a*a+b*b+c*c),dict(a=a,b=b,h=c),['兩次畢氏定理：AG²＝長²+寬²+高²。'],diagram=box(a,b,c,diagonal=True))
 elif kind=='31_b05':
  i=r.randint(2,6);o=i+r.randint(1,4);h=r.randint(2,9)
  z=res(f'一個中空圓柱的外半徑為 {o} 公分，內半徑為 {i} 公分，高 {h} 公分。求材料的體積（以含 π 的精確式作答）。','expression',f'{(o*o-i*i)*h}*pi',dict(outer=o,inner=i,h=h),['外圓柱體積減去內部空洞的體積。'],diagram=cylinder(o,h,i))
 elif kind=='31_b06':
  n=r.randint(3,12)
  z=mf(f'一個角錐的底面是 {n} 邊形。求這個角錐的頂點數、面數與稜數。',dict(n=n),['有 n 個底面頂點及一個頂點，底面加 n 個側面，底稜與側稜各 n。'],[('vertices','頂點數','number',n+1),('faces','面數','number',n+1),('edges','稜數','number',2*n)])
 elif kind=='31_b07':
  s=r.choice([8,10,12,16,18,20,24]);deg=r.choice([60,90,120,135,180,240,270]);base=F(s*deg,360);co=base*base+s*base
  z=res(f'如圖為圓錐的展開示意圖：側面的扇形半徑 {s} 公分，圓心角 {deg}°。求圓錐的總表面積（包含底面，以含 π 的精確式作答）。','expression',f'{fs(co)}*pi',dict(s=s,deg=deg),['扇形弧長等於底圓周長，底面半徑＝扇形半徑×圓心角/360。','側面積加底面積。'],diagram=cone_net(s,deg))
 elif kind=='31_b08':
  s=r.choice([8,10,12,14,16]);h=r.randint(2,7);rr=r.randint(2,s//2-1)
  v=f'{s*s*h}-{rr*rr*h}*pi';c=2*rr*h-2*rr*rr;sa=f'{2*s*s+4*s*h}'+(f'+{c}*pi' if c>0 else f'{c}*pi' if c<0 else '')
  z=mf(f'正方柱的底邊長 {s} 公分，高 {h} 公分，從上底面中心垂直挖去半徑 {rr} 公分的貫通圓孔。求剩餘體積與全部露出的表面積（以含 π 的精確式作答；包含孔的內側曲面）。',dict(s=s,h=h,r=rr),['柱體體積減空洞。','原表面積減上下兩圓面，加孔內圓柱側面。'],[('volume','體積（立方公分）','expression',v),('area','表面積（平方公分）','expression',sa)],box(s,s,h,hole=rr))
 elif kind=='31_m01':
  a=r.randint(2,8);b=r.randint(2,8);h=r.randint(2,10);out=F(a*a*h,b*b);capacity=ceil(out)+r.randint(2,5)
  z=res(f'一個直圓柱容器的底面半徑為 {a} 公分，水面高度 {h} 公分。將水全部倒入另一底面半徑 {b} 公分、高 {capacity} 公分的空圓柱容器。忽略容器厚度且不溢出，求新水面高度（公分）。','number',fs(out),dict(a=a,b=b,h=h,capacity=capacity),['倒入前後水體積相同，π 可約去。'])
 elif kind=='31_m02':
  a=r.randint(6,14);b=r.randint(2,a-1)
  z=mf(f'一個長方形長 {a} 公分、寬 {b} 公分。(1) 以長邊為旋轉軸旋轉一周。(2) 改以短邊為軸旋轉一周。分別求所得圓柱的總表面積（以含 π 的精確式作答）。',dict(a=a,b=b),['旋轉軸長等於柱高，另一邊等於底面半徑。','兩個底圓面積加側面積。'],[('long_axis','以長邊為軸（平方公分）','expression',f'{2*b*(a+b)}*pi'),('short_axis','以短邊為軸（平方公分）','expression',f'{2*a*(a+b)}*pi')])
 elif kind=='ch3_e01':
  s=r.choice([2,4,6,8]);l=r.randint(2*s+1,3*s+3);b=s
  # equilateral base area sqrt(3)*s²/4; lateral triangle height sqrt(l²-(s/2)²).
  first=simp(3,F(s*s,4));second=simp(4*l*l-s*s,F(3*s,4));
  if second.endswith('sqrt(3)'):
   coeff=lambda t:F(t.split('*')[0]) if '*' in t else F(1)
   area=fs(coeff(first)+coeff(second))+'*sqrt(3)'
  else:area=first+'+'+second
  z=res(f'有兩種細棒，長度分別是 {s} 公分與 {l} 公分，各 5 根。選出其中 6 根組成一個底面為正三角形、三條側稜等長的三角錐。求全部表面積，答案用最簡根式表示。','expression',area,dict(short=s,long=l,available=5),['六條邊不可全部用同種長度。長棒若作底邊，兩短棒無法構成三角形。','因此短棒作底邊、長棒作側稜。底面是正三角形，三側面是相同等腰三角形。'],diagram=None)
 elif kind=='ch3_l01':
  l,w,h=[r.randint(3,12)*5 for _ in range(3)];div=r.choice([4000,5000,6000]);v=F(l*w*h,div)
  z=res(f'物流公司規定材積重量（公斤）＝包裹體積（立方公分）÷ {div}。某長方體箱長 {l}、寬 {w}、高 {h} 公分，求材積重量（公斤）。','number',fs(v),dict(l=l,w=w,h=h,div=div),['長×寬×高求體積，再除以換算除數。'])
 elif kind=='ch3_l02':
  l,w,h=[r.randint(3,12)*5 for _ in range(3)];div=r.choice([4000,5000,6000]);actual=F(r.randint(15,320),10);threshold=20;inc=F(1,2) if actual<=threshold else F(1);weight=ceil(actual/inc)*inc;v=F(l*w*h,div)
  # Avoid ambiguous tie of whichever billing basis.
  while v==weight:actual+=F(3,2);inc=F(1,2) if actual<=threshold else F(1);weight=ceil(actual/inc)*inc
  z=mf(f'某物流商材積重量（公斤）＝長×寬×高（公分）÷ {div}。實際重量若不超過 {threshold} 公斤，以 0.5 公斤為級距向上取整；超過則以 1 公斤為級距向上取整。材積重量不進位，最後取兩者較大者計費。現有箱子長 {l}、寬 {w}、高 {h} 公分，秤得 {float(actual):g} 公斤。求計費基準及重量。',dict(l=l,w=w,h=h,div=div,actual=fs(actual),threshold=threshold),['算材積重量，同時將實際重量依指定級距進位，取較大者。'],[('basis','計費基準',['材積重量','實際重量'],'A' if v>weight else 'B'),('weight','計費重量（公斤）','number',fs(max(v,weight)))])
 else:raise KeyError(kind)
 return dict(kind=kind,seed=seed,**z)
