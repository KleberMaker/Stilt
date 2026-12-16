from pathlib import Path
from mathutils import Vector
import bpy,math,sys,os,warnings,json
warnings.filterwarnings('ignore',category=DeprecationWarning)
here=Path(__file__).parent.resolve()
proj=here.parent
master=proj/'Stilt-Littoral-4K30.blend'
bpy.ops.wm.open_mainfile(filepath=str(proj.parent/'Stilt-Littoral-V2.blend'))
s=bpy.context.scene
s.name='STILT   /   La grève  •  4K'
args=sys.argv[sys.argv.index('--')+1:]
bpy.context.preferences.filepaths.save_version=0
s.frame_set(1)
s.render.fps=30
s.render.fps_base=1.
s.frame_start=1;s.frame_end=750
# Les courbes de tous les éléments passent à la nouvelle base de temps, y compris les clés de forme.
def sec(x):return 1.+(x-1.)*1.25
nc=0
for a in bpy.data.actions:
    for lay in a.layers:
        for st in lay.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:
                        x0=k.co.x
                        a1,b1=k.handle_left.x,k.handle_right.x
                        k.co.x=sec(x0)
                        k.handle_left.x=sec(a1);k.handle_right.x=sec(b1)
                        if x0 in (132,252,372,480) and len(fc.keyframe_points)<=4:k.interpolation='CONSTANT'
                    fc.update();nc+=1
    if a.use_frame_range:a.frame_end=sec(a.frame_end)
for m in s.timeline_markers:m.frame=round(sec(m.frame))
print('Courbes',nc,'Coupes',[(m.name,m.frame) for m in s.timeline_markers],flush=True)
rd=s.render;rd.resolution_percentage=100
rd.resolution_x=3840;rd.resolution_y=2160
rd.use_persistent_data=False;rd.use_motion_blur=True;rd.motion_blur_shutter=.384
rd.image_settings.media_type='IMAGE';rd.image_settings.file_format='PNG';rd.image_settings.color_mode='RGB'
rd.image_settings.color_depth='8';rd.image_settings.compression=28
rd.filepath='//Images/Stilt-';rd.use_file_extension=True;rd.use_overwrite=False
rd.film_transparent=False
s.cycles.samples=32
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.035
s.cycles.adaptive_min_samples=8
s.cycles.use_denoising=True
s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.denoising_use_gpu=True
s.cycles.max_bounces=6;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3;s.cycles.transmission_bounces=4
s.cycles.sample_clamp_indirect=3.0
s.cycles.use_animated_seed=False
pref=bpy.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX';pref.get_devices()
for d in pref.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU' if any(d.use for d in pref.devices) else 'CPU'
print('Calcul',[(d.name,d.type) for d in pref.devices if d.use])
sm=s.sequence_editor
s.frame_set(2);s.frame_set(1);bpy.context.view_layer.update()
for i,q in enumerate(sorted(list(sm.strips),key=lambda q:q.channel)):
    target=here/['Rivage.wav','Servos.wav','Appuis.wav'][i]
    target.write_bytes(q.sound.packed_file.data)
    if q.frame_duration!=750:
        nom,ch,vol,col,sh=q.name,q.channel,q.volume,q.color_tag,q.show_waveform
        sm.strips.remove(q)
        q=sm.strips.new_sound(nom,str(target),ch,1)
        q.volume=vol;q.color_tag=col;q.show_waveform=sh
    print('Mixage',q.name,q.frame_start,q.frame_duration,q.volume)
    assert q.frame_duration==750
    q.sound.filepath=str(target)
bpy.ops.file.pack_all()
# Direction photographique, exposition et contraste dans le volume des nuages.
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.38
s.view_settings.gamma=1.
def levels(block,key,values):
    for frame,val in zip((1,166,316,466,601),values):
        setattr(block,key,val);block.keyframe_insert(data_path=key,frame=frame)
    if hasattr(block,'id_data'):owner=block.id_data
    else:owner=block
    act=owner.animation_data.action
    for st in act.layers[0].strips:
        for bag in st.channelbags:
            for curve in bag.fcurves:
                for p in curve.keyframe_points:p.interpolation='CONSTANT'
sky=s.world.node_tree
bg=next(n for n in sky.nodes if n.type=='BACKGROUND')
# Éclairage diffus bleu acier, rayons directs légèrement dorés.
def tint(tree,inp,clr,factor):
    old=inp.links[0].from_socket
    n=tree.nodes.new('ShaderNodeMixRGB');n.blend_type='MULTIPLY';n.inputs[0].default_value=factor
    n.inputs[2].default_value=(*clr,1.)
    n.label='Filtration atmosphérique';n.location=(inp.node.location.x-240,inp.node.location.y+150)
    tree.links.new(old,n.inputs[1]);tree.links.new(n.outputs[0],inp)
tint(sky,bg.inputs[0],(.838,.977,1.095),.61)
levels(bg.inputs[1],'default_value',[1.11,.75,.66,.625,.66])
for mat in bpy.data.materials:
    tree=mat.node_tree
    if not tree:continue
    for node in list(tree.nodes):
        if node.type=='EMISSION' and 'Brume' in node.label:
            if node.inputs[0].is_linked:tint(tree,node.inputs[0],(.692,.927,1.04),.62)
            node.inputs[1].default_value=.983
lighting=next(c for c in bpy.data.collections if c.name.startswith('03   /'))
def lamp_name(start):
    return next(o for o in s.objects if o.type=='LIGHT' and o.name.startswith(start))
def light(prefix,colour,energies,ang=None):
    ob=lamp_name(prefix);d=ob.data
    d.animation_data_clear()
    d.color=colour
    levels(d,'energy',energies)
    if ang:d.angle=math.radians(ang)
    return ob
light('Trouée',(1,.835,.657),[0,.62,.58,.36,.83],13.)
light('Ciel ouvert',(.60,.763,1.),[204,11400,14100,11800,18750])
light('Rebond',(.889,.905,1),[78,5160,6430,4200,6550])
light('Soleil derrière',(1,.764,.514),[4.55,1.26,1.35,1.2,1.56],6.)
light('Liseré',(1,.794,.594),[53300,0,0,0,0])
def window(name,at,focus,szx,szy,c,energies):
    d=bpy.data.lights.new(name,'AREA');o=bpy.data.objects.new(name,d);lighting.objects.link(o)
    d.shape='RECTANGLE';d.size=szx;d.size_y=szy;d.color=c
    o.location=at;o.rotation_euler=(Vector(focus)-o.location).to_track_quat('-Z','Y').to_euler()
    levels(d,'energy',energies)
    return o
window('Rasante   /   pluie sur le sable',(15.9,10.48,3.54),(10.7,7.2,.73),3.48,1.96,(1,.751,.477),[0,683,0,0,0])
window('Détourage   /   épaule et cou',(15.3,1.57,47.78),(0,-13,28.17),7.81,30.52,(1,.728,.451),[0,0,37600,49500,0])
window('Ciel nord   /   capteurs',(-7.3,-32.2,46.2),(0,-23,34.1),5.03,18.3,(.761,.888,1),[0,0,0,3880,0])
window('Fin de grain   /   dos et épaules',(-15.53,-14.5,50),(.7,-35,24),11,33,(1,.722,.463),[0,0,0,0,47700])
s.frame_set(1)
# Efflorescence très limitée sur les surfaces qui renvoient le ciel.
nt=bpy.data.node_groups.new('STILT   /   Optique','CompositorNodeTree')
if hasattr(s,'compositing_node_group'):s.compositing_node_group=nt
nt.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
rl=nt.nodes.new('CompositorNodeRLayers');rl.scene=s;rl.location=(-520,130)
gl=nt.nodes.new('CompositorNodeGlare');gl.inputs['Type'].default_value='Fog Glow';gl.inputs['Quality'].default_value='Medium';gl.location=(-212,180)
print('Glow',[(item.name,str(getattr(item,'default_value',None))) for item in gl.inputs])
for name,val in [('Strength',.19),('Threshold',1.8),('Smoothness',.36),('Size',.29),('Saturation',.82)]:
    if name in gl.inputs:gl.inputs[name].default_value=val
gl.label='Diffusion des hautes lumières'
eo=nt.nodes.new('NodeGroupOutput');eo.location=(150,165)
nt.links.new(rl.outputs['Image'],gl.inputs['Image']);nt.links.new(gl.outputs['Image'],eo.inputs[0])
rd.use_compositing=True
s.frame_set(1)
for mark in sorted(s.timeline_markers,key=lambda m:m.frame):
    s.frame_set(mark.frame)
    print(mark.frame,s.camera.name,round(bg.inputs[1].default_value,2))
    assert mark.camera==s.camera
s.frame_set(1)
for o in bpy.data.texts:
    if 'Repères' in o.name:
        txt=o.as_string()
        for k,r in [('24 i/s','30 i/s'),('prévisualisation 854 × 480','UHD 3840 × 2160'),('001 – 132','001 – 165'),('133 – 252','166 – 315'),('253 – 372','316 – 465'),('373 – 480','466 – 600'),('481 – 600','601 – 750'),('80 images','100 images'),('dossier Rendus','dossier Images'),('La grève     •     V2','La grève     •     4K30')]:txt=txt.replace(k,r)
        o.from_string(txt)
if 'save' in args:
    bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=True)
    print('Sauvé',master,master.stat().st_size,flush=True)
if 'preview' in args:
    rd.resolution_percentage=25;rd.use_overwrite=True;rd.use_sequencer=False
    s.cycles.samples=7;s.cycles.adaptive_min_samples=4
    for f in [91,239,387,527,682]:
        s.frame_set(f)
        rd.filepath=str(here/(f'eclair-{f}.png'))
        bpy.ops.render.render(write_still=True)
