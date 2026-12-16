from pathlib import Path
import sys, os, time, subprocess, struct, datetime, msvcrt, traceback, shutil, html
here=Path(__file__).parent.resolve()
proj=here.parent
dest=proj/'Images'
dest.mkdir(exist_ok=True)
lock=(here/'production.lock').open('a+b')
lock.seek(0)
try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
except OSError:sys.exit(0)
blender=Path(os.environ.get('BLENDER_EXE') or shutil.which('blender') or r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
log=(here/'production.log').open('a',encoding='utf-8',errors='replace',buffering=1)
N=750
t0=time.monotonic()
def path(i):return dest/('Stilt-%04d.png'%i)
def valid(p):
    if not p.exists() or p.stat().st_size<12000:return False
    with p.open('rb') as f:
        h=f.read(24)
        f.seek(-8,2)
        return h[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',h[16:24])==(3840,2160) and f.read()==b'IEND\xaeB\x60\x82'
done={i for i in range(1,N+1) if valid(path(i))}
initial=len(done)
def update(status,pid=0):
    elapsed=time.monotonic()-t0
    now=datetime.datetime.now().strftime('%d/%m/%Y à %H:%M:%S')
    count=len(done)
    av=elapsed/(count-initial) if count>initial else 0
    mins=round((N-count)*av/60)
    eta=(f'{av:.1f} s par image &nbsp; / &nbsp; environ {mins//60} h {mins%60:02d} min avant encodage' if av and count<N else '')
    if count:
        frame=max(done)
        pic=f'<img width="100%" src="Images/Stilt-{frame:04d}.png" alt="Dernière image calculée">'
    else:pic=''
    title=html.escape(status)
    destfile=proj/'Suivi.html'
    content=f'''<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <meta http-equiv="refresh" content="15"><title>STILT · {count} / 750</title>
    <style>body{{margin:6vh auto;background:#0d1418;color:#edf2ef;font:16px/1.5 system-ui;width:min(92%,1080px)}}small{{color:#97b1c2;letter-spacing:1px}}h1{{font-weight:500;line-height:1.15;font-size:clamp(23px,3vw,40px)}}b{{font-weight:500;color:#f1c894}}progress{{display:block;width:100%;height:8px;accent-color:#e4b782}}img{{display:block;margin:25px 0}}a{{color:#f6cb90}}</style>
    <small>STILT &nbsp; / &nbsp; LA GRÈVE &nbsp; · &nbsp; UHD &nbsp; · &nbsp; 30 i/s &nbsp; · &nbsp; 25 s</small>
    <h1>{title} &nbsp; <b>{100*count/N:.1f} %</b></h1>
    <progress max="750" value="{count}"></progress><p>{count} images sur 750 &nbsp; &nbsp; {eta}</p>
    {pic}<small>Dernière mise à jour le {now} &nbsp; · &nbsp; Blender {pid if pid else ''}</small>
    <p>{'<a href="Stilt-Littoral-4K30.mp4">Voir le film</a>' if (proj/'Stilt-Littoral-4K30.mp4').is_file() else ''}</p></html>'''
    tmp=here/'progress.tmp'
    tmp.write_text(content,encoding='utf-8')
    try:os.replace(tmp,destfile)
    except PermissionError:pass
    print(now, status,count,'/750',pid,file=log,flush=True)
def run(script,args,label,frames=()):
    cmd=[str(blender),'--background','--factory-startup','--python-exit-code','1','-P',str(here/script),'--',*map(str,args)]
    p=subprocess.Popen(cmd,cwd=here,stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
    update(label,p.pid)
    pending=list(frames)
    lasttime=time.monotonic()
    while True:
        try:exitcode=p.wait(timeout=3)
        except subprocess.TimeoutExpired:exitcode=None
        changed=False
        while pending and valid(path(pending[0])):
            done.add(pending.pop(0))
            changed=True
        if changed or time.monotonic()-lasttime>60:
            update(label,p.pid)
            lasttime=time.monotonic()
        if exitcode!=None:return exitcode
try:
    if (proj/'Stilt-Littoral-4K30.mp4').is_file() and len(done)==750:
        update('Film terminé')
        sys.exit(0)
    print('Démarrage du rendu',os.getpid(), 'sur',blender, file=log, flush=True)
    for idx,(start,end,title) in enumerate([(1,165,'Contre-jour'),(166,315,'À ras du sable'),(316,465,'Travelling'),(466,600,'Panoramique'),(601,750,'Les épaves')],1):
        for low in range(start,end+1,45):
            high=min(end,low+44)
            for attempt in range(3):
                todo=[i for i in range(low,high+1) if i not in done]
                if not todo:break
                if shutil.disk_usage(proj).free<2200*1024**2:raise RuntimeError('Espace disque insuffisant')
                ret=run('images.py',[todo[0],high,attempt],f'Plan {idx} sur 5  ·  {title}',todo)
                if ret==0 and (here/'passage-blender.flag').exists():
                    (here/'passage-blender.flag').unlink()
                    update('Passage à Blender')
                    sys.exit(0)
                if ret==0 and set(todo)<=done:break
                time.sleep(4)
            if any(i not in done for i in range(low,high+1)):raise RuntimeError('Échec du calcul. Consulter Atelier/production.log')
    assert all(valid(path(i)) for i in range(1,751))
    for attempt in range(2):
        ret=run('encodage.py',[],'Encodage vidéo et mixage')
        if ret==0 and (proj/'Stilt-Littoral-4K30.mp4').is_file():break
    else:raise RuntimeError('Échec du montage. Consulter Atelier/production.log')
    update('Film terminé')
except Exception as e:
    traceback.print_exc(file=log)
    update('Interrompu · '+str(e))
    raise
finally:
    log.close()
    lock.close()
