import bpy,time
from pathlib import Path
here=Path(__file__).parent.resolve()
s=bpy.context.scene
pref=bpy.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX';pref.get_devices()
for d in pref.devices:d.use=(d.type=='OPTIX')
print('Rendu sur',[(d.name,d.type) for d in pref.devices if d.use],flush=True)
if any(d.use for d in pref.devices):s.cycles.device='GPU'
s.render.use_persistent_data=False
s.render.use_file_extension=True
s.render.use_overwrite=False
s.render.filepath=str(here/'frames'/'f')
s.render.image_settings.file_format='PNG'
t=time.monotonic()
def show(sc,*a):
    print('Image',sc.frame_current,sc.camera.name,'temps cumulé',round(time.monotonic()-t,1),flush=True)
bpy.app.handlers.render_write.append(show)
bpy.ops.render.render(animation=True)
