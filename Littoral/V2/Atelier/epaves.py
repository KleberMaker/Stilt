# Ensembles désarticulés : mêmes pièces que l'échassier, oxydées, câblage mis à nu.
def salt(name,cl,lim,metal):
    ma,g=createMat(name,cl);v=g.pos()
    fl=g.tex(v,.51,6,.71,.22)
    chips=g.tex(v,8.52,4,.663,.12)
    hf=g.tex(v,34,2)
    fac=g.add(g.mult(fl,.74),g.mult(chips,.26))
    mask=g.remap(fac,lim-.021,lim+.023)
    pat=g.ramp(g.add(g.mult(fl,.5),g.mult(chips,.5)),[(.27,(.021,.009,.006)),(.44,(.089,.024,.009)),(.533,(.247,.067,.015)),(.61,(.415,.173,.042)),(.79,(.189,.079,.018))])
    c=g.mix(g.mix(tuple(f*.27 for f in cl),cl,g.remap(chips,.242,.663)),pat,mask)
    c=g.mix((.026,.028,.016),c,g.remap(g.add(g.chan(v,2),g.mult(fl,1.3)),.33,1.69,.2,1))
    g.surf(c,g.add(g.remap(hf,.26,.71,.18,.415),g.mult(mask,.171)),g.mix((metal,)*3,(.38,)*3,mask))
    g.relief(g.sub(g.add(g.mult(hf,.23),chips),g.mult(mask,.475)),.51,.053)
    g.output(36,290)
    return ma
wIv=salt('Épaves   /   émail écaillé',(.71,.675,.566),.543,.37)
wTi=salt('Épaves   /   acier oxydé',(.247,.246,.199),.446,.88)
wGr=salt('Épaves   /   fonte',(.055,.058,.051),.575,.65)
wCa=plain('Épaves   /   caoutchouc',(.011,.013,.012),.36,.18,47)
wBr=plain('Épaves   /   cuivre',(.193,.074,.025),.24,.81,47)
remat=[wIv,wIv,wIv,wTi,wGr,wCa,wCa,wGr,wTi,wTi,wBr,wGr,wCa,wCa,wCa]
rig.data.pose_position='REST'
bpy.context.view_layer.update()
base=V((0,0,32.11))
def piece(na,pivot,cond):
    k=bpy.data.collections.new(na)
    for o in walker.all_objects:
        if o.type!='MESH' or not cond(o.parent_bone,o.name) or o.parent!=rig:continue
        d=obj('Vestige   /   '+o.name,o.data,k)
        d.matrix_world=M.Translation(-pivot)@o.matrix_world
        for sl in d.material_slots:
            mat=sl.material
            if mat in mats:sl.link='OBJECT';sl.material=remat[mats.index(mat)]
    return k
def rest(kit,p,ang,s=1,c=cWreck):
    o=obj(kit.name,None,c)
    o.instance_type='COLLECTION';o.instance_collection=kit
    o.empty_display_type='PLAIN_AXES';o.empty_display_size=.6
    o.location=V(p);o.rotation_euler=Euler(tuple(radians(d) for d in ang))
    o.scale=(s,s,s)
    return o
shell=piece('Carcasse   /   bloc thoracique',base,lambda b,n:b=='Thorax')
hole=piece('Carcasse   /   voûte éventrée',base,lambda b,n:b=='Thorax' and not('Manteau' in n and n.endswith('G') or 'Couvre' in n or 'Plastron' in n))
skull=piece('Carcasse   /   optiques noires',P['Tête'],lambda b,n:b=='Tête')
thigh=piece('Carcasse   /   fémur',P['Cuisse.AV.G'],lambda b,n:b=='Cuisse.AV.G')
palm=piece('Carcasse   /   pince',P['Avant-bras.G'],lambda b,n:b.endswith('.G') and b.split('.')[0] in ('Avant-bras','Carpe','Index','Majeur','Pouce'))
legtip=piece('Carcasse   /   appui',P['Tarse.AV.G'],lambda b,n:b in ['Tarse.AV.G','Pied.AV.G'])
rig.data.pose_position='POSE'
bpy.context.view_layer.update()

def wreck(idx,x,y,z,heading,tip,tilt,sz,typ):
    c=col('%02d   /   Épave %s'%(idx,'submergée' if x<0 else 'des dunes'),cWreck)
    car=rest(typ,(x,y,z),(tip,tilt,heading),sz,c)
    pivot=V((x,y,z))
    buf=batch()
    a=radians(heading)
    v=V((cos(a),sin(a),0));w=V((-sin(a),cos(a),0))
    def site(dx,dy,h):return pivot+sz*(dx*v+dy*w+h*Z)
    # Pièce maîtresse : articulation brisée, disques concentriques et boulonnerie
    def disc(p,axis,r):
        k=unit(axis);n=unit(k.cross(Z));b=unit(n.cross(k))
        for t,rrr,h,i in [(-.64,1,.9,0),(.26,1.052,.124,1),(.38,.922,.142,2),(.51,.81,.19,1),(.695,.71,.112,0),(.80,.522,.166,1),(.962,.33,.083,2)]:
            tube(buf,p+k*(t*r),p+k*((t+h)*r),rrr*r,i,40)
        for j in range(12):
            q=p+(.71*k+(n*cos(j*tau/12)+b*sin(j*tau/12))*.764)*r
            tube(buf,q,q+.081*r*k,.052*r,3,6)
    p=site(-1.35,-1.23,1.37)
    disc(p,-w+.46*Z,.96*sz)
    # Faisceau torsadé, montants de la potence fracturée
    for j in range(3):
        q=p+v*((j-1)*.52*sz)
        e=q+sz*(v*rr(.86,1.37)+w*rr(-.43,.34)+Z*rr(1.72,3.98))
        r=rr(.105,.231)*sz
        tube(buf,q,e,r,1,13);tube(buf,q,mix(q,e,.56),r*1.52,0,14)
        tube(buf,mix(q,e,.52),mix(q,e,.59),r*1.7,3,14)
        for i in range(3):
            ang=rr(0,tau)
            d=v*cos(ang)+w*sin(ang)
            points=[e,e+Z*(.27*sz)+d*.154,e+d*(sz*rr(.55,1.13))+Z*(sz*rr(.02,.85)),e+d*(sz*rr(.67,1.86))-Z*sz*rr(.56,2.24)]
            prev=e
            for b in range(1,12):
                nd=spline(points,b/11)
                tube(buf,prev,nd,sz*rr(.026,.044),2 if i else 3,6);prev=nd
    for j in range(5):
        d=v*rr(-1.,1.)+w*rr(-1.,1.)
        st=site(rr(-1.86,2.1),-.77,1.33)
        knots=[st,st+d*sz*1.57+Z*sz,st+d*sz*3.23-1.6*sz*Z,st+d*sz*4.3-Z*6]
        prev=st
        for b in range(1,18):
            nd=spline(knots,b/17)
            tube(buf,prev,nd,sz*.064,2,7);prev=nd
    finish(buf,'Réducteur ouvert   /   canalisations arrachées',[wGr,wTi,wCa,wBr],c)
    return c
c=wreck(1,-21.5,26.8,1.73,78,27,-16,1.16,shell)
rest(thigh,(-18.3,25.9,3.1),(-68,12,4),.96,c)
rest(palm,(-14.65,19.65,1.14),(-66,8,-11),.908,c)
rest(skull,(-15.96,9.42,.64),(7,-42,-23),1.25,c)
c=wreck(2,22.26,-9.6,1.57,-106,-41,18,1.06,hole)
rest(thigh,(20.2,-6.1,2.41),(91,5,25),.89,c)
rest(legtip,(18.3,1.0,1.02),(81,7,31),1.05,c)
rest(palm,(17.4,-12.38,1.42),(-68,9,-3),1.1,c)
rest(skull,(16.41,-5.43,.65),(-5,56,-153),1.28,c)
c=wreck(3,-21.23,-40,1.46,59,-49,14,1.42,hole)
rest(thigh,(-18.2,-37.4,.48),(88,0,-8),.75,c)
rest(legtip,(-16.2,-31.9,1.36),(-83,0,10),1.37,c)
c=wreck(4,23.12,45.68,1.23,-82,51,-13,1.41,shell)
rest(thigh,(18.3,42.84,2.37),(-83,8,2),1.14,c)
rest(palm,(19.2,40.86,.69),(-91,19,10),.946,c)
c=wreck(5,30.18,-56.1,3.97,-46,-26,-13,1.65,shell)
rest(thigh,(22.88,-55.29,5.6),(72,9,47),1.19,c)
rest(legtip,(13.74,-45.88,1.72),(74,0,19),1.25,c)
print('Carcasses',[(k.name,len(k.objects)) for k in [hole,shell,palm,skull]],flush=True)
