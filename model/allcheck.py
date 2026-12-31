import json,math,numpy as np
from network import footpaths
paths=footpaths()
seg=[]
for name,w,k,P in paths:
    for a,b in zip(P,P[1:]):
        seg.extend(np.linspace(a,b,int(math.dist(a,b)/.06)+1))
a=np.array(seg)+[0,0,1.5]
exec('from scipy.spatial import cKDTree\nT=cKDTree'+open('clearance.py').read().split('T=cKDTree')[1])
