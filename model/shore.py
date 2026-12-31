def chipped(corners,m):
    mid=sum(corners,V((0,0,0)))*.25
    P=[]
    for j,p in enumerate(corners):
        u=(corners[j-1]-p).normalized();v=(corners[(j+1)%4]-p).normalized()
        P.extend([p+u*U(.009,.044),p+v*U(.009,.041)])
        if rr()<.54:
            q=p.lerp(corners[(j+1)%4],U(.28,.7));P.extend([q-v*.048,q+u*U(.008,.027)-Z*.006,q+v*.038])
    verts=[p-Z*.1 for p in P]+[p-Z*U(.007,.021) for p in P]+[p+(mid-p).normalized()*U(.006,.02) for p in P]
    surf(verts,3,len(P),m,True,False,True)
from banks import lane,edgeY,roadZ,other,cape
import re
from mathutils import Matrix
# Reuse the original pavilion and its old tree in a single east-shore frame.
with bpy.data.libraries.load(str(Path('Wuzhu_core.blend').resolve()),link=False) as (lib,dst):
    dst.collections=lib.collections
for co in dst.collections:
    co.name='4'+str(int(co.name[:2])%10)+'  东岸 · '+co.name[4:]
    s.collection.children.link(co)
    for ob in co.objects:
        ob.matrix_world=Matrix.Translation((48,25,0))@Matrix.Rotation(-pi/2,4,'Z')@ob.matrix_world
        mat=ob.active_material
        if mat:
            match=bpy.data.materials.get(re.sub(r'\.\d{3}$','',mat.name))
            if match:ob.active_material=match
bpy.context.view_layer.update()
for mat in list(bpy.data.materials):
    if not mat.users and re.search(r"\.[0-9]{3}$",mat.name):bpy.data.materials.remove(mat)
for im in list(bpy.data.images):
    if not im.users:bpy.data.images.remove(im)
sub='08  水庭与山脚'
box((0,-6.22,-1.35),(29,22.8,1.652),moss)
for j in range(16):
 for i in range(-6,6):box(((i+.5)*.677,-5.66-j*.58,-.526),(.667,.57,.049),choice(pavers))

# Deeply modelled littoral margins. Real open inlet and unbroken water underneath the span.
def land(points,M=moss):
    for (x,y,z),(a,b,c) in zip(points,points[1:]):
        quad((x,y,-2.2),(a,b,-2.2),(a,b,c),(x,y,z),M)
def ribbon(A,B,m):
    for j in range(len(A)-1):quad(A[j],A[j+1],B[j+1],B[j],m)
def strip(A,B,m=moss):
    land(A,m);ribbon(A,B,m)
A=[(x,edgeY(x),-.692+.058*sin(x*1.89)) for x in np.linspace(6.53,39.54,110)]
strip(A,[(x,-14,-.581) for x,y,z in A])
A=[(x,7.84+sin(x)*.64,-.53) for x in np.linspace(-14.4,-6.5,40)]
strip(A,[(x,-14,-.52) for x,y,z in A])
A=[(cape(y),y,-.54) for y in np.linspace(-7,41,151)]
strip(A,[(60,y,-.534) for x,y,z in A])
box((22,-10,-1.3),(73,8.1,1.412),moss)
box((53,16,-1.262),(10,57,1.386),moss)
box((48,25,-1.12),(7.28,7.28,1.21),stone)
for x in (39.36,47.6):box((x,9.15,-1.22),(.59,3.06,1.45),stone)
flush()
# A varied bond with dark mortar and individually mitred long edging.
sub='31  南岸 · 金山石道与踏步'
def stair(x,y,z,l,w):
    slab((x,y,z-.08),(l-.005,w,.16),stone,.009)
for j in range(5):stair(6.62+.33*(j+.5),6.54,-.09*(j+1),.33,2.26)
box((7.39,6.54,-.874),(1.68,2.211,.767),gran)
def paved(a,b,count,axis,width,height,bridge=False):
    step=(b-a)/count
    def patch(x0,x1,left,right,t,thick,m):
        pp=[(x,axis(x)+w,height(x)+t) for x,w in [(x0,left),(x1,left),(x1,right),(x0,right)]]
        geom(pp+[(x,y,z-thick) for x,y,z in pp],[(0,1,2,3),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3),(7,6,5,4)],m)
    for i in range(count):
        x=a+step*i;y=x+step
        patch(x,y,-width,width,-.055,.305 if bridge else .24,gran if bridge else old)
        cut=U(-.27,.27) if not bridge else 0
        for u,v in [(-width+.15,cut),(cut,width-.15),(-width,-width+.144),(width-.144,width)]:
            if bridge:patch(x+.004,y-.004,u+.003,v-.003,U(-.002,.002),.068,stone)
            else:
                corners=[V((xx,axis(xx)+vv,height(xx)+U(-.003,.001))) for xx,vv in [(x+.004,u+.003),(y-.004,u+.003),(y-.004,v-.003),(x+.004,v-.003)]]
                chipped(corners,choice(pavers) if abs(v-u)>.24 else stone)
paved(8.27,39.44,52,lane,1.104,lambda x:-.45)
# Stone slab bridge flanked by coursed piers, low framed balustrades and square finials.
sub='32  倚虹桥 · 青石栏板'
paved(39.44,47.36,12,lane,1.24,roadZ,True)
for i in range(7):
    x=39.44+1.32*i
    if i in [2,4]:
        box((x,9.15,-1.32),(.32,2.42,1.512),stone)
        box((x,9.15,-.658),(.58,2.528,.21),gran)
    for d in [-1,1]:
        y=9.15+d*1.12;z=roadZ(x)
        slab((x,y,z+.334),(.191,.196,.834),gran,.009)
        slab((x,y,z+.69),(.221,.225,.068),stone,.006)
        slab((x,y,z+.776),(.186,.19,.109),stone,.017)
        if i==6:continue
        for h,w,v,m in [(.081,.17,.15,stone),(.584,.18,.117,gran),(.395,.091,.233,stone),(-.159,.234,.28,stone)]:
            lo=x+.086
            hi=x+1.234
            vtx=[(u,y+t*w*.5,roadZ(u)+h+dz*v*.5) for dz in (-1,1) for u,t in ((lo,-1),(hi,-1),(hi,1),(lo,1))]
            geom(vtx,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
        for off in [.27,1.05,.66]:
            box((x+off,y,roadZ(x+off)+.227),(.081,.1,.19),gran)
paved(47.36,47.46,1,lane,1.164,lambda x:-.45)
flush()
# Landing and paved apron round the pavilion.
for j in range(16):
 for i in range(16):
    x=43.26+.512*i;y=21.158+.511*j
    if abs(x-48)<3.711 and abs(y-25)<3.73:continue
    slab((x,y,-.501),(.51,.508,.1),choice(pavers),.004)
box((47.04,25,-.859),(8.057,8.208,.61),gran)
for j in range(11):
    slab((42.976,21.24+j*.744,-.41),(.152,.73,.227),gran,.011)
sub='33  东岸 · 花窗复廊'
# West and east faces, double passage, interrupted parapets and framed fretwork.
for j in range(54):
    y=4.25+j*.63
    for x in [51.52,52.15,52.78,53.73,54.36,54.99]:
        slab((x,y,-.51),(.625,.625,.119),choice(pavers),.004)
box((53.28,21,-.832),(4.528,34,.637),stone)
def screen(y):
    for z,h in [(.019,1.089),(2.672,1.45)]:
        box((53.22,y,z),(.247,2.52,h),lime)
    for d in [-1,1]:
        box((53.22,y+d*.89,1.255),(.248,.748,1.389),lime)
        box((53.22,y+d*.52,1.255),(.29,.064,1.424),old)
        box((53.22,y,1.255+d*.686),(.29,1.08,.076),old)
    for i in range(-2,3):
        box((53.23,y+i*.204,1.255),(.048,.034,1.368),old)
        for k in range(3):
            z=.84+k*.41
            box((53.23,y+i*.204,z),(.047,.194,.031),old)
            box((53.23,y+i*.204+.09,z+.1),(.045,.027,.212),old)
    box((53.22,y,-.223),(.307,2.516,.427),old)
for j in range(14):
    y=4.11+2.52*j;screen(y+1.26)
    if 20<y<30 or 6<y<12:continue
    for x in [51.28,55.17]:
        rod((x,y,-.443),(x,y,2.67),.092,mah,12)
        rod((x,y,-.45),(x,y,-.27),.158,gran,12)
        box((x,y+1.26,2.423),(.144,2.54,.22),dark)
        box((x,y+1.26,2.206),(.085,2.54,.07),mah)
        box((x,y+1.26,-.083),(.34,2.46,.088),mah)
        for d in (.26,2.26):box((x,y+d,-.29),(.158,.12,.332),gran)
        for d in (-1,1):rod((x,y,1.945),(x,y+d*.386,2.413),.054,mah,8)
for d in [-1,1]:
 def eave(t,y):return V((53.22+d*2.48*t,y,3.724-1.048*t-.48*t*(1-t)))
 for j in range(14):
    y=3.72+j*2.55
    if 22<y<26 and d<0:continue
    surf([eave(k/8,y+2.55*i) for i in [0,1] for k in range(9)],2,9,tile[0])
    for i in range(17):
        tube([eave(k/6,y+i*.15) for k in range(7)],.052,choice(tile),6)
        if i%2==0:tube([eave(k/4,y+i*.15)-Z*.093 for k in range(5)],.055,dark,6)
# The seam between the gallery eave and the pavilion lies under the main roof.
for j in range(40):
    y=22.08+j*.15
    tube([(53.25,y,3.698),(52.352,y,3.251),(51.477,y,3.051),(50.88,y,3.02)],.057,tile[j%4],6)
    if j%2==0:rod((53.26,y,3.568),(50.6,y,2.828),.066,mah,6)
for u in [50.95,51.96]:
    box((u,25,2.861+(u-50.95)*.23),(.136,6.02,.23),dark)
quad((50.777,21.91,2.946),(53.28,21.91,3.64),(53.28,28.11,3.64),(50.777,28.11,2.946),tile[0])
box((53.22,21.57,3.69),(.227,36,.216),ridge)
box((55.82,21,1.17),(.24,45,5.2),lime)
flush()
# A riverside half-pavilion, an open distant mountain pavilion and a hexagonal roof.
def shade(x,y,z,r,n,ang,high):
    w=r*cos(pi/n);h=r*sin(pi/n)
    for i in range(n):
        a=ang+i*2*pi/n;t=V((cos(a),sin(a),0));u=V((-sin(a),cos(a),0))
        q=V((x,y,z))+t*w-u*h
        rod(q,q+Z*(high+.18),.112,mah,14)
        rod(q,q+Z*.21,.167,stone,12)
        for dh,b in [(-.27,.12),(0,.193),(.19,.081)]:
            beam(q+Z*(high+dh),q+u*(2*h)+Z*(high+dh),.166,b,dark)
        for j in range(11):
            b=q+u*h*2*(j+.5)/11
            rod(b+Z*(high-.27),b+Z*high,.023,mah,6)
        def roof(p,f):
            return V((x,y,z+high+.125))+ (t*w+u*(h*p))*1.39*f+Z*(r*.91*(1-f)**2+.49*p**6*f**4)
        surf([roof(j/14,k/10) for k in range(11) for j in range(-14,15)],11,29,tile[1])
        for j in range(-14,15):
            tube([roof(j/14,k/10) for k in range(2,11)],.057,tile[j%4],6)
            if j%2==0:tube([roof(j/14,k/10)-Z*.103 for k in range(4,11)],.056,mah,6)
        tube([roof(-1,k/15)+Z*.086 for k in range(16)],.097,ridge,8)
        tube([roof(j/14,1) for j in range(-14,15)],.09,dark,8)
    q=V((x,y,z+high+.12+r*.91));rod(q,q+Z*.46,.106,ridge,12)
    lump(q+Z*.394,(.164,.164,.218),tile[0],2)
sub='34  倚虹亭 · 临池'
for i in range(7):
 for k in range(7):
    slab((47.712+i*.533,7.626+k*.508,-.492),(.526,.503,.085),choice(pavers),.003)
box((49.32,9.15,-.851),(3.83,3.61,.639),gran)
shade(50.4,9.15,-.45,2.347,4,0,3.24)
for d in [-1,1]:
    box((49.87,9.15+d*1.65,-.048),(2.26,.337,.094),mah)
    for x in [49.14,50.64]:
        box((x,9.15+d*1.65,-.255),(.164,.176,.373),gran)
    for j in range(8):
        x=49.05+j*.253
        rod((x,9.15+d*1.65,.011),(x-.16,9.15+d*1.78,.591),.023,mah,8)
    rod((48.77,9.15+d*1.78,.59),(51.02,9.15+d*1.78,.59),.07,dark,9)
box((48.63,9.15,2.38),(.096,1.49,.49),dark)
printHan('亭虹倚',(48.571,9.15,2.391),.356,brass,-pi/2)
sub='35  对岸 · 岛亭与黄石山'
for x,y,z,r,n,a in [(29,1.1,2.75,2.62,4,.11)]:
    for i in range(15):
        t=i*tau/15
        rock(x+cos(t)*3,y+sin(t)*2.81,-.63,U(1.8,3.12),U(1.76,2.68),U(z*.51,z*.88),2)
    box((x,y,(z-.88)*.5),(4.31,4.31,z+.88),rocks[1])
    box((x,y,z-.144),(4.83,4.83,.288),gran)
    shade(x,y,z,r,n,a,2.93)
# Side channel edge at the end of the inlet.
for y in np.arange(-5.8,10.2,.778):rock(39.19+.337*cos(y*1.4),y,-1.03,1.026,1.121,U(.61,1.134),2)
flush()
