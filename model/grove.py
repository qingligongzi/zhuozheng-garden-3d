# Shoreline forest, nearer specimens retain finer branching.
sub='11  林泉 · 枝影'
tips=[]
stand=[(-8.4,-5.11),(8.86,-3.41),(9.51,3.43),(-8.71,5.87),(5.731,-8.63),(-5.286,-9.56),(12.3,8.59),(15.61,4.27),(18.73,9.652),(22.7,4.58),(27.21,9.482),(31.64,5.95),(34.3,10.74),(38.1,5.81),(47.19,13.93),(49.15,17.32),(43.28,29.76),(45.43,33.9),(50.1,5.51)]
stand=stand[:-2]+[(50.1,5.51),(-7,35),(6,33),(-12,44),(5,43),(20,36),(23.5,45.6),(32,40),(-21,36),(-47,39),(-36,11),(-54,50),(41,53)]
far=[(x,U(-23,-21)) for x in range(-63,50,5)]+[(x,U(-5,1.9)) for x in range(11,40,5)]+[(x,64-max(0,(x+14)*.17)+U(-.53,1.54)) for x in range(-56,52,4)]+[(-67,y) for y in range(-21,59,4)]+[(-61,y) for y in range(-11,47,7)]+[(-53,y) for y in range(-15,11,5)]+[(x,y) for x in (-13,-7,0,6,17,22,28) for y in (34,46)]+[(50,y) for y in range(33,54,5)]
for j,(x,y) in enumerate(stand+far):
    near=j<len(stand);rad=U(.136,.393);h=U(4.37,7.587) if near else U(4.45,9.231)
    if (x-29)**2+(y-1)**2<15 or (x-30)**2+(y-31)**2<12 or (x-1)**2+(y-31)**2<14:continue
    if (-24<x< -14 and y<0) or net.nearest(x,y)[0]<1.09 or (-56<x<-30 and 46<y<59) or (-51<x<-30 and 5<y<11):continue
    p=V((x,y,terrain(x,y)-.29))
    if x==-36 and y==11:p.x=-49.58;p.y=11.22
    q=p+V((U(-1.174,1.128),U(-1.121,1.135),h))
    trunk([p,p+Z*.636,p.lerp(q,.44)+Y*.28,p.lerp(q,.675)-X*.39,q],[rad*1.641,rad*1.14,rad,.805*rad,rad*.456],bark,14,.096,.41)
    if near:
        for k in range(5):
            t=k*1.26
            v=V((cos(t),sin(t),0));trunk([p+Z*.99,p+v*.37+Z*.26,p+v*.81+Z*.068],[rad*.64,rad*.43,.022],bark,8,.103,.19)
    # Keep the botanical habit consistent from the trunk to each terminal shoot.
    willow=(x,y) in [(-47,37),(-36,11),(-21,36),(6,33),(34.3,10.74),(12.3,8.59)]
    family=0 if willow else 2 if -9<x<9 and y>26 else 1+(j*37+int(abs(y)))%3
    spread,lift,phase=[(1.08,.76,.43),(.86,.958,.19),(1.18,.79,.084),(.94,1.264,-.17)][family]
    treeTag=(family,j)
    for i in range(6):
        a=i*2.4+U(-.25,.25)
        branch(q.lerp(p,U(.003,.35)),V(((2.27+.59*sin(j+2*a))*spread*cos(a),(2.382+.476*cos(j*1.64+a))*spread*sin(a),U(.61,2.811)*lift+phase)),rad*.42,3 if near and i%2 else 2,.93 if near else .52)
    if j%6==0:flush()
flush()
sub='36  竹影与水际菖蒲'
for cx,cy,count in [(49.33,19.15,17),(45.78,30.34,19),(50.26,31.7,11),(48.15,13.84,14),(36,5.39,13),(14,2.87,9)]:
 for j in range(count):
    q=V((cx+U(-1,1),cy+U(-.838,.838),-.68));u=V((U(-.192,.192),U(-.168,.168),1));r=U(.022,.046)
    for k in range(R.randint(11,17)):
        p=q;q=q+u*U(.273,.473)
        rod(p,q,r,green[1],7);rod(q-Z*.023,q,r*1.26,green[3],7);r*=.967
        if k<4 or rr()<.31:continue
        a=U(0,tau);v=V((cos(a),sin(a),U(-.29,.32)))*U(.3,.92)
        tube([q,q+v*.54+Z*.092,q+v],[.012,.006,.003],green[0],5)
        for b in range(12):
            f=.25+b*.061
            blade(q+v*f+Z*(sin(pi*f)*.092),v*.176+V((U(-.19,.19),U(-.157,.15),U(-.237,.033))),U(.012,.027),choice(green[:6]),True)
    if j%6==1:flush()
flush()
# A series of overlapping rafts, with open water between.
sub='09  荷塘 · 花叶'
for cx,cy,n,rx,ry in [(-38,13,42,4.1,2.16),(-45,15,22,3,2),(-33,16,28,3.38,2.41),(-37,44,31,3.35,1.65),(-32,24,31,3,3),(-41,25,31,4,3),(-28,33,37,4,2),(-19,22,24,5,3),(12,30,25,2,4),(29,26,20,3,2),(-5,12,35,5,2.87),(4,11,39,3.9,2.11),(11.95,12.57,47,4.55,2.5),(22,13.81,36,4,2.78),(32.75,14.56,49,5.94,2.63),(38.32,17.48,32,3.31,3.731),(39.935,24.44,22,1.815,2.1),(43.01,6.11,16,1.87,1.614),(16,23,29,5.52,1.743)]:
    for i in range(n):
        a=U(0,tau);d=rr()**.627;x=cx+cos(a)*d*rx;y=cy+sin(a)*d*ry
        if (0<x<39 and y<edgeY(x)+.41) or net.nearest(x,y)[0]<.45:continue
        propose(pad,x,y,water+choice([.025,.037,U(.34,1.04)]),U(.162,.483))
        if i in (1,7,22):propose(flower,x+.079,y-.108,U(-.47,-.035),U(.113,.17))
    flush()
log('groves')
run('living.py')
run('canopy.py')
def captured(x,y,z,size,tilt=.38):
    library.place(choice(['rock_moss_set_02','rock_moss_set_01']),R.randrange(6),(x,y,z),size,(U(-tilt,tilt),U(-tilt,tilt),U(-pi,pi)))
def bush(x,y,z,sc):
    library.place('shrub_02',R.randrange(4),(x,y,z),sc,(U(-.153,.153),U(-.1,.134),U(-pi,pi)))
def fern(x,y,z,sc):
    library.place('fern_02',R.randrange(3),(x,y,z),sc,(.082,-.095,U(-pi,pi)))
for j in range(45):
    xx=U(8.62,39.15)
    library.place("shrub_03",j%3,(xx,lane(xx)-U(1.222,1.564),-.597),U(1.0,2.54),(.02,.07,U(-pi,pi)))
for i in range(137):
    x=U(-18,38);y=U(-11.97,4.13)
    if (-24<x< -14 and y<0) or net.nearest(x,y)[0]<1.06 or abs(x)<7.95 and y> -6 or abs(x)<4.45:continue
    bush(x,y,-.699,U(.98,3.11))
    if i%2:fern(x+.38,y-.321,-.568,U(.73,1.29))
for i in range(69):
    x=U(8.64,38.72);y=lane(x)-U(1.96,3.358)
    sc=.56+2.36*exp(-((x-28)/6.5)**2)
    captured(x,y,-.544,(U(1,1.92),U(.819,1.33),sc*U(.883,1.74)))
    fern(x,y+.336,-.498,U(.514,1.191))
    if i%2:bush(x,y-.469,-.527,U(1.07,2.25))
for i in range(85):
    x=U(21.11,37.5);y=U(-3.17,4.833)
    captured(x,y,-.274+1.21*exp(-((x-29)/5.8)**2-((y-1.1)/3.2)**2),(U(1.497,3.071),U(1.392,3.111),U(2.41,4.046)))
# Stones at both water lines, small plants breaking the capillary band.
for A0 in range(4):
 for i in range([47,72,48,12][A0]):
    if A0==0:x=7.29+i*.69;y=edgeY(x)-.1
    elif A0==1:x=-22+i*.88;y=other(x)
    elif A0==2:y=-5+i*.926;x=cape(y)
    else:x=-7-i*1.09;y=7.746
    if A0==1 or net.nearest(x,y)[0]<1.02 or A0==2 and abs(y-9.15)<1.64:continue
    sc=U(.625,1.051) if not A0 else U(1.08,1.914)
    captured(x,y,-1.07,(sc*1.36,sc*1.029,U(1.34,1.96)))
    if not A0:
        if y-lane(x)>1.53:fern(x,y-.08,-.59,U(.55,1.122))
        if i%2==0:bush(x,y+.058,-.713,U(.435,.99))
    else:
        fern(x,y,-.594,U(1.01,1.54))
        if i%2==0:bush(x,y+.114,-.675,U(1.25,2.16))
    if i%3:captured(x+.237,y+.332,-1.366,(sc,.849,U(.567,1.156)))
for x0,y0,h in [(29,1.1,2.75)]:
    for i in range(27):
        a=i*2.399;r=U(2.42,4.68)
        x=x0+cos(a)*r;y=y0+sin(a)*r
        z=h*max(0,1-(r-2.3)/2.59)-.86
        captured(x,y,z,(U(1.7,3.11),U(1.23,2.469),U(1.72,2.836)))
        bush(x,y,z+.42,U(1.32,2.43))
for i in range(47):
    x=U(47.48,49.49);y=U(1,36)
    if net.nearest(x,y)[0]<1.12 or abs(y-9.15)<3.05 or abs(y-25)<5.1:continue
    bush(x,y,-.626,U(1.14,2.334));fern(x-.47,y,-.492,1.14)
for i in range(24):
    x=U(-18,17)
    if x> -11 and net.nearest(x,-13)[0]>2.9:bush(x,U(-14,-12),-.61,U(2.388,4.53))
# Shore plants are spaced off the actual swept corridor.
for i,P in enumerate(net.polys):
    for a,b in zip(P,P[1:]+P[:1]):
        n=math.ceil(math.dist(a,b)/1.13)
        for j in range(n):
            x,y=V(a).lerp(V(b),j/n)
            if abs(x)>65 or y>65 or y<-18 or net.nearest(x,y)[0]<1 or i==4 and x>-10:continue
            z=terrain(x,y) if i<2 else -.68
            captured(x,y,z-.56,(U(1.15,2.18),U(1.27,2.31),U(1.05,2.13)))
            if rr()<.52:fern(x+.24,y,z-.02,U(.68,1.42))
            if rr()<.47:bush(x,y+.44,z-.22,U(.95,2.15))
for idx,(_,w,k,P) in enumerate(net.paths):
    if k:continue
    for a,b in zip(P,P[1:]):
        for j in range(math.ceil(math.dist(a,b))):
            x,y,z=V(a).lerp(V(b),rr())
            d=Z.cross((V(a)-V(b)).normalized())*choice([-1,1])*U(1.91,2.92)
            x+=d.x;y+=d.y
            gap,_,_=net.nearest(x,y)
            if gap<.8 or (x>43 and y<30) or (abs(x)<9 and y>-6 and y<10):continue
            h=terrain(x,y)
            if idx in (2,3,5,6,16):captured(x,y,h-.28,(U(.7,1.93),U(.8,1.81),U(.9,2.56)))
            bush(x,y,h-.21,U(1.13,min(3.38,1.96*gap)))
            fern(x-.23*d.x,y-.23*d.y,h-.06,U(.71,1.16))
# Free-form pierced limestone with narrow bridges between overlapping voids.
sub='66  太湖石 · 窦穴与皱脊'
def taihu(x,y,z,r,angle):
    u=X*cos(angle)+Y*sin(angle);v=Z.cross(u)
    for off,h,sx,sy in [(0,.68,.63,.51),(.36,1.35,.46,.51),(-.46,1.25,.31,.37)]:
        pts=[];phase=U(0,6)
        for j in range(33):
            a=j*tau/32
            p=V((x,y,z))+r*(u*(off+sx*cos(a)+.049*cos(5*a+phase))+Z*(h+sy*sin(a)+.061*sin(4*a))+v*.12*sin(3*a+phase))
            for k in range(13):
                t=k*tau/13
                d=.247+.061*sin(5*a+phase)+.068*cos(3*a-2*t)+U(-.041,.041)
                pts.append(p+r*d*((u*cos(a)+Z*sin(a))*cos(t)+v*1.37*sin(t)))
        surf(pts,33,13,choice(rocks[:2]),True,True)
for x,y,r,a in [(11.1,4.23,.89,.48),(19.8,5.03,1.18,-.45),(35.4,6.16,.99,.71),(23,37,.91,.6),(5.6,35.97,1.17,.34),(-6,43,.97,.21),(-16,35,.87,-.16),(-12,-3,1.12,1.13),(19,-15,1.31,.92),(-56,40.82,.87,.33)]:
    taihu(x,y,terrain(x,y)-.31,r,a)
flush()
sub='67  垂柳 · 水梢'
for x,y in [(-47,37),(-36,11),(-21,36),(6,33),(34.3,10.74),(12.3,8.59)]:
    for k in range(49):
        a=k*2.4;f=V((cos(a),sin(a),0));p=V((x,y,terrain(x,y)+U(4.9,6.45)))
        if x==-36 and y==11:p.x=-49.58;p.y=11.22
        q=p+f*U(1.71,3.91)+Z*U(.13,.76)
        if (7<q.x<40 and abs(q.y-lane(q.x))<1.78) or net.nearest(q.x,q.y)[0]<.94:continue
        tube([p,q-Z*.31,q],[.052,.025,.013],bark,6)
        end=q-Z*U(1.92,4.14)+f*.218
        points=[q.lerp(end,k/12)+f*.132*sin(k*.368) for k in range(13)]
        tube(points,.0071,bark,4)
        for k in range(28):
            u=q.lerp(end,k/28)+f*.132*sin(k*.158)
            blade(u,(f*U(-.172,.155)-Z*U(.13,.26)),.023,choice(green[:5]),False)
flush()
