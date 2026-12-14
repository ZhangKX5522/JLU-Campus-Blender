"""Map tileable photogrammetry to the original and new campus materials.

The stone, render, wood and concrete surfaces are all modelled in metres.
Use box projection, including on the returns and jambs of curved buildings.
"""
from pathlib import Path
import bpy

def apply(assets):
    from finishes18 import finish, SCANS
    library={}
    for kind,base in SCANS.items():
        for channel in ('diff','nor_gl','rough'):
            p=assets/f'{base}_{channel}_1k.jpg'
            image=bpy.data.images.load(str(p),check_existing=True)
            if channel!='diff':image.colorspace_settings.name='Non-Color'
            library[kind,channel]=image
    # A single reusable shader group for each stone, plaster, concrete
    # and timber finish. Existing BSDF colours and mottling are preserved.
    groups={}
    for kind,name in SCANS.items():
        t=bpy.data.node_groups.new('1.8 · '+name,'ShaderNodeTree')
        for key,mode,dtype in [('Tint','INPUT','Color'),('Surface','OUTPUT','Color'),('Grain','OUTPUT','Vector'),('Finish','OUTPUT','Float')]:
            t.interface.new_socket(name=key,in_out=mode,socket_type='NodeSocket'+dtype)
        def new(type,x,y):
            n=t.nodes.new(type);n.location=x,y
            return n
        link=t.links.new
        src=new('NodeGroupInput',-250,610)
        out=new('NodeGroupOutput',590,225)
        pos=new('ShaderNodeNewGeometry',-1110,150)
        scale=new('ShaderNodeVectorMath',-920,120)
        scale.operation='MULTIPLY'
        scale.inputs[1].default_value={12:(1/2.46,1/2.46,1/1.5),25:(.57,.57,.57),26:(.32,.32,.32),27:(.38,.38,.53)}[kind]
        link(pos.outputs[0],scale.inputs[0])
        tex=[]
        for i,channel in enumerate(('diff','nor_gl','rough')):
            node=new('ShaderNodeTexImage',-670,440-i*360)
            node.image=library[kind,channel]
            node.projection='BOX'
            node.projection_blend=.08
            link(scale.outputs[0],node.inputs[0])
            tex.append(node)
        adjust=new('ShaderNodeMapRange',-264,420)
        adjust.inputs['From Min'].default_value=.015
        adjust.inputs['From Max'].default_value={12:.236,25:.49,26:.335,27:.207}[kind]
        adjust.inputs['To Min'].default_value=.53
        adjust.inputs['To Max'].default_value=1.43
        link(tex[0].outputs[0],adjust.inputs['Value'])
        multiply=new('ShaderNodeMixRGB',77,475)
        multiply.blend_type='MULTIPLY'
        multiply.inputs[0].default_value=.66
        link(src.outputs[0],multiply.inputs[1]);link(adjust.outputs[0],multiply.inputs[2])
        link(multiply.outputs[0],out.inputs[0])
        # Derive the box-projected bump in world space. Never interpret a
        # texture-space tangent relative to an absent UV layer.
        fine=new('ShaderNodeSeparateColor',-257,23)
        link(tex[1].outputs[0],fine.inputs[0])
        bump=new('ShaderNodeBump',87,56)
        bump.inputs['Strength'].default_value=.28
        bump.inputs['Distance'].default_value=.002
        link(fine.outputs[2],bump.inputs['Height'])
        coarse=new('ShaderNodeBump',327,110)
        coarse.inputs['Strength'].default_value=.37
        coarse.inputs['Distance'].default_value=.0048
        link(bump.outputs[0],coarse.inputs['Normal']);link(tex[0].outputs[0],coarse.inputs['Height'])
        link(coarse.outputs[0],out.inputs[1])
        rough=new('ShaderNodeMapRange',78,-213)
        rough.inputs['To Min'].default_value=.34
        rough.inputs['To Max'].default_value=.91
        link(tex[2].outputs[0],rough.inputs[0]);link(rough.outputs[0],out.inputs[2])
        groups[kind]=t
    counts={k:0 for k in groups}
    for material in bpy.data.materials:
        kind=finish(material.name)
        if not kind and material.name.startswith('北清湖 · 横铺防腐木'):kind=27
        if kind not in groups or not material.users or not material.node_tree:continue
        t=material.node_tree
        bsdf=t.nodes.get('Principled BSDF')
        if not bsdf:continue
        n=t.nodes.new('ShaderNodeGroup')
        n.node_tree=groups[kind]
        n.location=bsdf.location.x-246,bsdf.location.y+354
        n.width=209
        base=bsdf.inputs['Base Color']
        n.inputs[0].default_value=base.default_value
        if base.is_linked:t.links.new(base.links[0].from_socket,n.inputs[0])
        for i,key in enumerate(('Base Color','Normal','Roughness')):
            t.links.new(n.outputs[i],bsdf.inputs[key])
        counts[kind]+=1
    assert min(counts.values())>0,counts
    print('1.8 photographic finishes',counts,flush=True)
    return counts
