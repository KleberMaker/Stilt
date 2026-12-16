import bpy
t=bpy.data.node_groups.new('C','CompositorNodeTree');s=bpy.context.scene
n=t.nodes.new('CompositorNodeGlare')
print([p.identifier for p in n.bl_rna.properties if 'glare' in p.identifier or 'type' in p.identifier or 'quality' in p.identifier])
print([(q.name,str(getattr(q,'default_value',None)),q.type) for q in n.inputs])
for q in n.inputs:
    if q.type=='MENU':
        for v in ['Fog Glow','FOG_GLOW','Medium','MEDIUM']:
            try:q.default_value=v;print(q.name,'yes',v)
            except Exception as e:print(str(e)[:230])
print([(q.name,q.type) for q in n.outputs])
print([a for a in dir(s) if 'composit' in a])

