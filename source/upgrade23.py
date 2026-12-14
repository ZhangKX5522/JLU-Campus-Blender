"""Replace only the Rixin mesh in the checked 2.2 master."""
from pathlib import Path
import json
import os
import sys

import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
BASE='8c30c1143b05029e25488702303421d916f10579'
OUTPUT=Path(os.environ['JLU_OUTPUT'])
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'source'))
os.environ.setdefault('JLU_GAME',str(ROOT.parent/'JLU-Summer-Game'))
import rixin23
from upgrade18 import clearance


def run():
    scene=bpy.context.scene
    assert scene['jlu_revision']=='2.2' and not scene.get('jlu_season')
    assert not (OUTPUT/'JLU.blend').exists()
    scene.frame_set(1)
    ob=rixin23.replace(os.environ['JLU_GAME'])
    scene['jlu_revision']='2.3'
    scene['jlu_previous_commit']=BASE
    info=bpy.data.texts['00 • 使用说明.txt']
    info.from_string(info.as_string().replace('JLU Campus 2.2','JLU Campus 2.3',1)+
        '\n2.3　日新楼的立面、折板、入口和店铺详见 docs/Revision23.md。')
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.view_layer.update()
    docs=OUTPUT/'docs'
    report=json.loads((docs/'validation.json').read_text(encoding='utf8'))
    path=np.genfromtxt(docs/'camera.csv',delimiter=',',skip_header=1)[:,2:5]
    report.update(revision='2.3',blender=bpy.app.version_string,previous_commit=BASE,
                  objects=len(scene.objects),meshes=len(bpy.data.meshes),
                  unique_mesh_polygons=sum(len(m.polygons) for m in bpy.data.meshes),
                  groups={g.name:len(g.objects) for g in scene.collection.children},
                  static_mesh_nearest_metres_frame_object=clearance(path),
                  rixin23={'triangles':len(ob.data.loop_triangles),
                           'reference':ob['reference']})
    (docs/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT/'JLU.blend'),compress=False,relative_remap=False)


if __name__=='__main__':
    run()
