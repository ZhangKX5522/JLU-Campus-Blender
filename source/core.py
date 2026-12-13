import bpy,os,sys,math,random,time
from math import sin,cos,sqrt,pi,radians,atan2,hypot
from mathutils import Vector,Matrix,Quaternion
import numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
assets=R+'/assets/'
S=bpy.context.scene
U=random.uniform
C=random.choice
D=radians
def color(x):
 if isinstance(x,str):return tuple((int(x[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1.,)
 return tuple(x[:3])+(1.,)
def node(t,name,x=0,y=0):
 n=t.nodes.new(name);n.location=(x,y);return n
def mat(name,col,rough=.65,metal=0,noise=None,scale=.4,bump=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=color(col);t=m.node_tree
 p=t.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=color(col);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if noise:
  q=node(t,'ShaderNodeTexNoise',-660,50);q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=5.;q.inputs['Roughness'].default_value=.73
  geo=node(t,'ShaderNodeNewGeometry',-890,80);t.links.new(geo.outputs[0],q.inputs[0])
  v=node(t,'ShaderNodeValToRGB',-405,200);v.color_ramp.elements[0].position=.26;v.color_ramp.elements[0].color=color(col);v.color_ramp.elements[1].position=.74;v.color_ramp.elements[1].color=color(noise);t.links.new(q.outputs[0],v.inputs[0]);t.links.new(v.outputs[0],p.inputs[0])
  if bump:
   b=node(t,'ShaderNodeBump',-270,-130);b.inputs['Strength'].default_value=.38;b.inputs['Distance'].default_value=bump;t.links.new(q.outputs[0],b.inputs['Height']);t.links.new(b.outputs[0],p.inputs['Normal'])
 return m
class Batch:
 def __init__(self,name):
  self.name=name;self.v=[];self.f=[];self.m=[];self.mats={};self.at()
 def at(self,x=0,y=0,z=0,a=0):
  self.origin=(x,y,z);self.c=cos(a);self.s=sin(a);return self
 def tr(self,x,y,z=0):
  X,Y,Z=self.origin;return (X+self.c*x-self.s*y,Y+self.s*x+self.c*y,Z+z)
 def geom(self,v,f,m):
  k=len(self.v);self.v.extend(self.tr(*p) for p in v);self.f.extend(tuple(k+i for i in l) for l in f);self.m.extend([self.mats.setdefault(m,len(self.mats))]*len(f))
 def face(self,pts,m):
  k=len(self.v);self.v.extend(self.tr(*p) for p in pts);self.f.append(tuple(range(k,len(self.v))));self.m.append(self.mats.setdefault(m,len(self.mats)))
 def box(self,x,y,z,w,d,h,m,a=0):
  w/=2;d/=2;h/=2;c,s=cos(a),sin(a)
  self.geom([(x+u*c-v*s,y+u*s+v*c,k) for k in (z-h,z+h) for u,v in ((-w,-d),(w,-d),(w,d),(-w,d))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
 def flat(self,x,y,z,w,d,m,a=0):
  c,s=cos(a)*.5,sin(a)*.5;self.face([(x+u*c-v*s,y+u*s+v*c,z) for u,v in ((-w,-d),(w,-d),(w,d),(-w,d))],m)
 def line(self,p,q,z,w,m):
  x,y=p;u,v=q;self.flat((x+u)/2,(y+v)/2,z,hypot(u-x,v-y)+w*.1,w,m,atan2(v-y,u-x))
 def path(self,pts,z,w,m):
  for p,q in zip(pts,pts[1:]):self.line(p,q,z,w,m)
 def tube(self,p,q,r,m,n=7,end=None):
  p,q=Vector(p),Vector(q);a=(q-p).normalized();u=a.orthogonal().normalized();v=a.cross(u);k=(r if end is None else end)
  ring=[cos(i*2*pi/n)*u+sin(i*2*pi/n)*v for i in range(n)]
  self.geom([l+b*t for l,t in ((p,r),(q,k)) for b in ring],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n,n*2))],m)
 def ball(self,x,y,z,w,d,h,m,n=9,j=5,noise=0):
  v=[]
  for i in range(j+1):
   a=pi*(i/j-.5)
   for k in range(n):
    b=pi*2*(k+.3*(i%2))/n;r=1+U(-noise,noise) if noise else 1
    v.append((x+w*cos(a)*cos(b)*r,y+d*cos(a)*sin(b)*r,z+h*sin(a)*r))
  self.geom(v,[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(j) for k in range(n)],m)
 def hip(self,x,y,z,w,d,h,m):
  a=max(.01,(w-d)*.5);b=max(.01,(d-w)*.5)
  self.geom([(x+u,y+v,t) for t,a,b in ((z,w/2,d/2),(z+h,a,b)) for u,v in ((-a,-b),(a,-b),(a,b),(-a,b))],[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]+[(4,5,6,7)],m)
 def finish(self,link=True):
  mesh=bpy.data.meshes.new(self.name);mesh.from_pydata(self.v,[],self.f)
  for m in self.mats:mesh.materials.append(m)
  mesh.polygons.foreach_set('material_index',np.asarray(self.m,dtype=np.int32));mesh.update();ob=bpy.data.objects.new(self.name,mesh)
  if link:bpy.context.collection.objects.link(ob)
  self.v=[];self.f=[];self.m=[];self.mats={}
  return ob
def apply_materials():
 global grass,grass2,soil,bark,asphalt,paving,sidewalk,plinth,line,yellow,steel,silver,ink,roof,brick,trim,glass,glass2,stone,warm,red,wall,dk,blue,leaves
 grass=mat('草甸 • 羊茅','385329',noise='a7b457',scale=.19,bump=.11)
 grass2=mat('修剪的草地','425b2e',noise='8baf50',scale=.31,bump=.06)
 soil=mat('覆盖木屑','5e4630');bark=mat('白蜡树皮','4a3727',noise='947568',scale=2)
 asphalt=mat('柏油细骨料','45484a',.91,noise='64615e',scale=2,bump=.035);paving=mat('火烧花岗岩','979388',noise='c6c0b6',scale=1.82,bump=.015)
 sidewalk=mat('红陶步道','ab7966',noise='895149',scale=2);plinth=mat('灰石压顶','b9b8ae')
 line=mat('道路标线','eee9d7');yellow=mat('交通黄','f7c750');steel=mat('铸铁','36414a',.32,.43);silver=mat('拉丝铝','adb6b9',.29,.6);ink=mat('玄青','233039')
 roof=mat('蓝瓦','18334b',.4,.12,'3e6382',2);brick=mat('烧结红砖','813a31',.78,0,'b06452',3)
 trim=mat('米黄石灰岩','d7c6a4',.72,0,'faeccb',.84);glass=mat('湖蓝反射玻璃','254454',.17,.48);glass2=mat('钢化玻璃','506776',.15,.54)
 stone=mat('灰白花岗岩','a19c91',.78,0,'fff3dd',3,.11)
 warm=mat('乳白玻璃','ffefcd',.28);red=mat('中国红','b61f19');wall=mat('白灰','c7c4b9');dk=mat('防水卷材','706f69');blue=mat('靛蓝','174898')
 leaves=[mat('绿篱 • %s'%i,x,noise=y,scale=3,bump=.1) for i,(x,y) in enumerate([('26441e','688637'),('517024','b4b738'),('5c1c2a','9e4148'),('2f4b23','99b541'),('d4782e','ffc84e')])]
apply_materials()
def font_file(chinese=True):
 win=os.environ.get('WINDIR',r'C:\Windows')+'/Fonts/'
 choices=[win+'simsun.ttc',win+'msyh.ttc','/System/Library/Fonts/Supplemental/Songti.ttc','/System/Library/Fonts/STHeiti Medium.ttc','/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc'] if chinese else [win+'times.ttf','/System/Library/Fonts/Supplemental/Times New Roman.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf']
 return next(p for p in choices if os.path.exists(p))
def cjk(text,point,a,size,m,width=1.0):
 cu=bpy.data.curves.new(text,'FONT');cu.body=text;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.027;cu.bevel_depth=.008;cu.bevel_resolution=1;cu.resolution_u=4;cu.font=bpy.data.fonts.load(font_file(),check_existing=True)
 ob=bpy.data.objects.new(text,cu);ob.location=point;ob.rotation_euler=(pi/2,0,a);ob.scale.x=width;cu.materials.append(m);bpy.context.collection.objects.link(ob);return ob
