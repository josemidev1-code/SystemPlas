import bpy, os, sys, math
from mathutils import Vector, Matrix
root=os.path.abspath(sys.argv[sys.argv.index('--')+1]);out=os.path.join(root,'qa');os.makedirs(out,exist_ok=True)
assets=os.path.join(root,'output')
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def imp(path,loc=(0,0,0),name=None):
 before=set(bpy.context.scene.objects);bpy.ops.import_scene.gltf(filepath=path);obs=[o for o in bpy.context.scene.objects if o not in before]
 # move imported roots by anchor coords
 for o in obs:
  if not o.parent:o.location+=Vector(loc)
 if name:
  coll=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(coll)
  for o in obs:
   for c in list(o.users_collection):c.objects.unlink(o)
   coll.objects.link(o)
 return obs
imp(os.path.join(assets,'inyectora-systemplast-v3.glb'),name='01 · Inyectora, robot, carro y cable')
for i,x in enumerate([.105,.345,.585,.825],1):imp(os.path.join(assets,'accesorios','acc-resistencia-cilindro.glb'),(x,0,1.19),f'02 · Banda cerámica Z{i}')
imp(os.path.join(assets,'accesorios','acc-resistencia-boquilla.glb'),(-.235,0,1.19),'03 · Boquilla')
imp(os.path.join(assets,'accesorios','acc-eoat.glb'),(-.92,0,1.29),'04 · EOAT')
imp(os.path.join(assets,'accesorios','acc-hrs.glb'),(-1.78,-1.07,.80),'05 · Controlador HRS')
# neutral photographic exhibition ground
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.01));floor=bpy.context.object
m=bpy.data.materials.new('Fondo neutro');m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.68,.71,.70,1);m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.75;floor.data.materials.append(m)
def aimer(o,at):o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,power,size,at=(0,0,.9)):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);bpy.context.scene.collection.objects.link(o);o.location=loc;aimer(o,at)
light('Softbox principal',(1,-5,7),1800,5.0);light('Relleno lateral',(-4,-1,4),950,4);light('Contraluz',(2,4,5),1900,4);light('Frontal suave',(0,-6,2.8),350,3)
camd=bpy.data.cameras.new('Vista catálogo');cam=bpy.data.objects.new('Vista catálogo',camd);bpy.context.scene.collection.objects.link(cam);bpy.context.scene.camera=cam
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=40;scene.cycles.use_denoising=False;scene.cycles.max_bounces=5;scene.render.resolution_x=1600;scene.render.resolution_y=1000;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.world.color=(0.35,0.35,0.35);scene.view_settings.view_transform='AgX'
def render(name,pos,target,lens=40):
 cam.location=pos;aimer(cam,target);camd.lens=lens;scene.render.filepath=os.path.join(out,name+'.png');bpy.ops.render.render(write_still=True)
# aim at assembly from front, long focal length; exact user-facing web visual will use Three.
cam.location=(4.1,-6.8,3.0);aimer(cam,(-.08,-.16,1.02));camd.lens=44
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'SystemPlast-escena-v3.blend'))
render('poster',(4.1,-6.8,3.0),(-.08,-.16,1.02),44)
# lower-res closeups visually verify all accessories from mounted position
scene.render.resolution_x=1100;scene.render.resolution_y=760;scene.render.resolution_percentage=76;scene.cycles.samples=24
render('detalle-cilindro',(1.25,-2.25,1.95),(.46,0,1.18),50)
render('detalle-eoat',(-.36,-1.68,1.92),(-.92,0,1.29),55)
render('detalle-hrs',(-.80,-2.43,1.55),(-1.78,-1.07,.98),50)
