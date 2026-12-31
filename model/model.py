"""Yuanxiang Hall. Run with Blender 5.3 in background or bpy from this directory."""
from pathlib import Path
def run(file):exec(compile(Path(file).read_text(),file,'exec'),globals())
run('foundation.py')
import glob,json
tau=2*pi
# Names also determine real-time material families.
rose=M('花梨 · seat',(.213,.075,.031),.266,'rough_wood',(.97,1.16,.337),.0014)
edge=M('枣木 · molding',(.293,.107,.041),.237,'rough_wood',(.88,.88,.55),.0012)
rail=M('紫檀 · carved',(.114,.046,.024),.242,'rough_wood',(.95,.94,.55),.0016)
brass=M('铜饰 · rim',(.411,.237,.071),.288)
link(brass.node_tree.nodes.get('Principled BSDF'),'Metallic',.71)
jade=M('云石 · medallion',(.682,.637,.516),.194)
tree=jade.node_tree
g=nd('NewGeometry',-1030,30).outputs[0]
cloud=nd('TexNoise',-812,7,Vector=g,Scale=8.1,Detail=8.,Roughness=.67,Distortion=.38).outputs[0]
link(tree.nodes.get('Principled BSDF'),'Base Color',ramp(cloud,[(.22,(.096,.083,.072)),(.37,(.31,.28,.24)),(.42,(.13,.126,.106)),(.441,(.54,.5,.39)),(.55,(.82,.76,.617)),(.72,(.491,.447,.399))],-374,33))
cloth=M('灯纱 · silk',(.814,.501,.191),.62,leaf=.174)
p=cloth.node_tree.nodes.get('Principled BSDF')
link(p,'Emission Color',(1,.52,.167,1));link(p,'Emission Strength',.17)
red=M('流苏 · vermilion',(.456,.018,.006),.5)
cel=M('青釉 · celadon',(.253,.411,.352),.146)
milk=M('白瓷 · kaolin',(.844,.822,.721),.131)
blue=M('钴蓝 · glaze',(.009,.032,.139),.146)
earth=M('紫砂 · earth',(.147,.046,.021),.654)
soil=M('盆土',(.025,.018,.012),.96)
tea=M('茶汤',(.22,.094,.013),.088)
leafs=[M('盆叶 '+str(i),c,.446,leaf=.16) for i,c in enumerate([(.028,.086,.012),(.061,.166,.021),(.136,.25,.038),(.055,.123,.018)])]
flowers=[M('盆花 '+str(i),c,.476,leaf=.263) for i,c in enumerate([(.815,.009,.051),(.54,.004,.027),(.993,.084,.173),(.92,.806,.667),(.971,.912,.847),(.879,.419,.494),(.933,.206,.362)])]
honey=M('花药',(.937,.42,.044),.51)
glazing=M('清玻璃',(.66,.806,.759),.072)
p=glazing.node_tree.nodes.get('Principled BSDF');link(p,'Alpha',.055)
# Seat and table edges have real fillets, including grazing highlights.
def slab(c,sz,m,b=.005,a=0):
    x,y,z=c;u,v,w=[i*.5 for i in sz];b=min(b,.79*min(u,v,w));ca,sa=cos(a),sin(a)
    P=[]
    for h,d in [(-w,b*.677),(-w+b,0),(w-b,0),(w,b*.677)]:
        for r,t in [(1,1),(-1,1),(-1,-1),(1,-1)]:
            for i,j in [(r*(u-d),t*(v-b)),(r*(u-b),t*(v-d))][::r*t]:
                P.append((x+i*ca-j*sa,y+i*sa+j*ca,z+h))
    surf(P,4,8,m,True,False,True)
def lathe(x,y,z,profile,m,n=36):
    surf([(x+r*cos(a*tau/n),y+r*sin(a*tau/n),z+h) for h,r in profile for a in range(n)],len(profile),n,m,True,True)
def ring(p,r,w,m,axis=Z,n=32,k=6):
    u=X if abs(axis.x)<.5 else Y;v=axis.cross(u)
    tube([V(p)+u*(cos(a*tau/n)*r)+v*(sin(a*tau/n)*r) for a in range(n+1)],w,m,k,True,False)
def Pxy(c,a,r):return V(c)+V((cos(a),sin(a),0))*r
def printHan(text,pos,size,mat,rotation=0):
    # Physical raised lettering. Only the evaluated outlines enter the model.
    ft=bpy.data.curves.new('题字','FONT');ft.body=text
    ft.font=typeface;ft.size=size;ft.align_x='CENTER';ft.align_y='CENTER';ft.resolution_u=5
    ft.extrude=.003
    ob=bpy.data.objects.new('题字',ft);s.collection.objects.link(ob);ob.rotation_euler=(pi/2,0,rotation);ob.location=pos
    bpy.context.view_layer.update()
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();me.calc_loop_triangles()
    geom([ob.matrix_world@v.co for v in me.vertices],[tuple(t.vertices) for t in me.loop_triangles],mat)
    ev.to_mesh_clear();bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(ft)
fontfiles=glob.glob('/System/Library/AssetsV2/*Font*/*/AssetData/Xingkai.ttc')+glob.glob('/System/Library/Fonts/Supplemental/Songti.ttc')
typeface=bpy.data.fonts.load(os.getenv('HAN_FONT') or fontfiles[0])
sub='01  远香堂 · 青砖月台'
box((0,0,-.868),(14.56,10.64,1.64),stone)
box((0,6.45,-.832),(13.78,2.63,1.544),stone)
for j in range(-8,12):
 for i in range(-11,11):
    if j>=8 and i in (-11,10):continue
    x=(i+.5)*.662;y=(j+.5)*.662
    slab((x,y,-.036+U(-.0012,.0012)),(.659,.659,.072),choice(pavers),.0028)
for side in [-1,1]:
 for i in range(22):
    box((side*7.276,-5.03+i*.48,-.325),(.093,.477,.623),stone)
 for i in range(15):
    box((side*(1.82+i*.35),-5.317,-.131),(.346,.17,.253),gran)
 if side==1:
  for i in range(3):box((0,-5.456-i*.318,-.143-i*.155),(3.46+.23*i,.328,.24),stone)
for i in range(20):
 x=(i-9.5)*.662
 box((x,7.893,-.688),(.66,.137,1.47),stone)
 box((x,7.968,.019),(.66,.178,.124),gran)
 box((x,7.963,.309),(.662,.211,.124),gran)
 for d in (-.272,.272):box((x+d,7.97,.155),(.117,.144,.221),stone)
flush()
sub='02  四面厅 · 柱础与长窗'
for k in range(4):
 w,h=(5.85,3.9) if k%2==0 else (3.9,5.85)
 def F(x,y,z):return turn(k,x,y,z)
 def B(x,z,dx,dy,dz,m=rose,y=0):bx(k,x,h+y,z,dx,dy,dz,m)
 def bar(x,z,w,d,m=rail,y=0):B(x,z,w,.048,d,m,y)
 for t in ([-6,-2,2,6] if k%2==0 else [-2,2]):
    q=t*.975
    tube([F(q,h,z) for z in [0,.073,.093,.154,.186,.207]],[.192,.192,.176,.16,.17,.14],gran,24)
    rod(F(q,h,.191),F(q,h,4.22),.148,mah,32)
 for sign in [-1,1]:
    for x in ([1.95,5.85] if k%2==0 else [1.95]):
       q=x*sign
       lathe(*F(q,h+1.065,0),[(0,.173),(.08,.182),(.104,.159),(.15,.155),(.168,.136)],gran,28)
       rod(F(q,h+1.065,.149),F(q,h+1.065,3.65),.126,dark,24)
    if k%2:
       q=sign*4.965
       rod(F(q,h+1.065,0),F(q,h+1.065,3.72),.128,dark,28)
    for i in range(6 if k%2==0 else 4):
       x=sign*(.5+i)*.975
       door=i<(2 if k%2==0 else 1)
       if not door:
          B(x,1.675,.96,.016,3.02,glazing)
          for dx in (-.453,.453):B(x+dx,1.68,.063,.087,3.21)
          for z,d in [(.089,.141),(.643,.092),(.877,.087),(2.875,.084),(3.189,.115)]:B(x,z,.927,.087,d)
          for dx in [-.206,.206]:
             bar(x+dx,1.88,.034,1.98)
             for z in (1.323,2.406):bar(x+dx,z,.401,.029)
          bar(x,1.861,.86,.032)
          for a in (-1,1):
             for b in (-1,1):
                u=x+.32*a;v=1.88+b*.808
                bar(u,v,.169,.032);bar(u-.073*a,v+.061*b,.023,.139)
                bar(u+.081*a,v-.084*b,.027,.192)
                bar(u,v-.173*b,.189,.026)
             B(x+.396*a,1.885,.022,.06,1.93,edge)
             for z in [.76,3.028]:
                bar(x+.223*a,z,.365,.04)
                for t in [-1,1]:bar(x+.226*a+t*.121,z,.026,.154)
          B(x,.371,.864,.051,.47,rail)
          B(x,.371,.782,.063,.381,rose)
          B(x,.371,.68,.07,.265,rail)
          B(x,.371,.653,.075,.241,rose)
          if i%2==0:
             for t in [-1,1]:
                q=x-sign*.374
                tube([F(q,h+.043*t,1.071),F(q,h+.068*t,1.071)],.043,brass,12)
                ring(F(q,h+.072*t,1.025),.033,.005,brass,F(0,1,0),14)
       for z in [3.284,3.676]:B(x,z,.975,.112,.083,rail)
       for j in range(3):
          u=x+(j-1)*.325
          bar(u-.158,3.481,.031,.367)
          for d in [-1,1]:
            bar(u,3.48+d*.105,.193,.023)
            bar(u+.091*d,3.48,.023,.21)
            bar(u+.126*d,3.48,.067,.021)
 B(0,3.92,w*2+.19,.319,.43,dark)
 B(0,3.514,w*2+2.43,.219,.288,dark,1.07)
 for i in range(-int(w*6),int(w*6)+1):
    x=i/6
    B(x,3.20,.025,.078,.306,rail,1.068)
    B(x,3.051+(i%4 in [0,1])*.09,.182,.084,.028,rail,1.068)
    B(x,3.20,.174,.079,.023,rail,1.068)
 for d in [-1,1]:
    for j in range(round((w-1.95)/.65)):
       x=d*(2.275+.65*j)
       for z in [.062,.47]: B(x,z,.65,.198,.12,stone,1.072)
       B(x-.28,.269,.10,.192,.36,stone,1.072)
       B(x,.27,.467,.074,.29,mah,1.072)
flush()
sub='03  歇山与卷棚 · 椽望'
# Long ridge, upturned hip corners, circular tile runs and drip edges.
def roofPt(k,u,t,dz=0):
    w=2.47 if not k%2 else 0.
    z=6.54-4.86*t+1.98*t*t+.913*(abs(u)**5)*(t**3.38)
    return turn(k,(w+5.847*t)*u,5.847*t+(2.47 if k%2 else 0),z+dz)
for k in range(4):
 n=90 if not k%2 else 64
 surf([roofPt(k,2*i/n-1,j/16,-.043) for j in range(17) for i in range(n+1)],17,n+1,dark)
 for i in range(n):
    u=2*(i+.5)/n-1
    tube([roofPt(k,u,j/15,.012) for j in range(16)],.072,choice(tile),8)
    tube([roofPt(k,u,t,.019) for t in (.996,1.014)],.083,tile[1],12)
    if i%2==0:tube([roofPt(k,u,j/12,-.128) for j in range(13)],.056,edge,8)
 tube([roofPt(k,-1,j/20,.178) for j in range(21)]+[roofPt(k,-1,1.036,.354)],.139,ridge,14)
 for y in [.0,1.22,2.43,3.64,4.86]:
    if k%2:continue
    z=roofPt(k,0,y/5.847)[2]-.219
    rod(turn(k,-2.47-y,y,z),turn(k,2.47+y,y,z),.143,dark,20)
 for i in range(-1,2):
    q=i*1.95
    bx(k,q,(3.9 if k%2==0 else 5.85)+.482,3.71,.191,1.41,.235,rose)
for sign in [-1,1]:
 for x in (1.95,5.85):
    if x<3:
       box((x*sign,0,4.067),(.321,8.08,.391),rose)
       box((x*sign,0,4.967),(.243,4.913,.301),dark)
       for h in (-1,1):
          box((x*sign,h*1.983,4.535),(.214,.224,.789),rose)
          for b in (1,-1):
             rod((x*sign,h*1.983,4.285),(x*sign,h*1.983+b*.445,4.858),.054,edge)
tube([(-2.95,0,7.04),(-2.5,0,6.818),(0,0,6.74),(2.5,0,6.818),(2.95,0,7.04)],.162,ridge,16)
for d in [-1,1]:
 a=0 if d>0 else pi
 slab((0,3.725*d,3.614),(2.416,.102,.763),edge,.018)
 slab((0,3.65*d,3.614),(2.355,.068,.682),rail,.01)
 for z in (3.312,3.916):box((0,d*3.609,z),(2.265,.017,.013),brass)
 for x in [-1.128,1.128]:box((x,d*3.609,3.612),(.016,.012,.606),brass)
 for i,ch in enumerate('堂香遠'):printHan(ch,((i-1)*.613*d,3.594*d,3.621),.55,brass,a)
# External tablet between the south brackets
slab((0,-4.122,3.492),(2.27,.105,.591),edge,.01)
slab((0,-4.183,3.492),(2.191,.04,.525),rail,.006)
for i,ch in enumerate('堂香遠'):printHan(ch,((i-1)*.598,-4.213,3.492),.426,brass)
flush()
log('shell')
# The local -Y face of every seat looks into the hall.
def spiral(o,u,v,r,m=rail,tubeR=.009):
    p=[o+u*(r*(1-i/16)*cos(i*.456))+v*(r*(1-i/16)*sin(i*.456)) for i in range(15)]
    tube(p,[tubeR*(1.25-.045*i) for i in range(15)],m,6)
def chair(x,y,a,base=0):
    u=V((cos(a),sin(a),0));v=Z.cross(u);o=V((x,y,base))
    def L(dx,dy,z):return o+u*dx+v*dy+Z*z
    def S(dx,dy,z,w,d,h,mat=rose,b=.0045):slab(L(dx,dy,z),(w,d,h),mat,b,a)
    for z,w,h,m in [(.397,.603,.076,rail),(.44,.633,.019,edge),(.473,.623,.053,rose),(.501,.558,.008,rail)]:
        S(0,0,z,w,w*.876,h,m)
    for side in [-1,1]:
        for front in [-1,1]:
            dx=side*.254;dy=front*.211
            S(dx,dy,.224,.069,.066,.415)
            S(dx,dy,.051,.083,.076,.079,rail,.011)
            S(dx,dy,.028,.085,.078,.018,edge)
            S(dx,dy,.36,.084,.082,.033,edge)
            S(dx,dy,.146,.071,.07,.019,rail)
            S(dx,dy,.592,.055,.052,.19,rose)
            spiral(L(dx*.75,front*.24,.335),u*side,-Z,.054,edge,.013)
        S(0,.211*side,.185,.48,.041,.045)
        S(.255*side,0,.134,.038,.407,.044,rail)
        S(.255*side,0,.347,.049,.455,.042,rail)
        S(.253*side,0,.682,.078,.567,.062,rail,.015)
        for i in (-1,0,1):
            spiral(L(.254*side,i*.113,.586),v,Z,.065,rose,.013)
        tube([L(side*w,.231+.031*(z-.5),z) for w,z in [(.266,.59),(.262,.754),(.231,.83),(.234,.95),(.185,1.096),(.067,1.145),(.0,1.177)]], [.038,.042,.03,.035,.037,.033,.038],rose,12)
        for t,h,rad in [(.173,.67,.093),(.216,.789,.061),(.145,1.073,.074),(.076,1.125,.053),(.23,.948,.056)]:
            spiral(L(side*t,.218,h),side*u,Z,rad,rail,.015)
        tube([L(side*b,.202,z) for b,z in [(.209,.518),(.182,.567),(.105,.579),(.067,.632),(.013,.584),(0,.523)]],.024,edge)
        S(.261*side,-.238,.652,.061,.091,.044,rose,.012)
    S(0,.23,.588,.106,.068,.218,rail)
    c=L(0,.223,.866)
    tube([c+v*t for t in [-.021,.021]],.168,jade,56,True,True)
    for r,w,dep,m in [(.189,.029,0,rail),(.181,.015,.024,rose),(.165,.006,.026,edge),(.157,.0041,.026,brass),(.21,.009,.015,edge)]:
        ring(c-v*dep,r,w,m,v,44,8)
    for i in range(16):
        b=i*tau/16
        q=c+u*(.197*cos(b))+Z*(.197*sin(b))-v*.027
        lump(q,(.013,.014,.013),edge,1,.91,.051,True)
    spiral(L(0,.221,1.139),u,Z,.058,rose,.016)
def stand(x,y,h,r,cap=False):
    for z,w,t,m in [(h-.02,r+.023,.042,rose),(h-.052,r+.013,.019,edge),(h-.095,r-.012,.064,rail),(.156,r-.026,.034,rose)]:
        slab((x,y,z),(w*2,w*2,t),m,.006)
    if cap:slab((x,y,h+.002),(r*1.74,r*1.74,.009),jade,.003)
    for i in [-1,1]:
        for j in [-1,1]:
            a=x+(r-.032)*i;b=y+(r-.032)*j
            slab((a,b,.5*h),(.045,.045,h-.03),rose)
            for z in [.068,.151,h-.152]:slab((a,b,z),(.054,.054,.029),edge)
            slab((a,b,.034),(.062,.062,.067),rail,.01)
            for along in [X*i,Y*j]:
                p=V((a,b,h-.136))
                tube([p-Z*.114,p-Z*.058-along*.017,p-Z*.023-along*.069,p-along*.103],.012,rail)
                spiral(p-along*.064-Z*.06,along,Z,.043,rose,.009)
def stool(x,y):
    for z,r,w,m in [(.017,.172,.016,rail),(.055,.162,.023,rose),(.373,.168,.019,edge),(.41,.187,.022,rose)]:ring((x,y,z),r,w,m)
    lathe(x,y,.394,[(0,.153),(.041,.178),(.049,0)],rose,40)
    for j in range(8):
        a=j*pi/4
        tube([Pxy((x,y,h),a,r) for h,r in [(.03,.169),(.098,.183),(.225,.206),(.328,.187),(.408,.155)]],[.023,.027,.021,.029,.022],rail)
        for t in [1,-1]:
            tube([Pxy((x,y,.218+t*.147*(1-i/8)),a+i*pi/64,.181+.021*i/8) for i in range(9)],.009,edge,5)
sub='04  花梨 · 嵌云石座椅'
for f in (-1,1):
  for d in (-1,1):
    for x in (2.03,3.53,5.03):chair(f*x,d*2.413,0 if d==1 else pi)
    for x in (2.78,4.28):stand(f*x,d*2.393,.734,.251,True)
    for x,h in [(1.784,1.179),(2.894,1.391),(4.08,1.086),(5.164,1.343)]:stand(f*x,d*3.347,h,.198)
  for y in [-.748,.748]:stool(f*.725,y)
flush()
sub='05  堂心 · 圆桌与茶事'
lathe(0,0,.682,[(0,.696),(.077,.716),(.093,.74),(.123,.732),(.127,0)],rose,72)
lathe(0,0,.808,[(0,.641),(.006,.632),(.006,0)],jade,80)
for z,r,w,m in [(.675,.684,.017,rail),(.748,.722,.009,edge),(.791,.731,.013,edge),(.812,.642,.005,brass),(.154,.386,.021,rose)]:ring((0,0,z),r,w,m,Z,64)
for j in range(8):
    a=j*pi/4;q=V((cos(a),sin(a),0))
    tube([q*r+Z*h for h,r in [(0,.507),(.046,.53),(.098,.45),(.152,.397),(.266,.393),(.45,.492),(.536,.627),(.596,.66),(.691,.61)]],[.044,.047,.04,.046,.043,.048,.063,.066,.039],rose,12)
    for sign in [-1,1]:spiral(q*.625+q.cross(Z)*sign*.126+Z*.608,q.cross(Z)*sign,Z,.09,rail,.015)
def bowl(x,y,z,r,m):
    lathe(x,y,z,[(h*r,b*r) for h,b in [(0,.368),(.077,.38),(.096,.533),(.21,.696),(.506,.9),(.716,1),(.746,.98),(.731,.921),(.427,.755),(.238,.552),(.194,0)]],m,48)
    ring((x,y,z+r*.692),r*.973,.0019,blue)
slab((.017,0,.83),(.57,.392,.028),rail)
for x in [-.169,.166]:
 for y in [-.103,.099]:
    bowl(x,y,.846,.054,milk)
    lathe(x,y,.866,[(0,.04),(.002,0)],tea)
def bez(points,count):
    p,q,r,t=[V(v) for v in points]
    return [p*(1-a)**3+q*(3*(1-a)**2*a)+r*(3*(1-a)*a*a)+t*a**3 for a in (i/count for i in range(count+1))]
def revolve(points,m):
    lathe(0,0,.846,points,m,64)
revolve([(0,.046),(.006,.046),(.009,.057)]+bez([(.01,.058),(.013,.105),(.086,.103),(.108,.048)],16)+[(.114,.047),(.116,.048),(.118,.048),(.118,.041),(.098,.042)],earth)
revolve([(.119,.048),(.121,.049)]+bez([(.122,.049),(.128,.047),(.134,.027),(.134,.009)],9)+[(.139,.007),(.143,.009),(.148,.013),(.151,.012),(.154,.007),(.155,.002)],earth)
lump((0,0,1),(.002,.002,.001),soil)
sp=bez([(-.069,0,.891),(-.119,0,.893),(-.096,0,.957),(-.146,0,.969)],17)
tube(sp,[.009+.022*(1-i/17)**3+.002*(i/17)**14 for i in range(18)],earth,18,True,False)
tube([sp[-2],sp[-1]],[.007,.0068],soil,16)
hand=bez([(.057,0,.872),(.154,0,.867),(.148,0,.977),(.064,0,.942)],23)
tube(hand,[.009+.002*(abs(i/23-.5)*2)**3 for i in range(24)],earth,16)
for f in [-1,1]:
    for g in [-1,1]:slab((.017+f*.246,g*.161,.846),(.021,.024,.003),brass,.001)
    slab((.017,f*.19,.856),(.571,.011,.023),edge,.003)
    slab((.017+f*.281,0,.856),(.01,.369,.023),edge,.003)
for i in range(-6,7):
    box((.016,i*.026,.8458),(.535,.0037,.0025),rail)
flush()
log('joinery')
sub='06  陈设 · 盆花与青瓷'
def bloom(p,normal,r,col):
    u=normal.cross(X).normalized();v=normal.cross(u)
    for i in range(6):
        a=i*tau/6+U(-.17,.17)
        d=u*cos(a)+v*sin(a);l=d.cross(normal)
        m=choice(flowers[col:col+2])
        e=U(.32,.62)
        pts=[]
        for t in [.02,.37,.79,1]:
            for w in [-1,0,1]:
                pts.append(p+(d*(t-.14*w*w*t*t)+l*w*.48*sin(t*2.26)+normal*(e*t*t+.086*w*w+.065*sin(t*4)))*r)
        surf(pts,4,3,m,False,True)
    lump(p+normal*r*.218,(r*.15,r*.15,r*.187),honey,1,sm=True)
def planter(x,y,z,r,col,pot):
    lathe(x,y,z,[(a*r,b*r) for a,b in [(0,.546),(.081,.558),(.122,.627),(.14,.55),(.216,.619),(.812,.922),(.855,.878),(.87,1),(.979,1),(.99,.861),(.788,.806)]],pot,36)
    for u,t in [(.205,.626),(.783,.914),(.948,1)]:ring((x,y,z+u*r),r*t,r*.022,blue if pot==milk else brass,Z,27)
    lathe(x,y,z+r*.818,[(0,.855*r),(.003,.0)],soil,24)
    center=V((x,y,z+r*.811))
    for i in range(17):
        a=i*2.399+U(-.28,.28)
        d=X*cos(a)+Y*sin(a);c=d.cross(Z)
        l=U(.45,1.7);h=2.19-.76*l+U(-.08,.38)
        pts=[center+(d*(t*l)+Z*(h*t+.193*sin(3*t))+c*(.092*sin(t*6)))*r for t in [0,.4,.73,1]]
        tube(pts,[.006,.004,.003,.002],leafs[0],5)
        for k in range(10):
            g=pts[1].lerp(pts[3],U(0,1));e=(d*U(.21,.72)+c*U(-.57,.57)+Z*U(-.56,.57))*r
            blade(g,e,e.length*U(.128,.383),choice(leafs),True)
        if col<0:continue
        for j in range(4):
            p=pts[-1]+(Z*U(-.15,.22)+d*U(-.18,.21)+c*U(-.21,.21))*r
            stem=(d*U(.03,.916)+Z*U(.2,1)+c*U(-.86,.91)).normalized()
            rod(pts[-1],p,.0015,leafs[1],4)
            bloom(p,stem,r*U(.128,.26),col)
for f in [-1,1]:
 for d in [-1,1]:
    for idx,(x,h) in enumerate([(1.784,1.179),(2.894,1.391),(4.08,1.086),(5.164,1.343)]):planter(f*x,d*3.347,h,.189,[3,0,-1,5][(idx+(1 if f<0 else 0))%4],choice([milk,cel,earth]))
    planter(f*2.78,d*2.393,.74,.108,-1,cel)
    x=4.28*f;y=d*2.393
    lathe(x,y,.741,[(0,.053),(.012,.051),(.067,.083),(.121,.072),(.164,.033),(.243,.025),(.265,.038),(.27,.029),(.21,.019)],milk)
    for j in [.044,.137,.255]:ring((x,y,.741+j),.075 if j==.044 else .029 if j>.2 else .057,.003,blue)
    for j in range(17):
        a=j*tau/17
        tube([Pxy((x,y,.806+h),a+.083*sin(h*98),.083-.103*h) for h in [0,.012,.026,.046]],.0021,blue,4)
    x=f*5.486;y=d*1.439
    lathe(x,y,0,[(0,.144),(.043,.164),(.134,.166),(.418,.246),(.572,.225),(.688,.127),(.765,.121),(.848,.194),(.865,.18),(.79,.104)],milk)
    for r,z in [(.148,.008),(.167,.047),(.171,.141),(.18,.177),(.238,.48),(.235,.512),(.125,.742),(.189,.842)]:ring((x,y,z),r,.009,blue)
    for j in range(14):
        a=j*tau/14
        for h,r,amp in [(.19,.181,.073),(.532,.231,-.083)]:
            tube([Pxy((x,y,h+t*.031),a+.098*sin(t*1.18),r+amp*t*.117) for t in range(5)],.0057,blue,6)
        p=Pxy((x,y,.389),a,.24)
        u=V((-sin(a),cos(a),0))
        spiral(p,u,Z,.038,blue,.006)
        def on(h,b):
            r=.166+.08*(h-.134)/.284 if h<=.418 else .246-.021*(h-.418)/.154
            return Pxy((x,y,h),b,r+.0039)
        for k in range(5):
            h=.371+.021*cos(k*1.257)
            aa=a+.091*sin(k*1.257)
            vs=[on(.372+.052*cos(k*1.257+u)*(.68+.31*cos(5*u)),a+.215*sin(k*1.257+u)*(.68+.31*cos(5*u))) for u in [0,.25,.5,.75,1,1.257]]
            geom([on(h,aa)]+vs,[(0,k+1,k+2) for k in range(len(vs)-1)],blue)
        tube([on(.188+t*.025,a+.168*sin(t*.75)) for t in range(14)],.0038,blue,6)
        for h in [.261,.471]:
            for b in [-1,1]:
                v=[on(h,a),on(h+.028,a+b*.127),on(h+.032,a+b*.239),on(h+.007,a+b*.114)]
                geom(v,[(0,1,2),(0,2,3)],blue,True)
flush()
sub='07  六角宫灯 · 绢与穗'
for x in [-3.91,0,3.91]:
 for y in [-1.349,1.349]:
    z=2.824 if x else 3.071
    H=V((x,y,z))
    rod(H,H+Z*2.02,.014,brass)
    lathe(*H,[(-.364,.149),(-.307,.258),(.291,.258),(.366,.178)],cloth,6)
    for b in [-1,1]:
        for h,r,d,m in [(.301,.262,.026,rail),(.256,.259,.009,brass),(.373,.193,.027,edge),(.404,.142,.022,rail),(.444,.071,.027,brass)]:
            ring(H+Z*h*b,r,d,m,Z,6,8)
    for i in range(6):
        a=i*pi/3;u=V((cos(a),sin(a),0));v=Z.cross(u)
        rod(H+u*.259-Z*.329,H+u*.259+Z*.329,.019,rail)
        for b in [-1,1]:
            for j in [-1,1]:
                p=H+u*.254+Z*b*.253;d=-u*.5+v*(j*.866)
                tube([p+d*.11,p+d*.081-Z*b*.04,p+d*.039-Z*b*.04,p+d*.039-Z*b*.11,p-Z*b*.144],.007,edge,5)
        p=H+u*.235-Z*.34
        rod(p,p-Z*.139,.004,red)
        lump(p-Z*.133,(.016,.016,.02),brass,2,sm=True)
        tube([p-Z*.153,p-Z*.198,p-Z*.379],[.013,.01,.019],red,8)
    tube([H-Z*.442,H-Z*.537,H-Z*.745],[.017,.028,.038],red,12)
    lamp=bpy.data.lights.new('绢灯透光','POINT');lamp.energy=12;lamp.shadow_soft_size=.39;lamp.color=(1,.501,.211)
    o=bpy.data.objects.new(lamp.name,lamp);s.collection.objects.link(o);o.location=H-Z*.457
flush()
log('interior')
run('shore.py')
run('islands.py')
run('watercourt.py')
sub='08  池水 · 微波'
pool=M('碧水 · ripples',(.023,.046,.034),.076)
p=tree.nodes.get('Principled BSDF')
link(p,'IOR',1.333);link(p,'Transmission Weight',.334);link(p,'Specular IOR Level',.548)
g=nd('NewGeometry',-1100,90).outputs[0]
def wave(sc,r):return nd('TexNoise',-840,r,Scale=sc,Detail=2.8,Roughness=.48,Vector=g).outputs[0]
bump=nd('Bump',-190,-50,Height=mix(wave(2.21,230),wave(16,-210),.096,'MIX',-484,-50),Strength=.273,Distance=.016);link(p,'Normal',bump.outputs[0])
# Closed volume and a gently sloping sediment bed for refracted rays
absorber=nd('VolumeAbsorption',-209,-669,Color=(.191,.576,.448,1),Density=1.27)
link(tree.nodes.get('Material Output'),'Volume',absorber.outputs[0])
box((-6,16,water-1.066),(160,118,2.132),pool)
mud=M('水底 · sediment',(.049,.061,.034),.83,'gravel_concrete',.64,.038)
surf([(x,y,water-1.22+.16*sin(.73*x+.24*y)+.097*sin(.27*x-.64*y)) for y in range(-43,76,2) for x in range(-86,75,2)],60,81,mud,False,True)
flush()
run('lotus.py')
run('grove.py')
run('understory.py')
run('patina.py')
run('chambers.py')
run('age.py')
poses=json.loads(Path('poses.json').read_text())
for i,(x,y,z,az,pit,f,n) in enumerate(poses):
    e=V((x,y,z));c=camera('%02d · '%(i+1)+n,e,e+V((sin(radians(az)),cos(radians(az)),math.tan(radians(pit)))),f)
    s.timeline_markers.new(c.name,frame=i+1).camera=c
    if i==0:s.camera=c
s.frame_start=1;s.frame_end=len(poses);s.frame_set(1)
s.render.resolution_x=2160;s.render.resolution_y=1488
s.cycles.samples=84;s.view_settings.exposure=1.83
s.render.threads_mode='AUTO'
s['site']='拙政园 · 中园 · 环游';s['note']='照片推定，非建筑测绘。以堂心为原点，+Y 朝池塘。'
s['scale']='1 m / unit'
bpy.data.fonts.remove(typeface)
run("cleanpath.py")
run("prune.py")
run("flora.py")
arrange()
bpy.ops.file.pack_all()
s.render.engine='CYCLES'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path('Zhongyuan.blend').resolve()),compress=True)
log('saved',len(s.objects))
