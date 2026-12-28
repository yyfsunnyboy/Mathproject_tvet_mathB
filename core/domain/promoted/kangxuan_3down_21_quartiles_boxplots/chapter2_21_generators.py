from random import Random
from fractions import Fraction as F
from math import ceil
def fs(v):return str(F(v))
def disp(v):
 v=F(v)
 return str(v.numerator) if v.denominator==1 else str(float(v)) if v.denominator in (2,4,5,8,10) else str(v)
def tex(k,l):return dict(key=k,label=l,mode='number')
def field(k,l,labels):return dict(key=k,label=l,mode='single_choice',choices=[dict(label=x,value=x,text=y) for x,y in zip('ABCD',labels)])
def res(stem,mode,a,g,steps,fields=None,choices=None,diagram=None,table_data=None):
 return dict(stem=stem,answer_mode=mode,answer=a,givens=g,reference_steps=steps,fields=fields,choices=choices,diagram=diagram,table_data=table_data)
def choose(r,stem,g,steps,correct,others,diagram=None,table_data=None):
 arr=[correct]+list(others);assert len(set(arr))==len(arr);r.shuffle(arr)
 return res(stem,'single_choice','ABCD'[arr.index(correct)],dict(g,choice_texts=arr),steps,choices=[dict(label=x,text=y) for x,y in zip('ABCD',arr)],diagram=diagram,table_data=table_data)
def truth(stem,g,t,steps):return res(stem+'（A 正確，B 錯誤）','yes_no','A' if t else 'B',g,steps,choices=[dict(label='A',text='正確'),dict(label='B',text='錯誤')])
def mf(stem,g,steps,arr,diagram=None,table_data=None):
 return res(stem,'multi_field',{k:fs(v) if m=='number' else v for k,l,m,v in arr},g,steps,[tex(k,l) if m=='number' else field(k,l,m) for k,l,m,v in arr],diagram=diagram,table_data=table_data)
def q(v,p):
 n=len(v);i=F(n*p,4)
 return F(v[i.numerator-1]+v[i.numerator],2) if i.denominator==1 else F(v[ceil(i)-1])
def five(v):return [F(v[0]),q(v,1),q(v,2),q(v,3),F(v[-1])]
def data(r,n=None):
 n=n or r.choice([15,16,17,18,19,20,21,22,24]);return sorted(r.randint(20,99) for i in range(n))
explain=['將資料由小到大排列。','若 n×p/4 恰為整數，取該位與下一位平均；否則取向上取整的該位資料。']
def svg(s,w=900,h=520):return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'+''.join(s)+'</svg>'
def l(x,y,u,v,stroke='#2b4651',width=3):return f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{u:.2f}" y2="{v:.2f}" stroke="{stroke}" stroke-width="{width}"/>'
def t(x,y,s,size=28,anchor='middle'):return f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" font-size="{size}" fill="#223842" font-family="sans-serif">{s}</text>'
def rect(x,y,w,h,fill='#d6e9ef'):return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}" stroke="#2b4651" stroke-width="3"/>'
def box_elements(fives,labels,lo,hi,left,right,top,rowh,ticks,values=False,font=28):
 x=lambda v:left+(float(v)-lo)/(hi-lo)*(right-left)
 z=[]
 for i,(f,name) in enumerate(zip(fives,labels)):
  y=top+i*rowh
  z.append(t(left-17,y+8,name,font,'end'))
  a,b,c,d,e=map(x,f)
  z.extend([l(a,y,e,y),l(a,y-18,a,y+18),l(e,y-18,e,y+18),rect(b,y-27,max(d-b,1),54),l(c,y-27,c,y+27,'#193c4a',4)])
  if values:
   # Quartile scores are givens, displayed explicitly. Stagger labels to prevent overlap.
   for j,(xx,v) in enumerate(zip((a,b,c,d,e),f)):z.append(t(xx,y-38-(j%2)*26,disp(v),font-3))
 y=top+(len(fives)-1)*rowh+70;z.append(l(left,y,right,y))
 for v in ticks:z.extend([l(x(v),y,x(v),y+9),t(x(v),y+39,disp(v),font-4)])
 return z,y
def boxplots(fives,labels,lo=0,hi=100,step=10,values=False):
 row=140 if values else 100;top=90 if values else 65
 z,y=box_elements(fives,labels,lo,hi,125,845,top,row,list(range(lo,hi+1,step)),values)
 return svg(z,900,int(y+65))
def group_table(headers,rows):return dict(headers=headers,rows=rows)
def quartile_data(f):return [str(v) for v in f]
def compare(x,y):return 'A' if x>y else 'B' if x==y else 'C'
def band(x,f):
 assert x not in f[1:4]
 return 'A' if x>f[3] else 'B' if x>f[2] else 'C' if x>f[1] else 'D'
def nested(r):
 n=r.choice([64,72,80]);m=r.choice([12,16,20])
 for i in range(1000):
  school=sorted(r.sample(range(10,100),n));cls=sorted(r.sample(school,m));sf,cf=five(school),five(cls)
  if cf[3] not in sf[1:4] and sf[1] not in cf[1:4]:return school,cls,sf,cf
 raise RuntimeError('could not build consistent nested distribution')
def bar_chart_choices(r):
 n=20
 def frequencies():
  p=sorted(r.sample(range(1,n),4));return [b-a for a,b in zip([0]+p,p+[n])]
 def expand(f):return [i+1 for i,c in enumerate(f) for _ in range(c)]
 first=frequencies();f=five(expand(first));others=[]
 for i in range(2000):
  z=frequencies()
  if z!=first and z not in others and five(expand(z))!=f:others.append(z)
  if len(others)==3:break
 assert len(others)==3
 allf=[first]+others;r.shuffle(allf);correct='ABCD'[allf.index(first)]
 # Common scale, exactly one matching five-number summary.
 chart,y=box_elements([f],['分布'],1,5,120,870,60,80,range(1,6),False)
 for i,cnt in enumerate(allf):
  col=i%2;row=i//2;ox=col*470+55;oy=225+row*305;left=ox+55;bottom=oy+235
  z=[t(ox+10,oy+25,'ABCD'[i],32),l(left,bottom,left+365,bottom),l(left,bottom,left,oy+43)]
  mx=max(max(a) for a in allf);scale=185/mx
  for v in range(0,mx+1,2):z.extend([l(left-7,bottom-v*scale,left,bottom-v*scale),t(left-23,bottom-v*scale+6,v,22)])
  for j,v in enumerate(cnt):
   x=left+27+70*j;z.extend([rect(x-22,bottom-v*scale,44,v*scale,'#bcdce2'),t(x,bottom-v*scale-7,v,24),t(x,bottom+29,j+1,26)])
  chart.extend(z)
 return f,allf,correct,svg(chart,1000,850)
def generate(kind,seed):
 r=Random(seed)
 if kind=='21_b01':
  d=data(r);f=five(d)
  z=mf('以下是某組資料，由小到大排列：\n'+'、'.join(map(str,d))+'。\n求 Q₁、Q₂、Q₃。',dict(data=d),explain,[('q1','第一四分位數 Q₁','number',f[1]),('q2','第二四分位數 Q₂','number',f[2]),('q3','第三四分位數 Q₃','number',f[3])])
 elif kind=='21_b02':
  xs=list(range(r.randint(0,2),r.randint(7,10)));cnt=[r.randint(2,12) for _ in xs];d=[x for x,n in zip(xs,cnt) for _ in range(n)];f=five(d)
  z=mf('下表為某次測驗的得分與次數分配。求第一及第三四分位數。',dict(values=xs,frequency=cnt),explain,[('q1','Q₁','number',f[1]),('q3','Q₃','number',f[3])],table_data=group_table(['得分','人數'],list(zip(xs,cnt))))
 elif kind=='21_b03':
  for _ in range(200):
   counts=[r.randint(3,10) for _ in range(6)];n=sum(counts);i=F(3*n,4);rr=[ceil(i)] if i.denominator!=1 else [int(i),int(i)+1]
   group=lambda j:next(k for k in range(6) if j<=sum(counts[:k+1]))
   if len({group(x) for x in rr})==1:break
  else:raise RuntimeError('group rank')
  x=group(rr[0]);bounds=[f'{20+10*j}～未滿{30+10*j}' for j in range(6)]
  z=choose(r,'下表為一組成績的分組次數分配。依四分位數位置，第三四分位數 Q₃ 落在哪一組？',dict(frequency=counts,bounds=bounds),explain,bounds[x],r.sample([v for v in bounds if v!=bounds[x]],3),table_data=group_table(['分數範圍','人數'],list(zip(bounds,counts))))
 elif kind=='21_b04':
  d=data(r,r.choice([15,16,19,20]));f=five(d)
  z=mf('以下為一組已排序的觀測值：\n'+'、'.join(map(str,d))+'。\n求製作盒狀圖所需要的五數摘要。',dict(data=d),explain,[(k,l,'number',v) for k,l,v in zip(['min','q1','q2','q3','max'],['最小值','Q₁','Q₂','Q₃','最大值'],f)])
 elif kind=='21_b05':
  a=sorted(r.sample(range(10,100,5),5));b=sorted(r.sample(range(10,100,5),5))
  labels=['甲較大','兩者相等','乙較大'];z=mf('根據甲、乙兩組資料的盒狀圖，比較下列三項統計量的大小。',dict(a=a,b=b),['中位數讀盒內線；全距為最大值減最小值；四分位距為 Q₃−Q₁。'],[('median','中位數',labels,compare(a[2],b[2])),('range','全距',labels,compare(a[4]-a[0],b[4]-b[0])),('iqr','四分位距',labels,compare(a[3]-a[1],b[3]-b[1]))],boxplots([a,b],['甲','乙'],step=5))
 elif kind=='21_m01':
  f,arr,correct,diagram=bar_chart_choices(r);z=res('上方盒狀圖為一組 20 筆資料的摘要。下方哪一個長條圖與它相符？','single_choice',correct,dict(five=quartile_data(f),frequency_options=arr),explain,choices=[dict(label=x,text=f'圖 {x}') for x in 'ABCD'],diagram=diagram)
 elif kind=='21_m02':
  d=sorted(r.sample(range(1,36),12));known=d.copy();known[5]='z';known[8]='x';known[9]='y';mean=F(sum(d),12);q3=q(d,3)
  z=res('12 筆資料由小到大依序為：\n'+'、'.join(map(str,known))+f'。已知第三四分位數 Q₃ = {disp(q3)}，平均數為 {disp(mean)}，求中位數 Q₂。','number',fs(q(d,2)),dict(known=known,mean=fs(mean),q3=fs(q3)),['Q₃ 為第9、10筆的平均，先求 x+y。','由總和＝12×平均數求 z，再算第6、7筆平均。'])
 elif kind=='ch2_c01':
  claim=r.choice(['至少75%的資料小於或等於 Q₃，且至少25%的資料大於或等於 Q₃。','至少75%的資料大於或等於 Q₃。','恆有恰好75%的資料嚴格小於 Q₃。']);z=truth(claim,dict(statement=claim),claim.startswith('至少75%的資料小於或等於'),['四分位數描述排序位置，須考慮重複數值，因此採至少與含等號。'])
 elif kind=='ch2_c02':
  claim=r.choice(['最大值−最小值','Q₃−Q₁','最大值−Q₂']);z=truth('一組資料的全距＝'+claim+'。',dict(claim=claim),claim=='最大值−最小值',['全距描述整體跨度，四分位距描述中間半數跨度。'])
 elif kind=='ch2_c03':
  yes=r.choice([True,False]);claim='知道一組資料的最小值、Q₁、Q₂、Q₃、最大值，就可以畫出該資料的盒狀圖。' if yes else '只知道一組資料的平均數和最大值，就一定可以畫出唯一的盒狀圖。'
  z=truth(claim,dict(statement=claim),yes,['盒狀圖由五數摘要決定。'])
 elif kind=='ch2_c04':
  yes=r.choice([True,False]);claim='相鄰四分位數的距離不一定相同。' if yes else '根據四分位數定義，Q₃−Q₂ 一定等於 Q₂−Q₁。'
  z=truth(claim,dict(statement=claim),yes,['四分位數分割資料排序，不要求相同的分數間距。'])
 elif kind=='ch2_u01':
  a=sorted(r.sample(range(10,100,5),5));corr='中位數、全距、四分位距';z=choose(r,'從下列盒狀圖本身，一定能確定哪一組統計量？',dict(five=a),['盒狀圖給出五數摘要；不能單靠它求平均數、眾數或資料總筆數。'],corr,['平均數、全距、中位數','眾數、四分位距、全距','資料總筆數、中位數、全距'],diagram=boxplots([a],['資料'],step=5))
 elif kind=='ch2_u02':
  a=r.randint(40,70);b=a+r.randint(8,20);corr=f'至少有 25% 資料小於或等於 {a}'
  z=choose(r,f'一組測驗成績的 Q₁ = {a}、Q₃ = {b}，下列敘述何者必然正確？',dict(q1=a,q3=b),['第一四分位數的定義可推出至少約四分之一資料小於或等於該數。'],corr,[f'中位數一定等於 {disp(F(a+b,2))}',f'至少有 75% 資料大於或等於 {b}',f'至少有 25% 資料嚴格小於 {a}'])
 elif kind=='ch2_u04':
  arr=[]
  while len(arr)<4:
   a=sorted(r.sample(range(10,100,5),5))
   if a[3]-a[1] not in [x[3]-x[1] for x in arr]:arr.append(a)
  x=max(range(4),key=lambda i:arr[i][3]-arr[i][1]);z=res('四組資料的盒狀圖如下，哪一組的四分位距最大？','single_choice','ABCD'[x],dict(fives=arr),['四分位距是 Q₃−Q₁，也就是長方盒的寬度。'],choices=[dict(label=k,text=f'圖 {k}') for k in 'ABCD'],diagram=boxplots(arr,list('ABCD'),step=10))
 elif kind=='ch2_k01':
  d=data(r,r.choice([16,20,24]));f=five(d)
  z=mf('已將一組資料由小到大排列：\n'+'、'.join(map(str,d))+'。\n求全距，再填出製作盒狀圖所需的五數摘要。',dict(data=d),explain+['全距＝最大值−最小值。'],[('range','全距','number',f[4]-f[0])]+[(k,l,'number',v) for k,l,v in zip(['min','q1','q2','q3','max'],['最小值','Q₁','Q₂','Q₃','最大值'],f)])
 elif kind=='ch2_k04a':
  school,cls,sf,cf=nested(r);n=len(cls);j=r.choice([1,2,3]);value=cf[j]
  z=res(f'下圖為某班 {n} 人以及全體 {len(school)} 人的成績盒狀圖。已知該班 Q{j} = {disp(value)} 分。該班至少有幾人得分小於或等於此分數？','number',fs(F(n*j,4)),dict(school=school,cls=cls,j=j),['依第 j 四分位數位置，至少 n×j/4 人。'],diagram=boxplots([cf,sf],['班級','全體'],values=True,step=10))
 elif kind=='ch2_k04b':
  school,cls,sf,cf=nested(r);labels=['前 25%','介於前 25%～50%','介於前 50%～75%','後 25%']
  z=mf(f'下圖為某班及全體的成績盒狀圖。沒有同分，以四分位數帶估計排名（非精確名次）。\n(1) 若分數等於該班 Q₃ = {disp(cf[3])}，在全體約落在哪個排名區間？\n(2) 若分數等於全體 Q₁ = {disp(sf[1])}，在該班約落在哪個排名區間？',dict(school=school,cls=cls),['將分數與對應群組的 Q₁、Q₂、Q₃ 比較，找出落在哪個四分位帶。'],[('school_band','(1) 全體排名區間',labels,band(cf[3],sf)),('class_band','(2) 班級排名區間',labels,band(sf[1],cf))],boxplots([cf,sf],['班級','全體'],values=True,step=10))
 else:raise KeyError(kind)
 return dict(kind=kind,seed=seed,**z)
