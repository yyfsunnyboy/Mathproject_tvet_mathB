
from math import sqrt,cos,sin,radians
def spec_for(op,g):
    extra=_new_geometry_spec(op,g) or _aperture_spec(op,g)
    if extra is not None: return extra
    return _approved_spec(op,g)
def _approved_spec(op,g):
 if op=='shared_angle_nested_triangles':
  a,d,e=g; pts={'B':(0,0),'D':(d,0),'C':(d+e,0),'A':(a/2,sqrt(3)*a/2)}
  seg=[('B','A'),('A','D'),('A','C'),('B','D'),('D','C')]
 elif op=='finger_two_cosine_directions':
  pts={'C':(0,0),'A':(-3,6),'B':(5,3)}; seg=[('C','A'),('C','B')]
 elif op=='square_and_right_triangle':
  a,b=g; c=sqrt(a*a-b*b)
  pts={'A':(0,0),'C':(c,0),'B':(c,b),'D':(c,-c),'E':(0,-c)}
  seg=[('A','B'),('B','C'),('C','A'),('C','D'),('D','E'),('E','A')]
 elif op=='clock_diagram_orientation':
  _,__,___,direction=g
  pts={'O':(0,0),'A':(0,5),'B':(4*sin(radians(110))*direction,4*cos(radians(110)))}
  seg=[('O','A'),('O','B')]
 else:return None
 return dict(version=1,type='gh_u12_geometry',kind=op,points={k:[round(x,8),round(y,8)] for k,(x,y) in pts.items()},segments=seg)

from math import sqrt
def _new_geometry_spec(op,g):
 angle_labels={}
 if op=='area_split_interior_segment':
  b,c=g
  length=b*c*sqrt(3)/(2*b+c)
  # Start in ray-aligned coordinates, then align BC to horizontal with A above.
  a=(0,0); bp=(0,b); cp=(c*sqrt(3)/2,-c/2)
  ux=cp[0]-bp[0]; uy=cp[1]-bp[1]; norm=sqrt(ux*ux+uy*uy); ux/=norm; uy/=norm
  def orient(pt): return (ux*pt[0]+uy*(pt[1]-b),uy*pt[0]-ux*(pt[1]-b))
  pts={k:orient(xy) for k,xy in {'A':a,'B':bp,'C':cp,'D':(length,0)}.items()}
  seg=[('A','B'),('A','C'),('B','D'),('D','C'),('A','D')]
 elif op=='reinhardt_equal_chain':
  s,=g; x=sqrt(3)*s; h=1.5*s
  pts={'A':(x/2,h),'B':(0,0),'C':(x,0),'D':(1.5*x,h),'E':(x,2*s)}
  seg=list(zip('ABCDE','BCDEA'))
  angle_labels=dict(A=150,B=60,C=120,D=90,E=120)
 elif op=='river_collinear_sas':
  b,c=g
  pts={'A':(0,0),'B':(b,0),'C':(b+c,0),'D':(1.5*b,sqrt(3)*b/2)}
  seg=[('A','B'),('B','C'),('A','D'),('B','D'),('C','D')]
 else: return None
 return dict(version=1,type='gh_u12_geometry',kind=op,points={k:[round(x,8),round(y,8)] for k,(x,y) in pts.items()},segments=seg,angle_labels=angle_labels)

from math import cos,sin,pi,hypot,atan2
def _aperture_spec(op,g):
 if not op.startswith('aperture_'): return None
 L,s=g; n=6 if op.endswith('forward') else 3
 r=s/(2*sin(pi/n))
 inner0=[(r*cos(-2*pi*k/n),r*sin(-2*pi*k/n)) for k in range(n)]
 outer0=[tuple(a+(L-s)*(a-b)/s for a,b in zip(inner0[k],inner0[(k+1)%n])) for k in range(n)]
 angle=(pi/2 if n==6 else 2*pi/3)-atan2(outer0[0][1],outer0[0][0])
 R=hypot(*outer0[0])
 def norm(p):return [(p[0]*cos(angle)-p[1]*sin(angle))/R,(p[0]*sin(angle)+p[1]*cos(angle))/R]
 return dict(version=1,type='gh_u12_aperture',blade_count=n,outer=[norm(p) for p in outer0],inner=[norm(p) for p in inner0])
