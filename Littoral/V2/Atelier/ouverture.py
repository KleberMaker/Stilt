# Une percée de lumière au-dessus de la ligne des crêtes
def index_light(item,prop,a,b):
    for frame,value in [(1,a),(132,a),(133,b)]:
        setattr(item,prop,value);insert(item,prop,frame)
def env_val(g,a,b,label):
    v=g.new('Value',label).outputs[0];index_light(v,'default_value',a,b);return v
back=unit(V((124.,61.1,43.8)))
def marque(g):
    return env_val(g,1.,.0,'Contre-jour   /   ouverture')
def trouee(g,direction):
    base=g.vec('DOT_PRODUCT',direction,back)
    base=g.math('ABSOLUTE',base)
    return g.math('MAXIMUM',base,.0)
net=Net.__new__(Net)
net.nt=world.node_tree;net.lk=net.nt.links;net.ns=net.nt.nodes;net.i=48
fade=marque(net)
q=trouee(net,direction)
def halo(q,v):return net.math('POWER',q,v)
old=bg.inputs[0].links[0].from_socket
# Le soleil reste derrière le front pluvieux.
overcast=net.mix(cloud,(.21,.273,.388),.217)
warm=net.mix(overcast,(1.52,1.42,1.275),halo(q,16),'ADD')
gap=net.mult(halo(q,94),net.remap(nc,.319,.704,1.28,.165))
warm=net.mix(warm,(5.32,4.283,2.88),gap,'ADD')
warm=net.mix(warm,(7.89,6.21,3.8),halo(q,824),'ADD')
warm=net.mix(warm,(11.5,9.81,5.92),net.remap(q,.99968,.99993),'ADD')
eye_rays=net.new('LightPath').outputs['Is Camera Ray']
scaled=net.mix(net.vec('SCALE',cloud,.086),warm,eye_rays)
net.set(bg,0,net.mix(old,scaled,fade))
bg.location=(3630,170);out.location=(3880,170)
for l in list(cSky.objects):
    if l.type=='LIGHT':index_light(l.data,'energy',l.data.energy*(.009 if l.data.type=='AREA' else .008),l.data.energy)
key=lamp('Soleil derrière la crête','SUN',back*345,O,0,(1,.85,.66),5,0)
index_light(key.data,'energy',3.65,0.)
rim=lamp('Liseré de lumière','AREA',(37,47.3,40.5),(0,26,24),0,(1,.84,.665),26,9)
index_light(rim.data,'energy',39400.,0.)
for m in [crag,stone,sand,dune,ocean,wIv,wTi,wGr,wBr,wCa]+grasses:
    g=Net.__new__(Net);g.nt=m.node_tree;g.lk=g.nt.links;g.ns=g.nt.nodes;g.i=38
    fog=next((x for x in g.ns if x.type=='EMISSION' and x.label.startswith('Brume')),None)
    if fog is None:continue
    blend=marque(g)
    geo=g.new('NewGeometry')
    q=trouee(g,geo.outputs['Incoming'])
    h=g.chan(geo.outputs['Position'],2)
    distance=g.new('CameraData').outputs['View Distance']
    p=g.remap(distance,132,309,.0,1.0)
    # Brume en couches le long des sommets et des falaises.
    cool=g.mix((.102,.139,.171),(.258,.329,.401),p)
    a=g.add(g.mult(g.math('POWER',q,9),g.add(.055,p)),g.mult(g.math('POWER',q,57),g.add(.11,g.mult(p,1.41))))
    c=g.mix(cool,(.929,.817,.701),a,'ADD')
    g.set(fog,0,g.mix((.405,.484,.544),c,blend))
    mixer=next(nd for nd in g.ns if nd.type=='MIX_SHADER' and nd.inputs[2].is_linked and nd.inputs[2].links[0].from_node==fog)
    fac=mixer.inputs[0].links[0].from_socket
    fac2=g.remap(distance,55,331,0.,.985) if m==crag else g.remap(distance,58,309,.0,.87)
    g.set(mixer,0,g.mix(fac,fac2,blend))
# Contreforts de part et d’autre de la passe.
for o in cHills.objects:
    if 'Cordill' not in o.name and 'Promontoire' not in o.name: continue
    for v in o.data.vertices:
        x,y,zp=v.co+o.location
        if x>74:
            delta=abs((y-18.7)-.513*x)
            v.co.z*=.637+.394*sstep(5,74,delta)
    o.data.update()

