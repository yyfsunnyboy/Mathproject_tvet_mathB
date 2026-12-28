from random import Random
from fractions import Fraction as F
from math import ceil
def fs(x):return str(F(x))
def ds(x):
 x=F(x);return str(x.numerator) if x.denominator==1 else str(x)
def vertex(a,h,k,display=True):
 a=F(a);p='x' if not h else '(x'+('−' if h>0 else '+')+str(abs(h))+')'
 if display:
  s='' if a==1 else '−' if a==-1 else ds(a).replace('-','−')
  return s+p+'²'+(('+' if k>0 else '−')+ds(abs(k)) if k else '')
 p=p.replace('−','-');s='' if a==1 else '-' if a==-1 else '('+fs(a)+')*'
 return s+p+'^2'+(('+' if k>0 else '-')+fs(abs(k)) if k else '')
def number(k,l):return dict(key=k,label=l,mode='number')
def field(k,l,labels):
 return dict(key=k,label=l,mode='single_choice',choices=[dict(label=x,value=x,text=y) for x,y in zip('ABCD',labels)])
def answer(stem,mode,a,g,steps,fields=None,choices=None,diagram=None,table_data=None):
 return dict(stem=stem,answer_mode=mode,answer=a,givens=g,reference_steps=steps,fields=fields,choices=choices,diagram=diagram,table_data=table_data)
def mf(stem,g,steps,values,labels,opts=None,diagram=None,table_data=None):
 opts=opts or {};return answer(stem,'multi_field',{k:fs(v) if k not in opts else v for k,v in values.items()},g,steps,[field(k,labels[k],opts[k]) if k in opts else number(k,labels[k]) for k in values],diagram=diagram,table_data=table_data)
def choice(r,stem,g,steps,corr,wrong,diagram=None):
 q=[corr]+list(wrong);assert len(set(q))==4;r.shuffle(q);g=dict(g,choice_texts=q)
 return answer(stem,'single_choice','ABCD'[q.index(corr)],g,steps,choices=[dict(label=x,text=y) for x,y in zip('ABCD',q)],diagram=diagram)
def truth(stem,g,t,steps):
 return answer(stem+'（A 正確，B 錯誤）','yes_no','A' if t else 'B',g,steps,choices=[dict(label='A',text='正確'),dict(label='B',text='錯誤')])
def plot(curves,xmin,xmax,ymin,ymax,points):
 # Only use mathematical givens in labels. Coordinates fit within padded canvas.
 W,H=840,510;left,top,pw,ph=76,50,700,398
 def xy(x,y):return (left+(x-xmin)/(xmax-xmin)*pw,top+(ymax-y)/(ymax-ymin)*ph)
 def ln(x1,y1,x2,y2,color='#555',dash=''):
  a,b=xy(x1,y1);c,d=xy(x2,y2);return f'<line x1="{a:.2f}" y1="{b:.2f}" x2="{c:.2f}" y2="{d:.2f}" stroke="{color}" stroke-width="2.5" {dash}/>'
 def txt(x,y,s):
  return f'<text x="{x:.2f}" y="{y:.2f}" font-size="28" font-family="sans-serif" fill="#222">{s}</text>'
 items=[ln(xmin,0,xmax,0),ln(0,ymin,0,ymax)]
 a,b=xy(xmax,0);items.append(txt(a+12,b+10,'x'));a,b=xy(0,ymax);items.append(txt(a+9,b-12,'y'))
 a,b=xy(0,0);items.append(txt(a-30,b+32,'O'))
 for a,h,k in curves:
  pts=[]
  for i in range(241):
   x=xmin+(xmax-xmin)*i/240;y=float(a)*(x-h)**2+k
   if ymin<=y<=ymax:pts.append(xy(x,y))
  if len(pts)>1:items.append('<polyline fill="none" stroke="#28629c" stroke-width="3.5" points="'+' '.join(f'{x:.2f},{y:.2f}' for x,y in pts)+'"/>')
 for x,y,label,dx,dy in points:
  a,b=xy(x,y);items.append(f'<circle cx="{a:.2f}" cy="{b:.2f}" r="5" fill="#222"/>');items.append(txt(a+dx,b+dy,label))
 return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 510" width="840" height="510">' + ''.join(items)+'</svg>'
def generate(kind,seed):
 r=Random(seed);a=r.choice([F(-3),F(-2),F(-1),F(-1,2),F(1,2),F(1),F(2),F(3)]);h=r.randint(-4,4);k=r.randint(-6,6)
 g=dict(a=fs(a),h=h,k=k);f=vertex(a,h,k)
 if kind=='11_b01':
  cases=[('二次',f),('一次',str(r.randint(1,8))+'x'+('+' if k>=0 else '−')+str(abs(k))),('常數',str(r.randint(2,12))),('平方項為零',str(r.randint(1,8))+'x²−'+str(0)+'x²')] 
  # Last branch uses equal cancelling quadratic coefficients, otherwise it is actually quadratic.
  coef=r.randint(1,8);cases[-1]=('平方項抵銷',f'{coef}x²−{coef}x²+{r.randint(1,5)}x')
  typ,s=r.choice(cases);claim=r.choice([True,False])
  return dict(kind=kind,seed=seed,**truth(f'y = {s} 是 x 的'+('二次函數' if claim else '非二次函數')+'。',{'expression':s,'claim_quadratic':claim},(typ=='二次')==claim,['二次函數化簡後最高次項必為非零的二次項。']))
 if kind=='11_b02':
  co=r.sample([F(1,4),F(1,3),F(1,2),F(2,3),F(1),F(2),F(3),F(4)],4);co=[c*r.choice([-1,1]) for c in co]
  order=' < '.join(sorted('甲乙丙丁',key=lambda v:-abs(co['甲乙丙丁'.index(v)])))
  import itertools
  possible=[' < '.join(v) for v in itertools.permutations('甲乙丙丁') if ' < '.join(v)!=order]
  z=choice(r,'比較下列二次函數圖形的開口寬度，由窄到寬排列：\n'+'；'.join(f'{v}：y = {vertex(c,0,0)}' for v,c in zip('甲乙丙丁',co))+'。',{'coefficients':[fs(v) for v in co]},['二次項係數絕對值越大，開口越窄。'],order,r.sample(possible,3))
 elif kind=='11_b03':
  xs=[h+j for j in range(-2,3)];vals={f'y{i+1}':a*(x-h)**2+k for i,x in enumerate(xs)};labs={f'y{i+1}':f'x = {x} 時的 y' for i,x in enumerate(xs)}
  vals.update(vx=h,vy=k,axis=h);labs.update(vx='頂點 x 坐標',vy='頂點 y 坐標',axis='對稱軸 x =')
  z=mf(f'已知二次函數 y = {f}。先求表列的 5 個點，再填出頂點與對稱軸，作為描繪拋物線的依據。',dict(g,xs=xs),['將各 x 代入函數。','頂點為 (h,k)，對稱軸 x=h。'],vals,labs,table_data={'headers':['x','待求 y'],'rows':[[x,'?'] for x in xs]})
 elif kind=='11_b04':
  n=1 if k==0 else 2 if a*k<0 else 0
  z=mf(f'觀察二次函數 y = {f}，判斷其圖形特徵。',g,['a 正則開口向上，負則向下。','頂點 (h,k)，令 y=0 求 x 軸交點。'],dict(direction='A' if a>0 else 'B',vx=h,vy=k,axis=h,intersections=n),dict(direction='開口方向',vx='頂點 x 坐標',vy='頂點 y 坐標',axis='對稱軸 x =',intersections='與 x 軸交點個數'),{'direction':['向上','向下']})
 elif kind=='11_b05a':
  dx=r.choice([-4,-3,-2,1,2,4]);dy=r.choice([-5,-3,-2,1,3,5])
  z=answer(f'將 y = {f} 的圖形向'+('右' if dx>0 else '左')+f'平移 {abs(dx)} 單位，再向'+('上' if dy>0 else '下')+f'平移 {abs(dy)} 單位。求平移後的二次函數（只填 y 右邊的式子）。','expression',vertex(a,h+dx,k+dy,False),dict(g,dx=dx,dy=dy),['水平與垂直平移只改變頂點位置，不改變二次項係數。'])
 elif kind=='11_b05b':
  dx=r.choice([-4,-3,-2,1,2,4]);dy=r.choice([-5,-3,-2,1,3,5]);h2=h+dx;k2=k+dy
  z=mf(f'將 y = {f} 平移後得到 y = {vertex(a,h2,k2)}。求水平、垂直平移量（向右、向上填正數，向左、向下填負數）。',dict(g,h2=h2,k2=k2),['比較兩圖形頂點坐標的變化量。'],dict(dx=dx,dy=dy),dict(dx='水平平移量',dy='垂直平移量'))
 elif kind=='11_b06':
  z=mf(f'已知二次函數 y = {f}，求圖形頂點，並判斷此函數的最大值或最小值。',g,['頂點 (h,k)；在 x=h 時取得極值 k。','a 正取最小值，a 負取最大值。'],dict(vx=h,vy=k,extreme='A' if a<0 else 'B'),dict(vx='頂點 x（取得極值時的 x）',vy='頂點 y（極值）',extreme='極值種類'),{'extreme':['最大值','最小值']})
 elif kind=='11_b07':
  x=h+r.choice([-3,-2,-1,1,2,3]);y=a*(x-h)**2+k
  z=answer(f'某二次函數的圖形頂點為 ({h}, {k})，且通過點 ({x}, {ds(y)})。求此二次函數（只填 y 右邊的式子）。','expression',vertex(a,h,k,False),dict(g,x=x,y=fs(y)),['設 y=a(x−h)²+k，代入已知點求 a。'])
 elif kind=='11_b08':
  x=h+r.choice([-3,-2,-1,1,2,3]);y=a*(x-h)**2+k
  z=mf(f'將 y = {vertex(a,0,0)} 平移後，對稱軸為 x = {h}，並通過 ({x}, {ds(y)})。求平移後圖形的頂點坐標。',dict(g,x=x,y=fs(y)),['平移後仍有相同二次項係數。','代入 x 與 y 求頂點高度。'],dict(vx=h,vy=k),dict(vx='頂點 x',vy='頂點 y'))
 elif kind=='11_m01':
  k=r.choice([-5,-4,-3,3,4,5]);a=F(1 if k<0 else -1);d=r.sample(range(1,6),3);xs=[h+j*r.choice([-1,1]) for j in d];ys=[int(a*(x-h)**2+k) for x in xs];order=' < '.join(sorted('pqr',key=lambda v:ys['pqr'.index(v)]))
  import itertools
  wrong=[' < '.join(v) for v in itertools.permutations('pqr') if ' < '.join(v)!=order]
  z=choice(r,f'某二次函數圖形頂點為 ({h}, {k})，與 x 軸交於兩個不同的點，且通過 ({xs[0]}, p)、({xs[1]}, q)、({xs[2]}, r)。比較 p、q、r 的大小。',dict(h=h,k=k,xs=xs),['由頂點高度及有兩個 x 軸交點判斷開口方向。','與對稱軸距離越遠，函數值隨開口方向增減。'],order,r.sample(wrong,3))
 elif kind=='11_m02':
  h=r.randint(2,5);land=h+r.randint(h+1,h+4);a=-r.choice([F(1,2),F(1),F(2)]);k=-a*(land-h)**2;start=a*h*h+k
  z=answer(f'一顆球沿拋物線飛行，以水平距離 x（公尺）與高度 y（公尺）表示。從 (0, {ds(start)}) 出發，在 x = {h} 時最高，最後在 ({land}, 0) 落地。求最高高度（公尺）。','number',fs(k),dict(h=h,land=land,start=fs(start)),['設 y=a(x−h)²+k，代入起點與落地點聯立。'])
 elif kind=='ch1_e01':
  p=r.randint(4,6);q=p+r.randint(2,4);d1=r.randint(2,3);d2=r.randint(2,4);x1,x2=p-d1,p+d1;x3,x4=q-d2,q+d2
  while len({x1,x2,x3,x4})<4 or min(x1,x3)<1:
   q+=1;x3,x4=q-d2,q+d2
  y=r.randint(4,8);curves=[(F(y,d1*d1),p,0),(F(y,d2*d2),q,0)];points=[(v,y,l,-12,-14) for v,l in zip(sorted([x1,x2,x3,x4]),'ABCD')]
  dia=plot(curves,0,max(x2,x4)+2,-1,y+2,points)
  z=answer(f'兩條開口向上的拋物線頂點都在 x 軸上。同一條水平線與第一條拋物線交於 x = {x1}、{x2}，與第二條交於 x = {x3}、{x4}。求兩個頂點的距離。','number',fs(q-p),dict(x1=x1,x2=x2,x3=x3,x4=x4),['同高度兩交點的中點是對稱軸；計算兩個中點的差。'],diagram=dia)
 elif kind=='ch1_l01':
  h=r.randint(3,12);k=r.randint(6,20);corr=f'y = a(x−{h})²+{k}';wrong=[f'y = a(x+{h})²+{k}',f'y = a(x−{h})²+{k-2}',f'y = a(x−{h+2})²+{k}']
  z=choice(r,f'球的水平位置為 x，高度為 y。已知 x = {h} 公尺時高度達到最大值 {k} 公尺。若 a < 0，下列何者為可能的運動軌跡？',dict(h=h,k=k),['最高點即頂點 (h,k)，且開口向下。'],corr,wrong)
 elif kind=='ch1_l02':
  end=r.randint(6,16);first=r.randint(1,5);last=first+r.choice([-1,0,1])*r.randint(1,3);last=max(0,last)
  corr='尚未到達最高點，因為終點比起點高' if last>first else '已越過最高點，因為終點比起點低' if last<first else '恰在最高點，因為起終點高度相同'
  options=['尚未到達最高點，因為終點比起點高','已越過最高點，因為終點比起點低','恰在最高點，因為起終點高度相同','一定無法判斷最高點所在側']
  z=choice(r,f'物體沿開口向下的拋物線移動，起點 (0, {first})，終點 ({end}, {last})，且在兩點之間經過最高點。當水平距離為兩點的中點 x = {ds(F(end,2))} 時，何者正確？',dict(start=first,end_height=last,end_x=end),['兩端對稱時中點是頂點；若右端較高，頂點在中點右側，反之亦然。'],corr,[x for x in options if x!=corr])
 else:raise KeyError(kind)
 return dict(kind=kind,seed=seed,**z)
