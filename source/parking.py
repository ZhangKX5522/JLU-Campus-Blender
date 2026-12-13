"""JLU parking. Faculty cars beside the NW plaza, separate from the ceremonial approach."""
from core import *
import json

def build():
    rng=random.Random(128945)
    choice=rng.choice
    uniform=rng.uniform
    b=Batch('鼎新楼 · 广场两侧停车位')
    paints=[]
    for label,c in [('云白','e2e3df'),('碳黑','171c25'),('岩灰','51565b'),
                    ('银灰','a7adb1'),('珍珠白','eceae3'),('海蓝','28435b'),
                    ('酒红','81342f'),('云杉','33514f'),('钛金','a99881')]:
        paint=mat('车漆 · '+label,c,.24,.32)
        shader=paint.node_tree.nodes.get('Principled BSDF')
        shader.inputs['Coat Weight'].default_value=.42
        shader.inputs['Coat Roughness'].default_value=.135
        paints.append(paint)
    rubber=mat('轮胎','191c20',.8)
    grille=mat('进气格栅','0c1014',.29,.26)
    window=mat('茶灰色玻璃','243340',.115,.62)
    windshield=mat('汽车夹层玻璃','304251',.145,.56)
    chrome=mat('铝合金轮圈','b5c1c3',.21,.72)
    lamp=mat('反光碗','e2ecf2',.14,.41)
    stop=mat('尾灯','a41413',.21,.27)
    license_blue=mat('车牌蓝','184b94',.37,.12)
    license_green=mat('车牌绿','62b899',.37,.12)
    # The front of every chassis is its local +X. A shared ring topology
    # supports notchback, crossover and compact hatch profiles.
    parked=0
    def vehicle(x,y,z,heading,far=False):
        nonlocal parked
        parked+=1
        b.at(x,y,z,heading+uniform(-.026,.026))
        paint=paints[choice([0,0,0,0,1,1,1,2,2,3,3,4,4,5,6,7,8])]
        kind=choice(('saloon','saloon','saloon','crossover','crossover','hatch'))
        suv=kind=='crossover'
        hatch=kind=='hatch'
        length={'saloon':4.64,'crossover':4.68,'hatch':4.15}[kind]+uniform(-.13,.11)
        w=(.926 if suv else .88 if hatch else .909)+uniform(-.016,.016)
        l=length*.5
        h=(1.675 if suv else 1.492 if hatch else 1.466)+uniform(-.037,.03)
        sill=.99 if suv else .921
        front=1.25 if suv else 1.19
        rear=-l+(.19 if suv or hatch else .43)
        ahead=front-(.602 if suv else .772)
        aft=rear+(.31 if suv or hatch else .646)
        def section(xf,xr,half,z,curve,hood=0,tail=0):
            # A 14-sided, double-chamfered perimeter.
            a=curve
            return [(xf,-half*.64,z+hood),(xf,half*.64,z+hood),
                (xf-.085,half*.89,z+hood),(xf-a,half*.982,z+hood*.72),
                (.02,half,z),(xr+a,half*.982,z+tail*.79),
                (xr+.075,half*.9,z+tail),(xr,half*.66,z+tail),
                (xr,-half*.66,z+tail),(xr+.075,-half*.9,z+tail),
                (xr+a,-half*.982,z+tail*.79),(.02,-half,z),
                (xf-a,-half*.982,z+hood*.72),(xf-.085,-half*.89,z+hood)]
        def loft(low,high,m,second=None):
            for i in range(14):
                k=(i+1)%14
                b.face((low[i],low[k],high[k],high[i]),second if second and i in (0,1,6,7,8,13) else m)
        base=section(l-.147,-l+.138,w*.91,.208,.34)
        skirt=section(l-.05,-l+.06,w*.974,.329,.329)
        belly=section(l,-l,w,.589,.31)
        shoulder=section(l-.062,-l+.058,w*.975,sill-.088,.35,-.085,.007)
        belt=section(l-.296,-l+.219,w*.928,sill,.27,-.05,.008)
        b.face(base[::-1],grille)
        loft(base,skirt,grille)
        loft(skirt,belly,paint)
        loft(belly,shoulder,paint)
        loft(shoulder,belt,paint)
        # Trunk, bonnet, belt line, glazing and curved crown
        b.face(belt,paint)
        foot=section(front+.07,rear-.04,w*.916,sill-.038,.21)
        foot2=section(front+.032,rear-.014,w*.91,sill+.014,.194)
        top=section(ahead,aft,w*.749,h-.097,.155)
        brow=section(ahead-.041,aft+.052,w*.743,h-.043,.151)
        cap=section(ahead-.192,aft+.182,w*.644,h,.153)
        loft(foot,foot2,chrome)
        loft(foot2,top,window,windshield)
        loft(top,brow,paint)
        loft(brow,cap,paint)
        b.face(cap,paint)
        if far:
            for s in (-1,1):
                for axle in (-l*.612,l*.62):
                    b.tube((axle,s*(w-.13),.331),(axle,s*(w+.016),.331),.33,rubber,8)
                b.box(l-.064,s*w*.64,.666,.118,.43,.11,lamp,-s*.23)
                b.box(-l+.065,s*w*.66,.737,.117,.455,.126,stop,s*.217)
            return
        # Side pillars, seam strips, mirror caps, wheel arches and actual wheels.
        for s in (-1,1):
            for k in ((3,4,5) if s>0 else (12,11,10)):
                x0,y0,z0=foot2[k]
                x1,y1,z1=top[k]
                outset=s*.012
                material=grille if k in (4,11) else paint
                b.tube((x0,y0+outset,z0),(x1,y1+outset,z1),.045 if k in (4,11) else .038,material,5,.048)
            b.box(.818,s*(w+.013),sill+.081,.219,.192,.092,paint)
            b.box(.705,s*(w+.018),sill+.082,.011,.162,.072,chrome)
            for door in (-.914,.182):
                b.box(door,s*(w-.012),sill-.15,.168,.03,.036,chrome)
            for axle in (-l*.612,l*.62):
                radius=.352 if suv else .322
                for j in range(10):
                    a=pi*j/10
                    arch=[]
                    for r,u in ((.987,a),(1.109,a),(1.109,a+pi/10),(.987,a+pi/10)):
                        arch.append((axle+r*radius*cos(u),s*(w+.019),radius+r*radius*sin(u)))
                    b.face(arch if s<0 else arch[::-1],rubber if suv else paint)
                b.tube((axle,s*(w-.13),radius),(axle,s*(w+.016),radius),radius,rubber,16)
                b.tube((axle,s*(w+.016),radius),(axle,s*(w+.028),radius),radius*.69,chrome,12)
                b.tube((axle,s*(w+.029),radius),(axle,s*(w+.033),radius),radius*.48,steel,12)
                for j in range(3):
                    u=cos(j*pi/3)*radius*.54
                    zz=sin(j*pi/3)*radius*.54
                    b.tube((axle-u,s*(w+.04),radius-zz),(axle+u,s*(w+.04),radius+zz),.016,chrome,4)
            # White headlamp and red tail lamp assemblies wrap around corners.
            b.box(l-.063,s*w*.691,.699,.092,.441,.114,lamp,-s*.245)
            b.box(l-.022,s*w*.617,.717,.046,.39,.042,chrome,-s*.192)
            b.box(-l+.065,s*w*.672,.746,.111,.491,.127,stop,s*.217)
            b.box(-l+.223,s*w*.914,.752,.282,.052,.109,stop,s*.203)
            b.box(l-.185,s*w*.711,.418,.057,.216,.067,grille,-s*.23)
        # Roof seams, tail garnish and a faint bright lower sill
        b.box(-l+.026,0,.678,.053,.925,.021,chrome)
        b.box(-l+.016,0,.725,.046,.094,.059,chrome)
        for s in (-1,1):
            b.box(0,s*(w*.991),.362,1.912,.021,.044,steel)
            b.tube((front-.11,s*w*.877,sill+.036),(rear+.21,s*w*.873,sill+.035),.014,chrome,4)
        b.box(l-.018,0,.622,.062,.821,.19,grille)
        for j in range(3):
            b.box(l+.021,0,.589+.044*j,.012,.768,.014,chrome)
        b.box(l-.028,0,.424,.054,1.06,.106,grille)
        b.box(-l+.029,0,.528,.079,.801,.157,grille)
        plate=license_green if rng.random()<.26 else license_blue
        b.box(l+.027,0,.496,.022,.433,.132,plate)
        b.box(-l-.025,0,.537,.036,.433,.132,plate)
        if suv:
            for s in (-1,1):
                b.tube((aft+.12,s*w*.624,h+.011),(ahead-.16,s*w*.624,h+.011),.027,chrome,5)
        if rng.random()<.44:
            b.flat(.5*(ahead+aft),0,h+.009,ahead-aft-.43,w*1.14,window)
    # 3 rows per side, with through lanes between inner & outer groups.
    # No cars or lines cross the inner 77-metre-wide ceremonial zone.
    line_height=.123
    for sign in (-1,1):
        b.at()
        b.box(sign*51.6,132.4,.053,28.7,46.7,.124,asphalt)
        for x in (38.8,44,49.2,59.3,64.5):
            b.flat(sign*x,134,line_height,.095,36.09,line)
        for j in range(11):
            y=116+3.6*j
            b.flat(sign*44,y,line_height+.003,10.42,.095,line)
            b.flat(sign*61.9,y,line_height+.003,5.23,.095,line)
        for j in range(2):
            x=54.37*sign
            y=121+j*25
            b.flat(x,y,line_height,.19,2.27,line)
            b.face([(x-.6,y+sign*1.08,line_height),(x+.6,y+sign*1.08,line_height),
                    (x,y+sign*2.16,line_height)],line)
        for col,(x,density,orientation) in enumerate(((41.4,.43,-1),(46.6,.62,1),(61.9,.53,-1))):
            for j in range(10):
                y=117.8+j*3.6
                if rng.random()>density:continue
                direction=sign*orientation*(-1 if rng.random()<.26 else 1)
                vehicle(sign*x+uniform(-.08,.08),y+uniform(-.22,.22),.116,0 if direction==1 else pi)
    # The NW overflow lot is on the west side of Dingxin Road. Leave its
    # southern end unmarked as the verge at y=113..139 is planted.
    with open(assets+'layout.json',encoding='utf-8') as fp:
        x0,y0,w0,d0,a0=json.load(fp)['rects']['西北停车场']
    angle=D(a0)
    def nw_origin():
        b.at(x0,y0,0,angle)
    nw_origin()
    b.box(0,-13,-.011,w0,65,.12,asphalt)
    b.flat(-41,8,.055,19.2,6.1,asphalt)
    for col in (-23.2,-5.3,12.6,28.9):
        nw_origin()
        double=col<28
        for j in range(19):
            b.flat(col,-39.6+2.73*j,.063,10.2 if double else 5.1,.087,line)
        for offset in ((-5.1,0,5.1) if double else (-2.55,2.55)):
            b.flat(col+offset,-15.03,.064,.089,49.14,line)
        for j in range(18):
            for offset in ((-2.55,2.55) if double else (0,)):
                if rng.random()>.196:continue
                nw_origin()
                x,y,z=b.tr(col+offset,-38.235+2.73*j+uniform(-.1,.1),.051)
                vehicle(x,y,z,angle+choice((0,pi)),True)
    result=b.finish()
    result['parking_capacity']=186
    result['parked']=parked
    return result
