# Marche à quatre temps. Chaque pied décrit sa trajectoire dans le monde, puis résolution analytique des trois segments.
pose=rig.pose.bones
R={b.name:b.matrix_local.to_quaternion() for b in rig.data.bones}
P={b.name:b.head_local.copy() for b in rig.data.bones}
dire={b.name:unit(b.tail_local-b.head_local) for b in rig.data.bones}
lensB={b.name:b.length for b in rig.data.bones}
for pb in pose:pb.rotation_mode='QUATERNION'
def quat(axis,angle):return Q(axis,angle)
prev={}
def rot(n,q,f):
    rr=R[n];v=rr.inverted()@q@rr
    if n in prev and prev[n].dot(v)<0:v.negate()
    prev[n]=v.copy()
    b=pose[n];b.rotation_quaternion=v;insert(b,'rotation_quaternion',f)
def loc(n,v,f):
    b=pose[n];b.location=R[n].inverted()@v;insert(b,'location',f)
def spaceRotation(n,parent,actual,f):
    rot(n,parent.inverted()@actual,f)
# L'axe -Y est longitudinal. Les pressions au sol se succèdent toutes les 20 images.
cycle=80.0
swing=26.0
speed=3.12
step=speed*cycle/FPS
def baseY(f):return -(f-(N+1)*.5)*speed/FPS
def rootAt(f):return V((0,baseY(f),0))
# phase de décollage, voie transversale et déport longitudinal du pied
track={'AV.G':(3,10.64,-3.77),'AR.D':(23,-7.42,6.52),'AV.D':(43,-10.65,-5.51),'AR.G':(63,7.36,8.16)}
def trace(code,f):
    off,x,y=track[code];k=floor((f-off)/cycle);t=(f-off)-k*cycle
    ff=off+k*cycle
    u=clip(t/swing);s=u*u*u*(10-15*u+6*u*u)
    y0=baseY(ff-(cycle-swing)*.5)+y
    w=sin(u*pi)**2
    z=2.36*w*(1+.19*sin(2*pi*u))
    # patin légèrement incliné à la levée, horizontal au contact
    tilt=.339*sin(2*pi*u)*sin(pi*u)
    xx=x+math.copysign(.34*w,x)+.24*mix(sin(k*1.231+off),sin((k+1)*1.231+off),s)
    return V((xx,y0-s*step,1.14+z)),tilt,w
contacts=sorted((int(off+cycle*i+swing),code,trace(code,off+cycle*i+swing)[0]) for code,(off,x,y) in track.items() for i in range(-2,7) if -30<off+cycle*i+swing<N+1)
print('Appuis',[(f,n) for f,n,p in contacts])
def thor(f):
    a=tau*(f-3)/cycle
    q=quat(Z,.033*sin(a-.16))@quat(Y,.022*cos(a+.8))@quat(X,.014*sin(2*a+.41)+.0035*sin(4*a))
    ofs=V((.34*sin(a-1.11),.107*sin(a*2-.55),-1.97+.16*sin(a*2-.14)-.056*cos(a*4+.81)))
    return q,ofs
def leg(code,f,origin,th,ofs):
    a,b,c,d=[k+'.'+code for k in ['Cuisse','Tibia','Tarse','Pied']]
    p=origin+P['Thorax']+ofs+th@(P[a]-P['Thorax'])
    target,tilt,w=trace(code,f)
    v=target-p;dist=v.length;v.normalize()
    l1,l2,l3=[lensB[k] for k in (a,b,c)]
    left=1 if code[-1]=='G' else -1
    pole=V((.155*left,-1,0))
    bend=unit(pole-v*pole.dot(v))
    sl=l1+l2+l3-dist
    theta=(.123+.095*w)*sqrt(max(.001,sl))+.096*w
    if code.startswith('AR'):theta*=1.34
    t=target-(v*cos(theta)+bend*sin(theta))*l3
    r=t-p;l=r.length
    px=(l1*l1-l2*l2+l*l)/(2*l)
    h2=l1*l1-px*px
    if h2<0:raise ValueError((code,f,dist,l1+l2+l3,sl,h2))
    knee=p+unit(r)*px+unit(bend-unit(r)*bend.dot(unit(r)))*sqrt(h2)
    A=dire[a].rotation_difference(unit(knee-p))
    B=dire[b].rotation_difference(unit(t-knee))
    C=dire[c].rotation_difference(unit(target-t))
    spaceRotation(a,th,A,f);spaceRotation(b,A,B,f);spaceRotation(c,B,C,f)
    spaceRotation(d,C,quat(X,tilt),f)
    return sl
slacks=[]
for f in range(0,N+2):
    origin=rootAt(f);loc('Racine',origin,f)
    th,ofs=thor(f);loc('Thorax',ofs,f);rot('Thorax',th,f)
    for code in track:slacks.append(leg(code,f,origin,th,ofs))
    phase=tau*(f-3)/cycle
    sec=(f-1)/FPS
    scan=-.29*sin(sec*.875-.57)+.36*(sstep(9.55,10.96,sec)-sstep(11.9,13.04,sec))
    nod=.117*sin(sec*1.46)+.147*(sstep(2.42,3.54,sec)-sstep(4,5.55,sec))+.048*cos(phase*2)
    for i in range(1,7):
        a=phase-.088*i
        rot('Cou.%02d'%i,quat(Z,scan*.082)@quat(X,(nod*.49+.049*sin(2*a))*.164)@quat(Y,.011*cos(a-.45)),f)
    rot('Tête',quat(Z,scan*.79)@quat(Y,.061*sin(sec*1.17))@quat(X,nod*.67-.048*sin(phase*2-.95)+.025),f)
    for side,sg in [('G',1),('D',-1)]:
        a=phase+.895+(0 if sg==1 else pi)
        rot('Bras.'+side,quat(X,-.204*sin(a-.27)-.047)@quat(Y,-sg*(.029+.03*cos(a-.39)))@quat(Z,.033*cos(a)),f)
        rot('Avant-bras.'+side,quat(X,.137*sin(a-.94)-.089+.035*cos(a*2)),f)
        rot('Carpe.'+side,quat(Z,.145*sin(a-1.07)*sg)@quat(X,.104*sin(a-1.58)),f)
        for k,finger in enumerate(['Index','Majeur','Pouce']):
            for seg in [1,2,3]:
                flex=.12*sin(a-.52*k-.183*seg)+.064*cos(sec*1.09+k)+.089
                rot(finger+'.'+str(seg)+'.'+side,quat(Y,(1 if k!=2 else -1)*sg*flex*(.79 if seg==1 else .91)),f)
print('Réserve géométrique',min(slacks),max(slacks),flush=True)
rig.animation_data.action.name='Stilt   /   Marche au sol • 24 i-s'
sc.frame_set(1);bpy.context.view_layer.update()
# Les extrémités d'un vérin sont indépendantes. Les deux parties s'orientent mutuellement à l'aide de pivots distincts.
mech=col('07   •   Vérins télescopiques',walker)
def attach(o,j,pt):
    o.parent=rig;o.parent_type='BONE';o.parent_bone=j
    b=rig.data.bones[j];tr=b.matrix_local@M.Translation((0,b.length,0))
    o.matrix_parent_inverse=tr.inverted()
    o.location=pt
def hydraulic(name,j1,j2,p1,p2,sz):
    mounts=[]
    for i,(bone,pt) in enumerate([(j1,p1),(j2,p2)]):
        h=obj('Axe '+name+' '+str(i),None,mech)
        h.empty_display_type='SPHERE';h.empty_display_size=.041
        attach(h,bone,pt);mounts.append(h)
    # Douille + tige polie avec collerettes
    for i,(bone,pt) in enumerate([(j1,p1),(j2,p2)]):
        buf=batch()
        L=(p2-p1).length
        sphere(buf,O,sz*1.22,1,16)
        tube(buf,-X*sz*1.5,X*sz*1.5,sz*.81,3,14)
        if i==0:
            tube(buf,Z*.02,Z*L*.625,sz,0,20)
            for x1,x2,r,k in [(.033,.06,1.09,2),(.12,.15,1.14,1),(.38,.435,1.04,4),(.536,.546,1.04,5),(.552,.567,1.065,5),(.588,.63,1.093,2),(.63,.649,.86,1)]:
                tube(buf,Z*L*x1,Z*L*x2,sz*r,k,20)
            for s in [-1,1]:
                tube(buf,V((sz*.94*s,sz*.4,L*.12)),V((sz*.94*s,sz*.4,L*.59)),sz*.088,2,10)
        else:
            tube(buf,Z*.03,Z*L*.591,sz*.57,3,20)
            tube(buf,Z*.025,Z*L*.085,sz*.84,1,20)
            tube(buf,Z*L*.079,Z*L*.105,sz*.765,2,20)
        o=finish(buf,('Corps   /   ' if i==0 else 'Tige   /   ')+name,[mats[k] for k in [4,7,8,9,2,10]],mech)
        attach(o,bone,pt);con=o.constraints.new('DAMPED_TRACK');con.target=mounts[1-i];con.track_axis='TRACK_Z'
for code in track:
    a,b,c,d=[k+'.'+code for k in ['Cuisse','Tibia','Tarse','Pied']]
    s=1 if code[-1]=='G' else -1
    hydraulic('Genou '+code,a,b,mix(P[a],P[b],.731)+Y*.522+s*X*.344,mix(P[b],P[c],.299)+Y*.408+s*X*.296,.194)
    hydraulic('Jarret '+code,b,c,mix(P[b],P[c],.703)-Y*.355+X*(s*.233),mix(P[c],P[d],.35)-Y*.34+X*(s*.209),.136)
for s in [-1,1]:
    a,b,c=[k+('.G' if s>0 else '.D') for k in ['Bras','Avant-bras','Carpe']]
    hydraulic('Coude '+a,a,b,mix(P[a],P[b],.641)+Y*.49+s*X*.41,mix(P[b],P[c],.33)+Y*.53+s*X*.37,.156)
# Oscillation inertielle des faisceaux de service, ancrages conservés.
for num,ob in enumerate([o for o in walker.all_objects if o.type=='CURVE' and o.parent_bone=='Thorax']):
    basis=ob.shape_key_add(name='Repos')
    flex=ob.shape_key_add(name='Ballant')
    flex.slider_min=-1;flex.slider_max=1
    for i,p in enumerate(flex.data):
        # Bézier 5 points par boucle
        s=sin((i%5)*pi/4)**2
        delta=V((.238*cos(num+i*.25),.362,.06))*s
        p.co+=delta
        if hasattr(p,'handle_left'):p.handle_left+=delta;p.handle_right+=delta
    for f in range(-3,N+6,3):
        flex.value=.61*sin(tau*f/cycle-.23*num)+.325*sin(2*tau*f/cycle-.44*num)
        insert(flex,'value',f)
sc.frame_set(1)
bpy.context.view_layer.update()
def check_walk():
    err=0;zmin=50;count=0
    for f in range(1,N+1):
        sc.frame_set(f)
        for code in track:
            target,tilt,w=trace(code,f)
            p=pose['Pied.'+code].head
            err=max(err,(p-target).length)
            if w<1.e-8:count+=1
            zmin=min(zmin,p.z)
    sc.frame_set(1)
    print('Vérification',count,'appuis mesurés',err,'erreur pied max, z min',zmin)
    assert err<.0005
if 'check' in args:check_walk()
print('Marche OK',time.time()-start,flush=True)

