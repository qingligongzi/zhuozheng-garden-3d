# Treat petioles and flower stalks as distinct plants. Reserve the complete
# projection of the bent geometry, then find the closest gap in the raft.
sprouts=[]
def propose(fn,x,y,z,r):
    global batch
    old=batch;batch={}
    fn(x,y,z,r)
    part=batch;batch=old
    vs=np.concatenate([np.asarray(v,'f') for v,f in part.values()])
    rad=float(np.linalg.norm(vs[:,:2]-[x,y],axis=1).max())
    sprouts.append((fn==flower,x,y,rad,part,z))
def arrange():
    import cv2
    from scipy.ndimage import distance_transform_edt
    global sub
    cv2.setNumThreads(1)
    bpy.context.view_layer.update()
    # A 4 cm plan mask of solid surfaces. A conservative rim accommodates
    # half a texel of rounding, the export quantizer and ripples.
    W,H=2840,1520
    solid=np.zeros((H,W),np.uint8)
    for ob in s.objects:
        if ob.type!='MESH' or not ob.active_material:continue
        n=ob.active_material.name
        if n.startswith(('碧水','菡萏','荷叶','荷脉','树叶','实物 · shrub','实物 · fern','实物 · grass','实物 · periwinkle')):continue
        mesh=ob.data
        if not len(mesh.vertices):continue
        mat=np.array(ob.matrix_world,dtype='f')
        b=np.asarray(ob.bound_box,'f')@mat[:3,:3].T+mat[:3,3]
        if b[:,2].min()>.57 or b[:,2].max()<water-.025:continue
        v=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',v.ravel());v=v@mat[:3,:3].T+mat[:3,3]
        mesh.calc_loop_triangles()
        f=np.empty((len(mesh.loop_triangles),3),'i');mesh.loop_triangles.foreach_get('vertices',f.ravel())
        z=v[f,2]
        f=f[(z.min(1)<.57)&(z.max(1)>water-.025)]
        if not len(f):continue
        tri=np.rint((v[:,:2]+[57,5])*25).astype('i')[f]
        tri=tri[(tri[:,:,0].max(1)>0)&(tri[:,:,1].max(1)>0)&(tri[:,:,0].min(1)<W)&(tri[:,:,1].min(1)<H)]
        # Rasterize fine scanned relief as vertices plus faces larger than a texel.
        if len(tri)>4000:
            uv=tri.reshape(-1,2);solid[np.clip(uv[:,1],0,H-1),np.clip(uv[:,0],0,W-1)]=1
            tri=tri[np.ptp(tri,axis=1).max(1)>1]
        for t in tri:cv2.fillConvexPoly(solid,t,1)
    d=distance_transform_edt(1-solid)/25
    old=sub;sub='09  荷塘 · 花叶'
    placed=[];before=[];fail=0;pairs=0;minsep=1e6
    bins={}
    def nearby(a,b):
        i,j=int(a//2),int(b//2)
        for u in range(i-1,i+2):
            for v in range(j-1,j+2):yield from bins.get((u,v),())
    for bud,x,y,rad,part,z in sorted(sprouts,key=lambda item:(not item[0],-item[3])):
        pairs+=sum(math.hypot(x-u,y-v)<rad+r for u,v,r in before);before.append((x,y,rad))
        for step in range(182):
            angle=step*2.399963+3*x+y
            a=x+cos(angle)*.149*sqrt(step);b=y+sin(angle)*.149*sqrt(step)
            if not (-55<a<53 and -1<b<52):continue
            clearance=d[round((b+5)*25),round((a+57)*25)]-rad
            if clearance<.075:continue
            sep=min((math.hypot(a-u,b-v)-r-rad for u,v,r in nearby(a,b)),default=3.)
            if sep<.036:continue
            if net.nearest(a,b)[0]<rad+.22:continue
            break
        else:fail+=1;continue
        minsep=min(minsep,sep)
        bins.setdefault((int(a//2),int(b//2)),[]).append((a,b,rad))
        placed.append([a,b,rad,int(bud),clearance,x,y,z])
        for (_,mat,sm),(v,f) in part.items():
            new=np.asarray(v,dtype='f');new[:,:2]+=[a-x,b-y]
            geom(new.tolist(),f,mat,sm)
        if len(placed)%38==0:flush()
    flush();sub=old
    import json
    P=Path('lotus.json')
    P.write_text(json.dumps(placed))
    print('lotus candidates',len(sprouts),'initial close pairs',pairs,'retained',len(placed),'omitted',fail,'min clearance',minsep,flush=True)
    sprouts.clear()
