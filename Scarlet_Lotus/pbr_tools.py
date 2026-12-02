import bpy,numpy as np,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
CHANNELS={'BaseColor':'Base Color','Roughness':'Roughness','Metallic':'Metallic','Opacity':'Alpha','Transmission':'Transmission Weight','CoatWeight':'Coat Weight','SheenWeight':'Sheen Weight'}
def material(group,before=False,root=ROOT):
 folder=root/'Baked_PBR'/group;name=group+('_Before_Atlas' if before else '_PBR_Atlas');m=bpy.data.materials.get(name)
 if m and m.use_nodes and m.node_tree.nodes.get('Map_BaseColor') and m.node_tree.nodes.get('Map_Normal_OpenGL'):return m
 if m:m.name=name+'_Native_FBX'
 m=bpy.data.materials.new(name);m.use_nodes=True;m['PBR_Group']=group;m['Maps_Are_Baked']=True;uniform_path=root/'Uniform_Material_Channels.json';uniform=json.loads(uniform_path.read_text()).get(group,{}).get('channels',{}) if uniform_path.exists() else {};nt=m.node_tree;p=nt.nodes.get('Principled BSDF');uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='PainterUV'
 def tex(key):
  file=('Before_' if before and key in ['BaseColor','Roughness','Normal_OpenGL'] and (folder/('Before_'+key+'.png')).exists() else '')+key+'.png'
  if key=='Opacity' and (folder/'Opacity_RGBA.png').exists():file='Opacity_RGBA.png'
  im=bpy.data.images.load(str(folder/file),check_existing=True);im.colorspace_settings.name='sRGB' if key=='BaseColor' else 'Non-Color';n=nt.nodes.new('ShaderNodeTexImage');n.name='Map_'+key;n.image=im;nt.links.new(uv.outputs[0],n.inputs[0]);return n
 for key,socket in CHANNELS.items():
  if uniform.get(key) is not None:p.inputs[socket].default_value=uniform[key];continue
  n=tex(key);nt.links.new(n.outputs['Alpha'] if key=='Opacity' else n.outputs[0],p.inputs[socket])
 n=tex('Normal_OpenGL');nm=nt.nodes.new('ShaderNodeNormalMap');nm.uv_map='PainterUV';nt.links.new(n.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],p.inputs['Normal']);p.inputs['Sheen Roughness'].default_value=.45
 if uniform.get('IOR') is not None:p.inputs['IOR'].default_value=uniform['IOR']
 else:
  n=tex('IOR');mult=nt.nodes.new('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=3;nt.links.new(n.outputs[0],mult.inputs[0]);nt.links.new(mult.outputs[0],p.inputs['IOR'])
 for extra,socket in [('SpecularLevel','Specular IOR Level'),('SheenTint','Sheen Tint')]:
  if uniform.get(extra) is not None:p.inputs[socket].default_value=uniform[extra];continue
  if (folder/(extra+'.png')).exists():
   im=bpy.data.images.load(str(folder/(extra+'.png')),check_existing=True);im.colorspace_settings.name='Non-Color';n=nt.nodes.new('ShaderNodeTexImage');n.name='Map_'+extra;n.image=im;nt.links.new(uv.outputs[0],n.inputs[0]);nt.links.new(n.outputs[0],p.inputs[socket])
 if (folder/'Emission_Half.png').exists():
  im=bpy.data.images.load(str(folder/'Emission_Half.png'),check_existing=True);im.colorspace_settings.name='Non-Color';n=nt.nodes.new('ShaderNodeTexImage');n.image=im;nt.links.new(uv.outputs[0],n.inputs[0]);nt.links.new(n.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=2
 return m

def apply_to_originals(group,before=False,root=ROOT):
 folder=root/'Baked_PBR'/group;ranges=json.loads((folder/'UV_Object_Ranges.json').read_text());transfer=np.load(folder/'UV_Transfer.npz');data=transfer['uv'];mat=material(group,before,root)
 for r in ranges:
  ob=bpy.data.objects[r['object']];me=ob.data
  if len(me.loops)!=r['loops']:raise RuntimeError('Source topology mismatch: '+ob.name)
  if me.uv_layers:
   old=me.uv_layers.get('PhotoUV') or me.uv_layers.active;photo=np.empty(len(me.loops)*2,np.float32);old.data.foreach_get('uv',photo)
  else:photo=np.zeros(len(me.loops)*2,np.float32)
  if 'photo' in transfer:photo=transfer['photo'][r['start']:r['start']+r['loops']].ravel()
  while me.uv_layers:me.uv_layers.remove(me.uv_layers[0])
  uv=me.uv_layers.new(name='PainterUV');uv.data.foreach_set('uv',data[r['start']:r['start']+r['loops']].ravel());uv=me.uv_layers.new(name='PhotoUV');uv.data.foreach_set('uv',photo);me.uv_layers.active_index=0;me.uv_layers[0].active_render=True;me.materials.clear();me.materials.append(mat)
  for p in me.polygons:p.material_index=0
  ob['PBR_Group']=group
 return [bpy.data.objects[r['object']] for r in ranges]

def bind_imported(objects,root=ROOT):
 groups=[p.name for p in (root/'Baked_PBR').iterdir() if (p/'Manifest.json').exists()];records=[]
 for ob in objects:
  if ob.type!='MESH':continue
  group=ob.get('PBR_Group') or next((g for g in groups if any(m and m.name.startswith(g+'_PBR_Atlas') for m in ob.data.materials)),None)
  if not group:raise RuntimeError('Unknown atlas material on imported mesh: '+ob.name)
  native=[]
  for mat in ob.data.materials:
   if mat and mat.use_nodes:native.extend(n.image.filepath for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image)
  mat=material(group,False,root);ob.data.materials.clear();ob.data.materials.append(mat)
  for p in ob.data.polygons:p.material_index=0
  records.append({'object':ob.name,'group':group,'native_imported_texture_paths':native,'finished_atlas_auto_bound':True,'uv0':ob.data.uv_layers[0].name if ob.data.uv_layers else None})
 return records
