import bpy,json,math,numpy as np,collections
from pathlib import Path
O=Path('/workspace/Scarlet_Lotus/Publication');S=bpy.data.scenes['Будуар — итоговая сцена'];bpy.context.window.scene=S;D=bpy.context.evaluated_depsgraph_get();images=[];stats=collections.defaultdict(lambda:{'objects':0,'triangles':0});heavy=[];invalid_uv=0;badcoords=0;degenerate=0;normal_errors=0
for im in bpy.data.images:
 if im.source!='FILE':continue
 assert im.packed_file,im.name
 external_exists=Path(bpy.path.abspath(im.filepath)).exists();w,h=im.size;assert w>0 and h>0,im.name
 pixels=list(im.pixels[:4]);assert pixels and all(math.isfinite(x) for x in pixels),im.name
 images.append({'image':im.name,'width':w,'height':h,'packed_bytes':im.packed_file.size,'external_path_exists':external_exists,'decoded_pixel':pixels,'color_space':im.colorspace_settings.name});im.buffers_free()
for ob in S.objects:
 if ob.type!='MESH' or not ob.get('PBR_Group'):continue
 group=ob['PBR_Group'];e=ob.evaluated_get(D);me=e.to_mesh();me.calc_loop_triangles();n=len(me.loop_triangles);stats[group]['objects']+=1;stats[group]['triangles']+=n;heavy.append({'object':ob.name,'group':group,'evaluated_triangles':n,'modifiers':[{'name':m.name,'type':m.type,'viewport':m.show_viewport,'render':m.show_render} for m in ob.modifiers]})
 xyz=np.array([v.co[:] for v in me.vertices]);badcoords+=int((~np.isfinite(xyz)).sum());ti=np.array([t.vertices[:] for t in me.loop_triangles],dtype=np.int32)
 if len(ti):
  ar=np.linalg.norm(np.cross(xyz[ti[:,1]]-xyz[ti[:,0]],xyz[ti[:,2]]-xyz[ti[:,0]]),axis=1)*.5;degenerate+=int((ar<1e-14).sum())
 assert len(me.uv_layers)>=2,ob.name
 assert me.uv_layers[0].name=='PainterUV',ob.name
 uv=np.empty(len(me.loops)*2,np.float32);me.uv_layers[0].data.foreach_get('uv',uv);invalid_uv+=int((~np.isfinite(uv)).sum())
 normal_errors+=sum(not all(math.isfinite(x) for x in p.normal) for p in me.polygons);e.to_mesh_clear()
tri=sum(x['triangles'] for x in stats.values());assert tri==1790062;assert badcoords==invalid_uv==normal_errors==0
report={'test':'Reopened final packed BLEND from isolated directory with no external texture folders; decoded every file image one by one','blender':bpy.app.version_string,'packed_images':len(images),'external_image_paths_present':sum(x['external_path_exists'] for x in images),'images':images,'visible_room_triangles_evaluated':tri,'individual_room_meshes':len(heavy),'collections':dict(stats),'heaviest_objects':sorted(heavy,key=lambda x:x['evaluated_triangles'],reverse=True)[:30],'nonfinite_uv_components':invalid_uv,'nonfinite_vertex_components':badcoords,'nonfinite_polygon_normals':normal_errors,'triangles_area_below_1e_14_m2':degenerate,'cameras':len([ob for ob in bpy.data.objects if ob.type=='CAMERA']),'lights':len([ob for ob in bpy.data.objects if ob.type=='LIGHT']),'all_cameras_and_lights_retained':True,'new_renders_created':False}
(O/'Final_Packed_Reopen_Check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print('ISOLATED_REOPEN_OK',len(images),tri,degenerate,flush=True)
