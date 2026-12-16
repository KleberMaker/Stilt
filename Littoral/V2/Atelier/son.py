from pathlib import Path
import numpy as np, wave,math,time
here=Path(__file__).parent.resolve()
rng=np.random.default_rng(1285);r=rng.uniform
rate=48000;dur=25;L=rate*dur;t=np.arange(L)/rate
pi=np.pi;twopi=2*pi
data=dict(np.load(here/'mouvement.npz'))
def stereo():return np.zeros((2,L))
def rolloff(x,a,b):return np.clip((x-a)/(b-a),0,1)
def smooth(x,a,b):
    v=rolloff(x,a,b);return v*v*(3-2*v)
def noise(n,lo,hi,power=0):
    m=int(2**np.ceil(np.log2(n)))
    freq=np.fft.rfftfreq(m,1/rate);freq[0]=.05
    h=(1/(1+(lo/freq)**6)/(1+(freq/hi)**6))**.5*(freq/hi)**power;h[0]=0
    v=np.fft.irfft(h*(rng.normal(size=len(freq))+1j*rng.normal(size=len(freq))))[:n]
    return v/(np.sqrt(np.mean(v**2))+1e-12)
def change(t,step,a,b):
    v=np.arange(0,np.max(t)+step*2,step);return np.interp(t,v,r(a,b,len(v)))
def track(v):return np.interp(t*24,np.arange(len(v)),v)
def pan(signal,x):
    return np.array([signal*np.sqrt(1-x),signal*np.sqrt(1+x)])
def add(out,start,src,x=0):
    i=round(start*rate);a=max(i,0);b=min(L,i+len(src))
    if b<=a:return
    out[:,a:b]+=pan(src[a-i:b-i],x)
def sec(d):return np.arange(int(rate*d))/rate
def amp(x,attack,dec):return (1-np.exp(-x/attack))*np.exp(-x/dec)
def meter(m):
    return (round(20*np.log10(np.max(np.abs(m))+1.e-15),2),round(10*np.log10(np.mean(m*m)+1.e-15),2))
def delay_fx(inp,settings):
    y=inp.copy()
    for seconds,w in settings:
        d=round(seconds*rate)
        y[0,d:]+=inp[1,:-d]*w
        y[1,d+86:]+=inp[0,:-d-86]*(w*.95)
    return y
# Vent de mer, pluie fine, ressac qui suit l'emplacement de la mer dans le champ.
shore=stereo()
gust=.81+.12*np.sin(1.41*t+1.6)+.19*np.sin(.95*t+.3)+change(t,.44,-.13,.14)
shore+=pan(noise(L,34,132,-.46)*.017*gust,.04*np.sin(t*.84))
for ch in range(2):
    shore[ch]+=noise(L,65,338,-.47)*.006*gust
    shore[ch]+=noise(L,220,1700,-.496)*.0043*gust
    shore[ch]+=noise(L,1630,13000,-.5)*.0039*(.73+.24*gust+change(t,.376,-.07,.06))
    shore[ch]+=noise(L,124,186,.14)*.0023*gust**1.5
waterpan=track(data['sea'][:,0])*.49
sea_gain=track((35/np.maximum(data['sea'][:,1],23))**.36)*(1.0+.87*(1-smooth(t,5.25,5.69)))
shore+=pan(noise(L,115,1404,-.79)*.006*sea_gain,waterpan*.87)
for a in [-2.4,.51,3.54,6.65,8.31,11.4,14.9,17.5,20.1,22.9,25.15]:
    x=t-a;life=np.maximum(x,0.)
    env=smooth(x,-.62,.39)*np.exp(-life/r(1.0,1.87))
    f=.74+.25*np.sin(t*4.25+.3)+change(t,.064,-.15,.22)
    shore+=pan(noise(L,39,322,-.45)*r(.015,.021)*env*sea_gain,waterpan)
    for ch in range(2):
        shore[ch]+=noise(L,634,6170,-.54)*.011*f*env*sea_gain*(1+(ch*2-1)*waterpan)
# Les gouttes qui frappent le métal ou le sable ne sont pas bouclées.
for i in range(2690):
    st=r(0,25);f=r(850,4600);sig=sec(r(.005,.047))
    mag=r(.001,.013)*(.63 if st<5.5 or st>10.5 else .91)
    drops=np.sin(twopi*(sig*f+.125*f*sig*sig/.048)+r(0,6.2))*.61+rng.normal(size=len(sig))*.514
    add(shore,st,drops*amp(sig,.0004,r(.001,.008))*mag,r(-.98,.98))
print('Littoral',meter(shore),flush=True)
# Mécanique pilotée par les longueurs des dix vérins et la vitesse angulaire de la tête.
hyd=stereo()
for k,raw in data.items():
    if k.split()[0] not in ('Genou','Jarret','Coude','head'): continue
    x=track(raw[:,0])*.78
    gain=track(np.clip((45/np.maximum(raw[:,1],11))**.72,.56,1.93))
    ishead=k=='head';upper=k.startswith('Coude');knee=k.startswith('Genou')
    if ishead:
        speed=raw[:,2]/.028
        fbase=286
        power=.012
        gain*=track(1.49-.85*smooth(raw[:,1],25,55))
    else:
        speed=np.abs(np.gradient(raw[:,2]))*24/(.051 if upper else 1.55 if knee else 3.36)
        fbase=r(136,214) if knee else r(220,277) if not upper else r(87,106)
        power=.0059 if knee else .0047 if upper else .0086
    pre=np.convolve(speed,[.103,.215,.364,.215,.103],mode='same')
    speed=track(np.clip(pre,0,1.21))
    ex=speed**1.58
    gain=gain*power*ex*(.66+.34*smooth(t,5.31,5.62))
    mod=1+change(t,.062,-.023,.022)+.003*np.sin(t*73)
    phase=twopi*np.cumsum(fbase*(.711+speed*.853)*mod)/rate+r(0,twopi)
    v=(np.sin(phase)+.35*np.sin(2.011*phase+.69*np.sin(t*16.282))+.24*np.sin(phase*3.79)+.18*np.sin(phase*7.177+.58*np.sin(t*65)))
    hiss=noise(L,595 if knee else 793,4120,-.41)
    whir=noise(L,fbase*.58,fbase*2.7,-.39)
    trem=1+.101*np.sin(phase*.1)+change(t,.032,-.21,.19)
    hyd+=pan(gain*trem*(v*.66+.81*whir+(.79 if not ishead else .54)*hiss),x)
# Pont tournant et ronflement des réducteurs.
motor=track((51/np.maximum(data['thorax'][:,1],21))**.49)
ph=twopi*np.cumsum(49.8+.47*np.sin(t*3.79)+.12*np.sin(t*11.52)+change(t,.14,-.28,.32))/rate
hyd+=pan((.005*np.sin(ph)+.004*np.sin(ph*2.021)+.0019*np.sin(ph*3.1)+.0045*noise(L,74,164))*motor,.04*np.sin(t*2.46))
print('Mécanique',meter(hyd),flush=True)
# Appuis. La trace d'animation fournit l'instant du contact, la distance et la direction.
feet=stereo()
for k in ['AR.G','AV.G','AR.D','AV.D']:
    src=data[k]
    strikes=np.flatnonzero((src[1:,2]<.0004)&(src[:-1,2]>.0004))+1
    print(k,'poses',strikes+1)
    for i in strikes:
        pos,d,v=src[i]
        st=i/24
        gain=np.clip((53/max(9,d))**.51,.71,1.58)*r(.92,1.09)
        high=np.clip(53/max(9,d),.6,1.61)
        pos*=.772
        if i<=131:
            gain*=.71;high*=.48
        if 132<=i<252:
            if i==188:gain=1.69;high=1.67
            else:gain*=.46;high*=.61
        if 372<=i<480:gain*=.684;high*=.73
        sz=(1 if k.startswith('AV') else .927)*r(.952,1.041)
        z=sec(1.7)
        # Attaque grave et vibration qui descend en fréquence
        impact=np.sin(twopi*sz*(z*42.1+1.24*(1-np.exp(-34*z))+.74*(1-np.exp(-7*z))))
        body=impact*amp(z,.004,.191)*.193
        body+=.112*noise(len(z),36,103,-.58)*amp(z,.01,.231)
        body+=.079*noise(len(z),85,325,-.382)*amp(z,.0011,.081)
        body+=.051*noise(len(z),340,2230,-.418)*amp(z,.0008,.042)
        body+=.065*np.sin(twopi*sz*(z*91.3+.217*(1-np.exp(-55*z))))*amp(z,.003,.126)
        add(feet,st-.0032,body*gain,pos*.73)
        # Réverbération irrégulière des grandes pièces en acier
        for f0,v0,t0 in [(113,.053,.31),(179,.039,.18),(314,.026,.26),(516,.017,.24),(797,.008,.176),(1485,.006,.071),(2845,.004,.091)]:
            f=f0*sz*r(.982,1.021)
            h=np.sin(twopi*f*(z+.00058*np.exp(-30*z))+r(0,twopi))
            h+=.52*np.sin(twopi*(f+r(-5,5))*z+.23)
            add(feet,st+r(.002,.035),gain*v0*amp(z,.0015,t0*r(.78,1.2))*h,pos)
        # Clamp de fin de course et rattrapage du jeu
        for delay,p in [(-.113,.49),(.041,.81),(.088,.46),(.134,.31)]:
            a=sec(.355)
            click=noise(len(a),384,4530,-.38)*amp(a,.00035,.0097)*.077
            click+=np.sin(a*twopi*r(748,1097))*amp(a,.00017,.033)*.031
            click+=noise(len(a),184,417)*amp(a,.0009,.025)*.053
            add(feet,st+delay+r(-.011,.011),click*gain*p,pos)
        # Retour du vérin avant le contact
        a=sec(.72)
        pressure=noise(len(a),380,2120,-.321)*np.sin(pi*a/.72)**1.39
        pressure*=1+.113*np.sin(a*112)+change(a,.026,-.29,.17)
        add(hyd,st-r(.83,.94),.0102*pressure*gain,pos)
        # Gerbe, liseré d'écume et retombée des particules.
        a=sec(.69)
        water=noise(len(a),529,7745,-.35)*amp(a,.071,.142)*.040*high
        water+=noise(len(a),155,441)*amp(a,.017,.149)*.028
        water*=1+.315*np.sin(a*86.4)+change(a,.026,-.31,.27)
        add(feet,st+.006,water*gain,pos)
        for dr in range(32):
            a=sec(.056);fr=r(489,1954)
            cur=(.69*np.sin(twopi*fr*(a+2.39*a*a))+rng.normal(size=len(a))*.314)*amp(a,.0007,r(.001,.013))
            add(feet,st+r(.056,.474),high*gain*cur*r(.0027,.012),pos+r(-.14,.14))
# La caméra fixe est placée à 2,6 m du contact. Succion lors de la levée du patin.
for dly,level in [(0.007,.042),(.029,.026),(.082,.018)]:
    z=sec(.63)
    v=noise(len(z),341,4134,-.54)*amp(z,.008,.113)+.72*noise(len(z),119,310,-.18)*amp(z,.006,.097)
    add(feet,188/24+dly,v*level,r(-.36,.41))
z=sec(.56)
drain=(noise(len(z),384,4688,-.4)*.041+noise(len(z),151,381)*.037)*amp(z,.066,.127)
add(feet,242/24-.042,drain,.03)
for i in range(125):
    z=sec(.064)
    tone=r(375,2042)
    pop=np.sin(twopi*z*tone*(1+4.12*z))*amp(z,.001,.0082)*r(.003,.011)
    add(feet,242/24+r(.003,.363),pop,r(-.52,.46))
feet=delay_fx(feet,[(.087,.127),(.143,.118),(.273,.063),(.349,.059),(.448,.051),(.596,.027)])
hyd=delay_fx(hyd,[(.071,.102),(.112,.101),(.209,.077)])
print('Appuis',meter(feet),flush=True)
gate=smooth(t,0,.187)*(1-smooth(t,24.53,25))
tracks={'Rivage':shore*.884,'Servos':hyd*1.03,'Appuis':feet}
mix=tracks['Rivage']*1.45+tracks['Servos']*1.65+tracks['Appuis']
# Réserve de crête pour la conversion AAC. Même gain appliqué à chaque piste.
peak=np.max(np.abs(mix))
norm=min(.86/peak,.092/np.sqrt(np.mean(mix**2)))
for k,v in tracks.items():
    pcm=norm*v*gate
    print(k,'niveau après mix',meter(pcm))
    with wave.open(str(here/(k+'.wav')),'wb') as out:
        out.setnchannels(2);out.setsampwidth(2);out.setframerate(rate)
        out.writeframes(np.rint(pcm.T*32767).astype('<i2').tobytes())
print('Master',meter(mix*norm*gate),'gain',norm,flush=True)

