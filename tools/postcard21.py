"""JLU Campus 2.2–2.7 exterior photographs in Cycles. Run after tools/season.py.

The target is both the centre of interest and the focus plane. All positions
are in Blender world metres and therefore include the original grade.
"""
from mathutils import Vector
import os

import bpy
import bmesh

# Camera, focus mark, focal length, f-stop. Sunlight comes from the chosen
# seasonal preset. Leave room in the frame for changes to foliage and shadow.
VIEWS={
    'rixin':((-341.4,846.,2.4),(-333.1,868.4,10.),21,5.6),
    'library':((-935.28,1033.52,4.37),(-925.53,1046.8,6.09),24,5.6),
    'dingxin':((-28.,332.,18.1),(-2.,231.,26.2),30,5.6),
    'jingxin':((89.,812.,3.2),(108.,829.,7.02),26,5.6),
    'qinghu':((38.,728.,2.48),(93.,649.,5.04),41,4.),
    'nanyuan':((-54.2,998.2,1.79),(-58.9,994.1,1.68),21,3.5),
    'mayflower':((-1089.542,1038.094,2.7),(-1067.797,1023.844,3.),28,4.5),
}


def leaves_for_still(scene,eye,target):
    # The film's foliage volumes accelerate distant shadows. In stills the
    # nearby canopy can instead cast shadows with actual leaf geometry.
    if scene.get('jlu_season')=='winter':return
    detailed={}
    for ob in scene.objects:
        if not ob.name.startswith('树 · '):continue
        if (ob.location-Vector(eye)).length>80 and (ob.location-Vector(target)).length>46:continue
        species=ob.data.name.split(' / ')[0]
        if species not in detailed:
            source=bpy.data.meshes.get(species+' / 2') or bpy.data.meshes[species+' / 1']
            mesh=source.copy()
            bm=bmesh.new()
            bm.from_mesh(mesh)
            core=[v for v in bm.verts if len(v.link_faces)>1 and v.link_faces[0].material_index]
            bmesh.ops.delete(bm,geom=core,context='VERTS')
            bm.to_mesh(mesh)
            bm.free()
            mesh.update()
            detailed[species]=mesh
        ob.data=detailed[species]


def frame(scene,key):
    if scene.get('jlu_revision') not in ('2.2','2.3','2.4','2.5','2.6','2.7') or scene.get('jlu_photo'):
        raise ValueError('Load the original 2.2–2.7 scene for each photograph')
    if key not in VIEWS:
        raise ValueError('JLU_PHOTO must be one of '+', '.join(VIEWS))
    camera=scene.camera
    eye,target,lens,fstop=VIEWS[key]
    direction=Vector(target)-Vector(eye)
    leaves_for_still(scene,eye,target)
    # Edit a transient copy. Preserve all flight curves if a photographer
    # chooses to save the new project from the interactive Blender session.
    camera=camera.copy()
    camera.data=scene.camera.data.copy()
    camera.name='定帧 · '+key
    camera.animation_data_clear()
    camera.data.animation_data_clear()
    scene.collection.objects.link(camera)
    scene.camera=camera
    scene.render.use_motion_blur=False
    camera.location=eye
    camera.rotation_mode='QUATERNION'
    camera.rotation_quaternion=direction.to_track_quat('-Z','Y')
    camera.data.sensor_fit='HORIZONTAL'
    camera.data.sensor_width=36.
    camera.data.lens=lens
    camera.data.dof.use_dof=True
    camera.data.dof.focus_object=None
    camera.data.dof.focus_distance=direction.length
    camera.data.dof.aperture_fstop=fstop
    camera.data.dof.aperture_blades=9
    scene['jlu_photo']=key
    tag=scene.get('jlu_season','summer')
    scene.render.filepath='//tests/'+key+'_'+tag+'_####'
    bpy.context.view_layer.update()
    print('JLU Campus |',key,tag,lens,'mm, f/',fstop,'focus',round(direction.length,2),'m')


if __name__=='__main__':
    frame(bpy.context.scene,os.environ.get('JLU_PHOTO','library').lower())
