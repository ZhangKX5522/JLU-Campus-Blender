"""中区教学、生活组团和校内路网。底图以 z3 (21,80) 为原点。"""
from core import *
from geo import tile
from trees import tree,grove,row
import east
def P(x,y):return tile(21*256+2.6*x,80*256+2.6*y,3)
roads=[]
def blocks():
 buff=mat('中区 · 米色面砖','ba8968',.71,0,'daa27c',3,.006)
 cream=mat('中区 · 洗石子','ada699',.69,0,'ded7c3',2,.019)
 def mass(b,x,y,w,d,n,m,entr=False):
  H=n*3.38
  b.flat(x,y,.023,w+3.3,d+3.3,paving)
  b.box(x,y,H/2,w,d,H,m);b.box(x,y,.52,w+.3,d+.3,1.15,plinth)
  b.box(x,y,H-.18,w+.75,d+.75,.61,trim);b.box(x,y,H+.11,w-.47,d-.47,.43,dk)
  for k in [-1,1]:
   b.box(x,y+k*(d/2-.03),H+.39,w,.29,.59,wall);b.box(x+k*(w/2-.08),y,H+.39,.27,d,.59,wall)
   if w>19:
    b.box(x+w*.309*k,y,H+1.35,4.89,4.24,2.12,cream);b.box(x+w*.309*k,y,H+2.53,5.17,4.78,.37,stone)
    b.tube((x+k*w*.3,y+3.23,H+.22),(x+k*w*.3,y+3.23,H+1.6),.392,steel,10)
   for ax in [0,1]:
    L,T=(w,d) if not ax else (d,w);count=max(1,int(L/3.38))
    def face(u,z,a,h,v,mat):
     pts=[(x+i,y+k*(T*.5+v),j) if ax==0 else (x+k*(T*.5+v),y+i,j) for i,j in [(u-a/2,z-h/2),(u+a/2,z-h/2),(u+a/2,z+h/2),(u-a/2,z+h/2)]]
     if (k>0)^bool(ax):pts.reverse()
     b.face(pts,mat)
    for i in range(count):
     u=(i+.5)*L/count-L/2
     for j in range(n):
      z=1.92+3.38*j
      face(u,z,2.07,1.98,.026,wall);face(u,z,1.88,1.78,.052,C([glass,glass,glass2,ink]))
      face(u,z,.087,1.83,.073,trim)
      if ax==0:face(u,z+.45,1.92,.074,.076,trim)
     if i%6==0:face(u-L/count*.43,H/2,.13,H,.083,silver)
    if n>=5:face(0,3.47,L,.27,.053,trim)
  if entr:
   b.box(x,y-d*.5,1.5,4.74,.91,3.,glass);b.box(x,y-d*.5-1,3.21,5.66,2.83,.36,wall)
   for i in range(3):b.box(x,y-d*.5-1.31+i*.28,.12+i*.138,5.,1.68,.165,plinth)
 for s in range(4):
  b=Batch('中区 · 生活组团 %d'%(s+1))
  for i in [0,1]:
   x,y=-560+8.4*s+52*i,687+49.3*s-8.26*i
   b.at(x,y,0,D(-9.2))
   mass(b,0,0,40.1,13.72,6,buff,True)
   for k in [1,-1]:mass(b,k*13.52,14.,13.1,15.4,6,buff)
   b.flat(0,14,.035,14,18.5,grass2)
   for q in [(-4,14),(3,18)]:
    a,c,_=b.tr(*q);tree(a,c,8)
  b.finish()
 b=Batch('中区 · 南排宿舍及体育场东侧附楼')
 b.at(-507,876,0,D(-10));mass(b,0,0,80,14.5,5,cream,True)
 for i,(x,y,w,d,n) in enumerate([(-446,667,36,19,3),(-436,697,30,30,3),(-452,731,39,17,4),(-435,762,32,28,3),(-414,794,34,20,3),(-437,813,36,14,3),(-408,848,27,33,2)]):
  b.at(x,y,0,D(-9.4));mass(b,0,0,w,d,n,cream,True)
  b.box(w*.23,-2,n*3.38+.7,w*.31,d*.45,.72,glass2)
 b.finish()
 b=east.batch('东门南侧 · 连廊、圆厅与双天窗')
 mass(b,255,-181,118,31,4,wall,True)
 mass(b,261,-151,114,14.6,3,cream);mass(b,304,-161,16,9,3,wall)
 for u in [222,291]:
  b.box(u,-181,14.08,34,6.9,.87,glass2)
  for j in range(-7,8):b.box(u+2.26*j,-181,14.57,.101,7.13,.14,silver)
 for z,r,h,m in [(0,11,11,glass2),(11,11.6,.5,wall),(11.5,10.6,4.,glass),(15.5,11.2,.56,trim),(16.06,9.71,.34,dk)]:
  b.tube((263,-192,z),(263,-192,z+h),r,m,42)
 for a in np.linspace(0,pi,22):
  b.tube((263+11*cos(a),-192-11*sin(a),0),(263+11*cos(a),-192-11*sin(a),11.3),.189,trim)
 b.finish()
def network():
 b=Batch('中区 · 车行道、人行道及校门')
 def road(q,w=8.1,allees=True):
  for idx,((x,y),(xx,yy)) in enumerate(zip(q,q[1:])):
   a=atan2(yy-y,xx-x);l=hypot(xx-x,yy-y)
   b.at(x,y,0,a);z=.021+U(-.002,.004)
   b.flat(l/2,0,z-.022,l+3,w+4.1,sidewalk);b.flat(l/2,0,z,l+1,w,asphalt)
   roads.append([x,y,xx,yy,w])
   for k in [1,-1]:
    b.flat(l*.5,k*(w*.5-.2),z+.011,l,.102,line)
    if allees:
     for j in range(int(l/9.4)):
      u,v,_=b.tr(5+j*9.4,k*(w/2+3.75)+U(-.28,.28));tree(u,v,U(8,14),lod=0)
   for j in range(int((l-9)/7)):b.flat(j*7+6.8,0,z+.015,3.83,.119,yellow)
   for j in range(int(l/33)):
    s=w/2+.62;u=16+j*33
    b.tube((u,s,0),(u,s,7.8),.097,steel,7,.04);b.tube((u,s,7.8),(u,s-1.8,8.51),.053,steel);b.box(u,s-1.8,8.5,.36,.93,.11,silver)
   if l>85:
    for k in range(-4,5):b.flat(l-9.,k*.79,.051,3.5,.43,line)
 def maproad(*p,w=8.1):road([P(*q) for q in p],w)
 W=lambda x,y:east.world(x,y)[:2]
 maproad((216,72),(281,87),(321,98),(409,114),(528,138),(629,156),(670,162),(702,176),(759,215),(824,259),(921,325),(954,346),(1219,534),w=11)
 maproad((670,162),(693,108),w=10)
 maproad((340,166),(480,180),(554,155),(628,169),(670,162))
 road([(-427,632),(-481,642),(-606,662),(-567,892),(-534,1044),(-498,1267)])
 # Align junctions with the map axes and keep service roads outside building aprons.
 road([(-378,875),(-480,894),(-569,907),(-567,892)])
 road([(-606,662),(-603,641)])
 road([(-588,767),(-705,784)],6.6)
 road([(-704,631),(-711,754),(-688,860),(-649,1051),(-532,1044),(-380,1012)])
 road([(-705,784),(-729,675),(-743,622)],6.8)
 road([(-688,860),(-895,891),W(-193,55)])
 road([(-966,795),(-1048,695),(-1059,655)])
 road([W(-193,-54),W(-193,54),(-966,795)])
 road([(-649,1051),(-754,1067),(-893,966),W(-193,-54)])
 road([(-783,1046),(-762,1266)],7.1)
 road([(-500,1267),(-736,1264),(-815,1271),(-900,1269),(-1094,1279),W(362,-223)],7.4)
 road([(-814,1270),(-843,1143),(-887,1142),W(-52,-175)],6.9)
 road([(-783,1046),(-845,1098),(-843,1143)],6.3)
 road([W(181,-55),W(181,-216),W(332,-216)],6.5)
 road([W(-52,-54),W(-52,-175),W(45,-175)],7.8)
 road([W(-194,54),W(-194,207),W(-191,263)],6.9)
 road([(-448,888),(-423,1021)],6.7)
 # A narrow path passes between the staggered dormitory and service wings.
 b.at()
 b.path([(-480,642),(-478,710),(-472,752),(-461,785),(-459,816),(-452,860),(-448,888)],.058,2.82,paving)
 b.at(-790,574,0,D(-8))
 for k in [-1,1]:
  b.box(k*11,0,3.11,4.3,4.1,6.29,trim);b.box(k*11,0,6.61,5.1,4.95,.56,plinth)
 b.at(-813,1269,0,D(-13.75))
 for k in [-1,1]:
  b.box(k*14,0,2.24,6.38,8.61,4.4,stone);b.box(k*14,0,2.56,6.5,8.65,2.3,glass)
  b.box(k*14,0,4.63,7.65,9.46,.58,trim)
  b.box(k*23.5,2.1,2.5,13.69,.74,5.,trim)
  for i in range(16):b.tube((k*(29+i*.48),2,0),(k*(29+i*.48),2,2.54),.063,steel)
 b.finish()
def garden():
 b=Batch('学院路 · 运动草坪、运动场、园景与停车带')
 b.at(-426,1146,0,D(-9))
 field=mat('绿茵场 · 修剪','4e7028',.8,0,'798d38',.61,.03);field2=mat('草坪边线','96a75a')
 b.flat(0,0,.03,144,198,soil)
 for j in range(-7,8):b.flat(j*9.15,0,.046,9.18,192,field if j%2 else grass2)
 for s in [-1,1]:
  b.flat(64*s,0,.059,.105,184,field2);b.flat(0,92*s,.059,128,.105,field2)
  for j in range(17):
   u,v,_=b.tr(71*s,(j-8)*10.7);tree(u,v,U(8.8,12),lod=1)
  for i in range(12):b.tube((68*s,(i-5.5)*16.8,0),(68*s,(i-5.5)*16.8,2.9),.075,steel)
 for k in (-1,1):
  b.tube((-68,92*k,.2),(68,92*k,.2),.05,steel)
  for j in range(4):b.tube((68*k,-92,.48+j*.75),(68*k,92,.48+j*.75),.026,steel)
 b.at(-728,955,0,D(-9.1))
 for j in range(-2,3):
  b.flat(j*14.6,0,.071,14.4,35,sidewalk)
  for h in [-1,1]:
   b.flat(j*14.6,h*12,.08,10.9,.137,line);b.flat(j*14.6+5.39*h,0,.08,.137,24,line)
   b.tube((j*14.6+6*h,0,0),(j*14.6+6*h,0,1.22),.064,steel)
  b.box(j*14.6,0,.66,12,.04,.97,ink);b.box(j*14.6,0,1.16,12,.05,.074,line)
 # Open courts and paths on both sides of the Mayflower axis
 b.at(east.X,east.Y,0,east.A)
 for x,y,w,d in [(0,95,94,66),(-109,-75,98,28),(0,-113,82,100),(104,-68,115,13),(-230,-22,42,24)]:
  b.flat(x,y,.017,w,d,sidewalk)
  for j in range(-int(w/7),int(w/7)+1):b.flat(x+3.5*j,y,.029,.089,d,plinth)
  for j in range(-int(d/7),int(d/7)+1):b.flat(x,y+3.5*j,.032,w,.088,plinth)
 for i in [-1,1]:
  for k in [-1,1]:
   x=27*i;y=95+16*k
   b.flat(x,y,.067,34,21,grass2);b.flat(x,y,.062,35.4,22.4,stone)
   for j in range(7):east.plant(x+U(-13,13),y+U(-7,7),U(5.3,9.5))
  b.flat(3+i*25,-104,.059,28,34,grass2)
  for j in range(8):east.plant(3+i*25+U(-11,11),-104+U(-14,14),U(4,9))
 b.at(-801,1177,0,D(-9.6))
 b.flat(0,0,.006,40,122,asphalt)
 for s in (-1,1):
  b.flat(-26,s*40.2,.012,20,6.2,asphalt)
  b.flat(24,s*19.8,.012,14,6.2,asphalt)
 tire=mat('轮胎 · 深灰','262928',.83)
 paint=[mat('车漆 · '+c,c,.24,.31) for c in ('c6c7c1','faf8ec','242729','657480','276694','7c2822')]
 def parked_vehicle(x,y):
  coat=C(paint)
  height=U(1.38,1.64)
  b.box(x,y,.62,1.77,4.19,.68,coat)
  b.box(x,y,.33,1.72,4.04,.2,tire)
  b.box(x,y,.91,1.82,4.03,.19,coat)
  b.geom([(x+u*width,y+d+v*length,z) for z,width,length,d in ((.96,.86,1.68,.13),(height,.701,.993,.14)) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],glass)
  b.box(x,y+.14,height+.012,1.43,2.03,.08,coat)
  for k in (-1,1):
   b.box(x+.55*k,y-2.1,.78,.47,.06,.15,wall)
   b.box(x+.55*k,y+2.1,.77,.54,.06,.15,red)
   b.box(x+.905*k,y-.8,.99,.25,.14,.11,coat)
   for v in (-1.33,1.33):
    b.tube((x+.72*k,y+v,.32),(x+.93*k,y+v,.32),.308,tire,11)
    b.tube((x+.93*k,y+v,.32),(x+.94*k,y+v,.32),.189,silver,10)
 for j in range(6):
  v=19.8*(j-2.5)
  for i in range(13):b.flat((i-6)*2.8,v,.022,.09,5.7,line)
  b.flat(0,v+2.8,.025,33.6,.11,line)
  b.flat(0,v+6.18,.033,30.5,3.71,grass2)
  for i in range(6):
   u,w,_=b.tr((i-2.5)*5.45,v+6.1);tree(u,w,U(6,9),lod=1)
  for i in range(-6,6):
   if U(0,1)<.43:continue
   parked_vehicle(i*2.8+1.4,v)
 b.finish()
 for x,y,w,d,n,h in [(-548,595,85,50,49,9),(-648,600,108,51,58,10),(-720,585,90,47,38,11),(-746,996,113,47,65,12),(-822,974,47,61,31,10),(-987,655,25,51,15,10),(-871,606,55,44,37,10),(-507,937,49,82,31,11),(-389,905,32,58,15,10),(-591,748,11,157,23,9),(-838,1232,25,59,12,11)]:
  grove(x,y,w,d,n,h)
 for x,y in [(-196,993),(-304,1015),(-165,1089),(-288,1109),(-132,1193),(-263,1201)]:grove(x,y,23,34,6,9,1)
 for i in range(34):
  for j in [1,-1]:tree(-256.6+1.302*i+j*3.55,941+5.857*i-j*.788,U(7,11),lod=1)
 for u,v,w,d,n in [(-193,-99,94,90,61),(-257,-70,49,83,38),(264,-96,145,69,119),(337,-151,24,52,19),(169,-132,11,129,21),(127,80,47,26,21),(-118,74,60,21,14),(-160,223,37,73,15),(215,271,192,22,51),(-24,-264,124,43,23),(-307,179,117,34,27)]:
  for i in range(n):east.plant(u+U(-w/2,w/2),v+U(-d/2,d/2),U(8,15),0)
def build():blocks();network();garden()
