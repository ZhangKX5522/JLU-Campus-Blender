"""Add the 2.1–2.2 near views onto the checked 2.0 film master."""
from pathlib import Path
import json
import os
import sys

import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
BASE='05c897f1b3c0f2c973b887eadbbb7d9439b6a541'
OUTPUT=Path(os.environ['JLU_OUTPUT'])
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'source'))
os.environ.setdefault('JLU_GAME',str(ROOT))
import facade21
from upgrade18 import clearance


def run():
    scene=bpy.context.scene
    assert scene['jlu_revision']=='2.0' and not scene.get('jlu_season')
    assert not (OUTPUT/'JLU.blend').exists()
    scene.frame_set(1)
    group=bpy.data.collections.new('19 · 门厅、水岸与宿舍近景')
    scene.collection.children.link(group)
    facade21.build(group)
    scene['jlu_revision']='2.2'
    scene['jlu_previous_commit']=BASE
    info=bpy.data.texts['00 • 使用说明.txt']
    info.from_string(info.as_string().replace('JLU Campus 2.0','JLU Campus 2.2',1)+
        '\n2.1–2.2　集合 19 为中心馆、鼎新、敬信、两湖、南北苑和东门中轴的外景细部。'+
        '\n取景与重建说明见 docs/Revision21.md，各对象的 reference 属性提供对照出处。')
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.view_layer.update()
    docs=OUTPUT/'docs'
    report=json.loads((docs/'validation.json').read_text(encoding='utf8'))
    path=np.genfromtxt(docs/'camera.csv',delimiter=',',skip_header=1)[:,2:5]
    report.update(revision='2.2',blender=bpy.app.version_string,previous_commit=BASE,
                  objects=len(scene.objects),meshes=len(bpy.data.meshes),
                  unique_mesh_polygons=sum(len(m.polygons) for m in bpy.data.meshes),
                  groups={g.name:len(g.objects) for g in scene.collection.children},
                  static_mesh_nearest_metres_frame_object=clearance(path),
                  details21={ob['detail21']:{
                    'triangles':len(ob.data.loop_triangles),
                    'lights':len(ob.get('lamp21',[]))//3}
                    for ob in sorted(group.objects,key=lambda o:o['detail21'])})
    (docs/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT/'JLU.blend'),compress=False,relative_remap=False)


if __name__=='__main__':
    run()
