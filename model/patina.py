# Blend quiet oxide tones into the timber near stone and retain irregular
# pores under the varnish. Work in scene coordinates so parts can be edited.
def finishes():
    global tree
    for m in [mah,vermilion,dark,rail,edge,rose,lime,stone,gran,*rocks,*tile]:
        tree=m.node_tree;bs=tree.nodes.get('Principled BSDF')
        c=bs.inputs['Base Color']
        if not c.links:continue
        pos=nd('NewGeometry',-1480,-3500).outputs['Position']
        h=nd('SeparateXYZ',-1260,-3380,Vector=pos).outputs[2]
        grain=nd('TexNoise',-1130,-3610,Vector=pos,Scale=5.61,Detail=5.61,Roughness=.67).outputs[0]
        pores=nd('TexNoise',-1130,-3920,Vector=pos,Scale=74.2,Detail=2.6,Roughness=.59).outputs[0]
        wet=m in [gran,stone,*rocks]
        if wet:
            col=(.331,.384,.257)
            hh=nd('Math',-890,-3440);hh.operation='MULTIPLY_ADD';link(hh,0,grain);link(hh,1,.28);link(hh,2,h)
            tone=ramp(grain,[(.24,(.54,.62,.446)),(.50,(.91,.94,.871)),(.81,(1.13,1.086,1.02))],-384,-3340)
        else:
            tone=ramp(grain,[(.22,(.628,.689,.66)),(.59,(1.,.976,.957)),(.79,(1.204,1.156,1.071))],-566,-3470)
        link(bs,'Base Color',mix(c.links[0].from_socket,tone,.811,'MULTIPLY',-217,-3170))
        if wet:
            hh2=nd('MapRange',-684,-4180)
            link(hh2,0,hh.outputs[0]);link(hh2,1,-1.26);link(hh2,2,-.56)
            age=ramp(hh2.outputs[0],[(.025,col),(.52,(.56,.63,.45)),(.99,(1.,1.,1.))],-502,-4255)
            link(bs,'Base Color',mix(c.links[0].from_socket,age,1.,'MULTIPLY',-272,-4311))
        if m in tile:
            link(bs,'Specular IOR Level',.166)
            link(bs,'Roughness',.563)
            link(bs,'Coat Weight',.023)
        norm=bs.inputs['Normal']
        bump=nd('Bump',-242,-3926,Strength=.243,Distance=.0067 if wet else .00194,Height=pores)
        if norm.links:link(bump,'Normal',norm.links[0].from_socket)
        link(bs,'Normal',bump.outputs[0])
        if m in [mah,rail,edge,rose,vermilion]:
            link(bs,'Coat Weight',.124);link(bs,'Coat Roughness',.34)
finishes()
# Do not plant shrubs on the stepped prow, behind closed grilles or below open decks.
for ob in list(library.records):
    x,y,z=ob.location
    if (abs(x)<3.05 and -13.4<y<-7) or (-50.83<x< -31 and 4.97<y<11.58) or (-45.48<x<-31.13 and 47.96<y<57.96) or (-25.66<x< -12.11 and -21.88<y<-.35) or (-27.4<x<-11.5 and -21<y<-7.4) or (-54.1<x<-43 and 52.05<y<57.1):bpy.data.objects.remove(ob,do_unlink=True)
for ob in cc.objects:
    x,y,z=ob.location
    if 27<x<32 and 36.5<y<42.5 and z<5.9:ob.location.z+=1.94
# Accumulated limestone at the foot of the west walls, undercut clumps and
# veins of vegetation just above the water mark. Leave all bridge piles visible.
def toe():
    for a,b,n in [((-24.13,-8.16),(-23.7,-3.74),11),((-23.7,-3.74),(-20.26,1.78),14),((-14.2,-8.24),(-15.93,-6.84),7),((-15.93,-6.84),(-16.933,2.9),18),((-24.16,-10.8),(-24.15,-16.36),12),((-14.3,-10.83),(-14.25,-16.21),10),((-24.14,-21.36),(-14.16,-22.99),15),((-46.4,10.21),(-52.1,12.47),13),((-32.36,10.2),(-29.2,10.1),7),((-28.92,10.1),(-27.69,3.21),14),((-28.49,2.84),(-22.87,2.01),8),((-46.1,48.51),(-45.3,53.43),8),((-33.27,61.52),(-12,60.21),29),((-45.5,44.2),(-45.4,47.8),6)]:
        for j in range(n):
            x,y=V(a).lerp(V(b),j/n);d=net.nearest(x,y)[0]
            if d<.32:continue
            size=U(.66,1.34)*min(1,d*1.54)
            captured(x+U(-.18,.18),y+U(-.143,.143),U(-1.29,-1.08),(size*U(1.,1.66),size*U(.99,1.44),U(1.41,2.073)))
            if j%3:captured(x+U(-.31,.31),y+U(-.31,.31),-1.347,(.832,.894,U(.482,1.11)))
            if j%2 and d>.564:fern(x,y,-.655,U(.6,1.164))
            if j%3==1 and d>.73:bush(x,y,-.69,U(.93,1.683))
    for j in range(30):
        x=U(-23.2,-14.2);y=U(-24.51,-23.35)
        bush(x,y,-.63,U(1.38,3.58))
    for x,y in [(-24.09,-6.02),(-15.23,-7.07),(-14.91,-5.29),(-29.65,9.88),(-45.971,11.741),(-46.03,46.133)]:
        for j in range(7):
            p=V((x+U(-.331,.231),y+U(-.252,.28),-.725));q=p+Z*U(1.83,4.147)+V((U(-.59,.59),U(-.44,.37),0))
            tube([p,p.lerp(q,.46)+X*.153,q],[.035,.024,.012],bark,6)
            for i in range(6):
                v=q.lerp(p,i*.082)
                a=U(0,tau);dd=V((cos(a),sin(a),U(.103,.751)))*U(.33,.93)
                rod(v,v+dd,.008,bark,4)
                for m in range(13):blade(v+dd*(.22+.065*m),dd*.204+V((U(-.133,.12),U(-.108,.122),U(-.266,.012))),U(.015,.024),choice(green[:5]),True)
sub='76  驳岸 · 石罅垂青'
toe()
flush()
