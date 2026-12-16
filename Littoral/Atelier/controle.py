from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update()
if 'ray' in args:
    dg=bpy.context.evaluated_depsgraph_get()
    groups={}
    for i,(first,last,na) in enumerate(shots):
        for f in range(first,last+1):
            eye,focus,lens=framepoint(i,(f-first)/(last-first),f)
            ray=focus-eye
            side=unit(ray.cross(Z));up=unit(side.cross(ray))
            for x1,y1 in [(0,0),(.37,.2),(-.37,.2),(-.37,-.2),(.37,-.2)]:
                d=unit(unit(ray)+36/lens*(x1*side+y1*up))
                hit,loca,_,_,o,_=sc.ray_cast(dg,eye,d,distance=ray.length*(.46 if x1 else .71))
                if hit and (o.name in cLand.all_objects or o.name in cWreck.all_objects):
                    groups.setdefault((i,o.name),[]).append((f,(loca-eye).length))
    for k,l in groups.items():print(k,min(l)[0],max(l)[0],round(min(d for f,d in l),2),len(l))
print('OCCLUSION CHECK DONE',flush=True)
