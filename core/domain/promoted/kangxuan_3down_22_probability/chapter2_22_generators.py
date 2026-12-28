from random import Random
from fractions import Fraction as F
from math import gcd
def fs(v):return str(F(v))
def tex(k,l):return dict(key=k,label=l,mode='number')
def res(stem,mode,a,g,steps,fields=None,choices=None,diagram=None,table_data=None):
 return dict(stem=stem,answer_mode=mode,answer=a,givens=g,reference_steps=steps,fields=fields,choices=choices,diagram=diagram,table_data=table_data)
def choose(r,stem,g,steps,correct,others,table_data=None,diagram=None):
 arr=[correct]+list(others);assert len(set(arr))==len(arr);r.shuffle(arr)
 return res(stem,'single_choice','ABCD'[arr.index(correct)],dict(g,choice_texts=arr),steps,choices=[dict(label=x,text=y) for x,y in zip('ABCD',arr)],diagram=diagram,table_data=table_data)
def truth(stem,g,t,steps):return res(stem+'（A 正確，B 錯誤）','yes_no','A' if t else 'B',g,steps,choices=[dict(label='A',text='正確'),dict(label='B',text='錯誤')])
def mf(stem,g,steps,arr,diagram=None,table_data=None):return res(stem,'multi_field',{k:fs(v) for k,l,v in arr},g,steps,[tex(k,l) for k,l,v in arr],diagram=diagram,table_data=table_data)
def prob(c,n):return F(c,n)
def table(headers,rows):return dict(headers=headers,rows=rows)
def svg(s,w=900,h=500):return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'+''.join(s)+'</svg>'
def ln(a,b,color='#2b4651'):return f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{color}" stroke-width="3"/>'
def txt(a,s,size=30):return f'<text x="{a[0]}" y="{a[1]}" text-anchor="middle" font-size="{size}" fill="#223842" font-family="sans-serif">{s}</text>'
def circ(a,fill='#fff'):return f'<circle cx="{a[0]}" cy="{a[1]}" r="8" fill="{fill}" stroke="#2b4651" stroke-width="3"/>'
def routes(a,b,i):
 left=(70,250);mid=(450,250);right=(830,250);z=[]
 for k in range(a):
  y=70+360*k/max(1,a-1);pt=(260,y)
  z.extend([ln(left,pt),ln(pt,mid),txt((260,y-14),f'{k+1}')])
 for k in range(b):
  y=70+360*k/max(1,b-1);pt=(640,y)
  z.extend([ln(mid,pt),ln(pt,right)])
  if k==i:z.extend([circ(pt,'#96becd'),txt((640,y-15),'B')])
  else:z.append(txt((640,y-15),f'{k+1}'))
 for pt,name,offset in [(left,'起點',40),(mid,'A',40),(right,'終點',40)]:
  z.extend([circ(pt),txt((pt[0],pt[1]+offset),name)])
 return svg(z)
def tree(m):
 # A first choice branches to m nodes; every node has m independent second choices.
 root=(450,40);z=[circ(root),txt((450,24),'起點',26)]
 for i in range(m):
  cx=90+(720*i/max(1,m-1));p=(cx,190)
  z.extend([ln(root,p),circ(p),txt((cx,165),str(i+1),32)])
  for j in range(m):
   q=(cx+(j-(m-1)/2)*min(36,150/m),330);z.extend([ln(p,q),circ(q),txt((q[0],365),str(j+1),26)])
 return svg(z,900,410)
def generate(kind,seed):
 r=Random(seed)
 if kind=='22_b01':
  cnt=[r.randint(1,5),r.randint(6,15),r.randint(16,30),r.randint(25,50),r.randint(40,80)];n=sum(cnt);j=r.randint(2,4);k=r.randint(1,3)
  z=mf(f'摸獎箱中共有 {n} 張等可能被抽中的獎券，各類張數如下。求抽中第 {j+1} 類與抽中第 1～{k+1} 類任一獎的機率。',dict(counts=cnt,target=j,union_end=k),['等可能事件機率＝符合條件張數÷總張數。'],[('one',f'第 {j+1} 類的機率',F(cnt[j],n)),('union',f'第 1～{k+1} 類的任一獎',F(sum(cnt[:k+1]),n))],table_data=table(['類別','張數'],[[str(i+1),c] for i,c in enumerate(cnt)]))
 elif kind=='22_b02':
  cnt=[r.randint(2,10) for _ in range(3)];n=sum(cnt);j=r.randrange(3);color=['紅','藍','黃'][j]
  z=mf(f'袋內有紅球 {cnt[0]} 顆、藍球 {cnt[1]} 顆、黃球 {cnt[2]} 顆，所有球等可能被抽中。\n(1) 首次抽中{color}球的機率？\n(2) 已知第一次抽中{color}球且不放回，再抽中{color}球的機率？',dict(counts=cnt,target=j),['首次目標數除以總數。','已抽走一顆目標色，目標數與總數都減一。'],[('first','(1) 機率',F(cnt[j],n)),('conditional','(2) 機率',F(cnt[j]-1,n-1))])
 elif kind=='22_b03':
  n=r.randint(18,50);a,b=r.sample(range(2,8),2);lcm=a*b//gcd(a,b)
  z=mf(f'從 1 到 {n}（含兩端）的整數中等可能抽取一個數。求它\n(1) 為 {a} 的倍數；\n(2) 為 {b} 的倍數；\n(3) 既不是 {a} 也不是 {b} 的倍數之機率。',dict(n=n,a=a,b=b),['分別數出倍數個數；同時是兩者倍數者只計一次。','用全部數量扣掉至少為一種倍數的個數。'],[('pa','(1) 機率',F(n//a,n)),('pb','(2) 機率',F(n//b,n)),('neither','(3) 機率',F(n-n//a-n//b+n//lcm,n))])
 elif kind=='22_b04':
  m=r.randint(3,5)
  z=mf(f'兩位同學各自獨立且等可能地從 {m} 個座位區選擇一區。圖示表示兩人的選擇關係。求 (1) 所有有序選擇的個數；(2) 兩人選在同一區的機率。',dict(m=m),['第一人有 m 種，第二人各有 m 種。','兩人選同區共有 m 種。'],[('count','(1) 個數',m*m),('prob','(2) 機率',F(1,m))],diagram=tree(m))
 elif kind=='22_m01':
  a,b=r.randint(2,5),r.randint(2,5);i=r.randrange(b)
  z=mf(f'由起點至 A 可選 {a} 條不同路線，由 A 至終點可選 {b} 條不同路線，其中恰有一條會經過 B，如圖。將所有完整路線視為等可能。求完整路線數、經過 A 的機率及經過 B 的機率。',dict(a=a,b=b,optional=i),['每條前段可搭配任一後段。','完整路線都經 A；每條前段都有剛好一條後段經 B。'],[('count','完整路線數',a*b),('mandatory','經過 A 的機率',1),('optional','經過 B 的機率',F(1,b))],diagram=routes(a,b,i))
 elif kind=='22_m02':
  n=r.randint(5,10);k=r.randint(2,n-1)
  z=res(f'有 1 至 {n} 號各一張不同的卡片，先取出 {k} 號。再自剩下的卡片依序等可能抽出兩張，不放回。求這三張卡片號碼的中位數恰為 {k} 的機率。','number',fs(F(2*(k-1)*(n-k),(n-1)*(n-2))),dict(n=n,k=k),['其餘兩張須一張小於 k、一張大於 k；兩種取出順序均可。'])
 elif kind=='ch2_c05':
  event=r.choice(['不可能發生','必定發生']);claim=r.choice([0,1]);z=truth(f'{event}的事件，其發生機率等於 {claim}。',dict(event=event,claim=claim),claim==(0 if event=='不可能發生' else 1),['必然事件機率為1，不可能事件機率為0。'])
 elif kind=='ch2_c06':
  n=r.randint(3,12);equal=r.choice([True,False]);claim=f'某試驗有 {n} 個可能結果，'+('每個結果發生機會相同，則每個結果的機率皆為 1/'+str(n)+'。' if equal else '即使各結果的機會不同，每個結果的機率也必定為 1/'+str(n)+'。')
  z=truth(claim,dict(n=n,equal=equal),equal,['只有各結果等可能時，每個結果的機率才同為 1/n。'])
 elif kind=='ch2_c07':
  n=2*r.randint(3,15);claim=r.choice([True,False]);z=truth(f'將公平硬幣投擲 {n} 次，'+('必定恰有一半次數出現正面。' if claim else '不一定恰有一半次數出現正面。'),dict(n=n,claim_equal_certain=claim),not claim,['每次正面機率為1/2，不代表有限次試驗結果必定正反各半。'])
 elif kind=='ch2_c08':
  cnt=[r.randint(2,10) for _ in range(3)];n=sum(cnt);j=r.randrange(3);p=F(cnt[j],n);claim=r.choice([p]+[x for x in [F(1,3),F(cnt[(j+1)%3],n),F(cnt[j]+1,n)] if x!=p])
  z=truth(f'一袋有 1 號球 {cnt[0]} 顆、2 號球 {cnt[1]} 顆、3 號球 {cnt[2]} 顆，等可能取出一球。抽中 {j+1} 號球的機率為 {fs(claim)}。',dict(counts=cnt,target=j,claim=fs(claim)),p==claim,['符合指定球號的數量除以所有球的數量。'])
 elif kind=='ch2_u03':
  for _ in range(100):
   a=[r.randint(2,10) for i in range(3)];b=[r.randint(2,10) for i in range(3)]
   if sum(a)!=sum(b) and any(F(x,sum(a))!=F(y,sum(b)) for x,y in zip(a,b)):break
  color=['紅球','黃球','綠球'];candidates=[]
  for j,z in enumerate(color):
   for op in ('大於','等於','小於'):
    x,y=F(a[j],sum(a)),F(b[j],sum(b));ok=op==('大於' if x>y else '小於' if x<y else '等於')
    candidates.append((f'甲袋抽中{z}的機率{op}乙袋抽中{z}的機率',ok))
  corr=r.choice([x for x,y in candidates if y]);wrong=r.sample([x for x,y in candidates if not y],3)
  z=choose(r,'甲、乙兩袋的球數如表，各袋每一顆球都等可能被抽中。分別由甲、乙袋各取一球，下列何者正確？',dict(a=a,b=b),['逐袋依該色顆數÷該袋總數計算，再比較。'],corr,wrong,table_data=table(['顏色','甲袋','乙袋'],list(zip(color,a,b))))
 elif kind=='ch2_u05':
  n=r.randint(3,8);p=F(2,n*(n-1));d=[F(1,n),F(2,n),F(1,n-1),F(1,2),F(1,n*n),F(1,n+1)];wrong=r.sample(list(dict.fromkeys(x for x in d if x!=p)),3)
  z=choose(r,f'{n} 人用公平抽籤分配住宿，其中一間雙人房及 {n-2} 間單人房，要讓指定的甲、乙兩人同住雙人房，其機率是多少？',dict(n=n),['雙人房可由任兩個人入住，各組等可能，只有指定的一組符合。'],fs(p),list(map(fs,wrong)))
 elif kind=='ch2_k02':
  cnt=[r.randint(1,5),r.randint(2,12),r.randint(5,20)];blank=r.randint(40,100);n=sum(cnt)+blank;j=r.randrange(3)
  z=res(f'有 {n} 張等可能被抽中的彩券，其中獎項及未中獎張數如下。求抽到第 {j+1} 類獎項的機率。','number',fs(F(cnt[j],n)),dict(counts=cnt,blank=blank,target=j),['總數包括未中獎彩券。'],table_data=table(['類別','張數'],[[i+1,x] for i,x in enumerate(cnt)]+[['未中獎',blank]]))
 elif kind=='ch2_k03':
  n=r.randint(3,10);m=r.randint(3,10);z=res(f'甲袋有 1 至 {n} 號卡片各一張，乙袋有 1 至 {m} 號卡片各一張。各袋等可能抽出一張，求兩張號碼相同的機率。','number',fs(F(min(n,m),n*m)),dict(n=n,m=m),['有 n×m 種有序組合，號碼相同的有 min(n,m) 種。'])
 elif kind=='ch2_e01':
  n=r.randint(4,8);copies=r.randint(2,5);ball=[i for i in range(1,n+1) for _ in range(copies)];prior=r.sample(ball,r.randint(2,min(8,len(ball)-2)));j=r.randint(1,n);remaining=copies-prior.count(j)
  z=res(f'盒中有編號 1～{n} 的球，每個編號各 {copies} 顆。已先等可能抽出 '+ '、'.join(map(str,prior))+f' 號球，全部未放回。接著再抽一球，求抽中 {j} 號的機率。','number',fs(F(remaining,n*copies-len(prior))),dict(n=n,copies=copies,prior=prior,target=j),['剩餘目標顆數＝原有數−已取出目標數；總數也扣掉已取出球數。'])
 elif kind=='ch2_l01':
  n=r.randint(4,12);direction=r.choice(['大於','小於']);z=res(f'袋內有 1～{n} 號球各一顆，依序等可能抽取兩球且不放回。第二次取出的號碼{direction}第一次號碼的機率是多少？','number','1/2',dict(n=n,direction=direction),['任兩個不同號碼有兩種可能順序，只有一種符合指定大小關係。'])
 elif kind=='ch2_l02':
  a,b=r.randint(1,8),r.randint(1,8);n=a+b
  z=res(f'抽獎箱有紅球 {a} 顆、白球 {b} 顆，每球等可能被取出。依序抽兩顆且不放回，求兩球顏色相同的機率。','number',fs(F(a*(a-1)+b*(b-1),n*(n-1))),dict(a=a,b=b),['同色分兩紅或兩白兩種情況，分別計算有序取法再相加。'])
 else:raise KeyError(kind)
 return dict(kind=kind,seed=seed,**z)
