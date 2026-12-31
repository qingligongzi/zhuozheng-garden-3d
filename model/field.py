import gzip,numpy as np,cv2,json
cv2.setNumThreads(1)
src=np.memmap('triangles.bin','<i2','r').reshape(-1,3,3)
S=1152
land=np.zeros((S,S),'u1'); i=0
for name,*_,count in json.load(open('mesh.json')):
 t=src[i:i+count];i+=count
 if not name.startswith(('青石','粉壁','青苔','湖石','铺地','墙脚','栗壳漆')):continue
 t=t[(t[:,:,2].min(1)<(7200 if name.startswith(('青苔','铺地','湖石')) else -840))&(t[:,:,2].max(1)>-1410)]
 for tri in np.rint((t[:,:,:2]*.0025+[76,54])*8-.5).astype('i'):
  cv2.fillConvexPoly(land,tri,255)
# Identify open water via contiguous basins, not distance to unsigned shorelines.
m=cv2.morphologyEx(land,cv2.MORPH_CLOSE,np.ones((3,3),'u1'))
n,labels,stats,_=cv2.connectedComponentsWithStats(255-m)
print('regions',sorted([(k,v[-1]) for k,v in enumerate(stats)],key=lambda v:-v[1])[:12])
print([(p,labels[int(8*(p[1]+54)),int(8*(p[0]+76))]) for p in [(0,0),(0,12),(-30,12),(-17,-10),(37,24)]])
with open('reflectance.bin','rb') as f:
 vox=f.read(144*144*24*4)
 blockers=np.minimum(1,np.fromfile(f,'f').reshape(576,576))
def smooth(x,s):return cv2.GaussianBlur(x,(0,0),s)
obstacle=smooth(blockers,2.2)
shelter=np.maximum.reduce([np.roll(obstacle,(round(.4*d),d),(0,1))*np.exp(-d*.046) for d in range(0,44,3)])
openWater=((stats[labels,-1]>310)&(labels!=0)&(labels!=labels[0,0])).astype('f')
exposure=np.clip(1-1.4*smooth(shelter.astype('f'),2.6),.23,1)
fields=np.stack([smooth(openWater,1.2),cv2.resize(exposure,(S,S)),cv2.resize(np.clip(.5+np.gradient(shelter,axis=0)*3,0,1),(S,S)),smooth(openWater,6)],-1)
with gzip.open('field.gz','wb') as f:f.write(vox);f.write(np.rint(fields*255).astype('u1').tobytes())
cv2.imwrite('field.png',cv2.resize((fields[::-1,:,:3]*255).astype('u1'),(424,424)))
