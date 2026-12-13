"""Build a .blend referencing the adjacent assets directory. This script does not render."""
import os,sys,bpy
sys.dont_write_bytecode=True
base=os.path.dirname(os.path.abspath(__file__))
sys.path[:0]=[base,os.path.join(os.path.dirname(base),'tools')]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
from core import *
import json
import trees,environment,gate,dingxin,campus,jingxin,refine,parking,activity,gym,east_core,southeast,mid,east,annex,flight
import render as settings
import landscape
from mathutils.bvhtree import BVHTree
start=time.monotonic()
def note(*things):print(round(time.monotonic()-start,1),*things,flush=True)
def section(name,action):
 prev=set(S.objects);ret=action()
 added=[o for o in S.objects if o not in prev]
 for ob in added:ob['area']=name
 note(name,len(added));return ret
def old_west():
 b=Batch('地面 · 草本地被');b.flat(-160,770,-.055,11500,11500,grass);b.finish()
 for ob in dingxin.build():ob.location.y+=213;ob.scale.x=.945
def south_west():
 prev=set(bpy.data.objects);jingxin.build()
 for ob in set(bpy.data.objects)-prev:
  ob.matrix_world=Matrix.Translation((157.8,881.7,0))@Matrix.Rotation(D(-35.3),4,'Z')@Matrix.Diagonal((.85,.917,1.,1.))@ob.matrix_world
def extra():
 refine.entrance();parking.build();refine.parterre();refine.lakeside();refine.athletics();refine.threshold();refine.markings()
def convert_letters():
 dg=bpy.context.evaluated_depsgraph_get()
 for ob in list(S.objects):
  if ob.type!='FONT':continue
  me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg),depsgraph=dg)
  assert me.vertices,ob.name
  copy=bpy.data.objects.new(ob.name+' · 铜字',me);copy.matrix_world=ob.matrix_world;copy['area']=ob.get('area','02')
  bpy.context.collection.objects.link(copy);bpy.data.objects.remove(ob,do_unlink=True)
 for data in [bpy.data.curves,bpy.data.fonts]:
  for ob in list(data):
   if not ob.users and getattr(ob,'filepath','')!='<builtin>':data.remove(ob)
def clear(path):
 S.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
 obs=[];alltrees=[];removed={};road=list(mid.roads)
 for name,pts in campus.paths.items():
  if '岸' in name or '广场' in name or name in ['南北主轴','鼎新北路']:continue
  for p,q in zip(pts,pts[1:]):road.append([*p,*q,3.1 if '小径' in name else 9])
 for s in [1,-1]:
  for u,v,r,t,w in [(-202,54,258,54,11),(181,55,181,186,9),(322,0,384,0,15),(-203,0,309,0,20)]:
   road.append([*east.world(u,v*s)[:2],*east.world(r,t*s)[:2],w])
 def inside(x,y,X,Y,w,d,a):
  a=D(a);dx=x-X;dy=y-Y
  return abs(dx*cos(a)+dy*sin(a))<=w*.5 and abs(dy*cos(a)-dx*sin(a))<=d*.5
 for ob in S.objects:
  if ob.name.startswith('树 · '):alltrees.append(ob);continue
  if ob.type!='MESH' or ob.get('area','')[:2] in ('15','16'):continue
  bound=np.array([tuple(ob.matrix_world@Vector(v)) for v in ob.bound_box])
  lo,hi=bound.min(0),bound.max(0)
  if hi[2]<1.3:continue
  inv=ob.matrix_world.inverted_safe()
  obs.append((ob,lo,hi,BVHTree.FromObject(ob,dg),inv))
 note('Structures',len(obs),'Trees before clearance',len(alltrees))
 cpath=path[path[:,2]<31,:3]
 keep={};axe=[]
 for ob in alltrees:
  x,y,z=ob.location;cause=None
  for ref,lo,hi,tree,inv in obs:
   if not(lo[0]-1<x<hi[0]+1 and lo[1]-1<y<hi[1]+1):continue
   if any(tree.ray_cast(inv@Vector((x+du,y+dv,1.78)),(0,0,1),148)[0] is not None for du,dv in [(0,0),(1,0),(-1,0),(0,1),(0,-1)]):
    cause='building';break
  for box in [(-116,620,231,82,0),(-116,730,145,104,0),(-325,717,94,177,-10.4),(-446,589,114,70,-7),(-328,578,111,37,-6),(-426,1146,132,190,-9),(-728,955,74,36,-9.1)]:
   if inside(x,y,*box):cause='field'
  for u,v,r,t,w in road:
   if x<min(u,r)-w or x>max(u,r)+w or y<min(v,t)-w or y>max(v,t)+w:continue
   a,b=r-u,t-v;s=max(0,min(1,((x-u)*a+(y-v)*b)/(a*a+b*b+.00001)))
   if (u+a*s-x)**2+(v+b*s-y)**2<(w*.5+.21)**2:cause='road';break
  if np.any((cpath[:,0]-x)**2+(cpath[:,1]-y)**2+np.maximum(0,cpath[:,2]-ob.scale.z*9.8)**2<(3.5*ob.scale.z+1.2)**2):cause='camera'
  i=int(round(x/2));j=int(round(y/2))
  if not cause and any((x-u)**2+(y-v)**2<2.65 for a in [i-1,i,i+1] for b in [j-1,j,j+1] for u,v in keep.get((a,b),[])):cause='crowding'
  if cause:axe.append(ob);removed[cause]=removed.get(cause,0)+1
  else:keep.setdefault((i,j),[]).append((x,y))
 # Compute surface distances using local BVHs. All buildings are meshes.
 nearest=[1e4,0,''];hits=[]
 for ob,lo,hi,bvh,inv in obs:
  if ob.name.startswith(('五星红旗','蓝旗')):continue
  mask=np.all((lo-12<path[:,:3])&(path[:,:3]<hi+12),1)
  for i in np.where(mask)[0]:
   pt=Vector(path[i,:3]);q=bvh.find_nearest(inv@pt,13)[0]
   if q is None:continue
   d=(ob.matrix_world@q-pt).length
   if d<nearest[0]:nearest=[round(d,3),int(i+1),ob.name]
   if d<.44:hits.append((int(i+1),ob.name))
 bpy.data.batch_remove(ids=axe)
 note('Clearance',removed,'nearest static',nearest,'<.44m hits',hits[:12])
 assert not hits,'Camera clearance'
 return {'trees_removed':removed,'static_mesh_nearest_metres_frame_object':nearest,'static_hits_under_44cm':len(hits)}
def organize():
 groups={}
 for ob in list(S.objects):
  name=ob.get('area','00 · 光与摄影机')
  if ob.name.startswith('树 · '):name='14 · 乔木 | '+name.split(' · ')[-1]
  if name not in groups:
   c=bpy.data.collections.new(name);S.collection.children.link(c);groups[name]=c
  groups[name].objects.link(ob)
  for col in list(ob.users_collection):
   if col!=groups[name]:col.objects.unlink(ob)
  if ob.name.startswith('树 · '):ob.display_type='SOLID'
 return {k:len(c.objects) for k,c in groups.items()}
def configure():
 settings.configure(S,'CPU')
 r=S.render;r.filepath='//frames/JLU_######';r.use_motion_blur=True;r.motion_blur_shutter=.385;r.use_compositing=True
 c=S.cycles;c.max_bounces=7;c.diffuse_bounces=3;c.glossy_bounces=4;c.transmission_bounces=5;c.transparent_max_bounces=8;c.sample_clamp_indirect=6.0
 c.use_light_tree=True;c.adaptive_min_samples=12;c.caustics_reflective=False;c.caustics_refractive=False
 S.unit_settings.system='METRIC'
 S.name='吉林大学 · 夕照前卫'
 S.render.image_settings.color_management='FOLLOW_SCENE'
 S['notes']='外景重建。参见 docs 的资料、估算范围及相机路径。树木可在实体视图中切换显示。'
 txt=bpy.data.texts.new('00 • 使用说明.txt')
 txt.write('吉林大学中心校区　｜　夏日夕照\n\n156 秒，3744 帧，24 fps，Cycles。摄影机全程单一，时间线有位置标记。\n渲染使用同目录 render.cmd，合成使用 encode.cmd。音乐在 assets/score.wav，编码时加入。\n所需图像从同目录的 assets/ 读取，请随工程保留，中文均为几何字形，无外部字体或模拟缓存。\n14 开头的集合为共享网格的树木，查看建筑时可临时隐藏。\n依据公开校园地图及照片重建，体量和部分立面为估算。细节范围见 docs/References.md。')
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    sp=area.spaces.active;sp.clip_end=5300;sp.clip_start=.14;sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.region_3d.view_perspective='CAMERA'
def main():
 random.seed(1213);configure()
 p=section('00 · 摄影机与斜阳',flight.build)
 section('01 · 西北门与国旗',gate.build)
 section('02 · 鼎新楼',old_west)
 section('03 · 清湖、运动场与北苑',campus.build)
 section('04 · 敬信楼',south_west)
 section('05 · 西区沿路细部',extra)
 section('06 · 宋治平体育馆与南苑',gym.build)
 section('07 · 日新、逸夫、中心图书馆与唐敖庆楼',east_core.build)
 section('08 · 南部教学区',southeast.build)
 section('09 · 五月花、东湖与东门',east.build)
 section('10 · 东西校内道路及中部教学生活区',mid.build)
 section('11 · 西侧及南侧附属区',annex.build)
 import north
 section('12 · 北侧生活区',north.build)
 section('13 · 校界与近景草木',landscape.build)
 environment.material_detail();section('00 · 摄影机与斜阳',environment.lighting);convert_letters()
 report=clear(p)
 landscape.summer_wind()
 section('15 · 人物与自行车',activity.build)
 S.frame_set(1)
 report.update({'blender':bpy.app.version_string,'objects':len(S.objects),'meshes':len(bpy.data.meshes),'unique_mesh_polygons':sum(len(m.polygons) for m in bpy.data.meshes),'trees':sum(ob.name.startswith('树 · ') for ob in S.objects),'frames':len(p),'fps':S.render.fps,'max_speed_m_s':float(np.max(np.linalg.norm(np.diff(p[:,:3],axis=0),axis=1))*24),'max_heading_deg_s':float(np.max(np.abs(np.diff(p[:,3])))*24),'groups':organize()})
 assert len(p)==S.frame_end
 assert not any(ob.type=='FONT' for ob in S.objects)
 if len(bpy.data.fonts):bpy.data.batch_remove(ids=list(bpy.data.fonts))
 images=[]
 for im in bpy.data.images:
  if im.source!='FILE':continue
  name=os.path.basename(im.filepath)
  assert os.path.isfile(os.path.join(assets,name)),name
  im.filepath_raw='//assets/'+name
  images.append(name)
 for screen in bpy.data.screens:
  for area in screen.areas:
   for space in area.spaces:
    if space.type=='FILE_BROWSER' and space.params:
     space.params.directory=b'//assets/'
 report['external_images']=images
 note('Final',report['objects'],report['unique_mesh_polygons'],report['trees'],images)
 with open(R+'/docs/validation.json','w',encoding='utf8') as f:json.dump(report,f,indent=2,ensure_ascii=False)
 out=os.environ.get('BUILD_TARGET',R+'/JLU.blend')
 bpy.ops.wm.save_as_mainfile(filepath=out,compress=True,relative_remap=False)
 note('Saved',out)
main()
