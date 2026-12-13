"""Three outlying campus groups from the JLU GIS level-4 map.
Positions and heights are visually estimated. These are exterior models.
"""
from core import *
from geo import m
from trees import tree
import east_core as e

rng=random.Random(16111)

def site(name,px,py,angle):
    return Batch(name).at(*m(px,py),0,D(angle))

def plant(b,x,y,h=9,k=None):
    xx,yy,z=b.tr(x,y)
    tree(xx,yy,rng.uniform(.76,1.15)*h,k if k is not None else rng.randrange(4),0,.08)

def path(b,p,w,m=0,z=.069):
    b.path(p,z,w,m or paving)

def crosswalk(b,x,y,w=6):
    for i in range(-4,5):b.flat(x+i*.72,y,.097,.31,w,line)

def park(b,x,y,n,w=2.68,dy=5.46):
    b.flat(x,y,.068,w*n+.6,dy+.6,asphalt)
    for i in (-1,1):b.flat(x,y+i*dy/2,.076,w*n,.089,line)
    for i in range(n+1):b.flat(x+w*(i-n/2),y,.076,.081,dy,line)

def fence(b,x,y,L,n=27,rot=0):
    f=e.Side(b,x,y,rot)
    for i in range(n+1):f.box(L*(i/n-.5),0,.67,.17,.17,1.29,e.lintel)
    for k in (0,1):f.box(0,0,.33+.89*k,L,.083,.087,e.zinc)

def bar(b,x,y,w,d,levels,skin,fl=3.31,mode=0,entry=None,mask=(0,1,2,3),angle=0):
    # Long dorm blocks have individually framed windows. Other wings use strip glazing.
    h=levels*fl+.57
    deg=D(angle)
    c,s=cos(deg),sin(deg)
    def loc(u,v):return x+u*c-v*s,y+u*s+v*c
    b.box(x,y,h/2,w,d,h,skin,deg)
    b.box(x,y,.49,w+.21,d+.21,.96,e.granite,deg)
    b.box(x,y,h+.08,w+.39,d+.39,.22,e.ash,deg)
    b.flat(x,y,h+.21,w-.1,d-.1,e.gravel,deg)
    for j,(u,v,L) in enumerate(((0,-d/2,w),(w/2,0,d),(0,d/2,w),(-w/2,0,d))):
        f=e.Side(b,*loc(u,v),j*90+angle)
        f.box(0,0,h+.41,L+.29,.28,.53,e.ash)
        f.box(0,0,h+.68,L+.41,.34,.083,silver)
        if j not in mask:continue
        if mode==0:
            n=max(2,round((L-1.04)/3.49))
            f.bays(0,L-1.04,n,levels,.4,fl,.54,1.71,0)
            for i in range(levels):
                f.box(0,.074,.55+(i+1)*fl,L+.15,.22,.113,e.ash)
                for t in range(n):
                    a=(L-1.04)*((t+.5)/n-.5)
                    f.sheet(a,.133,.4+fl*(i+.51),.064,1.73,silver)
                    if n>8 and i>0 and rng.random()<.073:
                        f.box(a+.41,.29,.57+fl*(i+.11),.86,.49,.51,e.chalk)
                        f.box(a+.41,.54,.57+fl*(i+.11),.66,.029,.32,e.lintel)
        else:
            f.strips(0,L-.81,levels,fl,.29,1.45,1.99)
            if mode==1:
                for k in range(levels+1):
                    f.box(0,.13,.18+fl*k,L+.29,.47,.18,e.chalk)
                for sgn in (-1,1):
                    f.box(sgn*(L/2-1.87),.21,h/2,3.69,.54,h,e.ash)
        if entry==j:
            span=min(6.2,L*.58)
            f.box(0,.26,fl*.5,span+1.96,.74,fl,skin)
            f.entrance(span,fl-.31,3,2.21,0,2,False,False)
            f.box(0,1.26,fl,span+1.57,3.12,.41,e.ash)
    return h+.25

def west():
    # X follows Xuehai Street. NE and SW apartment ranges are distinct.
    b=site('学海街 | 宿舍庭院与公共服务楼',295.68,364.39,-124.4)
    terra=mat('学海街 | 暖陶色面砖','a1543c',.79,0,'ca8667',3.32,.016)
    terra2=mat('学海街 | 粉陶面砖','bd8370',.72,0,'d39887',2.64,.015)
    b.flat(0,2,.044,224.1,178.84,sidewalk)
    b.flat(0,2,.049,218.5,173.4,grass)
    for x,y,w,d in ((-65,53,82,66),(51,46,110,76),(-53,-49,110,69),(55,-49,85,69)):
        b.flat(x,y,.052,w,d,paving)
        for k in range(1,int(w/3)):
            b.flat(x-w/2+3*k,y,.055,.036,d,e.ash)
    path(b,[(-108,4),(110,4)],8.21,asphalt)
    path(b,[(-15,88),(-15,17),(6.5,-7),(6.5,-88)],9.27,asphalt)
    path(b,[(-101,12),(-101,5),(-101,-11)],6.22,asphalt)
    crosswalk(b,6.5,3,8.3)
    path(b,[(51,18),(51,8)],6.96)
    path(b,[(46,-80),(46,-44),(46,-30)],4.58)
    b.tube((9.7,5.97,.06),(9.7,5.97,.17),10.66,grass2,24)
    for x,y in ((4,5.7),(11.3,3.4),(13.4,9.7)):plant(b,x,y,8.77)
    # Seven storeys around a pair of enclosed courts.
    for cy in (21.76,70.71):
        bar(b,51,cy,98.49,14.6,7,terra,3.17,0,0 if cy<40 else None)
    for cx in (8.57,50.91,93.4):
        bar(b,cx,46.2,13.86,34.41,7,terra,3.17,0,None,(1,3))
    for x in (29.52,72.28):
        b.flat(x,46.26,.092,27.28,33.22,grass2)
        b.flat(x,46.26,.11,3.61,33.22,paving)
        for s in (-1,1):
            plant(b,x+s*6.44,48.83+5.5*s,9)
            plant(b,x+s*5.84,39.31,7.3)
    # West public building has one deep span and a smaller open court.
    bar(b,-82.83,53.1,37.32,57.65,3,terra,3.92,0,3)
    for cy in (30.91,75.44):bar(b,-47.92,cy,32.82,13.17,3,terra,3.92,0,0 if cy<40 else None,(0,2))
    bar(b,-37.41,53,11.86,31.74,3,terra,3.92,0,None,(1,3))
    for cy in (33.17,72.91):
        b.box(-48.12,cy,13.78,12.66,6.76,2.93,terra)
        b.box(-48.12,cy,15.33,12.84,7.02,.29,e.ash)
    # Apartment range against Xuehai Street. Retain the two bent returns at the east.
    bar(b,-52.7,-74.14,101.51,14.51,5,terra,3.29,0,0)
    bar(b,-64.69,-22.77,77.48,14.21,5,terra,3.29,0,0)
    for x in (-96.17,-51.36):
        bar(b,x,-48.38,13.98,37.25,5,terra,3.29,0,3 if x<-60 else None,(1,3))
    bar(b,-19.06,-30.14,24.8,13.86,5,terra,3.29,0,None,(0,1,2),-39)
    bar(b,56.75,-74.32,77.73,14.29,5,terra2,3.27,0,2)
    bar(b,88.23,-49.55,14.7,35.35,5,terra2,3.27,0,None,(1,3))
    bar(b,68.61,-25.86,54.2,13.23,5,terra2,3.27,0,None,(0,2))
    bar(b,32.76,-33.64,29.3,13.24,5,terra2,3.27,0,None,(0,2,3),37)
    for x,y in ((-74,-48),(-29,-51),(49,-50),(68,-50)):
        b.flat(x,y,.077,17.71,24.58,grass2)
        for k in (-1,1):plant(b,x+3.3*k,y+k*6.1,8.88)
    for x in range(-96,99,11):
        if abs(x-7)>8 and abs(x+53)>6:plant(b,x,-84,8.37)
    for x in range(-96,99,14):
        if abs(x+17)>9:plant(b,x,84.5,8.44)
    for y in range(-73,74,11):
        for s in (-1,1):
            if abs(y)>9:plant(b,s*106.42,y,8.47)
    b.box(12.19,-78.69,1.56,4.76,5.13,3.12,e.ash)
    b.box(12.19,-78.69,2.11,4.89,5.24,1.37,glass2)
    b.box(12.19,-78.69,3.23,5.21,5.51,.32,e.zinc)
    return b.finish()

def south():
    b=site('火炬路 | 教学组团与内院',1057.43,881.58,170.)
    b.flat(0,-12.6,.037,150.6,181.1,grass2)
    b.flat(0,-4.21,.044,145.81,154.6,asphalt)
    b.flat(-3.82,-3.99,.052,123.72,141.5,grass)
    b.flat(-5.63,15,.061,22.49,40.78,paving)
    b.flat(-4.06,52.66,.057,106,32,paving)
    b.flat(-49,-5.57,.059,33.21,71.83,paving)
    b.flat(32.31,-10.21,.058,38.42,67.61,paving)
    b.flat(-2.15,-59.28,.06,125.49,31.26,paving)
    path(b,[(-80,-42),(71,-42)],5.23)
    path(b,[(-3.66,35),(-3.66,-47)],3.62)
    path(b,[(-44,17),(33,17)],3.11)
    path(b,[(-37,-12),(25,-12)],2.91)
    path(b,[(-34,-31),(-8,-12),(21,4)],2.29)
    path(b,[(68,18),(68,86)],6.51,asphalt)
    for y in (44.4,51.91,59.36):
        park(b,57.61,y,7)
    for y in (-64.51,-52.88):
        park(b,30.54,y,13)
    z=bar(b,-6.96,51.18,101.5,26.6,7,e.ash,3.71,1)
    # Broad projecting entrance with full-height palladian fins.
    f=e.Side(b,-6.96,37.4)
    f.box(0,.42,13.67,22.8,2.7,27.34,e.chalk)
    f.curtain(0,18.54,.41,26.05,12,11,glass2,1.9,e.dark)
    for n in range(-4,5):f.box(n*2.19,2.44,16.18,.63,1.3,21.94,e.chalk)
    bar_entry=e.Side(b,-6.96,35.3)
    bar_entry.entrance(14.83,5.36,7,4.62,0,6)
    for x in (-47,-32,-18,-2,13,31):
        b.box(x,49.4,z+1.47,10,6.23,2.85,e.ash)
        b.box(x,49.4,z+2.96,10.36,6.64,.21,e.pearl)
    for x in (-32,9):
        e.utility(b,x,58.43,z,4)
    for x,y,w,d,l,fl in ((-46.71,-5.93,26.92,60.71,4,3.83),(32.33,-10.46,32.3,60.12,4,3.86),
                       (-38.87,-61.61,42.16,22.11,6,3.53),(-8.35,-61.62,18.81,22.12,3,3.53),(32.83,-61.49,42.33,22.61,5,3.49)):
        z=bar(b,x,y,w,d,l,e.pearl,fl,1,1 if x<-30 else 3)
        b.box(x+w*.13,y+d*.26,z+1.29,8.61,6.31,2.48,e.ash)
        b.box(x+w*.13,y+d*.26,z+2.64,8.96,6.57,.35,e.chalk)
        e.utility(b,x-w*.23,y-d*.16,z,2)
    for x in (-25.1,-15,7.41):
        for y in (-31,-20,-4,7,24):plant(b,x+rng.uniform(-1.4,1.4),y,10.41)
    for x in range(-62,67,10):
        for y in (-94.87,75.48):
            plant(b,x,y+rng.uniform(-1,1),10.88)
    for y in range(-74,67,11):plant(b,74.18,y,8.51)
    fence(b,-1,-82.15,141.8)
    return b.finish()

def southern_tower():
    b=site('天河街 | 弧形高层与裙房',1250.05,850.16,170.)
    b.flat(-6,-15,.049,91.82,129.1,asphalt)
    b.flat(-6,-98.7,.049,17.21,40.6,asphalt)
    b.flat(56.93,41.34,.048,115.93,29.6,asphalt)
    b.flat(11.1,-3.86,.063,51.2,104.51,grass2)
    b.flat(3.54,-49.2,.074,38.62,20.53,paving)
    path(b,[(0,-43),(-6,-105)],4.13)
    park(b,-31,-65.41,9)
    park(b,-30,-72.2,9)
    park(b,2.78,-66.71,8)
    park(b,-32,32.42,11)
    for x in (50.64,76.61,102.58):
        for y in (33.3,48.94):park(b,x,y,8)
    # Ground projection gives a tower width of approximately 40 m.
    f,r,k,l=e.shell(b,0,0,40.12,22.6,54.93,e.pearl)
    for q in (r,l):q.bays(0,20.43,5,15,.31,3.57,.59,1.92,1)
    k.strips(0,36.41,15,3.58,.53)
    for x in (-17.12,17.12):f.bays(x,5.51,2,15,.38,3.57,.67,1.86,1)
    f.strips(0,26.03,14,3.58,.33,1.56,1.93)
    f.bays(0,26.03,7,1,50.83,3.21,.58,1.46,0)
    # Curved central band of glazing steps out over the podium.
    for j in range(14):
        u,v=(j/7-1),((j+1)/7-1)
        a,c=(u*11.66,-15.12+3.36*u*u),(v*11.66,-15.12+3.36*v*v)
        face=e.Side(b,(a[0]+c[0])/2,(a[1]+c[1])/2,math.degrees(atan2(c[1]-a[1],c[0]-a[0])))
        L=hypot(c[0]-a[0],c[1]-a[1])
        face.box(0,-.24,32.36,L+.11,.51,35.8,e.ash)
        for i in range(10):
            face.box(0,.03,16.24+3.58*i,L+.01,.11,1.69,glass2)
            face.box(0,.12,16.24+3.58*i,.051,.11,1.71,silver)
        b.face([(0,-7.01,50.28),(*a,50.28),(*c,50.28)],e.ash)
    for x in (-12.72,12.72):
        b.box(x,-11.62,25.28,1.76,1.96,50.56,e.chalk)
        b.box(x,4.91,56.47,8.42,7.24,2.94,e.ash)
    e.utility(b,0,3.3,55.21,4)
    # Hall in front and long west wing with rounded corner.
    bar(b,0,-29.8,29.6,36.93,4,e.pearl,4.47,2,None,(1,3))
    b.box(0,-48.13,9.24,28.23,.71,18.46,e.ash)
    q=e.Side(b,0,-48.6)
    q.curtain(0,24.47,5.11,11.77,16,5,e.teal,.18,silver)
    q.entrance(10.91,5.13,7,4.28,0,5)
    q.box(0,2.09,5.14,13.41,5.16,.52,e.ash)
    bar(b,-37.21,-13.57,13.42,49.54,3,e.ash,3.8,1,None,(1,2,3))
    e.arc(b,-37.21,-38.26,6.71,.21,9.11,180,360,e.teal,21,silver,4)
    e.arc(b,-37.21,-38.26,6.78,9.31,2.79,180,360,e.pearl,21)
    b.box(-25.31,5.11,5.51,11.62,7.71,3.83,glass)
    b.box(-25.31,5.11,7.56,11.83,7.98,.33,e.ash)
    for x in (24,32):
        for y in range(-44,26,12):plant(b,x,y,9.7)
    for x in (-37,-26,-13,0,13,24):plant(b,x,45,9.45)
    return b.finish()

def build():
    if not hasattr(e,'ash'):e.palette()
    rng.seed(16111)
    return [west(),south(),southern_tower()]
