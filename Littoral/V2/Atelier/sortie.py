sc.render.engine='CYCLES'
pref=bpy.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX';pref.get_devices()
for d in pref.devices:d.use=(d.type=='OPTIX')
if any(d.use for d in pref.devices):sc.cycles.device='GPU'
sc.cycles.use_denoising=True
sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.cycles.denoising_use_gpu=True
sc.cycles.samples=6;sc.cycles.use_adaptive_sampling=False
sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=3
sc.cycles.transmission_bounces=2;sc.cycles.transparent_max_bounces=5
sc.cycles.sample_clamp_indirect=2.7
sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.245;sc.render.motion_blur_position='CENTER'
sc.cycles.use_light_tree=True
sc.render.use_persistent_data=False
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.compression=18
sc.render.resolution_x=854;sc.render.resolution_y=480;sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=-.25
sc.render.filepath='//Rendus/Plan-'
sc.frame_set(1)
if 'save' in args:
    run('pack')
print('Décor prêt',len(sc.objects),time.time()-start,flush=True)
for arg in args:
    if ':' not in arg:continue
    ix,num=arg.split(':')
    frame=int(num)
    sc.frame_set(frame)
    print('Vue',frame,sc.camera.name,flush=True)
    sc.render.filepath=str(here/(ix+num+'.png'))
    bpy.ops.render.render(write_still=True)
    print('Rendu',frame,round(time.time()-start,2),flush=True)

