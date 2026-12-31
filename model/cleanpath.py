# Recess the inlet stone bed beneath the first paving course. Leave a few trailing
# fern tips along the sides, but keep the entire walkable surface clear.
import bpy,math
from mathutils import Vector
def path_y(x):
    w=min(1,max(0,(x-8.2)/31)); a=math.pi*w
    return 6.54+2.61*w*w*(3-2*w)+(.68*math.sin(2*a)-.25*math.sin(4*a))*math.sin(a)**2
def finishGarden():
    scene=bpy.context.scene
    bpy.context.view_layer.update()
    for ob in scene.objects:
        if ob.type!='MESH' or not ob.active_material:continue
        tag=ob.users_collection[0].name[:2];name=ob.active_material.name
        if tag=='35' and name.startswith('湖石'):
            for v in ob.data.vertices:
                x,y,z=v.co
                if x>37.1 and 6.52<y<11.4 and z>-.68:
                    v.co.z=-.68+(z+.68)*.131
            for f in ob.data.polygons:f.use_smooth=True
            ob.data.update()
        if tag in ('37','38') and 7.52<ob.location.x<39.9 and abs(ob.location.y-path_y(ob.location.x))<3.1:
            margin=.958 if tag=='37' else .808
            d=1 if ob.location.y>path_y(ob.location.x) else -1
            dist=margin
            for v in ob.data.vertices:
                x,y,z=ob.matrix_world@v.co
                if z<-.444 or z>1.71:continue
                dist=min(dist,d*(y-path_y(x)))
            if dist<margin:ob.location.y+=d*(margin-dist+.052)
        if tag=='31' and name.startswith('铺地'):
            # Replace glossy finishes with porous dressed stone on the open path.
            mat=ob.active_material.copy();mat.name='铺地 岸 '+name[-1]
            tree=mat.node_tree;p=tree.nodes.get('Principled BSDF')
            for link in list(p.inputs['Roughness'].links):tree.links.remove(link)
            p.inputs['Roughness'].default_value=.608
            ob.active_material=mat
    scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1.43
    scene.cycles.transparent_max_bounces=21
    bpy.context.view_layer.update()
finishGarden()
