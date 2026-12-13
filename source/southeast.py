"""South and southeast academic clusters. All dimensions in metres.
Building axes taken from contacts in JLU campus GIS tiles z=4, Qianwei.
Mesh glyphs are baked once, so the scene has no run-time font dependency.
"""
from core import *

# origin x,y, rotation in scene. Ground coordinates, not top of parapet.
SITES = {
    '匡亚明楼': (-570.56,1151.03,-100),
    '王湘浩楼': (-702.51,1172.05,-100),
    '法学楼': (-606.08,953.97,-100),
    '吕振羽楼': (-629.57,863.48,-100),
    '第三教学楼': (-939.36,1203.98,146.5),
    '东荣大厦': (-1055.59,1236.19,146.5)
}
def surface():
    global pearl,grey,slate,rose,gold,sand,membrane,smoke,teal,porcelain,bronze,court,patina
    pearl=mat('法学楼 · 浅色石灰石','ded9cd',.68,0,'f6f4ef',1.36,.004)
    grey=mat('匡亚明楼 · 月灰石材','797875',.72,0,'b7b4af',2.8,.006)
    slate=mat('灰色磨光石','51575d',.48,.08,'71777b',3,.007)
    rose=mat('东荣大厦 · 浅桃色石板','bfaba2',.62,0,'ebded0',2.9,.005)
    gold=mat('匾额 · 鎏金','e8bf68',.29,.63)
    sand=mat('王湘浩楼 · 浅砂岩','c8b99f',.63,0,'f0dfbf',1.25,.008)
    membrane=mat('浅灰防水卷材','888886',.8,0,'c4c0b7',1.7,.02)
    smoke=mat('钢化玻璃 · 窗帘','76858d',.25,.25)
    teal=mat('青绿色反射玻璃','3d727a',.16,.52)
    porcelain=mat('冷白烤漆铝板','cdcec9',.36,.28)
    bronze=mat('铜色标识','855632',.32,.62)
    court=mat('绿地胶','326c59',.77,0,'468467',1.5,.01)
    patina=mat('青铜','49453a',.47,.48,'66604f',2,.006)

def grid(c,w,n): return [c+(i-(n-1)*.5)*w/n for i in range(n)]
def axis(b,x,y,a=0):
    ox,oy,deg=SITES[b.name]
    c,s=cos(D(deg)),sin(D(deg))
    return b.at(ox+c*x-s*y,oy+s*x+c*y,0,D(deg+a))
def start(name):
    b=Batch(name)
    return axis(b,0,0)
def done(b):
    ob=b.finish()
    ob['site_reference']='map.jlu.edu.cn · 前卫南区 / GIS 4'
    ob['site_axis']=list(SITES[b.name])
    return ob
def panel(b,x,y,z,w,h,m):
    x0,x1=x-.5*w,x+.5*w
    b.face([(x0,y,z-h*.5),(x1,y,z-h*.5),(x1,y,z+h*.5),(x0,y,z+h*.5)],m)
def battens(b,x,y,z,w,h,columns,rows,material=None):
    # Full-height glass screen with projected snap caps.
    panel(b,x,y,z,w,h,material or glass)
    for i in range(columns+1): b.box(x+w*(i/columns-.5),y-.048,z,.081,.094,h,silver)
    for i in range(rows+1): b.box(x,y-.039,z+h*(i/rows-.5),w,.086,.083,silver)
def facade(b,x,y,w,floors,dh=3.85,spacing=3.4,sill=.8,dz=0,ratio=.56,rib=None,continuous=False,steelwork=None):
    # Shallow reveals, variable curtain closures, meeting rails and sills.
    n=max(1,round((w-.55)/spacing))
    span=(w-.55)/n
    frame=steelwork or steel
    for i,xx in enumerate(grid(x,w-.55,n)):
        ww=span*ratio
        if continuous: panel(b,xx,y-.021,dz+floors*dh*.5,ww+.16,floors*dh-.36,ink)
        for r in range(floors):
            h=dh-sill-.42
            z=dz+dh*r+sill+h/2
            g=rng.choices((glass,glass2,smoke,ink),weights=(47,33,16,4))[0]
            if not continuous: panel(b,xx,y-.032,z,ww+.14,h+.14,ink)
            panel(b,xx,y-.054,z,ww,h,g)
            panel(b,xx,y-.073,z, .062,h,frame)
            panel(b,xx,y-.078,z+.215*h,ww,.063,frame)
            if ww>2.44:
                for e in (-1,1): panel(b,xx+e*ww*.307,y-.077,z,.061,h,frame)
            if r==0 or i%2==0 or rib:
                b.box(xx,y-.081,z-h/2-.085,ww+.19,.24,.095,silver if continuous else plinth)
        if rib and i<n-1:
            b.box(xx+span/2,y-.145,dz+floors*dh/2,.27,.34,floors*dh-.24,rib)
def rim(b,x,y,z,w,d,m):
    b.box(x,y,z+.028,w+.21,d+.21,.17,m)
    b.box(x,y,z+.121,w-.28,d-.28,.092,membrane)
    for s in (-1,1):
        b.box(x+s*(w/2-.067),y,z+.414,.18,d,.61,m)
        b.box(x,y+s*(d/2-.067),z+.414,w-.2,.18,.61,m)
        b.box(x+s*(w/2-.067),y,z+.732,.245,d,.061,silver)
        b.box(x,y+s*(d/2-.067),z+.732,w-.16,.245,.061,silver)
    for u in grid(x,w,max(1,round(w/4.5))): b.flat(u,y,z+.18,.031,d-.34,grey)
def mass(b,x,y,w,d,f,m,dh=3.85,sides='frbl',dz=0,**opt):
    z=dz+f*dh
    b.box(x,y,dz+f*dh*.5,w,d,f*dh,m)
    if dz==0: b.box(x,y,.27,w+.23,d+.23,.48,grey)
    rim(b,x,y,z,w,d,m)
    for edge,X,Y,a,L in [('f',x,y-d/2,0,w),('r',x+w/2,y,90,d),('b',x,y+d/2,180,w),('l',x-w/2,y,-90,d)]:
        if edge in sides:
            axis(b,X,Y,a)
            facade(b,0,0,L,f,dh,dz=dz,**opt)
    axis(b,0,0)
    return z
def plant(b,x,y,z,w=5.5,d=4.4,h=2.8,m=None):
    m=m or wall
    b.box(x,y,z+h/2,w,d,h,m)
    b.box(x,y,z+h+.07,w+.34,d+.34,.18,membrane)
    for i in (-1,1):
        b.box(x+w*.22*i,y,z+h+.29,w*.34,d*.65,.32,silver)
        b.box(x+w*.22*i,y,z+h+.47,w*.31,d*.6,.045,steel)
        for j in grid(y,d*.59,10): b.box(x+w*.22*i,j,z+h+.515,w*.31,.061,.043,silver)
    b.box(x,y-d/2-.02,z+h*.49,w*.64,.08,h*.41,steel)
    for i in grid(z+h*.49,h*.41,6): b.box(x,y-d/2-.1,i,w*.66,.18,.07,silver)
def barrel(b,x,y,z,w,d,h,n,m,glazing=0):
    # Circular-section barrel vault; long axis local Y.
    R=w*w/(8*h)+h/2
    p=[(x+t*w,z+h-R+sqrt(max(0,R*R-t*t*w*w))) for t in [k/n-.5 for k in range(n+1)]]
    for (u,r),(v,s) in zip(p,p[1:]):
        b.face([(u,y-d/2,r),(v,y-d/2,s),(v,y+d/2,s),(u,y+d/2,r)],m)
    for e in (-1,1):
        yy=y+e*d/2
        edge=[(u,yy,r) for u,r in p]
        b.face(edge if e>0 else edge[::-1],m)
        b.box(x,yy,z-.05,w,.18,.23,silver)
    for u,r in p:
        b.box(u,y,r+.033,.071,d+.12,.082,silver)
    for k in range(glazing+1):
        yy=y+d*(k/max(1,glazing)-.5)
        for (u,r),(v,s) in zip(p,p[1:]): b.tube((u,yy,r+.02),(v,yy,s+.02),.049,silver,5)
def stair(b,x,y,w,h,d,n):
    for i in range(n):
        H=h*(i+1)/n
        b.box(x,y-d+d*(i+.5)/n,H/2,w,d/n+.004,H,grey)
        b.box(x,y-d+d*i/n,H-.015,w+.04,.058,.053,plinth)
    for xx in [x-w*.49,x+w*.49]+([x-w*.15,x+w*.15] if w>15 and h>2 else []):
        b.tube((xx,y-d,1),(xx,y,h+1),.052,silver,7)
        b.tube((xx,y-d,.53),(xx,y,h+.53),.033,silver,6)
        for i in range(int(d)+1):
            t=i/int(d)
            b.tube((xx,y-d+d*t,h*t),(xx,y-d+d*t,h*t+1),.039,silver,6)
def doors(b,x,y,z,w=8,h=3.4):
    battens(b,x,y-.075,z+h/2,w,h,max(2,round(w/1.2)),1,glass2)
    for xx in grid(x,w,max(2,round(w/1.2))):
        b.box(xx+.34,y-.17,z+h*.45,.057,.085,.75,silver)
    b.box(x,y-.88,z+h+.13,w+1,1.96,.23,silver)
    b.box(x,y-.88,z+h+.27,w+.95,1.92,.065,glass2)
def sign(b,text,x,y,z,size,m,vertical=False):
    for i,ch in enumerate(text):
        if ch not in letters: continue
        pts,faces=letters[ch]
        dx=(i-(len(text)-1)*.5)*size*(1.72 if vertical else 1.42)
        b.geom([(x+u*size+(0 if vertical else dx),y-t*size,z+v*size-(dx if vertical else 0)) for u,v,t in pts],faces,m)
def load_letters():
    global letters
    letters={}
    src=next((p for p in ('/System/Library/Fonts/Supplemental/Songti.ttc','C:/Windows/Fonts/simsun.ttc','/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc') if os.path.isfile(p)),None)
    if not src: return
    face=bpy.data.fonts.load(src)
    for ch in sorted(set(''.join(SITES)+'吉林大学法学院学术交流中心')):
        data=bpy.data.curves.new('匾额临时轮廓','FONT')
        data.body=ch
        data.font=face
        data.extrude=.021
        data.resolution_u=3
        ob=bpy.data.objects.new('匾额临时轮廓',data)
        bpy.context.collection.objects.link(ob)
        ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me=ev.to_mesh()
        coords=np.array([tuple(v.co) for v in me.vertices])
        if len(coords):
            low=coords.min(axis=0)
            high=coords.max(axis=0)
            letters[ch]=(((coords-(low+high)/2)/max(high-low)).tolist(),[tuple(p.vertices) for p in me.polygons])
        ev.to_mesh_clear()
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.curves.remove(data)
    if face.users==0: bpy.data.fonts.remove(face)

def kuang():
    b=start('匡亚明楼')
    # A six-storey main block. Four light storeys above the graphite plinth.
    z=mass(b,0,0,142,14,6,grey,4,'brl',spacing=3.76,ratio=.47)
    b.box(0,-7.044,4.06,141.8,.21,8.14,slate)
    for s in (-1,1):
        X=s*40.15
        facade(b,X,-7.195,58.8,2,4,3.68,.91,ratio=.44,rib=wall)
        facade(b,X,-7.06,58.8,4,4,3.68,.74,8,.45,wall)
        for k in range(5): b.box(X,-7.166,8.12+k*3.97,59.34,.44,.35,plinth)
        b.box(s*13.45,-7.35,16.02,3.6,.63,15.96,wall)
        b.box(s*68,-7.26,12,5.6,.68,23.74,slate)
        b.box(s*68,0,12,7.1,14.33,24,slate)
        b.box(s*71.55,0,12,.42,1.05,24.42,ink)
        b.box(s*10.72,-7.33,13.81,1.72,.92,21.5,steel)
        plant(b,s*43,1,z+.2,4.2,3.7,1.23,grey)
        # Lower wings and freestanding stone colonnades.
        mass(b,s*65.35,-34.55,13.4,48.6,3,grey,4.05,'frbl',spacing=3.36,ratio=.56,rib=wall)
        b.box(s*58.35,-33.5,4.15,2.4,49.5,8.3,grey)
        axis(b,s*57.1,-33.5,-90*s)
        facade(b,0,0,48.9,2,4,3.3,.55,ratio=.68,continuous=True)
        for i in range(7):
            xx=(i-3)*6.2
            b.box(xx,-4.85,4.58,.86,.77,9,grey)
            b.box(xx,-2.52,8.98,1.1,5.6,.69,grey)
        b.box(0,-4.86,8.97,38.35,.84,.8,grey)
        b.box(0,-3.04,9,38.35,.52,.76,grey)
        for xx in grid(0,37.2,13):
            b.box(xx,-2.42,9.017,.47,5.08,.61,grey)
        axis(b,0,0)
    # Central glass grating, ledges and condensers.
    b.box(0,-2.3,13.9,19.74,13.73,27.8,slate)
    rim(b,0,-2.3,27.8,19.74,13.73,grey)
    battens(b,0,-9.176,14.54,14.68,18.65,9,17,glass2)
    for i in grid(0,14.68,9):
        for k in (0,1,3,6,8,9,12,14,16):
            panel(b,i,-9.241,5.73+1.1*k,1.51,.78,rng.choice((glass,smoke,glass2)))
    for i in range(10): b.box(-7.34+i*14.68/9,-9.33,14.8,.14,.29,18.57,grey)
    for k in range(18): b.box(0,-9.28,5.21+k*18.65/17,14.91,.28,.14,grey)
    for x,k in [(-6.54,13),(-3.24,13),(1.63,13),(4.89,13),(6.51,13),(0,9),(-4.88,5),(3.25,5)]:
        zz=5.9+k*1.097
        b.box(x,-9.62,zz,1.13,.53,.77,wall)
        b.tube((x-.14,-9.87,zz),(x-.14,-9.93,zz),.298,steel,12)
        for j in range(5): b.box(x-.14,-9.94,zz+.1*(j-2),.45,.045,.024,silver)
    for s in (-1,1):
        for k in range(18): b.box(s*8.69,-9.43,17.2+.348*k,1.25,.31,.173,wall)
    sign(b,'匡亚明楼',0,-9.35,25.86,2.77,gold)
    doors(b,0,-9.55,5.15,10.7,3.45)
    b.box(0,-11.35,2.575,19.4,4.36,5.15,slate)
    stair(b,0,-13.53,19.4,5.15,12.94,31)
    # Main courtyard with parking stripes, planter plinth and triple-globe lamps.
    b.flat(0,-35.62,.096,106,57.2,asphalt)
    b.flat(0,-27.67,.102,21.62,34.1,paving)
    for s in (-1,1):
        xx=s*32.25
        b.flat(xx,-36.25,.109,41.6,53.7,sidewalk)
        for d in (-1,1):
            for i in range(21):
                yy=-10.22-i*2.57
                b.flat(xx+16.9*d,yy,.128,5.09,.083,line)
                b.flat(xx+3.75*d,yy,.128,5.09,.083,line)
            for t in (6.25,14.35): b.flat(xx+t*d,-35.91,.132,.088,51.43,line)
        for yy in (-11,-29,-47,-61):
            xx1=s*11.51
            b.tube((xx1,yy,.11),(xx1,yy,4.7),.077,steel,7)
            for j in range(3):
                h=4.71+.34*(j==1)
                u=xx1+.41*(j-1)
                b.tube((xx1,yy,4.12),(u,yy,h-.15),.052,steel,6)
                b.ball(u,yy,h,.203,.203,.21,warm)
        for yy in (-19,-37,-55): b.box(s*11.56,yy,.441,1.04,15.66,.75,leaves[0])
    b.tube((0,-44.86,.09),(0,-44.86,.36),3.95,plinth,40)
    b.tube((0,-44.86,.32),(0,-44.86,.41),3.71,leaves[1],40)
    for k in range(51):
        u,v=cos(2*pi*k/51),sin(2*pi*k/51)
        b.ball(3.32*u,-44.86+3.32*v,.485,.26,.22,.15,rng.choice((leaves[4],yellow,leaves[1])),6,3)
    b.box(0,-44.86,.56,3.52,3.18,.4,grey)
    b.box(0,-44.86,1.52,2.7,2.44,1.68,plinth)
    b.box(0,-44.86,2.36,2.82,2.61,.17,grey)
    # Bronze massing on the memorial base. No portrait detail.
    b.box(0,-44.45,3.07,1.7,1.26,1.37,patina)
    b.box(0,-44.03,3.86,1.66,.32,1.34,patina)
    b.ball(0,-44.58,4.23,.661,.412,.87,patina,13,8)
    b.ball(0,-44.79,5.21,.319,.291,.426,patina,12,7)
    for s in (-1,1):
        b.tube((s*.47,-44.61,3.48),(s*.533,-45.56,3.44),.276,patina,10)
        b.tube((s*.533,-45.56,3.44),(s*.52,-45.8,2.57),.234,patina,10,.19)
        b.tube((s*.552,-44.51,4.61),(s*.73,-44.85,3.95),.18,patina,8)
        b.tube((s*.73,-44.85,3.95),(s*.57,-45.36,3.91),.16,patina,8)
    return done(b)

def wang():
    b=start('王湘浩楼')
    # Three long laboratory bars with glazed western gallery and two courts.
    for i in (-1,0,1):
        xx=i*54
        ww=19 if i else 18.2
        yy=1.5 if i else -1
        length=72 if i else 57
        top=mass(b,xx,yy,ww,length,5,sand,4.04,'rl',spacing=3.36,ratio=.604,sill=.86,rib=sand,continuous=True)
        if i:
            axis(b,xx,37.5,180)
            facade(b,0,0,5.9,5,4.04,1.9,.68,ratio=.63,continuous=True,rib=sand)
            for j in range(1,5): b.box(0,-.21,4.04*j,ww,.36,.21,plinth)
            for j in range(10): panel(b,0,-.046,2.02*j,ww,.024,grey)
            axis(b,0,0)
            b.box(xx-i*9.42,31.8,10.62,4.42,6.2,21.24,teal)
            axis(b,xx-i*9.42,34.92,180)
            battens(b,0,0,10.62,4.41,21.24,4,11,teal)
            axis(b,0,0)
        axis(b,xx,yy-length/2)
        facade(b,0,0,ww-3,5,4.04,2.64,.7,ratio=.63,continuous=True)
        axis(b,0,0)
        plant(b,xx,-18,top+.21,4.2,5.71,1.4,sand)
    mass(b,0,23.1,93,7.4,5,sand,4.04,'fb',spacing=2.5,ratio=.63,continuous=True)
    for s in (-1,1):
        xx=s*28.4
        mass(b,xx,15.1,30.8,8.68,3,sand,4.13,'f',spacing=3.66,ratio=.46)
        # External shades shelter tall gallery curtain walls.
        b.box(xx,30.14,19.39,29.2,.34,.46,sand)
        for u in grid(xx,29,26):
            b.box(u,28.55,19.39,.215,4.02,.26,porcelain)
            b.box(u,27.08,12.11,.21,.58,14.59,sand)
        for u in (-13,0,13): b.box(xx+u,30.14,12.2,.43,.43,14.4,wall)
        b.flat(xx,-7.1,.105,34.9,35.3,sidewalk)
        b.flat(xx,-6.44,.123,14.8,25.61,court)
        for k in (-1,1):
            b.flat(xx+k*6.23,-6.44,.14,.05,22.74,line)
            b.flat(xx,-6.44+k*11.35,.14,12.5,.05,line)
            b.flat(xx,-6.44+k*6.59,.14,12.5,.05,line)
        b.flat(xx,-6.44,.14,.064,13.15,line)
        b.box(xx,-6.44,.74,14,.054,1.05,steel)
        b.box(xx,-6.44,1.26,14.11,.06,.063,line)
        # Eastern low halls, three skylight bays and recessed terrace.
        mass(b,xx,-37.8,32.4,28.3,2,sand,4.9,'flr',spacing=2.71,ratio=.36,sill=.69,continuous=True)
        b.box(xx,-31.2,7.04,13.8,14.95,7.17,sand)
        for side in (-1,1):
            b.box(xx+side*9,-52.7,7.38,13.1,1.65,.27,porcelain)
            for k in (-6.2,0,6.2): b.box(xx+side*9+k,-55.48,7.01,.42,.54,5.84,porcelain)
            b.box(xx+side*9,-55.48,10,13.44,.54,.38,porcelain)
            for u in grid(xx+side*9,13,16):
                b.box(u,-53.67,10.02,.18,3.95,.242,porcelain)
        b.box(xx,-53.54,2.32,31.14,3.85,4.6,sand)
        b.box(xx,-53.54,4.65,31.21,3.94,.21,plinth)
        axis(b,xx,-55.48)
        for u in grid(0,30,7): panel(b,u,-.05,2.67,1.58,1.35,glass)
        axis(b,0,0)
    # Western portal, including the separate outer frame and horizontal sunbreaks.
    axis(b,0,35.7,180)
    b.box(0,4.56,10.037,17.02,9.35,20.074,sand)
    battens(b,0,-.149,10.11,9.54,10.39,6,6,teal)
    for s in (-1,1):
        b.box(s*11.7,2.72,11.26,4.75,5.42,22.52,sand)
        b.box(s*7.12,-.267,10.98,2.76,.62,13.92,steel)
        for zz in grid(10.98,13.94,14): b.box(s*7.12,-.769,zz,3.15,.701,.44,sand)
        for zz in grid(11.28,22.5,14): panel(b,s*11.7,-.016,zz,4.7,.03,grey)
    b.box(0,2.72,21.78,28.47,5.98,1.61,sand)
    battens(b,0,-.251,23.43,28.3,1.69,19,1,smoke)
    sign(b,'王湘浩楼',0,-.264,18.14,1.37,bronze)
    b.box(0,-.82,4.557,17.31,1.84,1.21,plinth)
    doors(b,0,-.17,.55,10.6,3.2)
    stair(b,0,-.15,14,.55,1.8,4)
    b.flat(0,-5.6,.118,21,11.4,paving)
    return done(b)

def law():
    b=start('法学楼')
    b.flat(0,-22,.094,64,21,paving)
    for xx in grid(0,63.9,9): b.flat(xx,-22,.108,.114,20,slate)
    for yy in (-15.7,-21.46,-28.76): b.flat(0,yy,.111,63,.126,slate)
    # Twin risalits around a recessed central elevation. Two-storey podium.
    b.box(0,0,4.5,59.5,29.26,9,pearl)
    for i in range(7):
        z=1.4*(i+.5)
        b.box(0,0,z,59.73,29.47,.046,grey)
    for xx in grid(0,59,17):
        panel(b,xx,-14.683,4.7,.033,8.3,grey)
    for s in (-1,1):
        b.box(s*21.67,-15.05,4.54,15.97,.96,9.08,pearl)
        for xx in grid(s*21.67,13.74,4):
            panel(b,xx,-15.55,4.57,1.09,7.45,slate)
            b.box(xx,-15.76,4.39,.89,.55,7.25,plinth)
        for z in grid(4.42,8.8,6): panel(b,s*21.67,-15.562,z,15.85,.059,slate)
        b.box(s*21.67,-15.27,9.12,16.02,1.42,.37,plinth)
        axis(b,s*29.79,0,90*s)
        panel(b,0,-.01,4.31,13.73,7.22,slate)
        battens(b,0,-.039,4.3,12.12,6.03,8,3,glass2)
        b.box(0,-.87,7.96,14.24,1.83,.31,steel)
        axis(b,0,0)
    # Stone piers and deeply set strip windows above.
    high=mass(b,0,4.61,59.5,20,7,pearl,4.25,'b',9,spacing=3.05,ratio=.59,rib=pearl,continuous=True)
    for s in (-1,1):
        cx=s*21.75
        mass(b,cx,-10.12,15.97,9.45,7,pearl,4.25,'f'+('l' if s>0 else 'r'),9,spacing=3,ratio=.59,rib=pearl,continuous=True)
        axis(b,s*29.75,-.095,s*90)
        facade(b,0,0,29.27,7,4.25,2.99,.8,9,.56,pearl,True)
        axis(b,0,0)
        plant(b,s*20.83,5.55,high+.2,8.1,8,4.56,pearl)
        plant(b,s*18.94,-4.77,high+.22,5.42,4.78,2.64,pearl)
    facade(b,0,-5.39,27,7,4.25,3.02,.8,9,.55,pearl,True)
    axis(b,0,3.86,90)
    b.box(0,0,39.49,13,32.1,1.25,slate)
    barrel(b,0,0,40.1,13.23,32.58,2.61,14,teal,19)
    axis(b,0,0)
    # Cantilevered black sign and recessed fins over glazed entrance.
    battens(b,0,-14.786,4.34,18.4,6.28,15,3,glass2)
    doors(b,0,-14.91,1.35,17.5,3.73)
    b.box(0,-16.09,9.06,27.73,4.97,4.85,steel)
    for s in (-1,1):
        for x in grid(s*9.47,8.11,42): b.box(x,-18.669,9.06,.077,.24,4.87,slate)
        for x in grid(s*3.96,2.81,4): b.box(x,-18.69,9.06,.421,.421,4.88,slate)
    b.box(0,-18.66,9.06,5.1,.42,4.89,slate)
    # Circular blue-and-silver campus emblem in relief.
    for i,(r,m) in enumerate([(1.53,silver),(1.41,blue),(1.06,porcelain),(.986,blue)]):
        b.tube((0,-18.9-i*.035,9.51),(0,-18.96-i*.035,9.51),r,m,36)
    for s in (-1,1):
        b.box(s*.43,-19.086,9.461,.77,.06,.11,porcelain)
        b.box(s*.62,-19.086,9.59,.11,.06,.76,porcelain)
    b.box(0,-19.086,9.44,.113,.06,1.32,porcelain)
    sign(b,'吉林大学法学院',0,-18.928,7.58,.454,porcelain)
    stair(b,0,-14.86,25.24,1.35,5.97,8)
    for s in (-1,1):
        b.box(s*20.71,-17.88,.485,11.73,2.69,.85,plinth)
        b.box(s*20.71,-17.88,1.1,11.11,2.27,.61,leaves[0])
    # B block, horizontal window and central barrel skylight.
    z=mass(b,-65.6,-14.26,30.76,61.58,4,pearl,4.66,'frbl',spacing=3.05,ratio=.58,rib=pearl,continuous=True)
    for s in (-1,1):
        b.box(-65.6+s*15.42,-14.26,9.47,.4,61.69,.38,pearl)
        axis(b,-65.6+s*15.39,-14.26,90*s)
        battens(b,-s*20.7,-.35,13.09,13.7,7.1,8,3,glass2)
        b.box(-s*20.7,-.48,16.75,13.92,.68,.41,pearl)
        axis(b,0,0)
    axis(b,-81,-10,-90)
    doors(b,0,-.31,.72,10.88,3.46)
    stair(b,0,-.31,12.24,.72,2.47,5)
    axis(b,0,0)
    b.box(-65.6,6.45,z+1.29,30.28,18.9,2.46,pearl)
    rim(b,-65.6,6.45,z+2.52,30.28,18.9,pearl)
    b.box(-65.6,-15,z+.86,10.64,22.67,1.43,slate)
    barrel(b,-65.6,-15,z+1.54,11.06,22.81,1.37,11,glass2,12)
    plant(b,-65.6,-30.39,z+.19,16.43,8.41,4.26,pearl)
    plant(b,-72.87,-24.93,z+.2,5.34,4.1,2.19,pearl)
    b.flat(-65.7,-14.3,.082,36.9,66.8,paving)
    return done(b)

def lv():
    b=start('吕振羽楼')
    # Older administration building. Stepped side towers flank a central stack.
    z=mass(b,4.1,3.28,38.72,16.89,13,wall,3.48,'fb',spacing=3.78,ratio=.47,sill=.88)
    b.box(4.4,-5.42,23.35,6.12,.69,43.7,smoke)
    battens(b,4.4,-5.88,23.35,5.63,42.41,4,13,glass2)
    for k in range(13): b.box(4.4,-5.92,(k+1)*3.37,6.23,.5,.35,wall)
    for s in (-1,1):
        X=5.36+s*22.23
        top=mass(b,X,.65,14.15,21.74,13,wall,3.49,'b'+('r' if s==1 else 'l'),spacing=4.49,ratio=.48,sill=1.16)
        b.box(X+s*2.73,-10.38,23,7.79,.28,45.4,plinth)
        for k in range(12):
            panel(b,X+s*.15,-10.56,1.97+k*3.47,1.63,1.37,glass)
            panel(b,X+s*.15,-10.589,1.97+k*3.47,.053,1.37,silver)
            panel(b,X-s*4.82,-10.26,1.97+k*3.47,3.54,1.52,glass2)
        b.box(X,-10.68,42.48,11.41,.91,7.05,wall)
        battens(b,X,-11.15,42.48,8.48,4.63,6,2,glass)
        b.box(X+s*3.47,4.08,22.7,.46,11.5,45.73,grey)
        plant(b,X,2.89,top+.2,7.76,7.46,5.49,wall)
        plant(b,X-s*4.73,-1,top+.18,4.42,4.64,1.8,wall)
    # Linked five-storey courtyard annex.
    for y in (6.11,-31.76):
        mass(b,53.45,y,37.5,10.08,5,wall,3.79,'fb',spacing=3.34,ratio=.5)
    for x in (39.48,67.16):
        mass(b,x,-12.83,10.05,27.81,5,wall,3.79,'rl',spacing=3.68,ratio=.51)
    plant(b,67.16,-21.93,19.14,6.02,6.52,3.79,wall)
    b.flat(53.45,-12.83,.13,21.07,31.09,paving)
    b.flat(53.45,-12.83,.153,11,17,grass2)
    # Single-storey podium with rooflights and paired parapets.
    b.box(5.23,-10.11,3.62,32,12.47,7.24,wall)
    rim(b,5.23,-10.11,7.24,32,12.47,wall)
    for x in (-3.25,5.23,13.71):
        b.box(x,-11.43,7.78,5.3,4.2,.56,slate)
        b.box(x,-11.43,8.114,5.04,3.95,.17,glass2)
        for j in (-1,0,1): b.box(x+j*1.23,-11.43,8.245,.069,3.97,.095,silver)
    battens(b,5.23,-16.37,3.94,21.41,6.51,15,3)
    doors(b,5.23,-16.43,.72,10.8,3.44)
    sign(b,'吕振羽楼',-12.84,-10.72,24,2.18,gold,True)
    stair(b,5.23,-16.47,17.54,.72,2.94,5)
    b.flat(5.23,-21.23,.09,32.6,19.8,paving)
    for x in grid(5.23,27,6):
        for y in (-22,-27):
            b.flat(x,y,.096,.55,.55,sidewalk,pi/4)
    return done(b)

def third():
    b=start('第三教学楼')
    # Four wings enclose a courtyard. The auditorium roofs rise in the transverse direction.
    z=mass(b,6,14.75,53.1,18.48,5,wall,4.07,'fb',spacing=4.24,ratio=.74,sill=.82,steelwork=silver)
    for s in (-1,1):
        xx=6+s*26.7
        mass(b,xx,17.37,14,27.79,6,plinth,3.87,'b'+('r' if s>0 else 'l'),spacing=4.4,ratio=.42,sill=1.16)
        b.box(xx,23.83,12.1,9.56,14.94,24.2,wall)
        rim(b,xx,23.83,24.23,9.56,14.94,wall)
        b.box(xx-s*2.49,17.29,24.68,.74,25.98,4.19,wall)
        b.box(xx+s*3.46,18.37,24.52,.42,26.15,2.9,wall)
        axis(b,xx,3.48)
        facade(b,s*2.94,0,5.81,6,3.86,3.02,1.47,ratio=.73)
        battens(b,-s*2.45,-.142,11.81,2,18.69,2,9,glass2)
        axis(b,0,0)
        # Covered galleries joining the two bars.
        xw=6+s*19.51
        mass(b,xw,-13.12,8.47,34.79,4,plinth,4.15,'lr',spacing=4.6,ratio=.88,continuous=True,steelwork=silver)
        for e in (-1,1):
            for i in (1,3,4): b.box(xw+e*4.24,-13,4.13*i-.071,.36,34.76,.391,wall)
        # Low lecture halls with arched steel roof and narrow end walls.
        xa=6+s*38.78
        top=mass(b,xa,-17.72,28.31,20.77,3,wall,4.5,'fb',spacing=3.51,ratio=.55,sill=.91,steelwork=silver)
        axis(b,xa,-17.72,90)
        barrel(b,0,0,top+.85,22.71,29.7,1.73,20,membrane,1)
        battens(b,0,-14.19,7.65,17.51,10.3,9,4,glass2)
        axis(b,0,0)
        for k in grid(xa,27.4,6):
            b.box(k,-28.55,5.9,.56,.91,11.74,plinth)
            b.box(k,-28.64,11.43,.79,1.19,.47,wall)
        b.box(xa+s*13.71,-17.71,6.25,1.22,10.71,12.41,grey)
        b.box(xa,-28.53,11.67,28.66,.82,.31,wall)
    mass(b,6,-35.92,38.28,15.16,4,wall,4.45,'frbl',spacing=4.48,ratio=.67,sill=1.15,steelwork=silver)
    b.box(6,-35.92,17.89,40.95,16.26,.47,porcelain)
    b.box(6,-35.92,18.14,39.88,15.78,.11,membrane)
    for xx in (-8.65,6,20.65):
        b.box(xx,-43.71,7.4,4.19,.63,14.67,grey)
        battens(b,xx,-44.06,7.6,3.74,11.6,4,6,glass2)
    # Elevated north roof terrace with a real circular light well.
    x0,x1,y0,y1=-12.92,24.91,5.3,26.4
    cx,cy,r=10.61,19.49,3.31
    angles=[k*pi/22 for k in range(44)]
    angles+= [atan2(y-cy,x-cx)%(2*pi) for x in (x0,x1) for y in (y0,y1)]
    angles.sort()
    def ring(t):
        dx,dy=cos(t),sin(t)
        lim=min((x1-cx if dx>0 else cx-x0)/max(1e-6,abs(dx)),(y1-cy if dy>0 else cy-y0)/max(1e-6,abs(dy)))
        return [(cx+dx*u,cy+dy*u,z) for u,z in ((r,23.44),(lim,23.44),(lim,20.19),(r,20.19))]
    for a,c in zip(angles,angles[1:]+angles[:1]):
        q,t=ring(a),ring(c)
        for i in range(4): b.face([q[i],q[(i+1)%4],t[(i+1)%4],t[i]],wall if i!=3 else grey)
        b.tube(q[0],t[0],.11,porcelain,6)
    b.tube((cx,cy,20.91),(cx,cy,21.24),r,glass,48)
    for x in grid(6,36.5,8):
        if abs(x-cx)>3.8: b.flat(x,15.85,23.45,.043,21,grey)
    for x in grid(6,40,8): b.box(x,27.58,21.3,.56,5.76,.47,porcelain)
    b.box(6,30.24,21.32,41.87,.52,.79,wall)
    b.flat(6,-12,.12,32.35,33.97,paving)
    for x in (-4,16): b.flat(x,-12,.14,7,17.5,grass2)
    # Entrance on the forecourt facing the central library.
    axis(b,6,24.09,180)
    battens(b,0,0,8.8,19.1,16.64,12,10,glass2)
    doors(b,0,-.29,.63,11.1,3.68)
    b.box(0,-1.76,4.48,15.07,3.88,.59,steel)
    sign(b,'第三教学楼',0,-3.79,4.47,.46,gold)
    stair(b,0,-.27,14.1,.63,2.41,4)
    b.flat(0,-6.41,.108,22,13.96,paving)
    return done(b)

def dongrong():
    b=start('东荣大厦')
    # Bowed southern facade. Cylindrical glazing and stone spandrels share one arc.
    xa,xb=-41,27
    n=42
    def pt(t,z,dr=0):
        a=.739*t
        r=50.45+dr
        return (-7+sin(a)*r,42.83-cos(a)*r,z)
    def arc_strip(t1,t2,z1,z2,m,dr=0):
        b.face([pt(t1,z1,dr),pt(t2,z1,dr),pt(t2,z2,dr),pt(t1,z2,dr)],m)
    for i in range(n):
        a,c=2*i/n-1,2*(i+1)/n-1
        mid=(a+c)/2
        is_joint=i in (18,19,20,21,22,23)
        arc_strip(a,c,.0,1.1,slate)
        for j in range(12):
            z=1.1+3.72*j
            arc_strip(a,c,z,z+2.05,teal if j<2 or is_joint else rng.choice((teal,glass2,glass2,glass2,smoke)))
            arc_strip(a,c,z+2.05,z+3.72,rose if not is_joint else grey)
            arc_strip(a,c,z+.66,z+.733,silver,.059)
            arc_strip(a,c,z+2.0,z+2.18,porcelain,.08)
            arc_strip(a,c,z+3.28,z+3.37,grey,.066)
            arc_strip(a,a+.00188,z,z+2.04,silver,.061)
            arc_strip(mid,mid+.00161,z,z+2.04,silver,.065)
        # Crown gallery with deep underside and punched rectangular windows.
        arc_strip(a,c,45.74,51.13,rose,1.51)
        arc_strip(a+.011,c-.011,47.25,49.73,glass,1.536)
        arc_strip(a+.011,c-.011,49.07,49.145,silver,1.555)
        arc_strip(a,c,51.13,51.44,plinth,1.58)
        b.face([pt(a,45.74),pt(a,45.74,1.51),pt(c,45.74,1.51),pt(c,45.74)],rose)
        a1,b1,_=pt(a,51.35,1.55)
        a2,b2,_=pt(c,51.35,1.55)
        b.face([(a1,b1,51.35),(a2,b2,51.35),(a2,10,51.35),(a1,10,51.35)],membrane)
        if i%6==0:
            x,y,_=pt(a,0,.25)
            b.box(x,y,23.52,.69,.64,44.53,rose,.739*a)
        if abs(mid)<.711:
            # Open roof pergola, following the curved edge.
            x,y,_=pt(mid,0,-4.4)
            if i%4==0: b.box(x,y,53.03,.51,.62,3.43,rose,.739*mid)
            b.box(x,y,54.73,.35,2.16,.28,porcelain,.739*mid)
            for r in (-5.4,-3.4): b.tube(pt(a,54.73,r),pt(c,54.73,r),.16,porcelain,6)
    # North elevation split into a vertical circulation tower, grid of paired windows,
    # rounded glass winter garden and a high recessed gallery.
    b.box(-7.2,11.47,26.46,79.24,6.47,52.92,rose)
    rim(b,-7.2,11.47,52.92,79.24,6.47,rose)
    for s in (-1,1):
        xx=-7.1+s*36.72
        b.box(xx,7.54,26.53,5.42,11.03,53.06,rose)
        b.box(xx+s*1.93,8.28,26.45,1.68,15.64,52.89,rose)
        b.box(xx+s*.74,4.17,24.4,2.64,6.31,48.8,teal)
        b.box(xx+s*1.48,5.77,51.39,3.87,8.98,4.9,teal)
        for k in range(14): b.box(xx+s*.74,4.17,3.41*k,2.74,6.45,.107,silver)
        # Inclined outer walls to gutter line.
        x,y,_=pt(s*1.,0)
        b.box(x,7.,23.25,.82,10.45,46.5,rose)
        axis(b,x,0)
        for k in range(12): panel(b,0,-.084,2.49+3.71*k,1.2,1.67,glass)
        axis(b,0,0)
    axis(b,-7.2,14.71,180)
    facade(b,-9.8,0,36.21,12,3.76,6.22,1.24,ratio=.91,steelwork=silver)
    for u in grid(-9.8,42.3,7): b.box(u,-.32,23.13,.76,.71,45.69,grey)
    for u in (-30.62,29.9):
        for z in grid(22.67,45.,12): panel(b,u,-.079,z,3.41,1.6,teal)
    battens(b,0,-.09,48.68,21.1,6.44,8,4,glass)
    axis(b,0,0)
    for j in range(12):
        z=j*3.77
        b.tube((-19.5,14.61,z),(-19.5,14.61,z+1.42),4.72,rose,26)
        b.tube((-19.5,14.61,z+1.42),(-19.5,14.61,z+3.77),4.71,teal,26)
    axis(b,-7.2,12.8,90)
    barrel(b,0,0,54.14,11.03,25.95,1.31,14,silver,1)
    axis(b,0,0)
    for i in (-1,1):
        for k in grid(-7.2,23.6,7):
            b.tube((k,13.8,50.5),(k,13.8+4.1*i,54.24),.14,steel,6)
    # Pylon and flared glazed lantern, visible from Mayflower Square.
    b.box(-29.4,15.82,31.21,10.28,8.62,62.42,rose)
    axis(b,-29.4,20.13,180)
    for z in grid(24.85,48.33,13):
        for u in (-1.53,1.53): panel(b,u,-.053,z,2.72,1.26,teal)
    for u in (-1.67,0,1.67): panel(b,u,-.053,56.09,1.07,4.79,teal)
    axis(b,0,0)
    for s in (-1,1):
        axis(b,-29.4+5.14*s,15.82,s*90)
        battens(b,0,-.075,57.1,6.98,9.51,3,5,teal)
        axis(b,0,0)
        for j in range(2): b.box(-29.4+s*5.35,15.86,50.34+j*3.64,3.27,7,.36,silver)
    b.geom([(-29.4+sx*w,15.82+sy*d,z) for z,w,d in ((62.42,3.56,3.12),(65.1,5.58,5.24)) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]+[(4,5,6,7)],teal)
    b.box(-29.4,15.82,64.97,11.38,10.64,.16,silver)
    b.box(-29.4,15.82,66.36,2.46,2.69,2.76,teal)
    b.tube((-29.4,15.82,67.31),(-29.4,15.82,72.6),.127,silver,7,.054)
    # Northern court and triple barrel-vaulted roof of the lecture halls.
    mass(b,-34.7,46.83,14.84,54.65,3,rose,4.72,'rl',spacing=4.84,ratio=.79,steelwork=silver)
    mass(b,0,72,55.6,14.63,3,rose,4.76,'fb',spacing=5.69,ratio=.78,steelwork=silver)
    b.flat(-3.32,41.5,.094,51.68,47.7,paving)
    b.flat(-5.42,39.68,.112,35.96,31.48,grass2)
    for i in (-1,0,1):
        xx=6.52+18.22*i
        b.box(xx,87.65,7.97,17.82,24.43,15.94,rose)
        barrel(b,xx,87.72,15.94,18.14,27.02,2.16,24,membrane,2)
        axis(b,xx,99.87,180)
        battens(b,0,-.16,8.05,15.93,13.66,10,6,teal)
        for s in (-1,1):
            b.box(s*7.61,-1.,8.,1.17,2.71,16,rose)
            for j in (-1,1): b.box(s*7.64+j*.42,-1.91,4.01,.13,.93,8,porcelain)
        b.box(0,-1.86,7.11,16.18,4.04,6.17,rose)
        battens(b,0,-3.91,7.11,7.02,3.52,4,3,teal)
        for x in (-6.18,-4.65,4.65,6.18):
            for z in (6.33,7.96): panel(b,x,-3.92,z,1.14,1.27,glass)
        b.box(0,-3.57,14.83,17.68,7.43,.54,porcelain)
        for x in grid(0,15,6): b.tube((x,-.71,12.3),(x,-5.8,14.77),.129,steel,6)
        axis(b,0,0)
    # Rounded western pavilion with a colonnade on the tangent side.
    b.box(-32.77,82.14,6.83,21.93,23.4,13.66,rose)
    b.tube((-37.7,77.48,1.11),(-37.7,77.48,8.42),11.69,teal,49)
    b.tube((-37.7,77.48,8.42),(-37.7,77.48,14.24),14.31,rose,49)
    b.tube((-37.7,77.48,14.23),(-37.7,77.48,14.66),14.56,membrane,49)
    for k in range(10):
        t=pi*(.47+k/10)
        x=-37.7+13.57*cos(t)
        y=77.48+13.57*sin(t)
        b.tube((x,y,.12),(x,y,8.51),.32,plinth,12)
    axis(b,-25.33,94.28,180)
    battens(b,0,0,6.8,12.38,13.51,7,6,teal)
    doors(b,0,-.32,.48,8.9,3.48)
    stair(b,0,-.31,10.11,.48,2.36,3)
    axis(b,0,0)
    # Lower east auditorium, standing-seam roof and east glass lobby.
    b.box(33.46,43.54,5.44,34.08,55.7,10.88,rose)
    axis(b,33.46,43.54,90)
    barrel(b,0,0,10.88,58.33,40.54,3.23,81,silver,2)
    axis(b,50.53,43.54,90)
    battens(b,0,0,5.34,54.28,10.44,32,6,teal)
    for x in grid(0,51.8,8):
        for u in (-.24,.24): b.tube((x+u,-1.19,.18),(x+u,-1.19,11.08),.102,silver,7)
    b.box(0,-1.72,3.63,15.69,3.63,7.26,rose)
    b.box(0,-3.63,6.15,13.22,.41,1.56,steel)
    sign(b,'吉林大学学术交流中心',0,-3.94,6.2,.73,red)
    for x in (-3.58,3.58): doors(b,x,-3.6,.51,4.92,3.38)
    stair(b,0,-3.64,17.45,.51,2.03,3)
    b.flat(0,-7.19,.092,54.77,14.61,paving)
    return done(b)

def build():
    global rng
    rng=random.Random(198409)
    surface()
    load_letters()
    return [f() for f in (kuang,wang,law,lv,third,dongrong)]
