import bpy,numpy as np,json,math
from pathlib import Path
from mathutils import Matrix
R=Path('/workspace/Scarlet_Lotus');O=R/'Assembly_04';S=next(s for s in bpy.data.scenes if s.name.startswith('Scarlet Lotus'));bpy.context.window.scene=S;S.frame_set(2);bpy.context.view_layer.update();D=bpy.context.evaluated_depsgraph_get();records=[]
# Preserve the previous editable file; this is a separate, evaluated baking source.
for o in list(S.objects):
 if o.type not in {'MESH','CURVE'} or o.name=='External neutral ground':continue
 e=o.evaluated_get(D);me=e.to_mesh().copy();M=e.matrix_world.copy();e.to_mesh_clear();me.transform(M);me.update()
 if o.type=='MESH':o.data=me;o.matrix_world=Matrix.Identity(4);o.modifiers.clear()
 else:
  old=o;new=bpy.data.objects.new(o.name+'_evaluated',me)
  for c in list(o.users_collection):c.objects.link(new)
  name=o.name;bpy.data.objects.remove(old,do_unlink=True);new.name=name;o=new
 n=len(me.vertices)
 if not n or not len(me.edges):continue
 xyz=np.empty(n*3,np.float32);normal=np.empty(n*3,np.float32);ev=np.empty(len(me.edges)*2,np.int32);me.vertices.foreach_get('co',xyz);me.vertices.foreach_get('normal',normal);me.edges.foreach_get('vertices',ev);xyz=xyz.reshape(-1,3);normal=normal.reshape(-1,3);ev=ev.reshape(-1,2);a,b=ev[:,0],ev[:,1];v=xyz[b]-xyz[a];l2=(v*v).sum(1);valid=l2>1e-12;a,b,v,l2=a[valid],b[valid],v[valid],l2[valid]
 cv=np.zeros(n);cnt=np.zeros(n);va=np.clip(-2*(v*normal[a]).sum(1)/l2,-20000,20000);vb=np.clip(2*(v*normal[b]).sum(1)/l2,-20000,20000);np.add.at(cv,a,va);np.add.at(cv,b,vb);np.add.at(cnt,a,1);np.add.at(cnt,b,1);cv/=np.maximum(cnt,1)
 near=np.zeros(n);np.add.at(near,a,cv[b]);np.add.at(near,b,cv[a]);cv=.75*cv+.25*near/np.maximum(cnt,1)
 def normalized(v):
  pos=v[v>.1]
  if not len(pos):return np.zeros(n,dtype=np.float32),[4,16]
  lo=max(4,float(np.quantile(pos,.50))*.5);hi=max(lo+12,float(np.quantile(pos,.98)));q=np.clip((v-lo)/(hi-lo),0,1);return (q*q*(3-2*q)).astype(np.float32),[lo,hi]
 convex,cp=normalized(cv);concave,cn=normalized(-cv)
 for name,data in [('Geom_Convexity',convex),('Geom_Concavity',concave)]:
  attr=me.attributes.get(name) or me.attributes.new(name=name,type='FLOAT',domain='POINT');attr.data.foreach_set('value',data)
 records.append({'object':o.name,'vertices':n,'convex_curvature_thresholds_per_m':cp,'concave_curvature_thresholds_per_m':cn,'convex_fraction':float((convex>.05).mean()),'concave_fraction':float((concave>.05).mean())})
print('GEOMETRIC_CURVATURE_READY',len(records),flush=True)
# All supported hard surfaces receive geometric masks, not just five shared materials.
materials=set(m for o in S.objects if o.type=='MESH' for m in o.data.materials if m and m.use_nodes);ops=[]
for m in materials:
 nt=m.node_tree;p=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
 if not p:continue
 name=m.name.lower();kind='metal' if p.inputs['Metallic'].default_value>.7 and 'mirror' not in name and 'silver' not in name else 'wood' if any(t in name for t in ['mahogany','wood','moulding','recessed carving','brush shaft']) else 'lacquer' if any(t in name for t in ['lacquer','enamel','garnet cabochon']) and p.inputs['Transmission Weight'].default_value<.1 else 'stone' if 'stone' in name else None
 if not kind:continue
 # Disable the previous graph explicitly, retaining its original photographic inputs.
 if nt.animation_data:nt.animation_data_clear()
 for n0 in nt.nodes:
  if n0.name=='Wear_Amount':n0.name='Previous_Wear_Disabled';n0.outputs[0].default_value=0
 def mathn(op,a,b=None):
  n=nt.nodes.new('ShaderNodeMath');n.operation=op
  for i,q in enumerate([a,b] if b is not None else [a]):
   if isinstance(q,(int,float)):n.inputs[i].default_value=q
   else:nt.links.new(q,n.inputs[i])
  return n.outputs[0]
 def named(sock,label):
  n=nt.nodes.new('ShaderNodeMath');n.operation='MULTIPLY';n.inputs[1].default_value=1;n.name=label;n.label=label;nt.links.new(sock,n.inputs[0]);return n.outputs[0]
 def ramp(sock,lo,hi):
  n=nt.nodes.new('ShaderNodeMapRange');n.clamp=True;n.interpolation_type='SMOOTHSTEP';n.inputs['From Min'].default_value=lo;n.inputs['From Max'].default_value=hi;nt.links.new(sock,n.inputs['Value']);return n.outputs[0]
 def noise(scale,vec=None):
  n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=2
  nt.links.new(vec or geo.outputs['Position'],n.inputs['Vector']);return n.outputs['Fac']
 geo=nt.nodes.new('ShaderNodeNewGeometry');conv=nt.nodes.new('ShaderNodeAttribute');conv.attribute_name='Geom_Convexity';conc=nt.nodes.new('ShaderNodeAttribute');conc.attribute_name='Geom_Concavity';curv=named(conv.outputs['Fac'],'MASK_Curvature');ao=nt.nodes.new('ShaderNodeAmbientOcclusion');ao.name='Geometry_AO_30mm';ao.samples=4;ao.inputs['Distance'].default_value=.03;ao_out=named(ao.outputs['AO'],'MASK_AO')
 amt=nt.nodes.new('ShaderNodeValue');amt.name='Wear_Amount';amt.outputs[0].default_value=1
 grain=noise(95);edge=named(mathn('MULTIPLY',curv,mathn('ADD',.38,mathn('MULTIPLY',grain,.62))),'MASK_EdgeWear');dirt=named(mathn('MULTIPLY',mathn('MAXIMUM',mathn('SUBTRACT',1,ao_out),mathn('MULTIPLY',conc.outputs['Fac'],.6)),mathn('ADD',.7,mathn('MULTIPLY',grain,.3))),'MASK_Dirt')
 damage=named(mathn('MULTIPLY',edge,ramp(noise(340),.58,.73)),'MASK_MaterialDamage')
 vec=nt.nodes.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(1,1,22);nt.links.new(geo.outputs['Position'],vec.inputs[0]);scratch=named(mathn('MULTIPLY',ramp(noise(145,vec.outputs[0]),.71,.79),mathn('ADD',.12,mathn('MULTIPLY',curv,.88))),'MASK_Scratches');roughvar=named(mathn('SUBTRACT',noise(38),.5),'MASK_RoughnessVariation')
 def amount(q):return mathn('MULTIPLY',q,amt.outputs[0])
 color=p.inputs['Base Color'].links[0].from_socket if p.inputs['Base Color'].is_linked else None
 if color is None:
  n=nt.nodes.new('ShaderNodeRGB');n.outputs[0].default_value=p.inputs['Base Color'].default_value;color=n.outputs[0]
 def mixcolor(src,mask,col,mode='MIX'):
  n=nt.nodes.new('ShaderNodeMixRGB');n.blend_type=mode;nt.links.new(mask,n.inputs[0]);nt.links.new(src,n.inputs[1]);n.inputs[2].default_value=(*col,1);return n.outputs[0]
 if kind!='stone':color=mixcolor(color,amount(mathn('MULTIPLY',edge,.24 if kind=='wood' else .10)),{'wood':(.22,.075,.026),'metal':(.82,.56,.22),'lacquer':(.34,.012,.018)}[kind])
 if kind in {'wood','lacquer'}:color=mixcolor(color,amount(mathn('MULTIPLY',damage,.48 if kind=='wood' else .32)),(.13,.044,.017) if kind=='wood' else (.10,.006,.009))
 color=mixcolor(color,amount(mathn('MULTIPLY',dirt,.13 if kind=='wood' else .085)),(.22,.16,.12),'MULTIPLY');nt.links.new(color,p.inputs['Base Color'])
 rr=p.inputs['Roughness'].links[0].from_socket if p.inputs['Roughness'].is_linked else float(p.inputs['Roughness'].default_value);rr=mathn('ADD',rr,amount(mathn('MULTIPLY',roughvar,.075 if kind!='stone' else .035)));rr=mathn('ADD',rr,amount(mathn('MULTIPLY',dirt,.14)));rr=mathn('ADD',rr,amount(mathn('MULTIPLY',edge,-.065 if kind=='metal' else .07)));rr=mathn('ADD',rr,amount(mathn('MULTIPLY',damage,.13)));nt.links.new(rr,p.inputs['Roughness'])
 bump=nt.nodes.new('ShaderNodeBump');bump.invert=True;bump.inputs['Distance'].default_value=.00004 if kind=='metal' else .00010 if kind in {'wood','lacquer'} else .000008;bump.inputs['Strength'].default_value=.26
 if p.inputs['Normal'].is_linked:nt.links.new(p.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
 nt.links.new(amount(mathn('ADD',mathn('MULTIPLY',scratch,.3),damage)),bump.inputs['Height']);nt.links.new(bump.outputs[0],p.inputs['Normal'])
 for frame,value in [(1,0),(2,1)]:amt.outputs[0].default_value=value;amt.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
 if nt.animation_data and nt.animation_data.action:
  for fc in nt.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='CONSTANT'
 ops.append({'material':m.name,'kind':kind,'masks':['EdgeWear','Curvature','Dirt','Scratches','RoughnessVariation','MaterialDamage','AO'],'basis':'Actual signed discrete curvature attributes computed from evaluated world-space geometry; 30mm ray-traced AO; texture noise only breaks up geometric masks.','scratch_depth_m':bump.inputs['Distance'].default_value})
S.frame_set(2);(O/'Geometric_Curvature_Analysis.json').write_text(json.dumps(records,indent=2));(O/'Wear_Material_Operations.json').write_text(json.dumps(ops,ensure_ascii=False,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(O/'Scarlet_Lotus_Wear_Source.blend'));print('WEAR_SOURCE_READY',len(ops),flush=True)
