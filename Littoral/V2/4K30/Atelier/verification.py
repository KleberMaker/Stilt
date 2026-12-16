from pathlib import Path
import bpy,sys
here=Path(__file__).parent.resolve()
proj=here.parent
bpy.ops.wm.open_mainfile(filepath=str(proj/'Stilt-Littoral-4K30.blend'))
s=bpy.context.scene
print('Audio',[(q.sound.name, q.frame_duration, q.sound.packed_file.size) for q in s.sequence_editor.strips])
print('Format',s.render.resolution_x,s.render.resolution_y, s.render.resolution_percentage, s.render.fps, s.frame_end, s.render.engine, s.cycles.samples, s.render.use_compositing)
for frm in (1,165,166,315,316,465,466,600,601,750):
    s.frame_set(frm)
    print(frm,s.camera.name,round(next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND').inputs[1].default_value,2))
im=bpy.data.images.load(str(proj/'Images'/'Stilt-0001.png'))
print(im.size[:])
im.scale(1152,648)
im.file_format="PNG"
im.filepath_raw=str(here/'controle-4K.png')
im.save()
