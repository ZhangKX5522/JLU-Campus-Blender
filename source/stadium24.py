"""Shared replacement for the centre athletics ground. See references/stadium24.md.

Metres, in the existing track frame. +u is west, +v is south. Only remove
obsolete stands and the three legacy path strips. Never rebuild the pitch,
the track markings, the west ticket windows or the neighbouring courts.
"""
from math import atan2, ceil, cos, pi, radians, sin
from pathlib import Path
import bpy
import bmesh
import numpy as np
from core import Batch, mat, color
from lv24 import seal

CENTER = (-325.4, 717.)
ANGLE = radians(-10.4)
PREFIX = '中心运动场 · '
PANO = 'https://map.jlu.edu.cn/sj/qwn/index.html'
TRACK = '中心体育场 · 蓝色跑道'
TICKET = '看台后廊 · 铝格栅和检票口'
DECK = 1.86
# Intercept of each pair of 45 degree corner cuts, plus the opening centres.
GATES = tuple((x,y) for x in (-54.,62.) for y in (-87.,87.))


def _strip(obj):
    mesh = obj.data
    c, s = cos(ANGLE), sin(ANGLE)
    bm = bmesh.new()
    bm.from_mesh(mesh)

    def obsolete(face):
        x,y,z = face.calc_center_median()
        u = (x-CENTER[0])*c+(y-CENTER[1])*s
        v = (y-CENTER[1])*c-(x-CENTER[0])*s
        if obj.name == TRACK:
            # Include the full footprint of four old floodlight towers.
            return abs(u)>48.01 or (u>43 and z>10.)
        if abs(v)<56 and 46<abs(u)<51 and z>.12:
            return True  # barrier advertising and tracks' old awnings
        if abs(z-.081)<.0001 and 46<=u<=76 and abs(v)<74:
            return True  # old apron under the seats
        return ((abs(z-.071)<.0001 and x<-200 and 600<y<810) or
                (abs(z-.077)<.0001 and 800<y<813))

    bmesh.ops.delete(bm, geom=[f for f in bm.faces if obsolete(f)],context='FACES')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def _materials():
    global wire, rail, post, cream, cap, red, blue, ink, white, rubber, zinc, shadow
    # Cycles uses the existing sports-court weave. The game uses the same
    # distance-filtered metal coverage shader on both sides of every panel.
    wire = next(m for m in bpy.data.materials if m.name.startswith('球场 · 包塑菱网')).copy()
    wire.name = '球场 · 包塑菱网 · 中心运动场'
    wire.diffuse_color = color('b4b8b7')
    wire.node_tree.nodes['Principled BSDF'].inputs[0].default_value = wire.diffuse_color
    rail = mat('中心运动场 · 不锈钢栏杆','989d9f',.38,.56)
    post = mat('中心运动场 · 浅灰钢柱','d0cec7',.48,.24)
    cream = mat('中心运动场 · 看台涂料','d4b187',.79,0,'edcfaa',1.9,.009)
    cap = mat('中心运动场 · 浅色石材压顶','dccab1',.61,0,'f1e5d0',2.4,.007)
    red = mat('中心运动场 · 运动图案','ba2429',.51)
    blue = mat('中心运动场 · 校训背板','0376bb',.43,.18)
    ink = mat('中心运动场 · 校训槽板','164780',.47,.11)
    white = mat('中心运动场 · 烤漆白字','faf6eb',.38)
    rubber = mat('中心运动场 · 铁红橡胶','914132',.83,0,'b96449',2.)
    zinc = mat('中心运动场 · 钢构','515b64',.43,.46)
    shadow = mat('中心运动场 · 暗缝','36343a',.81)


def _panels(b, p, q, z=.18, top=2.98):
    p,q = np.array(p,dtype=float),np.array(q,dtype=float)
    length = np.linalg.norm(q-p)
    n = int(ceil(length/3.52))
    angle = atan2(*(q-p)[::-1])
    # Unified collision through the full bay. Each adjoining panel owns
    # its first post. The two end jambs of each opening are separate.
    for i in range(n):
        a = p+(q-p)*(i/n)
        c = p+(q-p)*((i+1)/n)
        b.tube((*a,z-.12),(*a,top+.13),.072,post,7)
        b.box(*a,z,.17,.17,.18,rail,angle)
        b.face([(*a,z),(*c,z),(*c,top),(*a,top)],wire)
    for h in (z,z+(top-z)*.36,top):
        b.box(*((p+q)*.5),h,length,.041,.042,rail,angle)
    if z<.5:
        b.box(*((p+q)*.5),.114,length,.18,.132,cap,angle)


def _fence(b):
    # Open at the four clipped corners, including the kerb, collision and
    # unfolded leaves. No decorative gate plane can block the opening.
    b.face([(x,y,.062) for x,y in [(-48,-93),(56,-93),(68,-81),(68,81),
                                    (56,93),(-48,93),(-60,81),(-60,-81)]], rubber)
    _panels(b,(-60,-81),(-60,-60))
    _panels(b,(-60,-60),(-60,60),.94,3.56)
    _panels(b,(-60,60),(-60,81))
    # West elevation itself closes the west edge. Keep the ticket windows
    # on its outside entirely accessible from the street.
    for s in (-1,1):
        _panels(b,(-48,93*s),(56,93*s))
        _panels(b,(68,81*s),(68,67.8*s))
        _panels(b,(68,67.8*s),(65.6,67.8*s))
    for x,y in GATES:
        sx, sy = np.sign(x),np.sign(y)
        normal = np.array((sx,sy))*.5**.5
        along = np.array((sx,-sy))*.5**.5
        for t in (-1,1):
            jamb = np.array((x,y))+t*along*2.54
            end = np.array((x,y))+t*along*(6*2**.5)
            _panels(b,end,jamb)
            b.box(*jamb,1.52,.25,.25,3.01,post,pi*.25)
            b.box(*jamb,3.065,.29,.29,.09,rail,pi*.25)
            # A pair of open hinged leaves, swung back inside the fence.
            hinge = jamb+normal*(-.18)
            free = hinge+.78*t*along-2.245*normal
            b.face([(*hinge,.19),(*free,.19),(*free,2.48),(*hinge,2.48)],wire)
            for z in (.19,1.1,2.48):
                b.tube((*hinge,z),(*free,z),.041,rail,6)
            b.tube((*free,.16),(*free,2.51),.048,post,6)
            b.tube((*hinge,.19),(*free,2.48),.026,rail,5)


def _weave(mesh):
    uv = np.zeros((len(mesh.loops),2),'f')
    for f in mesh.polygons:
        if mesh.materials[f.material_index] != wire:
            continue
        p = np.array([mesh.vertices[i].co[:] for i in f.vertices])
        axis = p[1,:2]-p[0,:2]
        along = (p[:,:2]-p[0,:2])@(axis/np.linalg.norm(axis))
        z = p[:,2]-p[0,2]
        uv[list(f.loop_indices)] = np.stack((along+z,along-z),1)/.097
    layer = mesh.uv_layers.new(name='菱形编织 · 米')
    layer.data.foreach_set('uv',uv.ravel())


def _east(b,root):
    # Two continuous stone courses. The lower one is the playable seat.
    for i in range(2):
        x = -59.2-.4*i
        z = .505+.429*i
        width = 1.6-.8*i
        b.box(x,0,z-.249,width,120,.423,cream)
        b.box(x+.013,0,z-.031,width+.026,120,.062,cap)
        for j in range(-19,20):
            b.box(x+.01,3*j,z-.03,width+.034,.012,.061,rail)
    # Local -Y is now fieldward and +X reads left to right from the pitch.
    b.at(*b.tr(-59.2,0), ANGLE+pi/2)
    font = bpy.data.fonts.load(str(Path(root)/'tools/typeface/MaShanZheng-Regular.ttf'))
    curve = bpy.data.curves.new('East sign', 'FONT')
    curve.font = font
    curve.resolution_u = 2
    obj = bpy.data.objects.new('East sign',curve)
    bpy.context.scene.collection.objects.link(obj)
    for i,ch in enumerate('求实创新 励志图强'):
        x = (i-4)*11.25
        width = 4.42 if ch==' ' else 3.36
        z = 4.25
        for side in (-1,1):
            u = x+side*(width*.4)
            b.tube((u,.08,.9),(u,.08,z+width*.45),.059,zinc,6)
            b.tube((u,.08,1.02),(2*x-u,.08,z+width*.44),.026,rail,5)
        b.box(x,0,z,width,.108,width,blue)
        for k in range(8):
            u = x+(k-3.5)*width/8
            b.box(u,-.066,z,width*.047,.033,width,ink)
        if ch==' ':
            seal(b,x,-.085,z,red,white,diameter=3.74,game=root)
            continue
        curve.body = ch
        geo = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh = geo.to_mesh()
        pts = np.array([tuple(v.co) for v in mesh.vertices])
        lo,hi = pts.min(0),pts.max(0)
        pts = (pts-(lo+hi)*.5)*(2.54/max(hi-lo))
        faces = [tuple(f.vertices) for f in mesh.polygons]
        for d,m in ((.103,shadow),(.143,white)):
            b.geom([(x+u,-d,z+v+(.07 if m==white else -.03)) for u,v,_ in pts],faces,m)
        geo.to_mesh_clear()
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.curves.remove(curve)
    bpy.data.fonts.remove(font)


def _athlete(b,y,variant):
    # Low relief in the flat red of the sports pictograms on the cream wall.
    # Poses in the elevation plane: sprinter, jumper, footballer.
    arms,legs = [
        ([(-.42,.14),(-.25,.37),(.1,.34),(.27,.19),(.4,.43)],
         [(-.53,-.19),(-.25,-.35),(0,-.06),(.32,-.13),(.26,-.48)]),
        ([(-.33,.51),(-.23,.26),(.1,.34),(.34,.47),(.41,.61)],
         [(-.55,-.35),(-.28,-.26),(0,-.06),(.22,-.38),(.42,-.42)]),
        ([(-.46,.29),(-.29,.24),(.1,.34),(.31,.25),(.52,.34)],
         [(-.16,-.56),(-.12,-.31),(0,-.06),(.25,-.18),(.51,-.08)])
    ][variant]
    x = 50.888
    def strip(p,q,r,r2):
        d = np.array(q)-p
        n = np.array([-d[1],d[0]])/np.linalg.norm(d)
        b.face([(x,y+u,1.0+v) for u,v in (p+r*n,q+r2*n,q-r2*n,p-r*n)],red)
    def disk(u,v,r):
        b.face([(x,y+u+r*cos(i*pi/8),1+v+r*sin(i*pi/8)) for i in range(16)],red)
    disk(.16,.515,.095)
    strip((0,-.085),(.1,.361),.095,.115)
    for points,widths in ((arms,(.033,.041,.062,.041,.033)),(legs,(.04,.058,.088,.058,.04))):
        for i in range(4):
            strip(points[i],points[i+1],widths[i],widths[i+1])
            disk(*points[i],widths[i])
    if variant==2:
        disk(.68,-.07,.107)


def _west(b,t):
    orange = mat('中心运动场 · 橙红座席','ed5d45',.56)
    cobalt = mat('中心运动场 · 蓝色座席','1848b4',.56)
    stone = mat('中心运动场 · 灰色水泥','a19990',.86,0,'c8c1b6',1.4,.005)
    for s in (-1,1):
        # Split the wall at all three stair landings. The mesh "t" is the
        # only source of the walking surface exported to footways.jlu.
        for lo,hi in ((11,16.),(18.8,34.6),(37.4,54.6),(57.4,67.8)):
            mid = s*(lo+hi)*.5
            b.box(51.92,mid,.916,2.04,hi-lo,1.79,cream)
            b.box(50.94,mid,2.019,.145,hi-lo,.398,cream)
            b.box(50.94,mid,2.233,.209,hi-lo,.062,cap)
            if hi-lo>10:
                b.tube((50.91,s*lo,2.47),(50.91,s*hi,2.47),.038,rail,6)
                for j in np.linspace(lo,hi,9):
                    b.tube((50.91,s*j,2.2),(50.91,s*j,2.47),.025,rail,5)
        for i,y in enumerate((23.65,26.5,29.35,42.8,46.,49.2,62.7,65.2)):
            _athlete(b,s*y,i%3)
        t.box(51.95,s*39.4,DECK-.041,2.1,56.8,.082,cap)
        for y in (s*17.4,s*36,s*56):
            t.box(49.95,y,DECK/2,1.9,2.8,DECK,cream)
            t.box(51.95,y,DECK/2-.05,2.1,2.8,DECK-.1,cream)
            b.box(49.,y,DECK+.19,.176,2.8,.39,cream)
            b.box(49.,y,DECK+.402,.204,2.8,.055,cap)
            for sign in (-1,1):
                end = y+sign*5.
                for i in range(12):
                    top = DECK-.15*(11-i)
                    t.box(49.95,end-sign*(i+.5)*.3,top*.5,1.9,.3,top,stone)
                # Raked outer cheek to match the repeated double stairs.
                p = [(x,v,z) for x in (48.92,49.09) for v,z in (
                     (end,.04),(end,.47),(y+sign*1.4,DECK+.425),(y+sign*1.4,.04))]
                b.geom(p,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3)],cream)
                b.tube((49,end,.48),(49,y+sign*1.4,DECK+.425),.064,cap,6)
        # 16 stepped rows on the raised plinth. Sector dividers carry the
        # circulation pattern without thousands of individual box colliders.
        b.box(59.75,s*39.4,.937,13.5,56.8,1.864,cream)
        b.box(51.95,s*67.68,1.21,2.1,.24,2.39,cream)
        for i in range(16):
            x = 53.+.84*i
            h = DECK+.396*(i+1)
            b.box(x+.42,s*39.4,(h+DECK)*.5,.84,56.8,h-DECK,stone)
            b.box(x+.42,s*67.53,(h+DECK)*.5+.24,.84,.51,h-DECK+.48,cream)
            for j,(lo,hi) in enumerate(((11.2,24.3),(25.5,38.6),(40.,53.1),(54.3,67.2))):
                col = orange if j>=2 else cobalt
                mid = s*(lo+hi)*.5
                b.box(x+.39,mid,h+.032,.794,hi-lo,.078,col)
                b.box(x-.009,mid,h-.171,.04,hi-lo,.375,col)
                for y in np.linspace(lo+.526,hi-.526,24):
                    b.face([(x-.033,s*(y+u),h+z) for u,z in
                            ((-.011,-.31),(-.011,.025),(.011,.025),(.011,-.31))],shadow)
            for y in (24.9,39.3,53.7):
                b.box(x-.18,s*y,h-.29,.36,1.17,.185,cobalt if y<39 else orange)
        b.box(66.28,s*39.4,8.49,.47,56.8,.624,cream)
    # The recessed rostrum with red front stairs and suspended flat roof.
    for i in range(12):
        h = DECK-.15*(11-i)
        t.box(47.+(i+.5)*.33,0,h*.5,.33,22.,h,red)
    t.box(51.98,0,DECK*.5,2.04,22.,DECK,cap)
    for i in range(9):
        x = 53.+i*.86
        h = DECK+.397*(i+1)
        b.box(x+.43,0,h*.5,.86,18.,h,stone)
        for s in (-1,1):
            for j in range(2):
                z = h-(1-j)*.1985
                b.box(x+.215+j*.43,s*10,z*.5,.43,2.,z,red)
    b.box(63.55,0,4.48,5.65,22.,8.96,zinc)
    b.box(60.679,0,6.56,.146,1.57,2.3,shadow)
    b.box(55.9,0,11.79,20.,31.,.267,zinc)
    for y in range(-14,15,2):
        b.box(55.9,y,11.55,20.,.129,.297,zinc)
        b.tube((64.71,y,8.24),(64.71,y,17.51),.105,rail,8)
        b.tube((64.71,y,17.49),(47.,y,11.91),.038,rail,6)
        b.tube((64.71,y,17.49),(59.,y,11.91),.035,rail,6)


def apply(root):
    scene = bpy.context.scene
    assert scene.objects.get(PREFIX+'四角门及围网') is None
    field = scene.objects[TRACK]
    _strip(field)
    # The graded Blender master splits the ticket apron and parts of the
    # asphalt strip into a second mesh. Game extraction runs pre-grade.
    for obj in scene.objects:
        if obj.name in (TICKET, TICKET+' · 随坡'):
            _strip(obj)
    _materials()
    def batch(label):
        return Batch(PREFIX+label).at(*CENTER,0,ANGLE)
    fence = batch('四角门及围网')
    east = batch('东侧台阶及校徽')
    west = batch('架空看台及主席台')
    stair = batch('上台步阶')
    _fence(fence)
    _east(east,root)
    _west(west,stair)
    objects = []
    for b in (fence,east,west,stair):
        obj = b.finish(False)
        field.users_collection[0].objects.link(obj)
        if b is fence:
            _weave(obj.data)
        obj['reference'] = PANO+' · node278'
        objects.append(obj)
    bpy.context.view_layer.update()
    print('Centre athletics field:',[(o.name,len(o.data.loop_triangles)) for o in objects])
    return objects
