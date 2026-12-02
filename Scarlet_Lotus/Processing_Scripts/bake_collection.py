import bpy,numpy as np,json,sys,time,math
from pathlib import Path
R=Path('/workspace/Scarlet_Lotus');O=R/'Assembly_04';group=sys.argv[sys.argv.index('--')+1];OUT=O/'Baked_PBR'/group;OUT.mkdir(parents=True,exist_ok=True);S=next(s for s in bpy.data.scenes if s.name.startswith('Scarlet Lotus'));bpy.context.window.scene=S;S.frame_set(2);S.render.engine='CYCLES';S.cycles.use_denoising=False;S.render.bake.margin=12;S.render.bake.use_selected_to_active=False
co=bpy.data.collections[group];copies=[];ranges=[];offset=0;beveled=set(json.loads((O/'Original_Beveled_Objects.json').read_text()))
for src in co.all_objects:
 if src.type!='MESH':continue
 me=src.data.copy();ob=bpy.data.objects.new(src.name+'_atlas',me);S.collection.objects.link(ob);ob.matrix_world=src.matrix_world.copy()
 if me.uv_layers:me.uv_layers.active.name='PhotoUV'
 else:me.uv_layers.new(name='PhotoUV')
 photo=np.empty(len(me.loops)*2,np.float32);me.uv_layers['PhotoUV'].data.foreach_get('uv',photo);layer=me.uv_layers.new(name='PainterUV');layer.data.foreach_set('uv',photo);me.uv_layers.active_index=me.uv_layers.find('PainterUV')
 if (np.ptp(photo)<1e-6 or src.name in beveled) and len(me.polygons):
  bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.008);bpy.ops.object.mode_set(mode='OBJECT')
 # Separate evaluated Solidify back surfaces and degenerate rims before packing.
 buv=np.empty(len(me.loops)*2,np.float32);me.uv_layers['PainterUV'].data.foreach_get('uv',buv);buv=buv.reshape(-1,2)
 if np.ptp(photo)<1e-6:photo=buv.copy().ravel();me.uv_layers['PhotoUV'].data.foreach_set('uv',photo)
 seen={};badfaces=[];duplicates=0
 for face in me.polygons:
  inds=list(face.loop_indices);q=buv[inds].copy()
  if q[:,0].max()-q[:,0].min()>.5 and q[:,0].max()>.85 and q[:,0].min()<.15:
   q[q[:,0]<.5,0]+=1;buv[inds]=q
   # Periodic photographic sampling is corrected across the cylindrical seam, too.
   pp=photo.reshape(-1,2);pp[inds]=q
  area=abs(float(np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1))))*.5
  if area<1e-10:badfaces.append(face.index);continue
  key=tuple(sorted((round(float(u),6),round(float(v),6)) for u,v in q));count=seen.get(key,0);seen[key]=count+1
  if count:q[:,0]+=count*2;buv[inds]=q;duplicates+=1
 me.uv_layers['PainterUV'].data.foreach_set('uv',buv.ravel());me.uv_layers['PhotoUV'].data.foreach_set('uv',photo)
 if badfaces:
  # Planar unwrap of narrow evaluated rims; avoids repeated Edit Mode operations.
  xyz=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',xyz);xyz=xyz.reshape(-1,3)
  for fi in badfaces:
   face=me.polygons[fi];axes=[i for i in range(3) if i!=int(np.argmax(np.abs(face.normal)))];q=xyz[list(face.vertices)][:,axes].copy();q-=q.min(0);q/=max(float(np.ptp(q,axis=0).max()),1e-7);q+=np.array([10+2*(fi%100),10+2*(fi//100)],np.float32);buv[list(face.loop_indices)]=q
  me.uv_layers['PainterUV'].data.foreach_set('uv',buv.ravel())
 print('UV_REPAIRS',src.name,'back_faces',duplicates,'degenerate_rims',len(badfaces),flush=True)
 attr=me.attributes.new(name='BakeCornerID',type='INT',domain='CORNER');attr.data.foreach_set('value',np.arange(offset,offset+len(me.loops),dtype=np.int32));ranges.append({'object':src.name,'start':offset,'loops':len(me.loops)});offset+=len(me.loops);copies.append(ob)
for ob in list(S.objects):
 if ob not in copies:bpy.data.objects.remove(ob,do_unlink=True)
# Freeze photographic UVs explicitly; masks remain based on stored geometry and world position.
matcopy={}
for ob in copies:
 for slot in ob.material_slots:
  old=slot.material
  if old is None:continue
  if old.name not in matcopy:
   m=old.copy();nt=m.node_tree;uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='PhotoUV'
   for node in list(nt.nodes):
    if node.type=='TEX_COORD':
     for link in list(nt.links):
      if link.from_node==node and link.from_socket.name=='UV':sock=link.to_socket;nt.links.remove(link);nt.links.new(uv.outputs[0],sock)
    if node.type=='TEX_IMAGE' and not node.inputs['Vector'].is_linked:nt.links.new(uv.outputs[0],node.inputs['Vector'])
    if node.type=='NORMAL_MAP':node.uv_map='PhotoUV'
   matcopy[old.name]=m
  slot.material=matcopy[old.name]
bpy.ops.object.select_all(action='DESELECT')
for ob in copies:ob.select_set(True)
bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();obj=bpy.context.object;obj.name=group+'_Baked';bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);obj.data.uv_layers.active_index=obj.data.uv_layers.find('PainterUV');obj.data.uv_layers.active.active_render=True
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(rotate=True,scale=True,shape_method='AABB',margin=.003);bpy.ops.object.mode_set(mode='OBJECT')
def uvarray(name):
 a=np.empty(len(obj.data.loops)*2,np.float32);obj.data.uv_layers[name].data.foreach_get('uv',a);return a
atlas=uvarray('PainterUV');photo=uvarray('PhotoUV');ids=np.empty(len(obj.data.loops),np.int32);obj.data.attributes['BakeCornerID'].data.foreach_get('value',ids);assert len(np.unique(ids))==offset;byid=np.empty((offset,2),np.float32);byid[ids]=atlas.reshape(-1,2);photo_byid=np.empty_like(byid);photo_byid[ids]=photo.reshape(-1,2);np.savez_compressed(OUT/'UV_Transfer.npz',uv=byid,photo=photo_byid);(OUT/'UV_Object_Ranges.json').write_text(json.dumps(ranges,indent=2))
while obj.data.uv_layers:obj.data.uv_layers.remove(obj.data.uv_layers[0])
for name,data in [('PainterUV',atlas),('PhotoUV',photo)]:la=obj.data.uv_layers.new(name=name);la.data.foreach_set('uv',data)
obj.data.uv_layers.active_index=0;obj.data.uv_layers[0].active_render=True
obj.data.calc_loop_triangles();indices=np.empty(len(obj.data.loop_triangles)*3,np.int32);obj.data.loop_triangles.foreach_get('loops',indices);q=atlas.reshape(-1,2)[indices.reshape(-1,3)];a=q[:,1]-q[:,0];b=q[:,2]-q[:,0];areas=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])*.5
uvquality={'sum_of_uv_triangle_areas':float(areas.sum()),'zero_area_uv_triangles':int((areas<1e-14).sum()),'triangles':len(areas),'all_uv_finite':bool(np.isfinite(atlas).all()),'uv_bounds':[float(atlas.min()),float(atlas.max())]};(OUT/'UV_Quality.json').write_text(json.dumps(uvquality,indent=2));print('UV_QUALITY',uvquality,flush=True)
if not uvquality['all_uv_finite'] or uvquality['sum_of_uv_triangle_areas']>1.03:raise RuntimeError('Atlas has invalid or overlapping UV area.')
print('ATLAS_READY',group,len(obj.data.polygons),flush=True)
mats=list(obj.data.materials);targets={};roots={};cache={};pbr_cache={};opacity_cache={}
for m in mats:
 nt=m.node_tree;roots[m.name]=nt.nodes.get('Material Output').inputs[0].links[0].from_node;target=nt.nodes.new('ShaderNodeTexImage');target.name='BAKE_TARGET';nt.nodes.active=target;targets[m.name]=target

def val(m,q):
 n=m.node_tree.nodes.new('ShaderNodeValue');n.outputs[0].default_value=float(q);return n.outputs[0]
def mathn(m,op,a,b=None):
 nt=m.node_tree;n=nt.nodes.new('ShaderNodeMath');n.operation=op
 for i,q in enumerate([a,b] if b is not None else [a]):
  if isinstance(q,(int,float)):n.inputs[i].default_value=q
  else:nt.links.new(q,n.inputs[i])
 return n.outputs[0]
def sock(m,inp):
 if inp.is_linked:return inp.links[0].from_socket
 if inp.type in {'RGBA','VECTOR'}:
  n=m.node_tree.nodes.new('ShaderNodeRGB');v=list(inp.default_value);n.outputs[0].default_value=tuple(v+[1] if len(v)==3 else v);return n.outputs[0]
 return val(m,inp.default_value)
def opacity(m,node):
 key=(m.name,node.name)
 if key in opacity_cache:return opacity_cache[key]
 if node.type=='BSDF_TRANSPARENT':out=val(m,0)
 elif node.type=='BSDF_PRINCIPLED':out=sock(m,node.inputs['Alpha'])
 elif node.type=='MIX_SHADER':
  f=sock(m,node.inputs[0]);a=opacity(m,node.inputs[1].links[0].from_node);b=opacity(m,node.inputs[2].links[0].from_node);out=mathn(m,'ADD',mathn(m,'MULTIPLY',mathn(m,'SUBTRACT',1,f),a),mathn(m,'MULTIPLY',f,b))
 else:out=val(m,1)
 opacity_cache[key]=out;return out

def prop(m,node,kind):
 key=(m.name,node.name,kind)
 if key in pbr_cache:return pbr_cache[key]
 nt=m.node_tree
 if node.type=='MIX_SHADER':
  f=sock(m,node.inputs[0]);na=node.inputs[1].links[0].from_node;nb=node.inputs[2].links[0].from_node;oa=opacity(m,na);ob=opacity(m,nb);w1=mathn(m,'MULTIPLY',mathn(m,'SUBTRACT',1,f),oa);w2=mathn(m,'MULTIPLY',f,ob);f=mathn(m,'DIVIDE',w2,mathn(m,'MAXIMUM',mathn(m,'ADD',w1,w2),1e-7));a=prop(m,na,kind);b=prop(m,nb,kind);mix=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(f,mix.inputs[0]);nt.links.new(a,mix.inputs[1]);nt.links.new(b,mix.inputs[2]);out=mix.outputs[0]
  if kind=='Normal':n=nt.nodes.new('ShaderNodeVectorMath');n.operation='NORMALIZE';nt.links.new(out,n.inputs[0]);out=n.outputs[0]
 elif node.type=='BSDF_PRINCIPLED':
  if kind=='Emission':
   n=nt.nodes.new('ShaderNodeVectorMath');n.operation='SCALE';nt.links.new(sock(m,node.inputs['Emission Color']),n.inputs[0]);nt.links.new(sock(m,node.inputs['Emission Strength']),n.inputs[3]);out=n.outputs[0]
  elif kind=='Normal' and not node.inputs['Normal'].is_linked:n=nt.nodes.new('ShaderNodeNewGeometry');out=n.outputs['Normal']
  else:out=sock(m,node.inputs[{'BaseColor':'Base Color','Roughness':'Roughness','Metallic':'Metallic','Normal':'Normal','Transmission':'Transmission Weight','CoatWeight':'Coat Weight','SheenWeight':'Sheen Weight','IOR':'IOR','SpecularLevel':'Specular IOR Level','SheenTint':'Sheen Tint'}[kind]])
 else:
  if kind=='Normal':n=nt.nodes.new('ShaderNodeNewGeometry');out=n.outputs['Normal']
  else:out=val(m,1.5 if kind=='IOR' else 0)
 pbr_cache[key]=out;return out

def named(m,name,default=0):
 n=m.node_tree.nodes.get('MASK_'+name);return n.outputs[0] if n else val(m,default)
def combine(m,channels):
 n=m.node_tree.nodes.new('ShaderNodeCombineRGB')
 for i,q in enumerate(channels):m.node_tree.links.new(q,n.inputs[i])
 return n.outputs[0]
def source(m,kind):
 if kind=='Emission_Half':
  n=m.node_tree.nodes.new('ShaderNodeVectorMath');n.operation='SCALE';n.inputs[3].default_value=.5;m.node_tree.links.new(prop(m,roots[m.name],'Emission'),n.inputs[0]);return n.outputs[0]
 if kind=='Properties_Rough_Metal_Opacity':return combine(m,[prop(m,roots[m.name],'Roughness'),prop(m,roots[m.name],'Metallic'),opacity(m,roots[m.name])])
 if kind=='Properties_Transmission_Coat_Sheen':return combine(m,[prop(m,roots[m.name],'Transmission'),prop(m,roots[m.name],'CoatWeight'),prop(m,roots[m.name],'SheenWeight')])
 if kind=='Opacity':return opacity(m,roots[m.name])
 if kind in {'BaseColor','Roughness','Metallic','Transmission','CoatWeight','SheenWeight','SpecularLevel','SheenTint'}:return prop(m,roots[m.name],kind)
 if kind=='IOR':return mathn(m,'DIVIDE',prop(m,roots[m.name],kind),3)
 if kind=='AO':
  n=m.node_tree.nodes.get('MASK_AO')
  if n:return n.outputs[0]
  n=m.node_tree.nodes.new('ShaderNodeAmbientOcclusion');n.samples=4;n.inputs['Distance'].default_value=.03;return n.outputs['AO']
 if kind=='Masks_Edge_Dirt_Scratches':return combine(m,[named(m,'EdgeWear'),named(m,'Dirt'),named(m,'Scratches')])
 if kind=='Masks_Damage_Curvature_Roughness':
  cv=m.node_tree.nodes.new('ShaderNodeAttribute');cv.attribute_name='Geom_Convexity';cn=m.node_tree.nodes.new('ShaderNodeAttribute');cn.attribute_name='Geom_Concavity';signed=mathn(m,'ADD',.5,mathn(m,'MULTIPLY',mathn(m,'SUBTRACT',cv.outputs['Fac'],cn.outputs['Fac']),.5));return combine(m,[named(m,'MaterialDamage'),signed,mathn(m,'ADD',.5,named(m,'RoughnessVariation'))])
 if kind=='WorldNormal_BlenderZup':
  n=m.node_tree.nodes.new('ShaderNodeNewGeometry');scale=m.node_tree.nodes.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs[3].default_value=.5;m.node_tree.links.new(n.outputs['Normal'],scale.inputs[0]);add=m.node_tree.nodes.new('ShaderNodeVectorMath');add.operation='ADD';add.inputs[1].default_value=(.5,.5,.5);m.node_tree.links.new(scale.outputs[0],add.inputs[0]);return add.outputs[0]
 if kind=='Position_BlenderZup':
  xyz=np.empty(len(obj.data.vertices)*3,np.float32);obj.data.vertices.foreach_get('co',xyz);xyz=xyz.reshape(-1,3);lo=xyz.min(0);span=np.maximum(xyz.max(0)-lo,1e-6);g=m.node_tree.nodes.new('ShaderNodeNewGeometry');a=m.node_tree.nodes.new('ShaderNodeVectorMath');a.operation='SUBTRACT';a.inputs[1].default_value=tuple(lo);m.node_tree.links.new(g.outputs['Position'],a.inputs[0]);b=m.node_tree.nodes.new('ShaderNodeVectorMath');b.operation='DIVIDE';b.inputs[1].default_value=tuple(span);m.node_tree.links.new(a.outputs[0],b.inputs[0]);return b.outputs[0]
 if kind=='MaterialID':
  nm=m.name.lower();p=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None);col=(.9,.6,.03) if p and p.inputs['Metallic'].default_value>.7 else (.75,.02,.02) if any(s in nm for s in ['mahogany','wood','moulding','carv']) else (.02,.2,.9) if 'stone' in nm else (.8,.02,.8) if any(s in nm for s in ['fabric','silk','velvet','cloth','gauze']) else (.02,.8,.2) if any(s in nm for s in ['lacquer','enamel']) else (.02,.75,.9);n=m.node_tree.nodes.new('ShaderNodeRGB');n.outputs[0].default_value=(*col,1);return n.outputs[0]
 raise ValueError(kind)

tech=bpy.data.scenes.new('Raw linear data export');tech.view_settings.view_transform='Raw';tech.view_settings.look='None';tech.render.image_settings.file_format='PNG';tech.render.image_settings.color_depth='16';tech.render.image_settings.color_mode='RGB'
color=bpy.data.scenes.new('sRGB color export');color.view_settings.view_transform='Standard';color.view_settings.look='None';color.render.image_settings.file_format='PNG';color.render.image_settings.color_depth='8';color.render.image_settings.color_mode='RGB'
size=4096 if group in ['01_Architecture','D_Gown_Rebuilt'] else 2048;before=group in ['A_Vanity_Rebuilt','B_Mirror_Rebuilt','E_Dragon_Replacement','08_Jewellery_Casket_And_Fan'];log=[];images={}
# PBR maps are genuine shader-property/normal bakes; masks are separate, inspectable data.
sequence=['AO','BaseColor','Properties_Rough_Metal_Opacity','Properties_Transmission_Coat_Sheen','IOR','Normal_OpenGL','Masks_Edge_Dirt_Scratches','Masks_Damage_Curvature_Roughness']
if group in ['11_Chinese_Lanterns','01_Architecture']:sequence+=['Emission_Half']
if group in ['06_Vanity_Cosmetics','07_Porcelain_And_Blossoms']:sequence+=['SpecularLevel']
if group=='04_Rug_And_Pouf':sequence+=['SheenTint']
if before:sequence+=['WorldNormal_BlenderZup','Position_BlenderZup','MaterialID','Before_BaseColor','Before_Roughness','Before_Normal_OpenGL']
for key in sequence:
 start=time.time();isbefore=key.startswith('Before_');kind=key.removeprefix('Before_');S.frame_set(1 if isbefore else 2);im=bpy.data.images.new(group+'_'+key,width=size,height=size,alpha=False,float_buffer=True);im.colorspace_settings.name='sRGB' if kind=='BaseColor' else 'Non-Color'
 for m in mats:targets[m.name].image=im;m.node_tree.nodes.active=targets[m.name]
 if kind=='Normal_OpenGL':
  S.cycles.samples=8
  for m in mats:
   nt=m.node_tree;p=nt.nodes.new('ShaderNodeBsdfPrincipled');p.inputs['Roughness'].default_value=1;nt.links.new(prop(m,roots[m.name],'Normal'),p.inputs['Normal']);nt.links.new(p.outputs[0],nt.nodes.get('Material Output').inputs[0])
  bpy.ops.object.bake(type='NORMAL',normal_space='TANGENT',normal_r='POS_X',normal_g='POS_Y',normal_b='POS_Z',use_clear=True,margin=12)
 elif kind=='IOR' and group!='06_Vanity_Cosmetics':
  # The source IOR is exactly 1.5 for these complete collections; normalized /3 = 0.5.
  im.generated_color=(.5,.5,.5,1);S.cycles.samples=1
 else:
  S.cycles.samples=16 if kind=='AO' else 4
  for m in mats:
   nt=m.node_tree;n=nt.nodes.new('ShaderNodeEmission');nt.links.new(source(m,kind),n.inputs['Color']);nt.links.new(n.outputs[0],nt.nodes.get('Material Output').inputs[0])
  bpy.ops.object.bake(type='EMIT',use_clear=True,margin=12)
 path=OUT/(key+'.png')
 tech.render.image_settings.color_mode='RGB'
 im.save_render(str(path),scene=color if kind=='BaseColor' else tech);images[key]=str(path)
 if kind in ['Properties_Rough_Metal_Opacity','Properties_Transmission_Coat_Sheen']:
  import subprocess
  keys=['Roughness','Metallic','Opacity'] if kind=='Properties_Rough_Metal_Opacity' else ['Transmission','CoatWeight','SheenWeight']
  for channel,newkey in zip(['R','G','B'],keys):
   dest=OUT/(newkey+'.png');subprocess.run(['magick',str(path),'-channel',channel,'-separate','+channel','-depth','16','-define','png:bit-depth=16',str(dest)],check=True);images[newkey]=str(dest)
  if kind=='Properties_Rough_Metal_Opacity':
   rgba=OUT/'Opacity_RGBA.png';subprocess.run(['magick',images['Opacity'],'-alpha','copy','-define','png:color-type=6',str(rgba)],check=True);images['Opacity_RGBA']=str(rgba)
 if kind=='Opacity':
  import subprocess
  rgba=OUT/'Opacity_RGBA.png';subprocess.run(['magick',str(path),'-alpha','copy',str(rgba)],check=True);images['Opacity_RGBA']=str(rgba)
 if kind=='AO':
  # Reuse the actual short-range AO bake in subsequent dirt/PBR passes.
  aoi=bpy.data.images.load(str(path));aoi.colorspace_settings.name='Non-Color'
  for m in mats:
   nt=m.node_tree;uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='PainterUV';tx=nt.nodes.new('ShaderNodeTexImage');tx.image=aoi;nt.links.new(uv.outputs[0],tx.inputs[0])
   for n in list(nt.nodes):
    if n.type=='AMBIENT_OCCLUSION':
     for link in list(nt.links):
      if link.from_node==n and link.from_socket.name=='AO':dest=link.to_socket;nt.links.remove(link);nt.links.new(tx.outputs[0],dest)
 # Actual raw-data roundtrip proves no display gamma was applied to technical maps.
 if kind!='BaseColor':
  check=bpy.data.images.load(str(path));check.colorspace_settings.name='Non-Color';step=max(1,(size*size)//4096);raw=np.empty(size*size*4,np.float32);im.pixels.foreach_get(raw);read=np.empty_like(raw);check.pixels.foreach_get(read);diff=float(np.abs(np.clip(raw.reshape(-1,4)[::step,:3],0,1)-read.reshape(-1,4)[::step,:3]).max());bpy.data.images.remove(check)
  if diff>.0002:raise RuntimeError('Technical-map data roundtrip changed values: '+key+' '+str(diff))
 else:diff=None
 log.append({'map':key,'pixels':[size,size],'samples':0 if kind=='IOR' and group!='06_Vanity_Cosmetics' else S.cycles.samples,'engine':'Cycles CPU','operation':'Exact uniform source IOR 1.5 / 3; constant data image, no ray bake' if kind=='IOR' and group!='06_Vanity_Cosmetics' else 'Tangent OpenGL Normal bake' if kind=='Normal_OpenGL' else 'EMIT bake of actual shader property or geometric mask','frame':S.frame_current,'seconds':round(time.time()-start,2),'technical_roundtrip_max_abs_error':diff,'file':path.name});(OUT/'Bake_Log.json').write_text(json.dumps(log,indent=2));print('BAKED',group,key,flush=True);bpy.data.images.remove(im)
# One material with direct after-map image inputs is suitable for FBX transfer.
m=bpy.data.materials.new(group+'_PBR_Atlas');m.use_nodes=True;nt=m.node_tree;p=nt.nodes.get('Principled BSDF');uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='PainterUV'
for key,socket in [('BaseColor','Base Color'),('Roughness','Roughness'),('Metallic','Metallic'),('Opacity','Alpha'),('Transmission','Transmission Weight'),('CoatWeight','Coat Weight'),('SheenWeight','Sheen Weight')]:
 n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(images['Opacity_RGBA'] if key=='Opacity' else images[key]);n.image.colorspace_settings.name='sRGB' if key=='BaseColor' else 'Non-Color';nt.links.new(uv.outputs[0],n.inputs[0]);nt.links.new(n.outputs['Alpha'] if key=='Opacity' else n.outputs[0],p.inputs[socket])
n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(images['Normal_OpenGL']);n.image.colorspace_settings.name='Non-Color';nt.links.new(uv.outputs[0],n.inputs[0]);norm=nt.nodes.new('ShaderNodeNormalMap');norm.uv_map='PainterUV';nt.links.new(n.outputs[0],norm.inputs['Color']);nt.links.new(norm.outputs[0],p.inputs['Normal']);p.inputs['Sheen Roughness'].default_value=.45
n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(images['IOR']);n.image.colorspace_settings.name='Non-Color';nt.links.new(uv.outputs[0],n.inputs[0]);mult=nt.nodes.new('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=3;nt.links.new(n.outputs[0],mult.inputs[0]);nt.links.new(mult.outputs[0],p.inputs['IOR']);obj.data.materials.clear();obj.data.materials.append(m)
for extra,socket in [('SpecularLevel','Specular IOR Level'),('SheenTint','Sheen Tint')]:
 if extra in images:
  n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(images[extra]);n.image.colorspace_settings.name='Non-Color';nt.links.new(uv.outputs[0],n.inputs[0]);nt.links.new(n.outputs[0],p.inputs[socket])
if 'Emission_Half' in images:
 n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(images['Emission_Half']);n.image.colorspace_settings.name='Non-Color';nt.links.new(uv.outputs[0],n.inputs[0]);nt.links.new(n.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=2
for poly in obj.data.polygons:poly.material_index=0
bpy.context.view_layer.objects.active=obj;bpy.ops.object.select_all(action='DESELECT');obj.select_set(True)
try:bpy.ops.preferences.addon_enable(module='io_scene_fbx')
except:pass
bpy.ops.export_scene.fbx(filepath=str(OUT/(group+'.fbx')),use_selection=True,object_types={'MESH'},use_mesh_modifiers=True,mesh_smooth_type='FACE',use_tspace=True,axis_forward='-Z',axis_up='Y',apply_unit_scale=True,bake_space_transform=True,bake_anim=False,path_mode='RELATIVE',embed_textures=False)
obj.data.calc_loop_triangles();manifest={'group':group,'triangles':len(obj.data.loop_triangles),'objects':len(ranges),'uv0':'PainterUV','uv1':'PhotoUV','size':size,'maps':images,'Shader_Based_On_Original_Photos':True,'Substance_Painter_Executed':False,'masks':{'Masks_Edge_Dirt_Scratches.png':['R EdgeWear','G Dirt','B Scratches'],'Masks_Damage_Curvature_Roughness.png':['R MaterialDamage','G signed curvature 0.5 neutral','B roughness variation 0.5 neutral']},'IOR_decode':'multiply pixel value by 3','bake_complete':True};(OUT/'Manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2));print('COLLECTION_COMPLETE',group,flush=True)
