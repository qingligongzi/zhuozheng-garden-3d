# Build in a fresh background Blender process. Dimensions in metres.
import os,sys


# ── wz ──
import bpy,os,sys,math,random,time,collections
import numpy as np
from mathutils import Vector as V,noise
from math import sin,cos,pi,sqrt,radians,atan2,exp
ROOT=os.getcwd()
R=random.Random(1752); U=R.uniform; choice=R.choice; rr=R.random
if not bpy.app.background: raise RuntimeError('Use a new background process to build the project.')
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.render.image_settings.file_format='PNG'
s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=3
s.cycles.use_denoising=True;s.cycles.sample_clamp_indirect=6
s.cycles.use_adaptive_sampling=True
s.render.resolution_percentage=100
s.unit_settings.system='METRIC'
def log(*a):print(round(time.perf_counter()-T,2),*a,flush=True)
T=time.perf_counter()
def link(node,i,val):
    if isinstance(val,bpy.types.NodeSocket):node.id_data.links.new(val,node.inputs[i])
    else:node.inputs[i].default_value=val
def nd(kind,x=0,y=0,**kw):
    o=tree.nodes.new('ShaderNode'+kind);o.location=(x,y)
    for k,v in kw.items():link(o,k,v)
    return o
def ramp(inp,cols,x,y):
    a=nd('ValToRGB',x,y,Fac=inp);r=a.color_ramp
    for i,(k,c) in enumerate(cols):
        f=r.elements[i] if i<2 else r.elements.new(k)
        f.position=k;f.color=(*c,1)
    return a.outputs[0]
def mix(u,v,f,mode='MIX',x=-340,y=430):
    a=nd('MixRGB',x,y);a.blend_type=mode
    for i,m in enumerate([f,u,v]):link(a,i,m)
    return a.outputs[0]
def textured(name,c,r=.65,f=None,scale=1,h=.012,leaf=0,wall=False):
    global tree
    m=bpy.data.materials.new(name);m.use_nodes=True
    tree=m.node_tree;p=tree.nodes.get('Principled BSDF');p.location=(180,300);tree.nodes.get('Material Output').location=(720,350)
    m.diffuse_color=(*(min(1,v*(.23 if f else 1)) for v in c),1)
    link(p,'Roughness',r);col=(*c,1)
    if f:
        v=nd('NewGeometry',-1400,260).outputs['Position']
        a=nd('VectorMath',-1210,280);a.operation='MULTIPLY'
        link(a,0,v);link(a,1,(scale,)*3 if type(scale)!=tuple else scale)
        b=nd('TexImage',-1010,350);b.projection='BOX';b.projection_blend=.26
        b.image=bpy.data.images.load(ROOT+'/maps/'+f+'.jpg',check_existing=True)
        link(b,0,a.outputs[0]);base=b.outputs[0]
        col=mix(base,col,1,'MULTIPLY',-665,520)
        dirt=nd('TexNoise',-1020,-105,Vector=v,Scale=2.7,Detail=5.,Roughness=.72).outputs[0]
        mul=ramp(dirt,[(.24,(.43,.42,.39)),(.67,(1.18,1.16,1.12))],-700,-80)
        col=mix(col,mul,.19 if wall else .66,'MULTIPLY',-400,500)
        if wall:
            z=nd('SeparateXYZ',-1020,-520,Vector=v).outputs[2]
            a=nd('Math',-732,-530);a.operation='MULTIPLY_ADD';link(a,0,dirt);link(a,1,.44);link(a,2,z)
            foot=ramp(a.outputs[0],[(.18,(.16,.145,.12)),(.29,(.58,.55,.5)),(.60,(1,1,1))],-420,-495)
            col=mix(col,foot,1,'MULTIPLY',-140,530)
        if f in ['granular_concrete','gravel_concrete','bark_willow','rock_05','rock_pitted_mossy','mossy_rock','concrete_moss','rough_wood']:
            a=nd('TexNoise',-1070,-755,Scale=99 if f!='bark_willow' else 48,Detail=3.4,Vector=v,Roughness=.72).outputs[0]
            if f=='granular_concrete' or f=='gravel_concrete':
                fleck=ramp(a,[(.28,(.04,.025,.013)),(.47,(.44,.41,.35)),(.59,(1.35,1.34,1.26)),(.706,(2.7,2.67,2.58))],-821,-875)
                col=mix(col,fleck,.81,'MULTIPLY',-320,840)
                base=mix(base,a,.55,'MIX',-455,-242)
            elif f=='bark_willow':
                contrast=nd('BrightContrast',-641,776,Color=col,Contrast=0,Bright=0)
                col=contrast.outputs[0]
                broad=nd('TexNoise',-1310,-1030,Vector=v,Scale=6.7,Detail=6.,Roughness=.82).outputs[0]
                col=mix(col,ramp(broad,[(.33,(.077,.076,.065)),(.52,(.786,.84,.787)),(.679,(2.42,2.67,2.68))],-732,-1372),.94,'MULTIPLY',-113,959)
                dirt=mix(broad,dirt,.58,'MIX',-1051,-1491)
                base=mix(base,broad,.113,'MIX',-481,-1212)
                smallnoise=nd('TexNoise',-1572,-838,Vector=v,Scale=23,Detail=5.,Roughness=.74).outputs[0]
                col=mix(col,ramp(smallnoise,[(.326,(.12,.12,.11)),(.48,(.64,.55,.54)),(.637,(2.3,2.09,1.88)),(.693,(3.39,3.49,3.26))],-590,-1650),.88,'MULTIPLY',-193,1215)
                link(p,'Specular IOR Level',.189)
                col=mix(col,(.017,.037,.004,1),ramp(dirt,[(.521,(0,0,0)),(.59,(.86,.86,.86))],-533,-973),'MIX',-226,740)
            reflect=ramp(dirt,[(.237,(r*.41,)*3),(.712,(r*1.25,)*3)],-443,-661)
            link(p,'Roughness',reflect)
            fine=nd('Bump',-332,-1051,Height=a,Strength=.48,Distance=.004)
        bump=nd('Bump' ,-120,-160,Height=base,Strength=.54,Distance=h);link(p,'Normal',bump.outputs[0])
        if 'fine' in locals():link(bump,'Normal',fine.outputs[0])
    if f or name.startswith('荷叶'):
        if name.startswith('荷叶'):
            uv=nd('NewGeometry',-1235,750).outputs[0]
            speck=nd('TexNoise',-900,650,Scale=38,Detail=3.,Vector=uv).outputs[0]
            col=mix(col,ramp(speck,[(.22,(.38,.46,.26)),(.78,(1.6,1.6,1.32))],-458,407),.82,'MULTIPLY')
            link(p,'Normal',nd('Bump',-357,-157,Height=speck,Strength=.31,Distance=.006).outputs[0])
        if f and ('脊' in name or '小青瓦' in name or '石凳' in name or '铺地' in name):
            link(p,'Coat Weight',.36 if '石凳' in name or '铺地' in name else .074)
            link(p,'Coat Roughness',.168)
        if '小青瓦' in name:
            link(p,'Roughness',.387);link(p,'Specular IOR Level',.274)
    link(p,'Base Color',col)
    if leaf:
        t=nd('BsdfTranslucent',200,-360,Color=(*[v*1.7 for v in c],1))
        a=nd('MixShader',480,230);link(a,0,leaf);link(a,1,p.outputs[0]);link(a,2,t.outputs[0]);link(tree.nodes.get('Material Output'),0,a.outputs[0])
    return m
M=textured
lime=M('粉壁 · limewash',(3.45,3.47,3.48),.81,'white_plaster_02',.41,.003,wall=True)
old=M('墙脚 · weathering',(1.31,1.34,1.39),.84,'grey_plaster',.56,.012,wall=True)
mah=M('栗壳漆 · timber',(.295,.047,.046),.344,'rough_wood',(.92,.92,.37),.007)
dark=M('乌木 · fretwork',(.086,.063,.058),.49,'rough_wood',.84,.007)
tile=[M('小青瓦 %d'%i,(v*.535,v*.604,v*.657),.33+i*.023,'granular_concrete',1.38,.006) for i,v in enumerate([.037,.074,.096,.132])]
ridge=M('脊灰 · mortar',(.209,.234,.229),.7,'grey_plaster',.89,.01)
gran=M('石凳 · granite',(.437,.461,.498),.14,'granular_concrete',1.56,.022)
stone=M('青石 · steps',(.644,.631,.637),.36,'granular_concrete',.7,.015)
pavers=[M('铺地 %i'%i,(v,v*1.015,v*1.055),.135,'gravel_concrete',1.16,.012) for i,v in enumerate([.76,.79,.71,.66])]
rocks=[M('湖石 %i'%i,c,.66,f,.68,.054) for i,(c,f) in enumerate([((.52,.54,.58),'mossy_rock'),((.32,.34,.37),'mossy_rock'),((.62,.72,.775),'rock_05'),((.218,.257,.293),'rock_pitted_mossy'),((.53,.63,.68),'rock_05')])]
bark=M('古树 · bark',(.788,.781,.734),.739,'bark_willow',(1.03,1.03,.755),.27)
moss=M('青苔 · moss',(.22,.377,.165),.93,'concrete_moss',1.7,.025)
green=[M('树叶 %02i'%i,c,.57,leaf=.285) for i,c in enumerate([(.027,.072,.012),(.055,.129,.018),(.116,.228,.032),(.142,.246,.051),(.042,.13,.031),(.09,.191,.041),(.204,.324,.094)])]
sub='';batch={};groups={}
def geom(v,f,m,sm=False):
    key=(sub,m,sm)
    if key not in batch:batch[key]=([],[])
    vv,ff=batch[key];base=len(vv);vv.extend(v);ff.extend(tuple(x+base for x in a) for a in f)
def flush():
    for (group,m,smooth),(v,f) in batch.items():
        if group not in groups:
            co=bpy.data.collections.new(group);s.collection.children.link(co);groups[group]=co
        mesh=bpy.data.meshes.new(m.name);mesh.from_pydata(v,[],f);mesh.materials.append(m)
        if smooth:mesh.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
        mesh.update()
        ob=bpy.data.objects.new(m.name,mesh);groups[group].objects.link(ob)
    batch.clear()
def quad(a,b,c,d,m):geom([a,b,c,d],[(0,1,2,3)],m)
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0))
def box(pos,size,m,angle=0):
    x,y,z=pos;w,d,h=[a*.5 for a in size];ca=cos(angle);sa=sin(angle)
    geom([(x+ca*i-sa*j,y+sa*i+ca*j,z+k) for k in (-h,h) for i,j in ((-w,-d),(w,-d),(w,d),(-w,d))],[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],m)
def beam(a,b,w,h,m):
    d=V(b)-V(a);box((V(a)+V(b))*.5,(d.length,w,h),m,atan2(d.y,d.x))
def surf(v,l,n,m,wrap=False,smooth=False,cap=False):
    faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(l-1) for j in range(n-1+wrap)]
    if cap:faces.extend([tuple(range(n-1,-1,-1)),tuple(range((l-1)*n,l*n))])
    geom(v,faces,m,smooth)
def tube(points,r,m,n=8,smooth=True,cap=True):
    points=[V(a) for a in points];a=None;v=[]
    for j,p in enumerate(points):
        d=(points[min(j+1,len(points)-1)]-points[max(j-1,0)]).normalized()
        if a is None:a=Z if abs(d.z)<.94 else X
        b=d.cross(a).normalized();a=b.cross(d)
        rad=r[j] if type(r) in (tuple,list) else r
        v.extend(p+(a*cos(i*2*pi/n)+b*sin(i*2*pi/n))*rad for i in range(n))
    surf(v,len(points),n,m,True,smooth,cap)
def rod(a,b,r,m,n=8):tube([a,b],r,m,n,True,False)
def turn(k,x,y,z):return V(((x,-y), (y,x),(-x,y),(-y,-x))[k%4]+(z,))
def bx(k,x,y,z,w,d,h,m):box(turn(k,x,y,z),(w,d,h),m,k*pi/2)
def camera(name,p,target,f=26.6):
    data=bpy.data.cameras.new(name);cam=bpy.data.objects.new(name,data);s.collection.objects.link(cam)
    cam.location=p;cam.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler()
    data.lens=f;data.sensor_width=36;data.clip_start=.045
    return cam
s.world=bpy.data.worlds.new('薄云 · sky');s.world.use_nodes=True
tree=s.world.node_tree
bg=tree.nodes.get('Background')
coord=nd('TexCoord',-960,0)
sep=nd('SeparateXYZ',-765,0,Vector=coord.outputs['Normal'])
sky=ramp(sep.outputs['Z'],[(.0,(1.45,1.57,1.77)),(.65,(1.48,1.69,2.07)),(1,(1.23,1.42,1.61))],-560,0)
link(bg,'Color',sky);link(bg,'Strength',1.185)
def sun(v,power,angle,col):
    d=bpy.data.lights.new('薄日','SUN');o=bpy.data.objects.new('薄日',d);s.collection.objects.link(o)
    d.energy=power;d.angle=angle;d.color=col;o.rotation_euler=(-V(v)).to_track_quat('-Z','Y').to_euler()
sun((-.63,-1.02,.61),6.83,.044,(1,.839,.635))
s.view_settings.exposure=.74



# ── land ──
import bmesh
noise.seed_set(439)
water=-1.42;grade=-.514
R.seed(321)
topos={}
for i in range(1,5):
    b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=i,radius=1)
    b.verts.index_update();topos[i]=([v.co.copy() for v in b.verts],[tuple(v.index for v in f.verts) for f in b.faces]);b.free()
def lump(pos,r,m,det=2,edge=.93,rag=.08,sm=False,rot=0):
    vv,ff=topos[det];a,b,c=r;x,y,z=pos;ct,st=cos(rot),sin(rot)
    pp=[]
    for v in vv:
        u,g,h=[math.copysign(abs(q)**edge,q) for q in v]
        s=1+U(-rag,rag)
        pp.append((x+(u*a*ct-g*b*st)*s,y+(u*a*st+g*b*ct)*s,z+h*c*s))
    geom(pp,ff,m,sm)
def rock(x,y,z,a,b,c,det=3,mat=None):
    theta=U(-pi,pi);ct=cos(theta);st=sin(theta);shift=V((x,y,z))*3
    verts,faces=topos[det];v=[]
    lean=U(-.29,.29);lean2=U(-.28,.28)
    flat=U(.48,.8)
    for co in verts:
        u,w,h=[math.copysign(abs(j)**flat,j) for j in co]
        t=noise.fractal(co*2.1+shift,.84,2.25,4,noise_basis='PERLIN_ORIGINAL')
        scale=1+t*.27+U(-.043,.043)
        px=a*(scale*u+h*lean);py=b*(scale*w+h*lean2)
        v.append((x+px*ct-py*st,y+px*st+py*ct,z+c*(h*scale+u*.117)))
    if det>=3 and sub[:2] in ('06','18','24','28'):
        # Resample the stone surface without changing the planting seed.
        vv,ff=topos[4];v=[]
        for co in vv:
            u,w,h=[math.copysign(abs(j)**(.661*flat+.061),j) for j in co]
            q=V((u,w,h))
            bro=noise.fractal(q*1.76+shift,.77,2.19,4,noise_basis='PERLIN_ORIGINAL')
            layer=noise.fractal(V((u*.9,w*.9,h*4.3+u*.74))+shift,.68,2.14,3,noise_basis='PERLIN_ORIGINAL')
            notch=noise.noise(q*4.6+shift,noise_basis='PERLIN_ORIGINAL')
            k=1+bro*.238+layer*.126-abs(notch)*.073
            k=min(k, .906/max(.01,.751*u-.577*w+.303*h), .95/max(.01,-.46*u-.774*w-.26*h), .95/max(.01,.16*u+.136*w+h))
            px=a*(k*u+h*lean);py=b*(k*w+h*lean2)
            v.append((x+px*ct-py*st,y+px*st+py*ct,z+c*(k*h+u*.117)))
        faces=ff
    mChosen=mat or choice(rocks)
    if not (sub.startswith('06') and -4.26<x<5 and y<-4.6):
        geom(v,faces,mChosen,False)
    if det>2 and rr()<.41:
        for i in range(R.randrange(1,5)):
            posM=(x+a*U(-.67,.67),y+b*U(-.67,.67),z+c*.841);sizeM=(a*U(.3,.65),b*U(.19,.6),c*.154)
            if not sub.startswith("06"):lump(posM,sizeM,moss,2,.69,.31,True)
            else:
                for _ in range(len(topos[2][0])): rr()
def trunk(path,radii,m,den=24,rag=.083,ds=.18):
    P=[V(p) for p in path]
    v=[]
    phase=U(0,2*pi)
    pts=[];rrs=[]
    for i,(a,b) in enumerate(zip(P,P[1:])):
        count=max(1,int((b-a).length/ds))
        for j in range(count):
            f=j/count
            pts.append(a.lerp(b,f))
            rrs.append(radii[i]*(1-f)+radii[i+1]*f)
    pts.append(P[-1]);rrs.append(radii[-1])
    ax=None
    for i,(p,r) in enumerate(zip(pts,rrs)):
        t=(pts[min(len(pts)-1,i+1)]-pts[max(i-1,0)]).normalized()
        if ax==None:ax=X if abs(t.x)<.93 else Z
        u=t.cross(ax).normalized();ax=u.cross(t)
        for j in range(den):
            a=j*2*pi/den
            dis=rag*(.76*sin(5*a+phase+.7*p.z)+.89*cos(8*a-phase-.33*p.z)+.58*cos(19*a+phase+p.z)+.46*sin(3*a-p.z)+U(-.62,.62))
            v.append(p+(ax*cos(a)+u*sin(a))*r*(1+dis))
    surf(v,len(pts),den,m,True,True,True)
def blade(p,d,w,m,fold=False):
    v=V((-d.y,d.x,U(-.4,.4)*d.length)).normalized()*w
    c=p+d*.46
    if fold:
        a=p+d*.194;b=p+d*.738
        geom([p,a-v*.64,c-v,b-v*.756,p+d-Z*w*.54,b+v*.715,c+v,a+v*.69,c+Z*w*.428],[(0,1,2,8),(8,2,3,4),(8,4,5,6),(8,6,7,0)],m)
    elif sub[:2] in ('15','11','10','12') and p.z<9.1:
        a=p+d*.202;b=p+d*.691
        geom([p,a-v*.668,c-v,b-v*.81,p+d,b+v*.768,c+v,a+v*.675],[(0,1,2,3,4,5,6,7)],m)
    else:geom([p,c+v,p+d,c-v],[(0,3,2,1)],m)
def spray(q,rad,n,tone=1,fold=False):
    offset=U(0,4)
    for j in range(n):
        u=U(-1,1);theta=j*2.396+offset
        t=V((cos(theta),sin(theta),0))
        p=q+(t*sqrt(1-u*u)+Z*(u*.68))*(rad*rr()**.43)
        length=U(.081,.175) if not fold else U(.041,.105)
        a=U(-1.65,1.65)
        d=V((cos(theta+a),sin(theta+a),U(-.85,.53)))*length
        blade(p,d,U(.166,.352)*length,green[max(0,min(6,tone+choice([-1,-1,0,0,1,2])))],fold)
def branch(a,d,r,levels,dense=1):
    b=a+d*.46+V((U(-.146,.146),U(-.146,.146),U(-.13,.18)))*d.length
    c=a+d
    if r>.091:trunk([a,b,c],[r,r*.811,r*.581],bark,13,.112,.33)
    else:tube([a,b,c],[r,r*.7,r*.354],bark,5,False,False)
    if levels==1 and sub.startswith('11'):
        tips.extend(((c,treeTag),(b,treeTag)))
    if levels==0:
        tone=choice([1,1,2,4,4])
        for center in [b,c]:
            spray(center,max(.203,d.length*.593),int(39*dense),tone)
        return
    polar=atan2(d.y,d.x);start=U(0,6)
    for i in range(3):
        h=polar+start+2.094*i;factor=U(.494,.867)
        newd=(d.normalized()*.546+V((cos(h),sin(h),U(-.326,.74)))*.81+Z*.09).normalized()
        branch(c if i!=2 else b,newd*(d.length*factor),r*U(.44,.666),levels-1,dense)
sub='13  水生 · 荷叶'
lotus=[M('荷叶 · %d'%i,c,.367,leaf=.2) for i,c in enumerate([(.049,.116,.044),(.093,.16,.039),(.027,.096,.059),(.054,.136,.072),(.16,.184,.054),(.043,.112,.063),(.086,.149,.068),(.127,.157,.046)])]
vein=M('荷脉',(.096,.179,.071),.576)
padR=random.Random(485)
def pad(x,y,z,r):
    a=V((x,y,z))
    if z>water:
        tube([V((x-.079,y+.045,water-1.576)),V((x-.05,y,(z+water)*.5)),a],[.013,.011,.008],green[3],7)
    u=U(-.38,.333);w=U(-.29,.27)
    phi=padR.random()*6.283;ec=padR.uniform(.83,1.094);tilt=padR.uniform(-.23,.25)
    order=padR.randrange(3,7);n=padR.randint(15,19)
    age=padR.random();floating=z<water+.062
    torn=padR.choice([0,0,0,.097,.215,.34]) if age>.48 else 0
    curl=padR.uniform(.08,.24) if age<.22 else padR.uniform(-.046,.041)
    if age<.19:ec*=.68;r*=.79
    def pt(i,t):
        th=i*pi/40;xx=cos(th);yy=sin(th);ak=th+phi
        rim=1+.036*sin(ak*7+x)+.024*sin(th*3+phi)+.013*cos(ak*15)+.092*sin(th+phi)
        roll=(.061*sin(order*th+x)+.067*sin(7*th-y)+.023*sin(13*th+y)+.015*sin(17*th+z)+.017*cos(th*n))
        h=r*(t**1.87*(.168+tilt*.47)+t**3.21*roll+.083*t*t*sin(th*3+phi)+.018*cos(th*n)*sin(t*3.1416))+(u*xx+w*yy+tilt*yy)*t*r
        rim*=1-torn*max(0,cos(ak))**319*t**3
        rim*=1+.049*sin(th*2+phi)*t+.028*sin(ak*11)*t**3
        h+=r*t*t*(curl*(1.55+cos(2*th+phi))+.12*sin(ak)*t*(age-.47))
        if floating:h=.37*h+.02*r*t*t
        return V((x+xx*r*t*rim,y+yy*r*t*rim*ec,max(water+.006,z+h)))
    surf([pt(i,j/8) for j in range(9) for i in range(80)],9,80,lotus[(choice([0,1,2,3])+int(age*14))%7 if age<.94 else (choice([0,1,2,3])*0+7)],True,True)
    for i in range(0,80,5):
        tube([pt(i,j/8)+Z*.00154 for j in range(8)],[.003,.0026,.0019,.0014,.001,.00082,.00051,.00015],vein,4,False,False)
    lump(a+Z*.004,(.021,.021,.011),vein,2)
bronze=M('莲蓬',(.188,.207,.046),.47)
gold=M('花蕊',(.67,.321,.04),.47)
rosy=[M('菡萏 %i'%i,c,.42,leaf=.235) for i,c in enumerate([(.572,.059,.156),(.765,.18,.312),(.753,.518,.52),(.196,.286,.086)])]
def flower(x,y,z,r):
    a=V((x,y,z));up=V((U(-.25,.21),U(-.23,.21),1)).normalized()
    ax=up.cross(X).normalized();ay=up.cross(ax)
    tube([V((x-.051,y+.092,water-1.576)),a-up*.32,a],[.009,.0067,.005],green[3],6)
    opened=x in [7.25,3.72] or sin(x*3.7+y*7.4)>.36
    opening=1. if x==7.25 else .67 if x==3.72 else .24 if x==6.02 else .885 if opened else .052+.18*abs(sin(x*4))
    rr=random.Random(x*2587)
    if opened:
        tube([a,a+up*.041],[.017,.027],bronze,19)
        for j in range(80):
            d=ax*cos(j*2.4)+ay*sin(j*2.4)
            b=a+d*rr.uniform(.022,.042)+up*rr.uniform(.031,.058)
            tube([a+d*.017,b],[.0019,.0011],gold,4)
            lump(b,(.0019,.0018,.00275),gold,1)
    count=22 if opened else 12
    for j in range(count):
        theta=j*2.397+rr.uniform(-.107,.107)
        d=ax*cos(theta)+ay*sin(theta);u=up.cross(d)
        h=j/count
        tilt=(.24+1.26*h+rr.uniform(-.158,.093))*opening
        height=1.18-.54*h if not opened else .694+.236*h
        height*=rr.uniform(.92,1.135)
        curve=rr.uniform(-.21,.17)
        pts=[]
        for k in range(15):
            t=k/14
            rr0=sin(t*pi)**.745
            for i in range(-5,6):
                w=i/5
                ang=tilt+.276*opening*(1-t)+.127*w*w
                z0=cos(ang)*height*t+.046*w*w*rr0
                width=(.189+.083*h+.061*opening)*rr0*w
                radial=sin(ang)*height*t+(.189+.078*h)*rr0+.296*h**3*t**6-.086*w*w*rr0
                pts.append(a+(up*z0+d*radial+u*(width+curve*t**3*.36))*r)
        surf(pts,15,11,rosy[(2 if j%4 else 1) if opened and j<20 else 0 if h<.21 else 1 if h<.56 else 2 if h<.79 else 3],False,True)
