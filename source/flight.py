"""One spline. One full frame rectilinear lens. No transitions or constraints."""
from core import *
from east import world
FPS=24
# t seconds, x y z metres, heading (+Y to +X), depression, focal length, roll
def E(t,u,v,z,heading,down,lens,bank):
 return [t,*world(u,v,z),heading,down,lens,bank]
keys=[
[0,-.8,-38.5,6.1,.6,-.6,22,0],
[2.5,0,-5.6,4.45,0,-1,25,0],
[4.6,0,20,5.6,0,1,25,0],
[6.4,0,49,10.5,0,-1,23,0],
[8.7,1,89,16.9,1,-2.85,25,0],
[10.1,1.7,115,22.1,0,2,27,0],
[11.35,0,143,37,-3,11,22,-1],
[13.45,-19,211,88,-15,32,18.7,-3],
[15.8,-82,327,119,-27,25,20,-2],
[18.6,-171,456,121,-28,22,23,0],
[20.8,-251,552,105,-21,27,22,2],
[22.8,-305,633,93,-5,36,20,3],
[24.8,-335,695,94,34,45,19,4],
[26.8,-290,769,87,84,32,21,2],
[29.3,-180,771,69,104,17,24,0],
[31.8,-69,729,45,102,9,26,-1],
[34,12,706,25,99,5,27,-1],
[35.75,48,716,17.5,87,3.5,26,-2],
[37.8,72,751,16.7,51,6,23,-2],
[39.9,91,791,26,34,15,21,0],
[42.1,110,842,61,19,31,20,-2.6],
[44.6,120,919,92,-21,26,21,-3.1],
[47.2,78,1001,108,-62,22,24,-2.3],
[50,-22,1082,103,-99,22,25,0],
[53,-153,1097,82,-133,17,27,-1],
[55.7,-251,1048,62,-147,16,27,1],
[58.3,-327,971,65,-127,14,24,3.5],
[60.9,-408,925,84,-81,18,22,2],
[63.6,-487,912,90,-43,20,24,1],
[66.4,-542,947,86,-28,20,25,-1],
[69.1,-605,1030,89,-48,23,23,-3],
[71.7,-681,1065,85,-103,20,22,-3],
[74.15,-755,1016,73,-137,18,24,-1],
[76.8,-794,926,69,-146,16,27,-1],
[79.3,-815,859,72,-125,21,25,2],
E(82,-237,52,83,-80,24,22,3),
E(84.9,-174,36,76,-19,20,22,3),
E(87.7,-102,17,65,24,17,26,1.6),
E(90.5,-33,-3,62,46,16,28,1),
E(93.5,42,-5,67,43,14,28,-1),
E(96,93,-7,69,31,13,24,-1),
E(98.5,128,-12,64,7,12,24,-2),
E(101,134,-34,59,-33,11,24,-2),
E(103.5,107,-58,52,-77,10,26,-3),
E(106,58,-71,41,-124,7,25,-2),
E(108.6,6,-66,34,-149,5,27,-1),
E(111.2,-33,-54,27,-131,8,26,2),
E(113.4,-58,-31,21,-89,12,27,3),
E(116,-61,1,17,-54,11,28,2),
E(119,-34,9,15,-42,13,26,0),
E(122,20,4,18,-52,9,24,0),
E(125,110,-4,29,-60,11,25,-.5),
E(128,211,-14,46,-72,14,25,-1),
E(131,302,-31,53,-95,18,22,-2),
E(133.8,375,-47,50,-134,21,22,-3),
E(136.4,418,-43,37,-177,19,23,-2),
E(139.3,429,-18,26,-216,13,24,-1),
E(142.5,417,-1,17,-235,9,25,0),
E(145.5,408,2,13,-239,7,23,0),
E(149,414,1,16,-237,6,22,0),
E(153,430,0,25,-237,6,22,0),
E(156,436,0,28,-237,6,22,0)]
markers=[(0,'硅谷大街 · 西北门'),(5,'校名石'),(8,'风中旗帜'),(11,'鼎新楼'),(15,'鼎新广场'),(21,'中心田径场'),(29,'清湖'),(32,'宋治平体育馆'),(38,'敬信楼'),(46,'南苑公寓'),(52,'日新楼'),(58,'吕振羽楼 · 逸夫图书馆'),(61,'法学楼'),(63,'匡亚明楼'),(68,'王湘浩楼'),(76,'逸夫教学楼'),(87,'中心图书馆'),(92,'第三教学楼'),(96,'东荣大厦'),(103,'东区湖畔'),(108,'唐敖庆楼'),(115,'五月花广场'),(123,'林荫道'),(131,'东门与前进大街'),(141,'东门回望')]
def timing(t):
 # Stretch the first rising turn, then return gradually to the musical timebase.
 return float(np.interp(t,[0,10.1,13.45,22.8,26.8,34,42,60,79,90,103.5,156],[0,10.1,14.05,25.5,30.0,38.0,45.8,63.,81.,91.,103.5,156]))
def trajectory():
 arr=np.array(keys,float);T=np.array([timing(t) for t in arr[:,0]]);v=arr[:,1:];l=np.diff(T);d=np.diff(v,axis=0)/l[:,None]
 M=np.eye(len(T));B=np.zeros_like(v)
 for i in range(1,len(T)-1):
  M[i,i-1:i+2]=(l[i-1],2*(l[i-1]+l[i]),l[i]);B[i]=6*(d[i]-d[i-1])
 M[-1,-2:]=[l[-1],2*l[-1]];B[-1]=-6*d[-1]
 C=np.linalg.solve(M,B)
 times=np.arange(-1,int(T[-1])*FPS+2)/FPS
 idx=np.clip(np.searchsorted(T,times)-1,0,len(l)-1);P=l[idx,None]
 u=(times[:,None]-T[idx,None])/P;w=1.-u
 vals=w*v[idx]+u*v[idx+1]+P**2/6*((w**3-w)*C[idx]+(u**3-u)*C[idx+1])
 return vals
def build():
 S.render.fps=FPS;S.frame_start=1;S.frame_end=keys[-1][0]*FPS
 c=bpy.data.cameras.new('全画幅 · 连续航拍');c.clip_start=.14;c.clip_end=5200;c.sensor_width=36
 cam=bpy.data.objects.new('夏日吉大 · 一镜到底',c);S.camera=cam;bpy.context.collection.objects.link(cam)
 cam.rotation_mode='QUATERNION';a=trajectory()
 for i,(x,y,z,yaw,down,lens,bank) in enumerate(a):
  cam.location=(x,y,z);c.lens=lens
  M=Matrix.Rotation(D(-yaw),3,'Z')@Matrix.Rotation(D(90-down),3,'X')@Matrix.Rotation(D(bank),3,'Z')
  q=M.to_quaternion();q.make_compatible(cam.rotation_quaternion);cam.rotation_quaternion=q
  cam.keyframe_insert('location',frame=i);cam.keyframe_insert('rotation_quaternion',frame=i);c.keyframe_insert('lens',frame=i)
 for t,n in markers:S.timeline_markers.new(n,frame=round(timing(t)*FPS)+1)
 S.frame_set(1)
 np.savetxt(R+'/docs/camera.csv',np.column_stack([np.arange(1,len(a)-2),np.arange(len(a)-3)/FPS,a[1:-2]]),delimiter=',',header='frame,seconds,x,y,z,yaw,down,lens,bank',comments='',fmt='%.6f')
 return a[1:-2]
