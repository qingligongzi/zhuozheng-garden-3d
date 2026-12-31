# Two fitted interiors. Z is the top of each timber floor.
paper=M('宣纸 · folio',(.68,.55,.351),.735)
indigo=M('靛青 · 书衣',(.03,.065,.09),.77)
ink=M('歙砚 · ink',(.028,.024,.023),.46)
silk=M('竹帘 · weaving',(.337,.189,.058),.69)
def chamberwork():
 global sub
 saved=R.getstate()
 def table(x,y,z,w,d,h=.813):
    for t,r,a,b,m in [(0,.052,w,d,rose),(-.052,.019,w-.018,d-.013,edge),(-.071,.085,w-.095,d-.095,rail)]:
        slab((x,y,z+h+t-r*.5),(a,b,r),m,.005)
    for f in [-1,1]:
        for e in [-1,1]:
            a,b=x+f*(w*.5-.089),y+e*(d*.5-.079)
            slab((a,b,z+h*.45),(.076,.071,h*.898),rose,.01)
            slab((a,b,z+.043),(.094,.087,.073),rail,.01)
            slab((a,b,z+h-.139),(.098,.097,.047),edge)
            for t in [0,.058]:
                spiral(V((a-.095*f,b,z+h-.21+t)),X*f,Z,.056,edge,.011)
        box((x+f*(w*.5-.089),y,z+.215),(.034,d-.158,.039),edge)
        box((x,y+f*(d*.5-.079),z+h-.178),(w-.17,.032,.045),edge)
    return z+h
 def books(x,y,z,n):
    for j in range(n):
        a=R.uniform(-.16,.13);q=z+j*.034
        slab((x,y,q+.016),(.296,.181,.026),paper,.002,a)
        for d in [.002,.031]:slab((x,y,q+d),(.309,.192,.004),indigo,.001,a)
        slab((x+.085,y,q+.034),(.071,.027,.002),paper,.0005,a)
        for i in range(5):
            b=i*.037-.073;box((x-.149*cos(a)-b*sin(a),y-.149*sin(a)+b*cos(a),q+.017),(.019,.004,.036),silk,a)
 def vessel(x,y,z,r,glaze):
    lathe(x,y,z,[(a*r,b*r) for a,b in [(0,.61),(.12,.62),(.24,.55),(.91,.95),(1.42,1),(1.59,.91),(1.83,.46),(2.25,.41),(2.48,.56),(2.53,.53),(2.53,.46),(2.29,.338),(2.08,.317),(2.06,0)]],glaze,36)
    for a,b in [(.125,.625),(1.53,.959),(1.571,.938),(2.47,.554)]:ring((x,y,z+r*a),r*b,r*.026,blue if glaze==milk else brass,Z,34)
    for j in range(14):
        t=j*tau/14
        tube([V((x+r*b*cos(t+e),y+r*b*sin(t+e),z+r*a)) for a,b,e in [(.76,.878,0),(1, .97,.104),(1.32,1.002,0),(1.04,.97,-.104),(.76,.878,0)]],.0025,blue if glaze==milk else rail,5)
 def teaSet(x,y,z):
    slab((x,y,z+.021),(.668,.349,.042),rail,.008)
    for dy in [-1,1]:slab((x,y+dy*.162,z+.05),(.654,.017,.023),edge)
    z+=.043
    for dx in (-.21,.016,.221):
        bowl(x+dx,y-.087,z,.061,milk)
        lathe(x+dx,y-.087,z+.027,[(0,.049),(.001,0)],tea)
    x-=.069;y+=.057
    lathe(x,y,z,[(0,.061),(.013,.07),(.038,.096),(.077,.102),(.114,.084),(.127,.071),(.132,.076),(.138,.061),(.145,.014),(.161,.018),(.174,.008),(.176,0)],earth,40)
    tube([V((x+a,y,z+b)) for a,b in [(.068,.048),(.122,.084),(.14,.121),(.179,.132)]],[.035,.024,.016,.014],earth,12)
    ring((x-.111,y,z+.074),.053,.011,earth,Y)
 def lantern(x,y,z,L):
    rod(V((x,y,z)),V((x,y,z-L)),.013,rail,7)
    z-=L+.38
    for t,r,h,m in [(0,.175,.039,rail),(.039,.151,.347,cloth),(.386,.188,.033,edge),(.419,.138,.029,rail)]:
        lathe(x,y,z+t,[(0,r),(h,r),(h,0)],m,8)
    for f in range(8):
        a=f*pi/4;v=V((x+.15*cos(a),y+.15*sin(a),z))
        rod(v,v+Z*.411,.008,rail,6)
        if f%2==0:tube([v,v-Z*.06,v-Z*.16],[.004,.012,.009],red,7)
    light=bpy.data.lights.new('楼中绢灯','POINT');light.energy=8;light.color=(1,.61,.362);light.shadow_soft_size=.32
    ob=bpy.data.objects.new('灯下',light);s.collection.objects.link(ob);ob.location=(x,y,z-.083)
 def fill(x,y,z,w,power):
    light=bpy.data.lights.new('窗纸散射','AREA');light.shape='RECTANGLE';light.size=w;light.size_y=.92;light.energy=power;light.color=(1,.918,.801)
    ob=bpy.data.objects.new('窗下余光',light);s.collection.objects.link(ob);ob.location=(x,y,z);ob.rotation_euler[0]=1.16
 sub='77  见山楼 · 书斋'
 z=3.12
 h=table(-38.64,52.6,z,2.43,.82)
 books(-39.52,52.57,h,4)
 slab((-38.65,52.65,h+.003),(.873,.489,.006),paper,.001,-.067)
 for j in range(2):rod(V((-39.08+.862*j,52.391,h+.018)),V((-39.039+.862*j,52.914,h+.018)),.018,silk,12)
 for i in range(8):
    for j in range(R.randint(3,6)):box((-38.344-i*.044,52.53+j*.043,h+.007),(.018,.024,.0018),ink,.128)
 slab((-38.065,52.763,h+.022),(.167,.142,.039),ink,.012)
 lathe(-37.819,52.441,h,[(0,.061),(.156,.068),(.162,.058),(.042,.047)],silk,22)
 for i in range(8):
    q=V((-37.819,52.441,h+.077));p=q+V((R.uniform(-.084,.082),R.uniform(-.081,.075),R.uniform(.213,.32)))
    rod(q,p,.0052,edge,7);tube([p,p+(p-q)*.14,p+(p-q)*.24],[.005,.007,.0005],ink,7)
 chair(-38.61,53.436,0,z)
 for x in [-41.47,-35.28]:
    chair(x,52.04,pi,z);chair(x,53.71,0,z)
    h=table(x,52.866,z,.86,.736,.692);teaSet(x,52.85,h)
 for x in [-42.04,-34.09]:
    h=table(x,55.86,z,.688,.552,.777);planter(x,55.86,h,.221,-1,cel)
 for x in [-40.31,-36.72]:lantern(x,53.644,5.907,.268)
 x,y=-38.26,55.846
 for t in [-1,0,1]:
    for k in [-1,1]:slab((x+1.532*t,y+.194*k,z+1.022),(.058,.058,2.044),rose)
 for i in range(5):
    a=z+.183+i*.452;slab((x,y,a),(3.21,.467,.044),rail)
    for j in [-1,1]:
        b=x+j*.756
        if i<4:
            box((b+.093*j*(-1)**i,y,a+.22),(.03,.414,.423),rose)
            vessel(b-.33,y,a+.022,.113+.025*((i+j)%3),milk if i%2 else cel)
            if (i+j)%3:books(b+.333,y,a+.022,2+i)
            else:planter(b+.312,y,a+.022,.145,-1,milk)
 fill(-38.4,51.19,5.02,6,141)
 flush()
 sub='78  香洲 · 梯间与茶室'
 # North wall stair. 18 risers over a clear opening in the upper deck.
 z=3.188;lo=-.418;start=-48.65;end=-45.95
 box((-47.26,7.523,z-.116),(4.94,2.945,.232),mah)
 box((-49.295,9.469,z-.116),(.87,.941,.232),mah)
 box((-45.37,9.469,z-.116),(1.16,.941,.232),mah)
 for j in range(18):
    t=j/18;x=start+(end-start)*t;u=lo+(z-lo)*(j+1)/18
    slab((x+.075,9.392,u-.022),(.177,.841,.044),rose)
    box((x+.012,9.392,u-.118),(.026,.832,.185),mah)
    if j%3==0:box((x+.044,8.969,u+.347),(.047,.043,.711),edge)
 for y in (8.983,9.778):
    for dz in (-.207,.798):
        rod(V((start-.042,y,lo+dz)),V((end,y,z+dz)),.041,rail,9)
 for x in [-49.313,-48.5,-47.63,-46.78,-46.032]:slab((x,8.951,z+.372),(.058,.058,.749),rose)
 for h in [.164,.61,.75]:slab((-47.694,8.951,z+h),(3.437,.066,.059),edge)
 for i in range(15):box((-49.243+.22*i,8.951,z+.377),(.026,.038,.433),mah)
 h=table(-47.27,6.856,z,1.47,.68,.73);teaSet(-47.182,6.91,h)
 vessel(-47.816,6.789,h,.136,cel);books(-46.785,6.721,h,2)
 for f in (-1,1):
    chair(-47.27+f*1.205,6.99,-f*pi/2,z)
 h=table(-49.131,8.104,z,.511,.856,.589)
 planter(-49.131,8.106,h,.205,-1,milk)
 h=table(-47.35,6.638,lo,2.148,.559,.786)
 vessel(-48.11,6.63,h,.238,milk);planter(-46.66,6.633,h,.261,-1,cel);books(-47.31,6.664,h,3)
 for f in [-1,1]:lantern(-47.26+f*1.142,8.012,2.915,.284)
 fill(-47.22,6.322,4.675,2.761,68);fill(-47.4,6.268,1.717,2.712,73)
 flush();R.setstate(saved)
chamberwork()
