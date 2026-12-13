"""Pinned flag edges. Sample an arc-length parameterised wave field into cyclic
morph targets. Stars, hems and woven surface live on the same UV grid."""
from core import *
def weave(name,col,china=False):
 m=mat(name,col,.44);t=m.node_tree;p=t.nodes.get('Principled BSDF')
 p.inputs['Sheen Weight'].default_value=.38;p.inputs['Sheen Roughness'].default_value=.64
 p.inputs['Subsurface Weight'].default_value=.028
 p.inputs['Subsurface Scale'].default_value=.001
 tex=node(t,'ShaderNodeTexCoord',-1900,340)
 def op(mode,u,v=None):
  n=node(t,'ShaderNodeMath',-1050,-200);n.operation=mode
  for i,l in enumerate([u,v]):
   if l is None:continue
   if isinstance(l,(float,int)):n.inputs[i].default_value=l
   else:t.links.new(l,n.inputs[i])
  return n.outputs[0]
 xy=node(t,'ShaderNodeSeparateXYZ',-1640,180);t.links.new(tex.outputs['UV'],xy.inputs[0])
 x=op('MULTIPLY',xy.outputs[0],30);y=op('MULTIPLY',xy.outputs[1],20)
 grain=op('MULTIPLY',op('SINE',op('MULTIPLY',x,403)),op('SINE',op('MULTIPLY',y,419)))
 n=node(t,'ShaderNodeTexNoise',-680,-260);n.inputs['Scale'].default_value=280;n.inputs['Detail'].default_value=2.1;t.links.new(tex.outputs['UV'],n.inputs['Vector'])
 emboss=node(t,'ShaderNodeBump',-240,-360);emboss.inputs['Strength'].default_value=.205;emboss.inputs['Distance'].default_value=.00069
 t.links.new(op('ADD',n.outputs[0],op('MULTIPLY',grain,.21)),emboss.inputs['Height']);t.links.new(emboss.outputs[0],p.inputs['Normal'])
 if china:
  stars=[]
  for cx,cy,r in [(5,15,3),(10,18,1),(12,16,1),(12,13,1),(10,11,1)]:
   u=op('SUBTRACT',x,cx);v=op('SUBTRACT',y,cy)
   dist=op('SQRT',op('ADD',op('MULTIPLY',u,u),op('MULTIPLY',v,v)))
   alpha=pi/2 if r==3 else atan2(15-cy,5-cx)
   phi=op('ADD',op('ARCTAN2',v,u),4*pi-alpha+pi/5)
   close=op('ABSOLUTE',op('SUBTRACT',op('MODULO',phi,2*pi/5),pi/5))
   stars.append(op('LESS_THAN',op('MULTIPLY',dist,op('SINE',op('ADD',close,pi/10))),r*sin(pi/10)))
  mask=stars[0]
  for a in stars[1:]:mask=op('MAXIMUM',mask,a)
  l=node(t,'ShaderNodeMixRGB',-270,390);l.inputs[1].default_value=color(col);l.inputs[2].default_value=color('ffdd25');t.links.new(mask,l.inputs[0]);t.links.new(l.outputs[0],p.inputs[0])
 # A double seam around the free hems with an opaque sleeve at the hoist.
 edge=op('MINIMUM',op('SUBTRACT',30,x),op('MINIMUM',y,op('SUBTRACT',20,y)))
 hem=op('LESS_THAN',edge,.16);sleeve=op('LESS_THAN',x,.36)
 stitch=op('LESS_THAN',op('ABSOLUTE',op('SUBTRACT',edge,.106)),.009)
 string=op('MULTIPLY',stitch,op('GREATER_THAN',op('SINE',op('MULTIPLY',op('ADD',x,y),131)),0.))
 height=op('ADD',op('MULTIPLY',op('MAXIMUM',hem,sleeve),.63),string)
 seam=node(t,'ShaderNodeBump',-150,0);seam.inputs['Distance'].default_value=.002
 t.links.new(height,seam.inputs['Height']);t.links.new(emboss.outputs[0],seam.inputs['Normal']);t.links.new(seam.outputs[0],p.inputs['Normal'])
 back=node(t,'ShaderNodeBsdfTranslucent',90,180);mix=node(t,'ShaderNodeMixShader',320,136)
 back.inputs[0].default_value=color(col)
 if china:t.links.new(l.outputs[0],back.inputs[0])
 t.links.new(op('MULTIPLY',op('SUBTRACT',1,op('MAXIMUM',hem,sleeve)),.143),mix.inputs[0])
 t.links.new(p.outputs[0],mix.inputs[1]);t.links.new(back.outputs[0],mix.inputs[2])
 out=t.nodes.get('Material Output');t.links.new(mix.outputs[0],out.inputs['Surface'])
 # Lay out the editable five-star mask in columns by graph depth.
 depth={}
 def visit(n,lvl):
  if depth.get(n,-1)>=lvl:return
  depth[n]=lvl
  for socket in n.inputs:
   for link in socket.links:visit(link.from_node,lvl+1)
 visit(out,0);rows={}
 for nd,dp in depth.items():
  nd.location=(750-345*dp,100-305*rows.get(dp,0));rows[dp]=rows.get(dp,0)+1
 return m

def pennants(b):
 redcloth=weave('五星红旗 · 经纬织物','cf0c14',True);bluecloth=weave('方阵旗 · 绸缎','134f9a')
 for i in [-1,0,1]:
  x=i*5;y=136;z=21-abs(i)*2.75
  b.tube((x,y,.3),(x,y,z),.107,silver,18,.056);b.ball(x,y,z,.119,.119,.119,yellow,14,7)
  W=3.8 if i==0 else 3.18;H=W*2/3
  nx,ny=96,64
  u,v=np.meshgrid(np.linspace(0,1,nx+1),np.linspace(0,1,ny+1));T=np.pi*2
  def shape(phase):
   time=T*(phase+i*.23)
   phi=8.4*u-3*time+1.08*v+.37*np.sin(3.1*v-time)+.32*np.sin(2.5*u+time)
   fold=.40*np.sin(phi)+.20*np.sin(1.79*8.4*u-5*time+v*3.7+.47*np.sin(phi))+.09*np.sin(27*u+6*v-8*time)
   tilt=.23+.118*np.sin(time+.33*i)+fold*(.62+.38*u)*(.92+.21*np.sin(2*time))
   du=W/nx
   X=du*np.cumsum(np.cos(tilt),axis=1);X=X-X[:,0:1]
   Y=du*np.cumsum(np.sin(tilt),axis=1);Y=Y-Y[:,0:1]
   Z=z-.21-H*(1-v)-.45*u**1.64+.143*u*np.sin(phi-.3)+.073*u*np.sin(16*u-5*time+2*v)+.10*u*np.cos(time)
   return np.stack((x+.062+X,y+Y,Z),-1).reshape(-1,3).astype('f')
  faces=[]
  for j in range(ny):
   for k in range(nx):
    s=j*(nx+1)+k;faces.append((s,s+1,s+nx+2,s+nx+1))
  me=bpy.data.meshes.new('布面 · 弧长采样');me.from_pydata(shape(0).tolist(),[],faces);me.materials.append(redcloth if not i else bluecloth)
  uv=me.uv_layers.new();coords=np.stack((u,v),-1).reshape(-1,2)
  uv.data.foreach_set('uv',coords[np.array(faces).ravel()].astype('f').reshape(-1))
  me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool));me.update()
  ob=bpy.data.objects.new('五星红旗 · 固定旗边' if not i else '蓝旗 · 风动',me);bpy.context.collection.objects.link(ob)
  ob.shape_key_add(name='Basis')
  count=48;period=120
  for k in range(count):
   sk=ob.shape_key_add(name='风相位 %02d'%k);sk.data.foreach_set('co',shape(k/count).reshape(-1))
   for j in range(count+1):
    if abs((k-j+count//2)%count-count//2)<=1 or j in [0,count]:
     sk.value=1.0 if j%count==k else 0.;sk.keyframe_insert('value',frame=1+j*period/count)
  ac=ob.data.shape_keys.animation_data.action
  for layer in ac.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for f in bag.fcurves:
      for pt in f.keyframe_points:pt.interpolation='LINEAR'
      f.modifiers.new('CYCLES')
  sub=ob.modifiers.new('织物平滑','SUBSURF');sub.levels=1;sub.render_levels=1
  thick=ob.modifiers.new('双层卷边','SOLIDIFY');thick.thickness=.00145;thick.offset=0
  for h in (z-.21,z-.21-H):
   b.tube((x,y,h-.058),(x,y,h+.058),.085,silver,14)
