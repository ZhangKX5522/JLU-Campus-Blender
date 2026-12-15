"""Optional Cycles still presets. Load an unmodified 2.x project for each run."""
from math import cos, sin, pi, radians
from random import Random
import os

import bpy
import bmesh
from mathutils import Vector

SCENE=bpy.context.scene


def add(tree,kind,x,y):
    node=tree.nodes.new('ShaderNode'+kind)
    node.location=(x,y)
    return node


def sky(season):
    # Measured from local +X toward +Y in the project's rotated frame.
    az,alt,energy,tint,brightness={
        'spring':(151.,21.,4.85,(1.,.82,.67),.28),
        'autumn':(28.,15.,4.55,(1.,.654,.33),.24),
        'winter':(97.,18.,3.97,(1.,.87,.76),.31)
    }[season]
    az,alt=radians(az),radians(alt)
    sun=next(o for o in SCENE.objects if o.type=='LIGHT' and o.data.type=='SUN')
    sun.animation_data_clear()
    sun.rotation_euler=Vector((cos(az)*cos(alt),sin(az)*cos(alt),sin(alt))).to_track_quat('Z','Y').to_euler()
    sun.data.energy=energy
    sun.data.color=tint
    env=SCENE.world.node_tree
    atmosphere=add(env,'TexSky',-35,560)
    atmosphere.sky_type='MULTIPLE_SCATTERING'
    atmosphere.sun_disc=False
    atmosphere.sun_elevation=alt
    atmosphere.sun_rotation=pi*.5-az
    atmosphere.air_density=1.12
    atmosphere.aerosol_density=1.85 if season=='spring' else .8
    bg=env.nodes['Background']
    bg.inputs['Strength'].default_value=brightness
    env.links.new(atmosphere.outputs[0],bg.inputs['Color'])


def simple(name,color,roughness=.68):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.diffuse_color=(*color,1.)
    bs=mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=(*color,1.)
    bs.inputs['Roughness'].default_value=roughness
    return mat


def spring():
    # Preserve unmodified full-size native trees including poplars and
    # willows. Only the 23 new orchard instances get blossom clusters.
    rng=Random(5822)
    palette=[simple('春 · 桃花',rgb) for rgb in
             [(1.,.74,.72),(1.,.49,.59),(.93,.288,.432),(.71,.142,.243)]]
    blooms={}
    for tree in [o for o in SCENE.objects if o.get('campus_orchard')]:
        src=tree.data
        if src not in blooms:
            copy=src.copy()
            bm=bmesh.new()
            bm.from_mesh(copy)
            # The opaque shadow proxies inside a summer crown read as giant
            # petals when tinted pink. Only keep the individual leaf planes.
            core=[v for v in bm.verts if len(v.link_faces)>1 and v.link_faces[0].material_index]
            bmesh.ops.delete(bm,geom=core,context='VERTS')
            targets=[f.calc_center_median() for f in bm.faces if f.material_index and
                     len(f.verts)==4 and .008<f.calc_area()<.069]
            tips=rng.sample(targets,min(len(targets),1640))
            assert len(tips)>1100
            # Retain the original leaf geometry in the lightest spring green.
            # The upper crown opens first, the lower canopy shows new leaves.
            for i in range(1,len(copy.materials)):
                if i%3:copy.materials[i]=palette[(i+1)%3]
            offset=len(copy.materials)
            for mat in palette:copy.materials.append(mat)
            for p in tips:
                axis=Vector((rng.uniform(-1.,1.),rng.uniform(-1.,1.),rng.uniform(.08,1.))).normalized()
                ux=axis.orthogonal().normalized()*rng.uniform(.065,.111)
                uy=axis.cross(ux)
                centre=bm.verts.new(p)
                for k in range(5):
                    angle=2*pi*k/5
                    u=cos(angle)*ux+sin(angle)*uy
                    v=axis.cross(u)
                    a=bm.verts.new(p+.75*u-.39*v)
                    b=bm.verts.new(p+1.23*u+.042*axis)
                    c=bm.verts.new(p+.75*u+.39*v)
                    bm.faces.new((centre,a,b,c)).material_index=offset+rng.randrange(4)
            bm.to_mesh(copy)
            bm.free()
            copy.update()
            blooms[src]=copy
        tree.data=blooms[src]
    assert len(blooms)==2


def autumn():
    # Original trees use object-random ramps for variation. Retint both
    # ends of each ramp, preserving dark undersides and sunlit transmission.
    for mat in bpy.data.materials:
        if not mat.name.startswith('叶脉 · '):continue
        name=mat.name.split(' · ')[1]
        if len(name)!=6 or any(c not in '0123456789abcdef' for c in name):continue
        ramp=next(n for n in mat.node_tree.nodes if n.type=='VALTORGB')
        c=mat.diffuse_color
        value=min(1.,.26+1.5*c[1]+.67*c[0])
        ramp.color_ramp.elements[0].color=(value*.65,value*.114,value*.018,1.)
        ramp.color_ramp.elements[1].color=(value,value*.718,value*.055,1.)
        trans=next(n for n in mat.node_tree.nodes if n.type=='BSDF_TRANSLUCENT')
        trans.inputs[0].default_value=(value,value*.47,value*.07,1.)


def snow_layer():
    # The geometric normal prevents snow collecting on vertical walls.
    # Discontinuous deposits near sloping edges are world-space, not UV seams.
    g=bpy.data.node_groups.new('冬 · 朝上积雪','ShaderNodeTree')
    g.interface.new_socket(name='Base',in_out='INPUT',socket_type='NodeSocketShader')
    g.interface.new_socket(name='Finish',in_out='OUTPUT',socket_type='NodeSocketShader')
    start=g.nodes.new('NodeGroupInput')
    start.location=(-125,240)
    out=g.nodes.new('NodeGroupOutput')
    out.location=(560,60)
    geo=add(g,'NewGeometry',-1140,130)
    noise=add(g,'TexNoise',-940,-175)
    noise.inputs['Scale'].default_value=4.1
    noise.inputs['Detail'].default_value=4.8
    g.links.new(geo.outputs['Position'],noise.inputs[0])
    split=add(g,'SeparateXYZ',-908,168)
    g.links.new(geo.outputs['True Normal'],split.inputs[0])
    amount=add(g,'Math',-646,116)
    amount.operation='MULTIPLY_ADD'
    g.links.new(noise.outputs['Fac'],amount.inputs[0])
    amount.inputs[1].default_value=.455
    g.links.new(split.outputs['Z'],amount.inputs[2])
    ramp=add(g,'MapRange',-414,140)
    ramp.interpolation_type='SMOOTHERSTEP'
    ramp.inputs['From Min'].default_value=.793
    ramp.inputs['From Max'].default_value=1.15
    g.links.new(amount.outputs[0],ramp.inputs['Value'])
    bump=add(g,'Bump',-439,-248)
    bump.inputs['Strength'].default_value=.42
    bump.inputs['Distance'].default_value=.028
    g.links.new(noise.outputs['Fac'],bump.inputs['Height'])
    snow=add(g,'BsdfPrincipled',-114,-88)
    snow.inputs['Base Color'].default_value=(.76,.82,.91,1.)
    snow.inputs['Roughness'].default_value=.88
    g.links.new(bump.outputs[0],snow.inputs['Normal'])
    mix=add(g,'MixShader',283,69)
    for i,socket in enumerate([ramp.outputs[0],start.outputs[0],snow.outputs[0]]):
        g.links.new(socket,mix.inputs[i])
    g.links.new(mix.outputs[0],out.inputs[0])
    return g


def winter():
    for obj in SCENE.objects:
        if obj.name.startswith(('五月花 · 水柱','清湖桥 · 跌水飞沫','草叶 · 低空')):
            obj.hide_render=obj.hide_viewport=True
        if obj.name.endswith(' · 风浪位移'):
            for modifier in obj.modifiers:
                modifier.show_viewport=modifier.show_render=False
    # Prune the shared deciduous meshes once, retaining trunks and twigs.
    # Keep the north gate evergreens on an independent mesh.
    evergreen={}
    for obj in SCENE.objects:
        x,y,_=obj.location
        if obj.name.startswith('树 · ') and -851.<x< -799. and 580.<y<621. and obj.data.name.startswith(('乔木 · 00','乔木 · 01','乔木 · 03')):
            if obj.data not in evergreen:
                tree=obj.data.copy()
                tree.name='北门 · 冬青枝冠'
                evergreen[obj.data]=tree
            obj.data=evergreen[obj.data]
    for mesh in list(bpy.data.meshes):
        if not mesh.name.startswith(('乔木 · ','鼎新 · 细叶乔木')):continue
        bm=bmesh.new()
        bm.from_mesh(mesh)
        leaves=[f for f in bm.faces if mesh.materials[f.material_index].name.startswith('叶脉')]
        bmesh.ops.delete(bm,geom=leaves,context='FACES')
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
    # Bare planting beds after the annuals have been removed. Keep dormant
    # stems at the shoreline, and let snow collect on the larger shrubs.
    annuals=('金盏菊','矮牵牛','一串红','百日菊','鼠尾草','花序 · 夏红','南湖花瓣',
             '五月花 · 夏花','五月花 · 暖红花','晨园 · 花瓣','中心馆 · 深红夏花')
    for mesh in list(bpy.data.meshes):
        ids={i for i,m in enumerate(mesh.materials) if m.name.startswith(annuals)}
        if not ids:continue
        bm=bmesh.new()
        bm.from_mesh(mesh)
        flowers=[f for f in bm.faces if f.material_index in ids]
        bmesh.ops.delete(bm,geom=flowers,context='FACES')
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
    stems=simple('冬 · 干芦',(.261,.177,.096),.84)
    for mat in list(bpy.data.materials):
        if mat.name.startswith(('苇 ','叶脉 · 晏湖','叶脉 · 清湖岸')):
            mat.user_remap(stems)
    frost=snow_layer()
    ice=simple('冬 · 湖冰',(.248,.414,.495),.236)
    t=ice.node_tree
    noise=add(t,'TexNoise',-882,50)
    geo=add(t,'NewGeometry',-1080,87)
    noise.inputs['Scale'].default_value=.29
    noise.inputs['Detail'].default_value=6.
    t.links.new(geo.outputs['Position'],noise.inputs[0])
    ramp=add(t,'ValToRGB',-547,327)
    for item,pos,c in zip(ramp.color_ramp.elements,(.394,.646),
                          [(.103,.194,.263,1.),(.72,.795,.884,1.)]):
        item.position=pos
        item.color=c
    t.links.new(noise.outputs['Fac'],ramp.inputs[0])
    bs=t.nodes['Principled BSDF']
    bs.inputs['IOR'].default_value=1.31
    t.links.new(ramp.outputs[0],bs.inputs['Base Color'])
    t.links.new(noise.outputs['Fac'],bs.inputs['Roughness'])
    for name in ['微澜 · 东北偏东风','清湖桥 · 溢流']:
        bpy.data.materials[name].user_remap(ice)
    for mat in list(bpy.data.materials):
        name=mat.name
        if name.startswith(('柏油','道路标线','交通黄','沥青路')):continue
        if not any(k in name for k in [
            '立面 · 花岗石','立面 · 分缝','立面 · 退缝','地胶','草皮','草地','羊茅','石材','大理石','花岗岩','砂岩','灰石','压顶','屋面',
            '屋顶','防水','卷材','石帽','檐口','油松针簇','铺','透水','踏面','步道','蓝瓦',
            '跑道','橡胶','红陶','水泥','暖白膜','地坪','绿篱','黄杨','栈道','五色草']):continue
        tree=mat.node_tree
        if tree is None:continue
        out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
        base=out.inputs['Surface'].links[0].from_socket
        new=tree.nodes.new('ShaderNodeGroup')
        new.node_tree=frost
        new.location=out.location.copy()
        out.location.x+=220
        tree.links.new(base,new.inputs[0])
        tree.links.new(new.outputs[0],out.inputs['Surface'])
    assert frost.users>50 and ice.users>2


def apply(season):
    if SCENE.get('jlu_revision') not in ('2.0','2.2','2.3','2.4','2.5','2.6','2.7') or SCENE.get('jlu_season'):
        raise ValueError('Load a fresh JLU Campus 2.x file for each preset')
    if season!='summer':
        sky(season)
        {'spring':spring,'autumn':autumn,'winter':winter}[season]()
    SCENE['jlu_season']=season
    bpy.context.view_layer.update()
    for tree in [SCENE.world.node_tree]+[m.node_tree for m in bpy.data.materials if m.node_tree]:
        assert all(link.is_valid for link in tree.links),tree.name
    print('JLU Campus | Cycles preset',season,flush=True)


if __name__=='__main__':
    apply(os.environ.get('JLU_SEASON','summer').lower())
