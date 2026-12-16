shots=[(1,114,'01 • Estran'),(115,179,'02 • Appui'),(180,261,'03 • Survol'),(262,321,'04 • Veille'),(322,N,'05 • Cap')]
def framepoint(i,t,f):
    root=rootAt(f)
    if i==0:
        ang=26+82*t;rad=69-7*sin(t*pi)
        eye=6.9+10.7*sstep(.01,.98,t)
        focus=root+V((.15,-3.04,19.74));lens=23.45-1.42*sin(pi*t)
    elif i==1:
        ang=115+48*t;rad=17.8+.86*sin(t*pi)
        eye=2.09+.79*t
        ft=trace('AR.G',f)[0]
        focus=mix(root+V((7.36,8.16,4.59)),ft,.254);focus.z=4.58+.27*t
        lens=29.25
    elif i==2:
        ang=171+86*t;rad=65.5+7.13*sin(t*pi)
        eye=39.3-20.6*t
        focus=root+V((0,-1.98,19.8));lens=22.53+2.68*sin(t*pi)
    elif i==3:
        ang=265+56*t;rad=24.35+3.01*t
        eye=30.41+4.89*sin(t*pi*.77)
        focus=root+V((-.9,-5.24+1.62*t,34.67+.88*t))
        lens=26.87+2.26*t
    else:
        ang=328+57*t;rad=59.2+19.21*t
        eye=8.24-3.85*t
        focus=root+V((.19,-2.14,19.57));lens=21.14+3.36*t
    a=radians(ang)
    eye=V((focus.x+sin(a)*rad,focus.y-cos(a)*rad,eye))
    return eye,focus,lens
views=[]
for i,(first,last,name) in enumerate(shots):
    ca=bpy.data.cameras.new(name);cam=obj(name,ca,cCam)
    ca.clip_start=.18;ca.clip_end=1600
    ca.sensor_fit='HORIZONTAL';ca.sensor_width=36
    ca.passepartout_alpha=1;cam.rotation_mode='QUATERNION'
    old=None
    for f in range(first-2,last+3):
        t=(f-first)/(last-first)
        eye,focus,lens=framepoint(i,t,f)
        rot=(focus-eye).to_track_quat('-Z','Y')
        if old is not None and old.dot(rot)<0:rot.negate()
        old=rot.copy()
        cam.location=eye;cam.rotation_quaternion=rot;ca.lens=lens
        for path in ['location','rotation_quaternion']:insert(cam,path,f)
        insert(ca,'lens',f)
    sc.timeline_markers.new(name,frame=first).camera=cam
    views.append(cam)
sc.camera=views[0];sc.frame_set(1)

