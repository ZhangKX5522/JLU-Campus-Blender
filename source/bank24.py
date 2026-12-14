"""Bank opposite Xiangyuan and the brick annex by Wenyuan Road.
See JLU-Summer-Game/references/rixin24.md. Local -Y points to Xiangyuan.
"""
from pathlib import Path
from math import cos, sin, pi
import bpy
import bmesh
import east_core as e
from rixin24 import _caption

OWNER = '中区 · 南排宿舍及体育场东侧附楼'
NAME = '求实路 · 中国银行及东侧红砖附楼'


def _prune(ob, test, expected=None):
    # The service block and the dormitory are disjoint islands. Remove only
    # whole islands, before adding the new red wing east of the old bounds.
    mesh = ob.data
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        stale = {v for v in bm.verts if test(*v.co)}
        assert stale and all(not any(n not in stale for n in edge.verts)
                             for v in stale for edge in v.link_edges)
        if expected is not None:
            assert len(stale) == expected, (ob.name, len(stale))
        bmesh.ops.delete(bm, geom=list(stale), context='VERTS')
        bm.to_mesh(mesh)
        mesh.update()
    finally:
        bm.free()


def _inscription(b, root, faces, ink, paint):
    chinese = bpy.data.fonts.load(str(Path(root)/'tools/typeface/MaShanZheng-Regular.ttf'))
    letter = bpy.data.curves.new('Bank letter', 'FONT')
    try:
        cn = _caption(chinese)
        latin = _caption(letter.font)
        for f, u, v, z in faces:
            f.box(u+.25,v-.096,z-.417,13.79,.151,.041,ink)
            # Round red seal, square opening and vertical strokes.
            def pt(t):
                return (u-5.92+.671*cos(t), v, z+.671*sin(t))
            for i in range(24):
                f.line(*pt(pi*i/12), *pt(pi*(i+1)/12), .077, paint)
            for s in (-1,1):
                f.box(u-5.92+s*.28, v, z, .099, .121, .412, paint)
                f.box(u-5.92, v, z+s*.166, .558, .121, .102, paint)
                f.box(u-5.92, v, z+s*.422, .132, .121, .45, paint)
            cn(f, '中国银行', u-2.75, v, z, 1.094, ink, 1.077)
            for i, ch in enumerate('BANK OF CHINA'):
                if ch != ' ':
                    latin(f, ch, u+.051+.585*i, v, z-.06, .641, ink)
    finally:
        bpy.data.fonts.remove(chinese, do_unlink=True)
        bpy.data.curves.remove(letter)


def _bank(b, root):
    stone = e.mat('银行 · 浅砂岩石材','cba881',.73,0,'e8d4b0',5,.005)
    cream = e.mat('银行 · 米白干挂石材','cfbfa8',.69,0,'e6e2db',4,.004)
    grey = e.mat('银行 · 灰白洞口','afa9a0',.61,0,'d5cfc6',5,.007)
    reed = e.mat('银行 · 竖向木纹铝板','87512b',.47,.11)
    red = e.mat('银行 · 红色烤漆','ba1734',.39,.12)
    ink = e.mat('银行 · 深灰金属','292934',.36,.43)
    pane = e.mat('银行 · 蓝色反射玻璃','244870',.16,.51)
    north, west, south, east = e.shell(b, 5., .8, 20., 33.6, 8.37, stone, lip=.26)
    north.joints(0,20.,8.42,pitch=20,step=.78)
    # Pale deep surround, three narrow blue lights, fourth bay at stair head.
    north.box(0,.14,3.14,14.2,.33,6.28,cream)
    for z in range(1,8): north.sheet(0,.32,z*.78,14.2,.022,e.joint)
    for s in (-1,1):
        north.box(s*7.02,.39,3.43,1.12,.86,6.86,grey)
    # Keep a clear sightline to the lower rim of the seal at eye level.
    north.box(0,.39,6.39,13.,.86,.94,grey)
    for u in (-5.92,-3.85,-1.62,1.94,4.39,6.55):
        north.box(u,.308,7.353,.068,.62,.122,ink)
    for i in range(4):
        u = (i-1.5)*2.93
        base = (.105,.39,.39,3.72)[i]
        north.box(u,.337,(base+5.77)/2,1.45,.122,5.77-base,ink)
        north.sheet(u,.414,(base+5.77)/2,1.34,5.66-base,pane)
        if i < 3: north.sheet(u,.417,3.45,1.38,.065,ink)
    north.box(-4.395,.461,1.38,1.32,.12,2.55,e.shades[1])
    north.box(-4.395,.55,1.38,.052,.078,2.55,ink)
    for s in (-1,1): north.box(-4.395+s*.123,.608,1.27,.035,.064,.705,e.zinc)
    north.box(-5.79,.536,1.14,.64,.43,2.09,e.zinc)
    north.box(-5.79,.782,1.94,.64,.084,.51,e.warm)
    north.box(-4.1,.73,.064,4.38,1.67,.128,grey)
    # Exterior return stair on the service side. The dark treads sit on
    # a solid sloping cheek, with a separate landing and two guard rails.
    foot, top, end = -.74, 3.65, 5.62
    for i in range(20):
        u = foot+(i+.5)*(top-foot)/20
        h = .12+3.6*(i+1)/20
        north.box(u,1.06,h*.5,(top-foot)/20+.002,1.31,h,grey)
        north.box(u,1.068,h+.015,(top-foot)/20+.008,1.355,.046,ink)
    north.box((top+end)/2,1.06,1.86,end-top,1.31,3.72,grey)
    for v in (.464,1.68):
        for i in range(11):
            x, z = foot+(top-foot)*i/10, .29+3.48*i/10
            north.line(x,v,z,x,v,z+1.01,.027,ink)
        for h in (.56,1.01):
            north.line(foot,v,.29+h,top,v,3.77+h,.032,ink)
            north.line(top,v,3.77+h,end,v,3.77+h,.032,ink)
        for j in range(1,6):
            u = top+(end-top)*j/5
            north.line(u,v,3.72,u,v,4.78,.025,ink)
    north.line(end,.464,4.78,end,1.68,4.78,.031,ink)
    for i in range(7):
        v = .464+i*.202
        north.line(end,v,3.72,end,v,4.78,.021,ink)
    # Single-storey glazed arcade below the slatted screen on the field side.
    west.box(0,.063,4.22,33.58,.185,8.44,cream)
    west.joints(0,33.56,8.4,pitch=4.2,step=.78,off=.16)
    west.curtain(3.18,20.67,.12,3.14,14,2,pane,.193,ink)
    west.box(3.18,.346,4.95,20.72,.43,3.19,reed)
    for i in range(80):
        west.box(3.18+(i-39.5)*.257,.622,4.96,.088,.171,3.19,stone)
    for x in (-4.1,3.18,10.46):
        west.box(x,.658,5.17,1.18,.16,1.58,ink)
        west.sheet(x,.754,5.17,1.06,1.46,pane)
    west.box(3.18,.61,3.31,20.78,.35,.194,red)
    for x in (-13.55,-11.18,-8.81):
        west.box(x,.212,5.29,.87,.14,2.35,ink)
        west.sheet(x,.302,5.29,.74,2.19,pane)
    _inscription(b,root,[(north,0,.638,7.79),(west,2.7,.368,7.68)],ink,red)
    south.joints(0,20,8.4,pitch=5.,step=.78)
    south.bays(0,17.7,5,2,.14,3.85,.54,1.71)
    east.bays(0,30.3,8,2,.14,3.83,.57,1.68)


def _annex(b):
    clay = e.mat('附楼 · 红色陶板','a24532',.74,0,'cb6c51',4,.006)
    line = e.mat('附楼 · 深色陶板缝','7d3e35',.78)
    cap = e.mat('附楼 · 赭石铝压顶','873e31',.64)
    def slits(f,w,n):
        for i in range(1,round(w/.8)):
            f.sheet(w*(i/round(w/.8)-.5),.018,6.14,.019,11.83,line)
        for i in range(1,15):
            f.sheet(0,.019,i*.814,w,.014,line)
        for j in range(2):
            z=6.17+3.33*j
            for k in range(n):
                u=w*((k+.5)/n-.5)
                f.box(u,.071,z,w/n*.61,.112,1.08,e.ash)
                f.sheet(u,.139,z,w/n*.61-.145,.92,e.shades[(j+k)%4])
                f.sheet(u,.153,z,.065,.93,e.zinc)
            f.box(0,.21,z+.51,w-.34,.49,.154,cap)
    # The open angle of the L encloses the narrow parking court.
    front, west, rear, east = e.shell(b,-36.02,-4.85,12.2,34.7,11.89,clay,lip=.53)
    slits(front,12.2,3)
    slits(west,34.7,9)
    slits(rear,12.2,3)
    for u in (-15.1, 2.9, 13.32):
        west.line(u,.34,.29,u,.34,12.16,.1,e.zinc)
        for z in (6.89,10.22):
            west.box(u+1.02,.448,z,.96,.68,.59,e.ash)
            west.sheet(u+1.02,.797,z,.66,.444,e.lintel)
    n, w, s, _ = e.shell(b,-24.53,7.38,10.79,10.25,11.89,clay,lip=.53)
    slits(n,10.79,3)
    slits(w,10.25,3)
    slits(s,10.79,3)
    east.bays(0,32.,8,3,.16,3.85,.58,1.52)
    # Wenyuan Road return, two rounded ends joined by bands of glazing.
    b.box(-44.08,-2.6,6.,3.96,11.5,12.,clay)
    for y, a in ((-8.35,180),(3.15,90)):
        for z,h,m in ((0,3.9,clay),(3.9,2.38,e.glass2),(6.28,1.68,clay),
                      (7.96,2.37,e.glass2),(10.33,1.86,clay)):
            e.arc(b,-42.11,y,3.95,z,h,a,a+90,m,12,slice_top=z>10.)
    edge=e.Side(b,-46.06,-2.6,-90)
    for z in (3.9,7.96):
        edge.curtain(0,11.48,z,2.37,7,1,e.glass2,.085,e.zinc)
    b.flat(-44.08,-2.6,12.19,3.96,11.5,clay)


def _forecourt(b):
    floor = e.mat('火烧花岗岩 · 文苑路方砖','aaa69f',.8,0,'cac5bf',7,.005)
    edge = e.mat('火烧花岗岩 · 文苑灰带','757777',.8)
    # These corners stay inside the street verges. The northern edge
    # overlaps the existing dining forecourt without covering its steps.
    b.flat(-13.5,-2.85,.076,67.,50.7,floor)
    for y in (-24.3,-20.15):
        b.flat(-13.5,y,.08,66.7,.47,edge)
    for x in (-26.15,-8.88,17.2):
        b.flat(x,.81,.081,.36,42.5,edge)
    for i in range(7):
        b.flat(-26.45,-15.8+i*2.6,.084,5.12,.084,e.line)
    b.flat(-23.92,-8.,.084,.084,15.71,e.line)
    for x,y,w in ((-25.18,-24.76,23.48),(11.1,-23.08,15.46)):
        b.box(x,y,.173,w,1.54,.214,e.plinth)
        b.flat(x,y,.284,w-.24,1.29,e.grass2)


def apply(root):
    scene = bpy.context.scene
    if NAME in scene.objects:
        return scene.objects[NAME]
    _prune(scene.objects[OWNER],lambda x,y,z: x > -445.)
    # Roof caps from align_fabric18 are a separate campus-wide mesh.
    # This range covers both the 2.3 and relocated 2.4 service block.
    _prune(scene.objects['校园 · 屋面泛水、压盖和接缝'],
           lambda x,y,z: -428 < x < -391 and 820 < y < 867 and 7.06 < z < 7.36,
           expected=304)
    if not hasattr(e,'zinc'):
        e.palette()
    b = e.Batch(NAME).at(-411.,839.,0.,e.D(-9.4))
    _forecourt(b)
    _bank(b,root)
    _annex(b)
    obj = b.finish()
    obj['reference'] = 'https://map.jlu.edu.cn/sj/qwn/tiles/node291/cf_2/l_0/c_0/tile_0.jpg'
    bpy.context.view_layer.update()
    print('Xiangyuan and bank',len(obj.data.loop_triangles),'triangles')
    return obj
