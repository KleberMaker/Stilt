from pathlib import Path
import bpy
here=Path(__file__).parent.resolve()
proj=here.parent
master=proj/'Stilt-Littoral.blend'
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
