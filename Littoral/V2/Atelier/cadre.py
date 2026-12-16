shots=[(1,132,'01 • Face au jour'),(133,252,'02 • Sable noir'),(253,372,'03 • Travelling latéral'),(373,480,'04 • Panoramique'),(481,N,'05 • Recul')]
spot=trace('AV.G',189)[0];spot.z=0
print('Pose AV.G',spot,flush=True)
def framepoint(i,t,f):
    root=rootAt(f)
    if i==0:
        eye=V((-124,-47.5,4.2))
        focus=V((0,24.7-3.1*t,26.5))
        lens=26.85
    elif i==1:
        eye=spot+V((-2.34,-1.03,.512))
        focus=spot+V((.04,.081,.373))
        lens=26.55
    elif i==2:
        eye=root+V((-56.8,-12.1,15.81+1.74*t))
        focus=root+V((0,-4.9,19.52+.34*t))
        lens=20.56
    elif i==3:
        eye=V((-17.26,-36.8,32.13))
        focus=root+V((-.48,-3.34-4.9*ease(t),35.68+2.24*ease(t)))
        lens=28.65
    else:
        focus=root+V((.1,-2.16,19.94))
        eye=focus+V((.219,-.9757,0))*(55.9+27.3*t)
        eye.z=5.28-1.42*t
        lens=21.85
    return eye,focus,lens
views=[]
for i,(first,last,name) in enumerate(shots):
    ca=bpy.data.cameras.new(name);cam=obj(name,ca,cCam)
    ca.clip_start=.038 if i==1 else .13;ca.clip_end=1600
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
        if i!=1:
            if i>=2 and i!=3:insert(cam,'location',f)
            insert(cam,'rotation_quaternion',f)
    if i==1:
        ca.dof.use_dof=True
        ca.dof.focus_distance=(eye-focus).length-.19
        ca.dof.aperture_fstop=1.455
        ca.dof.aperture_blades=9
    sc.timeline_markers.new(name,frame=first).camera=cam
    views.append(cam)
sc.camera=views[0];sc.frame_set(1)

