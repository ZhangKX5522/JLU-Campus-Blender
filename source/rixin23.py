"""Rixin Building, JLU. One metric recipe for Blender and the game baker.
See Revision23.md for photographic scope. 'south' is local, before the 171° turn.
"""
from pathlib import Path
import bpy
import numpy as np
import east_core as e

REFERENCE='https://pic.jlu.edu.cn/_mediafile/tuku/2016/07/07/2nn1icnhm1.jpg'
MARK='日新楼 | '

def replace(game):
    scene=bpy.context.scene
    old,=[o for o in scene.objects if o.name.startswith(MARK)]
    assert not old.get('rixin23')
    e.palette()
    b=e.Batch('日新楼 · 2.3').at(-326.7,909.,0,e.D(171.))
    def material(name,*args):
        return e.mat(MARK+name,*args)
    stone=material('象牙白干挂石材','e2ddcd',.72,0,'f1ece1',3,.003)
    seam=material('阴缝','928c80',.76)
    ink=material('石墨铝板','242b33',.36,.38)
    rail=material('窗框铝条','737d84',.34,.65)
    edge=material('折板收边','737d84',.34,.65)
    web=material('深灰折板','343b41',.42,.38)
    panel=material('窗间烤漆板','304352',.36,.35)
    mirror=material('蓝灰镀膜玻璃','284a61',.16,.52)
    jamb=material('深灰磨光石材','3d3c3a',.44,.09,'534e4a',4,.007)
    title=material('楼名金属字','39312f',.4,.33)
    red=material('门楣红漆','ab4229',.43,.14)
    scarlet=material('展板朱红','ad2927')
    ochre=material('展板琥珀','df803d')
    cream=material('展板浅金','fee3a5')
    paper=material('展板底色','e6edc5')
    sage=material('展板水绿','a8c8ac')
    jade=material('展板墨绿','24695e')
    milk=material('灯罩白边','fcf5df')
    # Keep the four sills, rails and eaves registered to the baked lobby fittings.
    front,side,back,flank=e.shell(b,0,0,60.4,87.8,22.17,stone,lip=.88)
    font=bpy.data.fonts.load(str(Path(game)/'tools/typeface/MaShanZheng-Regular.ttf'))
    cache={}
    def caption(face,text,u,v,z,size,m,pitch=1.16,vertical=False):
        for k,ch in enumerate(text):
            key=(ch,vertical)
            if key not in cache:
                curve=bpy.data.curves.new('Rixin','FONT')
                curve.font=font
                curve.body=ch
                curve.resolution_u=2
                curve.extrude=.034 if vertical else 0
                tmp=bpy.data.objects.new('Rixin',curve)
                scene.collection.objects.link(tmp)
                geo=tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())
                mesh=geo.to_mesh()
                pts=np.array([tuple(v.co) for v in mesh.vertices])
                lo,hi=pts.min(0),pts.max(0)
                cache[key]=((pts-(lo+hi)*.5)/max(hi-lo),[tuple(p.vertices) for p in mesh.polygons])
                geo.to_mesh_clear()
                bpy.data.objects.remove(tmp,do_unlink=True)
                bpy.data.curves.remove(curve)
            points,polys=cache[key]
            offset=(k-(len(text)-1)*.5)*size*pitch
            b.geom([face.p(u+(0 if vertical else offset)+x*size,v+y0*size,
                           z+(-offset if vertical else 0)+y*size) for x,y,y0 in points],polys,m)

    def coursing(f,u,w,d):
        # Random-looking bonds in the photograph are narrow vertical tiles.
        count=max(2,round(w/(.52 if f is front else .82)))
        for j in range(5):
            z=.54+4.32*j
            for i in range(count):
                x=u+w*((i+.5)/count-.5)
                if i:f.sheet(x-w/count*.5,d,z+1.77,.019,3.54,seam)
                f.sheet(x,d+.002,z+(.92,1.78,2.63,1.78,2.63,.92,2.63)[(i+j*3)%7],w/count,.017,seam)
            for h in (0,3.54):
                f.sheet(u,d+.003,z+h,w,.022,seam)

    def wing(f,left,right,sign):
        w=right-left
        u=(left+right)/2
        x=left if sign==1 else right
        f.box(u,.52,11.11,w,1.16,22.22,stone)
        f.box(u,.49,22.59,w+.19,1.49,.71,stone)
        f.box(u,.61,23.,w+.27,1.61,.135,rail)
        coursing(f,u,w,1.114)
        # Three continuous punched vertical ribbons, including top-hung vents.
        for k in range(3):
            a=x+sign*(1.89+k*2.56)
            f.box(a,1.157,11.17,1.68,.103,21.05,ink)
            for s in (-1,1):
                f.box(a+s*.877,1.32,11.17,.115,.5,21.12,stone)
            for j in range(5):
                z=.71+j*4.17
                f.sheet(a,1.22,z+1.55,1.49,3.02,mirror)
                f.sheet(a,1.23,z+2.14,1.52,.061,ink)
                f.sheet(a,1.215,z+3.59,1.54,.89,panel)
                if j not in (0,4) and (j+k)%3:
                    b.face([f.p(a+s*.756,d,h) for s,d,h in
                        ((-1,1.61,z+2.15),(1,1.61,z+2.15),(1,1.25,z+3.06),(-1,1.25,z+3.06))],mirror)
                    f.box(a,1.609,z+2.14,1.57,.07,.073,rail)
                    for s in (-1,1):
                        f.line(a+s*.754,1.61,z+2.14,a+s*.754,1.25,z+3.06,.034,ink)
        if sign==1:
            caption(f,'日新楼',right-1.81,1.25,15.2,1.47,title,4.32/1.47,True)

    def fold(f,x,direction,level):
        # Mitered constant-depth folded blades. The narrow edge cap catches light.
        h=11.48+level*1.91
        lo=x+direction*.79
        path=[(lo,8.99),(lo,h),(x,h+1.39),(x,22.83)] if direction else [(x,8.99),(x,22.83)]
        for (a,z),(c,y) in zip(path,path[1:]):
            for s in (-1,1):
                pts=[f.p(j+s*.128,d,t) for j,t,d in ((a,z,.56),(a,z,1.72),(c,y,1.72),(c,y,.56))]
                b.face(pts if s==1 else pts[::-1],web)
            for d,m,w in ((1.72,web,.128),(1.727,edge,.063)):
                b.face([f.p(j+k*w,d,t) for j,t,k in ((a,z,-1),(a,z,1),(c,y,1),(c,y,-1))],m)
        for x0,z in (path[0],path[-1]):
            f.box(x0,1.141,z,.256,1.162,.042,web)

    def gallery(f,u,w,n):
        f.curtain(u,w,4.1,4.94,round(w/2.45),1,mirror,.187,ink)
        f.box(u,.43,9.24,w+.05,.9,.83,ink)
        f.box(u,.43,22.57,w+.05,.91,.63,ink)
        f.curtain(u,w,9.65,12.63,n*4,9,mirror,.53,ink)
        for i in range(n):
            x=u+w*((i+.5)/n-.5)
            for k in (-1,0,1):
                fold(f,x+1.28*k,k,(i*2+(k==1))%5)
            for j in range(3):
                a=x+(-1 if (i+j)%2 else 1)*w/(n*8)
                z=11.75+j*4.21
                f.sheet(a,.632,z,.86,1.36,ink)
                f.sheet(a,.642,z,.74,1.19,mirror)
                f.sheet(a,.653,z+.125,.75,.051,ink)

        f.entrance(11.15,5.1,2,2.55,u,5,False)
        f.box(u,1.46,5.09,12.78,2.97,.52,jamb)
        for s in (-1,1):
            f.box(u+s*6.12,1.44,2.455,.69,2.92,4.91,jamb)
        f.box(u,2.84,4.36,11.6,.53,.29,red)
        f.box(u,1.659,7.023,12.63,2.6,3.72,ink)
        # Two campaigns appear in the references. Keep the university name
        # from the welcome screen and omit the time-limited greeting.
        f.box(u,2.997,7.023,12.24,.125,3.41,scarlet if f is front else paper)
        if f is front:
            caption(f,'吉林大学日新楼',u+.86,3.084,7.04,1.02,cream,1.32)
            for i,c in enumerate((ochre,jade,cream,sage,ochre)):
                f.sheet(u-5.08,3.073,5.695+i*.661,1.91,.627,c)
            f.sheet(u-3.998,3.074,7.02,.061,3.32,cream)
        else:
            caption(f,'日新楼',u,3.083,7.09,.94,jade,1.52)
            for i in range(3):
                f.sheet(u-5.58+i*.84,3.073,5.63+.12*i,.825,.61+.23*i,sage)
        for s,text in ((-1,'铁板牛肉堡'),(1,'鸡排  炸货')):
            width=w/2-6.46
            a=u+s*(6.46+width*.5)
            f.curtain(a,width,.15,3.,6,2,mirror,.217,ink)
            if f is side:
                # Pale shop fascias, before the 2023 lettering seen at the main door.
                f.box(a,.34,3.84,width,.48,1.42,stone)
                for i in range(1,5):f.sheet(a+(i-2.5)*width/5,.592,3.84,.041,1.42,rail)
                continue
            f.box(a,.34,3.84,width,.48,1.42,ink)
            for z in (3.18,4.51):f.sheet(a,.603,z,width,.061,milk)
            for k,ch in enumerate(text):
                if ch.strip():caption(f,ch,a+(k-(len(text)-1)*.5)*1.02,.603,3.84,.75,milk)
            f.box(a,.31,2.79,width-.11,.16,.48,ink)
            f.sheet(a,.408,2.79,width-.23,.31,red)
            for i in range(6):
                f.sheet(a+width*((i+.5)/6-.5),.373,2.32,width/6-.26,.28,stone)

    wing(front,-30.2,-10.6,-1)
    wing(front,18.6,30.2,1)
    gallery(front,4,29.2,5)
    # Retain the other three entries, service elevations and skylight footprint.
    for u in (-31.45,31.45):
        coursing(side,u,24.93,.014)
        side.bays(u,19.,6,4,4.86,4.24,.54,2.83)
    gallery(side,0,38,7)
    for f,span in ((back,58),(flank,86)):
        coursing(f,0,span+.91,.014)
        f.curtain(0,span,.16,4.15,round(span/1.57),2,e.glass,.135,ink)
        f.bays(0,span,int(span/4),4,4.83,4.23,.54,2.35,0)
        f.entrance(9,4.28,2,1.91,0,4)
    e.arcade(b,2,-15.59,22.36,32.6,54.2,2.54,e.cap)
    for x in (-24.7,24.7):
        for y in (-38,38):
            a=e.shell(b,x,y,8,8,25.47,stone,22.29,.21)[0]
            a.strips(0,5.6,1,2.9,22.35,1.4,1.71)
        for y in (15,29,-15):e.utility(b,x,y,22.33,3)
    bpy.data.fonts.remove(font,do_unlink=True)
    result=b.finish(link=False)
    old.data=result.data
    for i,m in enumerate(old.data.materials):
        if m.name[-4:-3]=='.' and m.name[-3:].isdigit() and m.name[:-4] in bpy.data.materials:
            old.data.materials[i]=bpy.data.materials[m.name[:-4]]
    bpy.data.objects.remove(result)
    old['rixin23']=True
    old['reference']=REFERENCE
    bpy.context.view_layer.update()
    print('Rixin 2.3',len(old.data.loop_triangles),'triangles')
    return old
