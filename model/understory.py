# Layer the far banks and break up the long outer skyline. Reuse the canopy meshes.
sub='68  远林与墙荫'
def clump(at,scale,k):
    ob=bpy.data.objects.new('散冠',crowns[k%len(crowns)]);cc.objects.link(ob);ob.location=at
    ob.scale=(scale,scale*U(.74,1.39),scale*U(.72,1.171));ob.rotation_euler=(U(-.51,.51),U(-.36,.33),U(-pi,pi))
def smalltree(x,y,z,h,k):
    p=V((x,y,z-.41));q=p+V((U(-.71,.71),U(-.83,.83),h))
    trunk([p,p.lerp(q,.31)+X*.23,p.lerp(q,.74)-Y*.3,q],[.22,.141,.093,.054],bark,9,.076,.41)
    for j in range(7):
        a=j*2.4;d=V((cos(a),sin(a),U(.013,.812)))
        v=q-Z*U(0,h*.36);b=v+d*U(.95,2.29)+Z*.72
        tube([v,v.lerp(b,.49)+Z*.24,b],[.079,.041,.011],bark,6)
        clump(b,U(1.14,1.89),k+j)
        clump(b-Z*.318+d*.61,U(.66,1.26),k+j+3)
for j in range(84):
    x=-66+j*5.2 if j<24 else -66+(j-24)*5.08 if j<48 else -68+U(-1,2) if j<66 else 53+U(-1.1,1.3)
    y=66-max(0,(x+23)*.14) if j<24 else -23 if j<48 else -21+4.6*(j%18)
    if x>50 and 1<y<40:continue
    if net.nearest(x,y)[0]<1.61:continue
    smalltree(x,y,-.54,U(4.1,9.71),j)
for j,(x,y) in enumerate([(17,41),(20,44),(34,37),(32,33),(4,34),(-3,34),(-8,45),(-17,34),(-47,46),(-51,43),(-51,51),(-55,48),(-55,15),(-45,-3),(-30,0),(-42,10),(10,-7),(47,12),(48,46),(44,51)]):
    if not (-52<x<-30 and 4<y<12) and net.nearest(x,y)[0]>1.28:smalltree(x,y,terrain(x,y),U(3.94,5.87),j)
for i in range(380):
    x=U(-68,52)
    y=U(61,67)-max(0,(x+23)*.14) if i<110 else U(-23,-11) if i<230 else U(5,57)
    if i>=230:x=choice([U(-65,-54),U(48,51),U(-68,-64)])
    if net.nearest(x,y)[0]<1.42 or x>46 and y<33:continue
    if -62<x<-52 and 16<y<31:continue
    bush(x,y,-.722,U(1.37,3.47))
flush()
# Sweep planted instance bounding boxes against every segment and shorten
# shoots that grow back into the footway above the edge of the paving.
def prune():
    bpy.context.view_layer.update()
    arr=[]
    for n,w,k,P in net.paths:
        for a,b in zip(P,P[1:]):
            for x,y,z in np.linspace(a,b,2+math.ceil(math.dist(a,b)*3)):arr.append([x,y,z,w/2])
    arr=np.array(arr)
    for ob in library.records:
        x,y,z=ob.location
        ds=np.sum((arr[:,:2]-[x,y])**2,1)
        i=np.argmin(ds)
        if ds[i]>18:continue
        d=arr[i];v=V((x-d[0],y-d[1],0)).normalized()
        gap=min((ob.matrix_world@V(a)-V(d[:3])).dot(v) for a in ob.bound_box)
        margin=d[3]-.108
        if gap>=margin:continue
        if ob.users_collection[0].name[:2]=='37':
            ob.location+=v*(margin-gap+.06)
        else:
            S=sqrt(ds[i])
            factor=max(.25,min(1.,(S-margin+.18)/max(.001,S-gap)))
            ob.scale*=factor
            ob.location+=v*max(0,margin-S+(S-gap)*factor+.02)
    bpy.context.view_layer.update()
prune()
# Lift the two low sprays above the descending stone stair west of Daishuang.
for ob in cc.objects:
    x,y,z=ob.location
    if 21.65<x<24 and 40.65<y<42.8 and z<5:ob.location.z+=1.86
# Trees visible above the perimeter. Height and crown aspect vary in groups.
sub='69  借景 · 墙外林带'
def skyline():
    rows=[((-74,-27),(-74,70),27),((-73,73),(-24,73),11),((-24,73),(58,60),20),((60,60),(61,-26),16),((55,-29),(-73,-30),23)]
    for a,b,n in rows:
        for j in range(n):
            x,y=V(a).lerp(V(b),(j+rr())/n)
            h=U(5.43,10.39)+2.72*cos(j*.77)
            p=V((x+U(-1.3,1.3),y+U(-1.3,1.3),-1.46))
            q=p+Z*(h+1.36)+V((U(-1.6,1.6),U(-.99,.89),0))
            tube([p,q.lerp(p,.4)+X*.51,q],[.32,.199,.071],bark,7)
            for k in range(9):
                r=k*2.4+U(-.27,.21)
                t=q+V((2.73*cos(r),2.73*sin(r),U(-2.12,1.91)))*U(.31,1.43)
                tube([q-Z*2,t],[.103,.033],bark,5)
                clump(t,U(1.73,2.83),j+k)
skyline()
flush()
