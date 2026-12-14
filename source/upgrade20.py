"""Build the 2.0 model from the verified 1.8 file via tools/rebuild20.py."""
from pathlib import Path
import json
import os
import sys

import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
BASE='e5507e062448cbb0ddc64871e6e04850bacb8645'
OUTPUT=Path(os.environ['JLU_OUTPUT'])
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'source'))

# Reuse the same conservative flight envelope test. No game script or
# game data file is used by clearance().
os.environ.setdefault('JLU_GAME',str(ROOT))
import facade20
from upgrade18 import clearance


def run():
    scene=bpy.context.scene
    assert scene.get('jlu_revision')=='1.8'
    assert (OUTPUT/'docs/camera.csv').exists()
    assert not (OUTPUT/'JLU.blend').exists()
    scene.frame_set(1)
    group=bpy.data.collections.new('17 · 实景窗墙与湖岸灯具')
    scene.collection.children.link(group)
    facade20.build(group)
    orchard=bpy.data.collections.new('18 · 南苑与北门花木')
    scene.collection.children.link(orchard)
    facade20.orchard(orchard)
    scene.name='JLU Campus · 吉林大学中心校区'
    scene['jlu_revision']='2.0'
    scene['jlu_previous_commit']=BASE
    info=bpy.data.texts['00 • 使用说明.txt']
    info.from_string('JLU Campus 2.0\n'+info.as_string()+
        '\n\n2.0　集合 17 为鼎新窗墙、宋治平体育馆上悬窗与两湖灯具，集合 18 为南苑及北门花木。'+
        '\n默认保留夏日航线，四季预设见 docs/Revision20.md。')
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.view_layer.update()
    docs=OUTPUT/'docs'
    report=json.loads((docs/'validation.json').read_text(encoding='utf8'))
    path=np.genfromtxt(docs/'camera.csv',delimiter=',',skip_header=1)[:,2:5]
    report.update(revision='2.0',blender=bpy.app.version_string,previous_commit=BASE,
                  objects=len(scene.objects),meshes=len(bpy.data.meshes),
                  unique_mesh_polygons=sum(len(m.polygons) for m in bpy.data.meshes),
                  groups={g.name:len(g.objects) for g in scene.collection.children},
                  static_mesh_nearest_metres_frame_object=clearance(path),
                  flowering_trees=len(orchard.objects),
                  facade_batches={ob['campus_batch']:{
                      'triangles':len(ob.data.loop_triangles),
                      'lamps':len(ob.get('campus_lamps',[]))//3}
                      for ob in sorted(group.objects,key=lambda o:o['campus_batch'])})
    (docs/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT/'JLU.blend'),compress=False,relative_remap=False)


if __name__=='__main__':
    run()
