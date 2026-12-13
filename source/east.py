"""沿五月花喷泉至前进大街的东西向局部坐标（米）"""
from core import *
from trees import tree
from environment import water_shader,rippled_lake,linear
import gate
X,Y,A=-1067.797,1023.844,D(146.762)
def world(u,v,h=0):return (X+cos(A)*u-sin(A)*v,Y+sin(A)*u+cos(A)*v,h)
def batch(name):return Batch(name).at(X,Y,0,A)
def plant(x,y,h=11,lod=1,k=None):
 u,v,_=world(x,y);tree(u,v,h,k=k,lod=lod)
def ann(b,x,y,z,rx,ry,w,m,start=0,stop=2*pi,n=120):
 pts=[(cos(a),sin(a)) for a in np.linspace(start,stop,n+1)]
 for (c,s),(d,t) in zip(pts,pts[1:]):
  b.face([(x+u*rd,y+v*rh,z) for u,v,rd,rh in [(c,s,rx,ry),(d,t,rx,ry),(d,t,rx-w,ry-w),(c,s,rx-w,ry-w)]],m)
def circle(b,x,y,z,r,m,n=84):b.tube((x,y,z-.09),(x,y,z),r,m,n)
def lamp(b,x,y):
 b.tube((x,y,.045),(x,y,4.2),.064,steel,9,.038);b.tube((x,y,.06),(x,y,.63),.146,plinth,10,.085)
 for a in [-1,1]:
  b.tube((x,y,3.73),(x+.33*a,y,4.16),.039,steel)
  b.ball(x+.33*a,y,4.29,.134,.134,.191,warm);b.tube((x+.33*a,y,4.41),(x+.33*a,y,4.51),.175,steel,10,.046)
def plaza():
 b=batch('五月花广场 · 放射分缝与层叠花池')
 terra=mat('广场 · 暖陶砖','ac6853',.72,0,'ce9670',4.2,.007);rus=mat('广场 · 铁锈红','734138',.53,0,'a45b39',5,.006)
 grey=mat('广场 · 浅灰花岗岩','aca69a',.59,0,'dedbd0',3,.012)
 water=water_shader()
 b.flat(47,0,.067,514,20,grey)
 for s in [-1,1]:
  b.flat(47,s*9.4,.073,514,.31,terra)
  for k in range(2):
   x,j=[(-117,122),(109,117)][k]
   b.flat(x,s*5.58,.076,j,.27,terra)
   b.flat(x,0,.08,j,1.96,plinth);b.flat(x,0,.09,j-.66,1.31,water)
   for i in range(9):
    xx=x+(i-4)*j/9
    for h in [1,-1]:
     b.face([(xx+.05,0,.085),(xx+6.3,0,.085),(xx,5.17*s,.085)],terra) if h==1 else b.face([(xx,5.17*s,.085),(xx-6.3,0,.085),(xx,0,.085)],terra)
    b.flat(xx,0,.089,6.62,6.62,grey,pi/4)
   for jx in range(6):
    lamp(b,x-51+jx*20,s*9.51)
 for i in range(-104,152):
  xx=i*2
  if not (-55<xx<55):b.flat(xx,0,.095,.017,19,dk)
 for j in range(-8,9):b.flat(47,j*1.12,.077,514,.015,dk)
 for s in [1,-1]:
  for h in [1,-1]:
   b.line((h*26,s*18),(h*96,s*51),.054,5.5,grey)
   b.line((h*103,s*10),(h*103,s*51),.052,4.8,grey)
   b.line((h*181,s*2),(h*181,s*51),.056,12.7,grey)
   for i in range(6):
    u=60+20*i;v=12
    b.box(u*h,s*v,.36,11,1.14,.56,soil)
    for j in range(9):b.ball(h*u+(j-4)*1.21,s*v,.87,.87,.62,U(.53,.71),leaves[0],8,5,.22)
    for dx in [-2.,2.]:plant(h*u+dx,s*(v+4),U(7.7,12),1)
   for i in range(52):
    u=U(19,171);v=U(12.5,45)
    if (u/59)**2+(v/33)**2<1.08 or abs(v-(u-26)*.47-18)<4.3 or abs(u-103)<4.7:continue
    plant(u*h,v*s,U(5.8,14.3),1 if i%3 else 0,k=4 if i%17==0 else None)
  for x in range(-168,183,12):plant(x,s*45,U(9,14),1,1)
 # Horizontal ellipse with graduated corbels, central circular basin and jets
 for r,d,z,m in [(55.9,32.7,.134,rus),(55.3,32.1,.195,terra),(43,26.5,.211,grey),(40.8,24.6,.222,terra)]:
  b.face([(r*cos(a),d*sin(a),z) for a in np.linspace(0,2*pi,160,endpoint=False)],m);ann(b,0,0,z+.004,r,d,.19,grey)
 for x in np.arange(-54,55,.94):
  y=32.1*sqrt(1-(x/55.3)**2);b.flat(x,0,.226,.012,2*y,rus)
 for y in np.arange(-32,32,.94):
  x=55.3*sqrt(1-(y/32.1)**2);b.flat(0,y,.227,2*x,.012,rus)
 for a in np.linspace(0,2*pi,48,endpoint=False):
  if abs(sin(a))<.32:continue
  x,y=38*cos(a),23*sin(a)
  circle(b,x,y,.5,.99,plinth,16);b.ball(x,y,1.14,.98,.91,.91,leaves[0],10,7,.14)
  for i in range(25):
   h=U(0,2*pi);b.ball(x+.88*cos(h),y+.88*sin(h),U(.58,.79),.15,.14,.18,C([leaves[2],leaves[4],line]),5,3,.12)
 for a in np.linspace(0,2*pi,16,endpoint=False):
  if abs(sin(a))>.34:lamp(b,52*cos(a),29.5*sin(a))
 for i in [0,pi]:
  ann(b,0,0,.248,20.5,20.5,3.31,grey,i-.65,i+.65);ann(b,0,0,.309,19.7,19.7,2.27,grass2,i-.63,i+.63)
  for a in np.linspace(i-.59,i+.59,44):
   b.ball(18.6*cos(a),18.6*sin(a),.47,1.05,.93,.56,C(leaves[:2]),6,4,.14)
 for i,(r,z,m) in enumerate([(17,.252,grey),(16.6,.29,rus),(15,.358,rus),(13.3,.432,rus),(12.3,.54,grey),(11.95,.74,rus),(11.58,.672,water),(3.85,.81,stone),(3.51,.97,rus),(3.21,.985,water)]):
  circle(b,0,0,z,r,m,128)
 for cx in [-192,181,251]:
  circle(b,cx,0,.121,21 if cx!=251 else 19.4,grey)
  for j in range(4):
   r=12-j*2.26;ann(b,cx-j*1.28,0,.132,r,r,.24,terra)
 for i in range(4):
  a=i*pi/2;ann(b,251,0,.146,18.5,18.5,4,dk,a+.31,a+1.261)
 circle(b,251,0,.16,11.5,rus);circle(b,251,0,.172,8.91,grey)
 for x,y in [(204,11),(272,15),(251,17),(272,-15),(251,-17),(204,-11)]:lamp(b,x,y)
 b.finish()
 # Jets are parabolic strands with oscillating heights and falling tips.
 spray=mat('喷泉 · 水滴','a5c6cb',.12);p=spray.node_tree.nodes.get('Principled BSDF');p.inputs['Transmission Weight'].default_value=.64;p.inputs['IOR'].default_value=1.333
 for i,(r,num,reach,height) in enumerate([(1.6,11,.68,9.5),(5.6,24,1.55,5.2),(9.4,46,-3.96,2.65)]):
  jt=Batch('五月花 · 水柱 %d'%i)
  for a in np.linspace(0,2*pi,num,endpoint=False):
   H=height*U(.82,1.1)
   def point(t):
    u=r+t*reach;return (cos(a)*u+.24*t*t,sin(a)*u+.1*t,4*t*(1-t)*H)
   for j in range(19):
    jt.tube(point(j/19),point((j+1)/19),(.087-i*.02)*(1.-j*.018),spray,6)
    for k in range(3):
     x,y,z=point(U(.43,1));s=U(.018,.053);jt.ball(x+U(-.16,.16),y+U(-.16,.16),z,s,s,s*2.5,spray,5,3)
   ann(jt,*point(1)[:2],.015,.58,.58,.059,line,n=18)
  ob=jt.finish();ob.location=world(0,0,.684);ob.rotation_euler.z=A
  for f in range(-30,S.frame_end+50,7):
   ob.scale.z=1+.123*sin(f/21+i*2)+.031*cos(f/5+i);ob.keyframe_insert('scale',index=2,frame=f)
def gate_east():
 b=batch('前进大街 · 东门环路')
 b.flat(385,0,.009,38,569,asphalt);b.flat(355,0,.019,67,28,asphalt);b.flat(355,0,.004,67,38,sidewalk)
 for j in [-1,1]:
  r=[(-203,54*j),(258,54*j)]+[(258+60*cos(a),54*j*sin(a)) for a in np.linspace(pi/2,0,20)[1:]]
  b.path(r,.01,15.8,sidewalk);b.path(r,.032,11,asphalt);b.path(r,.038,.107,yellow)
  b.line((181,54*j),(181,201*j),.02,13.5,paving);b.line((181,54*j),(181,201*j),.036,9.7,asphalt)
  b.line((181,54*j),(181,201*j),.041,.131,yellow)
  for k in range(11):
   b.flat(181+(k-5)*.8,54*j,.046,.4,10.2,line)
  for i in range(-183,260,28):
   lamp(b,i,j*60.3)
   for h in [-9,0,9]:
    if abs(abs(i+h)-181)>8:plant(i+h,62*j,U(9,14),1)
  for k in range(5):
   b.flat(384+j*3.56*k,0,.034,.157,562,line if k else yellow)
  for i in range(20):b.flat(385,j*(19+i*.8),.057,34,.39,line)
  for p,q in [((251,0),(298,j*46)),((251,0),(217,j*53)),((251,j*14),(251,j*54)),((270,j*9),(302,j*8))]:b.line(p,q,.052,3.4,grey_gate)
  for i in range(67):
   x=U(192,356);y=U(15,48)
   if x>305 and y<29 or abs(x-251)<4 or abs(y-abs(x-251))<4 or (x>255 and abs(((x-258)/60)**2+(y/54)**2-1)<.38):continue
   plant(x,j*y,U(6,13),1)
 for i in [-1,1]:
  for y in range(6):
   b.tube((352,i*(2.8+.72*y),0),(352,i*(2.8+.72*y),.88),.096,steel)
  b.flat(348,8.2*i,.043,30,.17,line);b.flat(347,5*i,.048,4,.235,line)
  b.face([(351,5*i,.049),(348,4*i,.049),(348,6*i,.049)],line)
 for y in [-5.4,5.4]:b.box(355,y,.54,2.8,.56,.84,plinth)
 b.finish()
 b=batch('东门 · 双弧题名墙与门房')
 insc=bpy.data.materials.get('泰山石 • 校名')
 coral=mat('门墙石材 · 浅暖灰','b89e89',.49,0,'e0ceb4',1.5,.012)
 for s in (-1,1):
  b.box(352,s*16,2.1,5.1,8.4,4.13,coral)
  for i in [-1,1]:
   b.box(352,s*16+i*4.22,2.18,4.75,.16,2.34,glass);b.box(352+i*2.57,s*16,2.18,.16,7.88,2.32,glass)
   for j in range(4):b.box(350+j*1.3,s*16+i*4.36,2.2,.073,.15,2.41,trim)
  b.box(352,s*16,4.2,6.81,9.17,.39,trim);b.box(349.8,s*18,5.4,.8,17.2,10.76,coral)
  def loc(d):return (357.1+.01198*d*d,s*(9.3+d))
  for j in range(44):
   d=j*.785;u,v=loc(d);x,y=loc(d+.786);a=atan2(y-v,x-u);span=hypot(y-v,x-u)
   for z,h,w,m in [(7.6,6.52,1.18,coral),(10.96,.22,1.41,trim),(.32,.62,1.44,plinth)]:
    b.box((x+u)/2,(y+v)/2,z,span+.031,w,h,m,a)
   if j%3==0 or j<9 or j>32:b.box((x+u)/2,(y+v)/2,2.4,span+.02,1.02,4.77,coral,a)
   b.box((x+u)/2,(y+v)/2,4.38,span+.027,1.35,.2,trim,a)
  # Individual coping stones and vertical cladding joints.
  for zz in (5.02,6.15,7.28,8.41,9.54,10.67):
   for n in range(21):
    u,v=loc(n*1.64);x,y=loc((n+1)*1.64)
    b.box((u+x)/2,(v+y)/2,zz,hypot(v-y,u-x)+.02,1.194,.021,dk,atan2(y-v,x-u))
  for i in range(2,22):
   d=i*1.54;u,v=loc(d)
   b.tube((u+.587*sqrt(1+(.02396*d)**2),v,4.55),(u+.587*sqrt(1+(.02396*d)**2),v,10.79),.017,dk,5)
  for j in range(3):
   x,y=290+7.18*j,s*8.5
   b.box(x,y,.59,2.1,2.1,1.08,plinth);b.box(x,y,5.84,1.48,1.48,10.5,coral)
   for v in (-.43,0,.43):b.box(x+.742,y+v,6.1,.027,.16,9.63,trim)
   b.line((x,y),(297,0),.142,1.,sidewalk)
 b.box(251,0,.51,4.35,15,.76,plinth)
 for i in range(5):
  b.box(251,(i-2)*2.47,6.02,1.36,2.44,11.6,stone if i<4 else coral)
 b.finish()
 # Low free-standing dedicatory marker in front of the two gate wings.
 b=batch('东门 · 中央题名石')
 for z,w,d,h,m in [(.146,3.65,16.3,.29,plinth),(.53,2.54,15.4,.57,stone),(1.89,1.25,14.9,2.23,trim)]:
  b.box(372,0,z,w,d,h,m)
 ob=b.finish();mod=ob.modifiers.new('倒角','BEVEL');mod.width=.075;mod.segments=3
 b=batch('东门 · 四字校名')
 b.face([(372.636,y,z) for y,z in [(-4.9,.94),(4.9,.94),(4.9,2.86),(-4.9,2.86)]],insc)
 ob=b.finish();uv=ob.data.uv_layers.new()
 for k,co in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[k].uv=co
 b=batch('东门 · 金石纹样')
 for k in range(6):
  x=290+7.18*(k%3);s=1 if k<3 else -1;y=s*8.5
  for i in range(7):
   z=1.78+i*1.29;b.box(x,y,z+.67,1.504,1.504,.05,stone)
   for j in range(12):
    a=j*pi/6;u=.39*cos(a);v=.39*sin(a)
    b.box(x+u,y-.764,z+v,.18,.072,.064,plinth)
   b.box(x,y-.77,z,.39,.051,.4,plinth)
 for k in range(9):
  z=1.87+k*.88
  for j in range(-16,17):
   b.box(251.698,j*.34,z,.035,.175 if j%2 else .216,.29 if j%3 else .22,plinth)
 for i in [-1,1]:
  for j in range(12):
   b.tube((355.7,i*(9+.224*j),0),(355.7,i*(9+.224*j),1.17),.04,steel)
  b.tube((355.7,i*9,1.17),(355.7,i*11.46,1.17),.058,silver)
 for k in range(-10,11):
  for sign in [-1,1]:
   x0=max(364,372-11+1.05*k);x1=min(379.7,372+11+1.05*k)
   if x1>x0:b.line((x0,sign*(x0-372-1.05*k)),(x1,sign*(x1-372-1.05*k)),.077,.075,yellow)
 b.finish()
def pond():
 b=batch('东区 · 岛与滨岸步道')
 points=[]
 for a in np.linspace(0,2*pi,148,endpoint=False):
  def r(t):return math.copysign(abs(t)**.42,t)
  points.append((275+75*r(cos(a))+.77*sin(13*a),124+49*r(sin(a))+1.15*cos(12*a)))
 rippled_lake('东区湖面',[world(*p)[:2] for p in points],.135,water_shader())
 for i,(u,v) in enumerate(points):
  x=u-275;y=v-124
  for k in range(4):
   w=U(.47,1.42);b.ball(u+x*.009+U(-1.1,1.1),v+y*.018+U(-1.2,1.2),.19,w,w*.81,U(.18,.68),C([stone,plinth,leaves[0]]),7,4,.22)
  if i%3==0 and (x<0 or u<345):plant(u+x*.138,v+y*.25,U(7.4,14),1,k=5 if i%2 else 0)
 bank=[(275+(x-275)*1.075,124+(y-124)*1.109) for x,y in points]
 b.path(bank+[bank[0]],.095,2.92,paving)
 b.ball(247,109,-.6,18.3,13.4,2.3,grass2,36,9,.083)
 for i in range(18):
  a=2*pi*i/18;b.ball(247+16*cos(a),109+12*sin(a),.6,2.11,2.21,.96,leaves[0],9,5,.296)
  plant(247+U(-10,10),109+U(-8,8),U(7.5,15),1,5 if i%3 else 1)
 for i in range(13):b.flat(273,187.7+i*1.91,.054,128,1.86,sidewalk)
 for x in range(210,352,20):lamp(b,x,182)
 b.finish()
def build():
 global grey_gate
 grey_gate=mat('东区步道','b7b4ab',.61,0,'c6b0a0',1.67,.008)
 plaza();gate_east();pond()
