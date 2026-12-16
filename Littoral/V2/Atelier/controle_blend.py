from pathlib import Path
import bpy
here=Path(__file__).parent.resolve()
proj=here.parent
master=proj/'Stilt-Littoral-V2.blend'
bpy.ops.wm.open_mainfile(filepath=str(master))
s=bpy.context.scene
print('Libraries',list(bpy.data.libraries))
print('Sounds',[(q.name,q.packed_file.size if q.packed_file else None,q.filepath) for q in bpy.data.sounds])
print('Rig',[(o.name,len(o.pose.bones)) for o in s.objects if o.type=='ARMATURE'])
print('File',master.name,master.stat().st_size)
print('Angles',[(m.frame,m.camera.name) for m in s.timeline_markers])
print('Image',s.render.engine,s.cycles.samples,s.render.resolution_x,s.render.resolution_y,s.render.fps,s.frame_end)
print('Missing',[(o.name,o.type) for o in bpy.data.objects if o.is_missing])
assert len(bpy.data.libraries)==0 and len(bpy.data.sounds)==3 and all(q.packed_file for q in bpy.data.sounds)
assert len([o for o in s.objects if o.type=='ARMATURE'])==1 and len(bpy.data.cameras)==5
print('Descriptions',len(next(d for d in bpy.data.texts if 'Repères' in d.name).as_string()))
actions=[a for a in bpy.data.actions if a.asset_data]
print('Reusable actions inside scene', [a.name for a in actions])
assert any(o.animation_data and o.animation_data.action for o in s.objects if o.type=='ARMATURE')
from math import degrees
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
rig=next(o for o in s.objects if o.type=='ARMATURE')
assert len(s.timeline_markers)==5
for idx,(a,b) in enumerate([(1,132),(133,252),(253,372),(373,480),(481,600)]):
    start=None;maxdist=0.;maxtilt=0.;shift=0.;minhead=999.
    for f in range(a,b+1):
        s.frame_set(f)
        ca=s.camera
        assert ca.name.startswith('%02d'%(idx+1))
        if start is None:
            start=ca.matrix_world.copy()
            lens=ca.data.lens
        dur=(b-a+1)/24
        assert dur>=4
        maxdist=max(maxdist,(ca.matrix_world.translation-start.translation).length)
        angle=ca.matrix_world.to_quaternion().rotation_difference(start.to_quaternion()).angle
        maxtilt=max(maxtilt,degrees(min(angle,6.283185307-angle)))
        shift=max(shift,abs(lens-ca.data.lens))
        if idx!=1:
            for n in ('Tête','Cou.06'):
                for p in (rig.pose.bones[n].head,rig.pose.bones[n].tail):
                    v=world_to_camera_view(s,ca,rig.matrix_world@p)
                    minhead=min(minhead,1-v.y,v.x,1-v.x)
        if f==189:
            p=rig.pose.bones['Pied.AV.G'].head.copy();p.z=0
            d=ca.matrix_world.translation-p;print('Au contact',round(d.length,3),'m, hauteur objectif',round(d.z,3), 'cadre', world_to_camera_view(s,ca,p))
    print(ca.name,round(dur,3),'secondes, déplacement maximal',round(maxdist,3),'m, rotation',round(maxtilt,3),'degrés, variation focale',shift,'marge cadre tête',round(minhead,3))
    if idx==1:assert maxtilt<.01 and maxdist<.0001 and not shift
    if idx in [0,3]:assert maxdist<.001
    if idx in [2,4]:assert maxdist>10. and maxtilt<5.
print('Chronologie et déplacements vérifiés')
