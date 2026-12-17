from math import gcd,asin,acos,degrees,radians,sin,cos,sqrt
from decimal import Decimal,ROUND_HALF_UP
from random import Random
from sympy import sqrt as radical, simplify, latex
import copy

KEY='geometry.general_high_triangle_calculation'
# First source-exercise shape is kept intact, including both subparts.
SOURCES={
 2101294: ('gh_TriangleAreaFormula','sas_area_exact_and_rounded'),
 2101298: ('gh_SineRule','sine_aas_and_ssa_two_angles'),
 2101307: ('gh_CosineRule','sss_prescribed_and_largest_angle'),
 2101321: ('gh_ApplicationOfTrigonometricRatios','heron_area'),
}
SOURCES.update({
 2101313: ('gh_CosineRule','sss_prescribed_and_smallest_angle'),
 2101306: ('gh_CosineRule','sas_missing_side'),
 2101302: ('gh_SineRule','sine_ratio_actual_perimeter'),
 2101305: ('gh_SineRule','angle_ratio_to_side_ratio'),
})
SOURCES.update({
 2101296: ('gh_TriangleAreaFormula','sas_area_exact_and_integer'),
 2101301: ('gh_SineRule','sine_aas_side_and_radius'),
 2101312: ('gh_CosineRule','sas_missing_side'),
 2101319: ('gh_CosineRule','sas_missing_side_given_cosine'),
 2101320: ('gh_CosineRule','sss_angle_and_median'),
 2101323: ('gh_ApplicationOfTrigonometricRatios','heron_area'),
 2101333: ('gh_TriangleAreaFormula','heron_area'),
})
SOURCES.update({
 2101314: ('gh_CosineRule','sss_median_only'),
 2101326: ('gh_TriangleAreaFormula','tf_area_included_sides'),
 2101327: ('gh_SineRule','tf_angle_ratio_side_ratio'),
 2101328: ('gh_SineRule','tf_circumradius_side'),
 2101329: ('gh_CosineRule','tf_obtuse_opposite_square'),
 2101330: ('gh_CosineRule','tf_acute_from_three_sides'),
 2101336: ('gh_ApplicationOfTrigonometricRatios','line_angle_pair'),
})
SOURCES.update({
 2101299: ('gh_SineRule','angle_ratio_three_sides'),
 2101304: ('gh_SineRule','sine_aas_bc_and_radius'),
 2101310: ('gh_CosineRule','survey_lake_sas_integer'),
 2101316: ('gh_CosineRule','survey_hill_sas_integer'),
 2101334: ('gh_ApplicationOfTrigonometricRatios','two_bearings_building'),
 2101337: ('gh_ApplicationOfTrigonometricRatios','orthogonal_sight_mountain_height'),
 2101341: ('gh_ApplicationOfTrigonometricRatios','sss_cosine_and_equal_distance'),
})
SOURCES.update({
 2101297: ('gh_TriangleAreaFormula','internal_bisector_sas_length'),
 2101303: ('gh_SineRule','car_two_bearings_to_wheel'),
 2101317: ('gh_CosineRule','helicopter_orthogonal_ground_range'),
 2101318: ('gh_CosineRule','sas_area_and_bisector'),
 2101322: ('gh_ApplicationOfTrigonometricRatios','slopes_and_exact_angle_pair'),
 2101325: ('gh_ApplicationOfTrigonometricRatios','slopes_and_rounded_angle_pair'),
 2101338: ('gh_ApplicationOfTrigonometricRatios','sss_bisector_ratios_and_length'),
 2101340: ('gh_ApplicationOfTrigonometricRatios','cyclic_quad_diagonal'),
})
SOURCES[2101324]=('gh_ApplicationOfTrigonometricRatios','point_angle_line_equation')
SOURCES.update({
 2101308: ('gh_CosineRule','shared_angle_nested_triangles'),
 2101332: ('gh_CosineRule','finger_two_cosine_directions'),
 2101339: ('gh_ApplicationOfTrigonometricRatios','square_and_right_triangle'),
 2101342: ('gh_ApplicationOfTrigonometricRatios','clock_diagram_orientation'),
})
SOURCES.update({2101295: ('gh_TriangleAreaFormula', 'area_split_interior_segment'), 2101300: ('gh_SineRule', 'boat_bearing_distance_and_path'), 2101309: ('gh_CosineRule', 'aperture_hexagon_forward'), 2101311: ('gh_CosineRule', 'tower_tangents_and_second_point'), 2101315: ('gh_CosineRule', 'aperture_triangle_inverse'), 2101331: ('gh_ApplicationOfTrigonometricRatios', 'reinhardt_equal_chain'), 2101335: ('gh_ApplicationOfTrigonometricRatios', 'river_collinear_sas')})
OPS={v[1] for v in SOURCES.values()}
MULTI={'aperture_hexagon_forward','boat_bearing_distance_and_path','tower_tangents_and_second_point','sas_area_exact_and_rounded','sine_aas_and_ssa_two_angles','sss_prescribed_and_largest_angle','sss_prescribed_and_smallest_angle','sas_area_exact_and_integer','sine_aas_side_and_radius','sss_angle_and_median','angle_ratio_three_sides','sine_aas_bc_and_radius','sss_cosine_and_equal_distance','sas_area_and_bisector','slopes_and_exact_angle_pair','slopes_and_rounded_angle_pair','sss_bisector_ratios_and_length','finger_two_cosine_directions','square_and_right_triangle'}
def rnd(x):
 return str(Decimal(str(x)).quantize(Decimal('0.1'),rounding=ROUND_HALF_UP))
def author(operation, seed):
 r=Random(seed)
 if operation=='area_split_interior_segment': return (r.randint(4,12),r.randint(3,10))
 if operation=='reinhardt_equal_chain': return (r.randint(2,13),)
 if operation=='river_collinear_sas':
  c=r.randint(3,8)*5
  t=r.randint(2,7)*5
  return (2*(t+c),c)
 if operation.startswith('aperture_'):
  L=r.randint(7,15); return (L,r.randint(2,L-2))
 if operation=='boat_bearing_distance_and_path':
  a=r.randint(6,20); b=r.choice([30,45,60]); options=[30,45,60,75];r.shuffle(options)
  return (a,b,tuple(options))
 if operation=='tower_tangents_and_second_point':
  a=r.randint(6,15)*5; t,u=r.choice([(30,45),(30,60),(45,60)]); choices=[30,45,60,0];r.shuffle(choices)
  return (a,t,u,tuple(choices))
 if operation=='sas_area_exact_and_rounded':
  u,v,w,z,d=[r.choice(seq) for seq in (range(4,10,2),range(2,10,2),range(2,8),range(1,6),range(37,49))]
  return (u,v,w,z,d)
 if operation=='sine_aas_and_ssa_two_angles':
  return (r.randint(1,7),r.randint(20,27))
 if operation in {'sss_prescribed_and_largest_angle','sss_prescribed_and_smallest_angle'}:
  n=r.randint(1,5)
  x,y,z=r.choice([(5,6,7),(6,7,8),(7,8,10),(7,9,13),(5,8,10),(4,7,8)])
  return (n,x,y,z)
 if operation=='angle_ratio_three_sides': return r.choice([(1,4,1),(1,2,3),(2,3,1),(3,2,1),(1,3,8),(2,3,7)])
 if operation=='sine_aas_bc_and_radius': return r.randint(2,15),r.choice([(45,60),(60,75),(45,90),(30,45),(30,60)])
 if operation=='survey_lake_sas_integer': return r.randint(60,95),r.randint(35,57),r.randint(42,66)
 if operation=='survey_hill_sas_integer': return r.randint(20,40),r.randint(38,61),r.randint(110,139)
 if operation=='two_bearings_building': return r.randint(12,36),r.choice([15,30]),r.choice([60,45])
 if operation=='orthogonal_sight_mountain_height': return r.randint(20,70)*10,r.choice([30,45,60]),r.choice([30,45,60])
 if operation=='sss_cosine_and_equal_distance':
  x,y,z=r.choice([(7,8,9),(5,6,7),(6,7,8),(5,9,10),(9,10,12),(6,8,10)])
  n=r.randint(5,16); return x*n,y*n,z*n
 if operation in {'internal_bisector_sas_length','sas_area_and_bisector'}: return r.randint(2,12),r.randint(2,12),r.choice([60,90,120])
 if operation=='car_two_bearings_to_wheel': return r.randint(5,25),r.choice([60,75,30])
 if operation=='helicopter_orthogonal_ground_range': return r.randint(2,9)*50,r.choice([30,45,60]),r.choice([30,45,60])
 if operation=='slopes_and_exact_angle_pair': return r.choice([(60,-45),(30,-45),(45,-60),(45,30),(60,30)]),r.randint(1,12)
 if operation=='slopes_and_rounded_angle_pair': return (r.randint(2,7),r.randint(2,7),r.randint(-3,3),r.randint(-3,3))
 if operation=='sss_bisector_ratios_and_length':
  x,y,z=r.choice([(5,4,6),(5,6,7),(4,7,9),(7,8,10),(8,9,11)]); n=r.randint(1,6); return x*n,y*n,z*n
 if operation=='cyclic_quad_diagonal': return tuple(r.randint(5,12) for _ in range(4))
 if operation=='point_angle_line_equation': return r.choice([-45,45]),r.randint(-9,9),r.randint(-9,9)
 if operation=='shared_angle_nested_triangles':
  AB=r.randint(3,9); BC=r.randint(7,15); BD=r.randint(2,BC-2); return AB,BD,BC-BD
 if operation=='finger_two_cosine_directions': return r.choice([(8,15,17),(5,12,13),(7,24,25),(9,12,15)]),r.choice([60,120])
 if operation=='square_and_right_triangle':
  b=r.randint(2,9); return b+r.randint(1,5),b
 if operation=='clock_diagram_orientation': return r.randint(2,9),r.randint(2,9),r.choice([60,120]),r.choice([1,-1])
 if operation=='sss_median_only': return r.choice([(5,6,7),(7,8,10),(6,8,10),(9,10,17),(5,7,8)]),r.randint(1,4)
 if operation=='tf_area_included_sides': return r.randint(25,110),r.choice(['ab','bc','ac'])
 if operation=='tf_angle_ratio_side_ratio': return r.choice([(1,1,1),(2,2,2),(1,1,2),(1,2,3),(2,3,4),(3,4,5)]),r.randint(1,3)
 if operation=='tf_circumradius_side':
  R=r.randint(2,20); A=r.choice([30,90,150]); return R,A,(R*2 if A==90 else R)+r.choice([-1,0,0,1])
 if operation=='tf_obtuse_opposite_square': return r.choice(['A','B','C']),r.choice(['<','>','='])
 if operation=='tf_acute_from_three_sides': return r.choice([(5,6,7),(3,4,5),(5,6,8),(8,9,10),(3,5,6),(6,8,9)]),r.randint(1,4)
 if operation=='line_angle_pair': return r.choice([(30,-45),(60,45),(60,-45),(45,-60),(60,30),(-30,-60),(45,30)]),r.randint(1,9),r.randint(-9,-1)
 if operation=='sas_area_exact_and_integer': return (r.randint(2,9),r.randint(2,9),r.randint(2,9),r.randint(2,9),r.randint(35,50))
 if operation=='sine_aas_side_and_radius': return (r.randint(1,9),r.choice([30,45,60]),r.choice([30,45,60]))
 if operation=='sas_missing_side_given_cosine': return (r.randint(3,9),r.randint(3,9),r.choice([-3,-1,1,2,3]),8)
 if operation=='sss_angle_and_median': return (r.randint(1,8),r.choice([60,120]))
 if operation=='sas_missing_side': return (r.randint(2,12),r.randint(2,12),r.choice([60,120]))
 if operation=='sine_ratio_actual_perimeter': return (*r.choice([(3,5,4),(4,3,5),(5,4,6),(5,7,8)]),r.randint(2,9))
 if operation=='angle_ratio_to_side_ratio': return r.choice([(3,4,5),(1,2,3),(2,3,1),(3,2,1),(1,3,8),(2,3,7)])
 return r.choice([(9,10,17),(5,12,13),(6,8,10),(13,14,15),(4,13,15),(7,15,20)])
def cot30_45_60(angle):
 return {30:radical(3),45:1,60:radical(3)/3}[angle]
def exact_sine(angle):
 return {30:radical(1)/2,45:radical(2)/2,60:radical(3)/2}[angle]
def solve(op,g):
 if op=='area_split_interior_segment':
  b,c=g
  return [str(simplify(b*c*radical(3)/(2*b+c)))]
 if op=='reinhardt_equal_chain': return [str(g[0]*radical(3))]
 if op=='river_collinear_sas':
  b,c=g
  return [str(radical((b//2-c)**2+3*(b//2)**2))]
 if op.startswith('aperture_'):
  L,s=g; e=L-s
  if op.endswith('forward'): return ['60',str(radical(L*L+e*e-L*e))]
  d2=L*L+e*e+L*e
  positive=(-L+radical(4*d2-3*L*L))/2
  return [str(simplify(L-positive))]
 if op=='boat_bearing_distance_and_path':
  a,b,options=g; theta=90-b; d=a*radical(2)/2
  return ['ABCD'[options.index(theta)],str(simplify(d/exact_sine(theta))),str(d)]
 if op=='tower_tangents_and_second_point':
  a,t,u,choices=g; x,y=cot30_45_60(t),cot30_45_60(u)
  h=simplify(a/radical(x*x+y*y))
  return ['ABCD'[choices.index(t)],str(h),str(simplify(2*(h*y)**2/a))]
 if op=='sas_area_exact_and_rounded':
  a,b,c,d,t=g
  return [str(simplify(a*b*radical(2)/4)),rnd(c*d*sin(radians(t))/2)]
 if op=='sine_aas_and_ssa_two_angles':
  a,t=g
  v=degrees(asin(2*sin(radians(t))))
  return [str(a*radical(3)),str(a),rnd(v)+','+rnd(180-v)]
 if op=='sss_prescribed_and_largest_angle':
  n,x,y,z=g
  return ['120',rnd(degrees(acos((x*x+y*y-z*z)/(2*x*y))))]
 if op=='sss_prescribed_and_smallest_angle':
  n,x,y,z=g; return ['120',rnd(degrees(acos((y*y+z*z-x*x)/(2*y*z))))]
 from sympy import sin as exact_sin, cos as exact_cos, pi, Rational
 def sine(x): return exact_sin(pi*Rational(x,180))
 def cosine(x): return exact_cos(pi*Rational(x,180))
 if op=='angle_ratio_three_sides':
  a,b,c=g
  terms=[exact_sin(pi*Rational(x,a+b+c)) for x in g]
  return ['1',str(simplify(terms[1]/terms[0])),str(simplify(terms[2]/terms[0]))]
 if op=='sine_aas_bc_and_radius':
  c,(A,B)=g; R=simplify(c/(2*sine(180-A-B)))
  return [str(simplify(2*R*sine(A))),str(R)]
 if op in {'survey_lake_sas_integer','survey_hill_sas_integer'}:
  a,b,C=g
  value=sqrt(a*a+b*b-2*a*b*cos(radians(C)))
  return [str(Decimal(str(value)).quantize(Decimal('1'),rounding=ROUND_HALF_UP))]
 if op=='two_bearings_building':
  length,A,east=g; B=90-east
  return [str(simplify(length*sine(B)/sine(180-A-B)))]
 if op=='orthogonal_sight_mountain_height':
  length,A,B=g
  return [str(simplify(length/radical((cosine(A)/sine(A))**2+(cosine(B)/sine(B))**2)))]
 if op=='sss_cosine_and_equal_distance':
  c,a,b=g; co=Rational(a*a+b*b-c*c,2*a*b)
  return [str(co),str(simplify(c/(2*radical(1-co*co))))]
 if op in {'internal_bisector_sas_length','sas_area_and_bisector'}:
  a,b,A=g; length=simplify(2*a*b*cosine(Rational(A,2))/(a+b))
  return [str(length)] if op=='internal_bisector_sas_length' else [str(simplify(a*b*sine(A)/2)),str(length)]
 if op=='car_two_bearings_to_wheel':
  L,east=g; return [str(simplify(L*sine(45)/sine(135-east)))]
 if op=='helicopter_orthogonal_ground_range':
  H,A,B=g; return [str(simplify(H*radical((cosine(A)/sine(A))**2+(cosine(B)/sine(B))**2)))]
 if op=='slopes_and_exact_angle_pair':
  (A,B),_=g; diff=abs(A-B)
  return [str(simplify(sine(A)/cosine(A))),str(simplify(sine(B)/cosine(B))),f'{min(diff,180-diff)},{max(diff,180-diff)}']
 if op=='slopes_and_rounded_angle_pair':
  from math import atan
  a,b,_,_=g; diff=degrees(atan(1/a)+atan(1/b))
  return [str(Rational(-1,a)),str(Rational(1,b)),f'{round(diff)},{round(180-diff)}']
 if op=='sss_bisector_ratios_and_length':
  x,y,z=g; ratio=str(Rational(x,y))
  return [ratio,ratio,str(simplify(radical(x*y*(1-Rational(z*z,(x+y)**2)))))]
 if op=='cyclic_quad_diagonal':
  a,b,c,e=g; return [str(simplify(radical(Rational((a*a+b*b)*c*e+(c*c+e*e)*a*b,c*e+a*b))))]
 if op=='point_angle_line_equation':
  t,x,y=g; m=1 if t==45 else -1
  return [f'y={m}*x{y-m*x:+d}']
 if op=='shared_angle_nested_triangles':
  AB,BD,_=g; return [str(radical(AB*AB+BD*BD-AB*BD))]
 if op=='finger_two_cosine_directions':
  (u,v,alt),angle=g;return ['90',str(radical(u*u+v*v-(1 if angle==60 else -1)*u*v))]
 if op=='square_and_right_triangle':
  c,b=g; u=radical(c*c-b*b)
  return [str(Rational(-b,c)),str(radical(c*c+u*u+2*b*u)),str(Rational(c*c-b*b,2))]
 if op=='clock_diagram_orientation':
  _,__,angle,direction=g; return [str((angle//30)*direction%12)]
 if op=='sss_median_only':
  (a,b,c),n=g
  return [str(n*radical(2*a*a+2*c*c-b*b)/2)]
 if op=='tf_area_included_sides': return ['A' if g[1]=='bc' else 'B']
 if op=='tf_angle_ratio_side_ratio': return ['A' if len(set(g[0]))==1 else 'B']
 if op=='tf_circumradius_side':
  R,A,a=g; return ['A' if a==(2*R if A==90 else R) else 'B']
 if op=='tf_obtuse_opposite_square': return ['A' if g[1]=='>' else 'B']
 if op=='tf_acute_from_three_sides':
  (a,b,c),n=g; return ['A' if a*a+b*b>c*c else 'B']
 if op=='line_angle_pair':
  diff=abs(g[0][0]-g[0][1]);return [f'{min(diff,180-diff)},{max(diff,180-diff)}']
 if op=='sas_area_exact_and_integer':
  x,y,u,v,t=g
  return [str(simplify(x*y*radical(3)/4)),str(Decimal(str(u*v*sin(radians(t))/2)).quantize(Decimal('1'),rounding=ROUND_HALF_UP))]
 if op=='sine_aas_side_and_radius':
  from sympy import sin as exact_sin, pi, Rational
  n,A,C=g; a=n*radical(2); R=simplify(a/(2*exact_sin(Rational(A,180)*pi)))
  return [str(simplify(2*R*exact_sin(Rational(C,180)*pi))),str(R)]
 if op=='sas_missing_side_given_cosine':
  x,y,u,v=g
  from sympy import Rational
  return [str(radical(x*x+y*y-Rational(2*x*y*u,v)))]
 if op=='sss_angle_and_median':
  n,t=g
  return [str(t),str(n*radical(21 if t==60 else 93))]
 if op=='sas_missing_side':
  a,b,t=g; return [str(radical(a*a+b*b+(-1 if t==60 else 1)*a*b))]
 if op=='sine_ratio_actual_perimeter':
  a,b,c,n=g; return [str((a+b+c)*n)]
 if op=='angle_ratio_to_side_ratio':
  from sympy import sin as exact_sin, pi, Rational
  x,y,z=g; return [str(simplify(exact_sin(Rational(y,x+y+z)*pi)/exact_sin(Rational(x,x+y+z)*pi)))]
 a,b,c=g
 return [str(simplify(radical((a+b+c)*(-a+b+c)*(a-b+c)*(a+b-c))/4))]
def build(*, domain_operation=None, seed=None, **_):
 g=author(domain_operation,seed or 0)
 return dict(domain=KEY,domain_operation=domain_operation,givens=g,answer=solve(domain_operation,g),validation_facts={'seed':seed})
def validate(m): return m['domain']==KEY and m['answer']==solve(m['domain_operation'],m['givens'])
def adapt(m, **_):
 op=m['domain_operation'];g=m['givens'];a=m['answer']
 if op=='area_split_interior_segment':
  b,c=g
  q=f'如圖，D 在線段 BC 上。已知 AB={b}、AC={c}、∠CAD=30°、∠DAB=90°，求 AD 的長度（精確值）。'
  steps=['∠BAC=120°；把 △ABC 的面積寫成 △ABD 和 △ACD 面積和。',f'兩邊乘以 2：{b}×{c}×sin120° = AD×({b}×sin90°+{c}×sin30°)。','解出 AD。']
 elif op=='reinhardt_equal_chain':
  s=g[0]
  q=f'如圖，賴因哈特的凸五邊形 ABCDE 滿足 AE=DE={s} 且 AB=BC=CD。內角 A、B、C、D、E 依序為 150°、60°、120°、90°、120°。求 AB（精確值）。'
  steps=['設 BC 水平且 AB=BC=CD=x。由內角可知 BA 和 CD 都沿與水平成 60° 的方向。','因此 A 和 D 同高，水平距離 AD=x。','在 △AED 中，兩腰長相等，夾角為 120°。用餘弦定理求 AD，再得到 AB。']
 elif op=='river_collinear_sas':
  b,c=g
  q=f'如圖，A、B、C 依序在同一直線上。從河岸 A、B 兩點測得 ∠DAC=30°、∠DBC=60°。已知 AB={b} 公尺、BC={c} 公尺，求 CD（精確值，單位：公尺）。'
  steps=['∠ABD=120°，所以 ∠ADB=30°，從而 BD=AB。','在 △BCD 中，以 BC、BD 和夾角 60° 套用餘弦定理。']
 elif op=='aperture_hexagon_forward':
  L,s=g
  q=f'如圖，一個圓由六條等長的白色線段分成七塊。每條白線長 {L}，中央黑色正六邊形邊長 {s}；外側 A、B、C、D、E、F 為另一個正六邊形的頂點。\n(1) 求白線銳夾角 ∠AGF 的度數。 (2) 求外側正六邊形邊長（精確值）。'
  steps=['∠AGF 是內六邊形的外角，等於 360°÷6。',f'AG={L}，GF={L}−{s}。在 △AGF 用餘弦定理。']
 elif op=='aperture_triangle_inverse':
  L,s=g; e=L-s; d2=L*L+e*e+L*e
  q=f'如圖，一個圓由三條等長的白色線段分成四塊。每條白線長 {L}，圓周上 A、C 兩點距離 $\\sqrt{{{d2}}}$。求中央黑色正三角形邊長（精確值）。'
  steps=['設正三角形一邊為 x。AD 為整條白線，CD 為外段，故 AD=L、CD=L−x。','∠ADC 是內三角形外角，等於 120°。在 △ADC 用餘弦定理，選擇 0<CD<L 的根，再求 x。']
 elif op=='boat_bearing_distance_and_path':
  length,b,options=g
  q=f'一艘船從碼頭 O 往東北方航行 {length} 公里到 A，再往正西方航行到 B。在 B 測得碼頭位於南 {b}° 東。\n(1) 選出 ∠ABO 的度數。 (2) 求 B 到 O 的距離。 (3) 求航行線段 AB 上各點到 O 的最短距離。後兩小題均答精確值，單位為公里。'
  steps=[f'(1) BA 向東；BO 為南偏東 {b}°，故 ∠ABO=90°−{b}°。','(2) ∠OAB=45°，在 △OAB 用正弦定理。','(3) O 在 AB 的垂足位於線段內，垂距為 OA×sin45°。']
 elif op=='tower_tangents_and_second_point':
  length,t,u,options=g
  q=f'塔的底部為 O，高度為 h。從 O 正東方的 A 測得塔頂仰角 {t}°，從 O 正南方的 B 測得塔頂仰角 {u}°，且 AB={length} 公尺。\n(1) 選出以 h 表示的 OA。 (2) 求塔高。 (3) 線段 AB 的內部有一點 C，在該點測得塔頂仰角亦為 {u}°，求 BC。後兩小題均答精確值，單位為公尺。'
  steps=[f'(1) OA=h/tan{t}°。','(2) 以 OB=h/tan 仰角，代入直角三角形 OAB 的畢氏定理。','(3) C 與 B 的仰角相同，因此 OC=OB。對 △OBC 寫餘弦定理並去掉 BC=0，得 BC=2·OB·cos∠OBA。']
 elif op=='sas_area_exact_and_rounded':
  x,y,u,v,t=g
  q=f'求下列各三角形的面積。(1) 兩邊為 {x}、{y}，夾角 135°。\n(2) 兩邊為 {u}、{v}，夾角 {t}°（四捨五入至小數第 1 位）。'
  steps=['(1) 兩邊乘積乘上 sin 135° 再除以 2。','(2) 同樣代入面積公式，最後才四捨五入。']
 elif op=='sine_aas_and_ssa_two_angles':
  x,t=g
  q=f'(1) 在 △ABC 中，∠A=45°、∠B=60°、BC=$ {x}\\sqrt{{2}} $，求 AC 與外接圓半徑。\n(2) 在另一個 △ABC 中，∠A={t}°、BC=1、AC=2，求 ∠B 的全部可能角度（四捨五入至小數第 1 位，以逗號分隔）。'
  steps=['(1) 由正弦定理 BC/sin A=AC/sin B=2R。','(2) sin B=2sin A；檢查反正弦及其補角是否都能形成三角形。']
 elif op=='sss_prescribed_and_largest_angle':
  n,x,y,z=g
  q=f'(1) 在 △ABC 中，AB={8*n}、BC={13*n}、AC={7*n}，求 ∠A。\n(2) 另一個三角形三邊長為 {x}、{y}、{z}，求最大角（四捨五入至小數第 1 位）。'
  steps=['(1) 用餘弦定理由三邊長反求指定角。','(2) 最大角對應最長邊，再以餘弦定理反求。']
 elif op=='sss_prescribed_and_smallest_angle':
  n,x,y,z=g
  q=f'(1) 在 △ABC 中，AB={13*n}、BC={8*n}、AC={7*n}，求 ∠C。\\n(2) 另一個三角形三邊長為 {x}、{y}、{z}，求最小角（四捨五入至小數第 1 位）。'
  steps=['(1) 用餘弦定理由三邊長反求 ∠C。','(2) 最小角對應最短邊，再用餘弦定理反求。']
 elif op=='angle_ratio_three_sides':
  x,y,z=g
  q=f'在 △ABC 中，∠A : ∠B : ∠C = {x}:{y}:{z}，求對邊長比 a : b : c。各欄按次序填寫；將第一項標準化為 1。'
  steps=['以內角和得三角，再依正弦定理用三角的正弦比求三邊長比。']
 elif op=='sine_aas_bc_and_radius':
  c,(A,B)=g
  q=f'在 △ABC 中，AB={c}、∠A={A}°、∠B={B}°，求 BC 的長度及外接圓半徑。'
  steps=['先求 ∠C＝180°−A−B，再用 AB/sin C=BC/sin A=2R。']
 elif op in {'survey_lake_sas_integer','survey_hill_sas_integer'}:
  u,v,C=g
  places,unit=('湖的兩端各有電塔 A 與 B','公尺') if op=='survey_lake_sas_integer' else ('山丘的兩端各有城市 A 與 B','公里')
  q=f'{places}。在觀測站 C 測得 AC={u} {unit}、BC={v} {unit}、∠ACB={C}°，求 AB 的距離（{unit}，四捨五入到整數位）。'
  steps=['兩邊和夾角代入餘弦定理，算出距離後四捨五入。']
 elif op=='two_bearings_building':
  length,A,east=g
  q=f'從 A 地看見某建築物在北{A}°東；向北前進 {length} 公里至 B 地後，發現建築物在東{east}°南。求 A 地到建築物的距離（公里）。'
  steps=['在 B 地，BA 正南，內角為 90° 減去從正東量起的角。求第三角後用正弦定理。']
 elif op=='orthogonal_sight_mountain_height':
  length,A,B=g
  q=f'從山頂觀測同一水平面上的山腳 A、B 兩地。A 位於山頂鉛垂投影的正西方、俯角 {A}°；B 位於正南方、俯角 {B}°。A、B 相距 {length} 公尺，求山高（公尺）。'
  steps=['令山高 h；兩水平距離分別為 h/tan A、h/tan B，互相垂直，用畢氏定理。']
 elif op=='sss_cosine_and_equal_distance':
  c,u,v=g
  q=f'在校園內設置與 A、B、C 三地等距的基地臺。AB={c}、AC={u}、BC={v}（單位：公尺）。\n(1) 求 cos ∠C。\n(2) 求基地臺至三地的距離（公尺）。'
  steps=['先由餘弦定理求 cos C；基地臺是外心，利用 AB=2R sin C 求半徑。']
 elif op in {'internal_bisector_sas_length','sas_area_and_bisector'}:
  x,y,t=g
  q=f'在 △ABC 中，AB={x}、AC={y}、∠A={t}°，且 ∠A 的內角平分線交 BC 於 D。'
  q+=(' 求 AD 的長度。' if op=='internal_bisector_sas_length' else '\n(1) 求 △ABC 面積。\n(2) 求 AD 的長度。')
  steps=['比較整個三角形面積與兩個分割三角形的面積和；兩個小三角形在 A 都使用半角。']
 elif op=='car_two_bearings_to_wheel':
  L,t=g
  q=f'汽車由 A 正向北行 {L} 公里至 B。在 A 看摩天輪位於西北方，在 B 看摩天輪位於南{t}°西。求 B 地到摩天輪的距離（公里）。'
  steps=['三角形在 A 的內角為 45°，在 B 為方位角，求第三角後用正弦定理。']
 elif op=='helicopter_orthogonal_ground_range':
  H,A,B=g
  q=f'消防直升機飛行高度為 {H} 公尺，其正西方地面 A 的俯角為 {A}°，正南方地面 B 的俯角為 {B}°。求 A、B 距離（公尺）。'
  steps=['地面正西與正南兩水平距離互相垂直；先用正切求兩距離，再用畢氏定理。']
 elif op=='slopes_and_exact_angle_pair':
  (t,u),b=g
  vals={30:r'\frac{1}{\sqrt{3}}',45:'1',60:r'\sqrt{3}',-30:r'-\frac{1}{\sqrt{3}}',-45:'-1',-60:r'-\sqrt{3}'}
  q=f'已知 $L_1:y={vals[t]}x$、$L_2:y={vals[u]}x+{b}$，斜角分別為 θ₁、θ₂。\n(1) 求 tan θ₁、tan θ₂。\n(2) 求兩個互補夾角，以逗號分開輸入度數。'
  steps=['斜率等於斜角正切，由兩斜角求差與補角。']
 elif op=='slopes_and_rounded_angle_pair':
  x,y,b,c=g
  q=f'已知 L₁：x+{x}y={b}、L₂：x−{y}y={c}，斜角分別為 θ₁、θ₂。\n(1) 求 tan θ₁、tan θ₂。\n(2) 求兩個互補夾角，四捨五入到整數、以逗號分開輸入度數。'
  steps=['先把原式整理為斜截式，由斜率反求角度，再求夾角與補角。']
 elif op=='sss_bisector_ratios_and_length':
  x,y,z=g
  q=f'在 △ABC 中，AB={x}、AC={y}，且 ∠A 的內角平分線交 BC 於 D。\n(1) 求 △ABD : △ACD 的面積比及 BD : CD（兩比值分欄，均輸入左項÷右項）。\n(2) 若 BC={z}，求 AD。'
  steps=['兩小三角形在 A 的夾角相等，面積比等於 AB/AC；也可用同高得面積比等於 BD/CD。再求角平分線長。']
 elif op=='cyclic_quad_diagonal':
  w,x,y,z=g
  q=f'圓內接凸四邊形 ABCD 的頂點依圓周順序排列，AB={w}、BC={x}、CD={y}、DA={z}，求對角線 AC。'
  steps=['圓內接四邊形對角互補；對 △ABC、△ADC 各用餘弦定理，再消去互為相反數的餘弦。']
 elif op=='point_angle_line_equation':
  t,x,y=g; q=f'直線 L 的斜角為 {t}°，且通過點 ({x}, {y})，求 L 的方程式。'
  steps=['先求斜率 tan θ，再由已知點寫點斜式。']
 elif op=='shared_angle_nested_triangles':
  u,d,e=g; v=d+e; outer=radical(u*u+v*v-u*v)
  q=f'如手寫區示意圖，在 △ABC 中，D 位於 BC 內部，AB={u}、AC=$ {latex(outer)} $、BD={d}、CD={e}。求 AD。'
  steps=['先求 BC=BD+CD，由 △ABC 的餘弦定理求 cos ∠ABC；再在 △ABD 套用同角的餘弦定理。']
 elif op=='finger_two_cosine_directions':
  (u,v,h),angle=g
  q=f'如手寫區的張手示意，C 是虎口頂點、A 與 B 是兩指尖，AC={u}、BC={v}。\n(1) 若 AB={h}，求虎口角 ∠ACB 的度數。\n(2) 若虎口角是 {angle}°，求 AB。'
  steps=['先由三邊套餘弦定理求角；第二情境改由兩邊及夾角反求對邊。']
 elif op=='square_and_right_triangle':
  u,v=g
  q=f'如手寫區示意圖，△ABC 在 C 處成直角，AB={u}、BC={v}。在 AC 的另一側外作正方形 ACDE。\n(1) 求 cos ∠BAE。\n(2) 求 BE。\n(3) 求 △ABE 的面積。'
  steps=['畢氏定理求正方形邊長 AC；∠BAE=90°+∠BAC，先求其餘弦，再求 BE 與三角形面積。']
 elif op=='clock_diagram_orientation':
  radius,length,theta,sgn=g
  chord=radical(radius*radius+length*length-(1 if theta==60 else -1)*radius*length)
  q=f'一只手錶僅剩 12 點刻度 A 與鏽蝕時針痕跡 OB，如手寫區示意圖。OA={radius}、OB={length}、AB=$ {latex(chord)} $，求手錶停止在幾點整（填小時數）。'
  steps=['由三邊的餘弦定理求 ∠AOB。從圖辨認順時針或逆時針，再按每小時 30° 換算。']
 elif op=='sss_median_only':
  (x,y,z),n=g
  q=f'在 △ABC 中，AB={x*n}、BC={y*n}、AC={z*n}，令 M 為 BC 中點。求中線 AM 的長度。'
  steps=['可由兩個相鄰的餘弦定理式或中線公式求 AM。']
 elif op=='tf_area_included_sides':
  t,pair=g
  q=f'若 a、b、c 分別為 △ABC 中 ∠A、∠B、∠C 的對邊，當 ∠A={t}° 時，三角形面積為 $\\frac{{1}}{{2}}{pair}\\sin {t}^\\circ$。'
  steps=['∠A 的兩鄰邊是 b 與 c。']
 elif op=='tf_angle_ratio_side_ratio':
  (x,y,z),n=g
  q=f'若 △ABC 的三內角之比為 {x*n}:{y*n}:{z*n}，則其依序對邊的長度比也為 {x*n}:{y*n}:{z*n}。'
  steps=['一般三角形的邊長比等於對角的正弦值之比，不是角度之比；等邊三角形是成立的特例。']
 elif op=='tf_circumradius_side':
  R,t,x=g
  q=f'在 △ABC 中，外接圓的半徑為 {R}、∠A={t}°，則 BC={x}。'
  steps=['由擴充正弦定理 a=2R sin A。']
 elif op=='tf_obtuse_opposite_square':
  label,sign=g; opposite=label.lower(); x,y=[k for k in 'abc' if k!=opposite]
  q='在 △ABC 中，a、b、c 分別是 ∠A、∠B、∠C 的對邊。若 ∠'+label+' 是鈍角，則 $'+opposite+'^2 '+sign+' '+x+'^2+'+y+'^2$。'
  steps=['鈍角餘弦為負，因此鈍角對邊平方大於其餘兩邊的平方和。']
 elif op=='tf_acute_from_three_sides':
  (x,y,z),n=g
  q=f'三邊長分別為 {x*n}、{y*n}、{z*n} 的三角形是銳角三角形。'
  steps=['比較最長邊平方與其餘兩邊平方和；前者小於後者時為銳角。']
 elif op=='line_angle_pair':
  (t,u),b,c=g
  vals={30:r'\frac{1}{\sqrt{3}}',45:'1',60:r'\sqrt{3}',-30:r'-\frac{1}{\sqrt{3}}',-45:'-1',-60:r'-\sqrt{3}'}
  q=f'求直線 $L_1:y={vals[t]}x+{b}$ 與 $L_2:y={vals[u]}x-{abs(c)}$ 的兩個互補夾角。輸入兩個度數並以逗號隔開。'
  steps=['由斜率還原各直線的斜角，求差，再求其補角。']
 elif op=='sas_area_exact_and_integer':
  x,y,u,v,t=g
  q=f'求下列各三角形的面積。\n(1) 兩邊長為 {x}、{y}，夾角 120°。\n(2) 兩邊長為 {u}、{v}，夾角 {t}°（四捨五入到整數位）。'
  steps=['兩邊乘積乘上夾角正弦，再除以 2。']
 elif op=='sine_aas_side_and_radius':
  n,A,C=g
  q=f'在 △ABC 中，∠A={A}°、∠C={C}°，且 BC=$ {n}\\sqrt{{2}} $。\n(1) 求 AB。\n(2) 求外接圓半徑。'
  steps=['由正弦定理，BC/sin A=AB/sin C=2R。']
 elif op=='sas_missing_side_given_cosine':
  x,y,u,v=g
  q=f'在 △ABC 中，已知 AB={x}、AC={y}、$\\cos A=\\frac{{{u}}}{{{v}}}$，求 BC 的長度。'
  steps=['由餘弦定理，BC²=AB²+AC²−2·AB·AC·cos A，取正平方根。']
 elif op=='sss_angle_and_median':
  n,t=g; ab,bc,ac=(5*n,8*n,7*n) if t==60 else (7*n,8*n,13*n)
  q=f'在 △ABC 中，AB={ab}、BC={bc}、AC={ac}。\n(1) 求 ∠B。\n(2) 令 M 為 BC 中點，求中線 AM。'
  steps=['先用餘弦定理求 ∠B；再於 △ABM 對已知兩邊與夾角套用餘弦定理。']
 elif op=='sas_missing_side':
  x,y,t=g
  q=f'在 △ABC 中，AB={x}、AC={y} 且 ∠A={t}°，求 BC 的長度。'
  steps=['由餘弦定理，BC²=AB²+AC²−2·AB·AC·cos A，取正平方根。']
 elif op=='sine_ratio_actual_perimeter':
  x,y,z,n=g
  q=f'在 △ABC 中，BC={x*n}，且 sin A : sin B : sin C = {x}:{y}:{z}，求周長。'
  steps=['由正弦定理，BC : CA : AB 等於給定的正弦值之比。先以 BC 求公倍率，再求周長。']
 elif op=='angle_ratio_to_side_ratio':
  x,y,z=g
  q=f'在 △ABC 中，∠A : ∠B : ∠C = {x}:{y}:{z}，求 AC : BC（輸入比值 AC/BC）。'
  steps=['先用內角和 180° 求 A、B，再由正弦定理得 AC/BC=sin B/sin A。']
 else:
  q='求三邊長分別為 '+ '、'.join(map(str,g))+' 的三角形面積。'
  steps=['求半周長 s，將三邊代入海龍公式 sqrt(s(s−a)(s−b)(s−c))。']
 multi=len(a)>1
 mode='multiple_inputs' if multi else 'short_answer'
 kind='multi_part' if multi else 'expression'
 checker='multi_part_answer_checker' if multi else 'expression_checker'
 eq='multi_part_answer' if multi else 'algebraic_equivalent'
 choices=[]
 if op.startswith('tf_'):
  mode,kind,checker,eq='single_choice','single_choice','choice_label_checker','choice_label'
  choices=[dict(label='A',text='對（○）'),dict(label='B',text='錯（×）')]
 if op=='line_angle_pair': kind,checker,eq='solution_set','solution_set_checker','unordered_solution_set'
 if op=='point_angle_line_equation': kind,checker,eq='linear_equation','linear_equation_equivalent_checker','equation_equivalent'
 ans={f'part_{i}':v for i,v in enumerate(a,1)} if multi else a[0]
 labels={'aperture_hexagon_forward':['銳夾角（度）','外側六邊形邊長'],'sine_aas_and_ssa_two_angles':['AC','外接圓半徑 R','所有 ∠B'],
  'angle_ratio_three_sides':['a','b','c'],'sine_aas_bc_and_radius':['BC','外接圓半徑 R'],
  'sss_cosine_and_equal_distance':['cos ∠C','距離'],'sas_area_and_bisector':['面積','AD'],
  'slopes_and_exact_angle_pair':['tan θ₁','tan θ₂','兩互補夾角'],
  'slopes_and_rounded_angle_pair':['tan θ₁','tan θ₂','兩互補夾角'],
  'sss_bisector_ratios_and_length':['面積比','BD/CD','AD'],'square_and_right_triangle':['cos ∠BAE','BE','面積']}.get(op,['(1)','(2)','(3)'])
 parts=[]
 if multi:
  for i,v in enumerate(a,1):
   is_set=op in {'sine_aas_and_ssa_two_angles','slopes_and_exact_angle_pair','slopes_and_rounded_angle_pair'} and i==3
   parts.append(dict(key=f'part_{i}',label=labels[i-1],answer_order=i-1,expected_answer=v,
    checker='solution_set_checker' if is_set else 'expression_checker',
    equivalence_type='unordered_solution_set' if is_set else 'algebraic_equivalent',
    answer_type='solution_set' if is_set else 'expression'))
 if op in {'boat_bearing_distance_and_path','tower_tangents_and_second_point'}:
  boat=op.startswith('boat')
  display=[f'{v}°' if boat else {30:'√3 h',45:'h',60:'(√3/3) h',0:'√2 h'}[v] for v in g[-1]]
  options=[dict(label=ch,value=ch,text=f'{ch}．{x}') for ch,x in zip('ABCD',display)]
  labels=['∠ABO（度）','BO（公里）','最短距離（公里）'] if boat else ['以 h 表示的 OA','塔高（公尺）','BC（公尺）']
  for part,label in zip(parts,labels):part['label']=label
  parts[0].update(input_type='select',choices=options,checker='choice_label_checker',equivalence_type='choice_label',answer_type='choice_label')
 contract=dict(answer_type=kind,checker=checker,checker_key=checker,answer_equivalence=eq,presentation_mode=mode)
 if multi:contract['parts']=parts
 out=dict(question_text=q,question=q,answer=ans,correct_answer=ans,answer_type=kind,presentation_mode=mode,
             fixed_domain_key=KEY,problem_type_id=op,domain_operation=op,answer_contract=contract,explanation_steps=steps,
             choices=choices,options=choices,math_core={'givens':g,'target':a,'validation_facts':m['validation_facts']})
 from .visual_specs import spec_for
 spec=spec_for(op,g)
 if spec is not None: out['diagram_spec']=spec
 return out
