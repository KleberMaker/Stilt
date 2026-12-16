noise.seed_set(82)
rng=random.Random(4373)
rr=rng.uniform
def nz(x,y,z=2.1):return noise.noise(V((x,y,z)),noise_basis='PERLIN_NEW')
def ridge(x,y,scale,phase):
    return sum(k*nz(x*fr/scale,y*fr/scale,phase+fr) for fr,k in [(1,1),(2.21,.548),(4.33,.25),(9.05,.132),(17.92,.057)])
def coastZ(x,y):
    # Limite de marée et premières langues de sable
    a=x-17.7+1.91*sin(.19*y)+.93*sin(y*.678)
    if a<0:return -.112
    return -.088+sstep(0,20,a)*(.53+.63*ridge(x,y,10,19)+.17*ridge(x,y,3,11))+sstep(5,32,a)*(2.38+2.35*ridge(x,y,34,4)+.95*sin(.086*y-.153*x))+sstep(20,66,a)*(7.3+4.12*ridge(x,y,45,7))
def grid(n,m):
    return [(v,v+1,v+n+1,v+n) for v in range(n*(m-1)) if v%n!=n-1]
mesh('Sable noir   /   estran',[(x,y,0) for x,y in [(-23,-320),(168,-320),(168,320),(-23,320)]],[(0,1,2,3)],[sand],cBeach)
nx=103;ny=241
vv=[(x,y,coastZ(x,y)) for y in np.linspace(-151,151,ny) for x in np.linspace(13,116,nx)]
ff=grid(nx,ny)
idx=[1 if vv[f[0]][2]>.37+.32*nz(vv[f[0]][0]*.2,vv[f[0]][1]*.19) else 0 for f in ff]
mesh('Dunes   /   lèvre des marées',vv,ff,[sand,dune],cBeach,idx)
# Houle en bandes obliques. Les deux modes progressifs s'ajoutent à la géométrie des vagues.
nx=207;ny=227
vv=[];A1=[];B1=[];A2=[];B2=[]
for j in range(ny):
    y=-212+424*j/(ny-1)
    for i in range(nx):
        u=(nx-1-i)/(nx-1)
        x=-14-61*u-373*u**3
        a=sstep(-15,-31,x)
        off=1.5*sin(y*.147)+.787*sin(y*.337)+.455*sin(y*.853)
        shore=-17.22+off
        ph=(x+.17*y+1.47*sin(y*.109+.034*x)+nz(.051*x,.212*y,2.1)*.84)*.791
        ph2=x*1.153-y*.291+1.33*sin(.17*y-.06*x)
        mod=1+.56*nz(x*.09,y*.112)+.237*nz(x*.41,y*.347)
        zz= -.102*a +.078*nz(x*.43,y*.199)+.18*a*nz(x*.16,y*.09)
        if x>-24:zz=mix(zz,.032+.025*nz(x*.975,y*.751)+(shore-x)*.025,sstep(-24,-19,x))
        zz-=max(0,x-shore)*.073
        vv.append((x,y,zz))
        w=mod*(.049+a*.377)
        A1.append(sin(ph)*w);B1.append(-cos(ph)*w)
        A2.append(sin(ph2)*w*.45);B2.append(-cos(ph2)*w*.45)
sea=mesh('Tasman   /   ressac et déferlantes',vv,grid(nx,ny),[ocean],cBeach)
sea.shape_key_add(name='Plan d’eau')
for k,data in enumerate([A1,B1,A2,B2]):
    shape=sea.shape_key_add(name=['Houle A','Houle B','Clapot A','Clapot B'][k])
    shape.slider_min=-1;shape.slider_max=1
    co=np.array(vv,dtype='f');co[:,2]+=np.array(data,dtype='f')
    shape.data.foreach_set('co',co.ravel())
    for f in range(-4,N+6,3):
        t=f/FPS*(1.304 if k<2 else 1.851)
        shape.value=cos(t) if k%2==0 else sin(t)
        insert(shape,'value',f)
# Reliefs de la côte. Sections inclinées, décrochés et fractures verticales sur les aiguilles.
def hill(x,y,rx,ry,height,style=0,base=-2,turn=.0):
    seed=rr(1,63);verts=[];faces=[]
    ns,nr=(83,31) if max(rx,ry)>33 else (49,23) if height>15 else (25,14)
    if style==2:ns,nr=92,34
    tx,ty=rr(-.31,.31),rr(-.23,.23)
    lean=rr(-.13,.13)
    for j in range(nr):
        u=j/nr
        if style==0:
            w=(1-u)**.832;h=1-(1-u)**1.11
        elif style==1:
            w=1-.323*(1-exp(-u*12))-.192*u-.491*(u**6.3)
            h=u+.05*sin(u*pi)
        else:
            w=(1-u)**.641*(1-.15*sin(pi*u));h=u**.86
        for i in range(ns):
            t=tau*i/ns
            c=cos(t);s=sin(t)
            px,py=c*w,s*w
            dis= .4*nz(px*2.35,py*2.35,seed+u*.44)+.235*nz(px*5.79,py*5.79,seed*2+u*.425)+.106*nz(px*11.156,py*11.156,seed*3+u*1.74)+.053*nz(px*27,py*27,seed+u*3)
            if style==1:dis+=.074*sin(stair:=floor(8*(c+s+u*.17))*1.51+seed)*sin(pi*u)
            mult=1+dis
            xx=rx*(px*mult+tx*h)
            yy=ry*(py*mult+ty*h)
            dy=.255*nz(px*2.668,py*2.668,seed+1)+.159*nz(px*6.7,py*6.7,seed+2.1)+.082*nz(px*14,py*14,seed+4)+.044*nz(px*29,py*29,seed*1.44)
            zz=base+height*(h+min(u*5,1)*(dy+lean*px)*(.58 if style==1 else 1.))
            verts.append((x+xx*cos(turn)-yy*sin(turn),y+xx*sin(turn)+yy*cos(turn),zz))
    for j in range(nr-1):
        for i in range(ns):
            a=j*ns+i;b=j*ns+(i+1)%ns
            if (i+j)%2==0:faces.extend([(a,b,b+ns),(a,b+ns,a+ns)])
            else:faces.extend([(a,b,a+ns),(b,b+ns,a+ns)])
    c=tuple(np.mean(np.array(verts[-ns:]),axis=0))
    verts.append(c)
    for i in range(ns):faces.append(((nr-1)*ns+i,(nr-1)*ns+(i+1)%ns,len(verts)-1))
    o=mesh(['Promontoire','Aiguille de basalte','Crête de la Cordillère'][style],verts,faces,[crag],cHills,smooth=True)
    if x>=82 and abs(y)<110:
        o.location.x=max(0,82-min(v[0] for v in verts))
    elif y< -86 and -110<x<93:
        o.location.y=min(0,-126-max(v[1] for v in verts))
    for poly in o.data.polygons:
        if (style==1 and poly.normal.z<.44 and poly.index%7<3):poly.use_smooth=False
    return o
for yy in range(-270,290,51):
    hill(rr(163,231),yy,rr(77,102),rr(76,123),rr(94,159),2,turn=rr(-.273,.273))
for yy in range(-192,209,43):
    hill(rr(109,131),yy,rr(41,63),rr(52,82),rr(43,83),rng.choice([0,2]),turn=rr(-.24,.24))
for yy in range(-178,199,26):
    hill(rr(83,100),yy,rr(18,36),rr(17,44),rr(18,46),1,turn=rr(-.32,.32))
for sg in [-1,1]:
    for j in range(6):
        hill(80-31*j,sg*(155+4*j+rr(-12,21)),rr(53,78),rr(39,77),rr(42,102),rng.choice([0,2]),turn=sg*.31)
    for j in range(6):
        hill(52-13*j,sg*rr(95,131),rr(16,28),rr(14,32),rr(16,42),1)
    for j in range(3):hill(-142-j*48,sg*rr(176,216),rr(43,85),rr(35,97),rr(37,76),2)
# Stacks dégagés au large et récifs
for x,y,sx,sy,h in [(-119,53,24,39,42),(-102,79,21,23,26),(-104,34,16,19,21),(-145,22,18,24,29),(-143,-51,21,26,26),(-154,-61,18,16,34),(-112,-70,8,7,9),(-63,-111,23,26,27),(-78,-89,7,8,17),(-69,115,22,14,24),(-47,71,7,11,8),(-87,-13,4,6,6),(-91,10,8,4,8)]:
    hill(x,y,sx,sy,h,1,base=-1.42,turn=rr(-.62,.62))
for j in range(64):
    x=rr(-128,-35);y=rr(-136,136);r=rr(.79,4.6)
    if abs(x+68)<23 and -35<y<27:continue
    hill(x,y,r,r*rr(.8,2.1),r*rr(.54,1.56),1,base=-.68)
# Galets, dalles fendues et rochers humides
def rock(buf,p,r,small=False):
    vs,fs,ms=buf;k=len(vs);ang=rr(-pi,pi)
    n=6 if small else 9
    dx=rr(.73,1.66);dy=rr(.465,1.143);dz=rr(.27,1.07)*(1 if not small else .651)
    tilt=rr(-.29,.29);off=rr(-.264,.27)
    ring=[rr(.7,1.27) for i in range(n)]
    prof=[(-.25,1),(.393,.92),(.858,.62),(1.02,.16)] if not small else [(-.14,1),(.78,.718),(.97,.241)]
    for j,(z,w) in enumerate(prof):
        for i in range(n):
            t=(i+rr(-.14,.14))*tau/n
            x=cos(t)*dx*w*ring[i]+off*z
            y=sin(t)*dy*w*ring[i]
            h=z*dz+tilt*x+rr(-.099,.099)
            vs.append(p+V((x*cos(ang)-y*sin(ang),x*sin(ang)+y*cos(ang),h))*r)
    for j in range(len(prof)-1):
        for i in range(n):
            a=k+j*n+i;b=k+j*n+(i+1)%n;fs.append((a,b,b+n,a+n));ms.append(0)
    fs.append(tuple(range(len(vs)-n,len(vs))));ms.append(0)
large=batch();small=batch()
for j in range(148):
    s=rng.choice([-1,1])
    cx=rr(15,66) if s==1 else -rr(17,39)
    cy=rr(-100,100)
    scale=rr(.32,1.86)
    for i in range(16):
        r=scale*rr(.125,1.56)**1.5;x=cx+rr(-4,4);y=cy+rr(-4,4)
        if abs(x)<14:r*=.085
        if 14<x<29 and 12<y<39:r*=.31
        rock(large,V((x,y,max(0,coastZ(x,y)) if s>0 else -.26 if x< -20 else -.034)),r)
for i in range(3200):
    x=rr(-19,25);y=rr(-64,69)
    if abs(x)<12.3 and rng.random()<.57:continue
    rock(small,V((x,y,max(0,coastZ(x,y))-.008)),rr(.027,.325 if abs(x)>12 else .128),True)
finish(large,'Écueils   /   basalte humide',[stone],cBeach);finish(small,'Laisse de mer   /   gravier',[stone],cBeach)
# Colonies de graminées littorales couchées par le vent
grasses=[plain('Carex   /   '+k,c,.65,0,45) for k,c in [('vert gris',(.112,.13,.057)),('feuilles sèches',(.233,.175,.084)),('paille',(.351,.285,.128)),('ombre',(.061,.074,.032))]]
bl=batch()
for j in range(151):
    xx=rr(22,61);yy=rr(-112,112)
    for m in range(13):
        x=xx+rr(-3.62,3.37);y=yy+rr(-3.35,3.64);z=coastZ(x,y)
        if z<.052:continue
        p=V((x,y,z-.126));h=rr(.52,1.69)
        for k in range(15):
            ang=rr(0,tau);d=V((sin(ang),cos(ang),0));w=V((d.y,-d.x,0))*rr(.025,.069)
            dh=h*rr(.42,1.02);dx=h*rr(.25,.68);v=p+d*rr(.03,.24)
            a=len(bl[0]);ma=rng.choice([0,1,3,1,3,0,0,1,2])
            v2=v+d*(dx*.21)+Z*dh*.61+X*.09;v3=v+d*dx+Z*dh+X*(dh*.445)
            bl[0].extend([v-w,v+w,v2+w*.57,v2-w*.57,v3])
            bl[1].extend([(a,a+1,a+2,a+3),(a+3,a+2,a+4)]);bl[2].extend([ma,ma])
finish(bl,'Carex des sables',grasses,cFlora,False)
print('Reliefs',round(time.time()-start,1),flush=True)

