"""Apply the same three architecture recipes as tools/extract.py in the game."""
import bpy
import json
import os
from pathlib import Path
import sys

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
GAME=Path(os.environ['JLU_GAME'])
OUTPUT=Path(os.environ['JLU_OUTPUT'])
BASE='2ef6346a54d8ab187f44ebc2868369ca87f532b5'
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'source'))
from upgrade18 import clearance
import rixin24, lv24, stadium24, bank24


def run(version='2.4',previous=BASE):
    scene=bpy.context.scene
    assert scene['jlu_revision']=='2.3' and not scene.get('jlu_season')
    assert not (OUTPUT/'JLU.blend').exists()
    assert scene.objects.get('求实路 · 日新、莘子园与体育馆铺地')
    scene.frame_set(1)
    hall,food=rixin24.apply(GAME)
    bank=bank24.apply(GAME)
    lv=lv24.apply(GAME)
    field=stadium24.apply(GAME)
    scene['jlu_revision']=version
    scene['jlu_previous_commit']=previous
    info=bpy.data.texts['00 • 使用说明.txt']
    info.from_string(info.as_string().replace('JLU Campus 2.3','JLU Campus '+version,1)+
        '\n2.4　求实路、文苑路、运动场及周边建筑。实景依据见 docs/Revision24.md。')
    if version in ('2.5','2.6','2.7'):
        info.from_string(info.as_string()+'\n2.5　求实路东段、北苑三四舍前庭、北门至逸夫图书馆。依据见 docs/Revision25.md。')
    if version in ('2.6','2.7'):
        info.from_string(info.as_string()+'\n2.6　林荫路、体育馆与湖畔广场、教学楼铺地、南苑门向及匡王通路。详见 docs/Revision26.md。')
    if version=='2.7':
        info.from_string(info.as_string()+'\n2.7　中心体育馆东侧花园、南苑广场、鼎新大讲堂及校园边界。详见 docs/Revision27.md。')
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.view_layer.update()
    docs=OUTPUT/'docs'
    report=json.loads((docs/'validation.json').read_text(encoding='utf8'))
    path=np.genfromtxt(docs/'camera.csv',delimiter=',',skip_header=1)[:,2:5]
    del report['rixin23']
    report.update(revision=version,blender=bpy.app.version_string,previous_commit=previous,
                  objects=len(scene.objects),meshes=len(bpy.data.meshes),
                  unique_mesh_polygons=sum(len(m.polygons) for m in bpy.data.meshes),
                  groups={g.name:len(g.objects) for g in scene.collection.children},
                  static_mesh_nearest_metres_frame_object=clearance(path),
                  architecture24={o.name:{'triangles':len(o.data.loop_triangles),
                                          'reference':o['reference']} for o in (hall,food,lv,bank,*field)})
    (docs/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT/'JLU.blend'),compress=False,relative_remap=False)


if __name__=='__main__':
    run()
