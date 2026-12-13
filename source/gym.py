"""JLU west bank field house and Nanyuan residential precinct, in metres.
Ground-plan calibration is in gym-reference.md. All detail is physical or procedural.
"""
from core import *
import glob
M={}
def _matlib():
    if M:return
    def make(n, c, r=.65, me=0, edge=None, freq=.4, bump=0):
        M[n]=mat(n,c,r,me,edge,freq,bump)
    make('木纹铝板','8d553c',.42,.09,'b58257',1.26,.009)
    make('木纹肋板','aa6b44',.44,.14,'d09a6c',1.32,.006)
    make('阴缝','452c22',.64)
    make('浅铜吊顶','bd8e65',.54,.09,'dcb085',1.62,.008)
    make('水泥面','837c72',.82,0,'beb8a9',.8,.017)
    make('棕花岗岩','916253',.74,0,'b89277',3.1,.012)
    make('石刻基岩','4f5355',.9,0,'c9c8bb',5.9,.079)
    make('赭红刻漆','812c20',.51,.06)
    for n,c in enumerate(['243a4f','2b4654','405864','172733','3a5164']):
        make('体育馆幕墙%d'%n,c,.145,.56)
    make('窗框','29313a',.29,.41)
    make('合金压顶','9ba6aa',.38,.57)
    make('蓝灰彩钢','4e6a84',.41,.26,'829aaf',.48,.009)
    make('安全玻璃栏板','658184',.21,.46)
    make('宿舍白釉砖','b7b7a8',.73,0,'e7e5d7',2,.017)
    make('宿舍细灰缝','95948c')
    make('宿舍瓦红','673227',.77,.0,'924137',4.1,.02)
    make('米色砂岩','cab994',.78,.0,'e7debe',2.12,.012)
    make('防水屋面','8d9092',.7,.06,'bab9af',1.01,.01)
    make('琥珀门灯','fedb94',.25)
    p=M['琥珀门灯'].node_tree.nodes.get('Principled BSDF')
    p.inputs['Emission Color'].default_value=(1,.56,.21,1)
    p.inputs['Emission Strength'].default_value=2.9
    for name in ['木纹铝板','木纹肋板','浅铜吊顶']:
        nt=M[name].node_tree
        tex=next(q for q in nt.nodes if q.bl_idname=='ShaderNodeTexNoise')
        xyz=node(nt,'ShaderNodeVectorMath',-900,-220);xyz.operation='MULTIPLY'
        xyz.inputs[1].default_value=(.59,.50,18.0)
        nt.links.new(tex.inputs['Vector'].links[0].from_socket,xyz.inputs[0]);nt.links.new(xyz.outputs[0],tex.inputs['Vector'])
    for n,w,h,seam,brick1,brick2,mortar,offset in (
            ('宿舍瓦红',.418,.162,.009,'69332d','9f5946','985f51',.5),
            ('宿舍白釉砖',.26,.132,.003,'d1d3c8','dedfd4','989b92',0.0),
            ('米色砂岩',.873,.652,.008,'c6b599','dbcdaf','91806d',0.0)):
        # Orient the bond along each actual wall, regardless of wing azimuth.
        nt=M[n].node_tree
        geo=next(q for q in nt.nodes if q.bl_idname=='ShaderNodeNewGeometry')
        axis=node(nt,'ShaderNodeVectorMath',-871,-547);axis.operation='CROSS_PRODUCT'
        axis.inputs[1].default_value=(0,0,1)
        nt.links.new(geo.outputs['True Normal'],axis.inputs[0])
        dot=node(nt,'ShaderNodeVectorMath',-663,-553);dot.operation='DOT_PRODUCT'
        nt.links.new(axis.outputs[0],dot.inputs[0]);nt.links.new(geo.outputs[0],dot.inputs[1])
        sep=node(nt,'ShaderNodeSeparateXYZ',-675,-724)
        nt.links.new(geo.outputs[0],sep.inputs[0])
        xy=node(nt,'ShaderNodeCombineXYZ',-466,-547)
        nt.links.new(dot.outputs['Value'],xy.inputs['X']);nt.links.new(sep.outputs[2],xy.inputs['Y'])
        courses=node(nt,'ShaderNodeTexBrick',-259,-570)
        courses.offset=offset;courses.offset_frequency=2
        for k,v in [('Color1',color(brick1)),('Color2',color(brick2)),('Mortar',color(mortar)),
                    ('Scale',1.),('Mortar Size',seam),('Mortar Smooth',.432),('Brick Width',w),('Row Height',h)]:
            courses.inputs[k].default_value=v
        nt.links.new(xy.outputs[0],courses.inputs[0])
        bs=nt.nodes.get('Principled BSDF');bs.location.x=506
        mix=node(nt,'ShaderNodeMixRGB',73,-139)
        mix.inputs[0].default_value=.61
        nt.links.new(bs.inputs[0].links[0].from_socket,mix.inputs[1])
        nt.links.new(courses.outputs['Color'],mix.inputs[2]);nt.links.new(mix.outputs[0],bs.inputs[0])
        relief=node(nt,'ShaderNodeBump',78,-447);relief.invert=True
        relief.inputs['Strength'].default_value=.35;relief.inputs['Distance'].default_value=seam*.61
        nt.links.new(bs.inputs['Normal'].links[0].from_socket,relief.inputs['Normal'])
        nt.links.new(courses.outputs['Fac'],relief.inputs['Height']);nt.links.new(relief.outputs[0],bs.inputs['Normal'])
    return M

def _lettering(b,text,xyz,w,h,material):
    # Convert text to triangles while modelling. The packed scene needs no font.
    choices=(glob.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/Kaiti.ttc')+
             ['/System/Library/Fonts/Supplemental/Songti.ttc','C:/Windows/Fonts/simkai.ttf','C:/Windows/Fonts/simsun.ttc','C:/Windows/Fonts/msyh.ttc'])
    fp=next((p for p in choices if os.path.isfile(p)),None)
    if not fp:return
    font=bpy.data.fonts.load(fp,check_existing=True)
    shape=bpy.data.curves.new('館名書法','FONT')
    shape.font=font;shape.body=text;shape.extrude=.007;shape.resolution_u=4;shape.space_character=1.07
    o=bpy.data.objects.new('館名書法',shape);bpy.context.collection.objects.link(o)
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh()
    x,y,z=xyz;lo=min(v.co.x for v in me.vertices);hi=max(v.co.x for v in me.vertices)
    z0=min(v.co.y for v in me.vertices);z1=max(v.co.y for v in me.vertices)
    verts=[(x-w*((v.co.x-lo)/(hi-lo)-.5),y+v.co.z,z+h*((v.co.y-z0)/(z1-z0)-.5)) for v in me.vertices]
    b.geom(verts,[tuple(p.vertices) for p in me.polygons],material)
    ev.to_mesh_clear();bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(shape)
    if not font.users:bpy.data.fonts.remove(font)

def song():
    """Song Zhiping Gymnasium, long east colonnade along Qinghu, south monument."""
    _matlib()
    x0,y0,ang=205.5,659.2,D(7.4)
    def batch(name):return Batch('宋治平体育馆 · '+name).at(x0,y0,0,ang)
    obs=[]
    def finish(b):
        ob=b.finish();ob['reference']='https://jjb.jlu.edu.cn/info/1011/1320.htm';obs.append(ob)
    rng=random.Random(442836)
    wood,light,edge,shade,concrete,terr,granite,verm,frame,metal,deck,rail,led=[M[s] for s in ('木纹铝板','木纹肋板','阴缝','浅铜吊顶','水泥面','棕花岗岩','石刻基岩','赭红刻漆','窗框','合金压顶','蓝灰彩钢','安全玻璃栏板','琥珀门灯')]
    gl=[M['体育馆幕墙%d'%i] for i in range(5)]
    b=batch('临湖广场与出入口')
    b.flat(-2.8,1.4,.083,85.4,185,terr)
    b.flat(-18.1,96,.084,54,11,terr)
    for i in range(26):
        y=-80+6.4*i
        b.flat(-36.95,y,.099,15.65,.48,paving)
    for i in range(11):
        b.flat(-37.9+5.6*i,94,.105,.43,14,paving)
    b.box(0,0,3.71,55.0,151.5,7.42,gl[3])
    # Recessed entrance base; full-height bronze blades screen glazed lobby.
    for side in [-1,1]:
        for i in range(45):
            x=-26.4+i*1.2
            b.box(x,side*75.79,3.73,1.14,.085,7.1,gl[rng.choice([0,1,2])])
            b.box(x-.589,side*76.08,3.79,.242,.69,7.37,light)
        for i in [-2,-1,0,1,2]:
            x=1.28*i+1.6
            b.box(x,side*76.48,1.81,1.265,.169,3.49,frame)
            b.box(x,side*76.59,1.81,1.13,.069,3.24,gl[1])
            b.box(x+.37,side*76.66,1.57,.042,.059,.97,metal)
        b.box(1.53,side*76.58,3.67,7.2,1.29,.18,shade)
        b.box(1.53,side*77.22,3.66,7.04,.047,.036,led)
        for i in range(25):
            y=-72+i*6
            b.box(side*27.77,y,3.75,.63,.69,7.5,wood)
            for k in range(1,4):b.box(side*27.54,y+k*1.5,3.83,.16,.084,7.4,metal)
        b.box(side*27.6,0,3.81,.17,151.4,.115,metal)
        b.box(side*27.63,0,.27,.19,151.4,.42,concrete)
        for y in [-71,-48,-24,0,24,48,71]:
            for j in range(4):
                b.box(side*27.72,y+(j-1.5)*1.11,1.61,.16,1.03,3.01,gl[2])
                b.box(side*27.87,y+(j-1.5)*1.11+.346,1.46,.092,.046,1.06,metal)
        for y in [-65,-43,-21,1,23,45,67]:
            b.box(side*31.42,y,7.36,.17,4.2,.072,led)
    # Diagonal landscape stairs on the long east facade.
    for i in range(14):
        y=-76+i*5.64
        width=4.74
        z=1.22 if i<4 else min(2.52,1.17+(i-3)*.176)
        b.geom([(-31.3,y-width/2,.096),(-31.3,y+width/2,.096),(-42.5,y+width/2,.096),(-42.5,y-width/2,.096),(-31.3,y-width/2,z),(-31.3,y+width/2,z)],[(0,1,5,4),(3,4,5,2),(0,4,3),(2,5,1)],terr)
        b.box(-36.8,y+2.74,.114,11,.72,.06,grass2)
    for i in range(13):
        y=-77+13*i
        for x in [-43.3]:
            b.box(x,y,1.31,.218,.235,2.51,metal)
            b.box(x,y,2.3,.284,.283,1.21,led)
            b.box(x,y,2.95,.27,.27,.078,frame)
    finish(b)
    b=batch('折板悬挑与木纹铝幕墙')
    b.box(0,0,16.21,60.24,157.4,17.51,frame)
    b.box(0,0,7.64,69.9,169.67,.41,shade)
    # A repeated recessed glass toe and a horizontal step up to the middle
    # bays give the actual long facade its distinctive asymmetric profile.
    pitch=170/28
    for s in [-1,1]:
        for i in range(28):
            y=-85+(i+.5)*pitch
            depth=min(6.22,2.74+.26*min(i,27-i))
            bottom=7.58+depth
            b.box(s*32.54,y,(bottom+25.76)/2,4.91,pitch-.173,25.76-bottom,wood if i%4 else light)
            b.box(s*32.52,y+1.49,7.69+depth/2,4.92,pitch*.49,depth+.22,wood)
            b.box(s*30.31,y-1.51,7.62+depth/2,.27,2.91,depth,gl[i%3])
            b.box(s*30.48,y-1.51,7.62+depth/2,.06,.076,depth,frame)
            for k in range(1,4):b.box(s*30.48,y-1.51,7.62+k*depth/4,.069,2.93,.062,frame)
            b.box(s*32.42,y-pitch*.5,16.53,4.4,.172,17.8,edge)
            b.box(s*32.45,y-1.51,bottom-.036,4.98,2.99,.076,shade)
            b.box(s*34.964,y,24.33,.08,pitch-.165,.061,edge)
            b.box(s*34.98,y,25.86,.121,pitch-.172,.21,metal)
            for k in range(1,19):
                z=7.64+k*.915
                low=z<bottom
                b.box(s*35.003,y+(1.49 if low else 0),z,.021,pitch*.488 if low else pitch-.178,.017,edge)
            for k in [-2,-1,0,1,2]:
                y1=y+k*.96
                b.box(s*32.54,y1,7.414,4.38,.018,.052,edge)
            if i%2==0:b.box(s*32.4,y-1.5,bottom-.082,1.9,.125,.024,led)
    for s in [-1,1]:
        # Recessed short curtain walls differ from the regular long bays.
        face=s*79.48
        b.box(0,face,16.3,67,.89,17.32,wood)
        for j in range(18):b.box(0,s*79.94,8.36+j*.914,66,.043,.018,edge)
        bays=[(-31.3,-29.7),(-28.2,-27.0),(-25.7,-21.6),(-18.4,-15.6),(-14.45,-11.45),(-10.17,-9.1),(-5.7,2.32),(3.58,4.94),(6,7.36),(9.48,13.4),(16.91,18.18),(20.76,24.32),(25.48,26.53),(28.5,30.08)]
        for j,(p,q) in enumerate(bays):
            z=10.1 if j%4 else 10.38
            h=13.35
            b.box(.5*(p+q),s*80.03,z+.5*h,q-p,.31,h,frame)
            n=max(1,round((q-p)/1.28));w=(q-p)/n
            for k in range(n):
                x=p+(k+.5)*w
                for row in range(5):
                    hz=h/5;cz=z+(row+.5)*hz
                    b.box(x,s*80.216,cz,w-.077,.067,hz-.086,gl[rng.choice([1,2,4,1])])
                if j in (2,3,4,6,8,9,11) and k%2==0:
                    b.box(x,s*80.411,14.65,w-.055,.064,.95,frame)
                    b.box(x,s*80.455,14.67,w-.13,.07,.83,gl[2])
                    b.box(x,s*80.33,14.21,w-.04,.33,.073,metal)
        b.box(0,s*82.12,24.91,70.01,5.81,1.97,wood)
        b.box(0,s*82.18,23.87,67.23,5.6,.125,shade)
        b.box(0,s*82.3,8.42,69.95,5.42,1.94,wood)
        for t in [-1,1]:
            b.box(t*33.87,s*82.1,16.69,2.31,5.84,14.88,light)
            b.box(t*32.65,s*82.3,16.69,.1,5.54,14.94,shade)
            for j in range(15):b.box(t*33.85,s*85.032,10.02+j*.924,2.22,.029,.019,edge)
        for x in range(-33,34):
            b.box(x,s*82.1,23.786,.02,5.73,.045,edge)
            if x%4==0:b.box(x,s*83.41,7.391,.22,.22,.052,led)
    finish(b)
    b=batch('拱形金属屋面与八道天窗')
    def zroof(x):return 25.35+1.04*(1-(x/34.88)**2)
    for j in range(36):
        a=-34.88+69.76*j/36;c=a+69.76/36
        b.face([(a,-81,zroof(a)),(c,-81,zroof(c)),(c,81,zroof(c)),(a,81,zroof(a))],deck)
        for s in (-1,1):
            b.face([(a,s*81,zroof(a)),(c,s*81,zroof(c)),(c,s*81,25.12),(a,s*81,25.12)],deck)
    for i in range(176):
        y=-80.55+i*.92
        for j in range(4):
            x=-34.8+17.4*j
            b.tube((x,y,zroof(x)+.069),(x+17.4,y,zroof(x+17.4)+.069),.043,deck,4)
    for s in [-1,1]:
        b.box(s*34.91,0,25.95,.341,170.12,.17,metal)
        b.box(0,s*84.97,25.95,70.1,.32,.18,metal)
        b.box(0,s*82.68,25.91,69.24,4.14,.073,deck)
        for j in range(69):b.box(-34+j,s*82.64,25.967,.068,4.07,.061,metal)
    for i in range(8):
        y=-65.1+10.31*i
        for x in [-26,0]:
            v=[(u,r,zroof(u)+h) for u in [x,x+26] for r,h in [(y-1.06,.02),(y+1.02,.02),(y+.74,1.58),(y-.82,1.58)]]
            b.geom(v,[(0,1,2,3),(3,2,6,7),(6,5,4,7),(0,3,7,4),(1,5,6,2)],gl[1])
            b.tube(v[3],v[7],.103,metal,5);b.tube(v[2],v[6],.103,metal,5)
            b.face([(u,r,zroof(u)+1.61) for u,r in [(x,y-.87),(x+26,y-.87),(x+26,y+.79),(x,y+.79)]],deck)
            for j in range(14):
                u=x+2*j
                h=(1-j/13)*zroof(x)+(j/13)*zroof(x+26)
                b.box(u,y-.1,h+.71,.079,2.16,1.93,metal if j%3 else frame)
    finish(b)
    b=batch('双端入口阶梯与馆名石')
    for s in [-1,1]:
        # Three flights and two broad landings under the framed aperture.
        for flight in range(3):
            xstart=-23.1+10.91*flight
            for j in range(14):
                x=xstart+.528*j
                z=.126+(j+1+flight*14)*.11
                b.box(s*x,s*82.2,.5*z,.533,9.91,z,concrete)
                b.box(s*(x-.212),s*82.2,z-.014,.076,9.87,.076,stone)
                b.box(s*x,s*87.47,.5*z+.12,.533,.62,z+.28,wood)
            z=.126+(14+flight*14)*.11
            b.box(s*(xstart+8.89),s*82.2,.5*z,3.54,9.91,z,paving)
            b.box(s*(xstart+8.89),s*87.46,.5*z+.12,3.54,.66,z+.28,wood)
            for jj in range(5):
                x=xstart+jj*1.84;z=.21+flight*14*.11+jj*.385
                for yy in (77.5,82.15,87.09):b.tube((s*x,s*yy,z),(s*x,s*yy,z+1.03),.043,silver)
            for yy in (77.5,82.15,87.09):
                for h in (.46,.75,1.02):
                    x=xstart;z=.21+flight*14*.11+h
                    b.tube((s*x,s*yy,z),(s*(x+7.39),s*yy,z+1.54),.034,silver)
                    b.tube((s*(x+7.39),s*yy,z+1.54),(s*(x+10.9),s*yy,z+1.54),.034,silver)
        b.box(21.31*s,s*81.75,2.366,23.85,10.98,4.732,wood)
        b.box(21.34*s,s*81.75,4.731,23.85,10.98,.092,grass2)
        b.box(18.2*s,s*81.49,4.772,17.5,10.176,.091,paving)
        b.box(21.31*s,s*87.47,2.5,23.85,.62,5.01,light)
        b.box(21.31*s,s*87.47,5.11,23.85,.62,.22,metal)
        for j in range(11):
            b.box(s*(9.52+j*2.36),s*87.47,5.62,.06,.062,1.25,silver)
        b.box(21.31*s,s*87.47,6.15,23.85,.066,.066,silver)
        for i in range(6):
            x=s*(11.5+i*1.24)
            b.box(x,s*76.489,6.071,1.236,.164,2.643,frame)
            b.box(x,s*76.615,6.096,1.07,.146,2.428,gl[1])
            b.box(x+s*.37,s*76.736,5.978,.053,.063,.72,metal)
    # Irregular granite marker facing the southeast arrival court.
    x=-28.4;y=95.7
    b.box(x,y,.16,10.52,2.99,.171,concrete)
    rim=[(-4.8,.21),(-4.7,.88),(-3.72,1.97),(-2.66,2.48),(-1.1,2.63),(.44,2.59),(1.01,2.77),(2.39,2.52),(3.41,2.42),(4.4,1.82),(4.69,1.3),(4.81,.21)]
    for j,(a,c) in enumerate(zip(rim,rim[1:]+rim[:1])):
        for (k,sc),(m,sc2) in [((.86,.91),(.41,1.0)),((.41,1),(-.54,1.033)),((-.54,1.033),(-.86,.93))]:
            b.face([(x+p[0]*r,y+yy,.24+(p[1]-.24)*r) for p,yy,r in [(a,k,sc),(c,k,sc),(c,m,sc2),(a,m,sc2)]],granite)
    b.face([(x+u*.91,y+.86,.24+(v-.24)*.91) for u,v in rim],granite)
    b.face([(x+u*.93,y-.86,.24+(v-.24)*.93) for u,v in rim[::-1]],granite)
    _lettering(b,'宋治平体育馆',(x,y+.883,1.34),6.75,1.16,verm)
    finish(b)
    return obs

# Nanyuan. Each run is cut at its exact mitre, including parapets and
# flashing. This avoids duplicate horizontal roof faces at every bend.
def _wing(b,pts,d=13.1,floors=6,close=False,style='white',seed=1,teeth=None,
          vestib=(),exit_ends=(),cores=(),end_pad=0.0):
    rng=random.Random(18020+seed)
    white,grey,redtile,sand,dark,coping,roll,con=[M[n] for n in
        ('宿舍白釉砖','宿舍细灰缝','宿舍瓦红','米色砂岩','窗框','合金压顶','防水屋面','水泥面')]
    panes=[M['体育馆幕墙%d'%i] for i in range(5)]+[glass2,glass,glass2]
    terracotta=style=='red'
    wallmat={'red':redtile,'grey':grey,'white':white}[style]
    trimat=sand if terracotta else white
    hstory=3.23 if terracotta else (3.55 if floors<4 else 3.14)
    h=floors*hstory+.27+(seed%8)*.014
    spans=list(zip(pts,pts[1:]+([pts[0]] if close else [])))
    theta=[atan2(q[1]-p[1],q[0]-p[0]) for p,q in spans]
    for j,(p,q) in enumerate(spans):
        a=theta[j];length=math.dist(p,q);r=d/2
        jlast=j+1==len(spans)
        mn=math.tan((a-theta[j-1])/2) if j or close else 0
        mx=math.tan((theta[(j+1)%len(spans)]-a)/2) if not jlast or close else 0
        start=-end_pad if not close and j==0 else 0
        end=length+(end_pad if not close and jlast else 0)
        b.at(*p,0,a)
        def slab(z1,z2,expand,mat):
            t=r+expand
            contour=[(start-t*mn,-t),(end+t*mx,-t),(end-t*mx,t),(start+t*mn,t)]
            b.geom([(x,y,z) for z in (z1,z2) for x,y in contour],
                    [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
        slab(-.12,h-.06,0,wallmat)
        slab(.01,1.02 if not terracotta else hstory,.08,grey if terracotta else con)
        slab(h-.09,h+.026,.03,roll)
        if terracotta:
            slab(h-hstory,h-.22,.063,sand)
            for floor in range(1,floors+1):
                slab(hstory*floor+.029,hstory*floor+.205,.136,sand)
        else:
            slab(h-.355,h-.193,.154,trimat)
            slab(hstory,hstory+.151,.102,grey)
        for s in (-1,1):
            lo=start+s*r*mn;hi=end-s*r*mx
            mid=(lo+hi)*.5;w=hi-lo
            b.box(mid,s*r,h+.247,w,.26,.525,trimat)
            b.box(mid,s*r,h+.55,w+.026,.311,.066,coping)
            b.box(mid,s*(r+1.38),.055+seed*.00011,w,2.86,.06,paving)
            # Each window is a frame, a recessed reflective panel, opening
            # casement and upper light. Two lower reveals catch grazing sun.
            def card(x,y,z,u,v,m):
                b.face([(x-k*s*u/2,s*y,z+t*v/2) for k,t in [(-1,-1),(1,-1),(1,1),(-1,1)]],m)
            def window(x,y,z,w,h,frame=trimat):
                card(x,y+.013,z,w+.17,h+.18,grey)
                card(x,y+.029,z,w+.101,h+.091,frame)
                card(x,y+.041,z,w,h,rng.choice(panes))
                card(x-w*.098,y+.061,z,.067,h,frame)
                card(x,y+.064,z+h*.21,w,.057,frame)
                b.flat(x,s*(y+.121),z-h/2-.033,w+.208,.25,plinth)
                card(x,y+.245,z-h/2-.087,w+.21,.1,grey)
            saw=teeth is not None and j==teeth[0] and s==teeth[1]
            count=max(2,round((w-1.12)/(5.63 if saw else 3.56)))
            pitch=(w-1.12)/count;entry=j in vestib and s==vestib[j]
            for k in range(count):
                x=lo+.56+(k+.5)*pitch
                if saw:
                    # Stepped bay recesses at the south ends of both courts.
                    span=pitch-.047
                    u=x-.5*span;v=x+.5*span
                    y1=r+2.5;y0=r+.26
                    b.geom([(xx,s*yy,z) for z in (.24,h+.34) for xx,yy in
                          [(u,r-.09),(v,r-.09),(v,y0),(u,y1)]],
                          [(4,5,6,7),(1,2,6,5),(2,3,7,6),(3,0,4,7)],white)
                    a2=atan2(s*(y0-y1),span)
                    pivot=b.tr(x,s*(y0+y1)/2,0)
                    b.at(*pivot,a+a2)
                    b.box(0,0,h+.36,hypot(y0-y1,span),.16,.103,coping)
                for i in range(floors):
                    if entry and i==0 and abs(k-count//2)<2:continue
                    z=i*hstory+1.97
                    if saw:window(0,.0,z,2.15,1.71)
                    else:window(x,r+(.083 if terracotta and i in (0,floors-1) else .0),z,
                                min(pitch-.51,1.98 if terracotta else 1.77),1.76 if terracotta else 1.61)
                if saw:b.at(*p,0,a)
                if not saw and k>0 and k%6==2:
                    b.tube((x-pitch*.5,s*(r+.18),.29),(x-pitch*.5,s*(r+.18),h+.081),.069,grey,6)
            if entry:
                x=lo+.56+(count//2+.5)*pitch
                b.box(x,s*(r+.18),1.625,7.81,.34,3.25,trimat)
                for k in (-2,-1,0,1,2):
                    b.box(x+k*1.03,s*(r+.391),1.598,1.024,.116,2.71,dark)
                    b.box(x+k*1.03,s*(r+.472),1.568,.911,.06,2.558,glass)
                    b.box(x+k*1.03+.263,s*(r+.568),1.45,.041,.075,.63,coping)
                for t in (-1,1):
                    b.box(x+t*3.24,s*(r+2.312),1.636,.413,.43,3.29,grey)
                    b.box(x+t*3.05,s*(r+.409),2.35,.18,.208,.412,M['琥珀门灯'])
                b.box(x,s*(r+1.51),3.432,7.855,3.05,.287,trimat)
                b.box(x,s*(r+1.52),3.623,7.921,3.151,.112,coping)
                for k in range(3):b.box(x,s*(r+.724+.4*k),.222-(k*.051),6.13,.434,.427-.12*k,con)
                b.flat(x,s*(r+3.1),.109,11.55,6.2,sidewalk)
            if j in cores and s==cores[j]:
                x=lo+w*.275
                b.box(x,s*(r+.57),h*.5+1.43,4.74,1.21,h+2.86,trimat)
                for i in range(floors):
                    window(x,r+1.201,(i+1)*hstory,2.27,1.89)
                b.box(x,s*(r-1.23),h+1.388,4.729,4.83,2.779,trimat)
                b.box(x,s*(r-1.28),h+2.87,5.21,5.37,.262,coping)
                for t in (-1,1):
                    b.box(x+t*2.32,s*(r+1.23),h*.5, .249,.28,h,white)
            if terracotta:
                for t in (lo+.35,hi-.35):
                    b.box(t,s*(r+.077),.5*h,.528,.221,h,trimat)
        # Roll roofing seams, vent flues, snow guard and rainwater spouts.
        forward=max(mn*r,-mn*r,start)+.54;back=end-abs(mx*r)-.54
        if back>forward:
            for k in range(-5,6):
                b.flat((forward+back)/2,k*d/13,h+.034,back-forward,.036,grey)
            for i in range(max(1,int((back-forward)/14))):
                x=forward+3+i*14;y=r*.56*(1 if j%2 else -1)
                b.box(x,y,h+.411,1.06,.78,.81,con)
                b.box(x,y,h+.824,1.04,.754,.172,dark)
                b.box(x,y,h+.953,1.274,.916,.093,coping)
            if not terracotta and j==1 and not close:
                x=forward+1
                while x<back:
                    b.box(x,-r+.26,h+.815,.11,.127,1.622,white)
                    x+=2.82
                b.box((forward+back)/2,-r+.26,h+1.66,back-forward,.226,.161,white)
        for t in (-1,1):
            if close or (t==1 and not jlast) or (t==-1 and j>0):continue
            x=start if t==-1 else end
            b.box(x,0,h+.294,.266,d+.06,.553,trimat)
            b.box(x,0,h+.599,.306,d+.075,.086,coping)
            if t in exit_ends:continue
            b.box(x+t*.088,0,h*.5,.196,2.55 if terracotta else 1.58,h,white)
            for i in range(floors):
                z=i*hstory+1.941
                b.box(x+t*.22,0,z,.087,1.083,1.632,glass)
                b.box(x+t*.28,0,z,.057,.065,1.632,white)
                b.box(x+t*.28,0,z+.274,.055,1.08,.07,white)
            if terracotta:
                for y in (-3.66,3.66):
                    for i in range(floors):
                        b.box(x+t*.15,y,i*hstory+1.937,.114,1.206,1.79,white)
                        b.box(x+t*.244,y,i*hstory+1.937,.091,1.058,1.62,rng.choice(panes))
    b.at()

def _rotunda(b,p,q,rad):
    '''Half-round open gallery looking away from q, on the outer two wings.'''
    finish=M['宿舍白釉砖'];flashing=M['合金压顶']
    b.at(*p,0,atan2(p[1]-q[1],p[0]-q[0]))
    def arc(r,z):
        return [(r*cos(i*pi/20),r*sin(i*pi/20),z) for i in range(-10,11)]
    for i in range(1,7):
        z=.244+3.14*i
        upper=arc(rad,z);lower=arc(rad,z-.257)
        b.face(upper,plinth);b.face(lower[::-1],finish)
        for k in range(20):b.face([lower[k],lower[k+1],upper[k+1],upper[k]],finish)
        for bar in (.46,.78,1.035):
            ring=arc(rad-.116,z+bar)
            for p0,p1 in zip(ring,ring[1:]):b.tube(p0,p1,.038,flashing,5)
        for p0 in arc(rad-.118,z):b.tube(p0,(p0[0],p0[1],z+1.049),.04,flashing,5)
    for p0 in arc(rad-.458,0)[::4]:
        b.tube(p0,(p0[0],p0[1],19.109),.195,finish,10)
    for j in range(6):b.box(.152,0,1.823+j*3.14,.177,9.06,2.485,glass)
    b.at()

def _link(b,p,q):
    l=math.dist(p,q)
    b.at((p[0]+q[0])/2,(p[1]+q[1])/2,0,atan2(q[1]-p[1],q[0]-p[0]))
    b.box(0,0,6.328,l,3.244,.28,plinth)
    for s in (-1,1):
        for x in range(-int(l/2)+4,int(l/2),7):
            b.box(x,s*1.317,3.09,.303,.32,6.18,stone)
        for x in range(-int(l/2),int(l/2)):
            b.box(x,s*1.53,6.968,.054,.054,1.107,silver)
        for k in range(3):b.box(0,s*1.53,6.878+.32*k,l,.063,.059,silver)
    b.at()

def _garden(b,a,c,p,q):
    # Open side of the U toward the south. Preserve strips inside each court
    # for the campus vegetation pass. Paving connects all three entries.
    front=((a[0]+c[0])/2,(a[1]+c[1])/2)
    back=((p[0]+q[0])/2,(p[1]+q[1])/2)
    L=math.dist(front,back)-10
    ang=atan2(front[1]-back[1],front[0]-back[0])-pi/2
    b.at(*back,0,ang)
    w=math.dist(a,c)-18
    b.flat(0,L/2+10,.034,w+2,L+3,grass2)
    b.path([(0,10),(-.02*w,16),(.25*w,L*.56),(.29*w,L),(.17*w,L+8),(0,L+12)],.093,2.8,sidewalk)
    b.path([(.25*w,L*.56),(-.19*w,.7*L),(-.48*w,.61*L)],.095,2.28,sidewalk)
    b.path([(-.19*w,.7*L),(-.25*w,L),(-.03*w,L+8)],.094,2.29,sidewalk)
    b.path([(.25*w,L*.56),(.52*w,.56*L)],.098,2.3,sidewalk)
    for i in range(3):
        x=-.32*w if i==2 else .33*w;y=16+i*.244*L
        b.box(x,y,.36,.58,2.34,.195,bark)
        for s in (-1,1):b.box(x,y+s*.901,.235,.42,.24,.44,plinth)
        b.box(x+.32,y,.676,.071,2.34,.41,bark)
    for j in range(3):
        x=-.44*w;y=L*(j+1)/3
        b.tube((x,y,0),(x,y,3.082),.081,steel)
        b.box(x,y,3.24,.332,.332,.413,M['琥珀门灯'])
        b.box(x,y,3.46,.417,.411,.071,steel)
    b.at()

def _streets():
    b=Batch('南苑 · 楼间街巷与中央花径')
    for i,(width,pts) in enumerate([
        (7.3,[(127.4,1001),(121,1055),(112,1122)]),
        (6.2,[(112,1122),(35,1116),(-4,1107),(-88,1111),(-112,1132)]),
        (6.0,[(20,1112),(-20,989),(-47,895)]),
        (5.5,[(-24,998),(-118,1019)]),
        (6.0,[(-154,946),(-121,1012),(-91,1112)]),
        (5.0,[(-139,1033),(-231,1050),(-354,1071)]),
        (5.1,[(-112,1132),(-207,1144),(-332,1166)]),
        (6.4,[(-375,959),(-354,1072),(-332,1167),(-314,1257)]),
        (6.4,[(-112,1132),(-72,1249)]),
        (6.8,[(-48,1253),(-151,1257),(-315,1258)])
    ]):
        z=.032+i*.0013
        b.path(pts,z-.019,width+3.57,paving)
        b.path(pts,z,width,asphalt)
        for p,q in zip(pts,pts[1:]):
            length=math.dist(p,q);a=atan2(q[1]-p[1],q[0]-p[0])
            b.at(*p,0,a)
            for t in (-1,1):
                b.flat(length/2,t*(width*.5-.17),z+.012,length-.8,.08,line)
                b.box(length/2,t*(width*.5+.056),z+.022,length,.116,.08,plinth)
            for k in range(4,int(length-4),23):
                x=k;y=width/2+1.38
                b.tube((x,y,.06),(x,y,5.881),.099,steel,8,.059)
                b.tube((x,y,5.58),(x,y-.972,6.13),.051,steel)
                b.box(x,y-1.26,6.114,.269,.917,.127,steel)
                b.box(x,y-1.26,6.046,.242,.746,.06,M['琥珀门灯'])
            b.at()
    # The central tiled footway passes the four open courts.
    p=(-256.6,941);q=(-211.7,1143)
    b.at(*p,0,atan2(q[1]-p[1],q[0]-p[0]))
    length=math.dist(p,q)
    b.flat(length/2,0,.028,length,8.25,paving)
    for s in (-1,1):b.flat(length/2,s*3.645,.03,length,.22,steel)
    for i in range(1,int(length/3)):
        b.flat(i*3,0,.031, .078,8.23,dk)
        if i%2==1:
            for s in (-1,1):b.flat(i*3,s*3.63,.033,1.46,1.512,soil)
    b.at()
    return b.finish()

def dorms():
    _matlib()
    obs=[]
    def batch(name):return Batch('南苑 · '+name)
    def put(b):
        obj=b.finish();obj['reference']='https://map.jlu.edu.cn/';obs.append(obj)
    b=batch('六公寓 · 折线红砖楼')
    _wing(b,[(177.3,1016.6),(143.6,1036.8),(169.18,1074)],13.07,style='red',seed=1,
          cores={0:-1,1:1},vestib={1:1})
    _wing(b,[(187,1061.1),(137.43,1099.6),(163.2,1136.2)],13.07,style='red',seed=2,
          cores={0:-1,1:1},vestib={1:1})
    _wing(b,[(181.56,1121.07),(148.01,1149.2)],13.07,style='red',seed=3,cores={0:-1})
    put(b)
    obs[-1]['reference']='https://hqc.jlu.edu.cn/info/1066/5000.htm'
    b=batch('双院公寓 · 折角采光窗')
    _wing(b,[(-1.36,993.8),(49.43,981.82),(85.04,1038.14),(79.85,1103.03),(36.27,1103.56)],
        13.0,close=True,seed=4,teeth=(3,-1),vestib={4:-1,0:1,2:-1},cores={0:1,4:1})
    _wing(b,[(70.1,1015.9),(14.1,1038.9)],12.5,seed=5)
    b.flat(35.5,1010.4,.091,28,16,sidewalk,D(-20))
    b.flat(51,1066,.091,26,36,sidewalk,D(-9))
    b.flat(42,1010,.098,6.11,8.82,grass2,D(-20))
    b.flat(51,1066,.098,10.7,21,grass2,D(-9))
    put(b)
    b=batch('围合公寓 · 东南锯齿窗列')
    _wing(b,[(-43.88,1015.9),(-91.24,1026.35),(-73.26,1095),(-14.82,1086.9)],12.62,close=True,
          seed=6,teeth=(2,1),vestib={0:1,1:1,3:-1},cores={0:-1})
    b.flat(-56.81,1055.54,.092,34.64,51.23,sidewalk,D(-17))
    b.flat(-56.81,1055.54,.101,19.72,30.05,grass2,D(-17))
    put(b)
    b=batch('北侧灰楼 · 低翼门廊')
    _wing(b,[(-95.9,1001.8),(-115.5,944.47),(-77.98,928.35),(-48.26,985.53)],13.01,style='grey',
          seed=7,vestib={0:-1,2:-1})
    _wing(b,[(-96,997.71),(-49.01,980.43)],10.41,2,seed=8,vestib={0:1})
    b.flat(-82,965,.072,31,43.9,sidewalk,D(-23))
    b.flat(-82,965,.086,13,23.9,grass2,D(-23))
    put(b)
    courts=[
        [(-174.92,959.02),(-229.38,966.37),(-212.81,1026.12),(-164.14,1017.83)],
        [(-286.76,979.02),(-335.43,987.30),(-322.59,1049.71),(-274.73,1043.03)],
        [(-143.64,1054.32),(-196.09,1064.03),(-181.28,1119.06),(-137.45,1116.16)],
        [(-267.88,1074.05),(-318.57,1084.23),(-302.65,1149.28),(-254.44,1138.44)]]
    for i,(a,p,q,c) in enumerate(courts):
        b=batch('组团 '+str(i+1)+' · 三合院')
        _wing(b,[c,a,p,q],13.84,seed=9+i,vestib={1:-1,0:1,2:1})
        _garden(b,c,q,a,p)
        put(b)
    b=batch('南排连院 · 圆弧外廊')
    first=[(-97.36,1235.10),(-115.94,1143.19),(-165.26,1152.52),(-147.19,1236.39)]
    second=[(-231.88,1233.85),(-243.21,1165.76),(-296.71,1175.19),(-283.47,1238.92)]
    _wing(b,first,14.81,seed=13,vestib={1:-1,2:1},exit_ends=(-1,))
    _wing(b,second,14.81,seed=14,vestib={1:-1,0:1},exit_ends=(1,))
    _wing(b,[first[2],second[1]],12.89,seed=15,vestib={0:-1})
    _rotunda(b,first[0],first[1],7.41)
    _rotunda(b,second[3],second[2],7.41)
    for i,g in enumerate((first,second)):
        _garden(b,g[0],g[3],g[1],g[2])
        _link(b,tuple(a+t for a,t in zip(g[0],(-2,-10))),tuple(a+t for a,t in zip(g[3],(-2,-10))))
    put(b)
    b=batch('南排院心 · 蓝顶小楼')
    _wing(b,[(-218,1201),(-198.9,1221)],27.11,2,seed=16,vestib={0:1})
    b.at(-208.45,1211,0,D(46.3))
    b.hip(0,0,7.66,26.92,26.48,3.33,M['蓝灰彩钢'])
    for i in range(-9,10):
        t=1-abs(i)/13.28
        b.tube((i,-13.24,7.67),(i,-13.24*(1-t),7.67+3.33*t),.039,silver)
    b.at()
    _link(b,(-205.4,1158.86),(-207.45,1196.1))
    b.path([(-206,1214),(-196,1257)],.069,20,sidewalk)
    put(b)
    b=batch('北侧配套楼 · 平顶围院')
    _wing(b,[(-199,907),(-211,851),(-259.5,862),(-246.3,916)],14,4,close=True,seed=17,
          vestib={1:-1,2:1},cores={2:1})
    _wing(b,[(-251.3,867),(-241.2,910)],13.12,4,seed=18,vestib={0:-1})
    b.at(-233.36,883,0,D(-10.1));b.flat(0,0,.073,42,41,paving)
    b.box(-4,-19,14.99,9.3,5.61,2.24,M['宿舍白釉砖'])
    put(b)
    obs.append(_streets())
    return obs

def build():
    return song()+dorms()
