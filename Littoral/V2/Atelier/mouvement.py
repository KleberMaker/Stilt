from pathlib import Path
import bpy,sys,numpy as np
from mathutils import Vector
here=Path(__file__).parent.resolve()
proj=here.parent
bpy.ops.wm.open_mainfile(filepath=str(proj/'Stilt-Littoral-V2.blend'))
s=bpy.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
bo=rig.pose.bones
parts=[o.name[4:-2] for o in s.objects if o.name.startswith('Axe ') and o.name.endswith(' 0')]
pieds=['AR.G','AV.G','AR.D','AV.D']
print('Cylinders',parts)
tr={k:[] for k in parts+['head','sea','thorax']+pieds}
lengths={k:[] for k in parts};head=None
forward=Vector((0,-1,0))
for i in range(1,601):
    s.frame_set(i)
    cam=s.camera.matrix_world
    def where(p,v=0):
        pos=cam.inverted()@p
        return [float(np.clip(pos.x/max(pos.length,.1)*1.32,-1,1)),pos.length,v]
    for k in parts:
        a,b=[s.objects['Axe '+k+' '+str(j)].matrix_world.translation.copy() for j in [0,1]]
        le=(a-b).length
        tr[k].append(where((a+b)*.5,le));lengths[k].append(le)
    for k in pieds:
        p=bo['Pied.'+k].head.copy();p.z-=1.14
        tr[k].append(where(p,p.z))
    q=bo['Tête'].matrix.to_quaternion()
    d=q.rotation_difference(head).angle if head is not None else 0
    tr['head'].append(where(bo['Tête'].head.copy(),min(d,6.283185-d)))
    head=q.copy()
    tr['sea'].append(where(Vector((-42,bo['Thorax'].head.y,0))))
    tr['thorax'].append(where(bo['Thorax'].head.copy()))
for c in parts:print(c,'amplitude (m)',round(min(lengths[c]),3),round(max(lengths[c]),3),'vitesse max (m/s)',round(np.max(np.abs(np.diff(lengths[c])))*24,3))
for j in range(9,601,20):
    k=pieds[((j-9)//20)%4]
    print('strike',j,k,*[round(x,3) for x in tr[k][j-1]])
print('head', max(v[2] for v in tr['head']))
np.savez(here/'mouvement.npz',**tr)
