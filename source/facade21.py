"""JLU Campus 2.1–2.2. Measured against the read-only scene before merging.

See docs/Revision21.md for image sources, estimated dimensions and differences
between this geometry and the effects rendered by the two engines.
"""
from math import atan2, cos, sin, pi, tau, radians, hypot
from random import Random

import bpy
from mathutils import Vector

from core import Batch, mat
from east_core import Side

LIBRARY='https://www.jlu.edu.cn/info/1111/33782.htm'
EAST='https://commons.wikimedia.org/wiki/File:Jilin_University_Library.jpg'
DINGXIN='https://hqserver.jlu.edu.cn/info/1021/11906.htm'
JINGXIN='https://hqc.jlu.edu.cn/info/1066/5121.htm'
SOUTH='https://hqc.jlu.edu.cn/info/1106/4506.htm'
NORTH='https://adm.jlu.edu.cn/info/1434/29968.htm'
LAKES='https://news.jlu.edu.cn/info/1306/53386.htm'
MAY='https://news.jlu.edu.cn/__local/3/61/21/06C85B29A33ECDEABE09E104B31_36084DE5_16A16.jpg'
SONG='https://news.jlu.edu.cn/__local/D/5C/7B/66156B53955D04701C3E95A7601_75B0CA98_12003.jpg'

def finish(group,b,key,reference,transform=None,lights=()):
    obj=b.finish(False)
    group.objects.link(obj)
    obj['detail21']=key
    obj['reference']=reference
    if transform is not None:
        obj.matrix_world=transform.copy()
    if lights:obj['lamp21']=[float(i) for p in lights for i in p]
    return obj


def palette():
    global iron,aluminium,glass,stone,seam,brass,soft,insulator,brick,shade,mortar,clay
    iron=mat('立面 · 阳极氧化深灰','32393c',.32,.48)
    aluminium=mat('立面 · 银白拉丝铝','b7b9b5',.3,.52)
    stone=mat('立面 · 花岗石压边','c7bbb0',.63,0,'dedbd0',12,.002)
    seam=mat('立面 · 分缝','736256',.72)
    mortar=mat('立面 · 退缝','a69a88',.69)
    brass=mat('立面 · 黄铜','af8352',.38,.54)
    insulator=mat('立面 · 绝缘护套','444349',.81)
    brick=mat('敬信 · 透气砖','ae6e5a',.71,0,'925648',8,.002)
    shade=mat('敬信 · 檐下','9d8878',.75)
    clay=mat('水边 · 水锈','6c5a49',.82)
    glass=mat('门厅 · 复层玻璃','324c5c',.139,.53)
    glass['kind21']=1
    soft=mat('门厅 · 暖白灯','eee4ce',.33)
    soft['kind21']=2
    for m,w in [(soft,1.1),(glass,.024)]:
        bs=m.node_tree.nodes['Principled BSDF']
        bs.inputs['Emission Color'].default_value=(1.,.71,.39,1.)
        bs.inputs['Emission Strength'].default_value=w


def library(group):
    # North entrance. Reuse the exact stair & balustrade datum of align_central.
    a=radians(145.6)
    b=Batch('中心图书馆 · 北阶分石与玻璃门五金').at(
        -912.3-33.81*sin(a),1080.9+33.81*cos(a),0,a-pi)
    f=Side(b,0,0)
    C=8.35
    lights=[]
    for j in range(32):
        d=5.056+.343*j+(1.228 if j>16 else 0.)
        z=5.485-.168*j
        length=.343+(1.228 if j==16 else 0.)
        # Keep a continuous strip along the edge and stagger slab joints.
        for k in range(-8,9):
            x=C+(k+.5*(j%2))*1.057
            b.flat(x,-d-length*.5,z+.003,.013,length-.025,mortar)
            f.sheet(x,d+length+.012,z-.085,.014,.162,seam)
        for offset in (.081,.103):
            b.flat(C,-d-length+offset,z+.004,18.61,.0095,mortar)
    for i in range(8):
        x=C+(i-3.5)*1.24
        for j in range(2):
            f.sheet(x,1.795,6.313+1.685*j,1.163,1.616,glass)
        for side in (-1,1):
            f.box(x+.573*side,1.808,6.704,.038,.073,2.385,iron)
        f.box(x,1.812,7.984,1.177,.083,.13,aluminium)
        f.box(x,1.807,8.091,1.17,.052,.078,iron)
        # Two standoffs join each of the existing vertical handles to its leaf.
        for z in (6.387,7.313):
            u=x+(.474 if not i%2 else -.474)
            f.line(u,1.79,z,u,1.951,z,.024,aluminium)
            f.line(u,1.795,z,u,1.816,z,.052,iron)
    for x in (C-3.845,C,C+3.845):
        f.box(x,3.84,8.91,.123,1.42,.107,iron)
        f.box(x,3.84,8.852,.096,1.37,.024,soft)
        lights.append(b.tr(*f.p(x,3.84,8.83)))
    for x in (C-4.81,C+4.81):
        for v,h in [(1.531,11.537),(5.54,9.25)]:
            f.box(x,v,h,.231,.217,.193,iron)
            for s in (-1,1):f.line(x+.092*s,v,h,x+.142*s,v,h,.041,aluminium)
    finish(group,b,'LibraryNorth',LIBRARY,lights=lights)

    # The light V braces and slim projecting opening lights distinguish
    # the entrance corner seen from Mayflower from the neighbouring library.
    b=Batch('中心图书馆 · 东墙三角撑及阳台分格').at(-912.3,1080.9,0,a)
    f=Side(b,32.4,21.08,90)
    d=25.48/12
    for j in range(12):
        u=(j-5.5)*d
        for s in (-1,1):
            f.line(u,.163,25.819,u+s*d*.489,.163,23.659,.049,aluminium)
        f.box(u,.142,25.734,.237,.089,.22,aluminium)
    f=Side(b,32.7,-12.9,90)
    # The stepped right-hand recess beside the vertical sign was a plain
    # charcoal rectangle. A warm inner return and shadowed head describe
    # the depth without modifying the old rectangular structural mesh.
    for j in range(6):
        z=.5+j*4.33+1.85
        f.sheet(15.83,.127,z,1.86,3.19,shade)
        f.box(14.917,.226,z,.185,.396,3.34,stone)
        f.box(15.844,.204,z+1.618,1.942,.376,.176,stone)
        f.box(16.64,.251,z+.315,.327,.419,2.675,stone)
        f.box(15.836,.212,z-1.626,1.931,.391,.106,mortar)
    for j in range(6):
        z=.5+j*4.33
        for k in range(4):
            f.box(-9.59+(k-1.5)*.72,1.444,z+.96,.037,.044,1.079,iron)
        f.box(-9.59,1.428,z+1.531,2.97,.089,.058,iron)
        for s in (-1,1):
            f.box(-9.59+s*1.404,.723,z+1.53,.089,1.47,.062,iron)
        for k in (-1,0,1):
            x=3.9+7*k-1.09
            height=.4+4.32*(j+.51)
            f.box(x,.285,height,.325,.425,2.29,stone)
            f.box(x,.506,height,.223,.065,2.303,mortar)
            for v in (-.395,-.196,.198,.395):
                f.box(3.9+7*k,.14,height+2.16*v,5.52,.094,.04,aluminium)
    finish(group,b,'LibraryEast',EAST)


def dingxin(group):
    for label,key in [('北','North'),('南','South')]:
        entrance=bpy.data.objects['鼎新 · '+label+'门入口 · 六柱门廊和花岗岩台阶']
        b=Batch('鼎新楼 · '+label+'门石柱与玻璃层次')
        f=Side(b,0,-21.55)
        for x in (-3.75,0,3.75):
            for s in (-1,1):
                centre=x+s*.845
                f.sheet(centre,.529,4.707,1.581,2.786,glass)
                for h in (4.14,5.18):
                    f.line(x+s*.18,.529,h,x+s*.18,.598,h,.055,aluminium)
                for v in (-1,1):
                    f.box(centre+v*.784,.541,4.696,.051,.075,2.805,iron)
                f.box(centre,.548,3.417,1.587,.072,.195,aluminium)
                f.box(centre,.548,6.04,1.582,.084,.119,aluminium)
                f.line(centre-.294,.562,6.023,centre+.294,.562,6.023,.022,iron)
        f=Side(b,0,-28.5)
        for x in (-10.6,-7.51,-4.42,4.42,7.51,10.6):
            for z in (3.56,4.33,5.067):
                f.sheet(x,1.003,z,1.949,.022,mortar)
                for side in (-1,1):
                    b.box(x+side*.98,-28.5,z,.022,1.971,.022,mortar)
            for side in (-1,1):
                f.box(x+side*.407,.859,7.952,.045,.157,5.466,shade)
                f.box(x+side*.345,.951,7.952,.045,.045,5.475,stone)
        for i in range(17):
            if abs(i-8)<4:continue
            f.sheet((i-8)*1.314,.782,10.415,.017,1.268,mortar)
        for k in range(14):
            x=(k-6.5)*1.46
            for j in range(3):
                f.box(x,-6.89,7.727+j*1.54,1.395,.117,.052,iron)
            f.box(x+.687,-6.86,8.334,.049,.149,4.53,iron)
        ref=DINGXIN if label=='南' else 'https://hqc.jlu.edu.cn/info/1106/4531.htm'
        finish(group,b,'Portico'+key,ref,entrance.matrix_world)


def jingxin(group):
    m=bpy.data.objects['敬信楼 ｜ Jingxin Teaching Building'].matrix_world
    case=mat('敬信 · 机箱','cecebd',.44,.2)
    b=Batch('敬信 · 连廊窄窗与教室外机')
    def unit(x,y,z):
        f=Side(b,x,y)
        f.box(0,.267,z,1.02,.462,.743,case)
        f.box(.32,.501,z,.014,.012,.704,iron)
        for s in (-1,1):
            f.box(s*.352,.238,z-.407,.073,.582,.061,aluminium)
            f.line(s*.352,.422,z-.44,s*.352,.034,z-.858,.031,aluminium)
        f.line(-.106,.494,z,-.106,.515,z,.313,iron)
        for k in range(-6,7):
            w=.607*(1-(k/7)**2)**.5
            f.box(-.106,.529,z+k*.044,w,.024,.013,case)
        f.line(-.106,.517,z,-.106,.544,z,.07,case)
        f.line(.481,.363,z-.194,.574,.188,z-.332,.045,insulator)
        f.line(.574,.188,z-.332,.611,-.01,z-.235,.045,insulator)
    for k in (2,5,9,13):
        x=-88.24+k*84.33/16
        unit(x,-54.,4.696)
        if k!=2:unit(x,-54.,8.635)
    unit(-14.45,-54,17.462)
    for s in (-1,1):
        # Tall window reveals at the exposed side of the cross-wing.
        x=-3.12 if s<0 else 7.2
        f=Side(b,x,1.99,s*90)
        for i in (0,1,2,3,4,5):
            t=(i-7)*82.54/15
            y=t*(1 if s>0 else -1)
            for j in range(5):
                z=.64+3.93*j+2.16
                for q in (-1,1):
                    f.box(y+q*82.54/30*(.76 if j in (0,4) else .68),.092,z,.094,.194,2.25,iron)
                f.box(y,.119,z-1.136,4.413,.363,.129,stone)
    for z in (1.24,2.411,3.58,17.101,18.311,19.526):
        Side(b,-46.075,-54).sheet(0,.021,z,85.81,.021,mortar)
    finish(group,b,'JingxinWing',JINGXIN,m)

    # Inlaid headers follow the individual chords of the pre-existing drum.
    b=Batch('敬信 · 圆厅砖带与檐底滴水')
    def drum(i,r):
        u,v=(21.4+r)*cos(i*pi/48),(14.25+r)*sin(i*pi/48)
        return -28.4+u*cos(.39)-v*sin(.39),-69.5+u*sin(.39)+v*cos(.39)
    for i in range(38,80):
        x,y=drum(i,.019)
        dx,dy=drum(i+1,.019)
        a=atan2(dy-y,dx-x)
        w=hypot(dx-x,dy-y)
        f=Side(b,x,y,a*180/pi)
        for floor in range(3):
            z=.58+floor*3.94
            for h in (.213,3.872):
                f.box(w/2,.018,z+h,w+.016,.073,.079,brick)
            for k in range(4):
                f.sheet(w*(k+.5)/4,.06,z+.211,.012,.076,shade)
        f.box(w/2,.715,12.722,w*1.049,.224,.106,shade)
        f.box(w/2,.871,12.759,w*1.054,.092,.138,stone)
        f.box(w/2,.96,14.417,w*1.075,.102,.095,mortar)
    finish(group,b,'JingxinDrum','https://news.jlu.edu.cn/__local/F/E6/91/72FAEDDD8D464371BC9D81F538D_1E23CFAB_218D2.jpg',m)


def residences(group):
    rng=Random(4612)
    sky=mat('寝室 · 蓝灰窗帘','576978',.34,.24)
    light=mat('寝室 · 褪蓝窗帘','657989',.37,.26)
    dusk=mat('寝室 · 深蓝窗帘','495c6a',.33,.28)
    for fabric in (sky,light,dusk):fabric['kind21']=3
    north=bpy.data.objects['教学与宿舍群 · 北苑及体育场西侧']
    for title,key,m,yy in [
        ('南苑七','Nanyuan7',bpy.data.objects['南苑 · 北侧灰楼 · 低翼门廊'].data,0),
        ('北苑三','Beiyuan3',north.data,368.3),
        ('北苑四','Beiyuan4',north.data,95.7)]:
        b=Batch(title+' · 居室窗扇及帘影')
        count=0
        # Read real opening positions, not a second approximation of the
        # sloped terrain. Add only to outward windows on identified wings.
        for face in m.polygons:
            if abs(face.area-(4.7336 if yy else 2.8497))>.008 or abs(face.normal.z)>.01:continue
            x,y,z=face.center
            if yy:
                if not (-208<x<-180 and abs(y-yy)<69 and face.normal.x>.99 and z>11.):continue
                w,h=2.44,1.94
            else:
                if z<3 or not (face.normal.y>.89 or face.normal.x<-.83):continue
                w,h=1.77,1.61
            b.at(x,y,z,atan2(face.normal.x,-face.normal.y))
            f=Side(b,0,0)
            if yy:
                # High-rise paired opening lights above the large lower pane.
                for j in (-.23,.184):
                    f.sheet(0,.042,h*j,w,.063,iron)
                for s in (-1,1):
                    f.sheet(s*.332*w,.041,0,.051,h,iron)
            else:
                f.sheet(0,.036,.337,w,.056,aluminium)
            if rng.random()>(.19 if yy else .59):continue
            fabric=rng.choice([sky,dusk,light])
            count+=1
            # Thin pleated coloured panes at the glass plane. The exposed
            # centre stays untouched, retaining the original lit room shader.
            for s in (-1,1):
                length=rng.uniform(.083,.341)*w
                if rng.random()<.22:continue
                for j in range(4):
                    def fold(k,hg):
                        return f.p(s*(w*.49-length*(k/4+hg*.13*(k/4)**2)),.016+.009*(k%2),h*hg)
                    p=[fold(j,-.487),fold(j+1,-.487),fold(j+1,.487),fold(j,.487)]
                    b.face(p if s<0 else p[::-1],fabric)
        obj=finish(group,b,key,NORTH if yy else SOUTH)
        obj['window21']=count
        assert count>25
    # A low, blue loop rack on a yellow rail. The riding simulation places
    # interactive cycles in slots 2, 7 and 12, with rear wheels parked here.
    a=atan2(-17.28,46.99)
    b=Batch('南苑七 · 门旁低位自行车架').at(-96.,997.71,-.055,a)
    blue=mat('车架 · 天蓝釉','4583a1',.4,.37)
    gold=mat('车架 · 警示黄','d69927',.46,.31)
    for y in (9.84,10.4):
        b.box(39,y,.051,8.12,.072,.096,gold)
        for u in (-4.,0.,4.):b.box(39+u,y,.04,.158,.128,.171,iron)
    for i in range(-6,7):
        x=39+i*.60
        for s in (-1,1):
            points=[(x+s*.093,10.12-.277*cos(t*pi/8),.09+.353*sin(t*pi/8)) for t in range(9)]
            for p,q in zip(points,points[1:]):b.tube(p,q,.014,blue,6)
        b.tube((x-.093,10.39,.102),(x+.093,10.39,.102),.017,blue,6)
    finish(group,b,'NanyuanRack',SOUTH)
    b=Batch('南苑七 · 门前台地封边')
    # A survey of the inherited 2.0 geometry exposed unsupported edges
    # below the thin paving planes. Close the real outline of each apron.
    apron=bpy.data.objects['南苑 · 北侧灰楼 · 低翼门廊'].data
    b.at()
    for panel in apron.polygons:
        if panel.normal.z<.99 or panel.area<10:continue
        if not .082<panel.center.z<.112:continue
        verts=[apron.vertices[k].co.copy() for k in panel.vertices]
        for p,q in zip(verts,verts[1:]+verts[:1]):
            b.face([(p.x,p.y,-.09),(q.x,q.y,-.09),q,p],mortar)
    finish(group,b,'NanyuanApron',SOUTH)


def lakes(group):
    rng=Random(1739)
    # The walkable boards remain the original surface. Provide wear on the
    # outer edges, staggered end grain, dark fasteners and short scratches.
    planks=bpy.data.objects['北清湖 · 环湖木栈道面层'].data
    b=Batch('清湖 · 栈道端纹与磨损')
    worn=mat('栈道 · 褪色端木','947151',.7,0,'a17a5e',28,.004)
    end=mat('栈道 · 深色端木','573f30',.68)
    for panel in planks.polygons:
        a,c,d,e=[planks.vertices[j].co.copy() for j in panel.vertices]
        if (c-a).length>1.8:a,c,d,e=c,d,e,a
        def p(s,t):
            return a.lerp(c,t).lerp(e.lerp(d,t),s)+Vector((0,0,.004))
        for j in range(6):
            s=j/6
            if rng.random()<.46:
                origin=rng.choice([.063,.924])
                width=rng.uniform(.011,.026)
                stop=origin+(1 if origin<.5 else -1)*rng.uniform(.05,.26)
                b.face([p(origin,s+.034),p(origin,s+.034+width),p(stop,s+.043)],
                       rng.choice([worn,end]))
            if not j%2:
                for u in (.076,.924):
                    b.flat(*p(u,s+.092),.029,.029,insulator)
    finish(group,b,'QinghuTimber','https://hqc.jlu.edu.cn/info/1106/4529.htm')

    rocks=[mat('驳岸石材 · '+str(i),c,.79,0,'9d9684',9,.021) for i,c in
           enumerate(('726754','837968','706856','8e8371','60584e'))]
    wet=mat('驳岸石材 · 近水带','585349',.32,0,'686650',12,.014)
    for m in [*rocks,wet]:m['kind21']=4
    leaf=mat('苇 · 岸叶','648143',.86)
    dry=mat('苇 · 旧叶','95934d',.86)
    for m in (leaf,dry):m['kind21']=5
    for lake,name,key in [('清湖南岸','清湖 · 三层错缝护岸与浅水芦苇','QinghuBank'),
                          ('东区湖面','晏湖 · 石岸近水带与浅水草','YanhuBank')]:
        water=bpy.data.objects[lake+' · 风浪位移'].data
        n,rem=divmod(len(water.vertices)-1,104)
        assert not rem
        points=[v.co.xy.copy() for v in water.vertices[-n:]]
        if sum(a.cross(c) for a,c in zip(points,points[1:]+points[:1]))>0:points.reverse()
        b=Batch(name)
        qing=key.startswith('Qing')
        for i,p in enumerate(points):
            if qing:
                if p.y<739:continue
            elif p.y<1065 or p.x< -1410:continue
            delta=points[(i+1)%n]-p
            L=delta.length
            # Ashlar follows a real lake edge. Lower tier darkens towards
            # the water line. Vary shape and stagger joints on each course.
            b.at(*p,0,atan2(delta.y,delta.x))
            for j in range(3 if qing else 1):
                count=max(1,round(L/(1.13+.244*j)))
                for k in range(count):
                    x=(k+.5+j*.24)*L/count
                    y=-.264+j*.296 if qing else -.12
                    h=.02+j*.187
                    width=L/count*.56
                    length=rng.uniform(.319,.536)
                    m=rng.choice(rocks)
                    shape=[(x+cos(t*tau/7)*width*rng.uniform(.84,1.17),
                            y+sin(t*tau/7)*length*rng.uniform(.79,1.17)) for t in range(7)]
                    cut=rng.uniform(.195,.249)
                    top=[(u+.77*(x-u)*.22,v+.174*(y-v),h+cut+rng.uniform(-.02,.045)) for u,v in shape]
                    b.face(top,m)
                    for t in range(7):
                        b.face([(*shape[t-1],h-.078),(*shape[t],h-.078),
                                top[t],top[t-1]],wet if not j else m)
            if rng.random()<.56:continue
            for k in range(8):
                x=rng.uniform(0,L)
                y=rng.uniform(-1.05,-.59)
                h=rng.uniform(.299,.731)
                for j in range(6):
                    angle=rng.uniform(0,tau)
                    d=Vector((cos(angle),sin(angle),0))
                    v=Vector((-d.y,d.x,0))*rng.uniform(.012,.027)
                    foot=Vector((x,y,.07))
                    mid=foot+d*.088+Vector((0,0,h*.61))
                    tip=mid+d*rng.uniform(.067,.244)+Vector((0,0,h*rng.uniform(.17,.4)))
                    m=leaf if rng.random()>.14 else dry
                    b.face([foot-v,foot+v,mid+v,mid-v],m)
                    b.face([mid-v,mid+v,tip],m)
        finish(group,b,key,LAKES)


def east(group):
    a=(-1067.797,1023.844,0,radians(146.762))
    b=Batch('五月花 · 中轴水渠的拼缝与青铜喷头').at(*a)
    for x0,x1 in [(-173,-55),(55,163)]:
        whole=(x1-x0)/3
        for i in range(3):
            x=x0+(i+.5)*whole
            span=whole-3.06
            for s in (-1,1):
                b.box(x,s*1.313,.229,span,.044,.052,clay)
                for k in range(1,round(span/1.18)):
                    t=x+span*(k/round(span/1.18)-.5)
                    b.flat(t,s*1.49,.311,.016,.382,seam)
                    b.box(t,s*1.296,.211,.015,.026,.194,seam)
            for j in range(-4,5):
                xx=x+span*j/10
                b.tube((xx,0,.061),(xx,0,.273),.052,brass,8,.042)
                b.tube((xx,0,.252),(xx,0,.289),.063,iron,8)
                b.tube((xx,0,.29),(xx,0,.326),.044,brass,8,.038)
                b.tube((xx,0,.326),(xx,0,.329),.026,iron,8)
    finish(group,b,'Mayflower',MAY)
    b=Batch('东门 · 校歌碑分石与台阶压边').at(*a)
    for j in range(4):
        z=.296+.145*j
        w=11-j*1.16
        d=18-j*1.21
        for side in (-1,1):
            x=251+side*w*.5
            b.box(x,0,z-.028,.042,d,.054,stone)
            for k in range(-7,8):
                y=(k+(j%2)*.5)*1.059
                if abs(y)>d/2-.114:continue
                b.box(x,y,z-.061,.014,.016,.151,seam)
                b.flat(x-.288*side,y,z+.004,.577,.014,mortar)
            for k in range(-4,5):
                u=(k+(j%2)*.5)*1.067
                if abs(u)>w*.5-.238:continue
                b.flat(251+u,side*(d/2-.293),z+.004,.017,.59,mortar)
    # Return the vertical cladding seams inside all 16 passages.
    for s in (-1,1):
        def at(d):return (357.1+.0104*d*d,s*(9.35+d))
        for i in range(8,31,3):
            x,y=at(i)
            xx,yy=at(i+2)
            az=atan2(yy-y,xx-x)
            for u,v in ((x,y),(xx,yy)):
                for k in range(1,5):
                    b.box(u,v,k*.844,.066,1.188,.014,seam,az)
            b.box((x+xx)*.5,(y+yy)*.5,4.097,
                  hypot(xx-x,yy-y),1.205,.051,mortar,az)
    finish(group,b,'EastGate',SONG)


def build(group):
    palette()
    for part in (library,dingxin,jingxin,residences,lakes,east):part(group)
