from pathlib import Path as P
import json,hashlib,gzip,struct
from collections import Counter
scans=json.load(open('scans.json'))
families=Counter()
shapes=set()
with gzip.open('scans.gz') as data:
 for s in scans:
  v=data.read(12*s['nv']);uv=data.read(8*s['nv']);f=data.read(4*s['ni'])
  if not s['crown']:continue
  t=hashlib.sha256(v+uv+f).hexdigest()
  assert t not in shapes
  shapes.add(t)
  matrices=s['matrices'];assert len(set(map(tuple,matrices)))==len(matrices)
  families[s['species']]+=len(matrices)
 assert not data.read()
assert len(shapes)==48 and len(families)==4
print(len(shapes),'unique shoot meshes, instances per crown family',sorted(families.items()))
for f,count in [('climate.gz',160*160*48*4*5+2048**2),('light.gz',320*320*96*2),('detail.gz',1024**2*4+2048**2*2)]:
 size=len(gzip.open(f).read())
 print(f,size)
 assert count==size
for f in ['main','west','interiors','all']:
 a=P('qa/'+f+'.log').read_text().splitlines()
 assert len(a)==1 and a[0].split()[0]==a[0].split()[1],f
for f in ['main','west','cabin','study']:
 s=P('qa/'+f+'.txt').read_text()
 assert 'errors: 0' in s and 'both stairs connected' in s
print('geometry and route checks OK')
from PIL import Image
for p in P('shots').glob('view*.jpg'):
 with Image.open(p) as im:assert im.size==(960,660),p
assert len(list(P('shots').glob('view*.jpg')))==28
print('28 realtime shots OK')
