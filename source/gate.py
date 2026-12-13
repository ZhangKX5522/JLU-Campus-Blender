from core import *
from trees import *
def lamp(b,x,y):
 b.tube((x,y,.1),(x,y,8.4),.101,plinth,10,.064);b.tube((x,y,0),(x,y,.92),.196,steel,10,.149)
 for z,r in [(1,.156),(7.4,.16),(8.5,.26)]:
  b.tube((x,y,z-.13),(x,y,z+.13),r,trim,10)
 for i in range(6):
  a=i*pi/3;u=x+cos(a)*.804;v=y+sin(a)*.804
  b.tube((x,y,7.63),(u,v,8.22),.047,steel);b.tube((u,v,8.22),(u,v,8.5),.062,trim);b.ball(u,v,8.6,.17,.17,.18,warm)
 b.ball(x,y,8.96,.27,.27,.35,warm)
def boulder(b):
 granite=mat('泰山石 • 校名','4b4b4b',.64,0,'ddd7c8',3,.082)
 t=granite.node_tree;bs=t.nodes.get('Principled BSDF')
 tex=node(t,'ShaderNodeTexImage',-770,620);tex.image=bpy.data.images.load(assets+'insc.jpg');tex.extension='CLIP'
 uv=node(t,'ShaderNodeUVMap',-1050,620);t.links.new(uv.outputs[0],tex.inputs['Vector'])
 mix=node(t,'ShaderNodeMixRGB',-210,500);mix.inputs[1].default_value=color('990c06');mask=node(t,'ShaderNodeMixRGB',-448,650);mask.inputs[1].default_value=(1,1,1,1)
 t.links.new(tex.outputs[1],mask.inputs[0]);t.links.new(tex.outputs[0],mask.inputs[2]);t.links.new(mask.outputs[0],mix.inputs[0]);t.links.new(bs.inputs[0].links[0].from_socket,mix.inputs[2]);t.links.new(mix.outputs[0],bs.inputs[0])
 v=[(-5.38,.02),(-5.46,.79),(-5.04,1.49),(-4.95,1.79),(-4.13,2.32),(-3.1,2.4),(-2.72,2.57),(-1.55,2.54),(-.6,2.68),(.15,2.51),(1.82,2.45),(2.88,2.58),(4,2.33),(4.91,1.87),(5.32,1.09),(5.31,.69),(5.72,.02)]
 st=Batch('吉大校名石 · 校方题字')
 for i,j in enumerate(v):
  k=v[(i+1)%len(v)]
  for y,Y,f,F in [(-1.11,-.49,.944,1),(-.49,.44,1,1.03),(.44,1.11,1.03,.8)]:
   st.face([(x*q,32+t,(z-1.23)*q+1.23) for (x,z),t,q in [(j,y,f),(k,y,f),(k,Y,F),(j,Y,F)]],granite)
 st.face([(x*.944,30.89,(z-1.23)*.944+1.23) for x,z in v[::-1]],granite)
 st.face([(x*.8,33.11,(z-1.23)*.8+1.23) for x,z in v],granite)
 ob=st.finish();ob.scale=(.72,1,1.1);me=ob.data;uv=me.uv_layers.new()
 for poly in me.polygons:
  for li in poly.loop_indices:
   x,y,z=me.vertices[me.loops[li].vertex_index].co
   uv.data[li].uv=((x/6.12+.5,(z-1.395)/1.14+.5) if poly.index==len(me.polygons)-2 else (.1,.97))
 mod=ob.modifiers.new('边缘风化','BEVEL');mod.width=.059;mod.segments=3
 cu=bpy.data.curves.new('英文字标','FONT');cu.body='JILIN  UNIVERSITY';cu.align_x='CENTER';cu.align_y='CENTER';cu.size=.266;cu.extrude=.009;cu.space_character=1.10;cu.font=bpy.data.fonts.load(font_file(False))
 label=bpy.data.objects.new('JILIN UNIVERSITY',cu);label.location=(0,30.868,.714);label.rotation_euler.x=pi/2;cu.materials.append(red);bpy.context.collection.objects.link(label)
 for i in range(260):
  a=U(0,pi*2);r=U(.07,.34);b.ball(4.04*cos(a),32+1.68*sin(a),.12,r,r,.19,leaves[0],6,3,.27)
from fabric import pennants
def build():
 b=Batch('西北门 · 硅谷大街')
 b.flat(0,78,.036,46,210,asphalt)
 b.flat(0,2.9,.04,371,9.8,asphalt);b.flat(0,104,.041,338,10,asphalt)
 for x in [-22.5,-8.5,8.5,22.5]:
  b.box(x,0,2.42,5.5,5.66,4.82,brick);b.box(x,0,.31,5.82,5.96,.62,trim)
  for z,w,h,m in [(3.62,5.7,.16,trim),(4.25,5.72,.48,trim),(4.66,5.97,.25,plinth),(4.89,6.32,.22,trim),(5.03,6.62,.12,ink)]:
   b.box(x,0,z,w,w+.16,h,m)
  b.hip(x,0,5.075,6.7,6.89,1.67,roof)
  for s in (-1,1):
   for sy in (-1,1):
    b.tube((x+s*3.34,sy*3.4,5.08),(x,.08*sy,6.75),.069,roof)
    b.box(x+s*2.57,sy*2.84,2.34,.25,.08,3.51,trim)
   b.box(x,s*2.86,2.37,3.35,.14,1.98,trim)
   for k in range(-2,3):b.box(x+k*.63,s*2.951,2.37,.57,.076,1.74,glass)
   b.box(x,s*3,2.77,3.21,.06,.065,silver);b.box(x,s*3,1.46,3.44,.33,.16,trim)
   b.box(x+s*2.76,.1,2, .08,3.67,2.46,glass2)
   for j in range(-3,4):b.box(x+s*2.85,j*.62+.1,2,.1,.057,2.52,trim)
   for z in (1.23,3.21):b.box(x+s*2.81,0,z,.22,4,.18,trim)
  for j in range(1,26):
   z=.65+j*.119
   for sy in (-1,1):b.box(x,sy*2.833,z,5.51,.01,.011,plinth)
 for s in (-1,1):
  for x in (5,11.9,18.45):
   b.box(s*x,0,.72,.42,.64,1.41,steel);b.box(s*x,-.33,.77,.31,.024,.93,yellow)
   for i in range(8):b.box(s*(x-.115),0,.97+i*.42,.115,.115,.42,line if i%2 else red)
  b.box(s*104,0,.25,157, .39,.5,stone)
  for k in range(315):b.box(s*(25.5+.49*k),0,1.46,.056,.056,2,ink)
  for z in (.6,2.15):b.box(s*102,0,z,154,.075,.076,steel)
  b.flat(s*26,56,.084,4,94,sidewalk);b.flat(s*22.58,62,.09,.19,77,line)
  for j in range(12):
   b.flat(s*18.45,28+6*j,.094,.127,3,yellow)
  for j in range(9):
   b.flat(s*18.4,21+j*.55,.098,8.15,.28,line)
   b.flat(s*(26.5+.55*j),2.8,.088,.28,9,line)
  for j in range(5):lamp(b,s*25,12+20*j)
  for j in range(10):tree(s*29,15+j*8.74,U(6.2,8.8),k=C([0,1,2]),lod=2)
  row((s*35,97),(s*135,97),8,8,1);row((s*33,-6),(s*172,-6),7,12,1)
  for j in range(9):b.flat(s*(36+6*j),3,.09,3,.13,yellow)
  for v in (-1,1):
   xx=s*18.3+v*1.96;yy=84
   b.flat(xx,yy,.11,.28,5,line);b.face([(xx-.96,yy+1.8*s,.11),(xx+.96,yy+1.8*s,.11),(xx,yy+4*s,.11)],line)
 b.box(0,61,.077,28,76,.15,paving);b.box(0,64,.18,27.55,69.55,.12,grass2)
 for s in [-1,1]:
  for j in range(95):
   y=36+j*.64;x=s*(10.8+1.1*sin(j*.167))
   for k in [0,1]:
    b.ball(x-2.1*k*s,y,.51,.871,.58,.448,leaves[2 if k else 1],9,5,.17)
  for j in range(10):tree(s*3.4,39+j*5.8,U(4.3,6.15),k=1,lod=1)
 for x in range(-20,21):
  for j in range(3):b.ball(.56*x,33.8+j*.65-.025*x*x*.27,.41,.62,.51,.32,leaves[1 if j==0 else 2],10,6,.18)
 boulder(b)
 b.flat(0,162,.062,144,106,paving)
 for j in range(-14,15):b.flat(j*4.86,152,.083,.033,85,dk)
 for j in range(16):b.flat(0,111.8+j*4.8,.085,144,.035,dk)
 for s in (-1,1):
  row((s*73,113),(s*136,113),9,10,1)
  row((s*61,157),(s*61,184),8,8,1)
  for x in [20,33]:
   for y in (116,143,167):lamp(b,s*x,y)
 for i in range(3):b.box(0,136,.17+i*.18,17-i*.5,6-i*.51,.19,plinth)
 for y in (121,146):
  b.box(0,y,.14,27,10,.25,grass2)
  for i in range(78):b.ball(12*sin(i*.081),y+3.8*cos(i*.081),.6,.75,.69,.57,leaves[2 if i%10<7 else 1],8,4,.14)
 pennants(b);b.finish()
