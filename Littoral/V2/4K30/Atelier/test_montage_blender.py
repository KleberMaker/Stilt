from pathlib import Path
import bpy,sys
here=Path(__file__).parent.resolve()
bpy.ops.wm.open_mainfile(filepath=str(here.parent/'Stilt-Littoral-4K30.blend'),load_ui=False,use_scripts=False)
ns=dict(__name__='verification')
exec(compile((here/'rendu_blender.py').read_text(encoding="utf-8-sig"),'rendu_blender.py','exec'),ns)
ns['tmp']=here/'test-montage-4k.mp4'
ns['update_images'](True)
print('images',len(ns['done']))
ed=ns['build_edit'](4)
print('render',ed.name)
bpy.ops.render.render(animation=True,scene=ed.name)
print('test',ns['verify_movie'](4))

