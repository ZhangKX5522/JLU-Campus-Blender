"""Re-evaluate the flight's original 24 reference compositions in Blender."""
from collections import Counter
from pathlib import Path
import json

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

# XYZ are ungraded Blender coordinates, in metres.
SHOTS=[
    ('西北门', 12, (9, 0, 4.3)),
    ('校名石', 90, (0, 31, 1.83)),
    ('国旗', 243, (2, 136.7, 19.65)),
    ('鼎新楼', 267, (0, 210, 23)),
    ('操场', 602, (-325, 717, 1)),
    ('清湖', 833, (53, 730, 0.17)),
    ('宋治平体育馆', 921, (200, 663, 11)),
    ('敬信楼', 1041, (116, 823, 12)),
    ('南苑', 1240, (-196, 1100, 14)),
    ('日新', 1419, (-327, 909, 15)),
    ('逸夫图书馆', 1482, (-664, 715, 15)),
    ('吕振羽', 1508, (-629, 863, 28)),
    ('法学', 1541, (-606, 954, 23)),
    ('匡亚明', 1631, (-570, 1151, 15)),
    ('王湘浩', 1710, (-702, 1172, 13)),
    ('逸夫教学楼', 1939, (-903, 795, 14)),
    ('中心图书馆', 2157, (-912, 1081, 18)),
    ('第三教学楼', 2255, (-939, 1204, 14)),
    ('东荣大厦', 2323, (-1056, 1236, 38)),
    ('唐敖庆楼', 2600, (-1162, 875, 25)),
    ('五月花广场', 2855, (-1068, 1024, 6)),
    ('东门', 3443, (-1367, 1220, 5)),
    ('东门回望', 3721, (-1367, 1220, 7)),
    ('东门题名石', 3443, (-1378.7, 1228, 1.98)),
]

s=bpy.context.scene
root=Path(bpy.data.filepath).parent
report=json.loads((root/'docs/validation.json').read_text(encoding='utf8'))
rows=[]
for title,frame,point in SHOTS:
    s.frame_set(frame)
    graph=bpy.context.evaluated_depsgraph_get()
    eye=s.camera.location
    aim=Vector(point)
    if frame<=267:aim.z+=report['grade']['crest_m']
    uv=world_to_camera_view(s,s.camera,aim)
    assert uv.z>0 and 0<uv.x<1 and 0<uv.y<1,(title,frame,uv)
    span=1. if title=='国旗' else min(14.,(aim-eye).length*.108)
    right=s.camera.matrix_world.to_3x3()@Vector((1,0,0))
    hits=Counter()
    for x in (-2,-1,0,1,2):
        for z in (-1,0,1):
            ray=aim+right*x*span+Vector((0,0,z*.43*span))-eye
            hit=s.ray_cast(graph,eye,ray.normalized(),distance=ray.length+57)
            if hit[0]:hits[hit[4].name.split(' |')[0].split(' ·')[0]]+=1
    print(frame,title,hits.most_common(3),flush=True)
    rows.append(dict(title=title,frame=frame,point_m=[round(v,3) for v in aim],
                     sensor_uv=[round(v,4) for v in uv[:2]],first_mesh=dict(hits)))
(root/'docs/sightlines.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
