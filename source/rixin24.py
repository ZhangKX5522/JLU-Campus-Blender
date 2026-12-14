"""North elevations on Qiushi Road. See JLU-Summer-Game/references/rixin24.md.

The local +X axis is west. Local -Y faces the athletics field. All entry
planes also occur in tools/facade/forge.py and tools/check_rixin23.gd.
"""
from pathlib import Path
import bpy
import bmesh
import numpy as np
import east_core as e

RIXIN = (-326.7, 909., -9.)
DINING = (-229.4, 883.5, -10.1)
STREET = 'https://map.jlu.edu.cn/sj/qwn/tiles/node{}/cf_0/l_0/c_0/tile_0.jpg'
DINING_OBJECT = '南苑 · 北侧配套楼 · 平顶围院'


def _caption(font):
    # Bundled OFL font. Keep the outlines inside the building's one mesh.
    cache = {}
    def draw(f, text, u, v, z, size, m, pitch=1.16, vertical=False):
        for k, ch in enumerate(text):
            key = (ch, vertical)
            if key not in cache:
                curve = bpy.data.curves.new('North sign', 'FONT')
                curve.font = font
                curve.body = ch
                curve.resolution_u = 2
                curve.extrude = .025 if vertical else 0
                tmp = bpy.data.objects.new('North sign', curve)
                bpy.context.scene.collection.objects.link(tmp)
                geo = tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())
                mesh = geo.to_mesh()
                pts = np.array([tuple(v.co) for v in mesh.vertices])
                lo, hi = pts.min(0), pts.max(0)
                cache[key] = ((pts-(lo+hi)*.5)/max(hi-lo), [tuple(p.vertices) for p in mesh.polygons])
                geo.to_mesh_clear()
                bpy.data.objects.remove(tmp, do_unlink=True)
                bpy.data.curves.remove(curve)
            points, polys = cache[key]
            d = (k-(len(text)-1)*.5)*size*pitch
            f.b.geom([f.p(u+(0 if vertical else d)+x*size, v+a*size,
                          z+(-d if vertical else 0)+y*size) for x, y, a in points], polys, m)
    return draw


def _frontage(b, lamp):
    # At the road edge the gap between the granite balls is clear for a
    # walking avatar. The small core gives the game baker a vertical face
    # tall enough to register as a solid even on the low tessellated globe.
    stone = e.mat('日新楼 | 芝麻灰花岗岩', 'a39f98', .76, 0, 'd1ccc2', 12., .008)
    metal = e.mat('日新楼 | 路灯灰铝壳', '53575f', .37, .37)
    for sign in (-1, 1):
        for i in range(10):
            u = sign*(19.1+i*1.69)
            v = -50.95-.051*u
            b.tube((u,v,.015), (u,v,.137), .228, stone, 12, .204)
            b.tube((u,v,.12), (u,v,.176), .18, stone, 10)
            b.tube((u,v,.071), (u,v,.421), .138, stone, 8)
            b.ball(u, v, .342, .224, .224, .217, stone, 12, 7)
        # Two double bows crossing at right angles beneath four flat heads.
        for offset in (17.35, 34.95):
            u = sign*offset
            v = -50.95-.051*u
            b.box(u, v, .32, .32, .32, .63, metal)
            b.tube((u,v,.41), (u,v,6.15), .118, metal, 8, .083)
            b.box(u, v, 5.97, .245, .245, .86, metal)
            for k in range(4):
                a = k*e.pi/2 + .48
                def p(t):
                    d = .064+1.13*(1-e.cos(t*e.pi/2))
                    return (u+d*e.cos(a), v+d*e.sin(a), 6.24+1.06*e.sin(t*e.pi/2))
                for j in range(5):
                    b.tube(p(j/5), p((j+1)/5), .034, metal, 5)
                x, y, z = p(1.)
                b.box(x, y, z, .52, .36, .194, metal, a)
                b.box(x, y, z-.099, .408, .282, .035, lamp, a)


def _rixin(caption):
    x, y, angle = RIXIN
    b = e.Batch('日新楼 · 求实路北门').at(x, y, 0, e.D(angle))
    def mat(name, *args):
        return e.mat('日新楼 | '+name, *args)
    stone = mat('浅灰干挂石材', 'd6d4cb', .68, 0, 'f1efe8', 3, .004)
    seam = mat('浅石竖缝', '969793', .76)
    ink = mat('炭灰铝板', '282c34', .33, .37)
    edge = mat('折板收边', '737d84', .34, .65)
    web = mat('深灰折板', '343b41', .42, .38)
    panel = mat('窗间铝板', '6a7774', .35, .35)
    mirror = mat('蓝灰镀膜玻璃', '284a61', .16, .52)
    jamb = mat('深灰磨光石材', '3d3c3a', .44, .09, '534e4a', 4, .007)
    # Reclaim the slot name when upgrading a 2.3 scene. The old lettering
    # was almost black. The north-facing raised letters catch copper light.
    old_title = bpy.data.materials.get('日新楼 | 楼名金属字')
    if old_title:
        old_title.name = '日新楼 | 楼名旧漆'
    title = mat('楼名金属字', 'c87945', .37, .39)
    red = mat('门楣红漆', 'ab4229', .43, .14)
    scarlet = mat('展板朱红', 'ad2927')
    cream = mat('展板浅金', 'fee3a5')
    milk = mat('灯罩白边', 'fcf5df')
    trims = [mat('彩釉竖板 '+str(i), c, .44, .18) for i, c in
             enumerate(('987246','668437','315783','91aaa5'))]
    front, west, south, east = e.shell(b, 0, 0, 59.6, 82.2, 24.42, stone, lip=.74)

    # The cantilevered north end consists of two projecting, stone-clad
    # piers, three window ribbons in each and a recessed central lobby.
    for sign in (-1, 1):
        mid = sign*22.2
        front.box(mid, 1.12, 12.5, 15.2, 2.4, 25., stone)
        front.box(mid, 1.15, 25.08, 15.3, 2.53, .17, e.zinc)
        for j in range(5):
            z = .55+4.84*j
            front.sheet(mid, 2.329, z, 15.2, .025, seam)
            front.sheet(mid, 2.329, z+3.93, 15.2, .025, seam)
            for i in range(29):
                u = mid+15.2*((i+.5)/29-.5)
                if i: front.sheet(u-7.6/29, 2.333, z+1.96, .019, 3.92, seam)
                front.sheet(u, 2.333, z+.98*(1+(i+2*j)%3), 15.2/29, .019, seam)
        for i in range(3):
            u = sign*(17.8+i*2.8)
            front.box(u, 2.35, 12.43, 1.86, .094, 23.42, ink)
            for s in (-1, 1):
                front.box(u+s*.955, 2.47, 12.43, .11, .38, 23.47, stone)
            for j in range(5):
                z = .81+j*4.84
                front.sheet(u, 2.41, z+1.87, 1.73, 3.65, mirror)
                for h in (1.21, 2.51):
                    front.sheet(u, 2.429, z+h, 1.76, .062, ink)
                front.sheet(u, 2.432, z+1.84, .059, 1.29, ink)
                if j != 4:
                    front.sheet(u, 2.406, z+4.24, 1.74, 1.01, panel)
                    b.tube(front.p(u, 2.42, z+4.21), front.p(u, 2.51, z+4.21), .112, e.brass, 10)
                if 0 < j < 4 and (i+j+sign)%3 == 0:
                    # Top-hung half lights, caught in different positions.
                    b.face([front.p(u+t, v, z+h) for t, v, h in
                            ((0,2.81,1.21),(.85,2.81,1.21),(.85,2.44,2.51),(0,2.44,2.51))], mirror)
                    front.box(u+.42, 2.81, z+1.21, .92, .066, .092, ink)
                    for t in (0, .85):
                        front.line(u+t, 2.81, z+1.21, u+t, 2.44, z+2.51, .037, ink)
    caption(front, '日新楼', 27.12, 2.422, 16.86, 1.58, title, 4.84/1.58, True)
    front.curtain(0, 29.2, 4.41, 5.19, 11, 1, mirror, .21, ink)
    front.box(0, .53, 9.92, 29.2, 1.11, .92, ink)
    front.curtain(0, 29.2, 10.41, 14.25, 20, 12, mirror, .71, ink)
    front.box(0, .53, 24.91, 29.2, 1.11, .5, ink)
    for i in range(5):
        mid = (i-2)*5.52
        # Each group has one straight fin between two offset blades.
        for k in (-1, 0, 1):
            a = mid+1.34*k
            h = 11.96+((2*i+(k==1))%5)*2.17
            t = a+.82*k
            path = [(t,9.37),(t,h),(a,h+1.59),(a,25.)] if k else [(a,9.37),(a,25.)]
            for (u, z), (v, y) in zip(path, path[1:]):
                for s in (-1, 1):
                    p = [front.p(j+s*.143, d, r) for j, d, r in
                         ((u,.74,z),(u,1.45,z),(v,1.45,y),(v,.74,y))]
                    b.face(p if s == 1 else p[::-1], web)
                for d, m, w in ((1.45,web,.143),(1.462,edge,.069)):
                    b.face([front.p(j+s*w, d, r) for j, r, s in
                            ((u,z,-1),(u,z,1),(v,y,1),(v,y,-1))], m)
            front.box(t, 1.095, 9.37, .286, .71, .042, web)
            front.box(a, 1.095, 25., .286, .71, .042, web)
    front.entrance(11.15, 5.1, 1, 2.55, 0, 5, False, False)
    front.box(0, 1.46, 5.09, 12.78, 2.97, .52, jamb)
    front.box(0, 2.84, 4.36, 11.6, .53, .29, red)
    front.box(0, 1.659, 7.34, 12.63, 2.6, 4.1, ink)
    front.box(0, 2.997, 7.34, 12.24, .125, 3.79, scarlet)
    caption(front, '吉林大学日新楼', .8, 3.087, 7.36, 1.04, cream, 1.31)
    for k, m in enumerate((trims[0], trims[1], cream, trims[3], trims[0])):
        front.sheet(-5.08, 3.077, 5.85+k*.742, 1.91, .703, m)
    for s, text in ((-1, '梅菜扣肉饼'), (1, '正新鸡排')):
        front.box(s*6.12, 1.44, 2.455, .69, 2.92, 4.91, jamb)
        a = s*10.53
        front.curtain(a, 8.12, .15, 3., 6, 2, mirror, .217, ink)
        front.box(a, .34, 3.84, 8.12, .48, 1.42, ink)
        for z in (3.18, 4.51): front.sheet(a, .603, z, 8.12, .061, milk)
        caption(front, text, a, .622, 3.84, .72, milk, 1.38)
        front.box(a, .31, 2.79, 8.02, .16, .48, ink)
        front.sheet(a, .408, 2.79, 7.88, .31, red)
        for i in range(6):
            front.sheet(a+8.12*((i+.5)/6-.5), .373, 2.32, 1.11, .28, stone)

        # Street corners are low, dark two-storey glazed volumes with a
        # light parapet. They terminate ahead of the stone-clad wings.
        ax = s*33.35
        sides = e.shell(b, ax, -34.45, 7.3, 24.3, 10.18, ink, lip=.38)
        b.box(ax, -34.45, 10.14, 7.95, 24.95, .97, stone)
        for f, span, n in ((sides[0], 6.6, 2), (sides[1 if s>0 else 3], 23.3, 6), (sides[2], 6.6, 2)):
            for i in range(n):
                u = span*((i+.5)/n-.5)
                for j in range(2):
                    f.curtain(u, span/n-.34, .43+j*4.81, 4.09, 2, 2, mirror, .13, ink)
        sides[0].box(2.48*s, .22, 4.83, 1.84, .51, 9.62, ink)

    # The south skylight end is glazed. Lower coloured spandrels are
    # interrupted by the shopfront and by the secondary door on each face.
    for f, width, n in ((south, 59.6, 19), (west, 82.2, 26), (east, 82.2, 26)):
        rear = f is south
        f.joints(0, width-.15, 24.38, pitch=1.6, step=1.21, off=.018)
        if rear:
            f.curtain(0, 28.4, 14.54, 9.75, 20, 3, mirror, .18, ink)
        for j in range(4):
            for i in range(n):
                u = width*((i+.5)/n-.5)
                if not rear and j == 0 and (u if f is west else -u) < -22.3: continue
                if rear and j >= 2 and abs(u) < 15.: continue
                if i in (0, n-1) or (i%6 == 1 and j%3): continue
                z = 7.26+j*4.84
                a = u+.34
                f.sheet(a, .058, z, 1.09, 3.29, ink)
                f.sheet(a, .078, z, .96, 3.14, mirror)
                f.sheet(a, .088, z+.51, .96, .069, e.zinc)
                if (i+3*j)%9 in (0, 1, 3, 6):
                    f.box(u-.72, .069, z, .88, .11, 4.06, trims[(i+j*2)%4])
        start = -41.1 if f is east else -22.3 if f is west else -29.8
        end = 41.1 if f is west else 22.3 if f is east else 29.8
        for a, c in ((start,-4.6), (4.6,end)):
            f.curtain((a+c)/2, c-a, .16, 3.49, round((c-a)/1.52), 2, mirror, .135, ink)
            f.box((a+c)/2, .28, 4.05, c-a, .62, .86, ink)
            f.sheet((a+c)/2, .611, 3.68, c-a, .084, red)
        f.entrance(9., 4.28, 2, 1.91, 0, 4)
    e.arcade(b, 0, 12.41, 24.69, 32.6, 54.2, 2.54, e.cap)
    for x in (-24.7, 24.7):
        for y in (-36, 36):
            e.shell(b, x, y, 8., 8., 26.73, stone, 24.48, .17)
        for y in (15, 28, -15): e.utility(b, x, y, 24.56, 3)
    _frontage(b, milk)
    return b


def _dining(caption):
    x, y, angle = DINING
    b = e.Batch('南苑 · 莘子园餐厅').at(x, y, 0, e.D(angle))
    white = e.mat('莘子园 | 灰白墙面', 'dcdcd5', .76, 0, 'eeece5', 5., .004)
    slate = e.mat('莘子园 | 石墨方板', '555960', .49, .12)
    ink = e.mat('莘子园 | 深灰门框', '3d4043', .35, .45)
    frame = e.mat('莘子园 | 白色窗框', 'f0f1eb', .41, .24)
    red = e.mat('莘子园 | 朱红立体字灯罩', 'ff3c37', .39, .02)
    pane = e.mat('莘子园 | 浅蓝玻璃', '59818c', .17, .48)
    stair = e.mat('水泥面 · 莘子园台阶', '9c9993', .72, 0, 'c2bdb1', 3., .008)
    # East dining hall, western courtyard and lower service roofs, as
    # visible looking along Qiushi Road from the university aerial.
    _, _, inner, _ = e.shell(b, -2.75, -27.5, 73.5, 15, 14.21, white, lip=.72)
    front = e.Side(b, 0, -35)
    rear = e.shell(b, -2.75, 23.5, 73.5, 15, 13.95, white, lip=.72)
    kitchen = e.shell(b, -19.75, -2, 39.5, 36, 14.18, white, lip=.72)
    corridor = e.shell(b, 27.5, -2, 13, 36, 13.81, white, lip=.72)
    b.flat(10.5, -2, .07, 21, 36, e.sidewalk)
    for f, w in ((inner,21),(rear[0],21),(rear[2],73.5),(rear[1],15),(rear[3],15),
                 (kitchen[1],36),(kitchen[3],36),(corridor[1],36),(corridor[3],36)):
        mid = 13.25 if f == rear[0] else -13.25 if f == inner else 0
        f.bays(mid, w-1, round(w/3.48), 3, .11, 4.5, .59, 1.97, frame=frame)
    for f in (e.Side(b, -39.5, -27.5, -90), e.Side(b, 34, -27.5, 90)):
        f.bays(0, 13.6, 4, 3, .11, 4.5, .59, 1.97, frame=frame)
    for x in (-26, -14, -4):
        e.utility(b, x, -14, 14.36, 2)

    # Four pairs of windows to either side of the entrance. Each opening
    # has two independent transoms and the outer pane is narrower.
    for s in (-1, 1):
        for k in range(8):
            u = s*(4.98+k*2.95)
            if s < 0 and k >= 4: continue
            for j in range(2):
                z = 2.31+j*4.72
                front.box(u, .038, z, 2.15, .16, 1.84, frame)
                front.sheet(u, .13, z, 1.99, 1.71, e.shades[(k+j)%5])
                front.sheet(u, .142, z+.29, 2., .067, frame)
                front.sheet(u+s*(.44 if k%2 else -.44), .145, z, .073, 1.71, frame)
                for d, w in ((-.727,.52), (.43,1.15)):
                    front.sheet(u+(d if k%2 else -d), .133, z+1.59, w, .48, e.shades[3])
            front.box(u, .26, 11.53, 2.92, .57, 2.13, white)
            front.sheet(u, .039, 12.98, 1.59, 1.39, e.shades[2])
            front.sheet(u, .055, 12.98, .065, 1.4, frame)
            front.sheet(u, .054, 12.98, 1.6, .066, frame)
            front.box(u+1.464*s, .36, 13.11, .27, .81, 1.92, white)
            if k%2: front.box(u+1.464*s, .15, 5.57, .097, .28, 10.61, slate)
    front.box(-2.75, .36, 14.49, 73.43, .82, 1., white)
    # Glazed stair tower left of the north entry.
    ax = -18.93
    front.box(ax, .87, 7.46, 6.91, 1.98, 14.84, ink)
    front.curtain(ax, 6.85, .22, 14.49, 4, 6, pane, 1.88, e.zinc)
    for s in (-1, 1):
        reveal = e.Side(b, ax+s*3.46, -35.91, s*90)
        reveal.curtain(0, 1.85, .2, 14.55, 2, 6, pane, .061, e.zinc)
    front.box(29.96, .24, 7.52, 6.42, .61, 15.04, slate)
    front.bays(29.96, 5.49, 2, 3, .11, 4.5, .62, 1.97, off=.63, frame=frame)
    front.bays(-30.91, 15.99, 5, 3, .11, 4.5, .65, 1.97, frame=frame)
    front.box(ax, .96, 14.98, 7.13, 2.23, .54, slate)
    # Stone tower, semicircular fanlight and shallow arched canopy.
    front.box(0, .45, 7.86, 6.96, 1., 15.72, slate)
    front.joints(0, 6.95, 15.67, pitch=.88, step=.88, off=.963)
    front.curtain(0, 1.37, 4.21, 4.2, 2, 2, pane, .979, frame)
    for i in range(12):
        t, r = e.pi*i/12, e.pi*(i+1)/12
        p = [(0,10.95),(1.92*e.cos(t),10.95+1.87*e.sin(t)),(1.92*e.cos(r),10.95+1.87*e.sin(r))]
        b.face([front.p(a, .997, z) for a,z in p], pane)
        front.line(p[1][0],1.,p[1][1],p[2][0],1.,p[2][1],.044,frame)
    front.box(0, 1.02, 11.95, .213, .107, 2.08, slate)
    caption(front, '莘子园餐厅', 0, 1.048, 14.33, .941, red, 1.17)
    for i in range(16):
        a, c = i/8-1, (i+1)/8-1
        def edge(t):
            return 3.39*t, 3.52+.62*(1-t*t), 3.65+1.01*t*t
        x, d, z = edge(a)
        y, g, h = edge(c)
        b.face([front.p(x,.95,z),front.p(x,d,z),front.p(y,g,h),front.p(y,.95,h)], ink)
        b.face([front.p(x,d,z),front.p(y,g,h),front.p(y,g,4.69),front.p(x,d,4.69)], slate)
        b.face([front.p(x,.95,4.69),front.p(x,d,4.69),front.p(y,g,4.69),front.p(y,.95,4.69)], slate)
        front.line(x,d,z,y,g,h,.055,ink)
    for s in (-1, 1):
        front.curtain(s*1.26, 1.66, .42, 1.98, 2, 1, e.shades[1], 1.02, e.zinc)
        front.box(s*1.26, 1.41, 2.83, 2.31, .91, .94, ink)
        for i in (-1, 1):
            front.box(s*1.26+.143*i, 1.17, 1.39, .036, .089, .61, e.zinc)
    # 6.13 m top faces are consumed by tools/steps17.py.
    front.box(0, 1.38, .21, 6.13, 2.76, .42, stair)
    for i in range(3):
        front.box(0, 2.93+.34*i, .07*(3-i), 6.13, .34, .14*(3-i), stair)
    return b


def _remove_old_caps():
    # 1.8 collected flashing from the old roofs into one campus mesh.
    # Test the 24 old runs by their specific elevation and XY extent,
    # keeping all unrelated caps, including those on Nanyuan residences.
    roof = bpy.context.scene.objects.get('校园 · 屋面泛水、压盖和接缝')
    if not roof:
        return
    def old(p):
        x, y, z = p
        return ((-364 < x < -289 and 860 < y < 958 and
                 (22.2 < z < 22.5 or 25.5 < z < 25.8)) or
                (-258 < x < -234 and 865 < y < 912 and 12.85 < z < 13.15))
    bm = bmesh.new()
    try:
        bm.from_mesh(roof.data)
        stale = [v for v in bm.verts if old(v.co)]
        if stale:
            # Every flashing run is made of disconnected closed boxes.
            assert len(stale) == 182*8, 'Unexpected boundary on the Qiushi Road roofs'
            bmesh.ops.delete(bm, geom=stale, context='VERTS')
            bm.to_mesh(roof.data)
            roof.data.update()
    finally:
        bm.free()


def _install(obj, batch, node):
    result = batch.finish(link=False)
    obj.data = result.data
    bpy.data.objects.remove(result)
    for i, m in enumerate(obj.data.materials):
        if m.name[-4:-3] == '.' and m.name[-3:].isdigit() and m.name[:-4] in bpy.data.materials:
            obj.data.materials[i] = bpy.data.materials[m.name[:-4]]
    obj['reference'] = STREET.format(node)
    obj['rixin24'] = True
    print('Qiushi Road 2.4', obj.name, len(obj.data.loop_triangles), 'triangles')


def apply(root):
    scene = bpy.context.scene
    hall, = [o for o in scene.objects if o.name.startswith('日新楼 | ')]
    dining = scene.objects[DINING_OBJECT]
    if hall.get('rixin24') and dining.get('rixin24'):
        return hall, dining
    _remove_old_caps()
    e.palette()
    font = bpy.data.fonts.load(str(Path(root)/'tools/typeface/MaShanZheng-Regular.ttf'))
    caption = _caption(font)
    try:
        _install(hall, _rixin(caption), 293)
        _install(dining, _dining(caption), 294)
    finally:
        bpy.data.fonts.remove(font, do_unlink=True)
    bpy.context.view_layer.update()
    return hall, dining
