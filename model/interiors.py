import numpy as np,json
a=np.concatenate([np.asarray(json.load(open(f+'.json')))[::2] for f in ('study','cabin')])
a=np.concatenate([a,np.array([p[:3] for p in json.load(open('poses.json'))[25:] if p[2]>1])])
exec('from scipy.spatial import cKDTree\nT=cKDTree'+open('clearance.py').read().split('T=cKDTree')[1])
