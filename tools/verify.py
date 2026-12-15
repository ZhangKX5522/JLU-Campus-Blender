"""Validate a complete checkout in Blender without writing or rendering frames."""
import bpy, json
from pathlib import Path
import numpy as np
s=bpy.context.scene
root=Path(bpy.data.filepath).parent
assert not bpy.data.libraries and not bpy.data.fonts and not bpy.data.cache_files
assert not any(o.type=='FONT' for o in s.objects)
assert len(s.objects)>6000 and s.frame_end==3744 and len([o for o in s.objects if o.type=='CAMERA'])==1
assert s.render.use_motion_blur and s.render.use_compositing and s.compositing_node_group
assert s.render.engine=='CYCLES' and s.render.resolution_x==3840 and s.render.resolution_y==1744
assert bpy.data.images['sunset.hdr'].size[:]==(8192,4096)
report=json.loads((root/'docs/validation.json').read_text(encoding='utf8'))
assert len(s.objects)==report['objects'] and len(bpy.data.meshes)==report['meshes']
images=[]
for im in bpy.data.images:
 if im.source!='FILE':continue
 assert not im.packed_file and im.filepath.startswith('//assets/'),im.name
 path=Path(bpy.path.abspath(im.filepath))
 assert path.is_file() and path.parent==root/'assets',path
 assert all(im.size),im.name
 images.append(path.name)
assert sorted(images)==sorted(report['external_images'])
for mesh in bpy.data.meshes:
 a=np.empty(len(mesh.vertices)*3,dtype='f');mesh.vertices.foreach_get('co',a)
 assert np.isfinite(a).all()
 assert all(mesh.materials) and len(mesh.materials),mesh.name
for tree in [mat.node_tree for mat in bpy.data.materials if mat.node_tree]+[s.world.node_tree,s.compositing_node_group]:
 assert all(l.is_valid for l in tree.links),tree.name
 assert all(n.type!='TEX_IMAGE' or n.image for n in tree.nodes)
assert len(s.timeline_markers)>=20
path=np.genfromtxt(root/'docs/camera.csv',delimiter=',',skip_header=1)
assert path.shape==(3744,9) and np.isfinite(path).all()
tip=[];water=[]
for f in [1,18,121,243,602,833,921,1041,1419,1939,2157,2323,2855,3443,3721,3744]:
 s.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
 assert np.linalg.norm(path[f-1,2:5]-np.array(s.camera.location))<.002
 assert abs(s.camera.data.lens-path[f-1,7])<.0001
 ob=bpy.data.objects['五星红旗 · 固定旗边']
 assert abs(sum(sk.value for sk in list(ob.data.shape_keys.key_blocks)[1:])-1.)<.0001
 tip.append(ob.evaluated_get(g).data.vertices[95].co.z)
 water.append(bpy.data.objects['清湖南岸 · 风浪位移'].evaluated_get(g).data.vertices[711].co.z)
assert np.ptp(water)>.01 and np.ptp(tip)>.12 and abs(tip[0]-tip[2])<.0001
bpy.ops.file.report_missing_files()
print('PASS / moved project / linked images, geometry, one camera, timing, flag and waves / no rendering',flush=True)
if report.get('revision') in ('1.8','2.0','2.2','2.3','2.4','2.5','2.6','2.7'):
 assert s['jlu_revision']==report['revision'] and s['jlu_base_commit']==report['base_commit']
 assert len(images)==25 and 'dingxin_banner.png' in images
 for kind in ['granite_tile_03','white_plaster_02','weathered_brown_planks','concrete_wall_004']:
  assert bpy.data.node_groups['1.8 · '+kind].users>0
  for channel in ['diff','nor_gl','rough']:
   assert f'{kind}_{channel}_1k.jpg' in images
 # Slope strips can inherit unused material slots when splitting a mesh.
 halls=[]
 for o in s.objects:
  if o.type!='MESH':continue
  slot=o.data.materials.find('公寓 · 铜字')
  if slot>=0 and any(f.material_index==slot for f in o.data.polygons):halls.append(o)
 names={g+'苑'+n+'公寓' for g,num in [('北',4),('南',9),('文',9)] for n in '一二三四五六七八九'[:num]}
 count=22 if report['revision'] in ('2.6','2.7') else 41
 assert len(halls)==count and {o.name.split(' · ')[0] for o in halls}==names,[o.name for o in halls]
 for p in ['南清湖 · 清湖题石','晏湖 · 晏湖题石','鼎新 · 油松层枝','鼎新 · 细叶乔木',
           '敬信楼 · 北侧教育中心','王湘浩楼 · 东侧报告厅','校园 · 屋面泛水','唐敖庆楼 | 窗间']:
  assert any(o.type=='MESH' and o.name.startswith(p) and len(o.data.polygons)>0 for o in s.objects),p
 print(f'PASS / 22 residences, {count} entrances, lake stones, gardens and four photo materials',flush=True)
 assert report['canopy_envelope_margin_m']>=1.2 and report['static_hits_under_44cm']==0
 assert 'tools/scene17.py' in report['game_source_sha256']
 import hashlib
 assert hashlib.sha256((root/'assets/trees17.raw').read_bytes()).hexdigest()==report['tree_layout_sha256']
 assert len([o for o in s.objects if o.name.startswith('树 · ')])==report['trees']
 shots=json.loads((root/'docs/sightlines.json').read_text(encoding='utf8'))
 assert len(shots)==24
 aliases={'国旗':'五星红旗','鼎新楼':'鼎新','操场':'中心体育场','校名石':'吉大校名石',
          '东门':'前进大街','东门回望':'前进大街','东门题名石':'前进大街','清湖':'清湖南岸'}
 for shot in shots:
  target=aliases.get(shot['title'],shot['title'])
  assert any(k.startswith(target) and n>0 for k,n in shot['first_mesh'].items()),shot
  assert all(0<x<1 for x in shot['sensor_uv']),shot
 # Read the saved animation channels independently of the authoring scripts.
 def curves(owner):
  ad=owner.animation_data
  return ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
 for owner,key,col in [(s.camera,'location',2),(s.camera.data,'lens',7)]:
  for curve in curves(owner):
   if curve.data_path!=key:continue
   xy=np.array([p.co[:] for p in curve.keyframe_points])[1:-2]
   assert len(xy)==3744 and np.max(abs(xy[:,0]-path[:,0]))<.001
   assert np.max(abs(xy[:,1]-path[:,col+curve.array_index]))<.001
 for name in ['明志路 · 球场石阶','校园路网 · 人行道与下沉式过街口',
              '清湖桥 · 北池跌水','鼎新 · 南北横幅印字','鼎新门廊 · 双弧车行坡面',
              '法学楼 · 东门西馆和南门踏步']:
  assert len(s.objects[name].data.polygons)>0,name
 def heights(ob):
  return np.unique([round((ob.matrix_world@v.co).z,3) for v in ob.data.vertices])
 steps=heights(s.objects['鼎新门廊 · 踏步与平台'])
 ramp=heights(s.objects['鼎新门廊 · 双弧车行坡面'])
 assert len(steps)>=22 and len(ramp)>=70 and abs(steps[-1]-ramp[-1])<.001
 assert abs(ramp[0]-report['grade']['crest_m']-.075)<.002
 stone=s.objects['明志路 · 球场石阶']
 treads=[f for f in stone.data.polygons if f.normal.z>.999 and stone.data.materials[f.material_index].name.startswith('火烧花岗岩 · 球场')]
 assert len(treads)>=4*3*report['grade']['risers_per_entry']
 assert abs(max(f.center.z for f in treads)-report['grade']['court_m']-.074)<.002
 assert len(curves(bpy.data.materials["清湖桥 · 溢流"].node_tree))==3
 for i in range(4):
  pump=s.objects['五月花 · 水柱 %d'%i]
  assert np.ptp([p.co.y for p in curves(pump)[0].keyframe_points])>.2
 # Cast from ankle height to catch any turf cutting through the paved
 # approaches, without counting tree crowns or the gallery overhang.
 import math
 from mathutils import Vector
 s.frame_set(1)
 graph=bpy.context.evaluated_depsgraph_get()
 # Match both plazas to the realigned road edges in 2.4.
 yifu=[(-24,5,-53,-49),(-68,-62,-54,-20)] if report['revision'] in ('2.4','2.5','2.6','2.7') else [(-24,5,-64,-49),(-68,-62,-86,-20)]
 for x,y,angle,z,boxes in [
  (0.,0.,0.,report['grade']['crest_m'],[(-63,63,258,314),(-132,-112,221,227)]),
  (-902.6,795.2,171.,0.,[(-71,-22,-18,2),*yifu]),
  (-606.08,953.97,-100.,0.,[(-26,28,-40,-23),(-3,3,20,32 if report['revision'] in ('2.4','2.5','2.6','2.7') else 45)]),
 ]:
  c=math.cos(math.radians(angle))
  t=math.sin(math.radians(angle))
  for a,b,m,n in boxes:
   for i in np.linspace(a,b,11):
    for j in np.linspace(m,n,9):
     p=Vector((x+c*i-t*j,y+t*i+c*j,z+.34))
     ok,pt,_,index,ob,_=s.ray_cast(graph,p,(0.,0.,-1.),distance=1.8)
     assert ok and pt.z>z-.16,p
     material=ob.data.materials[ob.data.polygons[index].material_index].name
     assert material.startswith(('广场 ·','东区步道 ·','灰石压顶','防水卷材','路缘 ·','火烧花岗岩','红陶步道')),(p,material)
 print('PASS / 1.8 grade, drives, 693 plaza rays, portals, fountain and 3744 camera keys',flush=True)

if report.get('revision') in ('2.0','2.2','2.3','2.4','2.5','2.6','2.7'):
 assert report['previous_commit']==s['jlu_previous_commit']
 batches={o['campus_batch']:o for o in s.objects if o.get('campus_batch')}
 assert set(batches)=={'DingxinNorth','DingxinSouth','GymNorth','GymSouth','Qinghu','Yanhu','TowerNorth','TowerSouth'}
 assert {name:{'triangles':len(o.data.loop_triangles),'lamps':len(o.get('campus_lamps',[]))//3}
         for name,o in batches.items()}==report['facade_batches']
 for name in ['TowerNorth','TowerSouth']:
  shell=batches[name].data
  glass=[f for f in shell.polygons if '镀膜玻璃' in shell.materials[f.material_index].name]
  assert len(glass)==49 and len({round(f.center.x,2) for f in glass})==7
 for name,count in [('Qinghu',11),('Yanhu',7)]:
  shade=batches[name].data
  assert any(m.get('campus_lens') for m in shade.materials)
  centres=np.asarray(batches[name]['campus_lamps']).reshape(-1,3)
  assert len(centres)==count and np.isfinite(centres).all()
  assert np.all((centres[:,2]>.52)&(centres[:,2]<3.1))
 orchard=[o for o in s.objects if o.get('campus_orchard')]
 assert len(orchard)==report['flowering_trees']==23
 assert all(4.19<o.dimensions.z<5.21 and 3.79<o.dimensions.x<4.81 for o in orchard)
 assert sum(o.name.startswith('北门') for o in orchard)==5
 print('PASS / 2.0 architectural batches, 18 lamp centres and 23 flowering trees',flush=True)

if report['revision'] in ('2.2','2.3','2.4','2.5','2.6','2.7'):
 parts={o['detail21']:o for o in s.objects if o.get('detail21')}
 assert set(parts)=={'LibraryNorth','LibraryEast','PorticoNorth','PorticoSouth',
        'JingxinDrum','JingxinWing','Beiyuan3','Beiyuan4','Nanyuan7','NanyuanRack','NanyuanApron',
        'QinghuTimber','QinghuBank','YanhuBank','Mayflower','EastGate'}
 assert report['details21']=={k:{'triangles':len(o.data.loop_triangles),
        'lights':len(o.get('lamp21',[]))//3} for k,o in parts.items()}
 assert all(o['reference'].startswith('https://') for o in parts.values())
 for key,rows in [('LibraryNorth',16),('PorticoSouth',6),('PorticoNorth',6)]:
  ob=parts[key]
  panes=[f for f in ob.data.polygons if ob.data.materials[f.material_index].get('kind21')==1]
  assert len(panes)==rows and all(f.area>1.7 for f in panes)
 lamps=np.array(parts['LibraryNorth']['lamp21']).reshape(3,3)
 assert np.allclose(lamps[:,2],8.83) and np.allclose(np.linalg.norm(np.diff(lamps,axis=0),axis=1),3.845)
 for key in ('Nanyuan7','Beiyuan3','Beiyuan4'):
  assert parts[key]['window21']>25
 assert parts['NanyuanRack'].dimensions.z<.54
 for key in ('QinghuBank','YanhuBank'):
  assert .63<parts[key].dimensions.z<1.2
 print('PASS / 2.1–2.2 near views and 28 lobby panes',flush=True)

if report['revision']=='2.3':
 ob,=[o for o in s.objects if o.get('rixin23')]
 assert ob.name.startswith('日新楼') and ob['reference'].startswith('https://pic.jlu.edu.cn/')
 assert report['rixin23']=={'triangles':len(ob.data.loop_triangles),'reference':ob['reference']}
 assert len(ob.data.loop_triangles)<46529 and 25.7<ob.dimensions.z<25.8
 mats=[m.name for m in ob.data.materials]
 assert not any('青铜铝板' in m or '铜字' in m for m in mats)
 def faces(label):
  return [p for p in ob.data.polygons if mats[p.material_index]=='日新楼 | '+label]
 assert len(faces('折板收边'))==84 and len(faces('展板底色'))==6 and len(faces('展板朱红'))==6
 assert sum(p.area for p in faces('蓝灰镀膜玻璃'))>1000
 name=faces('楼名金属字')
 assert len(name)>150 and min(p.center.z for p in name)>9.5
 assert max(p.center.z for p in name)>20.
 print('PASS / Rixin 2.3, both screens, folded fins and high vertical lettering',flush=True)

if report['revision'] in ('2.4','2.5','2.6','2.7'):
 parts=report['architecture24']
 assert len(parts)==8
 for key,item in parts.items():
  obj=s.objects[key]
  assert item['reference']==obj['reference'] and item['reference'].startswith('https://')
  assert len(obj.data.loop_triangles)==item['triangles']>500
 assert len([o for o in s.objects if o.get('rixin24')])==2
 assert s.objects['吕振羽楼']['lv24']
 for key in ('四角门及围网','东侧台阶及校徽','架空看台及主席台','上台步阶'):
  assert '中心运动场 · '+key in parts
 assert '求实路 · 中国银行及东侧红砖附楼' in parts
 for x in ['求实路 · 日新、莘子园与体育馆铺地','求实路 · 文苑、吕振羽楼与法学楼步道']:
  assert len(s.objects[x].data.polygons)>8
 print('PASS / Qiushi Road buildings, four stadium meshes and surveyed forecourts',flush=True)

if report['revision'] in ('2.5','2.6','2.7'):
 # At Dingxin the ground rises almost 8 m above the library road.
 road='校园路网 · 变宽沥青路与退让路口'
 for prefix,points in [
  (road,[(-220.,445.),(-265.,445.),(-760.,932.),(-820.,944.),(-740.895,654.584)]),
  ('北苑三舍 · 鼎新东路石材前庭',[(-160.,357.)]),
  ('北苑四舍 · 鼎新东路石材前庭',[(-161.,106.)]),
  ('逸夫图书馆 · 东侧停车带与入口前场',[(-700.,677.),(-700.,688.)]),
  ('求实路 · 北侧园路和圆形花坛',[(-712.,879.)]),
 ]:
  for x,y in points:
   hit=s.ray_cast(graph,(x,y,8.),(0.,0.,-1.),distance=16.)
   assert hit[0] and hit[4].name.startswith(prefix),(x,y,hit[4])
 print('PASS / 2.5 junctions, Beiyuan paving, north gate and Yifu entrance',flush=True)

if report['revision'] in ('2.6','2.7'):
 courts=[o for o in s.objects if o.name.startswith('院落 · ') and '分格铺地与收边' in o.name and '随坡' not in o.name]
 assert len(courts)==15
 assert all(o.type=='MESH' and len(o.data.polygons)>24 for o in courts)
 for x,y in [(-659.14,1161.73),(-649.76,1215.)]:
  hit=s.ray_cast(graph,(x,y,2.),(0.,0.,-1.),distance=4.)
  assert hit[0] and hit[4].name.startswith('校园路网 · 变宽'),(x,y,hit[4])
 for x,y in [(154,612),(144,701),(138,756)]:
  hit=s.ray_cast(graph,(x,y,3.),(0.,0.,-1.),distance=5.)
  assert hit[0] and hit[4].name.startswith('院落 · 宋治平'),(x,y,hit[4])
 print('PASS / 2.6 courts, west bank, nine residence entrances and north-south road',flush=True)

if report['revision']=='2.7':
 for label in ('鼎新大讲堂 · 砖翼与玻璃门厅','鼎新大讲堂 · 西入口踏步',
               '院落 · 中心体育馆东侧小花园','院落 · 鼎新大讲堂西广场',
               '南苑花坛 · 磨面缘石和种植土','南苑花坛 · 林下矮植和花序',
               '外围 · 街道','外围 · 栏杆','外围 · 墙基','外围 · 街廓','校园路网 · 铺地顺坡收口'):
  assert any(o.type=='MESH' and o.name.startswith(label) and len(o.data.polygons)>10
             for o in s.objects),label
 for u,v,prefix in [(-4,34,'院落 · 南苑2'),(-4,153,'院落 · 南苑4'),
                    (-12.7,30,'南苑花坛'),(4.65,133,'南苑花坛')]:
  r=np.hypot(44.9,202.)
  p=(-256.6+(u*202.+v*44.9)/r,941.+(v*202.-u*44.9)/r,1.)
  hit=s.ray_cast(graph,p,(0.,0.,-1.),distance=2.)
  assert hit[0] and hit[4].name.startswith(prefix),(p,hit[4])
 print('PASS / 2.7 walking courts, planters, garden, auditorium, street edge and approaches',flush=True)
