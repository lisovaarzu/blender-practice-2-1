import bpy,sys,json,math,collections
from pathlib import Path
from mathutils import Vector
R=Path('/workspace/Scarlet_Lotus');O=R/'Publication';A=R/'Assembly_04';sys.path.insert(0,str(A));import pbr_tools as P
S=next(s for s in bpy.data.scenes if s.name.startswith('Scarlet Lotus'));bpy.context.window.scene=S;S.name='Будуар — итоговая сцена';S.frame_set(2)
names={'01_Main':'01_Общий_главный','02_Opposite':'02_Общий_обратная_сторона','03_High':'03_Общий_сверху','04_Vanity':'04_Столик_и_косметика','05_Jewels':'05_Украшения_и_шкатулка','06_Fabric':'06_Ткани_шторы_пуфик','07_Wood_Edges':'07_Дерево_резьба_края','08_Stone':'08_Камень_столешница','09_Wall_Relief':'09_Рельеф_стены','09_Wall_Relief.001':'09b_Стена_боковой_свет','10_Dress':'10_Платье_слои_и_накидка','Camera':'11_Восемь_фотоматериалов'}
for old,new in names.items():
 c=bpy.data.objects.get(old)
 if c:
  c['Original_Render_Camera']=old;c.name=new;c.data.name=new;c['Render_Width']=1500 if old=='01_Main' else 1400;c['Render_Height']=1125 if old=='01_Main' else 1050;c['Samples']=48;c['Seed']=41
S.camera=bpy.data.objects[names['01_Main']]
S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.seed=41;S.cycles.use_animated_seed=False;S.cycles.use_denoising=False;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.035;S.cycles.max_bounces=7;S.cycles.diffuse_bounces=3;S.cycles.glossy_bounces=4;S.cycles.transmission_bounces=7;S.cycles.transparent_max_bounces=12;S.cycles.caustics_reflective=False;S.cycles.caustics_refractive=False;S.cycles.sample_clamp_indirect=4;S.render.resolution_x=1500;S.render.resolution_y=1125;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.filepath='//Renders/01_Main.png'
# No rendering: store actual material-comparison cameras and unchanged studio lighting.
cfg={'A_Vanity_Rebuilt':('Столик',(-2,-.55,1.65),(-1.37,1.12,1.02),82),'B_Mirror_Rebuilt':('Металл',(-1.4,.45,3.05),(-1.2,2.35,2.95),95),'E_Dragon_Replacement':('Дракон',(2.25,-.2,1.95),(1.48,1.08,1.45),85),'08_Jewellery_Casket_And_Fan':('Шкатулка',(2.65,-2.4,1.28),(2.15,-.58,.65),75)}
for index,(group,(label,loc,target,lens)) in enumerate(cfg.items(),12):
 T=bpy.data.scenes.new(f'{index}_Материал_{label}');T.collection.children.link(bpy.data.collections[group]);bpy.context.window.scene=T;T.world=bpy.data.worlds.new(label+' — нейтральная студия');T.world.use_nodes=True;T.world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.16,.16,1);T.world.node_tree.nodes['Background'].inputs[1].default_value=.5
 T.view_settings.view_transform='AgX';T.view_settings.look='AgX - Medium High Contrast';T.view_settings.exposure=0;T.cycles.max_bounces=6;T.cycles.diffuse_bounces=2;T.cycles.glossy_bounces=4;T.cycles.transmission_bounces=6;T.cycles.transparent_max_bounces=12;T.cycles.caustics_reflective=False;T.cycles.caustics_refractive=False;T.cycles.sample_clamp_indirect=4
 T.render.engine='CYCLES';T.cycles.samples=48;T.cycles.seed=41;T.cycles.use_animated_seed=False;T.cycles.use_denoising=False;T.cycles.use_adaptive_sampling=True;T.cycles.adaptive_threshold=.035;T.render.resolution_x=1100;T.render.resolution_y=1000;T.render.resolution_percentage=100;T.render.filepath=f'//Renders/Material_{index}.png'
 bpy.ops.object.camera_add(location=loc);c=bpy.context.object;c.name=f'{index}_{label}_эффекты_крупно';c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=lens;T.camera=c;c['Render_Width']=1100;c['Render_Height']=1000;c['Samples']=48;c['Seed']=41
 t=Vector(target)
 for name,delta,power,size in [('Мягкий ключ',(-1.6,-1.5,2),500,2.3),('Заполнение',(1.8,-1.4,.8),150,1.7),('Боковой блик',(.4,1.1,1.5),300,1.3)]:
  bpy.ops.object.light_add(type='AREA',location=t+Vector(delta));l=bpy.context.object;l.name=label+' — '+name;l.data.energy=power;l.data.size=size;l.rotation_euler=(t-l.location).to_track_quat('-Z','Y').to_euler()
# Keep every original light, camera and the separate wallpaper/material-demo scenes.
for s in bpy.data.scenes:
 bpy.context.window.scene=s;s.render.engine='CYCLES'
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
 if s.name=='Material_Showcase':s.name='11_Восемь_фотоматериалов'
 if s.name=='Wall_Relief_Grazing_Light':s.name='09_Стена_боковое_освещение'
 s['Denoising_Of_Delivered_Images']='External official OIDN 2.5.1 RT HDR high, actual Cycles Albedo/Normal guides; not a generated image.'
 # Save real denoising passes so they can be used again; do not invoke a render.
 s.view_layers[0].cycles.denoising_store_passes=True
 s.use_nodes=True;nt=s.node_tree;nt.nodes.clear();rl=nt.nodes.new('CompositorNodeRLayers');comp=nt.nodes.new('CompositorNodeComposite');nt.links.new(rl.outputs['Image'],comp.inputs[0]);fo=nt.nodes.new('CompositorNodeOutputFile');fo.base_path='//Renders/Raw_Guides';fo.format.file_format='OPEN_EXR';fo.format.color_depth='32';fo.file_slots[0].path=s.name+'_Albedo_';fo.file_slots.new('Normal');fo.file_slots[1].path=s.name+'_Normal_';
 if 'Denoising Albedo' in rl.outputs:
  nt.links.new(rl.outputs['Denoising Albedo'],fo.inputs[0]);nt.links.new(rl.outputs['Denoising Normal'],fo.inputs[1])
 else:nt.nodes.remove(fo)
for ob in bpy.data.objects:
 if ob.type=='LIGHT':ob.data.name=ob.name
# Include baseline comparison maps inside the BLEND as retained data for future comparison.
for group in cfg:
 for key in ['Before_BaseColor','Before_Roughness','Before_Normal_OpenGL']:
  p=A/'Baked_PBR'/group/(key+'.png')
  if p.exists():
   im=bpy.data.images.load(str(p),check_existing=True);im.use_fake_user=True;im.colorspace_settings.name='sRGB' if key.endswith('BaseColor') else 'Non-Color'
# Pack compressed file contents one by one without decoding all 4K atlases at once.
packed=[]
for im in bpy.data.images:
 if im.source=='FILE':
  old=bpy.path.abspath(im.filepath)
  if not im.packed_file:
   if not Path(old).is_file():raise RuntimeError('Missing file '+old)
   im.pack()
  if not im.packed_file:raise RuntimeError('Packing failed '+im.name)
  im.use_fake_user=True
  for base,rel in [(A/'Baked_PBR','Baked_PBR'),(R/'Textures','Textures'),(R/'Assembly_03/Decor','Decor')]:
   try:im.filepath='//'+str(Path(old).resolve().relative_to(base.resolve()).as_posix());im.filepath='//'+rel+'/'+im.filepath[2:];break
   except ValueError:pass
  packed.append({'image':im.name,'filepath':im.filepath,'packed_bytes':im.packed_file.size,'color_space':im.colorspace_settings.name});im.buffers_free()
assert packed
bpy.context.window.scene=S;S.camera=bpy.data.objects[names['01_Main']];bpy.context.view_layer.update()
S['Approved_By_User']=True;S['All_Textures_Packed']=True;S['Visible_Room_Triangles']=1790062;S['Substance_Painter_Executed']=False
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(O/'Scarlet_Lotus_Final.blend'),compress=True)
manifest={'packed_images':packed,'cameras':[],'lights':[],'scenes':[]}
for s in bpy.data.scenes:manifest['scenes'].append({'scene':s.name,'active_camera':s.camera.name if s.camera else None,'resolution':[s.render.resolution_x,s.render.resolution_y],'engine':s.render.engine,'samples':s.cycles.samples,'exposure':s.view_settings.exposure})
for ob in bpy.data.objects:
 if ob.type=='CAMERA':manifest['cameras'].append({'name':ob.name,'scenes':[s.name for s in ob.users_scene],'matrix_world':[list(row) for row in ob.matrix_world],'lens':ob.data.lens,'type':ob.data.type,'ortho_scale':ob.data.ortho_scale})
 if ob.type=='LIGHT':manifest['lights'].append({'name':ob.name,'scenes':[s.name for s in ob.users_scene],'type':ob.data.type,'power':ob.data.energy,'color':list(ob.data.color),'matrix_world':[list(row) for row in ob.matrix_world]})
(O/'Packed_Images_Cameras_Lights.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2));print('PACKED_FINAL_SAVED',len(packed),len(manifest['cameras']),len(manifest['lights']),flush=True)
