"""Optional: replace the four finished maps after a real Painter verification pass; no UV or painting redo."""
import bpy
from pathlib import Path
ROOT=Path(bpy.path.abspath('//'));SUB=ROOT/'Substance_Finished'
if not SUB.exists():SUB=ROOT.parent/'Substance_Finished'
aliases={'Vanity':'A_Vanity_Rebuilt','Dragon':'E_Dragon_Replacement','Casket':'08_Jewellery_Casket_And_Fan'};tokens={'BaseColor':['basecolor','base_color','base color'],'Roughness':['roughness'],'Metallic':['metallic'],'Normal_OpenGL':['normal_opengl','normal_open_gl','normal']};todo=[]
for alias,group in aliases.items():
 folder=SUB/'Painted_Exports'/alias
 if not folder.exists() or not list(folder.iterdir()):continue
 maps={}
 for key,words in tokens.items():
  maps[key]=next((f for word in words for f in folder.iterdir() if f.suffix.lower() in ['.png','.tga','.tif','.tiff','.exr'] and word in f.stem.lower()),None)
 if any(f is None for f in maps.values()):raise RuntimeError(alias+': four exported maps required before any materials are changed.')
 mats=[m for m in bpy.data.materials if m.get('PBR_Group')==group and all(m.node_tree.nodes.get('Map_'+key) for key in tokens)]
 if not mats:raise RuntimeError('Open Scarlet_Lotus_Final.blend first; no finished atlas found for '+alias)
 todo.append((mats,maps))
if not todo:raise RuntimeError('No optional Painter exports found in '+str(SUB/'Painted_Exports'))
for mats,maps in todo:
 for m in mats:
  for key,file in maps.items():
   im=bpy.data.images.load(str(file),check_existing=True);im.colorspace_settings.name='sRGB' if key=='BaseColor' else 'Non-Color';m.node_tree.nodes['Map_'+key].image=im
print('Optional Painter maps assigned. Finished UVs, geometry and auxiliary baked channels were retained.')
