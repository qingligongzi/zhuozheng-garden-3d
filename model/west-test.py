import numpy as np,json
from scipy.spatial import cKDTree
a=np.asarray(json.load(open('west-trace.json')))[::3]
T=cKDTree(a[:,:2])
v=np.memmap('triangles.bin',dtype='<i2',mode='r').reshape(-1,3,3)
tags=json.load(open('mesh.json'))
g=np.loadtxt('groups.txt')[:,0].astype(int)
print(len(v),sum(g))
visited=0
minz=1
for i,c in enumerate(g):
    e=v[visited:visited+c];visited+=c
    if not len(e) or e[:,:,2].min()>5350 or e[:,:,2].max()< -200:continue
    f=e[(e[:,:,2].min(1)<5350)&(e[:,:,2].max(1)>-230)].astype('f')*np.array([.0025,.0025,.001])
    if not len(f):continue
    middle=f.mean(1)
    radius=np.linalg.norm(f[:,:,:2]-middle[:,None,:2],axis=2).max(1)
    d,k=T.query(middle[:,:2],distance_upper_bound=max(radius)+.28)
    pick=(d<radius+.261)
    f=f[pick]
    if not len(f):continue
    # Test center and sides of the swept head and body against triangle area
    mark=[]
    for l in range(0,len(a),96):
        h=a[l:l+96]
        aa=f[((f.max(axis=1)[:,:2]>=h.min(axis=0)[:2]-.22)&(f.min(axis=1)[:,:2]<=h.max(axis=0)[:2]+.22)).all(1)]
        if not len(aa):continue
        q,r,t=aa.transpose(1,0,2)
        b=r-q;u=t-q
        n=np.cross(b,u);unit=n/(np.linalg.norm(n,axis=1)[:,None]+1e-14)
        area=np.linalg.norm(n,axis=1)
        for offset in [0,-.38,-.79]:
            m=h[:,None,:]+[0,0,offset]-q
            dist=np.abs(np.sum(m*unit,axis=2))
            I,J=np.nonzero((dist<.186)&(area>1e-8))
            if not len(I):continue
            dv=m[I,J];P=b[J];Q=u[J];N=unit[J]
            s=np.sum(np.cross(dv,Q)*N,1)/area[J]
            w=np.sum(np.cross(P,dv)*N,1)/area[J]
            ok=(s>=0)&(w>=0)&(s+w<=1)
            for t0,t1 in [(P,dv),(Q,dv),(Q-P,dv-P)]:
                k=np.clip(np.sum(t1*t0,1)/(np.sum(t0*t0,1)+1e-16),0,1)
                ok|=np.linalg.norm(t1-k[:,None]*t0,axis=1)<.181
            if ok.any():mark.extend((I[ok]+l).tolist())
    if mark:print(np.round(a[sorted(set(mark))[::3]],2));print(i,tags[i][0] if i<len(tags) else 'instance',np.round(a[min(mark)],2),np.round(a[max(mark)],2),len(set(mark)))
