from core import *
def entrance():
 for ob in list(bpy.data.objects):
  if ob.name.startswith('树 ·'):
   x,y,z=ob.location
   dx=x-116.35;dy=y-823.55
   u,v=.816*dx-.578*dy,.578*dx+.816*dy
   if -89<v<10 and abs(u)<12.5:
    bpy.data.objects.remove(ob,do_unlink=True)
 b=Batch('敬信楼 · 门前道')
 b.at(116.35,823.55,0,D(-35.3));b.flat(0,-16,.096,14,33,paving)
 b.flat(0,-24,.118,13,6,asphalt)
 for i in range(-6,7):b.flat(i*.76,-24,.13,.36,5.2,line)
 for s in (-1,1):
  for j in range(12):b.ball(s*7.4,-j-11,.58,.88,.7,.64,leaves[0],7,4,.23)
 b.finish()
def parterre():
 b=Batch('西北门 · 细叶与花序')
 r=random.Random(2118);u=r.uniform;chs=r.choice
 palette=[mat('金盏菊','ffc627'),mat('百日菊','e34523'),mat('矮牵牛','fbeccc'),mat('一串红','ae171c'),mat('鼠尾草','ae83c5')]
 def scatter(x,y,z,w,n,colors,flowers=False):
  for j in range(n):
   a=u(0,pi*2);r=u(.06,1.17);xx=x+cos(a)*w*r;yy=y+sin(a)*w*r
   h=z+(.28-.24*r*r)+u(-.064,.061)
   s=u(.037,.105) if flowers else u(.053,.163);c=cos(a)*s;v=sin(a)*s
   if flowers:
    b.face([(xx-c,yy-v,h-.025),(xx+v,yy-c,h+.029),(xx+c,yy+v,h+.04),(xx-v,yy+c,h-.033)],chs(colors))
    if j%2==0:b.face([(xx+c,yy+v,h+.03),(xx-v*.4,yy+c*.4,h-.28),(xx+v*.4,yy-c*.4,h-.31)],leaves[0])
   else:b.face([(xx-c,yy-v,h-.22),(xx+v,yy-c,h),(xx+c,yy+v,h+.1),(xx-v,yy+c,h)],chs(colors))
 for s in [-1,1]:
  for j in range(95):
   y=36+j*.64;x=s*(10.8+1.1*sin(j*.167))
   for k in range(2):
    scatter(x-2.1*k*s,y,.77,.97,76,[leaves[2],leaves[2],leaves[0]] if k else [leaves[1],leaves[3]])
    if j%3==1:scatter(x-2.1*k*s,y,.92,.87,45,[palette[3]] if k else [palette[0],palette[2]],True)
  for j in range(7):scatter(s*(3.9+j*.45),31.65,.5,.56,125,[leaves[0],leaves[3]])
 for j in range(4):
  for i in range(-25,26):
   x=i*.259;y=30.19-j*.51+.034*x*x
   b.ball(x,y,.299,.33,.29,.231,leaves[0],6,4,.13);scatter(x,y,.359-j*.049,.37,34,[[palette[3],palette[1]],[palette[0],palette[2]],[palette[3],palette[4]],[palette[2],palette[4]]][j],True)
 for y in (121,146):
  for i in range(116):
   scatter(12*sin(i*.054),y+3.8*cos(i*.054),.97,.85,26,[palette[3],palette[0]],True)
 for s in (-1,1):
  for j in range(33):
   x=s*(22.2+U(.15,.29));y=25+j*2.25
   b.box(x,y,.155,.24,2.21,.147,plinth)
 b.finish()
def lakeside():
 from trees import tree,row,grove
 from campus import paths
 b=Batch('湖岸 · 芦苇与柳')
 reeds=[mat('苇 '+c,c) for c in ['8e9c36','59742b','9a934c','677a29','6d862b','b5ac53']]
 for i in range(150):
  a=i*2*pi/150;x=72+64*cos(a);y=717+61*sin(a)
  if y>748 and x>24 and x<105:continue
  if x<10 or x>132:continue
  if i%5==0:tree(x,y,U(6.1,11.8),k=C([0,3,2]),lod=1)
 pts=paths['清湖南岸'][:-1]
 for _ in range(4):pts=[(x*(1-i)+u*i,y*(1-i)+v*i) for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]) for i in [.25,.75]]
 x0,y0=np.mean(pts,axis=0)
 trail=[]
 for i,(x,y) in enumerate(pts):
  theta=i*pi/36;f=1.114+.027*sin(theta);trail.append((x0+f*(x-x0),y0+f*(y-y0)))
  if i%7==1 and y>738 and abs(x-80)>12:tree(x0+1.153*(x-x0),y0+1.15*(y-y0),U(6,9.8),lod=2)
  if sin(2*theta)+.69*sin(3.1*theta)<-.67:continue
  for k in range(60):
   f=U(.959,1.034);u=x0+(x-x0)*f+U(-.83,.83);v=y0+(y-y0)*f+U(-.83,.83)
   for q in range(3):
    w=U(.033,.098);r=U(.33,1.44);b.face([(u-w,v,.113),(u+w,v,.113),(u+U(-.37,.45),v+U(-.38,.38),r)],C(reeds))
 b.path(trail+[trail[0]],.135,1.74,sidewalk)
 for x,y,a in [(65,778,-.42),(100,767,-.15),(45,792,.05),(21,779,1.24),(128,749,-.79),(132,677,-1.2)]:
  b.at(x,y,.15,a)
  for j in range(8):b.box(0,j*.125,.415 if j<4 else .58+.121*(j-4),2.4,.113,.104,soil)
  for s in [-1,1]:b.box(.93*s,.25,.18,.1,.39,.44,steel)
 b.at()
 for x,y in [(42,792),(124,769),(132,704),(22,687),(-20,747),(-8,622),(155,638)]:
  for j in range(11):b.ball(x+U(-5,5),y+U(-3,3),.62,U(1,2.5),U(1,2),U(.81,1.9),C(leaves[:2]),8,5,.26)
 row((-251,605),(-213,785),8,10,1)
 row((-269,600),(-226,793),8.1,9,1)
 row((-480,828),(-185,816),7,10,1)
 row((-374,609),(-285,596),7,9,0)
 b.finish()
def athletics():
 from trees import row,grove,tree
 b=Batch('看台后廊 · 铝格栅和检票口')
 b.at(-325.4,717,0,D(-10.4))
 b.flat(61,0,.081,30,147,paving)
 for s in (-1,1):
  for j in range(6):
   y=s*(j*11.13+5.57)
   b.box(66.72,y,3.5,.58,10.8,6.88,brick)
   b.box(67.08,y,2.05,.18,7.78,4.1,glass)
   for k in range(-3,4):b.box(67.2,y+k*1.06,2.05,.12,.112,4.1,plinth)
   b.box(67.26,y,4.22,1.83,9.1,.295,trim);b.box(67.29,y,5.47,.26,7.63,1.2,glass2)
   for t in [-1,1]:b.box(67.4,y+4.96*t,4.2,.78,.65,8.42,trim)
  b.box(66.85,0,7.73,1.8,135.2,.95,trim)
  for j in range(4):
   b.box(48.1,s*(5.5+j*7.86),1.12,1.37,7.51,1.98,roof)
   b.box(47.2,s*(5.5+j*7.86),1.91,.42,7.51,.15,glass2)
  for j in range(4):b.flat(41.5,42.4+s*.48*j,.163,9.68,.15,line)
  for j in range(19):
   x=s*49.8;y=-44+j*5.1
   b.tube((x,y,0),(x,y,1.68),.061,steel);b.box(x,y+2.56,1.63,.105,5.14,.1,silver)
   if j%2==0:b.box(x,y+2.5,.84,.11,4.74,.86,blue if j%4 else red)
 for k in range(9):
  b.flat(36.5+1.22*k,-20,.17,.08,37,line)
 b.at();b.path([(-212,785),(-230,698),(-251,604)],.071,3.7,sidewalk)
 b.path([(-396,701),(-438,708),(-417,808)],.071,8,asphalt)
 b.path([(-196,804),(-30,803),(2,811)],.077,3,sidewalk)
 for s in (-1,1):
  for j in range(19):
   x=22*s;y=268+j*2.56
   b.flat(x,y,.088,1.6,2.5,dk)
 b.at(0,312)
 for j in range(-8,9):b.flat(4.76*j,0,.085,.079,12,dk)
 for i in (-1,1):
  b.box(29*i,0,.59,17,7,1,plinth);b.box(29*i,0,1.17,16.5,6.44,.41,leaves[1])
 b.at()
 for i in range(18):b.flat(-129+i*15.55,381,-.043,15.548,106.2,grass if i%2 else grass2)
 b.finish()
 for x,y,w,d,n,h in [(-113,278,42,26,20,10),(-317,836,102,9,13,9),(-381,694,11,62,9,7),(-14,858,46,38,19,11),(190,970,46,47,27,12),(-104,934,26,39,19,11)]:
  grove(x,y,w,d,n,h)
 row((-392,678),(-434,672),7,10)
 row((-187,793),(-214,681),9,8)
def threshold():
 # Golden characters and bicycle racks framed by naturally growing tree groups.
 from trees import tree
 b=Batch('敬信楼 · 花池及铺装分缝')
 b.at(116.35,823.55,0,D(-35.3))
 for s in (-1,1):
  for x,y,h in [(15,-10,11.1),(16.2,-17,8.7),(24,-9,9.2),(12.3,-18.9,7.9)]:
   u,v,z=b.tr(s*x,y,.05);tree(u,v,h,0 if x==15 else 1,2)
  for x in [13.5,21]:
   b.box(s*x,-11,.38,5.1,3.52,.61,plinth);b.box(s*x,-11,.673,5.42,3.83,.132,stone)
   b.box(s*x,-11,.764,5.13,3.51,.116,soil)
   for j in range(90):b.ball(s*x+U(-2.35,2.35),-11+U(-1.44,1.44),.978,U(.16,.31),U(.16,.4),U(.21,.52),C(leaves[:3]),6,4,.32)
  for j in range(12):
   u=U(13,34);v=U(-23,-13)
   b.ball(u*s,v,.51,.8,.8,.77,leaves[0],9,6,.19)
  x=s*10.45; y=-15
  b.tube((x,y,.04),(x,y,5.7),.073,steel,10,.042);b.tube((x,y,5.68),(x-s*.8,y,6.25),.046,steel)
  b.box(x-s*.92,y,6.28,.56,.18,.109,steel);b.box(x-s*.92,y,6.211,.51,.18,.034,line)
 for i in range(-29,30):b.flat(i*.97,-8,.157,.012,16,dk)
 for i in range(19):b.flat(0,-.94*i-.8,.16,57,.019,dk)
 for y in (-5.5,-13.9):
  b.flat(0,y,.162,55,.138,dk)
 b.finish()
def markings():
 b=Batch('硅谷大街 · 减速标线')
 b.flat(0,-21,.056,46.2,28,asphalt)
 for s in [-1,1]:
  b.flat(s*19.56,-15,.078,.159,30,line)
  b.flat(s*11.6,-15,.081,.113,30,line)
  for j in range(5):b.flat(15.62*s,-4.7-j*5.98,.081,.126,3.17,yellow)
  for u in [13.68,17.52]:
   x=s*u;y=-13.5;sign=-s
   b.flat(x,y,.082,.27,4.3,line);b.face([(x-.7,y+1.05*sign,.083),(x+.7,y+1.05*sign,.083),(x,y+3.12*sign,.083)],line)
  b.flat(0,-25+s*1.28,.08,39,.126,yellow)
  for j in range(-18,18,2):
   b.line((j-.13*s,-26.24),(j+2.35*s,-23.76),.084,.109,yellow)
  for j in range(3):
   for y in [-3,3]:b.box((20.15+2.2*j)*s,y,.27,.16,.16,.54,silver)
  for j in range(12):
   y=41+j*5.5
   for x,m in [(13.8,plinth),(23.5,plinth)]:b.box(x*s,y,.122,.208,5.485,.104,m)
 for x in range(-10,11):
  for j in range(3):b.flat(x*1.27,24.3+j*1.5,.156,1.247,1.463,paving)
 for x in [-33,-23,23,33]:
  for j in range(4):
   b.flat(x,121+j*12,.091,.056,9,dk)
 b.finish()
