def wear():
    global tree
    for m in (mah,rail,rose,dark,edge,vermilion,*tile,lime,stone,gran):
        tree=m.node_tree;b=tree.nodes.get('Principled BSDF')
        pos=nd('NewGeometry',-2150,-5110).outputs['Position']
        def noiseAt(vec,scale,k):
            return nd('TexNoise',-1504,k,Vector=vec,Scale=scale,Detail=4.48,Roughness=.619).outputs[0]
        vec=nd('VectorMath',-1800,-5401);vec.operation='MULTIPLY'
        link(vec,0,pos);link(vec,1,(1,1,.21))
        runoff=noiseAt(vec.outputs[0],13,-5371)
        natural=noiseAt(pos,2.61,-5100)
        speck=noiseAt(pos,118,-5910)
        patches=mix(mix(natural,runoff,.542,'MIX',-1220,-5204),speck,.19,'MIX',-884,-5234)
        wooden=m in [mah,rail,rose,dark,edge,vermilion]
        tones=[(.314,(.65,.67,.631)),(.521,(1.,1.,1.)),(.587,(1.1,1.177,1.12)),(.669,(1.85,2.29,1.694))] if wooden else [(.321,(.49,.539,.43)),(.465,(.762,.782,.736)),(.59,(1.,.98,.95)),(.715,(1.24,1.171,1.021))]
        tone=ramp(patches,tones,-691,-5691)
        color=mix(b.inputs['Base Color'].links[0].from_socket,tone,.807,'MULTIPLY',-417,-5436)
        if m==lime:color=mix(color,(.78,.777,.753,1.),1.,'MULTIPLY',-206,-5622)
        link(b,'Base Color',color)
        if wooden:
            link(b,'Roughness',ramp(patches,[(.267,(.26,)*3),(.553,(.393,)*3),(.704,(.643,)*3)],-533,-6190))
            link(b,'Coat Weight',.082)
        if m in tile:link(b,'Roughness',ramp(natural,[(.34,(.415,)*3),(.641,(.681,)*3)],-700,-6362))
wear()
