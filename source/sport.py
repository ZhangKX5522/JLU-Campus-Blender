from core import *
from trees import row,grove
def build():
 b=Batch('中心体育场 · 蓝色跑道')
 turf=[mat('球场人造草皮',c,noise=d,scale=1.2) for c,d in [('517231','7e9f41'),('436a35','6a9645')]]
 track=mat('聚氨酯蓝','4384a4',noise='6cabc9',scale=2.5)
 rubber=mat('铁红橡胶','914132',noise='b96449',scale=2)
 court=[mat('球场 '+c,c) for c in ['29675b','125696','bf5130','d0763f','1c5198']]
 def circle(x,y,r,z=.22,w=.123,m=line,n=56,a=0,c=2*pi):
  b.path([(x+r*cos(a+(c-a)*i/n),y+r*sin(a+(c-a)*i/n)) for i in range(n+1)],z,w,m)
 def loop(r):return [(r*cos(pi*i/80),42.2+r*sin(pi*i/80)) for i in range(81)]+[(r*cos(pi+pi*i/80),-42.2+r*sin(pi+pi*i/80)) for i in range(81)]
 def pitch():
  for i in range(18):b.flat(0,105*((i+.5)/18-.5),.196,68,105/18+.002,turf[i%2])
  b.flat(0,0,.208,68,.14,line);circle(0,0,9.15);circle(0,0,.23)
  for s in [-1,1]:
   b.flat(0,s*52.5,.205,68,.136,line);b.flat(s*34,0,.207,.125,105,line)
   for d,w in ((16.5,40.32),(5.5,18.32)):
    b.flat(0,s*(52.5-d),.21,w,.14,line)
    for t in [-1,1]:b.flat(t*w/2,s*(52.5-d/2),.21,.132,d,line)
   circle(0,s*41.5,9.15,a=-pi/2*s-.94,c=-pi/2*s+.94);circle(0,s*41.5,.18)
   for x in [-3.66,3.66]:
    b.tube((x,s*52.53,.2),(x,s*52.53,2.64),.065,line);b.tube((x,s*52.53,2.64),(x,s*54.3,.2),.048,line)
   b.tube((-3.66,s*52.53,2.64),(3.66,s*52.53,2.64),.074,line)
   for i in range(28):b.tube((-3.64+i*.27,s*52.53,2.64),(-3.64+i*.27,s*54.3,.2),.012,line,4)
 b.at(-325.4,717,0,D(-10.4))
 for r,z,m in [(48,.073,plinth),(47,.095,rubber),(46.26,.123,track),(36.5,.132,rubber)]:b.face([(x,y,z) for x,y in loop(r)],m)
 b.flat(41.38,-6,.126,9.76,120,track);b.flat(54,0,.09,14,148,rubber)
 for j in range(9):
  r=36.5+j*1.22;pts=loop(r);b.path(pts+[pts[0]],.153,.073,line);b.flat(r,-54,.156,.079,24,line)
  for t in [pi/2,-pi/2,.47,2.69]:
   b.flat((r+.6)*cos(t),math.copysign(42.2,t)+(r+.6)*sin(t),.162,1.2,.074,line,t)
 for k in (42.2,-57.8):b.flat(41.4,k,.168,9.76,.13,line)
 pitch()
 for i in range(16):
  x=50+i*.955
  b.box(x,0,.18+i*.265,1,136,.53+i*.53,plinth)
  for j in range(6):
   y=(j-2.5)*22.4
   m=court[3 if j in (0,5) else 4]
   b.box(x,y,.6+i*.53,.57,20.3,.23,m)
   b.box(x+.27,y,.86+i*.53,.13,20.3,.47,m)
   for k in range(35):b.box(x+.20,y+(k-17)*.58,.85+i*.53,.12,.034,.49,ink)
 for y in [-67,-45,-22,0,22,45,67]:
  b.tube((50,y,1.6),(66,y,10.18),.057,silver)
  for x in (50,54,58,62,66):b.tube((x,y,.4+.53*(x-50)),(x,y,1.65+.53*(x-50)),.054,silver)
 b.box(63,0,4,7,136,8,trim)
 for y in range(-16,17,4):
  b.tube((64,y,0),(64,y,15),.184,silver);b.tube((64,y,10),(48,y,14.2),.122,silver)
 b.box(55,0,14.5,21,36,.58,roof)
 for j in range(-15,16):b.box(54,j*1.14,14.83,22,.082,.14,glass2)
 for x in (-49,69):
  for y in (-64,64):
   b.tube((x,y,0),(x,y,28),.37,silver,9,.2)
   b.box(x,y,28,1,7,2.9,steel)
   for j in range(-4,5):
    for k in range(-1,2):b.box(x-math.copysign(.55,x),j*.74+y,28+k*.82,.24,.58,.66,warm)
 b.finish()
 row((-399,642),(-370,814),7.8,14,1);row((-384,823),(-250,803),7.3,10,1)
 b=Batch('足球训练场 · 蓝红篮球场')
 b.flat(-116,620,.04,230,81,turf[1])
 for x in (-171,-61):b.at(x,620,0,pi/2);pitch()
 def fence(w,d):
  for s in [-1,1]:
   for x in np.arange(-w,w+.02,4):b.box(x,s*d,2.58,.094,.094,5.15,steel)
   for y in np.arange(-d,d+.02,4):b.box(s*w,y,2.58,.094,.094,5.15,steel)
   for z in [.14,1.4,3.4,5.05]:
    b.box(0,s*d,z,2*w,.04,.045,steel);b.box(s*w,0,z,.04,2*d,.045,steel)
 b.at(-116,620);fence(115,40)
 def basket(i):
  b.flat(0,0,.101,16.5,30.4,court[0 if i else 1])
  for s in [-1,1]:
   b.flat(s*7.5,0,.122,.09,28,line);b.flat(0,s*14,.122,15,.09,line)
   b.flat(0,s*11,.124,4.9,5.9,court[2]);circle(0,8.15*s,1.8,.13,.079,n=24)
   circle(0,12.43*s,6.75,.126,.096,n=32,a=-s*pi/2-pi/2,c=-s*pi/2+pi/2)
   b.box(0,s*14.68,1.85,.18,.18,3.64,steel);b.box(0,s*13.91,3.42,.18,1.52,.18,steel);b.box(0,s*13.04,3.5,1.86,.12,1.16,line);circle(0,s*12.54,.25,3.13,.07,red,12)
  b.flat(0,0,.123,15,.084,line);circle(0,0,1.8,.129,.09,n=24)
 b.at(-116,730);b.flat(0,0,.08,144,103,rubber);fence(72,51)
 for i in range(8):
  for j in range(3):b.at(-177.25+17.5*i,697+j*33);basket(0)
 for i in range(6):
  for j in range(2):b.at(-495+18*i+5*j,575+j*33,0,-.13);basket(1)
 for i in range(5):
  b.at(-285-i*21.5,574+i*2,0,-.1);b.flat(0,0,.07,21,36,court[0]);b.flat(0,0,.09,12,24,court[1])
  for s in [-1,1]:b.flat(s*6,0,.13,.1,24,line);b.flat(0,s*12,.13,12,.1,line);b.flat(0,s*6,.13,12,.1,line)
  b.box(0,0,.56,14,.057,1.04,ink);b.box(0,0,1.1,14,.075,.09,line)
 b.finish()
 for y in (572,669,790):row((-227,y),(-25,y),7.5,12,1)
 row((-24,578),(-37,789),8.2,12,1)
