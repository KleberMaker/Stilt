from pathlib import Path
import bpy,sys,os
here=Path(__file__).parent.resolve()
proj=here.parent
quick='essai' in sys.argv
count=48 if quick else 600
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='La grève   /   assemblage 480p'
rd=sc.render;rd.resolution_percentage=100
rd.resolution_x=854;rd.resolution_y=480;rd.pixel_aspect_x=1;rd.pixel_aspect_y=1
rd.fps=24;rd.fps_base=1;rd.use_sequencer=True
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
rd.ffmpeg.gopsize=24
rd.ffmpeg.audio_codec='AAC'
rd.ffmpeg.audio_bitrate=192
rd.ffmpeg.audio_mixrate=48000
rd.ffmpeg.audio_channels='STEREO'
rd.ffmpeg.audio_volume=1.
ed=sc.sequence_editor_create()
pngs=[here/'frames'/('f%04d.png'%i) for i in range(1,count+1)]
assert all(p.is_file() and p.stat().st_size>10000 for p in pngs)
st=ed.strips.new_image('STILT   /   La grève',str(pngs[0]),1,1)
for p in pngs[1:]:st.elements.append(p.name)
for channel,fx in enumerate(['Rivage','Servos','Appuis'],start=2):
    strip=ed.strips.new_sound(fx,str(here/(fx+'.wav')),channel,1)
    strip.volume=[1.45,1.65,1.][channel-2]
    print(fx,'piste',channel,'durée',strip.duration if hasattr(strip,'duration') else strip.frame_duration)
print('film',len(st.elements),st.elements[0].orig_width,st.elements[0].orig_height)
sc.frame_set(1)
target=(here/'controle.mp4') if quick else (proj/'Stilt-Littoral-V2-480p24.mp4')
rd.filepath=str(target)
bpy.ops.render.render(animation=True)
assert target.exists(),[p.name for p in target.parent.glob('*.mp4')]
b=target.read_bytes()
print('ENCODED',str(target),len(b),b'avc1' in b,b'mp4a' in b)
