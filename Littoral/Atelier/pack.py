from pathlib import Path
action=rig.animation_data.action
action.asset_mark()
action.asset_data.catalog_id='37aae1d7-3eeb-5141-9155-b7819204a0ef'
action.asset_data.description='Marche de l’échassier sur sol plat en direction de -Y. Un cycle de quatre appuis dure 80 images à 24 i/s.'
for tag in ['Stilt','Locomotion','Quadrupède']:action.asset_data.tags.new(tag)
assetfolder=root/'assets/Animations/Robots'
assetfolder.mkdir(exist_ok=True,parents=True)
assetfile=assetfolder/'Stilt-Marche.blend'
if not assetfile.exists():bpy.data.libraries.write(str(assetfile),{action},fake_user=True,compress=True)
for o in bpy.context.selected_objects:o.select_set(False)
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
sc.camera=views[0]
sc.frame_set(1)
sc.render.filepath='//Rendus/Stilt-'
sc.render.fps=24
sc.render.fps_base=1.
sc.render.use_overwrite=True
sc.render.use_sequencer=False
sc.sync_mode='FRAME_DROP'
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            a=area.spaces.active
            a.clip_start=.10;a.clip_end=1600
            a.region_3d.view_distance=67
            a.region_3d.view_location=(0,22,18)
            a.region_3d.view_perspective='CAMERA'
            a.region_3d.view_camera_zoom=8.
            a.overlay.show_overlays=False
            a.shading.type='SOLID';a.shading.color_type='MATERIAL'
            a.shading.light='STUDIO';a.shading.show_cavity=True
            a.shading.cavity_type='WORLD'
            a.shading.show_specular_highlight=True
            a.shading.studio_light='paint.sl'
            a.shading.background_type='WORLD'
        if area.type=='PROPERTIES':area.spaces.active.context='RENDER'
notes=bpy.data.texts.new('STILT   /   Repères')
notes.write("""STILT    /    La grève
Côte fictive inspirée de la mer de Tasman
16 secondes   ·   24 i/s   ·   Cycles   ·   prévisualisation 854 × 480

Le défilement de la timeline active les cinq caméras liées aux marqueurs.
001 – 114    Approche depuis les dunes
115 – 179    Suivi du patin arrière gauche
180 – 261    Survol de la laisse de mer
262 – 321    Inspection des câbles et des optiques
322 – 384    Retour au ras du rivage

L'armature porte les poses calculées dans le repère du sol. Le robot avance
vers -Y à 3,12 m/s. Le cycle de 80 images comprend quatre appuis.
Les tiges et les corps des vérins se visent au moyen de contraintes.
Les impacts sur la grève et les gerbes suivent la cadence des appuis.
Les épaves sont des instances de groupes de pièces démontées.
Le vent, la houle, la pluie et les matériaux sont procéduraux.

Pour voir la pluie et les reflets, utiliser le rendu Cycles.
Les nappes de bruine sont cachées dans la vue de travail.
La sortie d'image est relative au projet dans le dossier Rendus.
""")
print('Dépendances externes',len(bpy.data.libraries),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(proj/'Stilt-Littoral.blend'),compress=True,relative_remap=True)
