from pathlib import Path
import datetime, msvcrt, sys, time, subprocess, os
here = Path(__file__).resolve().parent
def note(message):
    with (here/'relais.log').open('a', encoding='utf-8') as f:
        print(datetime.datetime.now().isoformat(timespec='seconds'), message, file=f, flush=True)
note(f'Relais actif, PID {os.getpid()}')
deadline = time.monotonic() + 10 * 3600
while time.monotonic() < deadline:
    if (here.parent/'Stilt-Littoral-4K30.mp4').is_file():
        note('Film disponible.')
        sys.exit(0)
    with (here/'production.lock').open('a+b') as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            pass
        else:
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
            break
    time.sleep(10)
else:
    note('Délai de relais atteint.')
    sys.exit(1)
note('Reprise des images manquantes.')
rc = subprocess.call([sys.executable, str(here/'production.py')], cwd=here)
note(f'Fin du calcul, code {rc}.')
sys.exit(rc)
