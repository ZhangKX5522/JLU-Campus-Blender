"""JLU Campus 2.0 exterior layers. Blender metres, Z up.

Keep the 1.8 shells, glass and traversable paving unaltered. Only objects with
the 'campus_batch' property are exported by the Godot side.
"""
from math import cos, sin, pi, radians, tau
from random import Random

import bpy
from mathutils import Vector
from core import Batch, mat

NORTH='https://hqc.jlu.edu.cn/info/1106/4531.htm'
SOUTH='https://hqserver.jlu.edu.cn/info/1021/11906.htm'
SPORT='https://news.jlu.edu.cn/info/1021/48921.htm'
LAKES='https://www.jlu.edu.cn/info/1111/31858.htm'


def build(group):
    # The object allocation order is stable, the game export sorts by name.
    graphite=mat('窗扇 · 氧化铝','29343d',.31,.47)
    reveal=mat('窗扇 · 内压条','515860',.36,.51)
    pale=mat('窗台 · 浅色石帽','cfbda1',.66,0,'ebd8b9',5.2,.001)
    mortar=mat('窗台 · 退缝','98866d',.74,0,'baa788',4.,.002)
    sill=mat('滴水 · 灰金属','877e72',.4,.38)
    rubber=mat('开启扇 · 密封条','23292c',.71)
    anodised=mat('开启扇 · 铝压边','839094',.33,.61)
    pane=mat('开启扇 · 镀膜玻璃','4c6878',.124,.45)
    iron=mat('庭院灯 · 黑漆铸铁','31363b',.39,.4,'484743',35,.0007)
    trim=mat('庭院灯 · 翻边','706655',.33,.54)
    panel=mat('庭院灯 · 单晶硅','324356',.19,.44)
    frost=mat('庭院灯 · 磨砂灯罩','e2ddd1',.38)
    bs=frost.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value=(1.,.59,.26,1.)
    bs.inputs['Emission Strength'].default_value=1.14
    frost['campus_lens']=True

    def finish(batch,key,ref,distance,lamps=None):
        ob=batch.finish(False)
        group.objects.link(ob)
        ob['campus_batch']=key
        ob['campus_range']=distance
        ob['reference']=ref
        if lamps:
            ob['campus_lamps']=[float(v) for p in lamps for v in p]
        return ob

    # The north wing already has a centre rail and two transoms in 1.8.
    # The lawn-facing windows are one piece. Do not float new glass over it.
    dx=bpy.data.objects['鼎新 · 主楼南北翼 · 九开间']
    sx=dx.scale.x
    assert abs(sx-.945)<.001
    for sign,key,title,ref in [(-1,'North','北',NORTH),(1,'South','南',SOUTH)]:
        b=Batch('鼎新 · '+title+'立面石帽、窗框和挑檐')
        def face(x,t,z,w,d,h,m):
            b.box(x*sx,213.+sign*t,dx.location.z+z,w*sx,d,h,m)
        pitch=(41.6-7.3)/9
        span=pitch*.57
        for side in (-1,1):
            mid=33.4*side
            for bay in range(-4,5):
                x=mid+pitch*bay
                for k in range(7):
                    z=.88+4.05*k
                    if sign>0:
                        for level in (.58,.812):
                            face(x,17.397,z+level*2.42,span,.072,.065,graphite)
                        face(x,17.442,z-.065,span+.12,.31,.134,mortar)
                    for flank in (-1,1):
                        face(x+flank*span*.485,17.41,z+1.21,.085,.097,2.42,graphite)
                        face(x+flank*span*.274,17.418,z+1.21,.061,.092,2.42,graphite)
                    face(x,17.426,z+2.397,span+.041,.099,.082,graphite)
                    face(x,17.43,z+.024,span,.095,.069,reveal)
                    face(x,17.61,z-.033,span+.131,.043,.058,sill)
            for bay in range(10):
                x=mid+pitch*(bay-4.5)
                # Pale cap and a recessed drip below the narrower upper pier.
                face(x,17.492,24.24,1.71,.346,.164,pale)
                face(x,17.49,24.124,1.62,.292,.068,mortar)
            # The recessed attic sits behind the drip course. The northern
            # glass already has a lintel, the south still needs two rails.
            top_pitch=(41.6-1.95-2.5)/9
            top_span=top_pitch-.48
            for j in range(-4,5):
                x=mid+j*top_pitch
                for flank in (-1.,1.):
                    face(x+flank*top_span*.277,16.379,30.48,.075,.066,3.04,graphite)
                if sign>0:
                    face(x,16.403,29.532,top_span,.086,.092,graphite)
                    face(x,16.403,30.895,top_span,.086,.092,graphite)
            face(mid,17.748,28.206,42.65,.135,.081,mortar)
            face(mid,19.878,32.004,46.84,.093,.073,sill)
            # Horizontal stone band wraps around the outer brick corner.
            for level in range(1,7):
                face(side*52.46,17.275,level*4.05+.18,4.22,.215,.126,pale)
                face(side*54.273,15.46,level*4.05+.18,.286,3.72,.126,pale)
        finish(b,'Dingxin'+key,ref,242.)

        # Both official views show seven two-light windows in the tower.
        # The legacy core has six bays. A continuous opaque backing and
        # returned brick cheeks bury it without disturbing the portico.
        b=Batch('鼎新 · '+title+'立面中塔七开间')
        stone=bpy.data.materials['鼎新楼 | 浅米色砂岩']
        brick=bpy.data.materials['鼎新楼 | 绛红陶砖']
        band=bpy.data.materials['鼎新楼 | 檐口石材']
        glasses=[bpy.data.materials['鼎新楼 | 镀膜玻璃 '+str(i)] for i in range(6)]
        def ribbon(x,t,z,w,h,m):
            points=[((x+u*w)*sx,213.+sign*t,dx.location.z+z+v*h)
                    for u,v in [(-.5,0.),(.5,0.),(.5,1.),(-.5,1.)]]
            b.face(points if sign<0 else points[::-1],m)
        face(0.,20.55,24.73,21.94,1.17,23.45,graphite)
        face(0.,19.68,39.04,23.96,1.437,4.73,graphite)
        for side in (-1.,1.):
            face(side*12.655,20.543,24.744,3.48,1.29,23.51,brick)
            for k in range(4,9):
                face(side*12.64,21.19,k*4.05+.134,3.55,.087,.148,pale)
                face(side*14.39,20.567,k*4.05+.134,.083,1.346,.148,pale)
            face(side*11.67,20.246,39.076,1.64,1.42,4.83,stone)
        for k in range(6):
            x=(k-2.5)*3.35
            face(x,21.33,24.75,1.651,.594,23.41,stone)
            face(x,21.657,24.75,1.125,.139,23.41,band)
            for j in range(14,36):
                face(x,21.73,j*1.0125+.027,1.13,.018,.02,mortar)
            face(x,20.52,39.06,1.68,.72,4.78,stone)
            for side in (-1,1):
                face(x+side*.469,20.927,39.06,.265,.198,4.78,band)
        face(0.,20.554,36.368,29.91,2.594,.684,band)
        face(0.,20.548,35.949,29.55,2.598,.163,mortar)
        face(0.,22.626,41.519,34.03,.106,.089,sill)
        for bay in range(-3,4):
            x=bay*3.35
            for k in range(3,10):
                top=k==9
                z=36.709 if top else k*4.05+.501
                h=4.58 if top else (3.09 if k==8 else 4.038)
                t=20.425 if top else 21.167
                ribbon(x,t,z,1.748,h,glasses[(bay*3+k*7)%6])
                face(x,t+.05,z+.5*h,.081,.094,h,graphite)
                for level in (.012,.216,.612,.783):
                    face(x,t+.044,z+level*h,1.79,.083,.084,graphite)
        tower=finish(b,'Tower'+key,ref,704.)
        tower['campus_bays']=7

    # Small opening lights are paired with the existing fixed panes on
    # the recessed short ends. Their upper edge stays fixed in wet weather.
    for sign,key,title in [(-1,'North','北'),(1,'South','南')]:
        b=Batch('宋治平体育馆 · '+title+'端外开上悬窗')
        b.at(205.5,659.2,0,radians(7.4))
        bays=[(-25.7,-21.6),(-18.4,-15.6),(-14.45,-11.45),(-5.7,2.32),
              (6.,7.36),(9.48,13.4),(20.76,24.32)]
        for start,end in bays:
            count=max(1,round((end-start)/1.28))
            step=(end-start)/count
            for i in range(0,count,2):
                x=start+step*(i+.5)
                # Dimensions measured relative to the horizontal subdivision
                # already built in gym.song(). The tilt is estimated.
                def hinge(u,v,h):
                    return (x+u,sign*(80.51+v+.342*h),15.117-.94*h)
                def rail(a,d,r,m):
                    b.tube(hinge(*a),hinge(*d),r,m,6)
                r=(step-.095)*.5
                for f in (-1,1):
                    u=f*r
                    rail((u,0,0),(u,0,.906),.034,graphite)
                    rail((u,.028,0),(u,.028,.906),.01,anodised)
                    b.tube((x+u,sign*80.428,14.41),hinge(u,0,.668),.015,anodised,6)
                for h in (0.,.906):
                    rail((-r,0,h),(r,0,h),.039,rubber)
                pts=[hinge(-r,0,0),hinge(r,0,0),hinge(r,0,.906),hinge(-r,0,.906)]
                b.face(pts if sign>0 else pts[::-1],pane)
        finish(b,'Gym'+key,SPORT,177.)

    # Yanhu's south shore. Approximate placement along the existing bank,
    # facing back onto the promenade. Do not add lamp posts on walkable tiles.
    b=Batch('晏湖 · 太阳能弯臂庭院灯')
    lamps=[]
    az=radians(146.762)
    for u,v in [(227,72.6),(242,72.6),(254,73.42),(278,72.6),
                (290,72.6),(306,72.6),(322,67.1)]:
        x=-1067.797+cos(az)*u-sin(az)*v
        y=1023.844+sin(az)*u+cos(az)*v
        b.at(x,y,-.055,az-pi/2)
        def turn(t,z,h,r,material=iron,n=12,r2=None):
            b.tube((t,0,z),(t,0,h),r,material,n,r2)
        turn(0,-.10,.073,.174,mortar)
        turn(0,.074,.141,.149)
        turn(0,.14,.601,.105,r2=.072)
        turn(0,.601,3.96,.057,r2=.039)
        for z in [.142,.551,.603,3.36,3.569,3.878]:
            turn(0,z,z+.026,.11 if z<.6 else .071,trim)
        # Quarter-turn swan neck, four tapered corner stays, cap & finial.
        t=.388
        p=(0,0,3.437)
        for j in range(1,13):
            a=pi*j/12
            q=(t*(1.-cos(a)),0,3.437+.288*sin(a))
            b.tube(p,q,.031,iron,8)
            p=q
        turn(2*t,3.388,3.461,.048)
        turn(2*t,3.257,3.388,.235,iron,8,.072)
        turn(2*t,3.229,3.259,.242,trim,8)
        turn(2*t,2.887,3.232,.114,frost,8,.195)
        for j in range(4):
            a=j*pi/2+pi/4
            b.tube((2*t+.119*cos(a),.119*sin(a),2.887),
                   (2*t+.208*cos(a),.208*sin(a),3.24),.016,iron,6)
        turn(2*t,2.842,2.891,.119,iron,8,.149)
        turn(2*t,2.729,2.844,.02,iron,8,.09)
        lamps.append(b.tr(2*t,0,3.06))
        # Photovoltaic cells in a projecting tilted silver frame.
        def panel_point(a,d,offset=0.):
            return (a,d,3.97+.417*a+offset)
        corners=[(-.427,-.295),(.427,-.295),(.427,.295),(-.427,.295)]
        b.face([panel_point(*p) for p in corners],panel)
        b.face([panel_point(*p,-.022) for p in reversed(corners)],graphite)
        for i in range(4):
            b.tube(panel_point(*corners[i]),panel_point(*corners[i-1]),.025,anodised,6)
        for i in range(-3,4):
            b.tube(panel_point(i*.109,-.279,.005),panel_point(i*.109,.279,.005),.004,anodised,4)
        b.tube(panel_point(-.412,0,.005),panel_point(.412,0,.005),.004,anodised,4)
    finish(b,'Yanhu',LAKES,172.,lamps)

    b=Batch('清湖 · 南湖环路草坪灯')
    lamps=[]
    for x,y,z in [(14.57,692.82,-.055),(11.02,710.79,-.055),(6.26,736.35,.057),
                  (14.04,759.16,.057),(23.90,780.65,.065),(64.25,780.56,-.055),
                  (79.01,770.35,-.055),(112.19,761.47,-.055),(126.20,741.32,.065),
                  (133.08,707.43,.057),(131.93,685.04,.065)]:
        b.at(x,y,z)
        for z1,z2,r,r2,m in [(-.075,.046,.144,.144,mortar),(.045,.085,.125,.121,iron),
                              (.082,.472,.088,.072,iron),(.468,.501,.093,.093,trim),
                              (.499,.692,.083,.083,frost),(.69,.713,.116,.116,iron),
                              (.71,.764,.111,.038,iron)]:
            b.tube((0,0,z1),(0,0,z2),r,m,12,r2)
        for k in range(4):
            a=k*pi/2
            b.box(.084*cos(a),.084*sin(a),.596,.013,.013,.195,iron)
        lamps.append(b.tr(0,0,.597))
    finish(b,'Qinghu',LAKES,118.,lamps)


def orchard(group):
    """Use full leaf meshes for the same 23 fruit trees as the game's spring layer."""
    rng=Random(201009)
    positions=[(-47.3+j*5.9,991.7-j*1.91) for j in range(4)]
    positions.extend((-26.2+j*1.4,1010+j*5.91) for j in range(8))
    positions.extend((-21.25+j*1.4,1008.57+j*5.91) for j in range(2,8))
    positions.extend([(-856.28,628.2),(-861.58,629.52),(-857.6,633.5),(-862.9,634.82),(-858.92,638.8)])
    graph=bpy.context.evaluated_depsgraph_get()
    for i,(x,y) in enumerate(positions):
        hit,p,_,_,ob,_=bpy.context.scene.ray_cast(graph,(x,y,1.4),(0.,0.,-1.),distance=2.)
        assert hit,(x,y)
        z=p.z
        assert -.15<z<.42,(x,y,z,ob.name)
        mesh=bpy.data.meshes['乔木 · %02d / 1'%(0 if i%3 else 1)]
        label='南苑' if i<18 else '北门'
        obj=bpy.data.objects.new(label+' · 花木 %02d'%(i+1),mesh)
        group.objects.link(obj)
        obj.location=(x,y,z)
        obj.rotation_euler.z=rng.random()*tau
        bounds=[Vector(v) for v in obj.bound_box]
        sizes=[max(v[j] for v in bounds)-min(v[j] for v in bounds) for j in range(3)]
        w=rng.uniform(3.8,4.8)
        obj.scale=(w/sizes[0],w/sizes[1],rng.uniform(4.2,5.2)/sizes[2])
        obj['campus_orchard']=True
