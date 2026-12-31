import gzip,json,numpy as np,cv2,base64
from scipy.spatial import cKDTree,distance
cv2.setNumThreads(1)
meta=json.load(open('mesh.json')); plants=np.array(json.load(open('lotus.json')))
D=distance.cdist(plants[:,:2],plants[:,:2])-plants[:,2,None]-plants[:,2];np.fill_diagonal(D,np.inf)
print('plants, flowers, leaves, minimum pair gap, minimum bank gap',len(plants),sum(plants[:,3]),sum(1-plants[:,3]),D.min(),plants[:,4].min());assert D.min()>.035
tree=cKDTree(plants[:,:2]);seen=set()
def check(p,name):
 d,i=tree.query(p[:,:2],8)
 e=d-plants[i,2];k=e.argmin(axis=1);n=np.arange(len(k))
 seen.update(i[n,k]);print(name,len(p),e[n,k].max());assert e[n,k].max()<.001
with gzip.open('mesh.gz') as f:
 for name,*_ in meta:
  nv,ni=map(int,np.frombuffer(f.read(8),'<u4'))
  v=f.read(nv*12);f.read(ni*4)
  if name.startswith(('树叶','荷叶','菡萏')): f.read(2*nv)
  if name.startswith(('荷叶','荷梗','花蕊','莲蓬')):check(np.frombuffer(v,'<i4').reshape(-1,3).cumsum(0)/8000,name)
 assert not f.read()
petals=json.load(open('petal.json'))
for n,v in petals.items():
 p=np.frombuffer(base64.b64decode(v),'<f4').reshape(-1,3).copy()
 d,i=tree.query(p[:,:2],8);idx=i[np.arange(len(i)),(d-plants[i,2]).argmin(1)]
 offset=p[:,:2]-plants[idx,:2];r=plants[idx,2];length=np.linalg.norm(offset,axis=1)
 edge=length-.89*r
 sel=edge>0
 # Roll off only new petal tips that would exceed the Blender envelope.
 hit=length>r
 if hit.any():
  p[sel,:2]=plants[idx[sel],:2]+offset[sel]*((.89*r[sel]+.11*r[sel]*np.tanh(edge[sel]/(.11*r[sel])))/length[sel])[:,None]
  petals[n]=base64.b64encode(p.tobytes()).decode()
 check(p,n)
json.dump(petals,open('petal.json','w'),ensure_ascii=False)
print(len(seen),'envelopes verified');assert len(seen)==len(plants)
T=np.memmap('triangles.bin','<i2','r').reshape(-1,3,3)
rooms=[(-8,-8,16,0),(-44,47,12,3.12),(-51,4,8,3.188),(-51,4,8,-.418)]
S=1024
def shadow(x,y,w,z):
 a=np.zeros((S,S),'uint8');b=a.copy();c=a.copy();i=0
 for name,*_,n in meta:
  t=T[i:i+n];i+=n
  if not name.startswith(('栗壳','乌木','紫檀','枣木','花梨','屏','铜饰','石凳','云石','紫砂','青釉')):continue
  t=t[(abs(t[:,0,0]*.0025-x-w/2)<w*.53)&(abs(t[:,0,1]*.0025-y-w/2)<w*.53)]
  zz=t[:,:,2]*.001-z
  ok=(zz.max(1)>.007)&(zz.min(1)<1.12)&(np.ptp(t[:,:,:2],axis=1).max(1)<1300)
  uv=np.rint((t[ok,:,:2]*.0025-[x,y])*S/w-.5).astype('i')
  for r,h in zip(uv,zz[ok].min(1)):
   cv2.fillConvexPoly(a if h<.085 else b if h<.39 else c,r,255)
 def blur(mask,s):
  return cv2.GaussianBlur(mask,(0,0),s*S/w).astype('f')
 a1=np.maximum(a,b);a2=np.maximum(a1,c)
 mask=blur(a,.012)*.52+blur(a,.047)*.17+blur(a1,.102)*.18+blur(a2,.243)*.253
 print('floor',z,mask.max(),mask.mean())
 return np.clip(mask,0,231).astype('u1')
floor=np.stack([shadow(*r) for r in rooms],-1)
# Waterline distance from intersecting triangle edges, fine stems on a separate channel
W=2048
bank=np.zeros((W,W),'u1');stems=bank.copy()

ranges=np.cumsum([0]+[x[-1] for x in meta]);j=next(i for i,x in enumerate(meta) if x[0]=='荷梗')
def section(t,out):
 z=t[:,:,2];t=t[(z.min(1)<=-1420)&(z.max(1)>-1420)].astype('f')
 if len(t)==0:return
 z=t[:,:,2]+1420;ids=(z>0)!=(np.roll(z,-1,1)>0)
 a=t[ids];b=np.roll(t,-1,1)[ids]
 xy=a[:,:2]+(b-a)[:,:2]*((-1420-a[:,2])/(b[:,2]-a[:,2]))[:,None]
 uv=np.rint((xy*.0025+[76,54])*W/144-.5).astype('i').reshape(-1,2,2)
 for u,v in uv:cv2.line(out,u,v,255)
for a,b in [(0,ranges[j]),(ranges[j+1],len(T))]:
 for i in range(a,b,250000):section(T[i:min(i+250000,b)],bank)
section(T[ranges[j]:ranges[j+1]],stems)
d=cv2.distanceTransform(255-bank,cv2.DIST_L2,5)*144/W
Y,X=np.ogrid[:W,:W];x=(X+.5)*144/W-76;y=(Y+.5)*144/W-54
bed=1.22-.16*np.sin(.73*x+.24*y)-.097*np.sin(.27*x-.64*y)
depth=np.minimum(bed,.049+.957*d)
pond=np.stack([np.rint(depth*160).astype('u1'),cv2.GaussianBlur(stems,(3,3),.51)],-1)
print('water',np.count_nonzero(bank),np.count_nonzero(stems))
with gzip.open('detail.gz','wb',compresslevel=5) as f:f.write(floor.tobytes());f.write(pond.tobytes())
