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
