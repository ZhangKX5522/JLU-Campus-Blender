"""前卫南区中心馆、日新楼、逸夫两楼、唐敖庆组团及东湖畔建筑。
Metric footprints traced from JLU's campus GIS, not survey measurements.
Uses the parent scene's common batch mesh and palette, no external geometry.
"""
from core import *

rng = random.Random(46087)
def palette():
    global ash, chalk, pearl, ochre, amber, clay, beige, lintel, joint, granite
    global shades, azure, bronze, teal, brass, cap, gravel, visor, dark, zinc
    dark = mat('东区 | 铝合金深灰阳极氧化', '393d40', .32, .52)
    zinc = mat('东区 | 钛锌镀层', '939da4', .39, .59, 'bdc2c3', 9, .004)
    cap = mat('东区 | 铝镁锰直立锁边板', '8799a7', .42, .33, 'b6bec1', 1, .005)
    gravel = mat('东区 | 屋顶防水砂浆', '88857f', .9, 0, 'bcb8aa', 1.3, .035)
    ash = mat('东区 | 珍珠灰石材', 'adaba4', .62, 0, 'd3d2cc', 2.5, .009)
    chalk = mat('东区 | 外墙涂料', 'cecfc8', .83, 0, 'e1e0d9', .6, .006)
    pearl = mat('东区 | 米色面砖', 'c5bdb1', .72, 0, 'd6cec4', 4, .01)
    ochre = mat('东区 | 陶板', 'ad7653', .69, 0, 'c89469', 2, .011)
    amber = mat('东区 | 陶土暖黄', 'c19562', .7, 0, 'd7b079', 3, .009)
    clay = mat('东区 | 粉红花岗岩', 'b88a75', .55, 0, 'd0aa9a', 2.7, .009)
    beige = mat('中心图书馆 | 浅黄干挂石材', 'ba9e80', .57, 0, 'd4bc99', 3, .007)
    lintel = mat('东区 | 烟灰收边', '6b7072', .5, .19)
    joint = mat('东区 | 石材分缝', '847970', .74)
    granite = mat('东区 | 深灰玄武岩', '484846', .75, 0, '686865', 4.3, .014)
    shades = [mat('东区 | 外窗反射 %s'%i, col, .145, .5) for i,col in enumerate(
        ['415460','334955','354754','53656b','4c5c60','354450','626e71','788184'])]
    azure = mat('唐敖庆 | 深蓝曲面低辐射玻璃', '1e456b', .125, .47)
    bronze = mat('日新楼 | 青铜铝板', '766355', .39, .54)
    teal = mat('东区 | 中空幕墙', '447579', .145, .51)
    visor = mat('东区 | 天窗玻璃', '47677c', .17, .54)
    brass = mat('东区 | 铜字', 'f5c16b', .29, .67)

# Use the CJK outlines only while constructing mesh. Final .blend needs no font.
glyphs = {}
def glyph(ch):
    if ch in glyphs:
        return glyphs[ch]
    fonts = ('/System/Library/Fonts/Supplemental/Songti.ttc',
             'C:/Windows/Fonts/simsun.ttc', 'C:/Windows/Fonts/msyh.ttc',
             '/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc')
    path = next((p for p in fonts if os.path.isfile(p)),None)
    if not path:
        return None
    ft = next((f for f in bpy.data.fonts if getattr(f, 'filepath', '') == path), None)
    own_font = ft is None
    if own_font:
        ft = bpy.data.fonts.load(path,check_existing=False)
    data = bpy.data.curves.new('外墙字形', 'FONT')
    data.font=ft
    data.body=ch
    data.extrude=.019
    data.resolution_u=3
    ob=bpy.data.objects.new('外墙字形',data)
    bpy.context.collection.objects.link(ob)
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me=ev.to_mesh()
    pts=[tuple(v.co) for v in me.vertices]
    polys=[tuple(f.vertices) for f in me.polygons]
    ev.to_mesh_clear()
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.curves.remove(data)
    if own_font:
        bpy.data.fonts.remove(ft,do_unlink=True)
    if not pts:
        return None
    lo,hi=np.min(pts,axis=0),np.max(pts,axis=0)
    centre=(hi+lo)*.5
    glyphs[ch]=(list((np.array(pts)-centre)/max(hi-lo)),polys)
    return glyphs[ch]

class Side:
    """A facade in local axes. U goes right, V outward, Z upwards."""
    def __init__(self,b,x,y,deg=0):
        self.b,self.x,self.y,self.a=b,x,y,radians(deg)
        self.c,self.s=cos(self.a),sin(self.a)
    def p(self,u,v,z):
        return self.x+u*self.c+v*self.s,self.y+u*self.s-v*self.c,z
    def box(self,u,v,z,w,d,h,m):
        self.b.box(*self.p(u,v,z),w,d,h,m,self.a)
    def line(self,u,v,z,u2,v2,z2,r,m):
        self.b.tube(self.p(u,v,z),self.p(u2,v2,z2),r,m,6)
    def sheet(self,u,v,z,w,h,m):
        self.b.face([self.p(u+a*w,v,z+k*h) for a,k in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],m)
    def letters(self,text,u,v,z,size,vertical=False,m=None,pitch=1.4):
        for i,ch in enumerate(text):
            g=glyph(ch)
            if g is None:continue
            du=(i-(len(text)-1)*.5)*pitch*size
            vs,fs=g
            self.b.geom([self.p(u+(0 if vertical else du)+x*size,v+zz*size,z-(du if vertical else 0)+y*size)
                         for x,y,zz in vs],fs,m or brass)
    def joints(self,u,w,h,start=0,pitch=1.25,step=1.25,off=.01):
        for a in range(1,round(w/pitch)):
            self.sheet(u-w/2+a*w/round(w/pitch),off,start+h/2,.019,h,joint)
        for i in range(1,round(h/step)):
            self.sheet(u,off+.002,start+i*h/round(h/step),w,.018,joint)
    def curtain(self,u,w,base,h,cols,rows,m=None,off=.08,frame=None,deep=False):
        fm=frame or silver
        self.box(u,off-.04,base+h/2,w,.1,h,m or teal)
        for j in range(cols+1):
            a = u-w/2+j*w/cols
            self.box(a,off+.064,base+h/2,.11 if deep else .071,.19 if deep else .085,h+.03,fm)
        for j in range(rows+1):
            self.box(u,off+.056,base+j*h/rows,w+.08,.09,.08,fm)
        if deep:
            for j in range(1,rows,2):
                self.box(u,off+.021,base+j*h/rows-.19,w,.03,.35,dark)
    def bays(self,u,w,n,levels,base=0,fl=3.85,ratio=.69,hh=2.10,detail=1,off=.04,frame=None):
        pitch=w/n
        win=ratio*pitch
        fm=frame or silver
        for l in range(levels):
            z=base+fl*(l+.51)
            for i in range(n):
                x=u-w/2+pitch*(i+.5)
                self.box(x,off,z,win+.16,.16,hh+.16,dark)
                self.sheet(x,off+.083,z,win,hh,rng.choice(shades))
                if detail>=1:
                    self.sheet(x,off+.091,z,.062,hh,fm)
                    self.sheet(x,off+.092,z+hh*.19,win,.055,fm)
                    self.box(x,off+.105,z-hh*.5-.07,win+.24,.26,.12,ash)
                if detail>=2:
                    for s in (-.25,.25):
                        self.sheet(x+win*s,off+.09,z,.052,hh,fm)
                    self.sheet(x,off+.088,z-hh*.2,win,.05,fm)
    def strips(self,u,w,levels,fl,base=0,span=1.53,height=1.95,off=.09):
        for j in range(levels):
            z=base+j*fl+fl*.51
            self.box(u,off,z,w,.19,height+.28,dark)
            total=max(1,round(w/span))
            for i in range(total):
                x=u-w/2+w/total*(i+.5)
                self.sheet(x,off+.10,z,w/total-.084,height,rng.choice(shades[:6]))
            self.box(u,off+.11,z+height*.19,w,.04,.068,dark)
            self.box(u,off+.16,z-height/2-.1,w+.16,.32,.13,lintel)
    def entrance(self,width,height,steps=4,depth=2.6,u=0,door=4,canopy=True,hand=True):
        start=.16*steps
        self.box(u,depth*.5,start*.5,width+.72,depth,start,ash)
        for j in range(steps):
            h=.16*(steps-j)
            self.box(u,depth+(j+.5)*.34,h*.5,width+.72,.35,h,stone)
            self.box(u,depth+(j+1)*.34,h-.023,width+.74,.04,.046,plinth)
        self.curtain(u,width,start,height-start,2*door,2,glass,.24,dark)
        for i in range(door):
            x=u-width/2+(i+.5)*width/door
            self.box(x,.39,start+1.35,min(2.25,width/door-.09),.16,2.7,shades[1])
            self.box(x,.49,start+1.35,.095,.09,2.7,dark)
            self.box(x,.49,start+2.68,min(2.25,width/door),.1,.095,dark)
            for s in (-1,1):self.box(x+s*.135,.55,start+1.16,.047,.093,.81,zinc)
        if canopy:
            self.box(u,depth/2,height,width+1.18,depth+.4,.18,visor)
            self.box(u,depth+.21,height,width+1.27,.22,.36,dark)
            for j in range(door+1):
                x=u+width*(j/door-.5)
                self.box(x,depth/2,height-.1,.124,depth+.56,.19,dark)
                self.line(x,.1,height+1.23,x,depth+.16,height+.05,.034,steel)
        if hand:
            for s in (-1,1):
                x=u+s*(width/2+.12)
                for y,h in ((.5,start),(depth,start),(depth+steps*.34,.01)):
                    self.line(x,y,h,x,y,h+1,.042,zinc)
                for dz in (.53,1):
                    self.line(x,.5,start+dz,x,depth,start+dz,.038,zinc)
                    self.line(x,depth,start+dz,x,depth+steps*.34,dz,.038,zinc)

def sides(b,x,y,w,d):
    return (Side(b,x,y-d/2),Side(b,x+w/2,y,90),Side(b,x,y+d/2,180),Side(b,x-w/2,y,-90))

def roofline(b,x,y,w,d,z,skin,lip=.48):
    b.box(x,y,z-.05,w+.35,d+.35,.20,skin)
    b.flat(x,y,z+.06,w-.14,d-.14,gravel)
    for face,L in zip(sides(b,x,y,w,d),(w,d,w,d)):
        face.box(0,0,z+lip/2,L+.19,.23,lip,skin)
        face.box(0,0,z+lip,L+.31,.33,.082,zinc)

def shell(b,x,y,w,d,h,skin,base=0,lip=.47):
    b.box(x,y,(h+base)/2,w,d,h-base,skin)
    if not base:
        b.box(x,y,.38,w+.21,d+.21,.76,granite)
    roofline(b,x,y,w,d,h,skin,lip)
    return sides(b,x,y,w,d)

def utility(b,x,y,z,n=3):
    b.box(x,y,z+.18,n*2.66+1.34,2.8,.29,lintel)
    for j in range(n):
        a=x+2.66*(j-(n-1)*.5)
        b.box(a,y,z+.98,2.21,1.91,1.29,zinc)
        b.box(a,y-.97,z+.98,1.84,.04,.9,dark)
        for k in range(5):
            b.box(a,y-1,z+.54+.193*k,1.87,.065,.054,lintel)
        for dy in (-.55,.55):
            b.tube((a+dy,y,z+1.62),(a+dy,y,z+1.705),.44,dark,12)
            for k in range(-1,2):
                b.box(a+dy,y+.17*k,z+1.715,.77,.04,.034,silver)

def arcade(b,x,y,z,w,d,rise,m,reverse=False):
    """Ribbed barrel roof and solid end closure."""
    def p(a,offset,h=0):
        u=.5*w*a
        return (x+offset,y-u,z+rise*(1-a*a)+h) if reverse else (x+u,y+offset,z+rise*(1-a*a)+h)
    for i in range(16):
        a,c=i/8-1,(i+1)/8-1
        b.face([p(a,-d/2),p(c,-d/2),p(c,d/2),p(a,d/2)],m)
        for j in range(round(d/4)+1):
            v=d*(j/round(d/4)-.5)
            b.tube(p(a,v,.062),p(c,v,.062),.094,ash,6)
        for k in (-1,1):
            pt=[p(a,k*d/2),p(c,k*d/2),(*p(c,k*d/2)[:2],z-.18),(*p(a,k*d/2)[:2],z-.18)]
            b.face(pt if k==1 else pt[::-1],teal)
    for i in range(1,16):
        a=i/8-1
        b.tube(p(a,-d/2,.03),p(a,d/2,.03),.043,zinc,5)

def arc(b,x,y,r,z,h,a1,a2,m,segments=24,frame=None,floors=0,slice_top=True):
    """Circular wall, optional mullions, stacked transoms and roof."""
    def pt(a,d,z):return (x+cos(a)*d,y+sin(a)*d,z)
    for i in range(segments):
        a=radians(a1+(a2-a1)*i/segments)
        c=radians(a1+(a2-a1)*(i+1)/segments)
        b.face([pt(a,r,z),pt(c,r,z),pt(c,r,z+h),pt(a,r,z+h)],m)
        if frame:
            b.tube(pt(a,r+.012,z),pt(a,r+.012,z+h),.05,frame,6)
            for k in range(floors+1):
                level=z+h*k/max(1,floors)
                b.tube(pt(a,r+.015,level),pt(c,r+.015,level),.071,frame,6)
        if slice_top:
            b.face([(x,y,z+h),pt(a,r,z+h),pt(c,r,z+h)],gravel)

def central_library():
    b=Batch('中心图书馆 | 东立面桁架、玻璃门厅及西侧弧翼').at(-912.3,1080.9,0,D(145.6))
    # The atrium is set a little lower than the south reading rooms.
    front,right,back,left=shell(b,0,-12.9,65.4,42.2,29.6,beige)
    roofline(b,-1.32,21.06,62.8,25.5,26.14,ash)
    b.box(-1.32,21.06,13.01,62.8,25.5,26.03,pearl)
    front.joints(0,65.3,28.65,.82,1.35,1.08)
    front.bays(-22,18,4,7,.26,4.08,.71,2.54,2)
    front.bays(6.6,35,6,6,.27,4.09,.79,2.15,2)
    for u in (-12.9,25.96):
        front.box(u,.08,14.7,1.18,.46,28.9,beige)
    for i in range(6):
        front.box(6.6,.08,4.63+i*4.1,37,.20,.18,beige)
    front.box(5.4,.035,26.83,35,.11,.58,granite)
    for j in range(-4,5):front.box(5.4+3.8*j,.21,26.83,.79,.51,.82,ash)
    right.joints(0,42.1,28.74,.81,1.21,1.13)
    right.bays(3.9,21,3,6,.4,4.32,.79,2.16,2)
    right.strips(-16.27,7.35,6,4.34,.35,1.91,.93)
    right.box(-15.84,.12,27.2,6.25,.24,3.7,glass)
    for j in range(5):right.box(-18.2+1.2*j,.29,27.2,.09,.16,3.7,zinc)
    for j in range(6):
        z=.5+4.33*j
        right.box(-9.59,.13,z+1.84,1.91,.31,3.04,glass)
        right.box(-9.59,.73,z+.39,2.96,1.47,.29,ash)
        right.box(-9.59,1.36,z+.96,2.89,.14,1.08,zinc)
        for s in (-1,1):right.box(-9.59+s*1.43,.69,z+.96,.14,1.49,1.08,zinc)
        right.box(15.83,.055,z+1.85,1.94,.12,3.31,granite)
    right.box(2.63,.09,27.5,28.5,.19,.66,granite)
    for j in range(-4,5):right.box(2.63+j*3.08,.27,27.5,.73,.54,.92,ash)
    right.letters('图书馆',19.03,.17,23.1,1.98,True,silver,1.48)
    glasswall=Side(b,32.4,21.08,90)
    glasswall.curtain(0,25.48,.3,25.6,12,11,teal,.08,steel)
    glasswall.entrance(13.75,5.6,7,3.32,0,6)
    for u in (-11.85,11.85):
        for j in range(11):
            for s in (-1,1):glasswall.line(u+s*.88,.2,.4+2.31*j,u-s*.88,.2,2.71+2.31*j,.081,zinc)
    for j in range(10):
        glasswall.box(0,.14,26.4+.31*j,25.62,.14,.11,steel)
    for a in range(-11,13,4):glasswall.box(a,.21,27.78,.09,.09,3.3,steel)
    back=Side(b,-1.32,33.81,180)
    back.strips(1.1,55.1,6,4.09,.51,1.73,2.14)
    left.strips(0,37.98,6,4.21,.63)
    for x in (-34.2,34.2):
        for y in (-35.6,35.6):
            b.box(x,y,16.87,.68,.70,33.74,zinc)
    # The truss is an open rectangular frame, not a flat roof.
    for f,L in zip(sides(b,0,0,68.4,71.2),(68.4,71.2,68.4,71.2)):
        for off in (-4.91,.04):
            f.box(0,off,33.69,L+.47,.51,.61,dark)
        for j in range(17):
            u=L*(j/16-.5)
            f.box(u,-2.38,33.68,.67,5.22,.48,dark)
            f.box(u,-2.38,33.98,.76,5.25,.11,zinc)
            if j%2==0:
                f.box(u,-1.18,31.43,.24,.24,4.25,steel)
            if j<16:
                f.line(u,-4.9,33.43,u+L/16,0,33.43,.047,steel)
                f.line(u,0,33.43,u+L/16,-4.9,33.43,.047,steel)
    for x in (-15,11):
        utility(b,x,-7,29.7,4)
    b.box(-9.3,20.2,27.24,12,8,2.1,pearl)
    arcade(b,11,20,26.27,14,12,1.51,visor)
    # Crescent reading wing. Distinctive west return and open slots at the top.
    b.box(-36,0,11.52,7,50,23.04,ash)
    for i in range(22):
        y=-39+78*(i+.5)/22
        x=-44.1+6.1*(1-(y/39)**2)
        ang=math.atan2(2*6.1*y/39**2,1.)
        b.box(x,y,13.11,8.1,3.86,26.22,beige,ang)
        f=Side(b,x-4.04*cos(ang),y-4.04*sin(ang),-90+math.degrees(ang))
        f.bays(0,3.56,1,6,.15,4.02,.71,2.18,0)
        b.box(x,y,26.27,8.47,4.08,.17,beige,ang)
        if i%2==0:b.box(x+2,y,27.09,.37,.41,1.77,beige,ang)
        b.box(x+2,y,28.02,.64,4.04,.39,beige,ang)
    # Additional small stair lobby at south.
    front.entrance(8.2,4.72,5,2.3,-1.8,3)
    return b.finish()

def rixin():
    b=Batch('日新楼 | 商业中心、立体折线格栅及屋面采光拱').at(-326.7,909.,0,D(171.0))
    south,east,north,west=shell(b,0,0,60.4,87.8,22.17,pearl,lip=.88)
    for f,L in ((south,60.4),(east,87.8),(north,60.4),(west,87.8)):
        f.joints(0,L,21.21,.86,1.3,1.02)
        f.curtain(0,L-1.2,.16,4.15,round(L/1.57),2,glass,.135,dark)
        for c in range(round(L/7)):
            a=L*((c+.5)/round(L/7)-.5)
            f.box(a,.26,4.26,L/round(L/7)-.14,.37,1.08,rng.choice([bronze,granite,dark,ink]))
        for i in range(1,5):
            f.box(0,.08,i*4.29+.49,L+.12,.29,.19,ash)
    # Glass entrance and offset, folded vertical bronze fins based on the commercial frontage.
    for f,L,U,w in ((south,60.4,4,34),(east,87.8,0,38)):
        f.curtain(U,w,4.7,17.41,round(w/1.63),6,shades[1],.26,dark,True)
        for i in range(-5,6):
            a=U+i*w/11.4
            dz=(i%4)*1.33+7.35
            delta=1.2*(-1 if i%3 else 1.)
            for su in (0,.36):
                f.box(a+su,.71,(22.38+dz)/2,.22,.83,22.38-dz,bronze)
                f.line(a+su,.73,dz,a+delta+su,.73,dz-1.8,.15,bronze)
                f.box(a+delta+su,.71,((dz-1.8)+4.82)/2,.22,.83,dz-6.62,bronze)
        for s in (-1,1):
            f.box(U+s*(w/2+.71),.37,13.52,1.21,1.09,17.91,bronze)
        f.entrance(11.15,5.1,2,2.55,U,5,False)
        f.box(U,1.46,5.09,12.78,2.97,.52,granite)
        f.box(U,2.94,5.98,11.77,.19,2.57,dark)
        f.box(U,3.06,5.98,11.56,.14,2.35,shades[5])
        f.letters('日新楼',U,3.22,5.98,1.18,False,brass)
    for u,w in ((-21.3,12.4),(26,5.1)):
        south.bays(u,w,round(w/2.9),4,4.89,4.17,.39,2.79)
    south.letters('日新楼',-11.29,1.25,18.03,1.86,True)
    for u in (-30.1,30.1):
        east.bays(u,19,6,4,4.86,4.24,.54,2.83)
        for i in range(7):
            east.box(u+(i-3)*3.16,.18,13.45,.26,.41,17.47,bronze)
    for f,span in ((north,58),(west,86)):
        f.bays(0,span,int(span/4),4,4.83,4.23,.54,2.35,0)
        f.entrance(9,4.28,2,1.91,0,4)
    arcade(b,2,-15.59,22.36,32.6,54.2,2.54,cap)
    for x in (-24.7,24.7):
        for y in (-38,38):
            a=shell(b,x,y,8,8,25.47,pearl,22.29,.21)[0]
            a.strips(0,5.6,1,2.9,22.35,1.4,1.71)
        for y in (15,29,-15):utility(b,x,y,22.33,3)
    return b.finish()

def yifu_teaching():
    b=Batch('逸夫教学楼 | 北翼、庭院门厅及三段阶梯教室').at(-902.6,795.2,0,D(171))
    # The open court faces west. Northern six-storey block has horizontal strip fenestration.
    south,east,north,west=shell(b,7.3,27.5,96.2,21.4,24.58,ash,lip=.71)
    for face in (south,north):
        for x,w in ((-36.83,19.1),(-13.8,20.21),(11.3,22.24),(35.3,19.31)):
            face.strips(x,w,5,3.91,.5,1.63,1.97)
            face.bays(x,w,round(w/3.45),1,20.17,3.97,.55,1.76)
        for u in (-25.83,-1.71,23.49):
            face.box(u,.09,12.41,2.11,.44,24.58,pearl)
        face.entrance(9.17,4.33,4,2.2,10.7,4)
    for f in (east,west):
        f.bays(0,17.5,4,6,.5,3.91,.62,1.92)
    for x in (-17,15):
        b.box(x,28.4,26.98,8.17,9.3,4.84,ash)
        for k in range(-3,4):
            b.box(x+k*1.17,23.53,27.38,.31,.85,5.52,pearl)
        utility(b,x,28.57,29.5,3)
    utility(b,35,29.11,24.77,3)
    # Three transverse classrooms with separate vaulted roofs.
    for i,y in enumerate((-37.7,-16.91,3.91)):
        h=16.7+i*.12
        fr,rt,bk,lt=shell(b,15,y,21.91,19.91,h,ash)
        rt.strips(0,16.73,4,4,.29,1.61,1.86)
        fr.strips(0,17.83,4,4,.29,1.61,1.81)
        for s in (-1,1):rt.box(s*9.12,.22,h/2,1.34,.68,h,ash)
        arcade(b,15,y,h+.11,20.51,19.84,1.89,cap,True)
        if i==1:rt.entrance(6.84,4.39,4,2.12,0,3)
    southhall=shell(b,-26.1,-37.86,39.16,19.42,13.11,ash)
    arcade(b,-26.11,-37.86,13.31,19.37,39.22,2.11,cap,True)
    for f,span in ((southhall[0],39.16),(southhall[2],39.16),(southhall[3],19.42)):
        f.joints(0,span,12,.93,1.31,1.25)
        for k in range(3):
            f.bays(0,span-3,round((span-3)/1.63),2,1.4+3.62*k,1.09,.37,.61,0)
    f,r,k,w=shell(b,-1.5,-13.96,12,68.23,15.38,ash)
    f.bays(0,9.57,3,4,.25,3.67,.49,1.96)
    w.strips(4.89,43.55,4,3.53,.46)
    for u in (-25.78,1.47,25.36):w.box(u,.21,7.52,1.04,.58,14.97,ash)
    # Recessed dark canopy, large gold lettering and double-height lobby.
    entry=Side(b,-12.99,-6.12,-90)
    entry.box(0,-2.71,4.54,22.34,5.66,9.08,ash)
    entry.joints(0,22,8.01,1,1.6,1.12,.148)
    entry.entrance(14.28,4.38,4,3.51,0,6)
    entry.curtain(0,14.26,4.82,2.36,13,2,glass2,.23,dark)
    entry.letters('逸夫教学楼',0,.34,8.24,1.27,False,brass,1.83)
    wall_link=Side(b,-29.4,10.4,-90)
    wall_link.box(0,-11.5,2.21,12.81,23,4.42,ash)
    wall_link.bays(0,11.16,5,1,.29,3.8,.54,2.4)
    return b.finish()

def yifu_library():
    b=Batch('逸夫图书馆 | 转角题字、报告厅及中庭').at(-663.5,714.6,0,D(171))
    # U-shaped outer plan, four levels of stone cladding and an open inner court.
    front,rt,back,lt=shell(b,0,-23.94,54.8,17.6,16.89,ash)
    for face in (front,back):
        for u,w in ((-18,15.22),(0,17.28),(18,15.22)):
            face.strips(u,w,4,4.02,.26,1.51,1.86)
    front.entrance(11.8,4.71,4,2.63,0,5)
    for f in (rt,lt):f.strips(0,15,4,4.02,.26,1.57,1.89)
    shell(b,-3.6,17.82,47.44,27,17.74,ash)
    corner=shell(b,18.22,3.46,18.29,37.18,17.22,ash)
    f=corner[1]
    f.joints(0,37,16.16,.83,1.37,1.24)
    f.strips(-.93,31.8,4,4.03,.28,1.48,1.72)
    f.bays(-7.68,15.89,13,2,8.42,4.11,.41,1.94,0,.24)
    for j in range(2):f.box(-7.68,.18,10.44+j*4.11,16.52,.15,2.14,ash)
    w=Side(b,-27.32,17.82,-90)
    w.strips(0,23,4,4.08,.31)
    n=Side(b,-3.6,31.32,180)
    n.strips(0,43,4,4.12,.32,1.66,1.9)
    n.joints(0,47.36,16.62,.81)
    shell(b,-23,-5.5,8.8,21.7,12.88,ash)
    shell(b,-14.6,24.1,20.7,12.14,21.72,lintel,17.82)
    utility(b,-15,24.4,21.82)
    # Round corner faces the street intersection.
    x,y=19.19,21.06
    arc(b,x,y,9.27,0,21.18,0,360,ash,48)
    for j in range(-6,20):
        a=j*7.5
        f=Side(b,x+9.27*cos(D(a)),y+9.27*sin(D(a)),a+90)
        f.box(.6,0,10.57,.026,.056,21.15,joint)
    for j in range(1,16):arc(b,x,y,9.29,j*1.32,.017,-40,151,joint,29,slice_top=False)
    sign=Side(b,x+9.29*cos(D(27)),y+9.29*sin(D(27)),117)
    sign.letters('逸夫图书馆',0,.15,12.68,1.86,True,brass,1.45)
    strip=Side(b,x+9.24*cos(D(7)),y+9.24*sin(D(7)),97)
    strip.curtain(0,1.59,1.51,18.24,2,11,glass,.12,dark)
    # Low connecting entrance and lecture-room wing.
    h=Side(b,29.29,-15.86,90)
    h.box(0,-1.88,6.76,15.91,4.08,13.52,ash)
    h.joints(0,15.9,12.47,.9,1.14,1.13,.18)
    h.entrance(10.7,4.22,3,1.98,0,4)
    h.letters('报告厅',0,.25,8.2,1.28,False,brass,1.57)
    for x,y in ((-16,-21),(7,-22)):
        b.box(x,y,18.64,6.57,6.48,3.44,ash)
    utility(b,-4.3,9,17.91,3)
    return b.finish()

# Geography of the Tang Aoqing ensemble uses one continuous coordinate frame.
def tang_main():
    b=Batch('唐敖庆楼 | 中央塔楼、弧形题字幕墙及双尖塔').at(-1161.8,874.7,0,D(145.6))
    # Entrance block and its upper illuminated screen.
    f,rt,n,lt=shell(b,0,-2.2,23.6,47.6,37.48,clay)
    f.joints(0,23.6,35.9,1.27,1.54,1.32)
    n.bays(0,22,6,9,.26,4.06,.68,2.21)
    for u in (-9.3,9.3):
        f.bays(u,3.87,1,8,.32,4.18,.82,2.46,2)
        f.box(u+math.copysign(1.98,u),.12,17.84,.47,.44,34.63,chalk)
    f.entrance(12.95,9.01,25,2.67,0,6,False,False)
    # Split granite staircase and railings.
    for side in (-1,1):
        for i in range(25):
            b.box(10.55*side,-28.88-i*.34,(4-.16*i)/2,7.68,.36,4-.16*i,ash)
        for x in (6.52,14.1):
            for i in (0,5,10,15,20,25):
                b.tube((x*side,-28.66-i*.34,4-.16*i),(x*side,-28.66-i*.34,5-.16*i),.044,zinc)
            for h in (4.52,5):
                b.tube((x*side,-28.66,h),(x*side,-37.16,h-4),.048,zinc)
        b.box(side*10.55,-27.31,2,7.77,2.82,4,ash)
    for v in (9.18,31.73):
        arc(b,0,-12.2,15.98,v,1.61,-115.8,-64.2,ash,26)
        arc(b,0,-12.2,16.09,v+1.17,.41,-115.8,-64.2,chalk,26)
    arc(b,0,-12.2,15.54,10.72,21.26,-115.7,-64.3,azure,18,silver,12)
    f.letters('唐敖庆楼',.26,1.99,21.3,2.75,True,brass,1.46)
    # Wide recessed upper skylight bracket between two white-clad finials.
    crest=Side(b,0,-24.81)
    crest.box(0,-6.6,39.28,15.9,13.6,4.09,chalk)
    crest.curtain(0,10.01,37.53,3.62,7,2,glass2,.3,silver)
    b.box(0,-13.89,41.39,20.08,24.31,.59,chalk)
    for s in (-1,1):
        x=6.47*s
        crest.box(x,.69,38.06,3.74,4.29,10.73,ash)
        crest.box(x,2.93,38.63,1.62,.18,9.57,azure)
        for k in range(12):
            crest.box(x,3.02,34.18+.8*k,3.47,.12,.063,silver)
        crest.box(x,2.94,43.41,1.14,.22,.42,brass)
        b.tube((x,-27.45,43.45),(x,-27.45,48.12),.154,zinc,8,.041)
        for z in (44.38,44.61,44.84):b.tube((x,-27.45,z),(x,-27.45,z+.1),.41,brass,9)
        # Paired nine-storey blocks with open roof courts.
        a=31.27*s
        front,rs,back,ls=shell(b,a,-18.99,38.21,14.91,36.63,clay,lip=.63)
        front.joints(0,38.01,31.34,5.22,1.49,1.27)
        front.box(0,.16,3.82,38,.39,7.74,granite)
        front.box(0,.21,21.92,28.65,.51,27.72,pearl)
        front.bays(0,28.03,6,7,7.98,3.98,.78,2.38,2,.51)
        front.bays(-16.59*s,4.16,1,8,3.69,3.99,.61,2.34,2)
        for i in range(-3,4):
            if i%2!=0:
                front.box(4.68*i,.66,21.61,.83,.97,28.37,chalk)
                front.box(4.68*i,.94,22.11,.18,.83,28.62,ash)
            else:
                front.box(i*4.68,.63,21.71,.38,.51,28.24,clay)
        for j in range(-1,2):
            u=9.37*j
            front.curtain(u,7.55,.47,6.96,6,5,shades[3],.46,silver)
            for n2 in (-1,1):front.box(u+n2*4.21,.43,4.07,.69,.56,8.03,ash)
        for i in range(-5,6):
            front.box(i*3.17,.33,36.32,.15,.68,3.41,zinc)
        front.box(0,2.17,36.97,39.73,5.14,.58,chalk)
        back.bays(0,34,8,9,.35,3.94,.66,2.15,0)
        (rs if s>0 else ls).bays(0,13,3,9,.4,3.93,.67,2.18)
        rear=shell(b,a,17.82,38.31,14.59,31.76,clay)
        for f2 in (rear[0],rear[2]):f2.bays(0,34.79,9,8,.41,3.78,.64,2.06,0)
        east=shell(b,43.45*s,-.5,13.79,22.2,33.91,clay)
        (east[1] if s>0 else east[3]).strips(0,17.93,8,4.01,.43,1.53,2.19)
        b.box(a,-.42,4.42,24.81,22.41,8.81,pearl)
        arcade(b,25.5*s,-.42,8.86,18.74,21.33,1.55,visor)
        for a1,a2 in ((-19.6,17.31),):
            for tx in (12.48*s,49.12*s):
                b.box(tx,-.5,36.88,1.07,38.73,.61,chalk)
                for j in range(6):
                    b.box(tx,a1+(a2-a1)*j/5,34.25,.27,.29,5.49,zinc)
            b.box(a,17.64,36.88,37.84,1.13,.61,chalk)
            for i in range(10):
                b.box(a-16.87+i*3.71,17.64,34.36,.31,.34,5.12,zinc)
        utility(b,a,19.66,31.9,3)
        # South returns and square pylons below the rising roof.
        ext=shell(b,44.52*s,-35.73,12.92,18.29,20.68,clay)
        for j in (1,3):ext[j].bays(0,16.74,4,5,.13,3.96,.65,2.29)
        ext[0].bays(0,10.84,3,5,.29,3.95,.71,2.38)
        b.box(44.52*s,-35.09,20.91,15.62,22.31,.67,pearl)
        x=15.65*s
        b.box(x,-37.15,5.51,3.51,3.61,11.02,clay)
        b.box(x,-39.02,5.56,1.44,.21,10.55,glass)
        for j in range(12):b.box(x,-39.15,j*.82+.75,1.47,.16,.07,silver)
        b.box(x,-37.12,11.27,3.96,4.1,.54,ash)
        b.box(x,-37.12,12.08,1.96,2.14,1.39,glass2)
    return b.finish()

def tang_wing(s):
    b=Batch('唐敖庆楼 | '+('东' if s>0 else '西')+'翼、弧顶连廊及后院').at(-1161.8,874.7,0,D(145.6))
    x,y=(112.1,-48.6) if s>0 else (-113.1,-51.6)
    # Two parallel lab wings per side, open court in the middle.
    for k in (-1,1):
        yc=y+k*24.01
        front,rt,back,lt=shell(b,x,yc,60.74,17.79,23.95,clay)
        for f in (front,back):
            f.box(0,.12,2.04,59.92,.29,4.09,granite)
            f.box(0,.11,13.65,50.61,.29,18.73,ash)
            f.bays(0,48.03,12,6,.24,3.84,.79,2.18,1,.32)
            for j in range(-3,4):f.box(j*8,.37,13.93,.61,.74,19.96,chalk)
            for j in (-26.2,26.2):
                f.box(j,.25,14.1,1.09,.6,18.97,clay)
                f.curtain(j+math.copysign(1.79,j),1.48,4.17,17.91,1,5,glass2,.18,silver)
        (lt if s==1 else rt).bays(0,15,4,6,.34,3.82,.65,1.98,0)
        # Elongated lens-shaped metal screen on top of the two laboratory roofs.
        for sy in (-1,1):
            for i in range(18):
                a,c=i/9-1,(i+1)/9-1
                def parabola(u,z):return (x+u*24,yc+sy*(1.25+4.23*(1-u*u)),z)
                p,q=parabola(a,27.21),parabola(c,27.21)
                b.box((p[0]+q[0])/2,(p[1]+q[1])/2,27.17,hypot(q[0]-p[0],q[1]-p[1])+.11,.52,.56,pearl,atan2(q[1]-p[1],q[0]-p[0]))
                b.tube(parabola(a,24.11),p,.095,zinc,7)
        for i in (-1,1):b.box(x+25.39*i,yc,24.93,5.46,7.98,1.95,clay)
    out=shell(b,x+s*32.38,y,13.01,63.22,20.23,clay)
    f=out[1] if s>0 else out[3]
    for j in (-22,-7.33,7.33,22):
        f.strips(j,11.61,5,3.79,.32,1.69,2.13)
        for u in (-6.03,6.03):f.box(j+u,.18,11.61,.89,.7,16.91,clay)
    f.box(0,.19,1.81,62.67,.39,3.72,granite)
    arc(b,x+s*35.28,y-28.58,5.2,.1,17.57,0,360,glass2,21,silver,8)
    arc(b,x+s*35.28,y-28.58,5.51,17.61,.91,0,360,clay)
    inside=shell(b,x-s*29.17,y,10.2,49,22.17,clay)
    l=inside[3] if s>0 else inside[1]
    l.curtain(0,35.41,.39,20.54,22,9,glass,.13,silver)
    arc(b,x-s*33.71,y,6.46,0,20.71,0,360,glass2,24,silver,10)
    arc(b,x-s*33.71,y,6.88,20.72,.96,0,360,ash)
    side=Side(b,x-s*40.14,y,-90*s)
    side.box(0,-2.39,2.11,14.95,5.27,4.21,ash)
    side.entrance(12,3.95,3,2.34,0,5)
    b.box(x-s*33.61,y,23.59,10.18,12.94,3.67,ash)
    # Enclosed pedestrian links between middle and outer wings.
    inside_end=x-s*34
    for i in (0,1):
        xx=(inside_end+s*49.92)*.5
        w=abs(inside_end-s*49.92)
        z=11.4+5.26*i
        b.box(xx,-31.48,z,w,5.16,3.18,glass)
        for j in (-1,1):
            f=Side(b,xx,-31.48+j*2.56)
            if j<0:f.curtain(0,w,z-1.41,2.82,16,1,glass2,.04,silver)
            b.box(xx,-31.48,z+j*1.57,w+.35,5.81,.45,ash)
    # Ochre laboratories north of the campus court are separate open squares.
    xr,yr=(119.6,48.45) if s>0 else (-106.62,43.9)
    skin=ochre if s>0 else amber
    for k in (-1,1):
        q=shell(b,xr,yr+k*25.4,68.33,15.52,22.96,skin,lip=1.11)
        f=q[0] if k==-1 else q[2]
        f.bays(0,60.51,15,6,.41,3.61,.64,1.99,1)
        f.box(0,.29,1.79,68.49,.59,3.61,granite)
        if k==-1:
            for j in range(-7,8):
                f.box(j*4.03-1.76,.31,10.72,.47,.8,14.64,pearl)
            f.box(0,.41,18.17,58.91,.96,.66,skin)
        (q[2] if k==-1 else q[0]).bays(0,41,10,6,.38,3.62,.65,1.92,0)
        for j in (1,3):
            q[j].bays(0,11.62,3,6,.31,3.61,.59,1.89,0)
    for k in (-1,1):
        q=shell(b,xr+k*27.41,yr,13.46,35.39,21.32,skin)
        f=q[1] if k==1 else q[3]
        f.curtain(0,30.51,2.19,16.56,15,5,shades[2],.14,dark)
        for i in range(-5,6):f.box(i*3.07,.41,10.83,1.13,.74,18.26,skin)
        (q[3] if k==1 else q[1]).bays(0,33.61,9,5,.39,3.94,.65,2.02,0)
        if k==s:f.entrance(12.62,4.22,3,2.21,0,5)
        utility(b,xr+k*27,yr,21.48,2)
    b.flat(xr,yr,.16,41.42,35.36,paving)
    return b.finish()

def tang_annex():
    b=Batch('唐敖庆楼 | 北侧低层附楼').at(-1161.8,874.7,0,D(145.6))
    for x in (-26.53,26.53):
        q=shell(b,x,48.31,46.94,29.61,8.11,ochre)
        for f in (q[0],q[2]):f.bays(0,42.81,10,2,.39,3.69,.74,2.13,1)
        q[1 if x>0 else 3].bays(0,26.42,6,2,.39,3.69,.69,2,0)
        utility(b,x,52.31,8.23,3)
    shell(b,0,39,9.93,41,9.18,pearl)
    return b.finish()

def lake_glass():
    b=Batch('东门湖畔 | 玻璃长楼与圆厅').at(-1421.6,971.9,0,D(147.4))
    f,r,k,l=shell(b,0,10.86,116.16,18.13,25.79,ash)
    for q in (l,r):q.bays(0,15.15,4,6,.32,4,.51,2.35)
    for q in (f,k):q.strips(0,109.64,6,4.08,.44)
    shell(b,0,-4.41,101.57,14.62,15.81,ash)
    for x in (-25,25):
        arcade(b,x,-4.4,16.05,13.42,42.12,1.27,visor,True)
    front=shell(b,0,-14.26,118.86,9.67,21.11,ash)
    panel=front[0]
    panel.curtain(0,118.88,.55,20.41,73,13,teal,.16,silver)
    panel.entrance(18.2,4.81,5,3.22,-4.61,8)
    for i in range(-16,17):panel.box(3.49*i,.43,10.64,.14,.71,20.52,silver)
    for i in (1,2,3,4,5):
        panel.box(0,.34,i*3.63,118.96,.46,.18,zinc)
    for i in (1,3):front[i].curtain(0,9.68,.52,20.44,6,11,teal,.15,silver)
    for x in (-54,0,54):
        b.box(x,-4.16,18.41,8.86,13.79,5.23,ash)
        utility(b,x,8.76,25.92,3)
    b.box(30,-28.61,5.88,6.16,20.14,3.71,teal)
    b.box(30,-28.61,7.81,6.47,20.16,.37,zinc)
    for x in (26.88,33.12):
        for y in range(-37,-19,2):b.box(x,y,5.83,.11,.14,3.81,silver)
    x,y=30,-43.22
    arc(b,x,y,13.13,0,8.91,0,360,teal,44,silver,3)
    arc(b,x,y,13.59,8.91,1.03,0,360,zinc,44)
    b.tube((x,y,9.91),(x,y,10.31),9.91,visor,44)
    for a in (0,pi/2):
        b.box(x,y,10.39,19.86,.23,.19,zinc,a)
    return b.finish()

def dome(b,x,y,z,r,drop):
    b.tube((x,y,z-.14),(x,y,z+.14),r+.21,ash,36)
    for i in range(10):
        a,c=(pi/2)*i/10,(pi/2)*(i+1)/10
        def p(a,t):return x+r*cos(t)*cos(a),y+r*sin(t)*cos(a),z+drop*sin(a)
        for j in range(32):
            u,v=j*pi/16,(j+1)*pi/16
            b.face([p(a,u),p(a,v),p(c,v),p(c,u)] if i<9 else [p(a,u),p(a,v),p(c,v)],cap)
            if j%2==0:b.tube(p(a,u),p(c,u),.035,zinc,5)
    b.tube((x,y,z+drop-.09),(x,y,z+drop+1.91),.11,zinc,8,.01)

def north_domes():
    b=Batch('励志路 | 三圆顶转角楼').at(-793.,686.,0,D(171.))
    for x,y,w,d in ((-5.9,-2.1,58.2,18.8),(27.49,19.05,15.28,51.09)):
        sides0=shell(b,x,y,w,d,16.21,pearl,lip=.86)
        for f,L in zip(sides0,(w,d,w,d)):
            f.box(0,.16,1.46,L+.19,.34,2.92,beige)
            n=max(2,round(L/5.92))
            f.bays(0,L-1,n,1,.33,2.33,.48,1.13,0)
            f.bays(0,L-1,n,2,3.01,4.17,.59,3.65,1)
            f.bays(0,L-1,n*2,1,11.65,3.56,.39,1.86,0)
            for h in (3.12,11.71,15.92):
                f.box(0,.23,h,L+.23,.46,.32,chalk)
            for k in range(n+1):
                u=(L-1)*(k/n-.5)
                f.box(u,.16,7.38,.48,.49,8.41,chalk)
    for x,y,r,z in ((-31,-7.67,3.36,19.33),(31.05,40.47,3.33,19.29),(22.37,-4.89,5.32,21.41)):
        b.box(x,y,z*.5-1,2*r+1.81,2*r+1.81,z-2,ash)
        b.box(x,y,z-2.09,2*r+2.25,2*r+2.25,.32,chalk)
        arc(b,x,y,r+.1,z-2,2.08,0,360,chalk)
        for a in range(0,360,30):
            f=Side(b,x+(r+.09)*cos(D(a)),y+(r+.09)*sin(D(a)),a+90)
            f.box(0,.03,z-1,.91,.15,1.51,glass)
        dome(b,x,y,z,r,r*.87)
    entry=Side(b,23.3,-5.2,45)
    entry.box(0,-1.7,9.17,18.57,14.21,18.34,ash)
    portal=Side(b,*entry.p(0,5.52,0)[:2],45)
    portal.entrance(6.02,7.04,8,2.46,0,3,False)
    portal.curtain(0,5.44,9.63,6.12,4,3,glass,.21,dark)
    for u in (-4.18,4.18):portal.box(u,1.51,4.12,1.28,2.73,8.24,pearl)
    portal.box(0,1.62,8.33,10.33,3.53,.58,pearl)
    for y in (.01,3.42):
        b.face([portal.p(-5.31,y,8.54),portal.p(5.31,y,8.54),portal.p(0,y,11.06)],ash)
    for side in (-1,1):
        b.face([portal.p(0,.01,11.06),portal.p(0,3.42,11.06),portal.p(side*5.31,3.42,8.54),portal.p(side*5.31,.01,8.54)],cap)
    return b.finish()

def north_glass():
    b=Batch('逸夫教学楼北侧 | 玻璃弧厅、连廊与格栅').at(-887.,687.,0,D(171.))
    for x,y,w,d in ((-.74,19.29,16.51,59.42),(49.62,-24.03,50.77,17.22)):
        block=shell(b,x,y,w,d,15.78,beige)
        for f,L in zip(block,(w,d,w,d)):
            f.bays(0,L-1.55,round((L-1.55)/4.01),4,.19,3.72,.71,2.35,1)
            f.box(0,.29,13.89,L,.7,1.25,glass2)
            f.box(0,.22,1.02,L,.51,1.98,granite)
            for i in range(round(L/8)+1):
                f.box((L-1.03)*(i/round(L/8)-.5),.33,7.88,.53,.77,15.67,pearl)
    x,y=8.88,-11.49
    arc(b,x,y,21.24,0,13.68,-125,104,teal,41,silver,8)
    b.tube((x,y,0),(x,y,13.61),20.99,teal,48)
    # Crescent-shaped gallery roof.
    def p(r,a,z):return x+r*cos(D(a)),y+r*sin(D(a)),z
    for i in range(32):
        a,c=-83+i*5.6,-83+(i+1)*5.6
        b.face([p(17.2,a,15.24),p(25.3,a,15.24),p(25.3,c,15.24),p(17.2,c,15.24)],ash)
        for r in (17.2,25.3):
            b.face([p(r,a,12.74),p(r,c,12.74),p(r,c,15.24),p(r,a,15.24)],beige)
            b.tube(p(r,a,15.28),p(r,c,15.28),.095,zinc,5)
        if i%3==0:b.tube(p(23.3,a,0),p(23.3,a,13.78),.29,silver,8)
    # White-tipped central cone and large rectangular sun screen.
    b.tube((x,y,13.62),(x,y,26.51),5.42,glass,32,.04)
    b.tube((x,y,21.87),(x,y,26.73),2.02,chalk,32,.05)
    for a in range(0,360,30):b.tube(p(5.41,a,13.62),p(.04,a,26.52),.081,ash,6)
    for xx in (-8.6,-1.92,8.17,18.25,25.38):
        b.box(xx,-34.34,7.75,.49,.59,15.52,zinc)
        b.box(xx,-30.21,15.48,.61,8.91,.68,pearl)
    for yy in (-34.34,-26.22):
        b.box(8.41,yy,15.45,34.78,.61,.66,pearl)
    for i in range(51):b.box(-8.51+i*.67,-30.21,15.38,.17,8.01,.23,ash)
    for xx in (-8.61,-1.48):
        b.box(xx,-12.89,15.48,.62,31.13,.67,pearl)
        for yy in (-25,-15,-5):
            b.box(xx,yy,7.69,.47,.55,15.38,zinc)
            b.box(-5.1,yy,15.47,7.64,.57,.67,pearl)
    for i in range(43):b.box(-5.1,-26.11+i*.66,15.33,7.03,.17,.29,pearl)
    e=Side(b,8.88,-32.83)
    e.entrance(12.55,4.64,4,2.16,0,5)
    return b.finish()

def circular_hall():
    b=Batch('创新路 | 蓝带窗组团与圆形报告厅').at(-788.,792.,0,D(171.))
    for x,y,w,d in ((-37.76,8.21,55.03,18.17),(-57.43,-14.4,16.28,27.61),
                    (1.92,22.38,16.04,36.38),(3.42,49.48,33.65,18.3)):
        q=shell(b,x,y,w,d,18.78,ash)
        for f,L in zip(q,(w,d,w,d)):
            if L>22:
                for k in range(5):
                    z=1.89+3.63*k
                    f.box(0,.1,z,L-1.41,.26,2.19,azure)
                f.bays(0,L-1.91,round((L-1.91)/3.71),5,.19,3.64,.64,1.61,1,.26)
            else:
                f.bays(0,L-1.62,3,5,.17,3.63,.43,1.81,0)
    shell(b,-9.08,10.84,17.41,18.31,21.47,ash)
    for x,y in ((-64.21,-21.68),(-1.25,3.92),(17.11,54.77)):
        arc(b,x,y,2.77,.31,18.7,0,360,glass2,16,silver,10)
        arc(b,x,y,2.98,18.97,.76,0,360,ash,16)
    # Annular drum with a recessed open centre.
    x,y=5.,-14.89
    arc(b,x,y,18.49,.32,6.41,0,360,ash,54,slice_top=False)
    arc(b,x,y,4.01,.31,6.43,0,360,glass2,27,dark,3,False)
    for j in range(54):
        a,c=j*pi/27,(j+1)*pi/27
        def p(r,a,z):return x+r*cos(a),y+r*sin(a),z
        b.face([p(4,a,6.76),p(18.51,a,6.76),p(18.51,c,6.76),p(4,c,6.76)],gravel)
        b.tube(p(4,a,6.86),p(4,c,6.86),.19,ash,6)
        if j%9<7:
            fac=Side(b,*p(20.1,(a+c)/2,0)[:2],math.degrees((a+c)/2)+90)
            fac.box(0,-.68,2.88,2.49,2.91,5.73,ash)
            fac.box(0,.85,2.94,2.47,.3,2.76,azure)
            fac.box(0,1.12,2.97,.12,.28,2.67,zinc)
            fac.box(0,-.48,5.98,2.51,3.99,.53,pearl)
    fac=Side(b,x,y-18.48)
    fac.entrance(6.71,4.79,5,2.76,0,3)
    return b.finish()

def build():
    rng.seed(46087)
    palette()
    buildings=[rixin(),yifu_library(),yifu_teaching(),central_library(),tang_main(),
               tang_wing(-1),tang_wing(1),tang_annex(),lake_glass(),
               north_domes(),north_glass(),circular_hall()]
    for ob in buildings:
        ob['site_reference']='map.jlu.edu.cn · 前卫南区 / GIS 4'
    return buildings
