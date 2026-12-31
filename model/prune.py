# Bend the overhanging limbs outside the north eaves without breaking branch junctions.
def clearEaves():
    import bpy,numpy as np
    def shift(coords):
        x,y,z=coords.T
        def smooth(v):
            t=np.clip(v,0.,1.)
            return t*t*(3-2*t)
        mask=smooth((z-2.16)/.883)*smooth((8.74-z)/2.34)*smooth((x+53.6)/3.51)*smooth((-40.87-x)/3.353)*smooth((y-2.95)/2.956)
        return mask*np.maximum(0,10.657-y)*.962
    for ob in list(bpy.context.scene.objects):
        if ob.type!='MESH' or not ob.active_material:continue
        m=ob.active_material.name
        if ob.data.name.startswith('冠簇'):
            x,y,z=ob.location
            if -54<x<-40.2 and 3<y<14 and 1.36<z<9.24:
                d=shift(np.array([[x,y,z]]))[0]
                ob.location.y+=d
                if -51.6<x<-42.63 and 5.7<ob.location.y<11.91 and z<7.33:
                    ob.location.y=max(11.982,ob.location.y)
                    ob.scale*=.824
        elif m.startswith(('古树','树叶')):
            mesh=ob.data
            pts=np.empty((len(mesh.vertices),3),'f')
            mesh.vertices.foreach_get('co',pts.ravel())
            if len(pts)<1 or pts[:,0].min()>-41 or pts[:,2].max()<2.16:continue
            dy=shift(pts)
            if dy.max()>.0001:
                pts[:,1]+=dy
                mesh.vertices.foreach_set('co',pts.ravel());mesh.update()
    bpy.context.view_layer.update()
clearEaves()
