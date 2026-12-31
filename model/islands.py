import network as net
from mathutils.geometry import tessellate_polygon
sub='50  两山夹溪与曲岸'
def terrain(x,y):
    d,h,k=net.nearest(x,y)
    base=-.63
    if 25<y<54 and -27<x<40:
        base+=max(2.7*exp(-((x+.2)/11)**2-((y-39)/7.3)**2),3.4*exp(-((x-26)/8.)**2-((y-41)/5.3)**2))+.31*sin(1.14*x+.71*y)*cos(.83*y)
    if k:return base
    return h-.063+(base-h+.063)*min(1,max(0,d)*.69)
def islands():
    for idx,P in enumerate(net.polys):
        if idx<2:
            U0=[];mid=V((26,38,0)) if idx==0 else V((-5,40,0))
            for a,b in zip(P,P[1:]+P[:1]):
                n=math.ceil(math.dist(a,b)/.77)
                for i in range(n):
                    x,y=V(a).lerp(V(b),i/n)
                    U0.append(V((x+U(-.34,.34),y+U(-.3,.3),0)))
            verts=[]
            for j in range(31):
                for v in U0:
                    x,y,_=mid.lerp(v,max(.001,j/30))
                    verts.append((x,y,terrain(x,y)-max(0,j-28)**2*.108))
            surf(verts,31,len(U0),moss,True,True)
            A=verts[-len(U0):]
        else:
            A=[(x,y,-.602-idx*.004) for x,y in P]
            geom(A,tessellate_polygon([[V(t) for t in A]]),moss)
        land(A+[A[0]],gran)
    # Raised rear boundary with a dark cap
    for a,b in [((-70,-25),(56,-25)),((-70,-25),(-70,68)),((-70,68),(-25,68)),((-25,68),(53,56)),((53,56),(56,31))]:
        for h,d,w,m in [(1.1,4.3,.36,lime),(3.26,.17,.64,tile[2]),(3.39,.14,.412,ridge),(-.3,.61,.41,gran)]:
            beam((*a,h),(*b,h),w,d,m)
islands()
# Each run is mitred at the bend. Narrow arrises and local chips along the worn top.
worn=[]
for oldmat in pavers:
    mat=oldmat.copy();mat.name='铺地 岛 '+oldmat.name[-1];bs=mat.node_tree.nodes.get('Principled BSDF')
    for link0 in list(bs.inputs['Roughness'].links):bs.id_data.links.remove(link0)
    bs.inputs['Roughness'].default_value=.71;worn.append(mat)
def walkway(w,k,pts,index):
    P=list(map(V,pts));dirs=[(b-a).xy.normalized().to_3d() for a,b in zip(P,P[1:])]
    edges=[]
    for a,b in zip([dirs[0]]+dirs,dirs+[dirs[-1]]):
        edges.append(Z.cross(a+b)/(1+a.dot(b)))
    for j,(a,b) in enumerate(zip(P,P[1:])):
        d=dirs[j];l=(b-a).xy.length
        def loc(t,v):return a.lerp(b,t)+edges[j].lerp(edges[j+1],t)*v
        step=abs(b.z-a.z)/l>.126
        n=max(1,round(l/(.389 if step else 1.14 if k else .677)))
        for i in range(n):
            base=loc((i+.5)/n,0).z-.0013*(index%4)-.001
            def panel(r,t,p,q,h=0):
                pts=[loc(u,v)+Z*h for u,v in [(r,p),(t,p),(t,q),(r,q)]]
                if step:
                    for pt in pts:pt.z=base+h
                return pts
            face=panel(i/n,(i+1)/n,-w/2,w/2,-.079)
            surf([v-Z*(.237 if k else .417) for v in face]+face,2,4,gran,True,False,True)
            cut=U(-.28,.28)
            for p,q in ([(-w/2,w/2)] if step else [(-w/2,cut),(cut,w/2)]):
                chipped(panel(i/n+.004/l,(i+1)/n-.004/l,p+.003,q-.003,U(-.003,.001)),choice(worn) if k!=1 else stone)
        if k:
            for i in range(math.ceil(l/2.64)):
                u=i/math.ceil(l/2.64)
                for side in [-1,1]:
                    p=loc(u,side*(w*.5-.102))
                    rod(p-Z*.12,p-Z*2.72,.164,gran,8)
                    if k==2:
                        if index in (22,24) and i==0:continue
                        if (p-V(net.J)).length<2.15 or (p-V((-24,-10,-.5))).length<1.6:continue
                        rod(p,p+Z*2.93,.093,mah,12)
                        rod(p,p+Z*.23,.138,stone,12)
                        for f in [-1,1]:rod(p+Z*2.12,p+Z*2.61+f*d*.49,.047,dark)
            for side in [-1,1]:
                p=loc(0,side*(w/2-.102));q=loc(1,side*(w/2-.102))
                for h in ([.12,.57,2.59,2.79] if k==2 else [.055,-.21]):
                    if k==2 and h==.12:
                        if index in (22,24):
                            p+=d*1.37;q-=d*1.37
                        if (a-V(net.J)).length<.05:p+=d*1.82
                        if (b-V(net.J)).length<.05:q-=d*1.82
                        if (a-V((-24,-10,-.5))).length<.05:p+=d*1.63
                    if k==1 and h>0:
                        if (a-V(net.H)).length<.1:p=p+d*2.65
                        if (b-V(net.H)).length<.1:q=q-d*2.65
                    rod(p+Z*h,q+Z*h,.072 if h>=0 else .117,mah if k==2 else gran,8)
                if k!=2:continue
                for i in range(round(l*4)):
                    t=(i+.5)/round(l*4);v=p.lerp(q,t)
                    rod(v+Z*.12,v+Z*.57,.035,mah,6)
                def rr0(t,f):return loc(t,f*side*(w/2+.54))+Z*(3.52-.88*f+.18*f*f)
                surf([rr0(t,i*.2) for t in [0,1] for i in range(6)],2,6,tile[1])
                for i in range(round(l*6)):tube([rr0(i/round(l*6),t*.25) for t in range(5)],.066,choice(tile),6)
                rod(rr0(0,1),rr0(1,1),.115,ridge,8)
    if k:
        for v in P:rod(v-Z*2.21,v-Z*.17,w*.421,gran,8)
for idx,(name,w,k,pts) in enumerate(net.paths):
    sub='51  桥与山径 · '+name
    if name in ['小飞虹','小沧浪','藕香榭南廊','爬山廊']:continue
    if name=='见山楼西廊':pts=pts[:2]
    if name=='见山楼北廊':pts=pts[1:]
    if name=='香洲水岸':pts=pts[:7]
    if name=='小沧浪西廊':pts=pts[:2]
    if name=='水院东廊':pts=pts[1:3]
    walkway(w,k,pts,idx)
flush()
def plaque(p,a,txt):
    d=V((sin(a),-cos(a),0));v=Z.cross(d)
    w=.384*len(txt)+.22
    slab(p,(w,.096,.542),dark,.018,a)
    for f in [-1,1]:
        box(p+Z*.241*f+d*.051,(w-.06,.023,.024),edge,a)
        box(p+v*f*(w*.5-.041)+d*.051,(.025,.025,.473),edge,a)
    printHan(txt[::-1],p+d*.054,.346,brass,a)
def longroof(x,y,z,w,d,h,extra=False):
    p=V((x,y,z))
    for side in [-1,1]:
        for u in [-w,w]:
            q=p+X*u+Y*d*side
            rod(q,q+Z*(h+.21),.135,mah,16)
            lathe(*q,[(0,.212),(.13,.21),(.17,.176),(.24,.164),(.26,.144)],gran,16)
            for v in [-X*(u/w),-Y*side]:
                for i in range(3):
                    end=q+v*(.32+i*.115)+Z*(h-.4+.11*i)
                    tube([q+Z*(h-.65+.07*i),end-Z*.112,end+Z*.168],.057,mah,8)
            box(q+Z*(h-.038),(.47,.435,.192),dark)
            if side==1:
                for f in [-.43,0,.48]:
                    box(q+Z*(h+f*.7)-Y*d,(.178,2*d,.145),mah)
        for f in [-.375,0,.24]:box(p+Y*d*side+Z*(h+f),(2*w,.195,.139),dark)
        for i in range(round(w*7)):
            v=p+Y*d*side+X*(i+.5-round(w*7)/2)*2*w/round(w*7)
            box(v+Z*(h-.184),(.046,.125,.32),mah)
            box(v+Z*(h-.178),(.173,.113,.05),mah)
        def rf(u,t):
            return p+X*u*(w-d*.93+(d*.93+1)*t)+Y*side*t*(d+1)+Z*(h+.161+(1-t)**1.78*(d*.57+.52)+.577*t**3*u**8)
        n=round((w+1)*6)
        surf([rf(j/n,k/9) for k in range(10) for j in range(-n,n+1)],10,n*2+1,tile[0])
        surf([rf(side,k/9)+Y*side*(d+1)*k/9*(j/9-1)-Z*.577*(1-(j/9)**8)*(k/9)**3 for k in range(10) for j in range(-9,10)],10,19,tile[2])
        for j in range(-n,n+1):
            tube([rf(j/n,k*.125) for k in range(9)],.06,choice(tile),6)
            if j%2==0:tube([rf(j/n,k*.125)-Z*.102 for k in range(9)],.063,mah,6)
        for j in range(-15,16):
            tube([rf(side,k/8)+Y*side*(d+1)*k/8*(j/15-1)-Z*.577*(1-(j/15)**8)*(k/8)**3 for k in range(2,9)],.061,choice(tile),6)
        for u in [-1,1]:
            tube([rf(u,k/12)+Z*.105 for k in range(13)]+[rf(u,1)+Z*.33+X*u*.12+Y*side*.12],.116,ridge,9)
        tube([rf(i/27,1) for i in range(-27,28)],.092,dark)
    tube([rf(i/12,0)+Z*(.175+.19*(i/12)**10) for i in range(-12,13)],.184,ridge,10)
def railing(q,b):
    for h,w,d in [(.416,.312,.078),(.317,.176,.106),(.862,.099,.068)]:beam(q+Z*h,b+Z*h,w,d,mah)
    for i in range(12):
        a=q.lerp(b,(i+.5)/12)
        if i%4==1:rod(a,a+Z*.398,.069,stone,8)
        tube([a+Z*.42,a+Z*.603+Y*.055,a+Z*.852],.027,dark,7)
for i,(x,y,z,r,name) in enumerate(net.hubs):
    sub=str(52+i)+'  '+name
    if i in (3,4,7,8):continue
    p=V((x,y,z))
    if i in [0,2,5]:
        a=-.048 if i!=5 else -.33
        R0=r+.462
        def pt0(k):return Pxy(p,a+k*pi/3-pi/6,R0)
        for k in range(6):
            q=pt0(k);b=pt0(k+1)
            if i==2 and k in (1,2,4) or i==0 and k in (1,2,4) or i==5 and k in (1,2,4):railing(q,b)
            lathe(*q,[(0,.19),(.093,.19),(.131,.151),(.21,.138)],stone,16)
            v=(b-q).normalized()
            for f in [1,-1]:
                for off in [0,.102]:
                    e=q if f==1 else b
                    tube([e+Z*(2.27+off),e+v*f*.16+Z*(2.336+off),e+v*f*.461+Z*(2.63+off)],.058,mah,7)
            box(q+Z*2.96,(.41,.379,.167),mah,a+k*pi/3)
        P=[Pxy(p-Z*.117,a+k*pi/3-pi/6,R0+.24) for k in range(6)]
        surf([t-Z*3.66 for t in P]+P,2,6,gran,True,False,True)
        P=[Pxy(p-Z*.012,a+k*pi/3-pi/6,R0+.29) for k in range(6)]
        surf([t-Z*.281 for t in P]+P,2,6,stone,True,False,True)
        shade(x,y,z,R0,6,a,3.075)
        for k in range(6):
            q=pt0(k);b=pt0(k+1);v=(b-q).normalized()
            rod(q+Z*3.04,p+Z*4.53,.094,dark,9)
            for t0 in [.1,.9]:
                e=q.lerp(b,t0)
                box(e+Z*2.792,(.133,.134,.247),edge,a+k*pi/3)
            for f0 in [1,-1]:
                t=q if f0==1 else b
                for size in [.152,.233,.348]:
                    pt=t+v*f0*size
                    rod(pt+Z*2.489,pt+Z*2.813,.029,mah,7)
                beam(t+Z*2.464,t+v*f0*.392+Z*2.464,.088,.079,mah)
            for h0,r0 in [(3.43,.58),(3.72,.433),(4.15,.261)]:
                beam(p+(q-p)*r0+Z*h0,p+(b-p)*r0+Z*h0,.116,.16,mah)
        # Recessed quatrefoil inlay on a central stone, clear of the path seams.
        lathe(x,y,z,[(.002,.799),(.012,.799),(.016,.785),(.016,0)],stone,64)
        for r0 in [.676,.721]:ring(p+Z*.017,r0,.009,gran,Z,64,6)
        for j in range(4):
            an=j*pi*.5
            ring(p+Z*.018+V((.273*cos(an),.273*sin(an),0)),.299,.009,gran,Z,42,6)
        if i==2:
            plaque(pt0(0).lerp(pt0(1),.5)+Z*2.689,pi/2+a,'亭面四風荷')
        k=5 if i==2 else 0
        plaque(pt0(k).lerp(pt0(k+1),.5)+Z*2.689,pi/2+a+k*pi/3,name.replace('风','風'))
    else:
        w,d=(3.49,2.01) if i==1 else (3.73,2.69) if i==4 else (max(2.51,r+.56),max(2.13,r+.19))
        box(p-Z*2.021,(w*2+.5,d*2+.53,3.91),gran)
        slab(p-Z*.113,(2*w+.77,2*d+.77,.197),stone,.023)
        longroof(x,y,z,w,d,3.26)
        plaque(p-Y*(d+.135)+Z*2.788,0,name.replace('云','雲').replace('蔚','蔚'))
        if i==1:
            for f in (-1,1):
                for j in (-1,1):railing(p+X*j*(w-.08)+Y*d*f,p+X*j*1.26+Y*d*f)
                rod(p+X*1.26*f+Y*d,p+X*1.26*f+Y*d+Z*3.19,.109,mah,14)
                for j in (-1,1):
                    q=p+X*f*w+Y*j*d
                    for t in range(6):box(q-Y*j*(.12+t*.115)+Z*1.826,(.071,.051,1.993),mah)
                    for t in range(5):box(q-Y*j*.386+Z*(.885+t*.465),(.081,.752,.052),dark)
        if i==4:
            box(p+Z*3.66,(7.05,4.89,.3),mah);box(p+Z*4.8,(5.76,3.72,2.4),lime)
            longroof(x,y,z+3.8,3.12,2.121,2.64)
            for j in range(-4,5):
                box(p+X*j*.633-Y*1.89+Z*5.02,(.582,.084,1.661),dark)
                for g in range(-2,3):box(p+X*(j*.633+g*.109)-Y*1.953+Z*5,(.032,.071,1.62),mah)
    flush()
