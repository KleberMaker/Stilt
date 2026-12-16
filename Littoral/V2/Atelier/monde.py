cLand=col('02   /   Côte de la mer de Tasman')
cHills=col('Falaises et stacks',cLand)
cBeach=col('Sable noir et ressac',cLand)
cFlora=col('Dunes • touffes de carex',cLand)
cSky=col('03   /   Ciel de traîne')
cWreck=col('04   /   Cimetière des machines')
cRain=col('05   /   Bruine et impacts')
cCam=col('06   /   Travelling')
# Outils de matière
class Net:
    def __init__(self,id):
        self.nt=id.node_tree;self.lk=self.nt.links;self.ns=self.nt.nodes;self.ns.clear();self.i=0
    def new(self,typ,label=''):
        n=self.ns.new('ShaderNode'+typ)
        n.location=(-1800+245*(self.i//5),680-340*(self.i%5));self.i+=1
        if label:n.label=label
        return n
    def set(self,n,i,val):
        if isinstance(val,bpy.types.NodeSocket):self.lk.new(val,n.inputs[i])
        else:n.inputs[i].default_value=val
    def math(self,op,a,b=0,c=None,cl=False):
        n=self.new('Math');n.operation=op;n.use_clamp=cl
        self.set(n,0,a);self.set(n,1,b)
        if c!=None:self.set(n,2,c)
        return n.outputs[0]
    def mult(self,a,b):return self.math('MULTIPLY',a,b)
    def add(self,a,b):return self.math('ADD',a,b)
    def sub(self,a,b):return self.math('SUBTRACT',a,b)
    def vec(self,op,a,b):
        n=self.new('VectorMath');n.operation=op;self.set(n,0,a);self.set(n,3 if op=='SCALE' else 1,b);return n.outputs[1 if op=='DOT_PRODUCT' else 0]
    def ramp(self,val,stops,label='',mode='EASE'):
        n=self.new('ValToRGB',label);r=n.color_ramp;r.interpolation=mode
        for i,(p,c) in enumerate(stops):
            el=r.elements[i] if i<2 else r.elements.new(p);el.position=p
            if type(c) in (float,int):c=(c,c,c)
            el.color=(*c,1)
        self.set(n,0,val);return n.outputs[0]
    def remap(self,v,a,b,c=0,d=1,cl=True):
        n=self.new('MapRange');n.clamp=cl
        for i,k in enumerate([v,a,b,c,d]):self.set(n,i,k)
        return n.outputs[0]
    def chan(self,v,idx):
        n=self.new('SeparateXYZ');self.set(n,0,v);return n.outputs[idx]
    def mix(self,a,b,w,op='MIX'):
        n=self.new('MixRGB');n.blend_type=op;self.set(n,0,w)
        for i,x in [(1,a),(2,b)]:self.set(n,i,(*x,1) if isinstance(x,tuple) else x)
        return n.outputs[0]
    def tex(self,v,s,detail=4,rgh=.625,dist=.0,label=''):
        n=self.new('TexNoise',label);self.set(n,0,v)
        for i,x in [('Scale',s),('Detail',detail),('Roughness',rgh),('Distortion',dist)]:self.set(n,i,x)
        return n.outputs[0]
    def relief(self,height,strength,distance):
        nd=self.new('Bump')
        self.set(nd,'Height',height);self.set(nd,'Strength',strength);self.set(nd,'Distance',distance)
        self.set(self.bs,'Normal',nd.outputs[0])
    def surf(self,c,r,m=.0,n=''):
        self.bs=self.new('BsdfPrincipled',n)
        self.set(self.bs,'Base Color',c);self.set(self.bs,'Roughness',r);self.set(self.bs,'Metallic',m)
        self.bs.location=(860,680)
        return self.bs
    def output(self,mist=0,far=380,low=0):
        surf=self.bs.outputs[0]
        if mist:
            cam=self.new('CameraData');dis=cam.outputs['View Distance']
            d=self.remap(dis,mist,far,0,.945)
            d=self.math('POWER',d,.81)
            if low:d=self.add(d,low)
            fog=self.new('Emission','Brume littorale');fog.location=(850,-310)
            self.set(fog,0,(.405,.484,.544,1));self.set(fog,1,1.14)
            mix=self.new('MixShader');mix.location=(1170,335)
            self.set(mix,0,d);self.set(mix,1,surf);self.set(mix,2,fog.outputs[0]);surf=mix.outputs[0]
        end=self.new('OutputMaterial');end.location=(1440,345);self.set(end,0,surf)
    def pos(self):return self.new('NewGeometry').outputs['Position']
def createMat(name,colour):
    ma=bpy.data.materials.new(name);ma.use_nodes=True;ma.diffuse_color=(*colour,1)
    return ma,Net(ma)
def plain(name,colour,r,m=0,mist=0):
    ma,g=createMat(name,colour);g.surf((*colour,1),r,m);g.output(mist);return ma
# Plafond de stratocumulus, lumière de l'ouest
world=bpy.data.worlds.new('Tasman   /   grain de sud-ouest')
world.use_nodes=True;sc.world=world
g=Net(world);direction=g.new('TexCoord').outputs['Generated']
z=g.chan(direction,2);zabs=g.math('ABSOLUTE',z)
p=g.vec('SCALE',direction,g.math('DIVIDE',1,g.add(zabs,.134)))
p=g.vec('MULTIPLY',p,(.81,1.157,.19))
slow=g.new('Value','Dérive du front');slow.outputs[0].default_value=.0;insert(slow.outputs[0],'default_value',1)
slow.outputs[0].default_value=.086;insert(slow.outputs[0],'default_value',N)
drift=g.vec('SCALE',(.81,-.55,.14),slow.outputs[0])
p=g.vec('ADD',p,drift)
n=g.tex(p,1.48,7,.59,.19,'Nuages bas')
nn=g.tex(p,.376,5,.64,.0,'Base du front')
nc=g.add(g.mult(n,.63),g.mult(nn,.37))
cloud=g.ramp(nc,[(.24,(1.12,1.189,1.21)),(.38,(.779,.825,.858)),(.474,(.405,.459,.492)),(.571,(.217,.264,.307)),(.681,(.093,.131,.163)),(.87,(.062,.083,.101))],'Nuages de pluie','B_SPLINE')
sky=g.mix((.591,.648,.688),cloud,g.remap(zabs,.002,.315))
q=g.vec('DOT_PRODUCT',direction,(-.84,-.466,.277))
glow=g.math('POWER',g.remap(q,.41,1),3.4)
sky=g.mix(sky,(1.59,1.351,1.082),g.mult(glow,.697),'ADD')
bg=g.new('Background');g.set(bg,0,sky);g.set(bg,1,1.05);bg.location=(800,200)
out=g.new('OutputWorld');g.set(out,0,bg.outputs[0]);out.location=(1040,200)
def lamp(name,typ,loc,at,energy,colour,sx,sy):
    o=obj(name,bpy.data.lights.new(name,typ),cSky)
    o.location=loc;o.rotation_euler=(V(at)-V(loc)).to_track_quat('-Z','Y').to_euler()
    d=o.data;d.energy=energy;d.color=colour
    if typ=='SUN':d.angle=radians(sx)
    else:d.shape='RECTANGLE';d.size=sx;d.size_y=sy
    return o
lamp('Trouée sur la mer','SUN',(-129,-88,75),(0,0,0),1.26,(1,.895,.745),19,0)
lamp('Ciel ouvert • ouest','AREA',(-33,-9,59),(0,0,24),20300,(.856,.923,1),26,83)
lamp('Rebond sur la falaise','AREA',(38,17,48),(0,0,23),12370,(.823,.893,1),8.5,73)
# Sable volcanique, flaques et ressac
sand,g=createMat('Estran   /   magnétite et eau de pluie',(.065,.079,.089))
p=g.pos();stretch=g.vec('MULTIPLY',p,(.64,1.18,.74))
pool=g.tex(stretch,.129,5,.611,.217)
damp=g.tex(p,1.66,4,.63)
fine=g.tex(p,73,3,.65)
damp2=g.add(pool,g.mult(g.sub(damp,.5),.151))
shore=g.remap(g.chan(p,0),11,31)
wave=g.ramp(g.add(damp2,g.mult(shore,.158)),[(.424,.019),(.513,.111),(.541,.77),(.642,.985)],'Film d’eau')
tint=g.ramp(damp,[(.287,(.0121,.018,.0231)),(.52,(.037,.041,.039)),(.669,(.092,.083,.068)),(.77,(.144,.128,.09))])
color=g.mix((.012,.022,.027),tint,wave)
rough=g.add(.074,g.mult(wave,.392))
g.surf(color,rough,.068)
g.set(g.bs,'IOR',1.375)
swell=g.tex(g.vec('MULTIPLY',p,(2.3,.894,1)),2.68,3,.538)
bump=g.add(g.mult(fine,g.mult(.35,wave)),g.mult(swell,.61))
g.relief(bump,.271,.029);g.output(56,297)
ocean,g=createMat('Mer   /   houle du large et écume',(.053,.133,.137))
p=g.pos();x=g.chan(p,0);y=g.chan(p,1);z=g.chan(p,2)
t=g.new('Value','Temps du ressac').outputs[0];t.default_value=0.;insert(t,'default_value',1);t.default_value=25;insert(t,'default_value',N)
wp=g.vec('SUBTRACT',p,g.vec('SCALE',(.99,.33,0),t))
froth=g.tex(wp,1.09,4,.682,.34)
n1=g.tex(g.vec('MULTIPLY',wp,(2.34,.419,1)),.283,6,.64)
foam=g.add(g.remap(z,-.08,.511),g.add(g.mult(g.sub(froth,.5),1.62),g.mult(g.sub(n1,.5),2.4)))
foam=g.add(foam,g.remap(x,-35,-16,0,.704))
mask=g.remap(foam,.491,.861,0,1)
water=g.mix((.013,.048,.054),(.042,.129,.125),n1)
foamcol=g.mix((.297,.391,.388),(.85,.89,.836),froth)
g.surf(g.mix(water,foamcol,mask),g.add(.128,g.mult(mask,.578)),.06)
g.set(g.bs,'IOR',1.341)
rip=g.tex(g.vec('MULTIPLY',wp,(3.41,1.401,1)),.641,3,.553)
g.relief(g.add(rip,g.mult(froth,mask)),.379,.152);g.output(64,371)
# Falaise sombre, grain vertical, plages de végétation sur les replats
crag,g=createMat('Basalte   /   falaises battues par la pluie',(.107,.126,.112))
geo=g.new('NewGeometry');p=geo.outputs['Position'];nor=geo.outputs['Normal']
z=g.chan(p,2);slope=g.chan(nor,2)
strata=g.tex(g.vec('MULTIPLY',p,(1.64,1.21,.222)),.227,5,.6,.35)
outcrop=g.tex(p,.069,5,.694)
grain=g.tex(p,2.1,3,.59)
rocks=g.ramp(g.add(g.mult(strata,.708),g.mult(grain,.292)),[(.29,(.012,.018,.026)),(.476,(.044,.051,.056)),(.612,(.105,.097,.083)),(.812,(.192,.15,.117))])
green=g.ramp(outcrop,[(.28,(.019,.044,.034)),(.441,(.045,.078,.043)),(.571,(.088,.128,.057)),(.708,(.195,.172,.074))])
growth=g.add(slope,g.mult(g.sub(outcrop,.47),1.54));growth=g.add(growth,g.mult(g.sub(grain,.5),.898))
mask=g.mult(g.remap(growth,.38,.72),g.remap(z,.1,4.87))
wet=g.remap(z,-.61,4,.241,.668)
g.surf(g.mix(rocks,green,mask),wet,.027);g.relief(g.add(strata,g.mult(grain,.42)),.515,.387);g.output(37,312)
stone,g=createMat('Éboulis   /   roche mouillée',(.058,.061,.061))
p=g.pos();n=g.tex(p,.932,5,.621,.256);r=g.tex(p,9,3,.628)
dark=g.ramp(n,[(.18,(.011,.016,.018)),(.472,(.039,.044,.046)),(.634,(.094,.083,.066)),(.799,(.153,.136,.096))])
g.surf(dark,g.remap(n,.29,.74,.142,.451),.077);g.relief(r,.47,.073);g.output(38,303)
dune,g=createMat('Tourbe   /   végétation maritime',(.14,.125,.061))
p=g.pos();n=g.tex(p,.297,5,.687,.227);fine=g.tex(p,3.54,3)
g.surf(g.ramp(g.add(g.mult(n,.8),g.mult(fine,.2)),[(.27,(.025,.039,.023)),(.463,(.068,.083,.032)),(.612,(.137,.119,.052)),(.763,(.206,.176,.085))]),.73)
g.relief(fine,.64,.113);g.output(42,293)

