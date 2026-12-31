# Imported surface-captured assets, stored once and shared between instances.
from mathutils import Quaternion, Matrix, Euler
from pathlib import Path
import json,math
def worldLighting():
    global tree
    tree=s.world.node_tree
    env=nd('TexEnvironment',-620,360)
    env.image=bpy.data.images.load(ROOT+'/raw/kloofendal_overcast_puresky.hdr')
    coord=nd('TexCoord',-1210,330)
    vec=nd('VectorRotate',-928,330,Vector=coord.outputs['Generated'],Angle=1.32)
    vec.rotation_type='Z_AXIS'
    link(env,'Vector',vec.outputs[0])
    out=tree.nodes.get('Background')
    skyRay=nd('LightPath',-1090,161)
    # Reduce visible sky luminance without starving diffuse bounce under eaves
    weight=nd('Math',-850,121);weight.operation='MULTIPLY_ADD'
    link(weight,0,skyRay.outputs['Is Camera Ray']);link(weight,1,-.822);link(weight,2,1.)
    weight.name='Camera sky'
    tint=mix(env.outputs[0],(.777,.902,1.,1.),skyRay.outputs['Is Camera Ray'],'MULTIPLY',-361,181)
    link(out,'Color',mix(tint,weight.outputs[0],1,'MULTIPLY',-116,281))
    link(out,'Strength',1.31)
    for light in bpy.data.lights:
        if light.type=='SUN':
            light.energy=5.32;light.color=(1,.863,.72);light.angle=.034
worldLighting()
# Coordinate-aligned normal and roughness maps on painted and mineral finishes.
def loadImg(file,data=False):
    im=bpy.data.images.load(ROOT+'/raw/'+file,check_existing=True)
    if data:im.colorspace_settings.name='Non-Color'
    return im
def imageNode(f,x,y,uv,nt=False):
    a=nd('TexImage',x,y,Vector=uv);a.image=loadImg(f,nt)
    return a.outputs[0]
def realSurf():
    global tree
    grouped={}
    for m in [*pavers,*tile,ridge,gran,lime,old,dark,mah,stone,bark]:
        tree=m.node_tree;p=tree.nodes.get('Principled BSDF')
        node=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
        key=node.image.name[:-4]
        coord=node.inputs[0].links[0].from_node
        scale=list(coord.inputs[1].default_value)
        if m==bark:
            key='japanese_zelkova_bark';node.image=loadImg(key+'_diff.jpg')
            scale=[.743,.743,.658];coord.inputs[1].default_value=scale
            pat=nd('TexNoise',-1160,2850,Scale=3.15,Detail=5.2,Vector=coord.outputs[0],Roughness=.692)
            tint=ramp(pat.outputs[0],[(.263,(.021,.039,.016)),(.512,(.119,.116,.096)),(.693,(.294,.307,.261))],-784,2794)
            mossGrade=ramp(pat.outputs[0],[(.294,(.813,)*3),(.489,(.017,)*3)],-782,2390)
            base=mix(node.outputs[0],tint,1,'MULTIPLY',-424,2796)
            flake=nd("TexNoise",-1190,3410,Vector=coord.outputs[0],Scale=21.4,Detail=6.7,Roughness=.824).outputs[0]
            base=mix(base,ramp(flake,[(.279,(.061,.086,.04)),(.451,(.387,.399,.333)),(.576,(1.213,1.201,1.134)),(.71,(2.989,3.201,2.57))],-845,3410),.863,'MULTIPLY',-378,3370)
            link(p,'Base Color',mix(base,(.014,.026,.006,1),mossGrade,'MIX',-112,2740))
        if m in [mah,dark]:scale=[1.4,1.4,.46];coord.inputs[1].default_value=scale
        if m in [lime,old]:
            # Thin limewash picks up slight staining and pastel pigment shifts.
            wash=nd('TexNoise',-1330,1970,Scale=6.21,Detail=6.04,Vector=coord.outputs[0],Roughness=.74)
            col=p.inputs['Base Color'].links[0].from_socket
            grime=ramp(wash.outputs[0],[(.246,(.47,.499,.478)),(.546,(1.,.991,.983)),(.775,(1.151,1.15,1.15))],-942,1940)
            link(p,'Base Color',mix(col,grime,.315,'MULTIPLY',-460,1820))
        grouped[m]=scale
        uv=nd('TexCoord',-1580,-2120).outputs['UV']
        nor=imageNode(key+'_nor.jpg',-1150,-2040,uv,True)
        amount=.83 if m==bark else .32 if m in [lime,old] else .33 if m in [dark,mah] else .592
        normal=nd('NormalMap',-619,-2040,Strength=amount,Color=nor).outputs[0]
        if m in [gran,stone,*pavers]:
            normal=nd('Bump',-307,-2240,Strength=.333,Distance=.0026,Height=node.outputs[0],Normal=normal).outputs[0]
        if m==bark:
            normal=nd('Bump',-282,-2670,Strength=.462,Distance=.041,Height=flake,Normal=normal).outputs[0]
        link(p,'Normal',normal)
        rough=imageNode(key+'_rough.jpg',-1144,-2570,uv,True)
        limits=(.318,.594) if m in [mah,dark] else (.334,.679) if m in [*pavers,gran,stone] else (.286,.717) if m in tile else (.447,.891)
        link(p,'Roughness',ramp(rough,[(.25,(limits[0],)*3),(.82,(limits[1],)*3)],-684,-2611))
    for ob in s.objects:
        if ob.type!='MESH' or ob.active_material not in grouped:continue
        mesh=ob.data;positions=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get('co',positions)
        vids=np.empty(len(mesh.loops),np.int32);mesh.loops.foreach_get('vertex_index',vids)
        pos=positions.reshape(-1,3)[vids]*np.array(grouped[ob.active_material])
        norms=np.empty(len(mesh.polygons)*3,np.float32);mesh.polygons.foreach_get('normal',norms)
        counts=np.empty(len(mesh.polygons),np.int32);mesh.polygons.foreach_get('loop_total',counts)
        axis=np.repeat(np.abs(norms.reshape(-1,3)).argmax(axis=1),counts)
        uv=np.column_stack([np.where(axis==0,pos[:,1],pos[:,0]),np.where(axis==2,pos[:,1],pos[:,2])])
        u=mesh.uv_layers.new(name='Surface')
        u.data.foreach_set('uv',uv.astype('f').ravel())
        mesh.update()
realSurf()
class ScanLibrary:
    def __init__(self):
        self.materials={};self.meshes={};self.records=[];self.rnd=random.Random(188)
        self.cols={}
    def mat(self,key):
        global tree
        if key in self.materials:return self.materials[key]
        plant=not key.startswith('rock')
        m=bpy.data.materials.new('实物 · '+key);m.use_nodes=True;tree=m.node_tree
        p=tree.nodes.get('Principled BSDF');p.location=(220,318);out=tree.nodes['Material Output'];out.location=(970,462)
        uv=nd('TexCoord',-1790,130).outputs['UV']
        diffuse=imageNode(key+'_diff.jpg',-1440,700,uv)
        normal=imageNode(key+'_nor.jpg',-1450,350,uv,True)
        rough=imageNode(key+'_rough.jpg',-1450,-20,uv,True)
        link(p,'Normal',nd('NormalMap',-590,121,Color=normal,Strength=.61 if plant else .917).outputs[0])
        v=nd('NewGeometry',-1760,-620).outputs['Position']
        pat=nd('TexNoise',-1290,-526,Scale=5.62,Detail=6.2,Roughness=.724,Vector=v).outputs[0]
        if plant:
            tint=(.424,.534,.349,1) if key=='shrub_03' else (.72,.829,.662,1) if key=='grass_medium_02' else (.773,.983,.596,1) if key=='fern_02' else (.67,.836,.596,1)
            if key=='shrub_03':
                group=nd('ObjectInfo',-1631,-520).outputs['Random']
                tint=ramp(group,[(0,(.373,.526,.266)),(.31,(.41,.602,.307)),(.62,(.521,.673,.348)),(.88,(.661,.751,.317)),(1,(.711,.702,.338))],-1250,-510)
            col=mix(diffuse,tint,1,'MULTIPLY',-792,720)
            col=mix(col,ramp(pat,[(.23,(.54,.632,.454)),(.731,(1.414,1.21,.959))],-874,-340),.748,'MULTIPLY',-380,694)
            link(p,'Base Color',col);link(p,'Roughness',rough);link(p,'Specular IOR Level',.201)
            alpha=imageNode(key+'_alpha.png',-947,-1095,uv,True)
            trans=nd('BsdfTranslucent',167,-110,Color=col)
            blend=nd('MixShader',520,244);link(blend,0,.316);link(blend,1,p.outputs[0]);link(blend,2,trans.outputs[0])
            plain=nd('BsdfTransparent',466,821)
            mask=nd('MixShader',774,540);link(mask,0,alpha);link(mask,1,plain.outputs[0]);link(mask,2,blend.outputs[0]);link(out,0,mask.outputs[0])
        else:
            z=nd('SeparateXYZ',-1199,-920,Vector=v).outputs[2]
            hh=nd('Math',-680,-563);hh.operation='MULTIPLY_ADD';link(hh,0,pat);link(hh,1,.26);link(hh,2,z)
            a=nd('Math',-434,-562);a.operation='ADD';link(a,0,hh.outputs[0]);link(a,1,1.4)
            wet=ramp(a.outputs[0],[(.143,(.172,.24,.167)),(.292,(.298,.367,.264)),(.627,(.667,.745,.756))],-198,-478)
            col=mix(diffuse,wet,1,'MULTIPLY',-597,623)
            spore=ramp(pat,[(.491,(0.,)*3),(.612,(.397,)*3),(.682,(.879,)*3)],-1119,-771)
            link(p,'Base Color',mix(col,(.021,.045,.006,1),spore,'MIX',-263,659))
            link(p,'Roughness',mix(rough,wet,.8,'MULTIPLY',38,-340))
        self.materials[key]=m
        return m
    def mesh(self,key,i):
        from mathutils import Quaternion
        if (key,i) in self.meshes:return self.meshes[key,i]
        data=json.loads(Path('raw/'+key+'.gltf').read_text());buf=Path('raw/'+key+'.bin').read_bytes()
        def field(n):
            a=data['accessors'][n];v=data['bufferViews'][a['bufferView']]
            dim={'SCALAR':1,'VEC3':3,'VEC2':2}[a['type']]
            dt=np.dtype({5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']])
            return np.ndarray((a['count'],dim),dtype=dt,buffer=buf,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',dim*dt.itemsize),dt.itemsize)).copy()
        obj=data['nodes'][i];pr=data['meshes'][obj['mesh']]['primitives'][0]
        coords=field(pr['attributes']['POSITION'])
        if 'rotation' in obj:
            x,y,z,w=obj['rotation'];coords=coords@np.array(Quaternion((w,x,y,z)).to_matrix()).T
        coords=coords[:,[0,2,1]].copy();coords[:,1]*=-1
        if key.startswith('rock'):
            coords=(coords-(np.max(coords,axis=0)+np.min(coords,axis=0))*.5)/np.ptp(coords,axis=0)
        faces=field(pr['indices']).reshape(-1,3);uv=field(pr['attributes']['TEXCOORD_0']);uv[:,1]=1.-uv[:,1]
        mesh=bpy.data.meshes.new(obj['name'])
        mesh.vertices.add(len(coords));mesh.vertices.foreach_set('co',coords.astype('f').ravel())
        mesh.loops.add(faces.size);mesh.loops.foreach_set('vertex_index',faces.astype(np.int32).ravel())
        mesh.polygons.add(len(faces));mesh.polygons.foreach_set('loop_start',np.arange(0,faces.size,3,dtype=np.int32))
        mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),bool));mesh.update(calc_edges=True)
        layer=mesh.uv_layers.new(name='Measured');layer.data.foreach_set('uv',uv[faces.ravel()].astype('f').ravel())
        mesh.materials.append(self.mat(key));mesh.update()
        self.meshes[key,i]=mesh
        return mesh
    def place(self,key,i,xyz,size,rot):
        rock=key.startswith('rock');group='37  湖石 · 实物岩面' if rock else '38  林下 · 叶片与草丛'
        if group not in self.cols:
            co=bpy.data.collections.new(group);s.collection.children.link(co);self.cols[group]=co
        m=self.mesh(key,i);ob=bpy.data.objects.new(m.name,m);self.cols[group].objects.link(ob)
        ob.location=xyz;ob.scale=(size,size,size) if isinstance(size,(float,int)) else size;ob.rotation_euler=rot
        self.records.append(ob)
library=ScanLibrary()
