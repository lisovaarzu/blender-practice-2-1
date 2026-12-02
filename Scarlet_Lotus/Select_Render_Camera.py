import bpy
cam=bpy.context.active_object
if not cam or cam.type!='CAMERA':raise RuntimeError('Выделите нужную камеру в Outliner.')
scene=bpy.context.scene
if cam not in list(scene.objects):
 scene=next(s for s in cam.users_scene);bpy.context.window.scene=scene
scene.camera=cam
scene.render.resolution_x=int(cam.get('Render_Width',scene.render.resolution_x))
scene.render.resolution_y=int(cam.get('Render_Height',scene.render.resolution_y))
scene.render.resolution_percentage=100
scene.cycles.samples=int(cam.get('Samples',48));scene.cycles.seed=int(cam.get('Seed',41))
print('Камера:',cam.name,'Сцена:',scene.name)
