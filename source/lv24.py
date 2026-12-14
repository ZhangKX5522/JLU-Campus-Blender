"""Lü Zhenyu Hall, 2.4. Local -Y faces the entrance, +X is image right.
The 2025 frontal photo fixes the window rhythm. The lower angle confirms the
return walls and lobby. Survey anchors and walking treads stay in southeast.py.
"""
from math import atan2, cos, hypot, pi, sin
from pathlib import Path
from random import Random

import bpy
import numpy as np
import southeast as s


NAME = '吕振羽楼'
REFERENCE = 'https://marx.jlu.edu.cn/info/1069/1580.htm'
ENTRANCE = 'https://culture.cnjiwang.com/gxt/202609/W020260923389264562969.jpg'


def inscription(b, game, gold):
    # Centre the ink bounds of every character (different font bearings).
    font = bpy.data.fonts.load(str(Path(game)/'tools/typeface/MaShanZheng-Regular.ttf'))
    curve = bpy.data.curves.new('Lv24', 'FONT')
    curve.font = font
    curve.resolution_u = 2
    tmp = bpy.data.objects.new('Lv24', curve)
    bpy.context.scene.collection.objects.link(tmp)

    def glyph(ch, x, y, z, size):
        curve.body = ch
        curve.extrude = .023
        obj = tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh = obj.to_mesh()
        pts = np.array([tuple(v.co) for v in mesh.vertices])
        lo, hi = pts.min(0), pts.max(0)
        pts = (pts - (lo+hi)*.5) * (size / max(hi-lo))
        b.geom([(x+u, y-depth, z+v) for u,v,depth in pts],
               [tuple(f.vertices) for f in mesh.polygons], gold)
        obj.to_mesh_clear()

    for i, ch in enumerate(NAME):
        glyph(ch, -12.84, -10.31, 30.25-4.12*i, 2.12)
    for i, ch in enumerate('求实创新 励志图强'):
        if ch != ' ':
            glyph(ch, 5.23+2.92*(i-4), -16.42, 6.19, 1.68)
    bpy.data.objects.remove(tmp, do_unlink=True)
    bpy.data.curves.remove(curve)
    bpy.data.fonts.remove(font)


def seal(b, x, y, z, blue, white, diameter=2.08, game=None):
    """White and blue relief on the local -Y face of a Batch, as on the flags."""
    scale = diameter/2.08

    def p(u, v, depth):
        return x+u*scale, y-depth*scale, z+v*scale

    def disk(radius, depth, colour):
        b.tube((x,y,z), p(0,0,depth), radius*scale, colour, 56)

    disk(1.04, .056, blue)
    disk(.98, .065, white)
    disk(.60, .075, blue)
    disk(.55, .085, white)

    # Match the line drawing in tools/flag_ink.py, including the bird and book.
    outline = [(-.32,0),(-.32,.26),(.32,.26),(.32,.13)]
    outline.extend([(.32*cos(i*pi/20),-.15-.32*sin(i*pi/20)) for i in range(21)])
    for a,c in list(zip(outline,outline[1:])) + [((0,.26),(0,-.30))]:
        b.tube(p(*a,.113),p(*c,.113),.016*scale,blue,6)
    wing = [(-23,-2),(-12,3),(-8,3),(-3,-3),(3,-4),(0,1),(7,-4),(23,-8),
            (16,0),(6,5),(22,1),(17,6),(6,9),(-7,8),(-18,4)]
    b.face([p(u*.0189,-v*.0189,.131) for u,v in wing[::-1]],blue)

    # Bake the print in the mesh. There is no per-letter node or external font.
    curve = bpy.data.curves.new('Seal', 'FONT')
    curve.resolution_u = 2
    obj = bpy.data.objects.new('Seal',curve)
    bpy.context.scene.collection.objects.link(obj)
    cache = {}

    def letter(ch, u, v, h, rot=0, depth=.089):
        if ch not in cache:
            curve.body = ch
            geo = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
            me = geo.to_mesh()
            pts = np.array([tuple(a.co)[:2] for a in me.vertices])
            lo,hi = pts.min(0),pts.max(0)
            cache[ch] = ((pts-(lo+hi)*.5)/max(hi-lo),[tuple(f.vertices) for f in me.polygons])
            geo.to_mesh_clear()
        pts,faces = cache[ch]
        dx,dz = h*cos(rot),h*sin(rot)
        b.geom([p(u+dx*a+dz*c,v-dz*a+dx*c,depth) for a,c in pts],faces,blue)

    text = 'JILIN UNIVERSITY · CHINA'
    for i,ch in enumerate(text):
        a = (i/(len(text)-1)-.5)*3.84
        if ch=='·':
            u,v = .786*sin(a),.786*cos(a)
            b.tube(p(u,v,.07),p(u,v,.093),.03*scale,blue,10)
        elif ch!=' ':
            letter(ch,.786*sin(a),.786*cos(a),.141,a)
    for i,ch in enumerate('1946'):
        letter(ch,.102*(i-1.5),.391,.113,depth=.108)
    if game:
        font = bpy.data.fonts.load(str(Path(game)/'tools/typeface/MaShanZheng-Regular.ttf'))
        curve.font = font
        for i,ch in enumerate('吉林大学'):
            a = .41*(i-1.5)
            letter(ch,.795*sin(a),-.795*cos(a),.268,-a)
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.curves.remove(curve)
    if game:
        bpy.data.fonts.remove(font)


def lower_flashings():
    # align_fabric18 put roof flashings in one campus-wide object. Follow the
    # lower centre roof and inboard crowns without touching other roofs. The
    # side turrets and original centre differ by only .13 m in elevation.
    mesh = bpy.context.scene.objects['校园 · 屋面泛水、压盖和接缝'].data
    v = np.empty((len(mesh.vertices),3),np.float32)
    mesh.vertices.foreach_get('co',v.ravel())
    ox,oy,angle = s.SITES[NAME]
    c,d = cos(s.D(angle)),sin(s.D(angle))
    x,y = ((v[:,:2]-[ox,oy]) @ [[c,-d],[d,c]]).T
    # End heights of the upstand, capping, drip edge, and seam boxes.
    central = (abs(x-4.1)<19.36)&(abs(y-3.28)<8.445)
    heights = 45.407+np.array([-.0045,.1925,.1885,.2395,.1295,.2145,.236,.254])
    central &= np.min(abs(v[:,2,None]-heights),axis=1)<.0002
    v[central,2] -= 2*3.48
    for side in (-1,1):
        crown = (abs(x-(5.36+side*22.23))<4.21)&(abs(y-2.89)<4.05)&(abs(v[:,2]-51.34)<.22)
        v[crown,:2] -= np.array([c,d])*side*2.25
    # The annex parapets and service penthouse follow the measured floor count.
    near = (x>34)&(x<73)&(y>-38)&(y<12)
    apron = near&((abs(v[:,2]-19.24)<.15)|(abs(v[:,2]-23.22)<.19))
    v[apron,2] -= 5*3.79-4*3.93
    mesh.vertices.foreach_set('co',v.ravel())
    mesh.update()


def forecourt(b):
    # Follow the outside edge of the actual pavements, including the gentle
    # bend toward Yifu. Both bakes run this after the kerb overlay (walk17).
    mesh = bpy.context.scene.objects['校园路网 · 人行道与下沉式过街口'].data
    v = np.empty((len(mesh.vertices),3),np.float32)
    mesh.vertices.foreach_get('co', v.ravel())
    ox,oy,angle = s.SITES[NAME]
    c,d = cos(s.D(angle)),sin(s.D(angle))
    xy = (v[:,:2]-[ox,oy]) @ [[c,-d],[d,c]]
    edges = np.empty((len(mesh.edges),2),np.int32)
    mesh.edges.foreach_get('vertices',edges.ravel())
    local = (abs(xy[:,0]-25)<80)&(abs(xy[:,1])<79)&(v[:,2]>.05)
    a,c = xy[edges[local[edges].all(1)]].transpose(1,0,2)
    dx,dy = (c-a).T

    def verge(u, direction=-1):
        hit = (np.minimum(a[:,0],c[:,0])<=u)&(np.maximum(a[:,0],c[:,0])>u)
        y = a[hit,1]+(u-a[hit,0])*dy[hit]/dx[hit]
        dist = direction*y
        depth = min(dist[dist>32.])
        assert 35.<depth<65., (u,direction,depth)
        return direction*(depth-.008)

    stone = s.mat('火烧花岗岩 · 吕振羽楼前场','aaa8a5',.82,0,'c8c8c5',4,.006)
    band = s.mat('红陶步道 · 吕振羽楼镶带','a67361',.81,0,'bd8976',3,.006)
    blue = s.mat('吕振羽楼 · 草坪蓝栏杆','1959a4',.41,.23)

    def path(x,w,y,side=-1,m=stone,z=.089):
        left,right = x-w*.5,x+w*.5
        # Break precisely at the vertices of the outer walk boundary.
        idx = (a[:,0]>left)&(a[:,0]<right)&(a[:,1]*side>32.)
        points = np.unique(np.round(np.r_[left,a[idx,0],right],5))
        # Ignore collinear edges of the triangulated pavements. Very narrow
        # strips between them would fall below the survey's area threshold.
        boundary = []
        for u in points:
            v = verge(u,side)
            while len(boundary)>1:
                (x0,y0),(x1,y1) = boundary[-2:]
                offset = y1-y0-(v-y0)*(x1-x0)/(u-x0)
                if abs(offset)>.0005:break
                boundary.pop()
            boundary.append((u,v))
        for (x0,y0),(x1,y1) in zip(boundary,boundary[1:]):
            verts = [(x0,y0,z),(x1,y1,z),(x1,y,z),(x0,y,z)]
            b.face(verts if side<0 else verts[::-1],m)

    # Grey square pavement with a pair of contrasting stone bands. Preserve
    # planted strips either side and the separate footway to the annex door.
    path(5.23,32.6,-16.18)
    for x in (-1.22,11.68):
        path(x,.46,-19.44,m=band,z=.096)
    b.flat(27.88,-26.45,.085,12.7,32.5,stone)
    path(53.45,7.04,-36.78)
    path(4.1,8.43,11.67,1)
    for x,y0,y1 in [(-11.21,-48.3,-20.1),(49.75,-49.1,-39.1),(57.15,-49.1,-39.1)]:
        for z in (.131,.304):
            b.box(x,(y0+y1)*.5,z,.033,y1-y0,.032,blue)
        for i,u in enumerate(np.linspace(y0,y1,int((y1-y0)/.34)+1)):
            w = .049 if i%7==0 else .028
            b.box(x,u,.217,w,w,.31,blue)


def apply(root):
    scene = bpy.context.scene
    old = scene.objects[NAME]
    if old.get('lv24'):
        return old
    s.surface()
    b = s.start(NAME)

    def material(name,*args):
        return s.mat(NAME+' · '+name,*args)
    pearl = material('冷白分格板','bfc4c9',.53,.09,'d6dade',1.7,.002)
    base = material('浅灰基座','a2a7ab',.67,.06,'bec4c7',1.5,.004)
    joint = material('分格缝','747a81',.68)
    frame = material('深色窗框','242f3b',.41,.19)
    window = material('蓝灰玻璃','354d60',.19,.43)
    mirror = material('弧面玻璃','2d4356',.18,.49)
    gold = material('鎏金楼名','ca8d31',.29,.44)
    blue = material('校徽蓝釉','183d6b',.37,.19)
    white = material('校徽白釉','ebedef',.37,.19)
    rng = Random(1946)

    def joints(x,y,z,w,h,cols,rows):
        for i in range(1,cols):
            s.panel(b,x+w*(i/cols-.5),y-.012,z,.022,h,joint)
        for i in range(1,rows):
            s.panel(b,x,y-.015,z+h*(i/rows-.5),w,.021,joint)

    def pane(x,y,z,w=1.86,h=1.72,cols=2):
        s.panel(b,x,y-.034,z,w+.16,h+.16,frame)
        s.panel(b,x,y-.057,z,w,h,rng.choice((window,window,mirror,s.glass2)))
        for j in range(1,cols):
            s.panel(b,x+w*(j/cols-.5),y-.074,z,.056,h,frame)
        s.panel(b,x,y-.079,z+.23*h,w,.064,frame)
        b.box(x,y-.063,z-h*.5-.092,w+.21,.22,.072,s.silver)

    def front():
        mid = 5.36
        # Two 12-storey shoulders step down to the central bay and its terrace.
        h = s.mass(b,4.1,3.28,38.72,16.89,11,pearl,3.48,'b',spacing=3.78,ratio=.47,sill=.88)
        for side in (-1,1):
            xx = mid+side*8.92
            s.mass(b,xx,3.28,11.54,16.89,1,pearl,3.48,'b',h,spacing=3.78,ratio=.47,sill=.88)
            joints(xx,-5.165,20.88,11.54,41.76,16,48)
            for r in range(2,12):
                for c in (5.78,10.14):
                    pane(mid+side*c,-5.165,1.93+r*3.48)
            # Narrow strips of raised cladding around the two window stacks.
            for c in (4.35,7.1,8.73,11.55):
                b.box(mid+side*c,-5.19,24.83,.086,.175,31.63,pearl)
            # Outside tower. One narrow column below two projecting ribbon windows.
            x = mid+side*22.23
            top = s.mass(b,x,.65,14.15,21.74,13,pearl,3.49,'b',spacing=3.54,ratio=.48,sill=1.16)
            joints(x,-10.22,top/2,14.15,top,22,52)
            for r in range(11):
                pane(x,-10.22,1.97+r*3.49,1.08,1.68)
            for u in (-.96,.96):
                b.box(x+u,-10.24,19.5,.09,.2,38.,pearl)
            b.box(x,-10.48,41.79,8.04,.7,7.63,pearl)
            joints(x,-10.83,41.79,8.04,7.63,12,9)
            for z in (40.10,43.56):
                pane(x,-10.83,z,6.61,2.34,8)
            # Four windows across the end. Two on each short inner return.
            s.axis(b,x+side*7.075,.65,90*side)
            joints(0,0,top/2,21.74,top,33,52)
            for r in range(13):
                for u in (-7.28,-2.43,2.43,7.28):
                    pane(u,0,1.97+r*3.49,2.05,1.76)
            s.axis(b,x-side*7.075,-7.69,-90*side)
            joints(0,0,top/2,5.06,top,8,52)
            for r in range(2,13):
                for u in (-1.23,1.23):
                    pane(u,0,1.97+r*3.49,1.47,1.72)
            s.axis(b,0,0)
            # Slotted roof crowns visible above the left and right parapets.
            xx = x-side*2.25
            b.box(xx,2.89,top+1.85,7.76,7.46,3.70,pearl)
            for u in (-3.58,3.58):
                for v in (-3.44,3.44):
                    b.box(xx+u,2.89+v,top+4.51,.6,.58,1.72,pearl)
            b.box(xx,2.89,top+5.575,8.10,7.8,.55,pearl)
        # Segments of one circular curtain wall. White floor bands follow the arc.
        def arc(i):
            a = (i-4)*.173
            return mid+4.96*sin(a), -5.16-4.96*(cos(a)-cos(.692))
        for i in range(8):
            x1,y1 = arc(i)
            x2,y2 = arc(i+1)
            a = atan2(y2-y1,x2-x1)
            w = hypot(x2-x1,y2-y1)
            s.axis(b,(x1+x2)/2,(y1+y2)/2,a*180/pi)
            for r in range(2,11):
                z = 3.48*r
                s.panel(b,0,0,z+1.46,w,2.57,mirror)
                b.box(-w/2,-.005,z+1.46,.064,.091,2.58,frame)
                s.panel(b,0,-.046,z+1.42,w,.067,frame)
                b.box(0,0,z+3.205,w+.05,.196,.986,pearl)
                s.panel(b,0,-.111,z+3.205,.02,.986,joint)
            b.box(0,0,39.05,w+.048,.19,1.27,pearl)
        s.axis(b,0,0)
        b.face([(*arc(i),38.47) for i in range(9)],s.membrane)
        # Three condenser units with visible grilles on the recessed bays.
        for x,z in ((-1.46,24.76),(10.19,28.24),(10.24,17.80)):
            b.box(x,-5.55,z,1.06,.54,.75,s.plinth)
            b.tube((x-.13,-5.80,z),(x-.13,-5.84,z),.26,frame,12)
            for k in range(-2,3):
                b.box(x-.13,-5.866,z+k*.089,.51,.032,.025,s.silver)

    def lobby():
        # Same ground, rooflights and steps as the GIS-based courtyard model.
        x = 5.23
        b.box(x,-10.11,3.62,32,12.47,7.24,base)
        s.rim(b,x,-10.11,7.24,32,12.47,pearl)
        joints(x,-16.345,3.62,32,7.24,48,8)
        for u in (-3.25,x,13.71):
            b.box(u,-11.43,7.78,5.3,4.2,.56,s.slate)
            b.box(u,-11.43,8.114,5.04,3.95,.17,s.glass2)
            for j in (-1,0,1):
                b.box(u+j*1.23,-11.43,8.245,.069,3.97,.095,s.silver)
        for u,w in ((x-6.58,4.26),(x,7.16),(x+6.58,4.26)):
            s.battens(b,u,-16.405,2.47,w,3.5,round(w/1.15),1,mirror)
            b.box(u,-16.49,3.42,w,.18,.28,frame)
            for j in s.grid(u,w,round(w/1.15)):
                b.box(j+.35,-16.53,1.87,.053,.085,.67,s.silver)
        for u in (-9.14,-4.01,4.01,9.14):
            b.box(x+u,-16.38,2.43,.66,.52,3.78,pearl)
            b.box(x+u,-16.684,2.55,.572,.084,1.68,gold)
        b.box(x,-16.66,3.09,5.77,.27,.24,s.silver)
        for side in (-1,1):
            b.box(x+2.78*side,-16.66,1.88,.19,.27,2.43,s.silver)
            b.box(x+10.7*side,-17.11,.93,.96,1.74,1.86,base)
            b.box(x+10.7*side,-17.11,1.93,1.1,1.82,.14,s.plinth)
        b.box(x,-17.23,4.33,20.45,2.03,.47,pearl)
        b.box(x,-17.23,4.60,20.64,2.22,.11,s.silver)
        s.stair(b,x,-16.47,17.54,.72,2.94,5)
        inscription(b,root,gold)
        seal(b,x,-16.375,6.19,blue,white,game=root)

    def annex():
        # The 2025 street views show four floors, paired windows and a curved
        # recessed stack over the entrance, not the old uniform fifth storey.
        floors,dh = 4,3.93
        for y in (6.11,-31.76):
            sides = 'fb' if y>0 else 'b'
            s.mass(b,53.45,y,37.5,10.08,floors,pearl,dh,sides,spacing=3.34,ratio=.5)
        for x in (39.48,67.16):
            s.mass(b,x,-12.83,10.05,27.81,floors,pearl,dh,'rl',spacing=3.68,ratio=.51)
        s.plant(b,67.16,-21.93,15.91,6.02,6.52,3.79,pearl)
        b.flat(53.45,-12.83,.13,21.07,31.09,s.paving)
        b.flat(53.45,-12.83,.153,11,17,s.grass2)
        x,y = 53.45,-36.8
        b.box(x,y,1.99,37.5,.12,3.97,base)
        b.box(x,y,3.99,37.68,.37,.14,s.plinth)
        joints(x,y-.07,1.99,37.5,3.96,53,4)
        joints(x,y,9.83,37.5,11.79,53,13)
        for i in range(4):
            z = 2.12+i*dh
            for u in (-15.3,-9.7,-6.9,6.9,9.7,15.3):
                for off in (-.963,.963) if abs(u)>14 else (0,):
                    pane(x+u+off,y-.099,z,1.57,2.1)
                    s.panel(b,x+u+off,y-.199,z+.48,1.76,.18,pearl)
        for d in (-1,1):
            b.box(x+3.65*d,y-.59,7.88,1.38,1.44,15.8,pearl)
        b.box(x,y-.59,15.44,7.6,1.44,.92,pearl)
        b.box(x,y-.59,4.01,7.6,1.44,.35,base)
        for j in range(8):
            u = (j-3.5)*.74
            s.axis(b,x+u,y-.16-.91*(1-(u/3.)**2),atan2(.202*u,1)*180/pi)
            for i in range(3):
                z = 6.+i*3.62
                s.panel(b,0,0,z,.77*(1+(.202*u)**2)**.5,2.85,mirror)
                b.box(-.37,0,z,.061,.087,2.89,frame)
                s.panel(b,0,-.06,z+.74,.88,.068,frame)
                b.box(0,0,z+1.81,.94,.25,.83,pearl)
        s.axis(b,0,0)
        s.battens(b,x,y-.22,1.89,4.95,2.79,5,1,mirror)
        s.stair(b,x,y-.26,5.91,.48,1.38,3)
        # The short covered entrance on the opposite side faces Lizhi Road.
        s.axis(b,4.1,11.725,180)
        b.box(0,-.1,2.03,6.48,.52,4.09,base)
        s.battens(b,0,-.416,1.92,4.71,2.82,4,1,mirror)
        b.box(0,-1.33,3.75,6.65,3.27,.28,base)
        s.stair(b,0,-.47,5.82,.48,1.92,3)
        s.axis(b,0,0)

    previous_rng = getattr(s,'rng',None)
    s.rng = Random(1946)
    try:
        front()
        lobby()
        annex()
        forecourt(b)
    finally:
        s.rng = previous_rng

    lower_flashings()
    new = b.finish(link=False)
    old.data = new.data
    for i,ma in enumerate(old.data.materials):
        if ma.name[-4:-3]=='.' and ma.name[:-4] in bpy.data.materials:
            old.data.materials[i] = bpy.data.materials[ma.name[:-4]]
    bpy.data.objects.remove(new)
    old['lv24'] = True
    old['reference'] = REFERENCE
    old['entrance_reference'] = ENTRANCE
    bpy.context.view_layer.update()
    print('Lv 2.4',len(old.data.loop_triangles),'triangles')
    return old
