# Détail grandeur réelle du petit banc de sable devant l'objectif.
rng=random.Random(92103);rr=rng.uniform
silt=col('Grains de magnétite et coquillages',cBeach)
uax=unit(V((1.11,-2.38,0)))
vax=unit(V((2.38,1.11,0)))
def atuv(x,y,h):return spot+uax*x+vax*y+Z*h
def bank(x,y):
    # La limite irrégulière du banc encadre le patin.
    d=(x*x+(1.33*y)**2)**.5
    a=.6*nz(1.48*x,1.32*y,4.7)+.23*nz(3.75*x,4.1*y,7.23)+.097*nz(9.43*x,9.43*y,11.)
    border=.934+.158*sin(3.86*x+1.45*y)+a*.39
    edge=d-border-.089-.61*a-.19*sin(3.2*y-2.28*x)+.089*sin(6.23*x+8.45*y)
    edge=min(edge,1.56*(abs(y-.32*x+.094*sin(4.5*x)+.06)-.405-.67*a)+max(0,-x+.37))
    edge=min(edge,(abs(x+.96+.31*y-.138*sin(8.7*y))-.109)*1.36+.56*a+max(0,.27-y))
    if d<.94:edge=min(edge,(d-.94)*2)
    mound= .031+.024*nz(x*2.9,y*4.4,32)+.009*nz(x*13.9,y*13.9,21)+.004*nz(x*39,y*39,24)
    return -.018+sstep(-.092,.27,edge)*(.018+mound+.029*a)-sstep(2.56,3.55,d)*.11
fine,g=createMat('Rivage   /   sable de ponce et paillettes',(.124,.107,.079))
p=g.pos()
grit=g.tex(p,112,2,.66);ruby=g.tex(p,32,3,.534)
spots=g.tex(p,3.3,4,.583,.21)
tint=g.ramp(g.add(g.mult(ruby,.46),g.mult(grit,.54)),[(.237,(.007,.006,.005)),(.36,(.022,.019,.016)),(.505,(.11,.073,.041)),(.604,(.165,.129,.087)),(.709,(.32,.259,.198)),(.788,(.526,.521,.439))])
g.surf(g.mix(tint,(.025,.024,.021),g.remap(spots,.27,.68,.0,.61)),g.remap(grit,.31,.632,.247,.526),.1)
g.set(g.bs,'Coat Weight',g.remap(spots,.28,.7,.07,.29))
g.set(g.bs,'Coat Roughness',.21)
g.relief(g.add(grit,g.mult(ruby,.81)),.738,.0072);g.output()
stony=plain('Rivage   /   obsidienne',(.026,.023,.02),.192,.18)
mica=plain('Rivage   /   mica',(.171,.138,.101),.27,.23)
nacre=plain('Rivage   /   coquilles',(.419,.355,.274),.376,.042)
vs=[atuv(x,y,bank(x,y)) for y in np.linspace(-2.87,3.1,129) for x in np.linspace(-3.52,3.52,183)]
embank=mesh('Bourrelet de sable',vs,grid(183,129),[fine],silt)
beads=batch()
for k in range(3420):
    x=rr(-2.34,2.4);y=rr(-1.6,2.07)
    h=bank(x,y)
    if h<.002:continue
    pt=atuv(x,y,h-.0013)
    r=.0033+.021*rr(0,1)**3
    if k%36==0:r*=2.83
    count=len(beads[2])
    rock(beads,pt,r,True)
    key=rng.choice([0,0,1,1,2,2,2,3,4,0,1,0,0,0])
    beads[2][count:]=[key]*(len(beads[2])-count)
finish(beads,'Grains polis et fragments de coquille',[stony,stone,fine,mica,nacre],silt)
# L'ondée ride les flaques en amont et en aval de l'impact.
puddle=col('Impacts de la bruine',cRain)
filmwater,g=createMat('Estran   /   surface mouillée',(.019,.028,.032))
g.surf((.013,.022,.026,1),.061,.088)
g.set(g.bs,'IOR',1.375);g.relief(g.tex(g.pos(),7.4,3),.084,.008);g.output()
wr.data.materials[0]=filmwater
# Les gouttes au contact du sable sont réfractantes.
glass,g=createMat('Estran   /   gouttes en suspension',(.224,.27,.31))
g.surf((.663,.756,.792,1),.078,.04)
g.set(g.bs,'Transmission Weight',.745);g.set(g.bs,'IOR',1.336);g.output()
for o in shock.objects:
    if 'Gerbe' in o.name:
        o.data.materials[0]=glass
disks=batch()
for j in range(10):
    for k in range(6):
        x=rr(-1.53,1.53);y=rr(-.84,1.86)
        if bank(x,y)>.001:continue
        pos=atuv(x,y,0)
        vr=obj('Bruine   /   onde de contact',wr.data,puddle)
        for f0 in range(125+j*2,260,20):
            radius=rr(.057,.147)
            v1=pos+uax*rr(-.074,.074)+vax*rr(-.077,.077)
            for offset,h0,scale,ht in [(0,-.013,.05,.01),(1,-.0001,.114,.046),(5,-.0003,.54,.028),(10,-.0004,.846,.017),(14,-.00053,1,.005),(19,-.012,1,.003)]:
                vr.location=v1+h0*Z;vr.scale=(radius*scale,radius*scale,ht)
                insert(vr,'location',f0+offset);insert(vr,'scale',f0+offset)
        interval(vr,133,252)
sc.frame_set(1)
print('Sable fin',len(puddle.objects),flush=True)
