from core import *
from trees import *
import sport,json
M=json.load(open(assets+'layout.json',encoding='utf-8'));rects=M['rects'];paths=M['lines']
def roads():
 b=Batch('校园路网 · 透水路面与标线')
 for i,(name,pts) in enumerate(paths.items()):
  if name in ['南北主轴','主楼后广场','鼎新北路'] or '岸' in name or '广场池' in name:continue
  walk='小径' in name
  w=(3.1 if walk else (34 if name in ['硅谷大街','飞跃路'] else 9))
  for p,q in zip(pts,pts[1:]):
   x,y=p;u,v=q;a=atan2(v-y,u-x);l=math.dist(p,q)
   b.at((x+u)*.5,(y+v)*.5,0,a);b.flat(0,0,-.02+i*.0009,l+1,w+3.9,paving);b.flat(0,0,.008+i*.0008,l+.13,w,sidewalk if walk else asphalt)
   if not walk:
    for j in range(round(l/8)):b.flat(-l/2+j*8+3,0,.047,4,.135,yellow)
    for s in [-1,1]:
     b.flat(0,s*(w/2-.31),.042,l,.108,line)
     if w>30:
      for k in range(1,4):
       for j in range(round(l/8)):b.flat(-l/2+j*8+3,s*k*3.6,.048,4,.137,line)
     if name not in ['体育场西侧','湖畔东路','球场西路','湖畔西路','清湖路','敬信北侧'] and l>44:
      for j in range(round(l/9)):
       xx,yy,_=b.tr(-l/2+j*9+5,s*(w/2+3.2)+U(-.68,.68))
       if yy>125 or abs(xx)>100:tree(xx,yy,U(8,14))
    if not walk and w<20:
     for j in range(round(l/32)):
      xx=-l/2+14+j*32;b.tube((xx,w/2+.5,0),(xx,w/2+.5,7.8),.078,steel,6,.045);b.tube((xx,w/2+.5,7.8),(xx,w/2-1,8.2),.057,steel)
      b.box(xx,w/2-1,8.2,.24,.87,.11,line)
 b.at();b.flat(0,275,.048,103,85,paving);b.flat(0,207,.012,266,145,paving)
 for x in (-57,57):
  b.flat(x,223,.05,18,68,grass2);row((x,190),(x,253),7,12,1)
  b.flat(x*1.97,294,.069,55,32,grass2);grove(1.97*x,294,44,30,24)
 for s in (-1,1):
  row((s*34,249),(s*34,287),7,10,1)
  for j in range(4):row((s*(27+5*j),449),(s*(95+9*j),505),8,9)
  grove(s*101,472,71,54,35,9)
 row((-200,20),(-200,175),8,12)
 for p in [(82,396),(-92,356),(-8,386)]:tree(*p,14,lod=2)
 b.finish()
def campus_blocks():
 b=Batch('教学与宿舍群 · 北苑及体育场西侧')
 walls=[brick,mat('褐色砖','a15642'),mat('砂浆粉刷','e5dbbb'),mat('陶土红','a56a55'),wall]
 windows=[glass,glass2,ink,mat('天光玻璃','71818a',.32,.32)]
 def block(x,y,w,d,n,m,sloped=False,detail=True):
  h=n*3.46
  b.box(x,y,h/2,w,d,h,m);b.box(x,y,.75,w+.45,d+.45,1.5,plinth)
  b.box(x,y,h-.36,w+.86,d+.86,.97,trim);b.box(x,y,h+.06,w-.4,d-.4,.42,dk)
  if sloped:b.hip(x,y,h+.29,w+1,d+1,2.7,roof)
  for s in [-1,1]:
   if not sloped:b.box(x+w*.32*s,y,h+1.17,4.6,4.6,2.21,wall);b.box(x+w*.32*s,y,h+2.41,5,5,.33,plinth)
   for axis in [0,1]:
    W,D1=(w,d) if not axis else (d,w)
    def face(x1,x2,z1,z2,m1,f=.031):
     pts=[(x+xx,y+s*(D1/2+f),z) if not axis else (x+s*(D1/2+f),y+xx,z) for xx,z in [(x1,z1),(x2,z1),(x2,z2),(x1,z2)]]
     if (s==1)^bool(axis):pts.reverse()
     b.face(pts,m1)
    count=max(1,int(W/3.68));step=W/count
    for r in range(n):
     z=r*3.46+.88
     for j in range(count):
      x0=-W/2+(j+.5)*step
      face(x0-1.22,x0+1.22,z,z+1.94,C(windows))
      if detail:face(x0-.049,x0+.049,z,z+1.94,trim,.06)
     if r%3==2:face(-W/2,W/2,z-.58,z-.27,trim,.065)
    for i in [-1,1]:face(i*W/2-.38,i*W/2+.38,.35,h-.8,trim,.09)
 def courtyard(w,d,n,m,slope=True,closed=True):
  for s in [-1,1]:
   block(s*(w/2-8.5),0,17,d,n,m,slope);
   if closed or s<0:block(0,s*(d/2-8.4),w-34,16.8,n-1,m,slope)
  for s in (-1,1):b.flat(0,s*d*.15,.092,w-34,4,paving)
  b.flat(0,0,.091,4,d-24,paving)
 for key,(x,y,w,d,a) in rects.items():
  b.at(x,y,0,D(a))
  if key.startswith(('西北U','李四光','东北公寓北','东北公寓南','东北高层','南苑宿舍','南苑六')):
   n=12 if '高层' in key else (5 if '李四光' in key else 6)
   b.flat(0,0,-.01,w+12,d+12,paving);b.flat(0,0,.016,w-3,d-3,grass2)
   courtyard(w,d,n,brick if y<500 or x>0 else C(walls[2:]),'高层' in key or '西北' in key,'西北' not in key and '南苑宿舍' not in key)
   if '高层' in key or '公寓北' in key or '公寓南' in key:
    for j in range(13):tree(x+U(-13,13),y+U(-36,36),U(7,13))
  elif key.startswith(('东侧教学楼','西侧条楼','东北综合楼','东北公寓附楼')):block(0,0,w,d,4,C(walls),False)
  elif key.startswith(('体育馆西','圆顶体育馆')):
   b.flat(0,0,.04,w+15,d+13,sidewalk)
   if '圆顶' in key:
    b.tube((0,0,0),(0,0,15),37,plinth,56);b.ball(0,0,15,40,40,6,wall,52,11);continue
   m=wall
   b.box(0,0,9,w,d,18,m);b.box(0,0,17.5,w+2,d+2,1.5,plinth);b.box(0,0,18.67,w*.99,d*.99,1.1,glass2)
   for s in [-1,1]:
    b.box(0,s*d*.5,8,w*.7,.5,13,glass)
    for k in range(-6,7):b.box(k*w*.055,s*d*.503,8,.38,.9,14,trim)
    for k in range(16):b.box(s*w*.5,(k-7.5)*d/16,10,.38,d/25,11,glass)
   for j in range(19):b.box(0,(j-9)*d/19,19.34,w,.32,.43,silver)
   for j in range(7):b.box(0,(j-3)*d/7,19.6,w*.65,1.74,.6,glass)
 b.finish()
def lake():
 b=Batch('清湖 · 环湖步道与岸线')
 from environment import water_shader
 water=water_shader()
 for name in ['清湖南岸','清湖北岸']:
  pts=paths[name][:-1]
  for k in range(3):pts=[(x*(1-i)+u*i,y*(1-i)+v*i) for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]) for i in [.25,.75]]
  x0,y0=np.mean(pts,axis=0)
  for scale,m,z in [(1.14,paving,.049),(1.097,grass2,.064),(1.013,soil,.081),(1,water,.114)]:
   if m==water:
    from environment import rippled_lake
    rippled_lake(name,pts,.128,m)
   else:b.face([(x0+(x-x0)*scale,y0+(y-y0)*scale,z) for x,y in pts[::-1]],m)
  for i,(x,y) in enumerate(pts):
   u=x-x0;v=y-y0;b.ball(x+.01*u,y+.01*v,.18,U(.6,1.36),U(.5,1.38),U(.24,.56),C([stone,plinth,leaves[0]]),6,4,.21)
   if i%2==0 and (y<734 or x>115 or x<55):tree(x+.19*u,y+.19*v,U(7.4,15),k=5 if i%6==0 else None,lod=1)
   for j in range(6):
    r=U(.99,1.095);w=U(.36,1.56);b.ball(x0+r*u+U(-1.5,1.5),y0+r*v+U(-1.5,1.5),.47,w,w*.79,w*.8,C(leaves[:2]),7,4,.19)
 b.path(paths['鼎新广场池'],.078,11,water)
 for s in [-1,1]:
  for x in range(-55,49,4):b.ball(x,477+s*10+4*sin(x*.13),.7,2.84,1.6,1.31,leaves[0],7,4,.3)
 b.at(95,649);b.tube((0,0,.05),(0,0,.55),6.7,plinth,8)
 for j in range(8):
  a=pi*j/4;b.tube((3.5*cos(a),3.5*sin(a),.55),(3.5*cos(a),3.5*sin(a),4.4),.16,brick)
 b.tube((0,0,4.25),(0,0,7.32),5.44,roof,8,.27)
 b.at(157.8,881.7,0,D(-35.3));b.flat(0,3,.026,124,158,paving)
 b.flat(0,-82,.134,65,25,paving)
 for i in range(9):b.flat(0,-72-2.7*i,.143,64,.025,plinth)
 for x in [-26,-17,-9,9,16,24]:
  xx,yy,_=b.tr(x,-88);tree(xx,yy,U(7,11),lod=2)
 for x in (-29,29):
  for y in (-47,-19,9,37):
   for j in range(5):
    u,v,z=b.tr(x+U(-11,11),y+U(-3,3));tree(u,v,U(7,10))
 for x in (-41,41):
  for y in [-54,-32,0,34]:
   xx,yy,_=b.tr(x,y);tree(xx,yy,11)
 b.finish()
 row((150,551),(142,754),8.6,12,1);row((-201,831),(-4,828),8,10,1)
 grove(21,866,50,58,30);grove(179,773,62,24,16)
def build():
 roads();sport.build();lake();campus_blocks()
