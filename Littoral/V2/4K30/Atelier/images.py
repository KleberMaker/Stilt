from pathlib import Path
import bpy, sys, os, time, struct
here=Path(__file__).parent.resolve()
proj=here.parent
dest=proj/'Images'
dest.mkdir(exist_ok=True)
start,last,attempt=map(int,sys.argv[sys.argv.index('--')+1:][:3])
bpy.ops.wm.open_mainfile(filepath=str(proj/'Stilt-Littoral-4K30.blend'))
s=bpy.context.scene
pref=bpy.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX'
pref.get_devices()
for d in pref.devices:d.use=(d.type=='OPTIX')
s.cycles.device='GPU' if any(d.use for d in pref.devices) else 'CPU'
if attempt>0:s.cycles.denoising_use_gpu=False
rd=s.render
assert (rd.resolution_x,rd.resolution_y,rd.resolution_percentage,rd.fps,rd.fps_base,s.frame_end)==(3840,2160,100,30,1.,750)
rd.use_sequencer=False
rd.use_persistent_data=False
rd.use_overwrite=True
rd.use_file_extension=True
print('STILT',os.getpid(),start,last,s.cycles.samples,rd.engine,s.cycles.device,[(d.name,d.type) for d in pref.devices if d.use], flush=True)
def valid(p):
    if not p.exists() or p.stat().st_size<12000:return False
    with p.open('rb') as f:
        h=f.read(24)
        f.seek(-8,2)
        return h[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',h[16:24])==(3840,2160) and f.read()==b'IEND\xaeB\x60\x82'
for i in range(start,last+1):
    if (here/'passage-blender.flag').exists():break
    p=dest/('Stilt-%04d.png'%i)
    if valid(p):continue
    tmp=here/'calcul.png'
    s.frame_set(i)
    assert s.camera==max((m for m in s.timeline_markers if m.camera and m.frame<=i),key=lambda m:m.frame).camera
    rd.filepath=str(tmp)
    print('Image',i,'sur 750',s.camera.name,flush=True)
    t=time.monotonic()
    assert 'FINISHED' in bpy.ops.render.render(write_still=True) and valid(tmp)
    os.replace(tmp,p)
    print('OK',p.name,'%.2f s'%(time.monotonic()-t),p.stat().st_size,flush=True)
