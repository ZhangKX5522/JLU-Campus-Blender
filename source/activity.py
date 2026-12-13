"""Students around the northwest gate and track. Model units are metres.
The figures are animated with a contact phase, a swing phase and two-link
leg IK. Shape samples are baked into their meshes, avoiding live callbacks.
"""
from core import *

def build():
    rng=random.Random(952)
    fps=24.0
    objects=[]
    def fabric(hexcode):
        return mat('夏装 · '+hexcode,hexcode,.8)
    tops=list(map(fabric,('f4f0e7','f3ede2','203349','284565','687f83','b7d4d9','9c4136','e29c48','567258','d8a398')))
    trousers=list(map(fabric,('23303c','253d57','222227','3a4d69','ab997b','536c83')))
    skin=list(map(fabric,('d39871','dbac8a','bf8460','dfb198')))
    hair=list(map(fabric,('281f1b','19191b','352c23')))
    tire=fabric('1c2024')
    hot=[fabric('bf2720'),fabric('284a8a'),fabric('db631f'),fabric('ebd646')]
    seatwood=fabric('9b633e')
    def set_linear(data):
        ac=data.animation_data.action
        for layer in ac.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for pt in fc.keyframe_points:pt.interpolation='LINEAR'
    def seq(motion):
        out=motion.finish()
        objects.append(out)
        return out

    def actor(x,y,z,heading,t0,t1,action='walk',ss=1.0,speed=None,period=None,phase=None,jersey=None):
        cycle=action=='cycle';run=action=='run';sit=action=='study'
        static=action in ('pose','study','shoot')
        if not speed:speed=(3.35 if cycle else 3.16 if run else 1.28)*ss
        if not period:period=rng.uniform(.78,.94) if cycle else rng.uniform(.67,.78) if run else rng.uniform(.91,1.09)
        if phase is None:phase=rng.random()
        duration=0 if static else t1-t0
        top=rng.choice(hot+tops[:2]) if run else rng.choice(tops)
        if jersey:top=jersey
        pant=rng.choice(trousers[:4] if run else trousers)
        sk=rng.choice(skin);hm=rng.choice(hair)
        bag=rng.choice([trousers[0],trousers[2],trousers[3],tops[7],tops[8]]) if not run and not sit and not jersey and rng.random()<.79 else None
        if abs(y+1.55)<.0001:bag=trousers[1]
        short=run or bool(jersey) or not sit and rng.random()<.36
        pony=rng.random()<.4
        bike=rng.choice([tops[0],hot[0],hot[1],hot[3],steel])
        shoe=rng.choice([tops[0],tops[1],trousers[0],trousers[1]])
        text={'walk':'步行','pose':'交谈','study':'阅读','cycle':'骑行','run':'田径','shoot':'投篮'}[action]
        label='校园人物 · '+text
        def pose(progress):
            b=Batch(label)
            p=(progress+phase)%1.
            ca=cos(2*pi*p);sa=sin(2*pi*p)
            if static:ca=.07;sa=0
            hz=1.00 if cycle else .545 if sit else .971 if static else .842+.10*sa*sa if run else .884+.047*sa*sa
            hy=-.214 if cycle else 0.
            slope=.31 if cycle else .119 if run else .076 if sit else .019
            sy=hy+slope
            sz=hz+(.399 if cycle else .487 if run else .495)
            # Multiple elliptical rings describe the waist and shoulder line.
            def contour(P,m,n=7):
                v=[(rx*cos(2*pi*j/n),cy+ry*sin(2*pi*j/n),zz) for zz,cy,rx,ry in P for j in range(n)]
                faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(P)-1) for j in range(n)]
                faces.extend([tuple(range(n-1,-1,-1)),tuple(range(len(v)-n,len(v)))])
                b.geom(v,faces,m)
            contour([(hz-.06,hy,.168,.113),(hz+.04,hy,.175,.117),(hz+.12,hy+slope*.13,.152,.106)],pant)
            contour([(hz+.038,hy+.01,.183,.128),(hz+.228,hy+slope*.42,.174,.122),(sz-.096,sy-.012,.214,.135),(sz,sy,.187,.115),(sz+.04,sy,.083,.072)],top,8)
            b.tube((0,sy,sz),(0,sy+.024,sz+.145),.069,sk,6)
            head=sy+(.104 if cycle or sit else .058 if run else .037)
            contour([(sz+.083,head+.035,.058,.069),(sz+.169,head,.092,.108),(sz+.262,head-.008,.094,.099)],sk)
            contour([(sz+.169,head-.055,.102,.07),(sz+.256,head-.009,.103,.125),(sz+.307,head-.017,.074,.086),(sz+.322,head-.017,.023,.024)],hm)
            for side in (-1,1):
                b.tube((.023*side,head+.111,sz+.196),(.046*side,head+.093,sz+.196),.006,hm,4)
                b.tube((.083*side,head-.003,sz+.152),(.092*side,head-.003,sz+.19),.018,sk,4)
            b.tube((.0,head+.091,sz+.179),(.0,head+.123,sz+.157),.015,sk,4,.012)
            if pony:
                b.tube((0,head-.093,sz+.24),(0,head-.192,sz+.06),.063,hm,6,.037)
            if bag:
                by=hy+slope*.44-.165
                contour([(hz+.073,by-.03,.106,.056),(hz+.13,by-.01,.17,.094),(sz-.118,by+.023,.155,.088),(sz-.033,by+.05,.129,.07)],bag)
                b.box(0,by-.081,hz+.19,.206,.05,.145,bag)
                b.box(0,by-.11,hz+.229,.167,.016,.014,silver)
                for s in (-1,1):
                    b.tube((s*.12,sy-.13,sz-.014),(s*.116,sy+.02,sz+.033),.027,bag,5)
                    b.tube((s*.116,sy+.02,sz+.033),(s*.13,sy+.086,sz-.119),.026,bag,5,.016)
            for s in (-1,1):
                u=(p+(.5 if s<0 else 0))%1.
                if cycle:
                    ankle_y=.155*s*ca-.045;ankle_z=.457+.155*s*sa
                elif sit:
                    ankle_y=.45;ankle_z=.089
                elif static:
                    ankle_y=s*.042;ankle_z=.089
                else:
                    contact=.326 if run else .53
                    stride=period*speed/ss*contact
                    a=min(1,u/contact);q=max(0,(u-contact)/(1-contact))
                    ankle_y=(.5-a)*stride+stride*(q*q*(3-2*q))
                    ankle_z=.089+sin(pi*q)**2*(.332 if run else .146)
                hx=.102*s;fx=s*(.126 if static else .105)
                D=hypot(hz-ankle_z,ankle_y-hy)
                bend=sqrt(max(.0009,.446**2-(D/2)**2))
                ky=(ankle_y+hy)/2+(hz-ankle_z)*bend/D
                kz=(ankle_z+hz)/2+(ankle_y-hy)*bend/D
                hip=(hx,hy,hz);knee=(fx,ky,kz);ankle=(fx,ankle_y,ankle_z)
                if short:
                    b.tube(hip,knee,.075,sk,6,.052)
                    b.tube(hip,Vector(hip).lerp(Vector(knee),.55 if run else .73),.103,pant,6,.091)
                else:b.tube(hip,knee,.101,pant,6,.074)
                mid=Vector(knee).lerp(Vector(ankle),.35)
                cloth=sk if short else pant
                rr=.055 if short else .073
                b.ball(*knee,rr,rr,rr,cloth,5,3)
                b.tube(knee,mid,.057 if short else .073,cloth,6,.061 if short else .076)
                b.tube(mid,ankle,.061 if short else .076,cloth,6,.036 if short else .055)
                b.box(fx,ankle_y+.057,ankle_z-.064,.105,.259,.048,tops[0])
                b.tube((fx,ankle_y-.052,ankle_z-.024),(fx,ankle_y+.18,ankle_z-.04),.063,shoe,6,.044)
                # Feet remain on the pedal during the whole crank turn.
                if cycle:
                    foot=(fx,ankle_y+.045,ankle_z-.089)
                    b.tube((fx,0,.368),foot,.018,steel,5)
                    b.box(fx,foot[1],foot[2]-.009,.106,.10,.019,tire)
                shoulder=(s*.182,sy,sz-.052)
                if cycle:
                    elbow=(s*.243,sy+.119,sz-.22);hand=(s*.236,.425,1.043)
                elif action=='shoot':
                    elbow=(s*.201,.166,sz-.162);hand=(s*.122,.182,1.47)
                elif sit:
                    elbow=(s*.22,sy+.052,sz-.266);hand=(s*.134,.36,.827)
                elif run:
                    elbow=(s*.234,sy-.119-s*ca*.165,sz-.26)
                    hand=(s*.175,elbow[1]+.218,sz-.17-s*ca*.12)
                else:
                    elbow=(s*.218,sy-.024-s*ca*.109,sz-.30)
                    hand=(s*.216,sy+.082-s*ca*.24,sz-.54+.068*ca**2)
                b.tube(shoulder,elbow,.068,sk,6,.049)
                b.tube(shoulder,Vector(shoulder).lerp(Vector(elbow),.66),.087,top,6,.078)
                b.ball(*elbow,.056,.056,.056,sk,5,3)
                b.tube(elbow,hand,.049,sk,6,.032)
                b.tube(hand,Vector(hand)+Vector((0,.044,-.038)),.041,sk,5,.039)
            if sit:
                for s in (-1,1):
                    b.face([(0,.275,.759),(s*.162,.275,.786),(s*.162,.462,.887),(0,.462,.863)],tops[0])
            if cycle:
                for wy in (-.54,.54):
                    rim=[];faces=[];N=20
                    for i in range(N):
                        a=2*pi*i/N
                        for xx,r in ((-.018,.329),(0,.351),(.018,.329),(0,.302)):
                            rim.append((xx,wy+sin(a)*r,.351+r*cos(a)))
                        for j in range(4):
                            k=(i+1)%N
                            faces.append((i*4+j,i*4+(j+1)%4,k*4+(j+1)%4,k*4+j))
                    b.geom(rim,faces,tire)
                    for i in range(5):
                        a=pi*i/5
                        b.tube((0,wy+.32*sin(a),.351+.32*cos(a)),(0,wy-.32*sin(a),.351-.32*cos(a)),.004,silver,3)
                axle=(0,0,.368);steer=(0,.388,.849);saddle=(0,-.209,.843)
                for a,c in [((0,-.54,.351),axle),((0,-.54,.351),saddle),(axle,saddle),(axle,steer),(saddle,steer),((0,.54,.351),steer),(steer,(0,.425,1.043))]:
                    b.tube(a,c,.027,bike,5)
                b.tube((0,-.21,.84),(0,-.225,.93),.026,silver,5)
                b.box(0,-.21,.928,.185,.232,.056,tire)
                b.tube((-.27,.425,1.043),(.27,.425,1.043),.021,steel,5)
            return b
        initial=pose(0)
        ob=seq(initial);ob.location=(x,y,z);ob.rotation_euler.z=heading;ob.scale=(ss,ss,ss)
        for poly in ob.data.polygons:
            if len(poly.vertices)==4:poly.use_smooth=True
        if static:return
        ob.keyframe_insert('location',frame=1+t0*fps)
        ob.location=(x-sin(heading)*duration*speed,y+cos(heading)*duration*speed,z)
        ob.keyframe_insert('location',frame=1+t1*fps)
        set_linear(ob)
        ob.shape_key_add(name='Basis')
        keys=ob.data.shape_keys
        keys.use_relative=False
        n=10
        for k in range(1,n+1):
            sh=ob.shape_key_add(name='步态 %02d'%k)
            coords=pose(k/n).v
            sh.data.foreach_set('co',np.asarray(coords,dtype='f').reshape(-1))
            sh.interpolation='KEY_LINEAR'
        t=0.
        while t<duration-.0005:
            keys.eval_time=0
            keys.keyframe_insert('eval_time',frame=1+(t0+t)*fps)
            used=min(period,duration-t)
            keys.eval_time=100*used/period
            keys.keyframe_insert('eval_time',frame=1+(t0+t+used)*fps-.026)
            t+=period
        set_linear(keys)
        return ob

    # Northwest entrance. Avoid the guard booths, barriers and inscription stone.
    for x,y,a,ss in [(-3.28,-.9,.05,1.04),(-2.37,-1.55,.036,.969),(3.8,13,pi-.04,1.012),(2.66,14.33,pi-.027,.946)]:
        actor(x,y,.044,a,-.8,6.6,'walk',ss,1.22)
    actor(-2.19,3.35,.045,.045,-.2,5.2,'cycle',1.026,3.18)
    actor(1.34,18.3,.045,pi-.009,-.3,4.85,'cycle',.975,3.26)
    for s in (-1,1):
        for j in range(3):
            yy=16+j*30
            a=0 if (j+s+2)%3 else pi
            for k in range(2):
                actor(s*(25.59+.87*k),yy+(13 if a else 0)+rng.uniform(-.6,.6),.087,a,0,11,'walk',rng.uniform(.934,1.07),1.13)
        actor(s*16.14,15 if s<0 else 74,.04,0 if s<0 else pi,0,12,'cycle',.988,3.95)
        actor(s*19.51,58 if s<0 else 25,.04,pi if s<0 else 0,0,12,'cycle',1.014,3.82)
    # Students stopping to talk or read by the avenue.
    furniture=Batch('长椅 · 木条与铸钢')
    for s in (-1,1):
        for yy in (37,78):
            furniture.at(27.53*s,yy,.084,pi*.5*s)
            for k in range(5):
                furniture.box(0,-.227+.102*k,.396,2.49,.091,.048,seatwood)
            for k in range(3):furniture.box(0,-.283,.613+.104*k,2.49,.057,.081,seatwood)
            for xx in (-.93,.93):
                furniture.box(xx,-.259,.467,.074,.065,.925,steel)
                furniture.box(xx,.115,.194,.076,.072,.38,steel)
                furniture.box(xx,-.04,.347,.076,.50,.062,steel)
            actor(27.53*s,yy-.317,.085,pi*.5*s,0,0,'study',1.)
    seq(furniture)
    for x,y,a in [(-11,25,-.7),(-10.08,25.65,2.2),(11.64,26,2.14),(12.75,25.5,-1.32)]:
        actor(x,y,.153,a,0,0,'pose',rng.uniform(.956,1.04))
    for s in (-1,1):
        for x,y,a in [(16,115,.11),(25,124,-.18),(34,141,.17),(8.14,152,-.17),(16,153,.08),(5.5,156,.04),(26,162,.05),(48,164,-.05)]:
            a*=s
            ss=rng.uniform(.964,1.071)
            actor(x*s,y,.067,a,1,14,'walk',ss,1.14)
            if x in (16,25,8.14,48):
                actor((x+1.054)*s,y+.44,.067,a,1,14,'walk',.969,1.14)
        for x,y in [(18.87,171.18),(28.3,138.35)]:
            actor(x*s,y,.067,.47*s,0,0,'pose',.977)
            actor(x*s-.55*s,y+1.21,.067,pi+.46*s,0,0,'pose',1.018)
        actor(s*22.75,114,.067,0,2,14,'cycle',1.035,3.74)
    # Staggered runners on the straights of the 400 metre track.
    angle=D(-10.4)
    for s in (-1,1):
        for i in range(7):
            u=s*(37.1+1.22*i);v=s*rng.uniform(-39,-18)
            x=-325.4+u*cos(angle)-v*sin(angle);y=717.+u*sin(angle)+v*cos(angle)
            actor(x,y,.126,angle+(pi if s<0 else 0),13,30,'run',rng.uniform(.93,1.06),rng.uniform(2.73,3.35))
    # Football training. The two colours mark the teams, and a ground
    # pass crosses the midfield line as the camera turns over the stadium.
    def field(u,v):
        return (-325.4+cos(angle)*u-sin(angle)*v,717.+sin(angle)*u+cos(angle)*v)
    for d in (-1,1):
        jersey=hot[0] if d>0 else tops[0]
        for k,(u,v) in enumerate([(-26,-35),(-13,-32),(10,-29),(24,-33),(-17,-14),(18,-8),(-6,-6),(6,4),(-1,-49)]):
            a=angle+(pi if d<0 else 0)+rng.uniform(-.24,.24)
            xy=field(u*d,v*d)
            start=18.5+.35*(k%3)
            actor(*xy,.197,a,start,24.65,'run' if k<6 else 'pose',rng.uniform(.97,1.065),2.04,jersey=jersey if k<8 else hot[3])
    ball=Batch('足球 · 横传')
    ball.ball(0,0,0,.114,.114,.114,line,9,6)
    ball=seq(ball)
    for t,u,v in [(18,-7.,-5.9),(20,-6.,-5.7),(22.85,12.5,.69),(24.4,16.1,3.6)]:
        ball.location=(*field(u,v),.31);ball.keyframe_insert('location',frame=t*fps+1)
    # Small groups on selected basketball courts. Two players practise
    # moving along the baseline and the others take positions near the hoop.
    for col,row in ((0,1),(2,2),(3,1),(4,0),(5,2),(7,0)):
        cx,cy=-177.25+17.5*col,697+33*row
        way=1 if col%2 else -1
        for j,(a,u,v) in enumerate(((.14,-1.78,3.48),(-1.42,-3.42,9.6),(1.45,3.56,7.75),(.12,.8,10.44))):
            actor(cx+u,cy+way*v,.127,a if way>0 else pi-a,26.25,29.05,'run' if j in (1,2) else 'shoot' if j==0 else 'pose',1.0 if j==0 else rng.uniform(.989,1.071),1.95,jersey=hot[1] if j%2 else tops[0])
        hoop=Batch('篮球 · 空心入网')
        hoop.ball(0,0,0,.123,.123,.123,hot[2],9,5)
        ob=seq(hoop)
        delay=.29*(row+col)+rng.uniform(-.48,.48)
        for j in range(52):
            t=4.1*j/51
            u=min(1.,t/1.17)
            h=1.53+7.0*t-4.905*t*t
            if t>=1.606:
                q=t-1.606
                for v in (5.1,3.1,1.85,1.08,.56):
                    if q<=2*v/9.81:
                        h=.123+q*(v-4.905*q)
                        break
                    q-=2*v/9.81
            ob.location=(cx-1.78*(1-u),cy+way*(3.64+u*8.90),.125+max(.123,h))
            ob.keyframe_insert('location',frame=1+(25.6+delay+t)*fps)
        set_linear(ob)
    def entrance_coords(u,v):
        return 116.35+.816*u+.578*v,823.55-.578*u+.816*v
    for u,v,ang,start,stop,style in [(-9,-5,-1.97,32,39,'walk'),(-8,-5.95,-1.97,32,39,'walk'),(10,-5,1.06,31,39,'walk'),(21,-23,.92,29,38.5,'cycle'),(-21,-25,-2.12,30,39,'cycle'),(-14,-19,-.77,32,39,'walk'),(3,-7,-.48,33,38.5,'walk'),(3.8,-7,-.48,33,38.5,'walk')]:
        actor(*entrance_coords(u,v),.166,ang, start,stop,style,rng.uniform(.96,1.03))
    from east import world,A
    for j in range(14):
        s=1 if j%2 else -1
        u,v=world(rng.uniform(60,125) if s==1 else rng.uniform(89,156),s*(4.1+(j%3)),.102)[:2]
        actor(u,v,.107,A-s*pi/2,105,138,'walk',rng.uniform(.94,1.06),1.12)
    for i in range(7):
        a=.61+i*.822
        for k in [0,1]:
            u,v=world((22+k)*cos(a),(22+k)*sin(a))[:2]
            actor(u,v,.251,A+a+pi/2+k*pi,0,0,'pose',rng.uniform(.92,1.06))
    for i in range(6):
        s=1 if i%2==0 else -1
        a=.778+i*.109
        u,v=world(-41+s*i*3,s*17)[:2]
        actor(u,v,.24,A-pi/2,93,123,'walk',rng.uniform(.94,1.02),1.09)
    print('Campus figures' ,len(objects),'tris',sum(sum(len(p.vertices)-2 for p in ob.data.polygons) for ob in objects),flush=True)
    return objects
