from pathlib import Path
import bpy,time,numpy as np,sys,json
here=Path(__file__).parent.resolve()
proj=here.parent
W=854;H=480
readbuf=np.empty((H,W,4),dtype='float32')
def read(p):
    im=bpy.data.images.load(str(p),check_existing=False)
    assert tuple(im.size)==(W,H),(p,im.size)
    im.pixels.foreach_get(readbuf.ravel())
    bpy.data.images.remove(im)
    # échantillonnage et luminance linéaire
    return (readbuf[::3,::3,:3]*np.array([.2126,.7152,.0722],dtype='f')).sum(axis=2)
def monitor():
    t0=time.time();prev=None;values=[];limit=0
    for i in range(1,601):
        p=here/'frames'/('f%04d.png'%i)
        if i>=233 and not p.exists():p=here/'corrections'/p.name
        waited=0
        while not p.is_file() or p.stat().st_size<12000 or p.read_bytes()[-8:-4]!=b'IEND':
            time.sleep(2);waited+=2
            if waited>150:print('En attente',i);return
        luma=read(p)
        mean=luma.mean()
        delta=0. if prev is None else float(np.mean(np.abs(luma-prev)))
        if np.any(~np.isfinite(luma)) or mean<.03 or mean>.9 or (delta<.0002 and i>1):
            print('À revoir',i,mean,delta,flush=True)
        black=np.mean(luma[:80,:]<.015)
        if i>132 and black>.035:print('Zones noires',i,round(float(black),4),flush=True)
        values.append([i,round(float(mean),6),round(delta,6),round(float(black),6)])
        if i in (132,252,372,480,600) or i%16==0:
            with open(here/'controle-images.json','w') as f:json.dump(values,f)
            print('Contrôles',i,'luminance',np.round(mean,4),'variation',round(delta,4),flush=True)
        prev=luma
    print('Contrastes',min(v[1] for v in values),max(v[1] for v in values))
    print('Raccords',sorted(values,key=lambda v:v[2],reverse=True)[:9])
    print('Immobilité',sorted(values[1:],key=lambda v:v[2])[:5])
    print('Fin des contrôles',time.time()-t0)
def check():
    f=here/'controle.mp4' if 'essai' in sys.argv else proj/'Stilt-Littoral-V2-480p24.mp4'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.resolution_x=W;s.render.resolution_y=H;s.render.resolution_percentage=100
    s.render.fps=24;s.render.fps_base=1.
    s.render.use_sequencer=True;s.render.use_compositing=False;s.view_settings.view_transform='Standard'
    s.view_settings.look='None';s.sequencer_colorspace_settings.name='sRGB'
    ed=s.sequence_editor_create()
    v=ed.strips.new_movie('Vérification',str(f),1,1)
    snd=ed.strips.new_sound('Son',str(f),2,1)
    size=(v.elements[0].orig_width,v.elements[0].orig_height)
    print('Décodage',f.name,'dimensions',size,'cadence',v.fps,'vidéo',v.frame_duration,'audio',snd.frame_duration,'audio fréquence',getattr(snd.sound,'samplerate','-'))
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    cnt=48 if 'essai' in sys.argv else 600
    assert (W,H)==size and abs(v.fps-24)<.001 and v.frame_duration==cnt and abs(snd.frame_duration-cnt)<=1
    assert b'avc1' in f.read_bytes() and b'mp4a' in f.read_bytes()
    s.frame_end=cnt
    for i in ([1,20,48] if cnt==48 else [1,64,132,133,170,193,252,253,311,372,373,443,480,481,544,600]):
        s.frame_set(i)
        p=here/('lecture_%03d.png'%i)
        s.render.filepath=str(p)
        bpy.ops.render.render(write_still=True)
        out=read(p);src=read(here/'frames'/('f%04d.png'%i))
        print('Concordance',i,round(float(out.mean()),4),round(float(src.mean()),4),round(float(np.abs(out-src).mean()),4),flush=True)
if 'decode' in sys.argv:check()
else:monitor()
