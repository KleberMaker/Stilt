from pathlib import Path
import bpy,time,os,json
wd=Path(__file__).parent.resolve()
print("Start",os.getpid(),flush=True)
bpy.ops.wm.open_mainfile(filepath=str(wd.parent.parent/'Stilt-Littoral-V2.blend'))
s=bpy.context.scene
print(bpy.app.binary_path,bpy.app.version_string,s.name,[(m.frame,m.name) for m in s.timeline_markers],flush=True)
for f in [1,136,380,600]:
    s.frame_set(f)
    print(f,[(o.name,o.data.type,round(o.data.energy,1)) for o in s.objects if o.type=='LIGHT'],flush=True)
print('ACTIONS',len(bpy.data.actions),[(a.name,len(a.layers),len(a.layers[0].strips[0].channelbags)) for a in list(bpy.data.actions)[:5]])
print('SON',[(q.name,q.frame_start,q.frame_duration,q.volume,q.sound.packed_file.size) for q in s.sequence_editor.strips])
print('SKY',s.world.name,'EXPO',s.view_settings.look,s.view_settings.exposure,'CO',s.compositing_node_group)
print('GPU',s.cycles.device,'LUT',[(n.name,n.inputs[1].default_value) for n in s.world.node_tree.nodes if n.type=='BACKGROUND'])
print('MIST',[(m.name,n.inputs[1].default_value) for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type=='EMISSION' and 'Brume' in n.label][:6])
print('STEPS',[(a.name,fc.data_path,len(fc.keyframe_points),[(p.co.x,p.co.y,p.interpolation) for p in fc.keyframe_points[:3]]) for a in bpy.data.actions for fc in a.layers[0].strips[0].channelbags[0].fcurves if fc.data_path=='hide_render'][:2])
print('DONE',flush=True)
