from core import *
def load(name,data=False):
 im=bpy.data.images.load(assets+name,check_existing=True)
 if data:im.colorspace_settings.name='Non-Color'
 return im
def animate(sock,a,b):
 for val,f in [(a,-25),(b,S.frame_end+25)]:
  sock.default_value=val;sock.keyframe_insert('default_value',frame=f)
def linear(owner):
 if not owner.animation_data:return
 for layer in owner.animation_data.action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for pt in fc.keyframe_points:pt.interpolation='LINEAR'
def water_shader():
 wm=bpy.data.materials.get('微澜 · 东北偏东风')
 if wm:return wm
 m=mat('微澜 · 东北偏东风','184045',.063)
 p=m.node_tree.nodes.get('Principled BSDF');t=m.node_tree
 p.inputs['IOR'].default_value=1.333
 p.inputs['Specular IOR Level'].default_value=.5
 # Turbid shallow water. The pigment approximates subsurface return, the
 # reflection is computed by Cycles for the actual incoming ray and normal.
 g=node(t,'ShaderNodeNewGeometry',-1650,400)
 a=node(t,'ShaderNodeTexNoise',-1420,610);a.inputs['Scale'].default_value=.057
 t.links.new(g.outputs[0],a.inputs[0])
 c=node(t,'ShaderNodeValToRGB',-1000,630);c.color_ramp.elements[0].color=color('102c2b');c.color_ramp.elements[1].color=color('386059')
 t.links.new(a.outputs[0],c.inputs[0]);t.links.new(c.outputs[0],p.inputs[0])
 norm=None
 for i,(scale,speed,dist) in enumerate([((.62,1.35,.5),.30,.024),((3.7,6.2,1.),.98,.006),((21.,13.,1.),1.39,.00086)]):
  y=300-425*i
  flow=node(t,'ShaderNodeVectorMath',-1440,y);flow.operation='ADD';t.links.new(g.outputs[0],flow.inputs[0])
  animate(flow.inputs[1],(0,0,0),(10.2,-17.4,0) if i==0 else (4.1,-8.9,0))
  v=node(t,'ShaderNodeVectorMath',-1210,y);v.operation='MULTIPLY';v.inputs[1].default_value=scale;t.links.new(flow.outputs[0],v.inputs[0])
  n=node(t,'ShaderNodeTexNoise',-965,y);n.noise_dimensions='4D';n.inputs['Scale'].default_value=1.;n.inputs['Detail'].default_value=2.;n.inputs['Roughness'].default_value=.47
  t.links.new(v.outputs[0],n.inputs[0]);animate(n.inputs['W'],0,speed*S.frame_end/24)
  bump=node(t,'ShaderNodeBump',-720+i*208,y-60);bump.inputs['Strength'].default_value=.64;bump.inputs['Distance'].default_value=dist
  t.links.new(n.outputs[0],bump.inputs['Height'])
  if norm:t.links.new(norm,bump.inputs['Normal'])
  norm=bump.outputs[0]
 t.links.new(norm,p.inputs['Normal']);linear(t)
 return m
def rippled_lake(name,pts,z,m):
 p=np.array(pts,float)
 if np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1))<0:p=p[::-1]
 ctr=p.mean(0);n=len(p);nr=104
 ring=np.linspace(.01,1,nr)[:,None,None]
 xy=ctr+(p-ctr)[None,:,:]*ring
 verts=[(*ctr,z)]+[(x,y,z) for x,y in xy.reshape(-1,2)]
 faces=[(0,i+1,(i+1)%n+1) for i in range(n)]
 for j in range(nr-1):
  for k in range(n):
   u=1+n*j+k;v=1+n*j+(k+1)%n;faces.append((u,u+n,v+n,v))
 b=Batch(name+' · 风浪位移');b.geom(verts,faces,m);ob=b.finish()
 ob.data.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
 fall=ob.vertex_groups.new(name='岸边衰减');fall.add(list(range(1+(nr-5)*n)),1.,'REPLACE')
 for j in range(4):fall.add(list(range(1+n*(nr-5+j),1+n*(nr-4+j))),.8-j*.2,'REPLACE')
 for k in range(2):
  nm='水纹平移 %d'%k;ctrl=bpy.data.objects.get(nm)
  if not ctrl:
   ctrl=bpy.data.objects.new(nm,None);bpy.context.collection.objects.link(ctrl);ctrl.empty_display_size=.24
   ctrl.scale=(4.8,2.7,2) if not k else (1.15,1.9,3);ctrl.rotation_euler.z=(-.27 if k else .35)
   for f in [-24,S.frame_end+24]:
    ctrl.location=Vector((-.34,.19,0) if k else (-.4,.64,0))*(f/24);ctrl.keyframe_insert(data_path='location',frame=f)
   linear(ctrl)
   tex=bpy.data.textures.new(nm,type='CLOUDS');tex.noise_scale=1.;tex.noise_depth=1
  dis=ob.modifiers.new(nm,'DISPLACE');dis.texture=bpy.data.textures[nm];dis.texture_coords='OBJECT';dis.texture_coords_object=ctrl
  dis.direction='Z';dis.strength=.092 if not k else .031;dis.vertex_group=fall.name
 return ob
def material_detail():
 for m,name,L,factor,amt in [(grass,'leafy_grass',3.2,.62,.033),(grass2,'leafy_grass',3.7,.52,.019),(paving,'concrete_pavement_02',4.6,.65,.009),(sidewalk,'concrete_pavement_02',3.9,.3,.008),(asphalt,'aerial_asphalt_01',8.2,.56,.012),(brick,'brick_wall_001',2.9,.43,.009),(bark,'bark_brown_02',1.55,.75,.023)]:
  t=m.node_tree;p=t.nodes.get('Principled BSDF')
  geo=node(t,'ShaderNodeNewGeometry',-1580,-430);scale=node(t,'ShaderNodeVectorMath',-1330,-420);scale.operation='SCALE';scale.inputs['Scale'].default_value=1./L;t.links.new(geo.outputs[0],scale.inputs[0])
  for k,typ in enumerate(['Diffuse','Displacement']):
   fn=name+'_'+typ+'.jpg'
   if not os.path.exists(assets+fn):continue
   tex=node(t,'ShaderNodeTexImage',-1030,-448-k*355);tex.image=load(fn,bool(k));tex.projection='BOX';tex.projection_blend=.09
   t.links.new(scale.outputs[0],tex.inputs[0])
   if not k:
    mix=node(t,'ShaderNodeMixRGB',-267,504);mix.inputs[0].default_value=factor;t.links.new(p.inputs[0].links[0].from_socket,mix.inputs[1]);t.links.new(tex.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],p.inputs[0])
   else:
    b=node(t,'ShaderNodeBump',-306,-537);b.inputs['Distance'].default_value=amt;b.inputs['Strength'].default_value=.63;t.links.new(tex.outputs[0],b.inputs['Height']);t.links.new(b.outputs[0],p.inputs['Normal'])
 # Regional changes in leaf and turf tone soften long-range texture repetition.
 for m in [grass,grass2]:
  t=m.node_tree;p=t.nodes.get('Principled BSDF')
  g=node(t,'ShaderNodeNewGeometry',-1280,1110);n=node(t,'ShaderNodeTexNoise',-960,1070)
  n.inputs['Scale'].default_value=.035;n.inputs['Detail'].default_value=5
  t.links.new(g.outputs['Position'],n.inputs[0]);r=node(t,'ShaderNodeValToRGB',-675,1040)
  r.color_ramp.elements[0].position=.24;r.color_ramp.elements[0].color=(.415,.522,.363,1)
  r.color_ramp.elements[1].position=.73;r.color_ramp.elements[1].color=(1.35,1.17,1.1,1)
  t.links.new(n.outputs[0],r.inputs[0]);mix=node(t,'ShaderNodeMixRGB',-235,948);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.83
  t.links.new(p.inputs[0].links[0].from_socket,mix.inputs[1]);t.links.new(r.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],p.inputs[0])
  if m==grass:
   # The ground plane dissolves into the distant atmosphere outside campus.
   c=node(t,'ShaderNodeCameraData',115,-468);fade=node(t,'ShaderNodeMapRange',344,-466);fade.interpolation_type='SMOOTHERSTEP'
   fade.inputs['From Min'].default_value=1190;fade.inputs['From Max'].default_value=2160
   t.links.new(c.outputs['View Distance'],fade.inputs[0])
   air=node(t,'ShaderNodeBsdfTransparent',413,-96);mix=node(t,'ShaderNodeMixShader',720,128)
   t.links.new(fade.outputs[0],mix.inputs[0]);t.links.new(p.outputs[0],mix.inputs[1]);t.links.new(air.outputs[0],mix.inputs[2])
   out=t.nodes.get('Material Output');out.location=(1024,139);t.links.new(mix.outputs[0],out.inputs['Surface'])
 for m in [glass,glass2]+[ma for ma in bpy.data.materials if any(x in ma.name for x in ['外窗反射','深蓝曲面低辐射玻璃','中空幕墙','窗玻璃','幕墙玻璃','天窗玻璃','庭院窗'])]:
  t=m.node_tree;p=t.nodes.get('Principled BSDF')
  p.inputs['Roughness'].default_value=.108;p.inputs['Metallic'].default_value=.28;p.inputs['Coat Weight'].default_value=.47;p.inputs['Coat Roughness'].default_value=.091
  g=node(t,'ShaderNodeNewGeometry',-845,70);n=node(t,'ShaderNodeTexNoise',-605,50);n.inputs['Scale'].default_value=.54;n.inputs['Detail'].default_value=1.8;t.links.new(g.outputs[0],n.inputs[0])
  b=node(t,'ShaderNodeBump',-296,30);b.inputs['Distance'].default_value=.026;b.inputs['Strength'].default_value=.45;t.links.new(n.outputs[0],b.inputs['Height']);t.links.new(b.outputs[0],p.inputs['Normal']);t.links.new(b.outputs[0],p.inputs['Coat Normal'])
def lighting():
 S.world=w=bpy.data.worlds.new('长春 · 夏季西北偏西落日');w.use_nodes=True;t=w.node_tree
 bg=t.nodes.get('Background');bg.inputs[1].default_value=.52
 env=node(t,'ShaderNodeTexEnvironment',-510,330);env.image=load('sunset.hdr')
 tex=node(t,'ShaderNodeTexCoord',-1170,317)
 # Brightest HDR texel (4882,2274), bottom-up coordinates.
 az=D(-49.7);alt=pi*226.5/4096;hdraz=(.5-4882.5/8192)*2*pi
 vec=node(t,'ShaderNodeVectorRotate',-900,330);vec.rotation_type='Z_AXIS';vec.inputs['Angle'].default_value=hdraz-az
 t.links.new(tex.outputs['Generated'],vec.inputs[0]);t.links.new(vec.outputs[0],env.inputs['Vector'])
 # The photographed sun is diffuse. Add a soft solar core for direct
 # viewing and specular reflection. Keep energy for illumination on the Sun.
 dot=node(t,'ShaderNodeVectorMath',-646,-147);dot.operation='DOT_PRODUCT'
 dot.inputs[1].default_value=(cos(hdraz)*cos(alt),sin(hdraz)*cos(alt),sin(alt))
 t.links.new(vec.outputs[0],dot.inputs[0])
 edge=node(t,'ShaderNodeMapRange',-392,-135);edge.interpolation_type='SMOOTHERSTEP'
 edge.inputs['From Min'].default_value=cos(D(.39));edge.inputs['From Max'].default_value=cos(D(.21))
 t.links.new(dot.outputs['Value'],edge.inputs[0])
 ray=node(t,'ShaderNodeLightPath',-962,-617)
 orf=node(t,'ShaderNodeMath',-614,-439);orf.operation='MAXIMUM';t.links.new(ray.outputs['Is Camera Ray'],orf.inputs[0]);t.links.new(ray.outputs['Is Glossy Ray'],orf.inputs[1])
 mult=node(t,'ShaderNodeMath',-181,-341);mult.operation='MULTIPLY';t.links.new(edge.outputs[0],mult.inputs[0]);t.links.new(orf.outputs[0],mult.inputs[1])
 plus=node(t,'ShaderNodeMixRGB',12,312);plus.blend_type='ADD'
 plus.inputs[2].default_value=(158,98,41,1);t.links.new(env.outputs[0],plus.inputs[1]);t.links.new(mult.outputs[0],plus.inputs[0]);t.links.new(plus.outputs[0],bg.inputs[0])
 bg.location=(294,313);t.nodes.get('World Output').location=(563,308)
 animate(vec.inputs['Angle'],hdraz-az,hdraz-az+D(.42));linear(t)
 su=bpy.data.lights.new('穿云斜照 · 约十度',type='SUN');su.energy=4.9;su.angle=D(1.38);su.color=(1.,.656,.357)
 ob=bpy.data.objects.new('落日 · 与全景高光同步',su);bpy.context.collection.objects.link(ob);ob.rotation_euler=Vector((cos(az)*cos(alt),sin(az)*cos(alt),sin(alt))).to_track_quat('Z','Y').to_euler()
 initial=ob.rotation_euler.z
 for f,v in [(-25,initial),(S.frame_end+25,initial-D(.42))]:
  ob.rotation_euler.z=v;ob.keyframe_insert('rotation_euler',index=2,frame=f)
 linear(ob)
 S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.17
 S.view_layers[0].use_pass_mist=True;w.mist_settings.start=42;w.mist_settings.depth=2370;w.mist_settings.falloff='LINEAR'
 t=bpy.data.node_groups.new('长焦空气透视 · 高光柔化','CompositorNodeTree');S.compositing_node_group=t
 t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
 a=node(t,'CompositorNodeRLayers',-900,300);end=node(t,'NodeGroupOutput',500,150)
 mix=node(t,'ShaderNodeMix',-130,160);mix.data_type='RGBA'
 # Taper back to the original panorama where depth is infinite.
 fog=node(t,'ShaderNodeValToRGB',-580,0);r=fog.color_ramp
 r.elements[0].color=(0,0,0,1);r.elements[1].color=(.04,.04,.04,1)
 for x,y in [(.07,.031),(.23,.127),(.5,.325),(.79,.59),(.976,.71)]:r.elements.new(x).color=(y,y,y,1)
 t.links.new(a.outputs['Mist'],fog.inputs[0]);t.links.new(fog.outputs[0],mix.inputs[0]);t.links.new(a.outputs['Image'],mix.inputs[6]);mix.inputs[7].default_value=(.74,.81,.93,1)
 g=node(t,'CompositorNodeGlare',142,175);g.inputs['Type'].default_value='Bloom';g.inputs['Threshold'].default_value=1.83;g.inputs['Strength'].default_value=.122;g.inputs['Size'].default_value=.47
 t.links.new(mix.outputs[2],g.inputs[0]);t.links.new(g.outputs[0],end.inputs[0])
 S.render.compositor_device='CPU'
