"""北部及东北部片区。前卫南区 GIS 第 3 级影像底图，按楼体与地面接触线放样。"""
from core import *
from trees import tree

# Origins in the stitched 3/21/77 tile set. Heights from storey estimates.
OFF=((430,640),(1800,315),(1760,995))
def point(i,x,y):
    ox,oy=OFF[i]
    u=((21*256+ox+x)/2-512-1280)*1.25-957
    v=((77*256+oy+y)/2-9216-384)*1.25-245
    return ((1.02788874*u+.44073064*v)/-1.821677,(.27441031*u-1.65460766*v)/-1.821677)

def orient(b,i,p,q):
    x,y=point(i,*p)
    u,v=point(i,*q)
    a=atan2(v-y,u-x)
    b.at((u+x)*.5,(v+y)*.5,0,a)
    return hypot(u-x,v-y)

def occupied(b,x,y,w,d,gap=0):
    X,Y,Z=b.tr(x,y)
    keepout.append((X,Y,b.c,b.s,w*.5+gap,d*.5+gap))

def paths(b,i,points,width=5.45,material=None):
    global ground
    ground+=.00009
    for p,q in zip(points,points[1:]):
        w=orient(b,i,p,q)
        b.flat(0,0,.021+ground,w+1.4,width+1.7,paving)
        b.flat(0,0,.046+ground,w+.93,width,material or asphalt)
        occupied(b,0,0,w,width,1.72)
        if width>=10:
            n=max(1,round(w/7))
            for x in stations(0,w,n): b.flat(x,0,.065+ground,3.35,.094,yellow)
            for s in (-1,1): b.flat(0,s*(width/2-.44),.063+ground,w,.102,line)
def stations(x,w,n):
    return (x+w*((k+.5)/n-.5) for k in range(n))

def panel(b,x,y,z,w,h,m,side=-1):
    pts=[(x-w*.5,y,z-h*.5),(x+w*.5,y,z-h*.5),(x+w*.5,y,z+h*.5),(x-w*.5,y,z+h*.5)]
    b.face(pts if side==-1 else pts[::-1],m)
def ends(b,x,y,z,w,h,m,s):
    pts=[(x,y-w*.5,z-h*.5),(x,y+w*.5,z-h*.5),(x,y+w*.5,z+h*.5),(x,y-w*.5,z+h*.5)]
    b.face(pts if s==1 else pts[::-1],m)
def parapet(b,w,d,z,m):
    b.box(0,d*.5,z,w+.36,d+.36,.32,m)
    b.box(0,d*.5,z+.19,w-.43,d-.47,.14,cap)
    for j in (-1,1):
        b.box(j*(w-.17)*.5,d*.5,z+.367,.21,d,.46,m)
        b.box(0,d*(j+1)*.5,z+.367,w,.21,.46,m)
    if w>24:
        for xx in (-.305*w,.305*w):
            b.box(xx,d*.52,z+.89,3.56,3.26,1.42,wall)
            b.box(xx,d*.52,z+1.63,3.85,3.55,.14,cap)
            b.box(xx,d*.52,z+1.79,2.99,2.84,.22,steel)
            for k in stations(xx,2.94,7): b.box(k,d*.52,z+1.94,.07,2.83,.069,silver)
def rowhouse(b,i,p,q,d,lvl,sty,m,top=None,floor=3.19,base=0):
    w=orient(b,i,p,q)
    occupied(b,0,d*.5,w,d,2.0)
    H=lvl*floor
    h=H+base
    b.box(0,d*.5,base+H*.5,w,d,H,m)
    b.box(0,d*.5,base+.52,w+.28,d+.22,.86,slate)
    if sty in ('cream','concrete','red','yellow','brick'):
        b.box(0,d*.5,h-1.12,w+.14,d+.14,2.01,sand if sty=='red' else wall)
    if top:
        b.box(0,d*.5,h,w+.73,d+.86,.35,porcelain)
        rise=max(1.51,min(2.89,d*.16))
        b.hip(0,d*.5,h+.13,w+.89,d+.84,rise,top)
        b.box(0,d*.5,h+rise+.16,max(.4,w-d),.31,.24,top)
        if sty in ('cream','white'):
            for x in stations(0,w-d,max(2,round((w-d)/6))):
                b.box(x,d*.62,h+rise*.84,1.07,.83,.88,wall)
                b.box(x,d*.62,h+rise*.84+.46,1.16,.94,.11,slate)
    else: parapet(b,w,d,h,m)
    if sty=='shell': return
    n=max(3,int((w-.4)/3.06))
    pitch=(w-.4)/n
    ww=pitch*(.74 if sty in ('office','concrete') else .52)
    for s in (-1,1):
        y=d*(s+1)*.5
        for xx in stations(0,w-.4,n):
            for k in range(lvl):
                z=base+(k+.55)*floor
                gh=floor*(.615 if sty in ('office','cream') else .498)
                gm=rng.choice((glass,glass2,glass2,smoke))
                panel(b,xx,y+s*.091,z,ww+.18,gh+.19,ink,s)
                panel(b,xx,y+s*.114,z,ww,gh,gm,s)
                panel(b,xx,y+s*.141,z,.058,gh,silver,s)
                if sty!='factory' and lvl>=3: panel(b,xx,y+s*.159,z+.276*gh,ww,.058,wall,s)
        if sty in ('brick','cream','red','white'):
            cnt=max(1,round(w/(9 if sty=='brick' else 17.9)))
            for j,xx in enumerate(stations(0,w-.32,cnt)):
                if s==-1 and sty!='white':
                    bw=min(w/cnt*.67,4.36 if sty=='brick' else 6.11)
                    b.box(xx,-.53,base+.5*H,bw,1.47,H-.2,m)
                    for k in range(1,lvl):
                        z=base+(k+.55)*floor
                        panel(b,xx,-1.287,z,bw-.33,2.12,glass2)
                        for u in stations(xx,bw-.38,4): panel(b,u,-1.318,z,.068,2.12,porcelain)
                        b.box(xx,-1.312,z-1.07,bw,.16,.26,wall)
                    b.box(xx,-.56,h, bw+.23,1.76,.28,plinth)
                    if top is None:
                        b.box(xx,.57,h+.81,bw,3.34,1.44,wall)
                        b.box(xx,1.37,h+1.71,bw*.51,1.51,.5,cap)
                if s==-1:
                    yy=-1.31 if sty!='white' else -.25
                    b.box(xx,yy,base+1.38,2.15,.64,2.57,steel)
                    b.box(xx,yy-.13,base+2.74,3.26,1.94,.23,wall)
                    b.box(xx,yy-.33,base+1.37,.14,.071,2.47,porcelain)
                    b.box(xx,yy-.97,base+.14,2.59,1.73,.29,plinth)
                elif j%2==0:
                    b.box(xx,y+.19,base+.5*H,2.66,.75,H-.2,m)
                    for k in range(lvl): panel(b,xx,y+.59,base+(k+.36)*floor,1.46,1.42,glass2,1)
        for k in range(1,lvl):
            if sty in ('cream','office','white') or k==lvl-1: b.box(0,y,base+k*floor,w,.37,.128,porcelain)
        # Narrow service windows and downpipes on the gables.
        xx=w*.5*s
        for k in range(lvl):
            ends(b,xx+.12*s,d*.44,base+(k+.54)*floor,1.37,1.52,glass2,s)
            ends(b,xx+.14*s,d*.44,base+(k+.54)*floor,.059,1.54,silver,s)
        b.box(xx+s*.14,d*.776,base+H*.5,.132,.14,H,silver)
    if base<.1: b.flat(0,-1.38,.094,w+1.65,4.22,paving)
    return h

def plantings(i,poly,count,height):
    # Rejection against building axes, roads and neighbouring trunks.
    verts=[point(i,*p) for p in poly]
    def inside(x,y):
        ok=False
        for (u,v),(a,c) in zip(verts,verts[1:]+verts[:1]):
            if (v>y)!=(c>y) and x<(a-u)*(y-v)/(c-v)+u:ok=not ok
        return ok
    xs,ys=zip(*verts)
    placed=0
    for k in range(count*12):
        if placed>=count: break
        x=rng.uniform(min(xs),max(xs))
        y=rng.uniform(min(ys),max(ys))
        if not inside(x,y):continue
        if any(abs((x-u)*c+(y-v)*s)<w and abs((y-v)*c-(x-u)*s)<d for u,v,c,s,w,d in keepout):continue
        if any((x-u)**2+(y-v)**2<20 for u,v in stems): continue
        tree(x,y,height*rng.uniform(.59,1.27),rng.choices((0,1,2,3,4),[32,27,28,12,1])[0],0)
        stems.append((x,y))
        placed+=1
def utilities():
    b=Batch('修正路 · 北侧住宅与庭院')
    for p,q in [((132,289),(330,339)),((182,231),(383,279)),((234,161),(433,211)),((284,92),(493,145))]:
        rowhouse(b,0,p,q,14.84,6,'white',porcelain,graphite)
        w=orient(b,0,p,q)
        b.box(0,7.43,9.1,.67,15.1,18.19,wall)
    rowhouse(b,0,(641,250),(877,307),15.25,6,'cream',porcelain,graphite)
    for k,(p,q) in enumerate([((379,351),(507,383)),((422,278),(548,310)),((475,210),(604,245)),((530,144),(655,176)),
        ((549,378),(668,407)),((702,181),(817,207)),((749,349),(861,381)),((712,407),(811,432)),((912,445),(1036,473))]):
        rowhouse(b,0,p,q,14.82,6,'brick' if k in (0,3,4,8) else 'red',brick if k%3==1 else ochre)
    # Commercial podium facing the intersection.
    rowhouse(b,0,(1074,488),(1198,516),19.1,2,'office',wall)
    rowhouse(b,0,(1090,478),(1195,502),12.2,5,'brick',ochre,base=6.45)
    rowhouse(b,0,(1151,449),(1237,472),22.18,7,'office',brick,floor=3.56)
    for points in [[(349,351),(521,128),(538,94)],[(524,384),(563,330),(614,255),(663,174),(701,127)],
            [(351,300),(143,248)],[(375,246),(171,196)],[(440,179),(238,126)],[(467,245),(593,279)],
            [(424,314),(550,345)],[(568,325),(723,357),(880,395),(846,455)],[(628,264),(741,289),(958,342)],
            [(666,191),(832,232),(886,150)],[(843,454),(889,391),(948,402),(1080,429)],[(1035,488),(1128,368)]]:
        paths(b,0,points,4.33)
    w=orient(b,0,(618,307),(702,327))
    b.tube((0,0,.059),(0,0,.097),w*.49,paving,36)
    b.tube((0,0,.112),(0,0,.141),w*.35,grass2,36)
    b.tube((0,0,.158),(0,0,.171),w*.22,paving,34)
    for a in range(8):b.flat(0,0,.179,w*.77,1.71,paving,a*pi/8)
    occupied(b,0,0,27.3,27.3)
    return b.finish()

def boiler():
    b=Batch('锅炉房 · 条带烟囱、廊桥与附属厂房')
    w=orient(b,0,(900,313),(1334,413))
    b.flat(0,41.48,.066,w,107.87,cap)
    occupied(b,0,41.48,w,107.87)
    rowhouse(b,0,(934,284),(1119,332),17.88,4,'factory',factory,cap,4.36)
    rowhouse(b,0,(1116,337),(1147,346),53.87,3,'factory',factory,cap,5.24)
    rowhouse(b,0,(957,257),(1052,282),14.51,4,'factory',ochre,bluecap,5.86)
    for p,q in [((952,302),(997,314)),((1052,330),(1090,339))]:
        rowhouse(b,0,p,q,7.27,2,'office',factory,floor=3.21)
    # Tapered exhaust stack. Alternating warning paint bands mark its upper section.
    x,y=point(0,1086,277)
    b.at(x,y)
    for z1,z2,r1,r2,m in [(0,7,4.16,3.72,grey),(7,35,3.71,2.26,grey),(35,40,2.26,2.16,ochre)]:
        b.tube((0,0,z1),(0,0,z2),r1,m,24,r2)
    for j in range(7):
        z=40+j*2.37
        b.tube((0,0,z),(0,0,z+2.37),2.16-.05*j,red if j%2==0 else trim,24,2.11-.05*j)
    b.tube((0,0,56.55),(0,0,56.76),1.91,steel,24)
    b.tube((0,0,56.77),(0,0,56.86),1.67,ink,24)
    for z in (9,22,35,50):
        b.tube((0,0,z),(0,0,z+.146),4.16-.036*z,steel,24)
    for dx in (4.8,10.3):
        b.tube((dx,4.7,1.3),(dx,4.7,22.31),2.36,bluecap,14)
        for j in range(5): b.tube((dx,4.7,4.43*j),(dx,4.7,4.43*j+.21),2.56,silver,16)
    b.tube((10.3,4.7,22.17),(4.8,4.7,22.17),1.93,bluecap,14)
    b.tube((4.8,4.7,22.17),(4.8,15,22.17),1.92,bluecap,14)
    # Inclined enclosed conveyor and truss supports.
    a=point(0,1120,326)
    c=point(0,1238,380)
    b.at()
    for off in (-1.19,0,1.19):
        b.tube((a[0],a[1]+off,14.22),(c[0],c[1]+off,3.71),1.14,silver,6)
    for k in range(1,4):
        x,y=(a[0]+(c[0]-a[0])*k*.25,a[1]+(c[1]-a[1])*k*.25)
        b.box(x,y,(14.22-k*2.6275)/2,.58,1.08,14.22-k*2.6275,steel)
    for p,q in [((1208,262),(1246,269)),((1268,360),(1308,371)),((1106,219),(1142,228))]:
        rowhouse(b,0,p,q,8.47,1,'factory',plinth,bluecap,4.13)
    return b.finish()

def zhiyuan():
    b=Batch('致远街 · 两侧住宅及通道')
    paths(b,1,[(2,734),(203,611),(451,467),(625,368),(843,240),(1007,145)],13.41)
    for p,q in [((194,181),(317,186)),((317,186),(423,258)),((166,261),(247,267)),((268,260),(342,313)),
                ((443,269),(563,343)),((356,320),(483,402)),((716,335),(980,501)),
                ((630,390),(766,476)),((786,489),(923,574)),((542,440),(683,529)),((694,539),(791,595)),
                ((453,497),(661,629))]:
        rowhouse(b,1,p,q,14.38,7,'cream',pale,cap,3.13)
    for p,q in [((236,368),(367,452)),((214,446),(294,494))]:
        rowhouse(b,1,p,q,15.94,6,'brick',ochre)
    rowhouse(b,1,(254,540),(404,452),6.1,2,'office',grey,floor=3.63)
    for p,q in [((560,144),(666,164)),((695,165),(777,220)),((526,209),(707,275))]:
        rowhouse(b,1,p,q,14.46,6,'red',brick,bluecap if p[0]!=560 else cap)
    for seq in [[(168,207),(270,210),(358,262),(495,354),(555,393)],
                [(192,293),(293,348),(457,447)],[(466,330),(595,384)],
                [(603,391),(607,335),(554,282),(459,211)],[(764,263),(725,229),(570,177)],
                [(701,340),(975,540),(916,634)],[(597,381),(953,600)],[(527,444),(766,598)],
                [(433,489),(663,650)],[(805,595),(880,559)]]:
        paths(b,1,seq,4.03)
    # Lower residential rows on the eastern edge, aligned to a second street grid.
    rowhouse(b,1,(705,649),(879,681),15.06,7,'cream',ochre,cap)
    rowhouse(b,1,(879,681),(1055,709),14.61,6,'white',brick,bluecap)
    for p,q,l in [((708,54),(1044,113),6),((666,122),(1007,183),6),((1140,46),(1367,88),6)]:
        rowhouse(b,2,p,q,15,l,'red',ochre,bluecap)
    for p,q in [((1098,122),(1326,164)),((1057,192),(1289,237)),((1016,270),(1243,316))]:
        rowhouse(b,2,p,q,14.49,6,'white',ochre)
    for seq in [[(695,7),(1055,67)],[(670,80),(1043,146)],[(1099,81),(1359,128)],[(1070,155),(1314,201)],
              [(1027,234),(1262,274)],[(964,280),(1131,-16)],[(605,206),(747,-66)],[(752,-69),(1369,37)],
              [(1253,334),(946,278),(610,220),(292,157),(195,140)]]:
        paths(b,2,seq)
    w=orient(b,2,(727,199),(941,241))
    b.flat(0,4,.076,w,14,sidewalk)
    occupied(b,0,4,w,14)
    return b.finish()

def school():
    b=Batch('北部 · 黄色庭院楼与蓝色活动场')
    w=orient(b,1,(950,648),(1372,722))
    b.flat(0,22,.082,w,49,sport)
    occupied(b,0,22,w,49,2.3)
    for i,(p,q) in enumerate([((984,595),(1084,505)),((984,596),(1067,577)),((1035,596),(1116,629)),((1118,629),(1196,614)),
                              ((1195,614),(1235,652)),((1053,498),(1147,591))]):
        rowhouse(b,1,p,q,12 if i!=5 else 13.2,3,'yellow',lemon,None,3.63+i*.023)
    for p in ((1001,617),(1063,628),(1118,643),(1223,661),(1025,532)):
        x,y=point(1,*p)
        b.at(x,y)
        b.tube((0,0,0),(0,0,10.8),3.66,teal,22)
        for k in (0,1,2,3): b.tube((0,0,3.56*k),(0,0,3.56*k+.38),3.93,porcelain,22)
        b.tube((0,0,11.19),(0,0,13.11),4.05,cap,14,.11)
    # Play surface, painted lanes and climbing frames on the east side.
    w=orient(b,1,(1203,683),(1361,715))
    b.flat(0,10,.105,w,27.91,azure)
    for k in range(4):
        b.flat(0,3+k*1.22,.114,w*.82,.061,line)
    for xx in (-.29*w,.26*w):
        for e in (-1,1):
            for j in (-1,1): b.box(xx+e*1.33,14+j*1.33,1.65,.143,.143,3.33,bluecap)
        b.box(xx,14,1.38,2.8,2.8,.23,yellow)
        b.hip(xx,14,3.3,3.31,3.31,1.33,red)
        for j in range(4): b.box(xx-2.91+j*.42,14,.18+j*.34,.52,1.04,.32,yellow)
    return b.finish()

def services():
    b=Batch('修正路 · 公共建筑与高楼庭院')
    paths(b,2,[(260,157),(177,318)],5)
    paths(b,2,[(519,204),(380,429)],5.91)
    paths(b,2,[(452,353),(777,424),(820,323)],3.94)
    paths(b,2,[(766,419),(646,592)],4.8)
    paths(b,2,[(500,445),(750,501)],2.13,paving)
    paths(b,2,[(529,374),(391,462),(614,476),(563,585)],2.69,paving)
    paths(b,2,[(432,481),(617,474),(571,394)],2.74,paving)
    for p,q in [((46,190),(201,223)),((42,158),(152,179))]:
        rowhouse(b,2,p,q,16.2,3,'office',wall,None,4.12)
    w=orient(b,2,(46,190),(201,223))
    b.flat(0,-9,.071,w+8.4,21.55,paving)
    occupied(b,0,-8,w+9,20)
    b.tube((12,0,.24),(12,0,9.55),6.13,smoke,24)
    b.tube((12,0,9.55),(12,0,9.83),6.33,porcelain,24)
    for x in (-2,24):
        b.box(x,-.41,2.01,5.44,1.18,3.96,glass2)
        b.box(x,-1.5,4.01,6.23,3.21,.26,wall)
    b.box(-w*.41,-.29,8.16,5.57,.64,5.57,slate)
    b.tube((-w*.41,-.62,8.16),(-w*.41,-.78,8.16),2.32,porcelain,24)
    b.box(-w*.41,-.83,9.03,.09,.119,1.65,steel)
    b.box(-w*.41+.66,-.86,7.84,1.53,.115,.097,steel,D(12))
    b.box(-w*.43,10.41,14.48,4.87,5.48,5.17,grey)
    b.hip(-w*.43,10.41,17.06,5.17,5.73,.71,cap)
    # Perimeter block with internal courtyard.
    for p,q in [((243,269),(392,299)),((294,217),(408,238)),((243,269),(281,210)),((361,295),(400,233))]:
        rowhouse(b,2,p,q,10.54,4,'office',porcelain,None,3.49+q[1]*.00051)
    rowhouse(b,2,(384,341),(418,294),9.13,3,'office',wall,None,3.68)
    rowhouse(b,2,(321,323),(389,337),13.66,3,'office',porcelain,None,3.65)
    x,y=point(2,347,346)
    b.at(x,y)
    b.tube((0,0,.11),(0,0,10.95),5.31,teal,24)
    b.tube((0,0,10.95),(0,0,11.31),5.67,porcelain,24)
    rowhouse(b,2,(422,288),(450,294),24.6,1,'office',bluecap,bluecap,4.24)
    for p,q in [((314,312),(223,319)),((314,312),(247,350)),((314,312),(292,379))]:
        paths(b,2,[p,q],4.04,paving)
    # High white central block set back over a low podium.
    rowhouse(b,2,(520,341),(781,390),40.33,3,'office',wall,None,3.67)
    rowhouse(b,2,(577,315),(749,346),16,10,'office',porcelain,None,3.41,10.94)
    w=orient(b,2,(577,315),(749,346))
    for xx in (-w*.405,0,w*.405):
        b.box(xx,-.84,28.29,5.14,2.18,35.13,smoke)
        for j in (-1,1):
            b.box(xx+j*2.33,-1.36,28.53,.79,1.81,35.62,porcelain)
        for j in range(10): b.box(xx,-1.95,12.16+3.39*j,3.86,.22,.13,porcelain)
        b.box(xx,4.7,46.07,11.71,13.22,2.32,porcelain)
        b.box(xx,4.7,47.29,10.73,12.11,.32,cap)
    w=orient(b,2,(520,341),(781,390))
    b.box(0,-3.91,5.81,15.44,9.05,11.69,plinth)
    b.box(0,-8.72,3.86,12.55,1.04,7.68,glass2)
    b.box(0,-10.29,6.72,16.76,5.44,.71,rose)
    for xx in stations(0,14.11,5): b.box(xx,-12.62,3.48,.39,.39,6.83,wall)
    b.flat(0,-20.7,.094,57,22.6,asphalt)
    occupied(b,0,-17.7,57,31.9)
    for xx in stations(0,41,16): b.flat(xx,-20.7,.128,.078,11,line)
    for j in (-1,1): b.flat(0,-20.7+5.49*j,.131,38.54,.074,line)
    rowhouse(b,2,(753,277),(890,302),9.44,2,'white',wall,brick)
    rowhouse(b,2,(826,385),(875,300),9.1,2,'white',wall,brick)
    # Existing green hardcourt at east boundary.
    w=orient(b,2,(676,552),(758,431))
    b.flat(0,0,.107,w,24.69,sport)
    occupied(b,0,0,w,24.69)
    return b.finish()

def build():
    global pale,sand,grey,slate,ochre,porcelain,graphite,cap,smoke,teal,bluecap,lemon,azure,rose,sport,factory
    global rng,stems,keepout,ground
    rng=random.Random(12497)
    stems=[]
    keepout=[]
    ground=0
    pale=mat('致远街 · 浅米面砖','c4b291',noise='eadfc8',scale=1.44,bump=.009)
    sand=mat('修正路 · 浅黄砂浆','b29369',noise='e9d4a1',scale=1.62,bump=.011)
    grey=mat('锅炉房 · 水泥','7c7874',noise='bdb8b1',scale=1.9,bump=.024)
    slate=mat('北区 · 磨砂深灰砖','60676d',noise='858888',scale=2.7,bump=.013)
    ochre=mat('北区 · 粉陶面砖','a54f3b',noise='c47760',scale=3.11,bump=.011)
    porcelain=mat('致远街 · 外墙粉刷','d8d8d2',noise='f8f7f0',scale=.82,bump=.009)
    graphite=mat('北区 · 沥青瓦','303236',.76,0,'53545a',2.43,.009)
    cap=mat('北区 · 灰色卷材','898782',.78,0,'c9c7be',1.45,.018)
    smoke=mat('北区 · 烟灰玻璃','738694',.23,.29)
    teal=mat('北区 · 玻璃','2d6069',.2,.44)
    bluecap=mat('北区 · 蓝色金属瓦','2f4662',.47,.19,'5d708a',1.96,.004)
    lemon=mat('黄色涂料','d0a620',noise='f3d065',scale=2.3)
    azure=mat('蓝色场地胶','568398')
    rose=mat('北部高楼 · 浅桃砂岩','b29485',noise='ddc7b8',scale=1.7)
    sport=mat('北部球场地胶','265f5b',noise='52837e',scale=1.7)
    factory=mat('厂房旧砖','874f47',noise='bd8278',scale=2.3,bump=.015)
    results=[f() for f in (utilities,boiler,zhiyuan,school,services)]
    plantings(0,[(142,234),(283,26),(912,171),(890,333),(1049,399),(1010,469),(443,367),(148,286)],225,9.26)
    plantings(1,[(163,259),(196,121),(557,86),(717,191),(831,201),(241,526)],185,10.3)
    plantings(1,[(401,558),(741,300),(1008,454),(960,635),(743,610),(636,688)],166,10.15)
    plantings(2,[(606,198),(715,12),(1360,95),(1257,324),(950,266)],184,9.15)
    plantings(2,[(254,169),(499,209),(385,419),(205,301)],57,10.54)
    plantings(2,[(540,215),(880,272),(707,591),(411,438)],155,10.41)
    return results
