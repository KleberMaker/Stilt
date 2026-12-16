from pathlib import Path
import bpy,sys,os
here=Path(__file__).parent.resolve()
proj=here.parent
quick='essai' in sys.argv
count=2 if quick else 750
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='La grève   /   assemblage 4K'
rd=sc.render;rd.resolution_percentage=100
rd.resolution_x=3840;rd.resolution_y=2160;rd.pixel_aspect_x=1;rd.pixel_aspect_y=1
rd.fps=30;rd.fps_base=1;rd.use_sequencer=True
rd.use_stamp=False;rd.use_compositing=False;rd.use_file_extension=True
sc.frame_start=1;sc.frame_end=count
sc.view_settings.view_transform='Standard'
sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
sc.sequencer_colorspace_settings.name='sRGB'
rd.dither_intensity=0.
rd.image_settings.media_type='VIDEO'
rd.image_settings.file_format='FFMPEG'
rd.ffmpeg.format='MPEG4'
rd.ffmpeg.codec='H264'
rd.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
rd.ffmpeg.ffmpeg_preset='GOOD'
rd.ffmpeg.gopsize=30
rd.ffmpeg.audio_codec='AAC'
rd.ffmpeg.audio_bitrate=192
rd.ffmpeg.audio_mixrate=48000
rd.ffmpeg.audio_channels='STEREO'
rd.ffmpeg.audio_volume=1.
ed=sc.sequence_editor_create()
pngs=[proj/'Images'/('Stilt-%04d.png'%i) for i in range(1,count+1)]
assert all(p.is_file() and p.stat().st_size>10000 for p in pngs)
st=ed.strips.new_image('STILT   /   La grève',str(pngs[0]),1,1)
for p in pngs[1:]:st.elements.append(p.name)
for channel,fx in enumerate(['Rivage','Servos','Appuis'],start=2):
    strip=ed.strips.new_sound(fx,str(here/(fx+'.wav')),channel,1)
    strip.volume=[1.45,1.65,1.][channel-2]
    print(fx,'piste',channel,'durée',strip.duration if hasattr(strip,'duration') else strip.frame_duration)
print('film',len(st.elements),st.elements[0].orig_width,st.elements[0].orig_height)
sc.frame_set(1)
target=(here/'controle.mp4') if quick else (here/'assemblage-4k.mp4')
rd.filepath=str(target)
bpy.ops.render.render(animation=True)
assert target.exists(),[p.name for p in target.parent.glob('*.mp4')]
with target.open('rb') as f:
    f.seek(max(0,target.stat().st_size-2000000))
    b=f.read()
assert b'avc1' in b and b'mp4a' in b
test=ed.strips.new_movie("Verification",str(target),6,1)
info=(test.frame_duration,test.elements[0].orig_width,test.elements[0].orig_height,round(test.fps,2))
print('ENCODED',str(target),target.stat().st_size,info,flush=True)
assert info==(count,3840,2160,30.0)
bpy.ops.wm.read_factory_settings(use_empty=True)
if not quick:os.replace(target,proj/'Stilt-Littoral-4K30.mp4')
