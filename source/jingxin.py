"""吉林大学 · 敬信楼 / JLU Jingxin Teaching Building
An original external massing & facade reconstruction. Layout traced visually
from the JLU campus map, north entrance from JLU News' autumn campus image.
Origin: 284,646 in the project satellite reference, design metres, local -Y north.
"""
import bpy
import math
import random

def build():
    rng = random.Random(15121996)
    materials=[]
    def material(name,code,r=.65,m=0,spec=.32):
        ma=bpy.data.materials.new('JX | '+name)
        ma.use_nodes=True
        c=tuple((int(code[k:k+2],16)/255)**2.2 for k in (0,2,4))+(1.,)
        ma.diffuse_color=c
        ma.roughness=r
        ma.metallic=m
        shader=ma.node_tree.nodes.get('Principled BSDF')
        for key,val in [('Base Color',c),('Metallic',m),('Roughness',r),('Specular IOR Level',spec)]:
            if shader.inputs.get(key):shader.inputs[key].default_value=val
        materials.append(ma)
        return len(materials)-1
    cream=material('暖灰石材','d4c7ac')
    band=material('奶白色压顶','e3d7bf')
    sill=material('砂岩线脚','bfac93')
    red=material('红色陶砖','a55340',.82)
    reds=[red,red,red,material('窑变红砖','9c4b3a',.73),material('赭色陶砖','ac5944',.81)]
    slate=material('勒脚花岗岩','857c73')
    ledge=material('影缝','706457')
    roof=material('防水层','a19d94',.87)
    roofline=material('防水搭接','8a8983',.89)
    steel=material('银灰金属','bdbdb6',.35,.48)
    blue=material('蓝色金属屋面','4679a2',.45,.24)
    rib=material('金属屋肋','7392ac',.4,.28)
    frame=material('窗框','343940',.4,.26)
    glass=[material('窗玻璃 '+str(i),color,.17,.40,.42)
           for i,color in enumerate(('32414c','374957','415568','293947','394e5c','435769','4f6068','687375'))]
    gold=material('鎏金楼名','f7c55b',.28,.53)
    accent=material('门套红石','753c2f',.55)
    # Surface variation is in model-space metres. Joining or transforming
    # the landmark does not require external textures or world-position UVs.
    def masonry(index,brick=True):
        ma=materials[index]; tree=ma.node_tree
        def node(kind,x,y):
            nd=tree.nodes.new(kind);nd.location=x,y
            return nd
        def link(a,b):tree.links.new(a,b)
        inp=node('ShaderNodeTexCoord',-1100,80)
        xyz=node('ShaderNodeSeparateXYZ',-900,80)
        blend=node('ShaderNodeMath',-730,150);blend.operation='ADD'
        coords=node('ShaderNodeCombineXYZ',-555,60)
        link(inp.outputs['Object'],xyz.inputs[0])
        link(xyz.outputs[0],blend.inputs[0]);link(xyz.outputs[1],blend.inputs[1])
        link(blend.outputs[0],coords.inputs[0]);link(xyz.outputs[2],coords.inputs[1])
        tiles=node('ShaderNodeTexBrick',-345,95)
        link(coords.outputs[0],tiles.inputs['Vector'])
        c=tuple(ma.diffuse_color[:3])
        def tint(k):return tuple(v*k for v in c)+(1.,)
        tiles.inputs['Scale'].default_value=1.
        tiles.inputs['Color1'].default_value=tint(.86 if brick else .96)
        tiles.inputs['Color2'].default_value=tint(1.12 if brick else 1.04)
        tiles.inputs['Mortar'].default_value=(.377,.142,.079,1) if brick else tint(.78)
        tiles.inputs['Mortar Size'].default_value=.004 if brick else .007
        tiles.inputs['Mortar Smooth'].default_value=.015 if brick else .018
        tiles.inputs['Brick Width'].default_value=.29 if brick else 1.05
        tiles.inputs['Row Height'].default_value=.112 if brick else .545
        tiles.offset=.5 if brick else 0.
        link(tiles.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color'])
    for idx in sorted(set(reds)):masonry(idx)
    masonry(cream,False)
    v=[]; fs=[]; mi=[]
    def poly(points,mat):
        n=len(v)
        v.extend(points)
        fs.append(tuple(range(n,len(v))))
        mi.append(mat)
    def prism(points,z0,z1,mat,top=None):
        n=len(v); count=len(points)
        v.extend((x,y,z0) for x,y in points)
        v.extend((x,y,z1) for x,y in points)
        fs.extend([tuple(range(n+count-1,n-1,-1)),tuple(range(n+count,n+count*2))])
        mi.extend((mat,mat if top is None else top))
        for a in range(n,n+count):
            b=n+(a-n+1)%count
            fs.append((a,b,b+count,a+count))
        mi.extend([mat]*count)
    def box(x,y,z,w,d,h,mat,top=None):
        a=x-w*.5;b=x+w*.5;c=y-d*.5;e=y+d*.5
        prism([(a,c),(b,c),(b,e),(a,e)],z-h*.5,z+h*.5,mat,top)
    def wall(a,b,z,h,d,mat):
        dx,dy=b[0]-a[0],b[1]-a[1]; l=math.hypot(dx,dy)
        i=-.5*d*dy/l;j=.5*d*dx/l
        prism([(a[0]-i,a[1]-j),(b[0]-i,b[1]-j),(b[0]+i,b[1]+j),(a[0]+i,a[1]+j)],z,z+h,mat)
    def windows(a,b,z,h,count,ratio=.82,panes=3,slabs=True):
        dx,dy=b[0]-a[0],b[1]-a[1]; l=math.hypot(dx,dy)
        ux,uy=dx/l,dy/l; nx,ny=uy,-ux
        step=l/count; width=ratio*step
        def strip(start,end,out,k0,k1,material):
            x,y=a[0]+nx*out,a[1]+ny*out
            x0,y0=x+ux*start,y+uy*start; x1,y1=x+ux*end,y+uy*end
            poly([(x0,y0,k0),(x1,y1,k0),(x1,y1,k1),(x0,y0,k1)],material)
        for j in range(count):
            left=(j+.5)*step-width*.5; right=left+width
            strip(left-.055,right+.055,.036,z-.055,z+h+.085,frame)
            wind=rng.choice(glass[:6])
            for k in range(panes):
                p0=left+width*k/panes
                strip(p0+.04,p0+width/panes-.04,.061,z+.04,z+h-.045,wind if rng.random()>.26 else rng.choice(glass))
            strip(left,right,.079,z+h*.735,z+h*.735+.054,frame)
            if slabs:
                x=a[0]+ux*left; y=a[1]+uy*left
                wall((x,y),(x+ux*width,y+uy*width),z-.12,.11,.34,sill)
                wall((x-.08*ux,y-.08*uy),(x+(width+.08)*ux,y+(width+.08)*uy),z+h+.065,.11,.35,band)
    def parapet(pts,z,h=.56):
        for a,b in zip(pts,pts[1:]+pts[:1]):
            wall(a,b,z-.03,h,.29,cream)
            wall(a,b,z+h-.03,.09,.44,band)
    # Five floors over a granite plinth. Alternate masonry bands follow
    # the official map, including the upper level's uninterrupted pale datum.
    FH=3.93; base=.64; H=base+5*FH
    def classroom(x0,x1,y0,y1,count,vertical=False,openends=False):
        w=x1-x0; d=y1-y0; x=(x0+x1)/2;y=(y0+y1)/2
        box(x,y,base/2-.05,w+.17,d+.17,base+.13,slate)
        for level in range(5):
            z=base+level*FH
            mat=cream if level in (0,4) else red
            box(x,y,z+FH*.5,w,d,FH,mat)
            box(x,y,z+.13,w+.18,d+.18,.15,band if level in (1,4) else sill)
            for q in (0,1):
                if not vertical:
                    a=(x0+.76,y0) if q==0 else (x1-.76,y1)
                    b=(x1-.76,y0) if q==0 else (x0+.76,y1)
                else:
                    a=(x1,y0+.62) if q==0 else (x0,y1-.62)
                    b=(x1,y1-.62) if q==0 else (x0,y0+.62)
                windows(a,b,z+1.11,2.10,count,ratio=.76 if level in (0,4) else .68,panes=3,slabs=not vertical)
                for t in range(1,count):
                    xx=a[0]+(b[0]-a[0])*t/count
                    yy=a[1]+(b[1]-a[1])*t/count
                    if not vertical and t%3==0 and level in (1,2,3):
                        box(xx,yy,z+FH*.5,.25,.23,FH-.16,rng.choice(reds))
            if openends:
                windows((x0,y1-1.5),(x0,y1-3.7),z+.7,2.4,1,.93,2,False)
        box(x,y,H-.074,w+.24,d+.24,.20,sill,roof)
        parapet([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],H)
        if not vertical:
            for t in range(1,int(w/2.2)):
                box(x0+2.2*t,y,H+.044,.025,d-.32,.03,roofline)
            for t in (-1,1):
                box(x,y+t*(d*.25),H+.044,w-.34,.04,.03,roofline)
            for xx in (x0+.58,x1-.58):
                box(xx,y,H+.15,.52,.55,.3,steel)
            if openends:
                # Deep brick return at the east gable, with a recessed stair exit.
                box(x0-.45,y-.75,H*.5,1.03,d-2.9,H,cream)
                box(x0-.47,y-.75,base+FH*2.5,1.08,d-2.88,FH*3,red)
                for k in (1,2,3,4):
                    box(x0-.5,y-.75,base+FH*k,1.12,d-2.74,.13,band)
                box(x0-.46,y-.75,H+.32,1.18,d-2.68,.65,band)
                box(x0-.15,y1-1.52,1.36,.35,2.16,2.7,frame)
                box(x0-.22,y1-1.52,2.83,1.15,2.8,.19,steel)
    # Three long parallel teaching wings and transverse circulation link
    for y0 in (-54,-12.5,29.0):
        classroom(-89,-3.15,y0,y0+14.0,16,openends=True)
    classroom(-3.12,7.2,-39.9,43.88,15,vertical=True)
    classroom(-3.2,78,-62.2,-40.05,15)
    # Header and corner pavilion with deep reveals and narrow glazed tower
    box(13.6,-52.1,H+2.13,12.5,22.5,4.26,red,roof)
    box(13.6,-52.1,H+3.78,12.9,22.9,.75,cream,roof)
    parapet([(7.35,-63.35),(19.85,-63.35),(19.85,-40.85),(7.35,-40.85)],H+4.26,1.45)
    windows((7.35,-63.36),(19.85,-63.36),H+.86,2.45,3,.9,3)
    windows((7.35,-40.85),(7.35,-63.35),H+.8,2.35,4,.76,3)
    box(13.57,-62.78,H*.5,10.71,1.42,H,frame)
    for x in (8.15,13.58,19.07):
        box(x,-63.04,H*.5,.52,1.9,H,cream)
        box(x,-63.32,H+2,.58,1.5,4.5,band)
    for j in range(5):
        windows((8.5,-63.53),(18.6,-63.53),1.35+j*FH,2.95,2,.96,4,True)
        box(13.57,-63.28,1.05+j*FH,10.65,.43,1.05,red)
    # Splayed western end
    wing=[(78,-62.21),(114,-47.75),(95.8,-47.75),(95.8,-40.2),(78,-40.2)]
    prism(wing,.01,base+FH,cream)
    prism(wing,base+4*FH,H+.03,cream,roof)
    prism(wing,base+FH,base+4*FH,red)
    for j in range(5):
        z=base+j*FH
        wall(wing[0],wing[1],z,.17,.28,band)
        windows((78,-62.21),(100.2,-53.29),z+1.1,2.18,5,.72,3)
        windows((95.8,-40.2),(78,-40.2),z+1.1,2.18,3,.74,3)
    for a,b in zip(wing,wing[1:]):
        wall(a,b,H+.03,.58,.32,cream)
        wall(a,b,H+.61,.08,.45,band)
    # Avoid inner overhang on large wing while giving it additional paving
    for x in (30.5,69.5):
        box(x,-50,H+.21,1.9,1.6,.45,roofline)
        box(x,-50,H+.49,2.2,1.8,.13,steel)
    # Four stepped seminar halls lining West Ring Road with standing seam roofs
    for j in range(4):
        x0=77.25-j*26.0; y0=-40.0+26*j
        cx=x0+12.75; cy=y0+15.4
        bx=x0+16.3; by=cy+1.05
        box(cx,cy,.33,25.75,30.98,.66,slate)
        box(cx,cy,7.17,25.55,30.8,13.21,cream)
        box(bx,by,7.82,18.8,28.8,14.65,red)
        box(bx,by,14.9,19.02,29.3,2.15,blue)
        box(bx,by,16.08,19.65,30.26,.28,blue)
        for i in range(32):
            box(bx-9.35+i*.607,by,16.24,.054,30.24,.06,rib)
        for k in range(3):
            zz=1.54+k*4.26
            windows((cx-12.79,cy+14.92),(cx-12.79,cy-14.92),zz,2.22,6,.67,3,False)
            windows((cx+12.96,cy-14.12),(cx+12.96,cy+14.12),zz,2.3,6,.7,3,False)
            box(bx,by,zz+2.71,19.03,29.02,.14,band)
            windows((x0+6.3,cy+15.4),(x0+.17,cy+15.4),zz,2.03,1,.69,4,False)
        box(bx,by+14.52,1.5,2,.36,3,accent)
        box(x0+3.21,cy,13.87,6.61,30.82,.24,roof)
        if j<3:
            box(x0-8,cy+11.8,6.8,16.8,7.22,13.6,cream,roof)
            for k in range(3):
                windows((x0-16.15,cy+8.19),(x0+.28,cy+8.19),1.45+4.15*k,2.39,4,.76,3,False)
    # Entrance forecourt with stepped stone wing and glazed double doors
    front=-77.5
    box(-.5,-69.1,4.3,12.95,16.8,8.6,cream)
    box(-10.12,-69.45,4.265,6.34,15.23,8.53,red,roof)
    box(-.5,-69.05,8.56,13.42,17.08,.3,band,roof)
    for j in range(15):
        box(-.5,front-.025,j*.545+.5,12.98,.055,.022,ledge)
    for j in range(13):
        box(-6.5+j,front-.023,4.45,.016,.06,8,ledge)
    # The rear lobby beyond the stone entry and the projecting diagonal screen
    box(5.97,-70.03,5.73,1.16,16.52,11.5,cream)
    for j in range(19):
        box(5.98,-70.03,.53+j*.576,1.18,16.56,.033,sill)
    box(5.98,-70.03,11.5,1.38,16.7,.28,band)
    wall((-6.89,-76.9),(-15.32,-78.3),0,8.58,.72,red)
    for j in range(2):
        wall((-6.89,-76.9),(-15.32,-78.3),.62+(j+1)*3.90,.108,.84,sill)
    box(-.55,front-.18,2.39,6.6,.48,4,accent)
    box(-.55,front-.45,2.29,5.78,.12,3.7,frame)
    for j in range(6):
        xx=-2.875+j*.93
        box(xx,front-.525,1.86,.843,.08,2.64,glass[3])
        box(xx,front-.534,3.65,.843,.075,.71,glass[1])
        box(xx+(-1 if j%2 else 1)*.32,front-.62,1.67,.046,.032,.57,steel)
    for xx in (-3.83,2.73):
        box(xx,front-.46,2.3,.215,.15,4.16,slate)
        for k in (1.04,2.97):
            box(xx,front-.49,k,.31,.23,.15,band)
    box(-.55,front-.46,4.36,6.83,.3,.16,steel)
    for j in range(3):
        box(-.55,front-.6-.325*j,.08*(3-j),7.61+.4*j,1.22,.16*(3-j),slate)
    for xx in (-5.48,4.51):
        box(xx,front-.113,4.24,.115,.154,7.8,steel)
        box(xx,front-.113,8.02,.21,.18,.13,steel)
    # Elliptical, red-brick lecture theatre. Its eaves are set proud of
    # the walls, with radial battens, paired expansion joints & stone rings.
    cx,cy=-28.4,-69.5
    A,B=21.4,14.25
    co=math.cos(.39); si=math.sin(.39)
    N=96
    def arc(t,off=0):
        dx=(A+off)*math.cos(t); dy=(B+off)*math.sin(t)
        return (cx+dx*co-dy*si,cy+dx*si+dy*co)
    def ring(z,h,r,material,top=None):
        prism([arc(2*math.pi*i/N,r) for i in range(N)],z,z+h,material,top)
    ring(0,.59,.12,slate)
    for j in range(3):
        z=.58+3.94*j
        ring(z,3.95,0,red)
        ring(z+.02,.135,.1,sill)
        for k in range(N):
            a,b=arc(2*math.pi*k/N,.01),arc(2*math.pi*(k+1)/N,.01)
            mat=rng.choice(reds)
            poly([(a[0],a[1],z+.19),(b[0],b[1],z+.19),(b[0],b[1],z+3.93),(a[0],a[1],z+3.93)],mat)
    ring(12.39,.46,.46,ledge)
    ring(12.71,1.68,.88,cream)
    ring(14.35,.21,.97,band)
    for j in range(1,3):
        ring(12.71+.53*j,.022,.914,ledge)
    for i in range(N):
        a=arc(2*math.pi*i/N,.89)
        if i%5==0:
            box(a[0],a[1],13.61,.23,.23,2.21,band)
        else:
            box(a[0],a[1],13.51,.044,.044,1.62,ledge)
    ring(14.56,.13,.59,blue)
    for k in range(-24,25):
        b=k*B/25
        a=A*math.sqrt(1-(b/B)**2)
        wall((cx-a*co-b*si,cy-a*si+b*co),(cx+a*co-b*si,cy+a*si+b*co),14.68,.052,.043,rib)
    # Parked city bicycles are part of this entrance, as in the autumn photograph.
    ty=material('车胎','232127',.88)
    paints=[steel,material('单车蓝','327fc6',.33,.28),material('车架桔','db842f',.4,.18),
            frame,material('单车青','449487',.38,.31),material('车架红','9a423b',.34,.22)]
    def bicycle(x,y,t):
        ca,sa=math.cos(t),math.sin(t)
        paint=rng.choice(paints)
        def pt(u,w,h):
            return (x+ca*u-sa*w,y+sa*u+ca*w,h+.035)
        def tube(a,b,r,mat):
            ax,az=a; bx,bz=b
            dx=bx-ax; dz=bz-az; norm=math.hypot(dx,dz)
            dx=r*dx/norm; dz=r*dz/norm
            A=[pt(ax+dz,-r,az-dx),pt(ax+dz,r,az-dx),pt(ax-dz,r,az+dx),pt(ax-dz,-r,az+dx)]
            B=[pt(bx+dz,-r,bz-dx),pt(bx+dz,r,bz-dx),pt(bx-dz,r,bz+dx),pt(bx-dz,-r,bz+dx)]
            for k in range(4):
                poly([A[k-1],A[k],B[k],B[k-1]],mat)
        for h in (-.52,.52):
            def wheel(i,s):
                theta=math.pi*i/9
                rr=(.346,.308,.308)[s]
                return pt(h+rr*math.cos(theta),(-.023,-.023,.023)[s],.35+rr*math.sin(theta))
            n=len(v)
            for j in range(18):
                v.extend(wheel(j,s) for s in range(3))
            for j in range(18):
                a,b=n+3*j,n+3*((j+1)%18)
                fs.extend([(a,b,b+1,a+1),(a+1,b+1,b+2,a+2),(a+2,b+2,b,a)])
                mi.extend((ty,steel,ty))
            for k in range(3):
                aa=math.pi*k/3
                dx=.31*math.cos(aa);dz=.31*math.sin(aa)
                poly([pt(h-dx,0,.35-dz-.008),pt(h+dx,0,.35+dz-.008),pt(h+dx,0,.35+dz+.008),pt(h-dx,0,.35-dz+.008)],steel)
        for a,b,r,mat in [
            ((-.52,.35),(-.10,.33),.022,paint),((-.52,.35),(-.22,.79),.016,paint),
            ((-.10,.33),(-.24,.90),.024,paint),((-.15,.54),(.38,.78),.031,paint),
            ((-.10,.33),(.38,.68),.02,paint),((.52,.35),(.34,1.03),.021,paint),
            ((-.35,.91),(-.12,.91),.034,ty),((.34,1.03),(.28,1.09),.02,steel),
            ((-.72,.76),(-.32,.76),.013,frame)]:
            tube(a,b,r,mat)
        a,b=pt(.28,-.27,0),pt(.28,.27,0)
        wall(a,b,1.1,.04,.04,ty)
        if rng.random()<.5:
            a,b=pt(.54,-.17,0),pt(.54,.17,0)
            wall(a,b,.824,.136,.28,paint)
            wall(a,b,.963,.033,.32,ty)
    for idx in range(9):
        bicycle(-5.1-idx*1.08+rng.uniform(-.15,.15),-80.35+rng.uniform(-.32,.32),rng.uniform(.7,1.65))
    for idx in range(4):
        bicycle(4.72+idx*1.1,-80.4+rng.uniform(-.22,.25),rng.uniform(1.69,2.28))
    # Add the building name as actual extruded Chinese outlines, baked into
    # the mesh so later renders need no external font file.
    try:
        face=bpy.data.fonts.load(__import__('core').font_file(True),check_existing=True)
        for j,ch in enumerate('敬信楼'):
            cu=bpy.data.curves.new('JX glyph','FONT');cu.font=face;cu.body=ch
            cu.extrude=.031;cu.bevel_depth=.008;cu.bevel_resolution=0;cu.resolution_u=3
            tmp=bpy.data.objects.new('JX glyph',cu);bpy.context.collection.objects.link(tmp)
            deps=bpy.context.evaluated_depsgraph_get()
            ev=tmp.evaluated_get(deps)
            glyph=ev.to_mesh()
            pos=[tuple(vtx.co) for vtx in glyph.vertices]
            x0=min(x for x,y,z in pos); x1=max(x for x,y,z in pos)
            y0=min(y for x,y,z in pos); y1=max(y for x,y,z in pos)
            scale=1.25/max(x1-x0,y1-y0)
            n=len(v)
            v.extend((-.5+1.86*(j-1)+(x-.5*(x0+x1))*scale,front-.12-z*scale,6.49+(y-.5*(y0+y1))*scale) for x,y,z in pos)
            for p in glyph.polygons:
                fs.append(tuple(n+i for i in p.vertices))
                mi.append(gold)
            ev.to_mesh_clear()
            bpy.data.objects.remove(tmp,do_unlink=True)
            bpy.data.curves.remove(cu)
    except Exception as exc:
        print('Jingxin sign warning',exc)
    mesh=bpy.data.meshes.new('敬信楼 ｜ 建筑外观')
    mesh.from_pydata(v,[],fs)
    for ma in materials:mesh.materials.append(ma)
    mesh.polygons.foreach_set('material_index',mi)
    mesh.update()
    obj=bpy.data.objects.new('敬信楼 ｜ Jingxin Teaching Building',mesh)
    bpy.context.collection.objects.link(obj)
    obj['references']='map.jlu.edu.cn, news.jlu.edu.cn'
    return obj
