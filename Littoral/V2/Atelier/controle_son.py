from pathlib import Path
import numpy as np, wave, aud, sys
here=Path(__file__).parent.resolve()
proj=here.parent
quick='essai' in sys.argv
path=here/'controle.mp4' if quick else proj/'Stilt-Littoral-V2-480p24.mp4'
sound=aud.Sound.file(str(path))
print('Spécifications',sound.specs)
a=sound.data()
print('Longueur de piste',a.shape)
if a.shape[0]<10:a=a.T
n=min(a.shape[0],48000*(2 if quick else 25))
a=a[:n,:]
ref=np.zeros((n,2))
for fx,g in zip(['Rivage','Servos','Appuis'],[1 if quick else 1.45,1 if quick else 1.65,1]):
    with wave.open(str(here/(fx+'.wav')),'rb') as w:ref+=np.frombuffer(w.readframes(n),dtype='<i2').reshape(n,2)*g/32768.
print('Niveaux (crête et RMS)',np.abs(a).max(),np.sqrt(np.mean(a*a)))
def corr(a,b):return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()))
print('Corrélation',corr(a,ref))
lag=np.fft.irfft(np.conjugate(np.fft.rfft(ref[:,0]))*np.fft.rfft(a[:,0]))
j=int(np.argmax(lag))
if j>n//2:j-=n
print('Décalage audio',j,'échantillons',round(1000*j/48000,3),'ms')
print('Concordance décalée',corr(np.roll(a,-j,axis=0),ref))
