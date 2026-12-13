"""Jilin University / Dingxin. Local origin at main tower, facade toward -Y.
Proportions reconstructed from the two JLU News elevations and Jilin-1 image.
This module only adds meshes. It doesn't alter the active camera or render settings.
"""
import bpy
from math import pi, sin, cos
from mathutils import Matrix
import os, random

def build():
    rng=random.Random(20261213)
    mats=[]
    def mat(name,rgb,rough=.68,metal=.0,speckle=0.0):
        m=bpy.data.materials.new('鼎新楼 | '+name)
        m.use_nodes=True
        base=tuple((int(rgb[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1.,)
        m.diffuse_color=base
        b=m.node_tree.nodes.get("Principled BSDF")
        b.inputs['Base Color'].default_value=base
        b.inputs['Roughness'].default_value=rough
        b.inputs['Metallic'].default_value=metal
        if speckle:
            tree=m.node_tree
            tc=tree.nodes.new('ShaderNodeTexCoord');tc.location=(-780,110)
            n=tree.nodes.new('ShaderNodeTexNoise');n.location=(-550,110)
            n.inputs['Scale'].default_value=speckle
            n.inputs['Detail'].default_value=3.5
            tree.links.new(tc.outputs['Object'],n.inputs['Vector'])
            r=tree.nodes.new('ShaderNodeValToRGB');r.location=(-300,160)
            for el,fac,pos in zip(r.color_ramp.elements,(.61,1.16),(.20,.78)):
                el.color=tuple(v*fac for v in base[:3])+(1.,);el.position=pos
            tree.links.new(n.outputs['Fac'],r.inputs[0]);tree.links.new(r.outputs[0],b.inputs['Base Color'])
            if "陶砖" in name or "砖墙" in name:
                # Object-space coordinates in metres. Both X and Y elevations
                # use world height for aligned brick courses on the shutters.
                dot=tree.nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(1.,1.,0.)
                dot.location=(-550,-300)
                sep=tree.nodes.new('ShaderNodeSeparateXYZ');sep.location=(-550,-500)
                uv=tree.nodes.new('ShaderNodeCombineXYZ');uv.location=(-300,-300)
                tex=tree.nodes.new('ShaderNodeTexBrick');tex.location=(-45,-240)
                b.location=(300,320)
                tree.nodes['Material Output'].location=(640,260)
                tree.links.new(tc.outputs['Object'],dot.inputs[0]);tree.links.new(tc.outputs['Object'],sep.inputs[0])
                tree.links.new(dot.outputs['Value'],uv.inputs['X']);tree.links.new(sep.outputs['Z'],uv.inputs['Y'])
                tree.links.new(uv.outputs[0],tex.inputs['Vector'])
                tree.links.new(r.outputs[0],tex.inputs['Color1'])
                tex.inputs['Color2'].default_value=tuple(c*.79 for c in base[:3])+(1.,)
                tex.inputs['Mortar'].default_value=(.228,.101,.082,1.)
                tex.inputs['Scale'].default_value=1.
                tex.inputs['Mortar Size'].default_value=.0045
                tex.inputs['Mortar Smooth'].default_value=.016
                tex.inputs['Brick Width'].default_value=.326
                tex.inputs['Row Height'].default_value=.095
                tree.links.new(tex.outputs['Color'],b.inputs['Base Color'])
        mats.append(m)
        return len(mats)-1
    brick=mat("绛红陶砖","803f3b",.81,0,2.0)
    brick2=mat("背阴砖墙","6f3b39",.76,0,3.3)
    lime=mat("浅米色砂岩","e3cea6",.72,0,1.1)
    band=mat("檐口石材","f1e1c6",.63,0,2.3)
    reveal=mat("檐底赭色","b39a78")
    gray=mat("花岗岩","c3baac",.8,0,3.8)
    base=mat("细凿基座","8b8073")
    joint=mat("明缝","69564a")
    gun=mat("铝合金","24303a",.33,.4)
    roof=mat("深青灰坡屋顶","253e53",.41,.33,1.9)
    rib=mat("屋面立缝","49637a",.44,.27)
    red=mat("楼名字牌","b01916",.38,.32)
    bronze=mat("古铜字","573b30",.35,.45)
    grass=mat("阶边草坡","66823a",.89,0,3.2)
    flower=mat('红花带','773827',.74,0,4.6)
    leaves=[mat('矮灌木','465b29',.85),mat('嫩叶','697b30',.85),mat('绿荫','3a4f2c',.89)]
    blooms=[mat('串红','ca3e27',.66),mat('万寿菊','f39b30',.69),mat('胭脂','b7282d',.68)]
    windows=[mat('镀膜玻璃 '+str(i),v,.19,.44) for i,v in enumerate(('28506a','335369','3b6272','284356','496979','223946'))]
    # Batched per building part. Every component uses the same origin.
    result=[]
    vv=[];ff=[];mm=[]
    def flush(label):
        mesh=bpy.data.meshes.new('鼎新 · '+label)
        mesh.from_pydata(vv,[],ff)
        for m in mats: mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',mm)
        mesh.update()
        obj=bpy.data.objects.new(mesh.name,mesh)
        bpy.context.collection.objects.link(obj);result.append(obj)
        vv.clear();ff.clear();mm.clear()
    def box(x,y,z,w,d,h,m):
        a=len(vv)
        l=x-w*.5;r=x+w*.5;b=y-d*.5;t=y+d*.5;u=z+h
        vv.extend(((l,b,z),(r,b,z),(r,t,z),(l,t,z),(l,b,u),(r,b,u),(r,t,u),(l,t,u)))
        ff.extend(((a,a+3,a+2,a+1),(a+4,a+5,a+6,a+7),(a,a+1,a+5,a+4),
                   (a+1,a+2,a+6,a+5),(a+2,a+3,a+7,a+6),(a+3,a,a+4,a+7)))
        mm.extend((m,)*6)
    def face(pts,m):
        f=len(vv);vv.extend(pts);ff.append(tuple(range(f,f+len(pts))));mm.append(m)
    def ring(x,y,z,w,d,h,m,opening=0):
        if not opening:
            box(x,y,z,w,d,h,m);return
        ix,iy=opening
        for sign in (-1,1):
            box(x+sign*(w+ix)/4,y,z,(w-ix)/2,d,h,m)
            box(x,y+sign*(d+iy)/4,z,ix,(d-iy)/2,h,m)
    def skylights(x,y,w,d,z,h):
        spread=w*.456
        width=min(7.6,(d-w*.72)*.42)
        for sign in (-1,1):
            for face_dir in (-1,1):
                def slope(t):
                    return z+.26+(h-.26)*(t-.17)/(spread-.17)
                def panel(a,b,c,f,m,e):
                    yy=sign*(width/2+.93)
                    x0=x+face_dir*(w*.50-a);x1=x+face_dir*(w*.50-b)
                    pts=[(x0,y+yy+c,slope(a)+e),(x1,y+yy+c,slope(b)+e),(x1,y+yy+f,slope(b)+e),(x0,y+yy+f,slope(a)+e)]
                    face(pts if face_dir<0 else pts[::-1],m)
                a=spread*.51;b=spread*.87;w0=width*.41
                panel(a,b,-w0,w0,windows[4],.08)
                for i in range(6):
                    v=w0*(i/2.5-1)
                    panel(a-.03,b+.03,v-.05,v+.05,base,.14)
                for i in range(4):
                    u=a+(b-a)*i/3
                    panel(u-.057,u+.057,-w0,w0,base,.16)
    def hip(x,y,w,d,z,h,over=2.7,opening=0):
        w+=2*over;d+=2*over
        ring(x,y,z-.51,w-.22,d-.22,.42,reveal,opening)
        ring(x,y,z-.27,w,d,.35,band,opening)
        ring(x,y,z+.07,w-.04,d-.04,.22,roof,opening)
        if opening:
            iw,id=opening
            def contour(W,D,H):
                return [(x+a*W*.5,y+b*D*.5,H) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
            for outer,inner in ((contour(w,d,z+.26),contour((w+iw)/2,(d+id)/2,z+h*.8)),
                                (contour((w+iw)/2,(d+id)/2,z+h*.8),contour(iw,id,z+.26))):
                for n in range(4):
                    a,b=outer[n-1],outer[n];c,f=inner[n-1],inner[n]
                    face((a,b,f,c),roof)
                    k=max(4,int((abs(a[0]-b[0])+abs(a[1]-b[1]))/.83))
                    def at(p,q,t):
                        return tuple(p[i]+(q[i]-p[i])*t+(.021 if i==2 else 0.) for i in range(3))
                    for j in range(k):
                        lo=(j+.45)/k;hi=(j+.54)/k
                        face((at(a,b,lo),at(a,b,hi),at(c,f,hi),at(c,f,lo)),rib)
            return
        if d>w and h>4:
            skylights(x,y,w,d,z,h)
        def rect(r,H):
            return [(x+sx*(w*.5-r),y+sy*(d*.5-r),H) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))]
        rise=min(w,d)*.456
        e=rect(.17,z+.26);t=rect(rise,z+h)
        face(t,roof)
        for i in range(4):
            a,b=e[i-1],e[i];c,f=t[i-1],t[i]
            face((a,b,f,c),roof)
            # Standing seams converge on the hip ridges.
            n=max(6,int(sum(abs(b[j]-a[j]) for j in range(2))/.91))
            def pt(P,Q,r):
                return (P[0]+(Q[0]-P[0])*r,P[1]+(Q[1]-P[1])*r,P[2]+.025)
            for j in range(n):
                q=(j+.47)/n;r=(j+.535)/n
                face((pt(a,b,q),pt(a,b,r),pt(c,f,r),pt(c,f,q)),rib)
        box(x,y,z+h-.02,w-2*rise+.1,d-2*rise+.1,.10,rib)
    # Local facade coordinates, u along wall and positive t outward.
    def facade(x,y,side):
        def plane(u,t,z,w,d,h,m):
            if side==0:box(x+u,y-t,z,w,d,h,m)
            elif side==1:box(x-u,y+t,z,w,d,h,m)
            elif side==2:box(x+t,y+u,z,d,w,h,m)
            else:box(x-t,y-u,z,d,w,h,m)
        return plane
    def fronts(x,y,w,d):
        return [facade(x,y-d/2,0),facade(x,y+d/2,1),facade(x+w/2,y,2),facade(x-w/2,y,3)]
    def pane(B,x,z,w,h,full=False,detail=True,offset=0.):
        B(x,.038+offset,z,w,.13,h,rng.choice(windows))
        if detail:
            B(x,.119+offset,z,.085,.066,h,gun)
            B(x,.119+offset,z+h*.66,w,.067,.082,gun)
            if full:B(x,.118+offset,z+h*.16,w,.066,.09,gun)
            else:B(x,.117+offset,z+h*.816,w,.067,.068,gun)
        elif full:
            B(x,.119+offset,z,.08,.066,h,gun)
        if full:
            B(x,.115+offset,z+h-.12,w,.085,.13,gun)
    floor=4.05
    def bays(B,W,n,levels,detail=True,stone=False):
        step=(W-7.3)/n; span=step*.57
        for j in range(n):
            x=(j-(n-1)*.5)*step
            B(x,.022,.38,span+.14,.115,levels*floor-.48,lime)
            for k in range(levels):
                z=.88+k*floor
                pane(B,x,z,span,2.42,False,detail,.06)
                if detail:B(x,.22,z-.12,span+.1,.32,.13,reveal)
        for j in range(n+1):
            x=(j-n*.5)*step
            B(x,.18,.22,step-span-.02,.54,(levels-1)*floor-.22,lime if stone else brick)
            B(x,.168,(levels-1)*floor+.20,.68,.46,floor-.24,lime if stone else brick)
        B(0,.081,(levels-1)*floor-.14,W,.146,.21,band)
        for sign in [-1,1]:
            for k in range(1,levels,2):
                B(sign*(W/2-1.82),.12,k*floor+.1,3.66,.26,.16,reveal)
    def cap(x,y,w,d,z,h=3.8,roof_h=3.35,opening=0):
        ring(x,y,z-.58,w+.6,d+.6,.46,reveal,opening)
        ring(x,y,z-.24,w+1.09,d+1.09,.72,band,opening)
        ring(x,y,z+.20,w-1.95,d-1.95,h-.14,brick2,opening)
        for i,B in enumerate(fronts(x,y,w-1.95,d-1.95)):
            W=w-1.95 if i<2 else d-1.95
            n=round((W-2.5)/4.0)
            for j in range(n):
                u=(j-(n-1)*.5)*((W-2.5)/n)
                pane(B,u,z+.59,(W-2.5)/n-.48,h-.8,True,i==0)
            for j in range(n+1):
                u=(j-n*.5)*((W-2.5)/n)
                B(u,.75,z+.4,.48,1.1,h-.4,lime)
                if i<2:
                    B(u-.46,.72,z+.43,.14,.82,h-.46,reveal)
                    B(u+.46,.72,z+.43,.14,.82,h-.46,reveal)
        hip(x,y,w,d,z+h,roof_h,opening=opening)
    def wing(x,y,w,d,n,levels,side_detail=False):
        top=floor*levels
        opening_shape=(w-22,d-20)
        ring(x,y,-.19,w,d,top+.19,brick,opening_shape)
        iw,idepth=opening_shape
        lightwell=5.45 if w<55 or x*y<0 else top-3.87
        box(x,y,lightwell-.33,iw,idepth,.33,gray)
        for i,B in enumerate([facade(x,y+idepth/2,0),facade(x,y-idepth/2,1),facade(x-iw/2,y,2),facade(x+iw/2,y,3)]):
            W=iw if i<2 else idepth
            B(0,.08,top-.2,W,.36,.37,lime)
            m=round(W/3.76)
            for j in range(m):
                u=(j-(m-1)*.5)*W/m
                for k in range(1,levels+1):
                    if k*floor+1>=lightwell:pane(B,u,k*floor+1,W/m*.61,2.38,False,False)
        for j in range(3):
            box(x-iw/2+1.77,y+2*j-2,lightwell,1.34,1.53,.78,reveal)
            box(x-iw/2+1.77,y+2*j-2,lightwell+.78,1.17,1.35,.04,gun)
        box(x,y,-.20,w+.46,d+.46,1.18,gray)
        box(x,y,.84,w+.88,d+.88,.14,base)
        for i,B in enumerate(fronts(x,y,w,d)):
            W=w if i<2 else d
            bays(B,W,n if i<2 else max(2,round((d-7)/4)),levels,i==0 or side_detail and i>1,i>1)
        cap(x,y,w,d,top,3.85,3.55,opening_shape)
    # Main academic block and its six-band central tower.
    for side in (-1,1):
        wing(side*33.4,0,41.6,34.4,9,7)
    flush("主楼南北翼 · 九开间")
    w,d=28.8,40.
    box(0,0,-.25,w,d,36.8,brick)
    box(0,0,0,w+.7,d+.7,1.5,gray)
    for i,B in enumerate(fronts(0,0,w,d)):
        for j in range(6):
            x=(j-2.5)*3.92
            B(x,.11,.9,2.12,.28,35.53,gun)
            for k in range(9):
                pane(B,x,k*floor+.50,1.96,3.90,True,i<2,.218)
        for j in range(5):
            x=(j-2)*3.92
            B(x,.41,.25,1.99,1.13,36.26,lime)
            B(x,.93,.25,1.45,.33,36.22,band)
            for k in range(1,9):
                B(x,1.1,k*floor+.1,1.44,.03,.045,reveal)
        for sign in (-1,1):
            for k in range(1,9):
                B(sign*12.67,.12,k*floor+.13,3.52,.29,.205,reveal)
    cap(0,0,w,d,36.45,5.31,5.9)
    flush("中塔 · 竖向石柱和六带窗墙")
    # Connecting galleries and the front/rear paired reading-room wings.
    for sign in (-1,1):
        x=sign*77.5
        box(x,8,-.3,21.5,43,34.6,brick)
        box(x,8,.04,22.3,43.8,1.36,gray)
        for i,B in enumerate(fronts(x,8,21.5,43)):
            if i<2:
                for j in (-1,0,1):
                    for k in range(8):
                        pane(B,j*1.25,k*4.3+.38,.87,3.92,True,False)
                for k in range(2,8,2):
                    B(0,.13,k*4.3,21.51,.32,.24,lime)
            else:
                bays(B,43,9,8,False)
        cap(x,8,21.5,43,34.3,4.65,4.3)
        cx=sign*60.53
        box(cx,1,12.3,13.42,16.65,16.68,gun)
        for i,B in enumerate(fronts(cx,1,13.42,16.65)[:2]):
            for j in range(5):
                for k in range(4):
                    pane(B,(j-2)*2.66,12.42+4.05*k,2.42,4,True,True)
                B((j-2.5)*2.66,.42,12.29,.53,.99,16.86,lime)
        box(cx,1,12.17,13.50,17.75,.68,band)
        box(cx,1,28.85,13.50,17.75,.72,band)
        for x0,y0 in [(sign*107,-8.2),(sign*107,30)]:
            box(x0,y0,-.20,40.6,11,18.30,brick2)
            for B in fronts(x0,y0,40.6,11)[:2]:
                bays(B,40.6,8,4,False)
            box(x0,y0,18.1,41.5,12,.65,band)
            box(x0,y0,18.72,41.57,12.1,.29,roof)
        flush(("东" if sign>0 else "西")+"侧高塔与架空连廊")
        wing(sign*102.1,-34,60.9,42.2,11,5,True)
        wing(sign*102.1,60,60.9,49.8,11,5)
        for y0 in (-47.7,77.1):
            xx=sign*132.6
            box(xx,y0,-.17,6.62,6.71,26.64,lime)
            for j in range(1,8):
                box(xx,y0,3.82*j-.65,6.68,6.77,.15,reveal)
            box(xx,y0,26.4,7.49,7.64,1.02,brick2)
            box(xx,y0,27.43,5.41,5.88,.14,base)
        flush(("东" if sign>0 else "西")+"侧配楼与阅览楼")
    # Northwest gate elevation. Six double-fluted square piers, coffered soffit,
    # three sets of glass doors and granite steps with sloped garden flanks.
    front=-20
    box(0,front-.97,2.85,20.82,1.1,8.71,gun)
    B=facade(0,front-1.55,0)
    for n in range(14):
        x=(n-6.5)*1.46
        for i in range(5):
            pane(B,x,3.15+i*1.54,1.39,1.49,False,False)
    for x in (-3.75,0,3.75):
        B(x,.26,3.18,3.44,.36,3.41,gun)
        for sign in (-1,1):
            B(x+sign*.845,.47,3.28,1.59,.08,2.83,windows[2])
            B(x+sign*.18,.55,4.04,.058,.07,1.23,band)
        B(x,.56,6.16,3.48,.85,.19,gun)
    box(0,front-5.1,-.15,26.4,10.15,3.30,base)
    box(0,front-5.1,3.12,26.7,10.35,.18,gray)
    for x in (-10.6,-7.51,-4.42,4.42,7.51,10.6):
        y=front-8.50
        box(x,y,3.26,1.95,1.99,1.93,lime)
        box(x,y,3.30,2.04,2.07,.23,band)
        box(x,y,5.10,1.99,2.00,.17,band)
        box(x,y,5.22,1.50,1.54,5.84,reveal)
        for k in range(7):
            z=5.2+k*.82
            box(x,y,z,1.55,1.58,.795,lime)
            box(x,y-.8,z,.76,.30,.795,band)
        box(x,y,10.78,1.73,1.78,.34,band)
    box(0,front-8.50,9.75,23.10,1.53,1.30,lime)
    box(0,front-8.50,9.64,8.25,1.59,.18,band)
    box(0,front-5,11,25.1,10.93,.74,band)
    for j in range(11):
        box((j-5)*2.0,front-4.81,10.76,.26,7.45,.29,lime)
    for k in range(4):
        box(0,front-1.5-2.0*k,10.76,22.91,.24,.29,lime)
    box(0,front-5.15,11.67,25.7,10.92,.25,reveal)
    box(0,front-5.15,11.88,26.11,11.1,.44,band)
    hip(0,front-5.10,26.12,11.18,12.60,3.0,.38)
    # Two flights and a landing.
    for k in range(22):
        y=front-19.33+.38*k+(.94 if k>=11 else 0)
        z=(k+1)*.15
        box(0,y,-.14,13.12,.388,z+.14,gray)
        box(0,y-.19,z-.052,13.1,.057,.051,band)
    box(0,front-14.87,-.11,13.13,1.04,1.76,gray)
    def ramp(x,w,y1,y2,z1,z2,m):
        a=x-w*.5;b=x+w*.5
        face(((a,y1,z1),(b,y1,z1),(b,y2,z2),(a,y2,z2)),m)
        face(((a,y1,0),(b,y1,0),(b,y1,z1),(a,y1,z1)),m)
        face(((a,y1,0),(a,y1,z1),(a,y2,z2),(a,y2,0)),m)
        face(((b,y1,0),(b,y2,0),(b,y2,z2),(b,y1,z1)),m)
    for s in (-1,1):
        ramp(s*10.12,6.08,front-19.98,front-10.2,.31,3.33,grass)
        for k in range(3):
            ramp(s*10.15,4.62,front-18.60+k*3.08,front-17.53+k*3.08,.81+k*.96,1.14+k*.96,flower)
            for row in range(7):
                for col in range(29):
                    x=s*10.15+(col-14.)*.157+rng.uniform(-.06,.06)
                    dy=.07+row*.147+rng.uniform(-.045,.045)
                    y=front-18.60+k*3.08+dy
                    z=.81+k*.96+.3084*dy
                    t=rng.uniform(.075,.17)
                    for theta in (rng.random()*pi,rng.random()*pi):
                        dx=.142*cos(theta);dv=.142*sin(theta)
                        face(((x-dx,y-dv,z+.11),(x,y,z-.033),(x+dx,y+dv,z+.13)),rng.choice(leaves))
                    radius=rng.uniform(.046,.111)
                    top=(x,y,z+t+.066)
                    material=rng.choice((blooms[0],blooms[2],blooms[2],blooms[1] if k==1 else blooms[0]))
                    for j in range(4):
                        theta=pi*j/2.
                        a=(x+radius*cos(theta),y+radius*sin(theta),z+t*.68)
                        b=(x-radius*sin(theta),y+radius*cos(theta),z+t*.68)
                        face((a,b,top),material)
        for x in (6.9,13.2):
            ramp(x*s,.70,front-19.94,front-10.2,.88,4.0,lime)
            ramp(x*s,.81,front-19.83,front-10.18,.94,4.08,band)
            box(x*s,front-19.67,.03,.87,.95,1.0,gray)
            box(x*s,front-19.67,1.0,.93,1.01,.14,band)
            box(x*s,front-9,3.28,.76,2.42,.76,lime)
    flush("北门入口 · 六柱门廊和花岗岩台阶")
    # Southeast-facing library, based on the official JLU News photograph.
    box(0,22,-.20,60,8.05,18.9,lime)
    box(0,26.20,.21,23.3,1.01,17.8,gun)
    B=facade(0,26.68,1)
    for k in range(10):
        for j in range(14):
            B((j-6.5)*1.62,.046,.32+k*1.73,1.54,.13,1.66,windows[(0 if k<3 else 1) if rng.random()<.74 else 3])
    for s in (-1,1):
        for i in range(3):
            x=s*(17.36+i*4.67)
            for k in range(5):
                pane(B,x,.23+k*3.65,2.42,3.55,True,False,offset=-.63)
            B(x-2.32*s,-.45,.05,1.9,1.56,18.7,lime)
        B(12.84*s,.09,0,2.20,1.85,19.24,lime)
        B(13.76*s,.27,0,1.7,2,4.48,band)
    B(0,-.30,18.40,61.5,2.85,1.22,band)
    B(0,.01,17.05,28.20,1.91,6.65,lime)
    B(0,.24,20.40,28.68,2.22,.25,base)
    B(0,.24,23.45,29.11,2.72,.54,band)
    B(0,1.43,3.96,12.3,3.81,.61,gun)
    for x in (-5.7,-2,2,5.7):
        B(x,2.73,.01,.22,.25,4.01,gun)
    for i in range(4):
        box(0,28.28-.23*i,-.08,26.77,4.26-.45*i,.16*(i+1),gray)
    flush("鼎新图书馆 · 玻璃门厅")
    def letters(body,y,z,size,material,rear=False):
        c=bpy.data.curves.new(body,'FONT')
        c.body=body;c.size=1.0;c.align_x='CENTER';c.align_y='CENTER';c.space_character=1.56
        for f in [__import__('core').font_file(True)]:
            if os.path.isfile(f):
                c.font=bpy.data.fonts.load(f,check_existing=True);break
        c.extrude=.032;c.resolution_u=3
        txt=bpy.data.objects.new(body,c);bpy.context.collection.objects.link(txt)
        dg=bpy.context.evaluated_depsgraph_get()
        mesh=bpy.data.meshes.new_from_object(txt.evaluated_get(dg),depsgraph=dg)
        bpy.data.objects.remove(txt,do_unlink=True);bpy.data.curves.remove(c)
        if not mesh.vertices:
            return
        ylo=min(v.co.y for v in mesh.vertices);yhi=max(v.co.y for v in mesh.vertices)
        value=size/max(.001,yhi-ylo)
        mesh.transform(Matrix.Translation((0,y,z)) @ Matrix.Rotation(pi if rear else 0,4,'Z') @ Matrix.Rotation(pi*.5,4,'X') @ Matrix.Scale(value,4) @ Matrix.Translation((0,-(ylo+yhi)*.5,0)))
        mesh.materials.append(mats[material])
        ob=bpy.data.objects.new('铜字 · '+body,mesh)
        bpy.context.collection.objects.link(ob);result.append(ob)
    letters("鼎新楼",front-9.31,10.36,1.07,red)
    letters("鼎新图书馆",27.74,21.98,1.83,bronze,True)
    return result
