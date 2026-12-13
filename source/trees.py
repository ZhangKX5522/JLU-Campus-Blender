from core import *
pool={};palettes={}
def palette(k):
 if k in palettes:return palettes[k]
 pal=[['253617','435e24','537827','71963b','a0b947'],['192e19','2b4a28','456629','62843b','84a24f'],['1b3116','354b1a','5b7329','81963e','a7b451'],['15281f','273d24','305420','506b32','769245'],['3c2026','683539','7d3232','935042','b45e47'],['344027','465825','677c2d','899a41','b3bb6a']][k%6]
 mats=[]
 for x in pal:
  m=mat('叶脉 · '+x,x,.68);t=m.node_tree;p=t.nodes.get('Principled BSDF')
  mix=node(t,'ShaderNodeMixShader',345,172);mix.inputs[0].default_value=.19
  trans=node(t,'ShaderNodeBsdfTranslucent',18,367);trans.inputs[0].default_value=tuple(min(v*1.38,1.) for v in color(x))
  t.links.new(p.outputs[0],mix.inputs[1]);t.links.new(trans.outputs[0],mix.inputs[2]);out=t.nodes.get('Material Output');out.location=(608,230);t.links.new(mix.outputs[0],out.inputs[0])
  obj=node(t,'ShaderNodeObjectInfo',-744,241);r=node(t,'ShaderNodeValToRGB',-459,274)
  for j,v in enumerate([(.74,.78,.68),(1.32,1.15,1.03)]):r.color_ramp.elements[j].color=tuple(t*s for t,s in zip(color(x),v))+(1.,)
  t.links.new(obj.outputs['Random'],r.inputs[0]);t.links.new(r.outputs[0],p.inputs[0]);mats.append(m)
 palettes[k]=mats;return mats

def species(k,lod):
 t=Batch('乔木 · %02d / %d'%(k,lod));mats=palette(k)
 slim=k in [2,7];willow=k==5
 count=(16,22,26)[lod];spread=.62 if slim else 1.19 if willow else 1.
 last=Vector((0.,0.,-.23))
 for j in range(7):
  pt=Vector((.108*sin(j*.92),.14*cos(j*.8),1.16*j+1.03))
  t.tube(last,pt,.203-.024*j,bark,9,.18-.024*j);last=pt
 if lod:
  for j in range(8):
   h=j*.785;t.tube((.087*cos(h),.087*sin(h),.81),(.72*cos(h),.72*sin(h),-.22),.093,bark,6,.161)
 for j in range(count):
  ph=j*2.4+U(-.3,.3);e=j/count
  r=spread*sqrt(1-e**1.6)*U(2.4,3.56);H=4.05+4.91*e+U(-.44,.44)
  start=Vector((.018,.051,1.78+5.0*e));end=Vector((cos(ph)*r,sin(ph)*r,H))
  mid=start.lerp(end,.5)+Vector((U(-.43,.43),U(-.44,.44),-.23))
  t.tube(start,mid,.096,bark,6,.046);t.tube(mid,end,.047,bark,5,.016)
  for ii in range((3,4,5)[lod]):
   p=end+Vector((U(-.89,.91)*spread,U(-.95,.95)*spread,U(-.5,1.1)))
   w=U(.78,1.26)*(.76 if slim else 1.)*(1.14 if lod==0 else 1.)
   t.tube(mid,p,.028,bark,4,.006)
   m0=max(0,min(3,round((H-4)*.31+U(-.49,1.13))))
   # Recessed shade clusters leave gaps at branch tips and crown edge.
   for g in range((2,3,4)[lod]):
    h=U(0,2*pi)
    p2=p+Vector((w*cos(h)*.52,w*sin(h)*.52,U(-.46,.49)*w))
    t.ball(*p2,w*.59,w*.49,w*.47,mats[m0],5,3,.41)
   for l in range((19,44,114)[lod]):
    u=U(-1,1);v=sqrt(1-u*u);ang=U(0,2*pi);f=U(.54,1.18)
    P=p+Vector((cos(ang)*v*w*f,sin(ang)*v*w*.98*f,u*.81*w*f))
    c=U(.076,.148)*(1.95,1.41,1.)[lod];h=U(0,pi*2)
    a=Vector((c*cos(h),c*sin(h),c*U(-.87,.68)));b=Vector((-a.y*.63,a.x*.63,c*U(-.36,.53)))
    col=mats[max(0,min(4,round(m0+.5+u+U(-.78,1.26))))]
    if lod==0:t.face([P-a,P-b,P+a,P+b],col)
    else:
     c0=Vector((0,0,.197*c));t.face([P-a,P-b-c0,P+a,P+c0],col);t.face([P-a,P+c0,P+a,P+b-c0],col)
     if l%3==0:t.face([P,P+a*.66+b,P+b*1.91,P-a*.23+b],col)
   if willow and (ii<2 or lod):
    for it in range(4):
     ln=U(1.6,4.1);ang=ph+U(-.57,.57);u,v=cos(ang),sin(ang);prev=p
     for a in range(1,18):
      q=a/17.;q2=(q**.59)*.88
      Q=p+Vector((u*q2+.062*sin(q*6.7),v*q2,-q*ln))
      if a%3==1:t.tube(prev,Q,.011,bark,3,.008);prev=Q
      B=Vector((u*.041,v*.042,.042));V=Vector((-v*.178*(-1)**a,u*.178*(-1)**a,-.19))
      t.face([Q,Q-B+V*.6,Q+V,Q+B+V*.6],C(mats[1:]))
 src=t.finish(False);mesh=src.data;mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
 bpy.data.objects.remove(src,do_unlink=True);return mesh
def tree(x,y,h=10,k=None,lod=0,z=.02):
 if (abs(x)<44 and y<185) or (72<x<163 and 759<y<831):lod=2
 elif (abs(x)<50 and y<320) or (-25<x<154 and 559<y<810):lod=max(1,lod)
 if k is None:k=random.randrange(4)
 if (k,lod) not in pool:
  r=random.getstate();random.seed(881*k+lod);pool[k,lod]=species(k,lod);random.setstate(r)
 ob=bpy.data.objects.new('树 · %d'%k,pool[(k,lod)]);bpy.context.collection.objects.link(ob);ob.location=(x,y,z);ob.rotation_euler[2]=U(0,6.28);s=h*.1;ob.scale=(s*U(.85,1.15),s*U(.85,1.15),s)
def row(p,q,w=9,h=11,lod=0,k=None):
 for i in range(round(math.dist(p,q)/w)):
  f=(i+.5)*w/math.dist(p,q);tree(p[0]+f*(q[0]-p[0])+U(-.42,.42),p[1]+f*(q[1]-p[1])+U(-.42,.42),h*U(.82,1.15),k,lod)
def grove(x,y,w,d,n,h=11,lod=0):
 for _ in range(n):tree(x+U(-w/2,w/2),y+U(-d/2,d/2),U(.6,1.3)*h,lod=lod)
