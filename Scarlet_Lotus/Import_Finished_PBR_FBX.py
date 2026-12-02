"""Import the finished review FBX and reconnect the supplied baked maps automatically. No painting required."""
import bpy,sys
from pathlib import Path
try:ROOT=Path(__file__).resolve().parent
except:ROOT=Path(bpy.path.abspath('//'))
if not (ROOT/'Baked_PBR').exists():ROOT=Path(bpy.path.abspath('//'))
if not (ROOT/'Baked_PBR').exists():raise RuntimeError('Place this script beside Baked_PBR and Scarlet_Lotus_Final.fbx.')
sys.path.insert(0,str(ROOT));import pbr_tools
before=set(bpy.data.objects)
try:bpy.ops.preferences.addon_enable(module='io_scene_fbx')
except:pass
bpy.ops.import_scene.fbx(filepath=str(ROOT/'Scarlet_Lotus_Final.fbx'),use_custom_props=True)
objects=[o for o in bpy.data.objects if o not in before];records=pbr_tools.bind_imported(objects,root=ROOT)
print('Finished baked PBR maps assigned automatically to',len(records),'meshes. No procedural wear graph is needed.')
