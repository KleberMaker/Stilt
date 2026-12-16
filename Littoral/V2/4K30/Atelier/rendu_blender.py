"""Reprise Stilt depuis le projet déjà ouvert dans l'application Blender.
S'exécute dans l'éditeur de texte de Blender ou via l'API Blender.
Les 750 PNG sont produits par Rendre l'animation. L'assemblage utilise le séquenceur Blender.
"""
import bpy, sys, os, struct, time, html, datetime, traceback, msvcrt
from pathlib import Path
KEY='STILT_UHD_30'
proj=Path(bpy.data.filepath).parent
here=proj/'Atelier'
dest=proj/'Images'
out=proj/'Stilt-Littoral-4K30.mp4'
tmp=here/'montage-blender.mp4'
pid=os.getpid()
master=bpy.context.scene
def png(i):return dest/f'Stilt-{i:04d}.png'
def ok(p):
    try:
        if p.stat().st_size<12000:return False
        with p.open('rb') as f:
            h=f.read(24);f.seek(-8,2)
            return h[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',h[16:24])==(3840,2160) and f.read()==b'IEND\xaeB\x60\x82'
    except OSError:return False
def log(msg):
    with (here/'production.log').open('a',encoding='utf-8') as fp:
        print(datetime.datetime.now().strftime('%d/%m/%Y %H:%M:%S'),f'Blender UI {pid}',msg,file=fp)
def page(msg,force=False):
    st=state
    n=len(done)
    now=time.monotonic()
    if not force and st['count']==n and now-st['last']<30:return
    st['count']=n;st['last']=now
    elapsed=now-st['t0']
    completed=n-st['base']
    left=round((750-n)*elapsed/max(completed,1)/60)
    eta=f'{elapsed/completed:.1f} s par image &nbsp; · &nbsp; encore {left//60} h {left%60:02d} min avant montage' if completed>0 and n<750 and st['phase']=='rendu' else ''
    latest=max(done) if done else 0
    stamp=datetime.datetime.now().strftime('%d/%m/%Y à %H:%M:%S')
    photo=f'<img width="100%" src="Images/Stilt-{latest:04d}.png" alt="Dernière image enregistrée">' if latest else ''
    movie='<p><a href="Stilt-Littoral-4K30.mp4">Ouvrir le film</a></p>' if out.is_file() else ''
    watch='<meta http-equiv="refresh" content="15">' if st['active'] else ''
    txt=f'''<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    {watch}<title>STILT · {n} / 750</title>
    <style>body{{margin:5vh auto;background:#0d1418;color:#edf2ef;font:16px/1.5 system-ui;width:min(92%,1080px)}}small{{color:#97b1c2;letter-spacing:1px}}h1{{font-weight:500;line-height:1.15;font-size:clamp(23px,3vw,40px)}}b{{font-weight:500;color:#f1c894}}progress{{display:block;width:100%;height:8px;accent-color:#e4b782}}img{{display:block;margin:25px 0}}a{{color:#f6cb90}}</style>
    <small>STILT &nbsp; / &nbsp; LA GRÈVE &nbsp; · &nbsp; UHD &nbsp; · &nbsp; 30 i/s &nbsp; · &nbsp; 25 s</small>
    <h1>{html.escape(msg)} &nbsp; <b>{100*n/750:.1f} %</b></h1>
    <progress max="750" value="{n}"></progress><p>{n} images sur 750 &nbsp; &nbsp; {eta}</p>
    {photo}<small>Dernière mise à jour le {stamp} &nbsp; · &nbsp; Blender 5.3 &nbsp; · &nbsp; PID {pid}</small>{movie}</html>'''
    partial=here/'blender-progress.tmp'
    try:
        partial.write_text(txt,encoding='utf-8');os.replace(partial,proj/'Suivi.html')
    except OSError as err: log('Suivi '+str(err))
    log(f'{n}/750 · {msg}')
def build_edit(count=750,source=None):
    edit=bpy.data.scenes.new('STILT   /   Montage 4K 30')
    rd=edit.render
    rd.resolution_percentage=100;rd.resolution_x=3840;rd.resolution_y=2160
    rd.pixel_aspect_x=1;rd.pixel_aspect_y=1
    rd.fps=30;rd.fps_base=1;rd.use_sequencer=True;rd.use_compositing=False;rd.use_stamp=False
    edit.frame_start=1;edit.frame_end=count
    edit.view_settings.view_transform='Standard'
    edit.view_settings.look='None';edit.view_settings.exposure=0;edit.view_settings.gamma=1
    edit.sequencer_colorspace_settings.name='sRGB'
    rd.dither_intensity=0;rd.image_settings.media_type='VIDEO';rd.image_settings.file_format='FFMPEG'
    rd.ffmpeg.format='MPEG4';rd.ffmpeg.codec='H264';rd.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
    rd.ffmpeg.ffmpeg_preset='GOOD';rd.ffmpeg.gopsize=30;rd.ffmpeg.audio_codec='AAC'
    rd.ffmpeg.audio_bitrate=192;rd.ffmpeg.audio_mixrate=48000;rd.ffmpeg.audio_channels='STEREO'
    rd.ffmpeg.audio_volume=1.;rd.filepath=str(tmp);rd.use_file_extension=True
    ed=edit.sequence_editor_create()
    v=ed.strips.new_image('STILT   /   La grève',str(png(1)),1,1)
    for i in range(2,count+1):v.elements.append(png(i).name)
    for ch,name in enumerate(('Rivage','Servos','Appuis'),start=2):
        a=ed.strips.new_sound(name,str(here/(name+'.wav')),ch,1)
        a.volume=(1.45,1.65,1.)[ch-2]
    assert len(v.elements)==count
    edit.frame_set(1)
    return edit
def verify_movie(count=750):
    with tmp.open('rb') as f:
        h=f.read(96)
        f.seek(max(0,tmp.stat().st_size-2000000));b=f.read()
    assert b'ftyp' in h and b'avc1' in b and b'mp4a' in b, 'Vérifier flux H264 et AAC'
    check=bpy.data.scenes.new('STILT   /   Contrôle cinéma')
    try:
        check.render.fps=30;check.render.fps_base=1
        ed=check.sequence_editor_create()
        v=ed.strips.new_movie("Contrôle 4K",str(tmp),1,1)
        meta=(v.frame_duration,v.elements[0].orig_width,v.elements[0].orig_height,round(v.fps,2))
        if meta!=(count,3840,2160,30.0):raise RuntimeError('Format vidéo inattendu '+str(meta))
    finally:bpy.data.scenes.remove(check)
    return meta
def finished(scene,*a):
    if scene==state.get('scene'):state['event']='fini'
def cancelled(scene,*a):
    if scene==state.get('scene'):state['event']='annule'
def update_images(full=False):
    # Le dernier bloc IEND n'est présent qu'après l'écriture complète.
    for i in range(1,751):
        if i not in done and ok(png(i)):done.add(i)
        elif i not in done and not full:break
def release(msg):
    state['active']=False
    if state.get('lock'):
        state['lock'].close();state['lock']=None
    for hooks,fn in [(bpy.app.handlers.render_complete,finished),(bpy.app.handlers.render_cancel,cancelled)]:
        if fn in hooks:hooks.remove(fn)
    if 'init' in state:
        master.frame_start,master.render.use_sequencer=state['init']
    page(msg,True)
def invoke(sc):
    win=state['window']
    win.scene=sc
    state['scene']=sc
    state['event']=''
    state['start_job']=time.monotonic()
    with bpy.context.temp_override(window=win,screen=win.screen):
        res=bpy.ops.render.render('INVOKE_DEFAULT',animation=True,scene=sc.name)
    log('Rendre animation '+sc.name+' '+str(res))
    if 'RUNNING_MODAL' not in res and 'FINISHED' not in res:raise RuntimeError(str(res))
def phase_name():
    i=next((k for k in range(1,751) if k not in done),750)
    return next(label for last,label in [(165,'1 / 5   ·   Contre-jour'),(315,'2 / 5   ·   À ras du sable'),(465,'3 / 5   ·   Travelling'),(600,'4 / 5   ·   Panoramique'),(750,'5 / 5   ·   Les épaves')] if i<=last)
def begin_edit():
    if not all(ok(png(i)) for i in range(1,751)):raise RuntimeError('Séquence incomplète')
    if out.exists():
        release('Film déjà présent')
        return
    state['phase']='montage'
    page('Encodage vidéo et mixage',True)
    edit=build_edit()
    state['edit']=edit
    invoke(edit)
def loop():
    if not state.get('active'):return None
    if state['phase']=='attente':
        lk=(here/'production.lock').open('a+b');lk.seek(0)
        try:msvcrt.locking(lk.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            lk.close()
            if time.monotonic()-state['t0']>240:raise RuntimeError('Autre rendu actif')
            return 1.
        state['lock']=lk
        update_images(True)
        state['base']=len(done);state['t0']=time.monotonic()
        if len(done)==750:
            begin_edit()
            return 1.
        start=min(i for i in range(1,751) if i not in done)
        for i in range(start,751):
            p=png(i)
            if p.exists() and i not in done:
                p.rename(here/(p.stem+'-incomplet-'+str(time.time_ns())+'.png'))
        state['init']=(master.frame_start,master.render.use_sequencer)
        master.frame_start=start;master.frame_set(start)
        rd=master.render
        rd.use_sequencer=False;rd.use_overwrite=False;rd.use_placeholder=False;rd.use_persistent_data=False
        state['phase']='rendu'
        log('Début image '+str(start)+' · '+str(rd.frame_path(frame=start)))
        page(phase_name(),True)
        invoke(master)
        return 2.
    if state['phase']=='rendu':
        update_images()
        page(phase_name())
    else:page('Encodage vidéo et mixage')
    if bpy.app.is_job_running('RENDER'):return 2.
    if state.get('event')=='annule':
        release('Arrêt demandé dans Blender')
        return None
    if state.get('event')!='fini' and time.monotonic()-state['start_job']<15:return 1.
    if state['phase']=='rendu':
        update_images(True)
        if len(done)<750:raise RuntimeError('Calcul interrompu après '+str(len(done))+' images')
        begin_edit()
        return 1.
    meta=verify_movie()
    if not out.exists():tmp.rename(out)
    state['window'].scene=master
    log('MP4 vérifié '+str(meta))
    release('Film terminé')
    return None
def tick():
    try:return loop()
    except Exception as e:
        log(traceback.format_exc())
        release('Interruption · '+str(e))
        return None
def launch():
    assert not bpy.app.background and bpy.context.window, 'Blender interactif requis'
    assert not bpy.app.is_job_running('RENDER') and not bpy.app.driver_namespace.get(KEY,{}).get('active'), 'Rendu déjà en cours'
    assert Path(bpy.data.filepath).name=='Stilt-Littoral-4K30.blend' and master.render.engine=='CYCLES'
    assert (master.render.resolution_x,master.render.resolution_y,master.render.resolution_percentage,master.render.fps,master.frame_end)==(3840,2160,100,30,750)
    assert Path(master.render.frame_path(frame=49))==png(49)
    assert all((here/(a+'.wav')).is_file() for a in ('Rivage','Servos','Appuis'))
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.get_devices()
    assert pref.compute_device_type=='OPTIX' and any(d.use and d.type=='OPTIX' for d in pref.devices)
    master.cycles.device='GPU'
    state.update(active=True,phase='attente',pid=pid,window=bpy.context.window,t0=time.monotonic(),last=0,count=0,base=0)
    bpy.app.driver_namespace[KEY]=state
    bpy.app.handlers.render_complete.append(finished)
    bpy.app.handlers.render_cancel.append(cancelled)
    bpy.app.timers.register(tick,first_interval=1.)
    log('Application prête, attente du verrou de production.')
    lockfile=(here/'production.lock').open('a+b');lockfile.seek(0)
    try:msvcrt.locking(lockfile.fileno(),msvcrt.LK_NBLCK,1)
    except OSError:
        if 'passer_le_relais' in globals() and passer_le_relais:(here/'passage-blender.flag').touch()
    finally:lockfile.close()
state={};done=set()
if __name__=='__main__':launch()
