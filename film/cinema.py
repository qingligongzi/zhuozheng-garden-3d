from pathlib import Path
import os,sys,math,subprocess,time,json,gzip,io,base64,re,ctypes
import numpy as np
from PIL import Image
import moderngl as gl
C=gl.create_standalone_context(backend='egl',require=430)
print(C.info['GL_RENDERER'],flush=True)
assert 'T4' in C.info['GL_RENDERER'] or 'NVIDIA' in C.info['GL_VENDOR']
C.enable(gl.PROGRAM_POINT_SIZE)
lib=ctypes.CDLL('libGL.so.1')
def tex2(sz,n,data,mip=False):
 t=C.texture(sz,n,data,alignment=1)
 if mip:
  t.build_mipmaps()
  t.anisotropy=8
 else:t.repeat_x=t.repeat_y=False
 return t
def tex3(sz,n,data):
 t=C.texture3d(sz,n,data,alignment=1)
 t.repeat_x=t.repeat_y=t.repeat_z=False
 return t
def buf(key):return gzip.open(key+'.gz','rb').read()
def loadImages():
 mats={}
 for name,uri in json.loads(Path('.packed-materials.json').read_text()).items():
  im=Image.open(io.BytesIO(base64.b64decode(uri.split(',')[1]))).convert('RGBA').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
  mats[name]=tex2(im.size,4,im.tobytes(),True)
 return mats
maps=loadImages()
detail=buf('detail');field=buf('field');b=144*144*24*4
v=buf('climate');n=160*160*48*4
vol=[tex3((160,160,48),4,v[j*n:(j+1)*n]) for j in range(5)]
default=tex2((1,1),4,b'\x00'*4)
tex=dict(sky=tex3((320,320,96),2,buf('light')),bounced=vol[0],terrain=tex2((1152,1152),4,field[b:]),cells=tex3((144,144,24),4,field[:b]),roofMap=tex2((2048,2048),1,v[5*n:]),furnitureMap=tex2((1024,1024),4,detail[:4194304]),pondMap=tex2((2048,2048),2,detail[4194304:]),floorTexture=default)
tex['roofMap'].filter=(gl.NEAREST,gl.NEAREST)
D=json.loads(Path('d.json').read_text())
data=np.memmap('d.bin','u1','r')
bufs={}
def buffer(i):
 if i not in bufs:
  start,l,_,_=D['attributes'][i];bufs[i]=C.buffer(data[start:start+l].tobytes())
 return bufs[i]
def norm(a):return a/np.linalg.norm(a)
def view(p,f,up=(0,0,1)):
 f=norm(np.array(f));right=norm(np.cross(f,up))
 m=np.eye(4);m[:3,:3]=np.stack([right,np.cross(right,f),-f]);m[:3,3]=-m[:3,:3]@p
 return m
def frustum(vp,spheres):
 m=vp[3]+np.concatenate((vp[:3],-vp[:3]))
 a=spheres[:,:3]@m[:,:3].T+m[:,3]
 return (a>=-np.linalg.norm(m[:,:3],axis=1)*(spheres[:,3:]+.62)).all(1)
def shader(src,frag,flags={}):
 head='#version 450 core\n#define texture2D texture\n'
 head+=''.join('#define %s %s\n'%(k,v) for k,v in flags.items())
 head+='uniform vec3 cameraPosition;\nuniform mat4 projectionMatrix,viewMatrix;\n'
 if frag:head+='#define varying in\nlayout(location=0) out vec4 outPixel;\n#define gl_FragColor outPixel\n'
 else:head+='#define attribute in\n#define varying out\nin vec3 position,normal;in vec2 uv;\n'+('in mat4 instanceMatrix;\n' if 'SCAN' in flags else '')
 return head+re.sub(r'precision highp sampler3D;|\bhighp\b','',src)
programs={}
def program(i,shade):
 flags,vs,fs,params=D['materials'][i]
 key=(str(flags),vs,fs,shade)
 if key in programs:return programs[key]
 frag=D['shaders'][fs]
 if shade:frag='varying vec2 scanned;uniform sampler2D paint;void main(){if(texture2D(paint,scanned).a<.415)discard;}' if 'SCAN' in flags and 'ROCK' not in flags else 'void main(){}'
 p=C.program(vertex_shader=shader(D['shaders'][vs],False,flags),fragment_shader=shader(frag,True,flags))
 programs[key]=p;return p
def assign(p,u,params={}):
 unit=0
 for key in p:
  if not isinstance(p[key],gl.Uniform):continue
  val=params.get(key,u.get(key,tex.get(key)))
  if isinstance(val,str):val=maps[val]
  if key in ['paint','relief','env','fracture'] and val is None:val=default
  if val is None:continue
  if isinstance(val,np.ndarray):p[key].write(val.T.astype('f').tobytes())
  elif hasattr(val,'use'):val.use(unit);p[key].value=unit;unit+=1
  elif isinstance(val,list):p[key].value=tuple(val)
  else:p[key].value=val
# Groups of instanced branches, leaves and lake stones.
rows=[]; groups={}
for obj in D['objects']:
 if obj['matrices']<0:rows.append(obj);continue
 groups.setdefault((obj['m'],obj['g']),[]).append(obj)
def makeVAO(obj,shade):
 p=program(obj['m'],shade)
 attrs,index,s=D['geos'][obj['g']]
 spec=[(buffer(i),str(D['attributes'][i][3])+'f',k) for k,i in attrs.items() if k in p]
 if 'instanceMatrix' in p:spec.append((obj['stream'],'16f /i','instanceMatrix'))
 return C.vertex_array(p,spec,buffer(index) if index!=-1 else None,index_element_size=D['attributes'][index][2] if index!=-1 else 4)
for (mat,g),objects in groups.items():
 x=objects[0].copy();ms=[];ever=[]
 for ob in objects:
  a,l,_,_=D['attributes'][ob['matrices']];ms.append(data[a:a+l].view('f').reshape(-1,16))
  ever+=ob.get('ever',[True]*len(ms[-1]))
 ms=np.concatenate(ms);cs=np.array(D['geos'][g][2])
 m=ms.reshape(-1,4,4)[:,:3,:3]
 center=np.einsum('j,ijk->ik',cs[:3],m)+ms[:,12:15]
 radius=np.linalg.norm(m,axis=2).max(1)*cs[3]
 x.update(stream=C.buffer(reserve=ms.nbytes,dynamic=True),static=ms,spheres=np.column_stack((center,radius)),evergreen=np.array(ever,dtype=bool),counts=[-1]*7)
 rows.append(x)
rows.sort(key=lambda a:({'opaque':0,'water':1,'sky':2,'snow':3}[a['type']],a['m']))
spheres=np.array([D['geos'][o['g']][2] for o in rows])
for o in rows:
 o['normal']=makeVAO(o,False)
 if o['type']=='opaque' and not o.get('noSun'):o['shadow']=makeVAO(o,True)
print('programs',len(programs),'meshes',len(rows),flush=True)
def draw(target,vp,u,k,kind):
 target.use();target.clear(.45,.57,.68,1)
 C.enable_only(gl.DEPTH_TEST|gl.PROGRAM_POINT_SIZE)
 C.depth_func='<='
 shadow=kind=='shadow';current=-1;mask=frustum(vp,spheres)
 for j,o in enumerate(rows):
  typ=o['type'];num=o['counts'][k]
  if not num or (shadow and 'shadow' not in o) or (kind=='reflect' and typ in ('snow','water')):continue
  cnt=1
  if o['matrices']>=0:
   valid=frustum(vp,o['spheres'])
   if k==4:valid&=o['evergreen']
   cnt=int(valid.sum())
   if cnt==0:continue
   o['stream'].write(o['static'][valid].tobytes())
  elif not mask[j] and typ not in ['sky','snow']:continue
  i=o['m']
  if current!=i:
   current=i;pr=program(i,shadow)
   assign(pr,u,{key:v for key,v in D['materials'][i][3].items() if key!='gain'})
   if kind=='main' and 'SCAN' in D['materials'][i][0] and 'ROCK' not in D['materials'][i][0]:lib.glEnable(0x809E)
   else:lib.glDisable(0x809E)
  if typ=='snow':
   C.enable(gl.BLEND);C.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
  o['shadow' if shadow else 'normal'].render(gl.POINTS if typ=='snow' else gl.TRIANGLES,vertices=num,instances=cnt)
 lib.glDisable(0x809E)
def depth(name,size):
 tex[name]=C.depth_texture((size,size));d=tex[name];d.compare_func='<=';d.repeat_x=d.repeat_y=False
 return C.framebuffer(depth_attachment=d)
shadow=depth('sunlightMap',4096);near=depth('nearShade',1536)
def project(p,sun,rad):
 m=view(p+sun*96,-sun)
 return np.diag([1/rad,1/rad,-1/96,1])@m+np.diag([0,0,0,0])+np.array([[0,0,0,0],[0,0,0,0],[0,0,0,-1],[0,0,0,0]])
def target(sz,depth=False):
 t=C.texture(sz,4);t.repeat_x=t.repeat_y=False
 return C.framebuffer([t],C.depth_renderbuffer(sz) if depth else None),t
source,tex['sourceMap']=target((576,432))
gi=[target((576,432)) for _ in range(2)]
def full(s):
 p=C.program(vertex_shader='#version 450 core\nvoid main(){gl_Position=vec4((gl_VertexID==1)?3.:-1.,(gl_VertexID==2)?3.:-1.,0.,1.);}',fragment_shader=shader(s,True))
 return p,C.vertex_array(p,[])
gip=[full(s) for s in D['gip']]
def lighting(i,u):
 tex['previous']=gi[1-i%2][1];tex['gardenGI']=gi[i%2][1]
 C.enable_only(0);u['memory']=0 if i==0 else .73
 for (p,v),t in zip(gip,[source,gi[i%2][0]]):
  t.use();assign(p,u);v.render(vertices=3)
# x,y,height, azimuth, elevation, lens in mm 
shots=[
(1,[49.21,24.49,1.38,-87,-3,22],[47.65,25.42,1.46,-91,0,23]),
(1,[12.26,6.65,1.13,52,1,22],[15.24,7.31,1.08,71,0,24]),
(2,[-1.02,6.50,1.40,2,-3,21],[1.17,7.30,1.22,14,-10,23]),
(2,[4.23,7.96,.49,-34,-19,39],[3.49,8.18,.32,-25,-17,44]),
(3,[-26.93,22.4,1.16,-144,6,25],[-25.31,21.44,1.08,-137,5,29]),
(3,[-22.6,1.64,1.18,160,2,22],[-20.47,1.1,1.03,176,1,23]),
(4,[-24.02,30.54,1.09,-110,10,22],[-23.73,32.1,1.19,-98,9,23]),
(4,[-47.24,31.53,1.52,24,7,30],[-45.61,32.61,1.43,16,7,34]),
(3,[30.91,34.7,2.14,-46,14,21],[32.4,35.65,2.32,-35,18,24]),
(4,[.6,7.23,1.25,-7,3,23],[1.63,6.94,1.31,12,1,24]),
(1,[-.98,-3.27,1.33,33,-5,21],[-.21,-2.11,1.46,15,0,22]),
(2,[-33.95,29.01,1.11,113,3,24],[-35.04,30.51,1.26,124,4,24]),
]

mode=sys.argv[1] if len(sys.argv)>1 else 'preview'
W,H=(640,360) if mode=='preview' else (1920,1080)
size=W,H
mir,tex['reflected']=target((W*3//4,H*3//4),True)
main=C.framebuffer([C.renderbuffer(size,4,samples=4)],C.depth_renderbuffer(size,samples=4))
resolved,tx=target(size)
AUX,aux=target(size)
BLEND,img=target(size)
mixP,mixV=full('uniform sampler2D first,second;void main(){ivec2 u=ivec2(gl_FragCoord.xy);gl_FragColor=vec4(mix(texelFetch(first,u,0).rgb,texelFetch(second,u,0).rgb,.5),1.);}')
def camera(a):
 x,y,z,theta,pitch,mm=a
 theta,pitch=np.deg2rad([theta,pitch])
 f=np.array([np.sin(theta)*np.cos(pitch),np.cos(theta)*np.cos(pitch),np.sin(pitch)])
 p=np.array([x,y,z])
 proj=np.array([[mm/18,0,0,0],[0,mm/18*W/H,0,0],[0,0,-1.001216,-.22614],[0,0,-1,0]])
 reflect=p.copy();reflect[2]=-2.84-z
 m=view(reflect,f*[1,1,-1],(0,0,-1))
 return p,view(p,f),proj,reflect,m
def sample(idx,j,N,sub):
 k,A,B=shots[idx]
 a=(j+.5+.135*sub)/N
 a=.53*a+.47*(3.-2.*a)*a*a
 X=np.array(A)*(1.-a)+np.array(B)*a
 t=6.72+idx*2.97+5.5*(j+.5+.135*sub)/N
 p,v,proj,refl,m=camera(X)
 proj[0,2]+=sub*.36/W;proj[1,2]+=sub*.22/H
 u=D['envs'][k].copy();s=np.array(u['sunVector'])
 tex['solarGI']=vol[u['solar']]
 gvp=project(np.array([-4.,18.,1.92]),s,78)
 center=np.array(A[:3])*.5+np.array(B[:3])*.5
 angle=np.deg2rad((A[3]+B[3])*.5)
 center+=np.array([np.sin(angle),np.cos(angle),0.])*7
 lvp=project(center,s,18)
 u.update(gain=1.12,windGain=.88,shadeVP=gvp,nearVP=lvp,breezeTime=t,clock=t,patchOn=1,projector=proj@m,projectionMatrix=gvp,viewMatrix=np.eye(4),cameraPosition=list(p))
 if j==0 and sub<=0:draw(shadow,gvp,u,k,'shadow')
 u['projectionMatrix']=lvp
 if sub<=0:draw(near,lvp,u,k,'shadow')
 if sub<=0:lighting(j,u)
 u.update(projectionMatrix=proj,captureLinear=1,viewMatrix=m,cameraPosition=list(refl))
 draw(mir,proj@m,u,k,'reflect')
 u.update(captureLinear=0,viewMatrix=v,cameraPosition=list(p))
 draw(main,proj@v,u,k,'main')
 C.copy_framebuffer(resolved if sub<=0 else AUX,main)
def frame(idx,j,N):
 if mode=='preview':
  sample(idx,j,N,0);return resolved.read(components=3,alignment=1)
 sample(idx,j,N,-1);sample(idx,j,N,1)
 BLEND.use();C.enable_only(0);assign(mixP,dict(first=tx,second=aux));mixV.render(vertices=3)
 return BLEND.read(components=3,alignment=1)
def still(raw):return Image.frombytes('RGB',size,raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
if mode=='preview':
 sheet=Image.new('RGB',(3*416,len(shots)*234))
 for i in range(len(shots)):
  for j in range(3):
   im=still(frame(i,j,3))
   sheet.paste(im.resize((416,234),Image.Resampling.LANCZOS),(j*416,i*234))
   if j==1:im.save(f'test{i}.jpg',quality=94)
  print('preview',i,C.error,flush=True)
 sheet.save('rush.jpg',quality=91)
else:
 for idx in ([0,1,10,2,3,4,5,6,9,7] if mode=='all' else map(int,sys.argv[1:])):
  timer=time.time()
  frames=132
  fn=f'view{idx}.mp4'
  cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-s','1920x1080','-r','24','-pix_fmt','rgb24','-i','-','-an','-vf','vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','hevc_nvenc','-preset','p5','-rc','vbr','-cq','18','-tag:v','hvc1','-b:v','6800k','-maxrate','8600k','-bufsize','12M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',fn]
  proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
  for i in range(frames):
   data1=frame(idx,i,frames)
   if i==63:still(data1).resize((448,252)).save('proof%d.jpg'%idx,quality=93)
   proc.stdin.write(data1)
   if i%40==0:print(idx,i,round(time.time()-timer,2),C.error,flush=True)
  proc.stdin.close();assert proc.wait()==0
  print('DONE',idx,Path(fn).stat().st_size,round(time.time()-timer,1),flush=True)
