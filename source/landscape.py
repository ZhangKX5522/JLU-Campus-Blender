from core import *
from trees import row,tree
import east
def summer_wind():
 # Variation lives on shared meshes. Trunk roots remain immobile. Only foreground trees deform.
 seen=set()
 for ob in list(S.objects):
  if not ob.name.startswith('树 · '):continue
  mesh=ob.data
  if mesh.name in seen or ('/ 2' not in mesh.name and '05 / 1' not in mesh.name):continue
  seen.add(mesh.name)
  v=np.empty(3*len(mesh.vertices),dtype='f');mesh.vertices.foreach_get('co',v);v=v.reshape((-1,3))
  x,y,z=v.T;w=(np.maximum(z,0.)*.1)**1.7
  ob.shape_key_add(name='Basis')
  seed=len(seen)*1.3
  for k in range(2):
   sk=ob.shape_key_add(name=['风过树梢','枝叶回弹'][k])
   sk.slider_min=-1
   a=(np.sin(1.3*x+.93*y+z*.71+seed)*.03+.183) if not k else np.sin(1.96*x+.74*y+z*.33+seed)*.064
   delta=np.stack([-a*w,.6*a*w,.036*np.cos(x+z*.56+k)*w],1)
   sk.data.foreach_set('co',(v+delta).astype('f').reshape(-1))
   for f in range(-5,S.frame_end+14,7 if k else 13):
    sk.value=.59*sin(f*(.112 if k else .052)+seed)+.27*sin(f*.026+seed)+.10*cos(f*.15+1.54)
    sk.keyframe_insert('value',frame=f)
def east_garden():
 b=Batch('老行政楼前 · 林下花坛与连通花径').at(-701,904,0,D(171.2))
 path=mat('学院步道 · 细粒花岗岩','b8ac9b',.62,0,'e0d9cb',2.4,.006)
 flower=mat('花序 · 夏红','bc2432',.54,0,'fa674a',12,.004)
 b.flat(88,0,.031,163,49,grass2)
 b.flat(93,0,.05,145,4.57,path)
 for sign in (-1,1):
  b.path([(9,0),(9,16*sign),(14,19*sign),(51,19*sign),(51,17*sign),(121,17*sign),(121,20*sign),(153,20*sign),(153,0)],.053,2.74,path)
  b.line((84,0),(84,24*sign),.062,3.23,path)
  b.line((131,0),(152,19*sign),.063,2.15,path)
  for u,v,w,d in [(62,6,19,3.8),(71,9,4,9),(100,6,14,3.5),(114,6,10,4)]:
   b.box(u,v*sign,.133,w+.46,d+.46,.181,plinth)
   b.box(u,v*sign,.252,w,d,.32,leaves[0])
   for j in range(round(4*w*d)):
    x=u+U(-w/2,w/2);y=v*sign+U(-d/2,d/2)
    b.ball(x,y,.5,.35,.31,U(.25,.48),flower if u<80 else leaves[1],5,3,.24)
  for i in range(14):
   u=10+10.65*i;xx,yy,_=b.tr(u,sign*22.8);tree(xx,yy,U(7,11),lod=0)
  for i in range(4):east.lamp(b,14+i*44,sign*18)
 for j in range(23):
  b.flat(13.6+j*6.5,0,.077,1.19,1.19,sidewalk,pi/4);b.flat(13.6+j*6.5,0,.078,.85,.85,stone,pi/4)
 b.finish()
def boundary():
 # Street trees screen the edges of the model without adding off-campus towers.
 for p,q in [((301,1),(277,490)),((273,500),(243,964)),((-395,22),(-417,467)),((-121,1264),(-500,1276)),((-504,1279),(-890,1282)),((-901,1282),(-1081,1291)),((-1085,1292),(-1247,1409))]:
  row(p,q,9.5,12.7)
 b=east.batch('前进大街 · 林带与校界')
 for s,r in ((1,282),(-1,211)):
  for i in range(45,r,8):
   east.plant(361+U(-1,1),s*i,U(9,14),1,k=2 if i%3 else 0)
  b.box(364,s*(r+45)/2,.348,.52,r-45,.694,plinth)
  for j in range(45,r,5):
   b.box(364,s*j,1.23,.69,.69,2.55,stone);b.box(364,s*j,2.58,.76,.76,.11,trim)
   for k in range(1,20):b.box(364,s*(j+.25*k),1.44,.046,.046,1.74,steel)
  for z in [1.07,2.02,2.19]:b.box(364,s*(r+45)/2,z,.07,r-45,.065,steel)
 b.finish()
def grass_tufts():
 rng=random.Random(793)
 past=[mat('夏草 · '+x,x,.81) for x in ('45652d','6d7d36','84923f','95a849')]
 b=Batch('草叶 · 低空掠过段')
 for s in [1,-1]:
  for u,v,w,d,z,n in [(s*7.2,66,7.2,62,.251,3100),(s*43,46,24,66,-.045,2400)]:
   for i in range(n):
    x=u+rng.uniform(-w/2,w/2);y=v+rng.uniform(-d/2,d/2)
    for j in range(4):
     a=rng.uniform(0,2*pi);t=rng.uniform(.046,.16);p=x+.03*cos(a);q=y+.03*sin(a)
     b.face([(p,q,z),(p+.018*cos(a),q+.018*sin(a),z),(p+.65*t*sin(a),q-.65*t*cos(a),z+t)],rng.choice(past))
 b.finish()
def build():
 boundary();east_garden();grass_tufts()
