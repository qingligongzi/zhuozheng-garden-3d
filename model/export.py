import bpy,os,sys,numpy as np,json,gzip
from collections import defaultdict
if not bpy.app.background: raise RuntimeError('Run with Blender in background mode.')
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('Zhongyuan.blend'),load_ui=False)
s=bpy.context.scene
assert all(x.packed_file for x in bpy.data.images if x.filepath)
def pack(x):
    return np.rint(x*8000).astype("<i4")
radial=defaultdict(list);A=defaultdict(list);materials={};rng=np.random.default_rng(82)
def world_coords(arr, obj):
    matrix=np.array(obj.matrix_world,dtype=np.float64)
    basis=matrix[:3,:3]
    if np.array_equal(basis,np.diag(np.diag(basis))) and not np.any(matrix[:3,3]):
        return arr.reshape(-1,3)*np.diag(basis).astype(np.float32)
    return arr.reshape(-1,3)@basis.T+matrix[:3,3]
# Preserve sub-millimetre detail on the curved petals during close-focus photography.
def blossomSurfaces():
    samples=defaultdict(list)
    for o in s.objects:
        if o.type!='MESH' or not o.active_material or not o.active_material.name.startswith('菡萏'):continue
        co=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',co)
        ps=world_coords(co,o).reshape((-1,15,11,3))
        for p in ps:
            # Slight curl along each rim. Use position to preserve deterministic variation.
            seed=float(np.sin(np.dot(p[-1,5],[71.1,47.9,191.7]))*14.)
            t,w=np.meshgrid(np.linspace(0,1,15),np.linspace(-1,1,11),indexing='ij')
            tip=p[-1,5]-p[0,5]
            ud=p[7,10]-p[7,0];ud/=np.linalg.norm(ud)
            nn=np.cross(tip,ud);nn/=np.linalg.norm(nn)
            y=np.sin(np.pi*t)**.71
            p+=.0032*y[:,:,None]*np.sin(5*w+seed+t*3)[:,:,None]*nn
            p+=((.0042*np.sin(12*t+seed+w*3)+.0026*np.cos(t*21+seed+4*w))*y*w*w)[:,:,None]*nn
            p+=.0073*(np.sin(seed+3.2*t)*t**2)[:,:,None]*ud
            p+=.011*((.5+np.sin(seed))*t**2)[:,:,None]*nn
            p+=.13*np.sin(seed)*t[:,:,None]*tip
            for axis in [0,1]:
                a=np.moveaxis(p,axis,0)
                # Cubic uniform B-spline with retained boundary points.
                u=np.concatenate([2*a[:1]-a[1:2],a,2*a[-1:]-a[-2:-1]])
                grid=np.empty((2*len(a)-1,*a.shape[1:]),'f')
                grid[::2]=(u[:-2]+6*a+u[2:])/8
                grid[1::2]=(a[:-1]+a[1:])/2
                p=np.moveaxis(grid,0,axis)
            samples[o.active_material.name].append(p.copy())
    out={}
    import base64
    for name,plants in samples.items():
        out[name]=base64.b64encode(np.array(plants,dtype='<f4').tobytes()).decode()
    json.dump(out,open('petal.json','w'),ensure_ascii=False)
blossomSurfaces()

scans={};blocks=[];indirect=[]
def reflect(name,count):
    color=next((color for k,color in [
        ('紫檀',(.083,.043,.024)),('花梨',(.18,.074,.043)),('宣纸',(.68,.62,.45)),('白瓷',(.59,.57,.51)),('荷梗',(.06,.12,.021)),('粉壁',(.67,.624,.517)),('墙脚',(.323,.318,.274)),('古树',(.093,.066,.043)),('树叶',(.071,.141,.028)),('荷叶',(.059,.124,.043)),('栗壳',(.181,.041,.018)),('乌木',(.047,.032,.024)),('青瓦',(.039,.043,.047)),('湖石',(.095,.098,.071)),('rock',(.116,.111,.079)),('实物',(.063,.137,.023)),('铺地',(.212,.189,.149))] if k in name),(.132,.116,.093))
    indirect.append((count,*color))
for o in s.objects:
    if o.type!='MESH' or o.hide_render:continue
    if not o.data.materials or not o.data.materials[0]: continue
    m=o.data.materials[0];n=m.name;tag=o.users_collection[0].name[:2]
    idx=int(tag) if tag.isdigit() else 0
    if n.startswith(('清玻璃','碧水','水底')):continue
    if idx in [37,38]:
        mesh=o.data;key=n.split(' · ')[1]
        # Web LOD for repeated scanned stone. Cycles source remains untouched.
        if key.startswith('rock') and mesh.name not in scans:
            mod=o.modifiers.new('Orbit','DECIMATE');mod.ratio=.524
            ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            temp=ev.to_mesh()
        else:temp=None
        if mesh.name not in scans:
            original=mesh
            if temp:mesh=temp
            v=np.empty(len(mesh.vertices)*3,'f');mesh.vertices.foreach_get('co',v)
            uv=np.empty((len(mesh.vertices),2),'f')
            vids=np.empty(len(mesh.loops),'i');mesh.loops.foreach_get('vertex_index',vids)
            coords=np.empty(len(vids)*2,'f');mesh.uv_layers.active.data.foreach_get('uv',coords)
            uv[vids]=coords.reshape(-1,2)
            mesh.calc_loop_triangles()
            faces=np.empty(len(mesh.loop_triangles)*3,'i');mesh.loop_triangles.foreach_get('vertices',faces)
            if temp:
                ev.to_mesh_clear();o.modifiers.remove(mod);mesh=original
            scans[mesh.name]=(dict(species=int(mesh.name[2:])%4 if mesh.name.startswith('冠簇') else -1,crown=mesh.name.startswith('冠簇'),key=key,nv=len(v)//3,ni=len(faces),matrices=[]),v,uv,faces)
        rec,v,uv,faces=scans[mesh.name]
        rec['matrices'].append(np.array(o.matrix_world).T.reshape(-1).round(7).tolist())
        tr=world_coords(v,o)[faces.reshape(-1,3)]
        if idx==38:tr=tr[rng.random(len(tr))<.41]
        blocks.append((n,np.rint(tr*[400,400,1000]).astype("<i2")))
        continue
    mat=m.node_tree.nodes
    im=next((x.image.name for x in mat if x.type=='TEX_IMAGE' and not x.image.name.endswith(('_nor.jpg','_rough.jpg'))),'')
    scale=list(next((x.inputs[1].default_value for x in mat if x.type=='VECT_MATH' and x.operation=='MULTIPLY'),[1,1,1]))
    rgb=np.array(m.diffuse_color[:3])
    if im:rgb=rgb/.23
    if n.startswith('粉壁'):rgb=[3.29,3.37,3.46]
    if n.startswith('墙脚'):rgb=[1.25,1.26,1.28]
    if n.startswith('古树'):rgb=[.154,.139,.121]
    if n.startswith('树叶'):rgb=rgb*np.array([.91,.79,.863])
    if idx==9 and n.startswith('树叶'):n='荷梗'
    materials[n]=[n,im,list(rgb),scale,float(mat.get('Principled BSDF').inputs['Roughness'].default_value)]
    mesh=o.data
    if n.startswith('树叶') and idx in [11,15,10,35,39] and o.data.name.startswith('树叶'):
        v=np.empty(len(mesh.vertices)*3,'f')
        mesh.vertices.foreach_get('co',v);v=world_coords(v,o)
        sizes=np.empty(len(mesh.polygons),np.int32);mesh.polygons.foreach_get('loop_total',sizes)
        base=np.cumsum(sizes)-sizes
        prob={10:.94,11:.72,15:.651,39:.68,35:1.,36:.841}[idx];used=rng.random(len(sizes))<prob
        for cnt,seq in [(4,[0,3,2,0,2,1]),(8,[0,2,4,0,4,6])]:
            start=base[(sizes==cnt)&used]
            leaf=v[start[:,None]+np.array(seq)[None,:]].reshape((-1,3,3))
            radial[n].append(np.zeros((len(leaf)*3,2),'f'))
            A[n].append(pack(leaf))
        continue
    p=np.empty(len(mesh.vertices)*3,np.float32)
    mesh.vertices.foreach_get('co',p)
    p=world_coords(p,o)
    mesh.calc_loop_triangles()
    T=len(mesh.loop_triangles);vi=np.empty(T*3,np.int32);mesh.loop_triangles.foreach_get('vertices',vi)
    tr=p[vi.reshape(T,3)]
    c=tr.mean(axis=1)
    keep=(c[:,2]>(-3.3 if n=='荷梗' else -1.56))&(np.linalg.norm(np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]),axis=1)>1e-10)
    # select whole leaves as clusters and keep the structural meshes
    if n.startswith('树叶') and idx in [10,11,12,15,16,17,18,20,22,23]:
        prob={10:.83,11:.56,12:1.0,15:.59,16:.57,17:.47,18:.55,20:.65,22:.58,23:.48}[idx]
        if idx!=16:
            q=np.empty(T,np.int32);mesh.loop_triangles.foreach_get('polygon_index',q)
            keep&=rng.random(len(mesh.polygons))[q]<prob
    if n.startswith('古树') and idx in [11,15,22,17]:
        # discard sub-pixel twigs
        keep &= np.linalg.norm(np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]),axis=1)>.0027
    if n.startswith('树叶'):
        # The folded garden leaves are four quads around a shared midrib.
        uv=np.zeros((len(p),2),'f')
        if idx in [12,16,17,18,20,22,23,30,32,33,36]:
            vids=np.empty(len(mesh.loops),'i');mesh.loops.foreach_get('vertex_index',vids)
            starts=np.empty(len(mesh.polygons),'i');mesh.polygons.foreach_get('loop_start',starts)
            starts=starts[starts+15<len(vids)]
            for delta,diff in [(3,8),(4,8),(8,8),(12,8),(15,0)]:
                starts=starts[vids[starts+delta]-vids[starts]==diff]
            sel=vids[starts]
            sel=sel[sel+8<len(uv)]
            uv[sel[:,None]+np.arange(9)]=np.array([[.029,0],[.194,-.64],[.46,-1],[.738,-.75],[1,0],[.738,.71],[.46,1],[.194,.69],[.46,0]])
            if len(sel):print('veins',idx,len(sel))
        radial[n].append(uv[vi.reshape(T,3)[keep]].reshape(-1,2))
    if n.startswith('荷叶'):
        # Local disk coordinates retained through vertex reindexing
        ring=np.arange(len(p))%720
        theta=(ring%80)*(2*np.pi/80)
        radius=(ring//80)/8
        uv=np.stack([np.cos(theta)*radius,np.sin(theta)*radius],axis=1)
        radial[n].append(uv[vi.reshape(T,3)[keep]].reshape(-1,2))
    if n.startswith('菡萏'):
        ring=np.arange(len(p))%165
        uv=np.stack([(ring//11)/14,(ring%11)/10],axis=1)
        radial[n].append(uv[vi.reshape(T,3)[keep]].reshape(-1,2))
    # Near the water, use the scanned stone and its interpolated moss layer.
    
    if n.startswith('荷脉') or idx==8 and n.startswith('湖石'):continue
    A[n].append(pack(tr[keep]))
# Static architecture first for the precipitation mask.
cover=[k for k in A if k.startswith(('小青瓦','脊灰','乌木','栗壳漆','紫檀','花梨','枣木','粉壁','墙脚'))]
A=dict(sorted(A.items(),key=lambda it:it[0] not in cover))
PathLike=open('cover.txt','w');print(len(cover),file=PathLike);PathLike.close()
meta=[]
with open('triangles.bin','wb') as f:
    for key,parts in A.items():
        d=np.concatenate(parts);meta.append(materials[key]+[len(d)]);f.write(np.rint(d/[20,20,8]).astype("<i2").tobytes());reflect(key,len(d))
    for name,d in blocks:f.write(d.tobytes());reflect(name,len(d))
with open('groups.txt','w') as f:
    for item in indirect:print(*item,file=f)
with gzip.open('scans.gz','wb',compresslevel=6) as f:
    for rec,v,uv,faces in scans.values():
        for a in [v,uv,faces]:f.write(a.tobytes())
json.dump([r[0] for r in scans.values()],open('scans.json','w'),separators=(',',':'))
print(len(scans),'scan variants',sum(len(r[0]['matrices']) for r in scans.values()),'instances')
env=bpy.data.images['kloofendal_overcast_puresky.hdr']
w,h=env.size
pixels=np.empty(w*h*4,'f');env.pixels.foreach_get(pixels)
sky=pixels.reshape(h,w,4)[::-1,:,:3].copy()

sky=(255*np.clip(sky/(.255+sky),0,1)**.4545).astype('u1')
sky.tofile('sky.bin')
print('env',w,h)
print(sum(x[-1] for x in meta),'tris')
json.dump(meta,open('mesh.json','w'),ensure_ascii=False)
# indexed streams for fast loading
with gzip.open('mesh.gz','wb',compresslevel=5) as f:
    for i,(key,parts) in enumerate(A.items()):
        d=np.concatenate(parts).reshape(-1,3)
        keys=d.view(np.dtype((np.void,12))).reshape(-1)
        _,indices,inv=np.unique(keys,return_index=True,return_inverse=True)
        order=np.argsort(indices);idx=inv.reshape(-1)
        indexed=np.argsort(order)[idx].astype(np.int32)
        v=d[indices[order]]
        f.write(np.array([len(v),len(indexed)],'<u4').tobytes())
        f.write(np.diff(v,axis=0,prepend=np.zeros((1,3),dtype='<i4')).astype('<i4').tobytes())
        f.write(np.diff(indexed,prepend=0).astype('<i4').tobytes())
        if key in radial:
            uv=np.concatenate(radial[key])[indices[order]]
            f.write(np.round(uv*127).astype('i1').tobytes())
print('ok')
