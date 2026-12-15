"""Run via tools/rebuild18.py with the original 3dbeddd scene loaded.

The game builds and the Blender flight share the same ungraded campus in
metres. All geometry here is in Blender coordinates unless passed to terrace.
"""
from pathlib import Path
from math import pi, sin, cos
import hashlib
import json
import os
import random
import subprocess
import sys
import time

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
GAME=Path(os.environ['JLU_GAME'])
OUT=Path(os.environ['JLU_OUTPUT'])
DOCS=OUT/'docs'
sys.path[:0]=[str(GAME/'tools'),str(ROOT/'source')]
os.environ['C']=str(ROOT)
S=bpy.context.scene
T0=time.monotonic()

def note(*items):
    print(round(time.monotonic()-T0,2),*items,flush=True)

def read_mesh(collection,key,n,dtype='f'):
    a=np.empty(len(collection)*n,dtype)
    collection.foreach_get(key,a.ravel())
    return a.reshape(-1,n)

def grade(xyz):
    # Game coordinates are X, up, -Y. Keep Blender's own handedness for
    # polygon winding and for the animation channels.
    return terrace.elevation(xyz[..., [0,2,1]]*[1.,1.,-1.])

def translation(points,matrix):
    return points@matrix[:3,:3].T+matrix[:3,3]

def geometry(name,points,faces,materials,ids=None,smooth=False):
    mesh=bpy.data.meshes.new(name)
    points=np.asarray(points,dtype='f')
    faces=np.asarray(faces,dtype='i')
    n,k=faces.shape
    mesh.vertices.add(len(points))
    mesh.vertices.foreach_set('co',points.ravel())
    mesh.loops.add(faces.size)
    mesh.loops.foreach_set('vertex_index',faces.ravel())
    mesh.polygons.add(n)
    mesh.polygons.foreach_set('loop_start',np.arange(n,dtype='i')*k)
    for m in materials:mesh.materials.append(m)
    if ids is not None:mesh.polygons.foreach_set('material_index',np.asarray(ids,dtype='i'))
    if smooth:mesh.polygons.foreach_set('use_smooth',np.ones(n,bool))
    mesh.update(calc_edges=True)
    return mesh

def triangles(name,tri,materials,ids=None):
    # Indexed vertices make the road shoulders editable and keep the
    # distributed file small. Weld only coincident millimetre fractions.
    points,idx=np.unique(np.round(tri.reshape(-1,3),4),axis=0,return_inverse=True)
    faces=idx.reshape(-1,3)
    keep=(faces!=np.roll(faces,1,axis=1)).all(1)
    return geometry(name,points,faces[keep],materials,None if ids is None else ids[keep])

def terrain():
    ob=bpy.data.objects['地面 · 草本地被']
    cover=ob.data.materials[0]
    base=terrace.ground()
    terrace.lift(base)
    ob.data=triangles('北苑台地与远景地被',base[:,:,[0,2,1]]*[1.,-1.,1.],[cover])
    # A separate one-metre turf patch follows the south lawn right up to
    # the curb, leaving paved cells at their original grade. Never interpolate
    # across a path using a coarser canopy, or the paths will vanish.
    data=subprocess.check_output(['zstd','-qdc',GAME/'game/world/land.jlu'])
    land=np.frombuffer(data,'B').reshape(2048,3072,4)
    x,y=np.meshgrid(np.arange(-138,139),np.arange(324,440))
    h=land[y+256,x+1792,0]*.01
    z=np.where(h>.005,h-.043,-.081)
    q=np.stack((x,y,z),axis=-1)
    q[:,:,2]+=grade(q)
    idx=np.arange(q.shape[0]*q.shape[1]).reshape(q.shape[:2])
    f=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4)
    f=f[h.ravel()[f].max(1)>.005]
    mesh=geometry('鼎新南草坪 · 起伏与小径退界',q.reshape(-1,3),f,[cover],smooth=True)
    lawn=bpy.data.objects.new(mesh.name,mesh)
    ob.users_collection[0].objects.link(lawn)
    return land

def refine(ob,pts):
    """Split only low, long faces crossing the varying relief. Keep lamp
    columns, UV islands, water modifiers and the animated meshes intact."""
    mesh=ob.data
    if mesh.uv_layers or ob.modifiers or mesh.shape_keys:return 0
    idx=read_mesh(mesh.loop_triangles,'vertices',3,'i')
    tri=pts[idx]
    large=(np.ptp(tri[:,:,:2],axis=1)>3).any(1)
    wide=(tri[:,:,2].max(1)<.68)&large
    if not wide.any():return 0
    candidate=tri[wide]
    low=candidate[:,:,:2].min(1)
    high=candidate[:,:,:2].max(1)
    inside=((high[:,0]>-704)&(low[:,0]<448)&(high[:,1]>-128)&(low[:,1]<704))
    heights=grade(candidate)
    other=np.roll(candidate,-1,axis=1)
    err=np.abs(grade((candidate+other)/2)-(heights+np.roll(heights,-1,axis=1))/2)
    affected=inside & ((err.max(1)>.0013)|(np.ptp(candidate[:,:,:2],axis=1).max(1)>24.))
    if not affected.any():return 0
    parent=read_mesh(mesh.loop_triangles,'polygon_index',1,'i').ravel()
    remove=np.unique(parent[wide][affected])
    selected=np.isin(parent,remove)
    ids=read_mesh(mesh.loop_triangles,'material_index',1,'i').ravel()[selected]
    p=tri[selected][:,:,[0,2,1]]*[1.,1.,-1.]
    fields=np.tile(ids[:,None,None],(1,3,1))
    result=terrace.fit((p,np.zeros_like(p),fields))
    q=np.concatenate([e[0] for e in result])
    mat=np.concatenate([e[2][:,0,0] for e in result])
    new=triangles(ob.name+' · 随坡',q[:,:,[0,2,1]]*[1.,-1.,1.],list(mesh.materials),mat)
    child=bpy.data.objects.new(new.name,new)
    ob.users_collection[0].objects.link(child)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[int(i)] for i in remove],context='FACES')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    if not mesh.polygons:bpy.data.objects.remove(ob,do_unlink=True)
    return len(q)

def buildings():
    total=0
    for ob in list(S.objects):
        if ob.type!='MESH' or ob.name.startswith(('树 · ','校园人物','地面 ·','鼎新南草坪 ·')):continue
        m=ob.data
        mat=np.array(ob.matrix_world)
        pts=translation(read_mesh(m.vertices,'co',3),mat)
        if len(pts)==0:continue
        depth=grade(pts)
        if np.ptp(depth)<.00001:
            if depth[0]>.00001:ob.location.z+=float(depth[0])
            continue
        assert not m.shape_keys and m.users==1,ob.name
        if ob.name.startswith('清湖北岸 · 风浪位移'):
            # Preserve both displacement modifiers and the original shoreline
            # attenuation weights. Water at rest must be horizontal.
            ob.location.z+=.82
            continue
        local=read_mesh(m.vertices,'co',3)
        local+=depth[:,None]*np.linalg.inv(mat[:3,:3])[:,2]
        m.vertices.foreach_set('co',local.ravel())
        m.update()
        total+=refine(ob,pts)
    note('Regraded triangles',total)
    bpy.context.view_layer.update()

def trees(land):
    def item(o):
        x,y,z=o.location
        a,b,c=o.scale
        return (x,z,-y,a,c,b,o.rotation_euler.z)
    grove=sorted([o for o in S.objects if o.name.startswith('树 · ')],key=item)
    source=np.fromfile(GAME/'tools/nature/trees.raw','<f4').reshape(-1,8)
    sites=np.fromfile(ROOT/'assets/trees17.raw','<f4').reshape(-1,8)
    assert len(grove)==len(sites)==len(source)
    assert np.max(abs(np.array([item(o) for o in grove])[:,:3]-source[:,:3]))<.001
    moved=0
    offsets=terrace.elevation(sites[:,:3])
    for i,ob in enumerate(grove):
        x,z,ny,a,c,b,r,k=map(float,sites[i])
        y=-ny
        if abs(x-ob.location.x)+abs(y-ob.location.y)>.001:moved+=1
        if k!=source[i,7]:
            ob.data=bpy.data.meshes['乔木 · %02d / 1'%int(k)]
        if -137<=x<137 and 325<=y<439:
            u=int(x+1792)
            v=int(y+256)
            z+=land[v,u,0]*.01
        ob.location=(x,y,z+offsets[i])
        ob.scale=(a,b,c)
        ob.rotation_euler.z=r
    note('Aligned trees',moved,'/',len(grove))
    return moved

def fcurve_z(owner):
    anim=owner.animation_data
    if not anim:return None
    for layer in anim.action.layers:
        for strip in layer.strips:
            for fc in strip.channelbag(anim.action_slot).fcurves:
                if fc.data_path=='location' and fc.array_index==2:return fc
    return None

def path_and_cast():
    from flight import trajectory
    arr=trajectory()
    offset=grade(arr[:,:3])
    # The camera is high above the slope. Smooth the height change over
    # a two-second neighbourhood instead of tracking individual steps.
    k=np.exp(-.5*(np.arange(-48,49)/19.)**2)
    offset=np.convolve(np.pad(offset,(48,48),mode='edge'),k/k.sum(),mode='valid')
    arr[:,2]+=offset
    camera=fcurve_z(S.camera)
    assert len(camera.keyframe_points)==len(arr)
    for key,d in zip(camera.keyframe_points,offset):
        key.co.y+=d
    camera.update()
    for ob in S.objects:
        if not ob.name.startswith('校园人物'):continue
        shift=float(grade(np.array(ob.location)))
        if not shift:continue
        fc=fcurve_z(ob)
        if fc:
            for key in fc.keyframe_points:key.co.y+=shift
            fc.update()
        else:ob.location.z+=shift
    S.frame_set(1)
    p=arr[1:-2]
    assert len(p)==S.frame_end
    np.savetxt(DOCS/'camera.csv',np.column_stack([np.arange(1,len(p)+1),np.arange(len(p))/24,p]),
               delimiter=',',header='frame,seconds,x,y,z,yaw,down,lens,bank',comments='',fmt='%.6f')
    return p

def banners():
    from core import Batch,mat
    fabric=mat('鼎新 · 标语印花','ba1e21',.78)
    tree=fabric.node_tree
    shader=tree.nodes['Principled BSDF']
    img=tree.nodes.new('ShaderNodeTexImage')
    img.location=(-640,165)
    img.image=bpy.data.images.load(str(ROOT/'assets/dingxin_banner.png'))
    img.image.colorspace_settings.name='Non-Color'
    ramp=tree.nodes.new('ShaderNodeValToRGB')
    ramp.location=(-346,165)
    ramp.color_ramp.elements[0].color=(.525,.0125,.020,1.)
    ramp.color_ramp.elements[1].color=(.981,.944,.835,1.)
    tree.links.new(img.outputs[0],ramp.inputs[0])
    tree.links.new(ramp.outputs[0],shader.inputs['Base Color'])
    banner=Batch('鼎新 · 南北横幅印字')
    for s in (-1,1):
        banner.face([(s*x,213-s*31.151,terrace.CREST+13.263+z)
                     for x,z in [(-12.71,-.6325),(12.71,-.6325),(12.71,.6325),(-12.71,.6325)]],fabric)
    ob=banner.finish()
    uv=ob.data.uv_layers.new(name='印花')
    uv.data.foreach_set('uv',np.tile(np.array([0,0,1,0,1,1,0,1],'f'),2))
    bpy.context.view_layer.update()

def water():
    from core import Batch,mat
    from east import world,A
    liquid=bpy.data.materials['微澜 · 东北偏东风']
    # The game draws this surface in cascade.gd. Mirror its section profile
    # in world coordinates so the sheet drops to the lower basin and passes
    # beneath the bridge. Its normal texture already has animated offsets.
    stations=[(-16.+i*.45,.944,0.) for i in range(37)]
    stations += [(.2+.78*t,.944-.782*t*t,t) for t in np.arange(1,26)/25.]
    stations += [(1.+i*.32,.131+.034*np.exp(-.53*i*.32),1.) for i in range(1,75)]
    vertices=[]
    faces=[]
    for j,(s,h,t) in enumerate(stations):
        fold=sin(pi*t)
        for i,x in enumerate(np.linspace(-4.38,4.38,49)):
            ripple=.097*sin(x*2.1)+.05*sin(x*4.9)
            y=s+ripple*fold
            z=h+(.046*sin(x*4.1)+.031*cos(x*7.11))*fold
            vertices.append((61+x,633+y,z))
            k=len(vertices)-1
            if i and j:faces.append((k-50,k-49,k,k-1))
    # Stretch the noise along the flow, then advance its coordinate field
    # upstream. The stationary crest has a streaked translucent falling face.
    from core import node
    from environment import animate,linear
    flow=mat('清湖桥 · 溢流','467677',.157,noise='e8f6ee',scale=2.4,bump=.019)
    nt=flow.node_tree
    shader=nt.nodes['Principled BSDF']
    shader.inputs['Transmission Weight'].default_value=.18
    shader.inputs['IOR'].default_value=1.333
    noise=next(n for n in nt.nodes if n.type=='TEX_NOISE')
    coord=noise.inputs[0].links[0].from_socket
    coord.node.location=(-1590,80)
    offset=node(nt,'ShaderNodeVectorMath',-1320,80)
    offset.operation='ADD'
    nt.links.new(coord,offset.inputs[0])
    animate(offset.inputs[1],(0,0,0),(0,-72.,236.))
    linear(nt)
    stretch=node(nt,'ShaderNodeVectorMath',-1050,80)
    stretch.operation='MULTIPLY'
    stretch.inputs[1].default_value=(5.3,1.8,1.5)
    nt.links.new(offset.outputs[0],stretch.inputs[0])
    nt.links.new(stretch.outputs[0],noise.inputs[0])
    ids=np.zeros(len(faces),'i')
    ids[36*48:62*48]=1
    mesh=geometry('清湖桥 · 北池跌水',vertices,faces,[liquid,flow],ids=ids,smooth=True)
    ob=bpy.data.objects.new(mesh.name,mesh)
    S.collection.objects.link(ob)
    mist=mat('喷泉 · 水珠与溅沫','d3e5e9',.105)
    p=mist.node_tree.nodes['Principled BSDF']
    p.inputs['Transmission Weight'].default_value=.59
    p.inputs['IOR'].default_value=1.333
    rng=random.Random(231906)
    foam=Batch('清湖桥 · 跌水飞沫')
    for i in range(650):
        r=rng.uniform(.012,.046)
        foam.ball(rng.uniform(56.89,65.11),rng.uniform(634.,634.77),.171+rng.random()**3*.22,
                  r,r,r*1.6,mist,5,3)
    foam.finish()
    # Grouped pressure animation preserves the position of each bronze
    # nozzle. The reference game uses 1, 8, 24 and 80 jets respectively.
    for ring,(radius,count,reach,head,width) in enumerate(
            [(0.,1,.82,10.2,.061),(1.8,8,.95,5.82,.034),(5.49,24,.45,3.97,.031),
             (10.16,80,-2.77,1.51,.021)]):
        jets=Batch('五月花 · 水柱 %d'%ring)
        for j in range(count):
            a=2*pi*j/count
            height=head*rng.uniform(.925,1.05)
            def point(t):
                r=radius+reach*t
                return (cos(a)*r-.33*t*t,sin(a)*r-.13*t*t,4*t*(1-t)*height)
            for k in range(22):
                t=k/22.
                r=width*(1+.92*sin(pi*t))
                jets.tube(point(t),point((k+1)/22.),r,mist,6,r*.96)
                if k<5:continue
                x,y,z=point(rng.uniform(.4,.997))
                rad=rng.uniform(.012,.034)
                jets.ball(x+rng.uniform(-.23,.21),y+rng.uniform(-.23,.21),z,rad,rad,rad*1.89,mist,5,3)
        obj=jets.finish()
        obj.location=world(0.,0.,.265)
        obj.rotation_euler.z=A
        for frame in range(-10,S.frame_end+15,7):
            t=frame/24.
            obj.scale.z=.76+.17*cos(t*.79+ring*1.25)+.067*sin(t*1.78-ring*3.)
            obj.keyframe_insert('scale',index=2,frame=frame)
    S.frame_set(1)
    bpy.context.view_layer.update()

def surface_materials():
    # The shared geometry builder creates fresh Batch material slots.
    # Reconnect the detailed, mapped source materials where the names match.
    for name in ('草甸 • 羊茅','修剪的草地','火烧花岗岩','红陶步道','柏油细骨料','烧结红砖','白蜡树皮'):
        target=bpy.data.materials.get(name)
        if not target:continue
        for m in list(bpy.data.materials):
            if m.name.startswith(name+'.') and m.name[-3:].isdigit():
                m.user_remap(target)
    # Staggered 1.17 m granite courses on the new Dingxin plaza and drive.
    for mat in bpy.data.materials:
        if not mat.name.startswith(('广场 · 鼎新浅灰铺地','火烧花岗岩 · 防滑车面')):continue
        tree=mat.node_tree
        base=tree.nodes['Principled BSDF']
        geo=tree.nodes.new('ShaderNodeNewGeometry')
        geo.location=(-890,-525)
        tile=tree.nodes.new('ShaderNodeTexBrick')
        tile.location=(-610,-515)
        tile.inputs['Scale'].default_value=1.
        for name,value in [('Mortar Size',.006),('Mortar Smooth',.002),('Brick Width',1.17),('Row Height',.59)]:
            tile.inputs[name].default_value=value
        tree.links.new(geo.outputs[0],tile.inputs[0])
        mix=tree.nodes.new('ShaderNodeMixRGB')
        mix.location=(-260,380)
        mix.inputs[2].default_value=(.185,.163,.129,1.)
        tree.links.new(base.inputs[0].links[0].from_socket,mix.inputs[1])
        tree.links.new(tile.outputs['Fac'],mix.inputs[0])
        tree.links.new(mix.outputs[0],base.inputs[0])


def wire_mesh():
    """Give the game fence panels a real diamond pattern in Cycles. The
    parametric UVs are metres in each bay, rotated 45 degrees. Past 36 m,
    blend toward mean strand coverage to prevent flicker in the flight."""
    mesh=bpy.data.objects['运动场 · 包塑网、钢柱和斜撑'].data
    tex=mesh.uv_layers.new(name='菱形编织 · 米')
    uv=np.zeros((len(mesh.loops),2),'f')
    grille=next(m for m in mesh.materials if m.name.startswith('球场 · 包塑菱网'))
    for face in mesh.polygons:
        if mesh.materials[face.material_index]!=grille:continue
        p=np.array([mesh.vertices[i].co[:] for i in face.vertices])
        axis=p[1,:2]-p[0,:2]
        d=(p[:,:2]-p[0,:2])@(axis/np.linalg.norm(axis))
        z=p[:,2]-p[0,2]
        uv[list(face.loop_indices)]=np.stack((d+z,d-z),1)/.097
    tex.data.foreach_set('uv',uv.ravel())
    tree=grille.node_tree
    def maths(op,x,y,a,b=None):
        n=tree.nodes.new('ShaderNodeMath')
        n.location=(x,y)
        n.operation=op
        tree.links.new(a,n.inputs[0])
        if isinstance(b,float):n.inputs[1].default_value=b
        elif b is not None:tree.links.new(b,n.inputs[1])
        return n.outputs[0]
    uvnode=tree.nodes.new('ShaderNodeTexCoord')
    uvnode.location=(-1360,530)
    sep=tree.nodes.new('ShaderNodeSeparateXYZ')
    sep.location=(-1150,540)
    tree.links.new(uvnode.outputs['UV'],sep.inputs[0])
    bands=[]
    for i in (0,1):
        y=605-192*i
        phase=maths('FRACT',-940,y,sep.outputs[i])
        bands.append(maths('LESS_THAN',-735,y,phase,.044))
    mask=maths('MAXIMUM',-525,532,*bands)
    view=tree.nodes.new('ShaderNodeCameraData')
    view.location=(-947,920)
    fade=tree.nodes.new('ShaderNodeMapRange')
    fade.location=(-734,926)
    fade.inputs['From Min'].default_value=12.
    fade.inputs['From Max'].default_value=36.
    fade.inputs['To Min'].default_value=1.
    fade.inputs['To Max'].default_value=0.
    tree.links.new(view.outputs['View Distance'],fade.inputs['Value'])
    edge=maths('SUBTRACT',-328,583,mask,.086)
    coverage=maths('ADD',52,739,maths('MULTIPLY',-130,693,edge,fade.outputs[0]),.086)
    glass=tree.nodes.new('ShaderNodeBsdfTransparent')
    glass.location=(30,469)
    mix=tree.nodes.new('ShaderNodeMixShader')
    mix.location=(355,390)
    tree.links.new(coverage,mix.inputs[0])
    tree.links.new(glass.outputs[0],mix.inputs[1])
    tree.links.new(tree.nodes['Principled BSDF'].outputs[0],mix.inputs[2])
    tree.nodes['Material Output'].location=(590,390)
    tree.links.new(mix.outputs[0],tree.nodes['Material Output'].inputs[0])

def organize():
    group=bpy.data.collections.new('16 · 1.8 路网、门庭、树园与题名')
    S.collection.children.link(group)
    for o in list(S.collection.objects):
        group.objects.link(o)
        S.collection.objects.unlink(o)
    S['jlu_revision']='1.8'
    S['jlu_base_commit']='3dbeddd928273eebe1508e1c208535146ab0057a'
    info=bpy.data.texts['00 • 使用说明.txt']
    info.from_string(info.as_string().replace('中文均为几何字形','楼名转为几何，横幅使用独立贴图')+'\n\n1.8　地标、路网、门厅与宿舍题字使用游戏同版几何。新的分区网格在集合 16，已随地形修正摄影机高度。\n详见 docs/Revision18.md。')
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.view_layer.update()
    for im in bpy.data.images:
        if im.source=='FILE':
            name=Path(im.filepath).name
            assert (ROOT/'assets'/name).is_file(),name
            im.filepath_raw='//assets/'+name
    assert not list(bpy.data.fonts)

def clearance(path):
    best=(1e5,0,'')
    hits=0
    S.frame_set(1)
    graph=bpy.context.evaluated_depsgraph_get()
    for o in S.objects:
        if o.type!='MESH' or o.name.startswith(('校园人物','树 · ','篮球 ·','足球 ·','五月花 · 水柱','五星红旗','蓝旗')):continue
        bounds=np.array([tuple(o.matrix_world@Vector(v)) for v in o.bound_box])
        lo,hi=bounds.min(0),bounds.max(0)
        mask=np.all((lo-10<path[:,:3])&(path[:,:3]<hi+10),axis=1)
        if not mask.any():continue
        inv=o.matrix_world.inverted_safe()
        tree=BVHTree.FromObject(o,graph)
        for i in np.flatnonzero(mask):
            pt=Vector(path[i,:3])
            q=tree.find_nearest(inv@pt,14)[0]
            if q is None:continue
            distance=(o.matrix_world@q-pt).length
            if distance<best[0]:best=(distance,int(i+1),o.name)
            if distance<.44:hits+=1
    note('Static path clearance',best,hits)
    assert not hits,best
    return [round(best[0],3),*best[1:]]

def check_canopies(path):
    # Preserve the original per-tree clearance envelope. This is a fast
    # conservative check for tree placement along the photographed route.
    trees=np.array([(*o.location,o.scale.z) for o in S.objects if o.name.startswith('树 · ')])
    x,y,z,r=trees.T
    margin=np.inf
    for i in range(0,len(path),96):
        px,py,pz=path[i:i+96,:3].T[:,:,None]
        dist=np.sqrt((px-x)**2+(py-y)**2+np.maximum(pz-z-9.8*r,0.)**2)
        margin=min(margin,float((dist-3.5*r).min()))
    assert margin>1.2,margin
    return round(margin,3)

def game_sources():
    import scene17
    scripts=['scene17','signs','court_layout','weibei','paving17','streets17','terrace','finishes18']
    if 'ground24' in scene17.REVISIONS:scripts.append('streets24')
    if 'garden25' in scene17.REVISIONS:scripts.extend(('garden25','beiyuan25','yifu25'))
    if (GAME/'tools/paving26.py').is_file():
        scripts.extend(('plots26','paving26','roads26'))
    if (GAME/'tools/perimeter27.py').is_file():
        scripts.extend(('perimeter27','sites27','siteplan27','nanyuan27','joints27','aprons27'))
    files=['tools/'+s+'.py' for s in scripts+['align_'+k for k in scene17.REVISIONS]]
    files+=['game/world/land.jlu','game/world/insc.jpg','tools/nature/trees.raw',
            'game/street/willows.txt','tools/typeface/MaShanZheng-Regular.ttf']
    return {f:hashlib.sha256((GAME/f).read_bytes()).hexdigest() for f in sorted(files)}

def save(path,relocated):
    nearest=clearance(path)
    report={
        'revision':'1.8','blender':bpy.app.version_string,
        'base_commit':S['jlu_base_commit'],'objects':len(S.objects),'meshes':len(bpy.data.meshes),
        'unique_mesh_polygons':sum(len(m.polygons) for m in bpy.data.meshes),
        'trees':sum(o.name.startswith('树 · ') for o in S.objects),
        'relocated_trees':relocated,'canopy_envelope_margin_m':check_canopies(path),
        'static_mesh_nearest_metres_frame_object':nearest,
        'static_hits_under_44cm':0,'frames':len(path),'fps':S.render.fps,
        'max_speed_m_s':float(np.max(np.linalg.norm(np.diff(path[:,:3],axis=0),axis=1))*24),
        'max_heading_deg_s':float(np.max(np.abs(np.diff(path[:,3])))*24),
        'groups':{g.name:len(g.objects) for g in S.collection.children},
        'external_images':sorted([Path(im.filepath).name for im in bpy.data.images if im.source=='FILE']),
        'grade':{'crest_m':terrace.CREST,'court_m':terrace.COURT,'risers_per_entry':terrace.COUNT},
        'game_source_sha256':game_sources(),
        'tree_layout_sha256':hashlib.sha256((ROOT/'assets/trees17.raw').read_bytes()).hexdigest(),
    }
    assert len(report['external_images'])==25,report['external_images']
    (DOCS/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    bpy.context.preferences.filepaths.save_version=0
    S.frame_set(1)
    target=OUT/'JLU.blend'
    assert target.resolve()!=Path(bpy.data.filepath).resolve()
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=False,relative_remap=False)
    note('Saved',report['objects'],'objects and',report['unique_mesh_polygons'],'polygons')

def run():
    global terrace
    import scene17,terrace
    S.frame_set(1)
    DOCS.mkdir(exist_ok=True,parents=True)
    scene17.apply(GAME)
    note('Shared recipe complete')
    land=terrain()
    buildings()
    moved=trees(land)
    path=path_and_cast()
    banners()
    water()
    surface_materials()
    import finishing
    finishing.apply(ROOT/"assets")
    wire_mesh()
    organize()
    save(path,moved)

if __name__=='__main__':
    run()
