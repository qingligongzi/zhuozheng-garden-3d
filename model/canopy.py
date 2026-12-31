# Each group is a fan of small leaf-bearing shoots, instanced on branch tips.
# UV coordinates refer to the measured shrub_03 leaf atlas.
def leafSprig(k):
    rng=random.Random(6012+k)
    rand=rng.uniform;pts=[];faces=[];uv=[]
    form=k%4
    # Narrow willow, compact osmanthus, spreading maple and upright zelkova
    lean=rand(-.38,.31)
    for j in range([12,17,15,17][form]):
        t=j*2.399+rand(-.29,.29)
        direction=V((cos(t),sin(t),rand(-.39,.87)+lean))
        origin=V((rand(-.27,.27),rand(-.27,.27),rand(-.29,.29)))
        length=rand(.361,1.28)*(1+.21*sin(3*t+k))
        for i in range([21,19,22,21][form]):
            tier=i/[21,19,22,21][form]
            a=t+rand(-1.26,1.26)
            u=origin+direction*(length*tier)+V((rand(-.188,.188),rand(-.188,.188),rand(-.14,.14)-([.786,.118,.041,.239][form])*tier*tier))
            h=rand(.062,.171)*[1.21,.898,1.035,.962][form]*(1+.168*cos(j*1.17+k))
            f=V((cos(a),sin(a),rand(-.66,.52)+[-.813,.03,-.13,.212][form])).normalized()*h
            w=V((-sin(a),cos(a),rand(-.615,.615))).normalized()*h*rand(.329,.5)*[.438,1.078,1.163,.886][form]
            m,n,c,d=rng.choice([(20,14,113,113),(132,47,216,149),(10,127,132,256),(198,250,317,376),(19,281,104,382)])
            idx=len(pts)
            # Curl the leaf end against the two-vector midrib.
            arc=V((0,0,rand(-.27,.22)*h))
            pts.extend([u-w*.84,u+w*.84,u+w+f+arc,u-w+f-arc*.49])
            uv.extend([(m/420,d/420),(c/420,d/420),(c/420,n/420),(m/420,n/420)])
            faces.extend([(idx,idx+1,idx+2),(idx,idx+2,idx+3)])
    mesh=bpy.data.meshes.new('冠簇'+str(k))
    mesh.from_pydata(pts,[],faces);mesh.materials.append(library.mat('shrub_03'))
    arr=np.asarray(uv,'f');arr[:,1]=1-arr[:,1]
    layer=mesh.uv_layers.new(name='Measured')
    layer.data.foreach_set('uv',arr[np.asarray(faces).reshape(-1)].ravel())
    return mesh
crowns=[leafSprig(i) for i in range(48)]
cc=bpy.data.collections.new('38  林冠 · 萌枝与透叶');s.collection.children.link(cc)
cg=random.Random(1243)
last=-1;used={}
for p,(form,treeID) in tips:
    available=used.setdefault(treeID,[])
    if not available:
        available.extend(list(range(12)));cg.shuffle(available)
        if available[-1]==last:available.reverse()
    which=available.pop();last=which
    ob=bpy.data.objects.new('团叶',crowns[4*which+form]);cc.objects.link(ob);ob.location=p
    r=cg.uniform(.714,1.656);spread=1+.244*sin(.57*p.x+.49*p.y+.74*p.z+treeID*1.34)
    ob.scale=(r*spread,r*cg.uniform(.63,1.34),cg.uniform(.66,1.59)*(1.97-spread))
    ob.scale.x*=[.872,.923,1.197,1.051][form];ob.scale.z*=[1.43,1.02,.699,1.113][form]
    ob.rotation_euler=(cg.uniform(-.56,.56),cg.uniform(-.58,.58),cg.uniform(-pi,pi))
