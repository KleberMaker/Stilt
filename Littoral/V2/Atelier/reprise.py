from pathlib import Path
import bpy,sys,time
here=Path(__file__).parent.resolve()
proj=here.parent
f1,f2=[int(k) for k in sys.argv[sys.argv.index('--')+1:][:2]]
bpy.ops.wm.open_mainfile(filepath=str(proj/'Stilt-Littoral-V2.blend'))
s=bpy.context.scene
pref=bpy.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX';pref.get_devices()
for d in pref.devices:d.use=(d.type=='OPTIX')
if any(d.use for d in pref.devices):s.cycles.device='GPU'
s.render.use_sequencer=False
s.render.use_persistent_data=True
s.render.use_file_extension=True
s.render.use_overwrite=False
directory=here/'corrections'
directory.mkdir(exist_ok=True)
s.render.filepath=str(directory/'f')
s.render.image_settings.file_format='PNG'
t=time.monotonic()
def show(sc,*a):print('Image',sc.frame_current,sc.camera.name,'temps cumulé',round(time.monotonic()-t,1),flush=True)
bpy.app.handlers.render_write.append(show)
s.frame_start=f1;s.frame_end=f2
s.frame_set(f1)
bpy.ops.render.render(animation=True)
