# Zhang-style woodwork. All profiles in metres. Keep auxiliary RNG local.
import random
wtR=random.Random(13074)
vermilion=M('栗壳漆 · 朱栏',(.512,.069,.041),.413,'rough_wood',(.67,.67,.42),.0024)
shellpane=M('明瓦 · 蠡壳',(.513,.514,.434),.51,leaf=.22)
caulking=M('筒瓦端 · 陶灰',(.066,.069,.068),.756)
def Wcourt():
 global sub
 def col(q,h,m=mah,r=.101):
    rod(q,q+Z*h,r,m,14)
    lathe(*q,[(0,r*1.61),(.075,r*1.61),(.093,r*1.38),(.117,r*1.44),(.168,r*1.2),(.192,r)],gran,16)
    box(q+Z*(h-.145),(.318,.32,.205),dark)
    box(q+Z*(h-.035),(.412,.422,.076),m)
 def bar(a,b,w,h,m):
    a,b=V(a),V(b);D=(b-a).normalized();N=Z.cross(D).normalized()
    if N.length<.0001:
        box((a+b)*.5,(w,w,(a-b).length+.012),m)
        return
    surf([p+N*w*i*.5+Z*j*h*.5 for p in (a,b) for i,j in [(1,-1),(1,1),(-1,1),(-1,-1)]],2,4,m,True,False,True)
 def grille(a,b,h,n,red=False,hang=False):
    m=vermilion if red else mah
    for k,d,t in [(.048,.107,.089),(h-.054,.131,.092),(.123,.066,.039),(h-.131,.068,.041)]:
        bar(a+Z*k,b+Z*k,d,t,m)
    for j in range(n):
        def v(u,m0):return a.lerp(b,(j+u)/n)+Z*(.135+(h-.27)*m0)
        for x in [0,.5]:
            bar(v(x,0),v(x,1),.048,.047,m)
        for x,f in [(.25,.24),(.75,.76)]:
            bar(v(x,1-f),v(x,f),.038,.043,m)
            bar(v(x-.25,f),v(x,f),.043,.047,m)
            bar(v(x,1-f),v(x+.25,1-f),.043,.047,m)
        if hang and j in (0,n-1):
            e=v(0 if j==0 else 1,0);u=(b-a).normalized()*(1 if j==0 else -1)
            tube([e-Z*.54,e+u*.083-Z*.345,e+u*.26-Z*.241,e+u*.43-Z*.149],.046,m,7)
            ring(e+u*.134-Z*.231,.089,.032,m,Z.cross(u),18,5)
 def frame(a,b,h,n,paper=False,high=.64):
    U0=(b-a).normalized();D=Z.cross(U0);R=(b-a).length/n
    def piece(q,w,d,t,m):
        box(q,(w,d,t),m,atan2(U0.y,U0.x))
    if high>.05:
        piece(a.lerp(b,.5)+Z*high*.5,R*n,.147,high,lime if not paper else mah)
    for z in [high,h,.49*h+.51*high]:
        piece(a.lerp(b,.5)+Z*z,R*n,.174,.067,mah)
    for j in range(n):
        p=a.lerp(b,(j+.5)/n);H=h-high
        if paper and abs(U0.x)>.9 and ((n==15 and p.y<52 and j in (1,2,6,7,8,12,13)) or (n==7 and p.y<7 and j in (2,3,4))):
            continue
        if paper:
            piece(p+Z*(high+H*.5),R-.044,.021,H-.048,shellpane)
        for x in [-.457,.457]:
            piece(p+U0*(R*x)+Z*(high+H*.5),.045,.088,H-.024,dark)
        for t in [0,1]:
            base=p+Z*(high+H*t*.5);half=H*.5
            if paper:
                v=base+Z*(half*.5)
                for f in [-1,1]:
                    piece(v+Z*f*half*.383,R*.702,.067,.022,edge)
                    piece(v+U0*f*R*.333,.025,.062,half*.75,edge)
                    # Circular and square shell frames alternate on each light.
                    if t==0:
                        ring(v+D*f*.027,min(.268*R,.302*half),.018,mah,D,20,6)
                    else:
                        for k in [-.12,.12]:piece(v+U0*R*k+D*f*.026,.019,.034,half*.746,mah)
            else:
                # Diagonal lattice diamonds contained within each sash.
                for row in range(3):
                    q=base+Z*(half*(row+.5)/3)
                    for side in (-1,1):
                        for dh in [-1,1]:rod(q+U0*side*R*.393,q+Z*dh*half/6,.014,mah,5)
                    if row==1:piece(q,.047,.071,half,mah)
 def cope(x,y,e,W,D,lift,rise,hip=True,skirt=False):
    # Concave tiled planes, diagonal hips, small caps and exposed curved rafters
    center=V((x,y,e));reduction=(D*.797 if hip else .18)
    for side in (-1,1):
        def f(a,t):
            return center+X*a*(W-reduction*(1-t))+Y*side*t*D+Z*(rise*(1-t)**1.64+lift*t**3*abs(a)**7)
        n=math.ceil(W/.161)
        first=.483 if skirt else 0
        surf([f(i/n,first+(1-first)*k/8) for k in range(9) for i in range(-n,n+1)],9,2*n+1,tile[1])
        for i in range(-n,n+1):
            a=i/n
            tube([f(a,first+(1-first)*k/6) for k in range(7)],.055,wtR.choice(tile),6)
            if i%2==0:tube([f(a,first+(1-first)*k/4)-Z*.123 for k in range(5)],.059,dark,6)
            q=f(a,1);tube([q-Y*side*.047,q+Y*side*.084],.067,caulking,9)
            if i%2==0:tube([q+Y*side*.087,q+Y*side*.096],.042,tile[2],8)
        for drop,w,m in [(.091,.074,mah),(.188,.047,dark)]:
            tube([f(i/n,1)-Z*drop for i in range(-n,n+1)],w,m,7)
        for sign in [-1,1]:
            tube([f(sign,first+(1-first)*k/12)+Z*.093 for k in range(13)]+[f(sign,1)+Z*(.312 if hip else .142)+X*.093*sign],.105,ridge,8)
        if hip:
            def hipf(a,t):return center+X*side*(W-reduction*(1-t))+Y*D*t*a+Z*(rise*(1-t)**1.64+lift*t**3*abs(a)**7)
            m=math.ceil(D/.16)
            surf([hipf(i/m,first+(1-first)*k/7) for k in range(8) for i in range(-m,m+1)],8,2*m+1,tile[2])
            for i in range(-m,m+1):
                tube([hipf(i/m,first+(1-first)*k/6) for k in range(1 if not skirt else 0,7)],.057,wtR.choice(tile),6)
                if not i%2:tube([hipf(i/m,first+(1-first)*k/6)-Z*.117 for k in range(2,7)],.062,mah,6)
            tube([hipf(i/m,1)-Z*.104 for i in range(-m,m+1)],.091,dark)
    if not skirt:
        for dd,r in [(0,.128),(.148,.082)]:
            tube([center+X*((W-reduction)*i/24)+Z*(rise+dd+.183*(i/24)**10) for i in range(-24,25)],r,ridge,10)
 def landing(x,y,z,w,d,quay=False):
    box((x,y,z-.168),(w,d,.295),gran)
    if quay:box((x,y,z-1.45),(w-.194,d-.18,2.44),old)
    n,m=math.ceil(w/.738),math.ceil(d/.689)
    for i in range(n):
        for j in range(m):
            box((x+w*((i+.5)/n-.5),y+d*((j+.5)/m-.5),z-.041),(w/n-.006,d/m-.006,.082),wtR.choice(worn))
    for f in [-1,1]:
        box((x,y+d*.5*f,z-.144),(w+.13,.126,.236),stone)
        box((x,y+d*.5*f,z-.279),(w+.24,.217,.079),gran)
 def bench(a,b):
    u=(b-a).normalized();v=Z.cross(u)
    for h,d,t in [(.416,.396,.087),(.336,.207,.099)]:bar(a+Z*h,b+Z*h,d,t,mah)
    bar(a+Z*.911+v*.264,b+Z*.911+v*.264,.127,.086,mah)
    N=round((a-b).length/.24)
    for j in range(N):
        q=a.lerp(b,(j+.5)/N)
        if j%4==1:box(q+Z*.153,(.118,.193,.31),gran)
        tube([q+v*.143+Z*.439,q+v*.154+Z*.54,q+v*.257+Z*.773,q+v*.264+Z*.904],.033,mah,7)
 def beamset(a,b,h):
    for t,w,d in [(h-.032,.224,.219),(h-.2,.144,.063),(h+.145,.196,.137)]:bar(a+Z*t,b+Z*t,w,d,mah)
    for u,v in [(a,b),(b,a)]:
        direction=(v-u).normalized()
        for z in [.027,.099]:
            tube([u+Z*(h-.704+z),u+Z*(h-.49+z)+direction*.181,u+Z*(h-.298+z)+direction*.467],.048,dark,6)
        ring(u+direction*.182+Z*(h-.325),.118,.036,mah,Z.cross(direction),19,6)
 def timber(x,y,z,w,d,h,N,closed=False):
    for f in [-1,1]:
        a=V((x-w,y+f*d,z));b=a+X*w*2
        for i in range(N+1):
            p=a.lerp(b,i/N)
            col(p,h+.19)
            if i<N:beamset(p,a.lerp(b,(i+1)/N),h)
            if f==1:
                box(p-Y*d+Z*(h+.019),(.192,2*d,.26),dark)
                for k in [.57,1.03]:box(p-Y*d+Z*(h+k*.461),(.147,2*d*(1-k*.34),.184),mah)
        q=V((x+f*w,y-d,z));beamset(q,q+Y*2*d,h)
    if closed:box((x,y,z+h+.21),(2*w,2*d,.085),dark)
 sub='70  见山楼 · 藕香榭'
 x,y,z=-38,53,-.24
 landing(x,y,z,12.18,7.84,True)
 for j in range(15):
    for row in range(3):
        box((x+(j-7)*.809,49.035,z-.43-.411*row),(.798,.217,.397),gran if (j+row)%3 else old)
 timber(x,y,z,5.76,3.63,2.60,3,True)
 for f in [-1,1]:
    for j in [-1,1]:
        a=V((x+j*1.33,y+f*2.18,z))
        frame(a,a+X*(j*3.11),2.41,5,False,.525)
        a=V((x+j*4.48,y+f*1.12,z))
        frame(a,a+Y*(f*1.082),2.42,2,False,.48)
    for j in (-1,1):
        a=V((x+f*5.78,y+j*1.27,z))
        bench(a,a+Y*j*2.23)
 for j in range(3):
    a=V((x-5.76+j*3.84,y-3.63,z))
    bench(a+X*3.76,a+X*.08)
 for dy in [-2.14,2.14]:
    for f in (-1,1):col(V((x+f*1.34,y+dy,z)),2.71)
 plaque(V((x,y-3.76,z+2.334)),0,'榭香藕')
 cope(x,y,z+2.867,6.829,4.59,.399,1.62,True,True)
 z=3.12
 for j in range(31):
    box((x+(j-15)*.327,y+.65,z-.083),(.323,5.86,.166),dark if j%3 else mah)
 timber(x,y+.62,z,4.66,2.723,2.84,3,True)
 for f in [-1,1]:
    a=V((x-4.63,y+.62+f*2.693,z))
    frame(a,a+X*9.26,2.61,15,True,.423)
    a=V((x+4.63*f,y-2.08,z))
    frame(a,a+Y*(4.003 if f<0 else 5.39),2.62,7 if f<0 else 9,True,.46)
 plaque(V((x,y-2.261,z+2.474)),0,'樓山見')
 cope(x,y+.62,z+3.001,5.78,3.68,.477,1.53)
 # West climbing arcade. Lower gallery has a separate opening.
 sub='71  见山楼 · 爬山廊'
 for seg,(a,b) in enumerate(zip(net.paths[25][3],net.paths[25][3][1:])):
    a,b=V(a),V(b);D=(b-a).xy.length;n=round(D/.352)
    for i in range(n):
        p=a.lerp(b,(i+.5)/n)
        box(p-Z*.10,(D/n-.003,1.78,.213),stone if seg!=2 else dark,atan2(b.y-a.y,b.x-a.x))
    for f in [-1,1]:
        p=a+Y*f*.8;q=b+Y*f*.8
        bar(p-Z*.178,q-Z*.178,.179,.34,dark)
        if seg or f>0:grille(p,q,.796,max(2,round(D/.55)))
        if seg==2:continue
        for j in range(max(1,round(D/2.2))):col(p.lerp(q,j/max(1,round(D/2.2))),2.61)
        bar(p+Z*2.55,q+Z*2.55,.197,.197,mah)
        for j in range(round(D/.16)):
            g=a.lerp(b,j/round(D/.16))
            tube([g+Z*3.13,g+Y*.692*f+Z*2.811,g+Y*1.16*f+Z*2.717],.091,wtR.choice(tile),7)
        bar(a+Z*3.13,b+Z*3.13,.189,.23,ridge)
 flush()
 sub='72  香洲 · 舫首与船舱'
 # Bow faces east. Side elevations taper to a stone waterline.
 hull=[(-49.92,-2.13),(-35.2,-2.13),(-33.2,-1.87),(-32.62,-1.37),(-32.62,1.37),(-33.2,1.87),(-35.2,2.13),(-49.92,2.13)]
 for f0,f1,z0,z1,m in [(.899,.963,-2.31,-.916,old),(.965,1.,-.916,-.61,gran),(1.024,1.024,-.615,-.427,stone)]:
    surf([(x,8+d*f,z) for f,z in [(f0,z0),(f1,z1)] for x,d in hull],2,len(hull),m,True,False,True)
 for sign in [-1,1]:
    for j in range(16):
        box((-49.3+j*.927,8+2.127*sign,-.718),(.919,.071,.227),gran if j%3 else stone)
    bench(V((-36.21,8+1.897*sign,-.422)),V((-33.43,8+1.897*sign,-.422)))
 for a,b in [(-51,-49.89),(-32.68,-31)]:
    for k in [-1,0,1]:slab(((a+b)*.5,8+.578*k,-.518),(b-a,.567,.202),stone,.011)
 z=-.418
 timber(-37.48,8,z,1.957,1.792,3.145,1)
 cope(-37.48,8,z+3.312,2.883,2.752,.843,1.452)
 plaque(V((-35.371,8,z+2.864)),pi/2,'洲香')
 for f in [-1,1]:
    a=V((-44.536,8+1.727*f,z))
    frame(a,a+X*5.1,2.498,8,False,.715)
    for j in range(4):col(a+X*j*1.7,2.609,mah,.082)
    bench(a-Y*f*.339,a-Y*f*.339+X*4.95)
    frame(V((-39.4,8+1.813*f,z)),V((-35.66,8+1.813*f,z)),.53,6,False,0)
 cope(-41.956,8,z+2.63,2.711,2.32,.109,.88,False)
 for f in [-1,1]:
    box((-47.263,8+f*1.94,z+1.813),(5.093,.223,3.637),lime)
    for k in [-1,1]:
        box((-47.26+2.454*k,8+f*1.568,z+1.495),(.232,.941,2.994),lime)
    box((-47.26+2.454*f,8,z+3.267),(.242,4.098,.825),lime)
    frame(V((-49.661,8+1.921*f,z+3.63)),V((-44.9,8+1.921*f,z+3.63)),1.971,7,True,.396)
    frame(V((-47.26+2.405*f,6.094,z+3.63)),V((-47.26+2.405*f,9.906,z+3.63)),1.971,6,True,.39)

 for f in [-1,1]:
    box((-47.26+f*2.416,8,z+2.78),(.184,2.27,.197),mah)
    for t in [-1,1]:box((-47.26+f*2.416,8+t*1.122,z+1.376),(.158,.158,2.761),mah)
 cope(-47.26,8,z+5.737,3.282,2.78,.593,1.375)
 flush()
 sub='73  小飞虹 · 三间八柱'
 a0=-24.5
 for i in range(4):
    x=a0+3.5*i;z=-.5 if i in [0,3] else -.205
    for side in [-1,1]:
        a=V((x,-9.5+side*.986,z))
        col(a,2.68,vermilion,.091)
        box(a-Z*.96,(.296,.316,1.926),gran)
        box(a-Z*.327,(.433,.425,.198),stone)
        if i==3:continue
        b=V((x+3.5,a.y,-.205 if i<2 else -.5))
        grille(a,b,.774,7,True)
        grille(a+Z*2.19,b+Z*2.19,.421,9,False,True)
        bar(a+Z*2.605,b+Z*2.605,.21,.195,dark)
        bar(a-Z*.201,b-Z*.201,.275,.267,gran)
        def bridge(u,t):
            return a.lerp(b,u)+Y*side*(1.739*t-.986)+Z*(3.372-.919*t+.244*t*t)
        surf([bridge(u,k/6) for u in [0,1] for k in range(7)],2,7,tile[0])
        for j in range(23):
            tube([bridge(j/23,k/6) for k in range(7)],.063,wtR.choice(tile),7)
            if j%2==0:tube([bridge(j/23,k/4)-Z*.115 for k in range(5)],.057,mah,6)
            tube([bridge(j/23,1),bridge(j/23,1)+Y*side*.095],.077,caulking,8)
        bar(bridge(0,1)-Z*.109,bridge(1,1)-Z*.109,.128,.154,mah)
        if side<0:
            bar(bridge(0,0),bridge(1,0),.18,.211,ridge)
            for j in range(9):
                bar(a.lerp(b,j/9)+Y*.985-Z*.121,a.lerp(b,(j+1)/9)+Y*.985-Z*.121,2.22,.233,stone)
 plaque(V((-19.25,-8.371,2.201)),pi,'虹飛小')
 sub='74  小沧浪 · 南窗北槛'
 z=-.5
 landing(-19.25,-18.6,z,12.1,4.188)
 timber(-19.25,-18.6,z,5.16,1.857,2.734,3)
 for i in range(4):
    x=-24.41+i*3.44
    for y in [-20.45,-16.75]:
        box((x,y,-1.447),(.284,.314,1.89),gran)
        box((x,y,-.89),(.412,.466,.248),stone)
    if i==3:continue
    a=V((x,-16.75,z));b=a+X*3.44
    grille(a,b,.723,6)
    frame(a-Y*3.694,b-Y*3.694,2.549,6,False,.564)
    grille(a+Z*2.259,b+Z*2.259,.399,9,False,True)
    if i!=1:bench(a-Y*.276+X*.105,b-Y*.276-X*.105)
 plaque(V((-19.25,-16.617,z+2.37)),pi,'浪滄小')
 cope(-19.25,-18.6,z+2.922,6.407,2.687,.232,1.105,False)
 for f in (-1,1):
    x=-19.25+f*7.93
    box((x,-14.11,.92),(.148,6.264,2.98),lime)
    box((x,-14.11,2.439),(.392,6.384,.165),tile[2])
    box((-19.25+f*6.20,-18.6,z-.117),(2.196,1.97,.224),gran)
 flush()
Wcourt()
