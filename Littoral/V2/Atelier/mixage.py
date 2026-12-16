from pathlib import Path
import bpy,wave,numpy as np,sys
here=Path(__file__).parent.resolve()
proj=here.parent
master=proj/'Stilt-Littoral-V2.blend'
bpy.ops.wm.open_mainfile(filepath=str(master))
s=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
s.render.use_sequencer=True
ed=s.sequence_editor_create()
tracks=[('Rivage',1.45,'Rivage   /   vent, ressac et bruine'),('Servos',1.65,'Mécanique   /   vérins et moteur'),('Appuis',1.,'Appuis   /   impacts et retombées')]
sumfx=np.zeros((48000*25,2),dtype='float64')
for c,(name,vol,label) in enumerate(tracks,1):
    p=here/(name+'.wav')
    with wave.open(str(p),'rb') as w:
        sumfx+=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype('float64').reshape((-1,2))*(vol/32768.)
    if label in ed.strips:
        st=ed.strips[label]
    else:
        st=ed.strips.new_sound(label,str(p),c,1)
    st.volume=vol
    st.show_waveform=True
    st.select=False
    st.color_tag=['COLOR_05','COLOR_04','COLOR_02'][c-1]
    print('Sound',st.name,st.volume,st.sound.filepath)
print('Crête et RMS',np.abs(sumfx).max(),np.sqrt(np.mean(sumfx**2)))
assert np.abs(sumfx).max()<.98
txt=next(t for t in bpy.data.texts if 'Repères' in t.name)
if 'PISTES' not in txt.as_string():
    txt.from_string(txt.as_string()+"""
PISTES AUDIO INTÉGRÉES
Dans le séquenceur, chaque piste est indépendante et peut être coupée.
01    Ressac, vent et grains de pluie
02    Servomoteurs et bruit de coulissement d'après la vitesse des vérins
03    Appuis au sol et éclaboussures

Les trois pistes ont été synthétisées en stéréo à 48 kHz.
Aucun fichier audio externe n'est nécessaire.
""")
bpy.ops.file.pack_all()
s.frame_set(1)
s.render.filepath='//Rendus/Stilt-'
print('LIB',len(bpy.data.libraries),'AUDIO',[(q.name,q.packed_file.size if q.packed_file else None) for q in bpy.data.sounds])
assert len(bpy.data.sounds)==3 and all(q.packed_file for q in bpy.data.sounds) and not bpy.data.libraries
for q in bpy.data.sounds:
    q.filepath='//Atelier/'+q.name
bpy.ops.wm.save_as_mainfile(filepath=str(here/'Scene-son.blend' if 'test' in sys.argv else master),compress=True,relative_remap=True)
if 'test' in sys.argv:
    bpy.ops.wm.open_mainfile(filepath=str(here/'Scene-son.blend'))
    s=bpy.context.scene
    print('Relecture son',len([q for q in bpy.data.sounds if q.packed_file]))
    s.frame_set(160);s.render.resolution_percentage=45
    s.render.engine='BLENDER_WORKBENCH'
    s.render.filepath=str(here/'verif-audio.png')
    bpy.ops.render.render(write_still=True)
