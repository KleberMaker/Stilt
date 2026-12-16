rng=random.Random(631);rr=rng.uniform
# Bruine cisaillée par le vent. Deux distances de netteté par objectif.
def rainmat(name,colour,alpha):
    ma,g=createMat(name,colour)
    trans=g.new('BsdfTransparent')
    light=g.new('Emission');g.set(light,0,(*colour,1))
    sh=g.new('MixShader')
    g.set(sh,0,alpha);g.set(sh,1,trans.outputs[0]);g.set(sh,2,light.outputs[0])
    fin=g.new('OutputMaterial');g.set(fin,0,sh.outputs[0])
    ma.cycles.emission_sampling='NONE'
    return ma
drops=[rainmat('Crachin   /   '+s,k,a) for s,k,a in [
    ('argent',(.91,1.08,1.24),.32),('sous le vent',(.52,.61,.71),.285),('embruns',(1.02,1.125,1.169),.41)]]
def interval(o,f1,f2):
    for f,b in [(f1-1,True),(f1,False),(f2,False),(f2+1,True)]:
        o.hide_render=b;insert(o,'hide_render',f)
curtain=col('Pluie fine',cRain)
for i,(first,last,name) in enumerate(shots):
    cam=views[i]
    lens=framepoint(i,.5,(first+last)/2)[2]
    for layer,(z,qty,vel) in enumerate([(5.9,122,37.13),(11.3,307,19.41)]):
        vs=[];fs=[];mi=[]
        ratio=36*z/lens/854
        travel=vel*(last-first+3)
        bias=[.246,-.175,-.3,.142,.318][i]
        for j in range(int(qty*1.52*(1+travel/480))):
            y=rr(-323,324+travel)
            x=rr(-547,547)-bias*y
            s=vel*rr(.178,.418);w=rr(.21,.585) if layer==0 else rr(.155,.47)
            a=bias+rr(-.064,.064);dz=rr(-.09,.09)*z
            k=len(vs)
            vs.extend([((x+xx)*ratio,(y+yy)*ratio,dz) for xx,yy in [(-a*s*.58,s*.58),(-w,0),(a*s*.48,-s*.48),(w,0)]])
            fs.append((k,k+1,k+2,k+3));mi.append(rng.choice([1,1,0,0,1,0,1,0,2]))
        o=mesh(name+'   /   pluie '+str(layer+1),vs,fs,drops,curtain,mi,False)
        o.parent=cam;o.display_type='WIRE';o.hide_select=True
        o.visible_diffuse=False;o.visible_shadow=False;o.visible_glossy=False;o.visible_transmission=False;o.visible_volume_scatter=False
        for f,d in [(first-1,0),(last+2,travel)]:
            o.location=V((bias*d*ratio,-d*ratio,-z));insert(o,'location',f)
        interval(o,first,last)
curtain.hide_viewport=True
# A chaque pose du pied, deux trains d'ondes et une couronne de gouttelettes.
shock=col('Appuis   /   onde et gerbe',cRain)
wave=plain('Eau de pluie   /   rides',(.098,.143,.165),.074,.678)
spray=plain('Eau de pluie   /   éclats',(.349,.418,.426),.127,.37)
# Surface des rides. Le profil passe sous le sable à chaque extrémité.
vs=[];fs=[];nseg=108
for a in range(nseg):
    t=tau*a/nseg
    h=rr(.74,1.15);dr=.013*sin(9*t)+.006*sin(13*t)+.011*sin(4*t)
    for r,ht in [(.74,-.06),(.765,.01),(.782,.028),(.805,.009),(.848,-.037),(.899,-.01),(.956,.039),(.978,.062),(1,.023),(1.046,-.024)]:
        vs.append(((r+dr)*cos(t),(r+dr)*sin(t),ht*h))
for a in range(nseg):
    for b in range(9):
        x1=a*10+b;x2=(a+1)%nseg*10+b
        fs.append((x1,x1+1,x2+1,x2))
wr=mesh('Ondes',vs,fs,[wave],shock)
bb=batch();par=[]
for a in range(347):
    t=rr(0,tau)
    r=rr(.46,.79);vel=rr(.183,1.564);h=rr(.036,.409)*(1-vel*.256)
    p=V((r*cos(t),r*sin(t),0));k=len(bb[0])
    radius=rr(.0014,.0102);sphere(bb,p,radius,0,5,rr(.94,2.09))
    par.append((k,len(bb[0]),p,vel,h))
sp=finish(bb,'Gerbe',[spray],shock)
sp.shape_key_add(name='Couronne')
sk=sp.shape_key_add(name='Dilatation')
for k,l,p,vel,h in par:
    for m in range(k,l):sk.data[m].co+=unit(p)*vel
sk2=sp.shape_key_add(name='Hauteur')
for k,l,p,vel,h in par:
    for m in range(k,l):sk2.data[m].co.z+=h
# Chaque impact porte son temps indépendant
for ix,(fr,code,pt) in enumerate(contacts):
    w=wr if ix==0 else obj('Ondes',wr.data,shock)
    sp1=sp if ix==0 else obj('Gerbe',sp.data.copy(),shock)
    w.name='Onde   /   '+code+'   /   '+str(fr);sp1.name='Gerbe   /   '+code+'   /   '+str(fr)
    for ob in (w,sp1):
        ob.location=V((pt.x,pt.y,0))
        ob.rotation_euler.z=rr(0,tau)
        ob.visible_shadow=False
    for f,v,z0,h0 in [(-2,.44,-.11,.2),(-1,.74,-.052,.81),(0,.91,.0,1),(3,1.31,-.004,1.01),(9,2.02,-.008,.72),(17,2.73,-.009,.42),(26,3.32,-.027,.25),(29,3.49,-.13,.14)]:
        w.location.z=z0*(.18 if fr==189 else .4);w.scale=(v,1.04*v,h0*(.184 if fr==189 else .414));insert(w,'location',fr+f);insert(w,'scale',fr+f)
    bks=sp1.data.shape_keys
    if ix!=0:bks.animation_data_clear()
    s1,s2=bks.key_blocks[1:3]
    for j in range(-2,17):
        u=clip((j+1)/15)
        s1.value=u;s2.value=4*u*(1-u)
        insert(s1,'value',fr+j);insert(s2,'value',fr+j)
        sp1.location.z=-.134 if j<0 or j>=14 else -.009-.089*u*u
        insert(sp1,'location',fr+j)
    interval(w,fr-2,fr+29);interval(sp1,fr-2,fr+16)
sc.frame_set(1)
print('Pluie prête',round(time.time()-start,1),flush=True)
