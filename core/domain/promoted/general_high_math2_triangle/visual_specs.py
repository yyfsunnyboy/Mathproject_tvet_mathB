
from math import sqrt,cos,sin,radians
def spec_for(op,g):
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
