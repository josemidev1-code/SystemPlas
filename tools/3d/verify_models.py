import bpy,os,sys,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=os.path.abspath(sys.argv[sys.argv.index('--')+1]);out=os.path.join(root,'output')
def imp(path):
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 bpy.ops.import_scene.gltf(filepath=path)
 vs=[];ts=[];names=[]
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  offset=len(vs);mesh=o.data;mesh.calc_loop_triangles()
  vs.extend([o.matrix_world@v.co for v in mesh.vertices])
  for tri in mesh.loop_triangles:
   ts.append(tuple(offset+i for i in tri.vertices));names.append(o.name)
 return vs,ts,names
def minrad(vs,ts):
 vmin=1000
 for a,b,c in ts:
  xy=[Vector((vs[i].y,vs[i].z)) for i in [a,b,c]]
  q=[xy[k].x*xy[(k+1)%3].y-xy[k].y*xy[(k+1)%3].x for k in range(3)]
  # projection degenerate edge shouldn't count as containing axis unless actually crosses
  area=abs((xy[1]-xy[0]).cross(xy[2]-xy[0]))
  if area>1e-10 and (all(x>=0 for x in q) or all(x<=0 for x in q)):return 0.0
  for a,b in zip(xy,xy[1:]+xy[:1]):
   d=b-a;t=max(0,min(1,-a.dot(d)/d.length_squared)) if d.length_squared>1e-16 else 0
   vmin=min(vmin,(a+d*t).length)
 return vmin
def mm(v):return round(v*1000,3)
def dims(vs):
 return {'x':mm(max(v.x for v in vs)-min(v.x for v in vs)), 'y_glTF':mm(max(v.z for v in vs)-min(v.z for v in vs)), 'z_glTF':mm(max(v.y for v in vs)-min(v.y for v in vs))}
def namesummary(coll,geoms,ts1,ts2,n1,n2):
 # list affected material meshes and intersection near intended joint
 pairs={}
 for a,b in coll:
  key=(n1[a],n2[b]);pairs[key]=pairs.get(key,0)+1
 return sorted([{'machine_mesh':a,'accessory_mesh':b,'potential_face_pairs':k} for (a,b),k in pairs.items()],key=lambda p:-p['potential_face_pairs'])[:10]
mv,mt,mn=imp(os.path.join(out,'inyectora-systemplast-v3.glb'))
mb=BVHTree.FromPolygons(mv,mt,all_triangles=True,epsilon=1e-6)
mounts={'acc-resistencia-cilindro.glb':[(x,0,1.19) for x in [.105,.345,.585,.825]],'acc-resistencia-cilindro-mica.glb':[(x,0,1.19) for x in [.105,.345,.585,.825]],'acc-resistencia-boquilla.glb':[(-.235,0,1.19)],'acc-eoat.glb':[(-.92,0,1.29)],'acc-hrs.glb':[(-1.78,-1.07,.80)]}
res={'machine':{'size_bytes':os.path.getsize(os.path.join(out,'inyectora-systemplast-v3.glb')),'triangles':len(mt),'dimensions_mm':dims(mv)},'accessories':{}}
for f,locs in mounts.items():
 p=os.path.join(out,'accesorios',f);vs,ts,ns=imp(p)
 data={'size_bytes':os.path.getsize(p),'triangles':len(ts),'dimensions_mm':dims(vs),'mounts':[]}
 if 'resistencia' in f:
  data.update(minimum_bore_diameter_mm=mm(2*minrad(vs,ts)),max_radial_envelope_mm=mm(2*max(math.hypot(v.y,v.z) for v in vs)))
 for loc in locs:
  pts=[v+Vector(loc) for v in vs];bt=BVHTree.FromPolygons(pts,ts,all_triangles=True,epsilon=1e-6)
  col=mb.overlap(bt)
  data['mounts'].append({'location_blender':loc,'potential_overlaps':len(col),'pairs':namesummary(col,pts,mt,ts,mn,ns)})
 res['accessories'][f]=data
print(json.dumps(res,ensure_ascii=False,indent=2))
with open(os.path.join(root,'qa','geometry.json'),'w') as f:json.dump(res,f,ensure_ascii=False,indent=2)
