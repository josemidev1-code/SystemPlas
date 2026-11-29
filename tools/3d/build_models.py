import bpy, math, os, json, sys
from mathutils import Vector
from math import sin, cos, pi, radians
OUT=os.path.abspath(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else os.getcwd()
os.makedirs(OUT,exist_ok=True)
ACC=os.path.join(OUT,'accesorios'); os.makedirs(ACC,exist_ok=True)
M={}
def clear():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 for mesh in list(bpy.data.meshes):
  if mesh.users==0:bpy.data.meshes.remove(mesh)
 for curve in list(bpy.data.curves):
  if curve.users==0:bpy.data.curves.remove(curve)
def mat(name,h,metal=0,rough=.35,alpha=1,emit=0):
 if name in M:return M[name]
 rgb=tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
 # convert sRGB target hexadecimal to linear values
 rgb=tuple(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in rgb)
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*rgb,alpha);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;p.inputs['Alpha'].default_value=alpha
 if emit:
  p.inputs['Emission Color'].default_value=(*rgb,1);p.inputs['Emission Strength'].default_value=emit
 m.diffuse_color=(*rgb,alpha);M[name]=m;return m
steel=mat('Acero satinado','9da5a9',.78,.26); polished=mat('Acero pulido','c3cbd0',.92,.16); darksteel=mat('Acero mecanizado','555e65',.7,.29); alu=mat('Aluminio extruido','bbc4cb',.75,.29); charcoal=mat('Grafito industrial','263238',.35,.41); black=mat('Goma y plástico negro','141b1e',.08,.58); white=mat('Chapa marfil','e2e5e2',.18,.37); gray=mat('Chapa gris','657177',.2,.38); teal=mat('Pintura verde petróleo','086665',.24,.3); sea=mat('Azul de perfilería','328ca5',.35,.29); orange=mat('Naranja HRS','ef7b31',.18,.29); ceramic=mat('Cerámica marfil','d9d2b8',0,.56); copper=mat('Cobre dorado satinado','c39b4f',.84,.28); glass=mat('glass','a5c9d0',0,.16,.18); cyan=mat('Pantalla activa','32d6e6',.12,.22,emit=.75); screen=mat('Cristal oscuro HMI','092c34',.2,.19); red=mat('Pulsador rojo','bc322e',0,.34); amber=mat('Aviso ámbar','f3ba35',.05,.4); green=mat('Indicador verde','4aa76d',.05,.41,emit=.12); blue=mat('Ventosa azul','255ea5',.02,.54); rubber=mat('Junta de polímero','303b40',0,.54); ink=mat('Impresión gris','56636a',0,.6); beige=mat('Mica','c3bdad',0,.65)
def assign(o,m):
 o.data.materials.append(m);return o
def bevel(o,w,seg=1):
 if w>0:
  mod=o.modifiers.new('Aristas mecanizadas','BEVEL');mod.width=w;mod.segments=seg
  mod.affect='EDGES'
  mod=o.modifiers.new('Normales ponderadas','WEIGHTED_NORMAL')
 return o
def box(n,loc,dim,m,b=.003):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);assign(o,m)
 return bevel(o,min(b,min(dim)/4))
def cyl(n,a,b,r,m,verts=24,r2=None):
 a,b=Vector(a),Vector(b);d=b-a
 if r2 is None:bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=d.length,location=(a+b)/2)
 else:bpy.ops.mesh.primitive_cone_add(vertices=verts,radius1=r,radius2=r2,depth=d.length,location=(a+b)/2)
 o=bpy.context.object;o.name=n;o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y');assign(o,m)
 for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
 return o
def zc(n,loc,r,h,m,v=24,r2=None):
 x,y,z=loc;return cyl(n,(x,y,z-h/2),(x,y,z+h/2),r,m,v,r2)
def xc(n,x0,x1,y,z,r,m,v=28,r2=None):return cyl(n,(x0,y,z),(x1,y,z),r,m,v,r2)
def yc(n,y0,y1,x,z,r,m,v=24,r2=None):return cyl(n,(x,y0,z),(x,y1,z),r,m,v,r2)
def bolt(n,loc,axis='z',r=.006,h=.005,m=polished):
 x,y,z=loc
 if axis=='x':return xc(n,x-h/2,x+h/2,y,z,r,m,6)
 if axis=='y':return yc(n,y-h/2,y+h/2,x,z,r,m,6)
 return zc(n,loc,r,h,m,6)
def line(n,points,r,m,v=8):
 # explicit faceted hose/cable with connected rings; never create a filled tube
 pts=[Vector(p) for p in points];verts=[];faces=[]
 for j,p in enumerate(pts):
  d=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
  u=d.cross(Vector((0,0,1)))
  if u.length<.00001:u=d.cross(Vector((0,1,0)))
  u.normalize();w=d.cross(u).normalized()
  for k in range(v):verts.append(tuple(p+r*(u*cos(2*pi*k/v)+w*sin(2*pi*k/v))))
 for j in range(len(pts)-1):
  for k in range(v):faces.append((j*v+k,j*v+(k+1)%v,(j+1)*v+(k+1)%v,(j+1)*v+k))
 faces.extend([tuple(reversed(range(v))),tuple((len(pts)-1)*v+k for k in range(v))])
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(verts,[],faces);mesh.update();o=bpy.data.objects.new(n,mesh);bpy.context.collection.objects.link(o);assign(o,m)
 for p in mesh.polygons:p.use_smooth=len(p.vertices)==4
 return o
def annulus(n,length,ri,ro,m,segments=64,gap=0,angle=0):
 # ring about X, exact open bore; split seam if specified
 a=angle+gap/2; b=angle+2*pi-gap/2
 vs=[];fs=[]
 for j in range(segments+1):
  t=a+(b-a)*j/segments
  for x,r in [(-length/2,ri),(-length/2,ro),(length/2,ro),(length/2,ri)]:vs.append((x,r*cos(t),r*sin(t)))
 for j in range(segments):
  for k in range(4):fs.append((j*4+k,(j+1)*4+k,(j+1)*4+(k+1)%4,j*4+(k+1)%4))
 if gap:fs.extend([(0,1,2,3),tuple(reversed(range(segments*4,segments*4+4)))])
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(vs,[],fs);mesh.update();o=bpy.data.objects.new(n,mesh);bpy.context.collection.objects.link(o);assign(o,m)
 # smooth sides, keep end caps flat
 for p in mesh.polygons:p.use_smooth=(p.index%4 in (1,3) and p.index<segments*4)
 return o
def ring_x_instance(n,x0,x1,y,z,ri,ro,m,segments=36):
 o=annulus(n,x1-x0,ri,ro,m,segments);o.location=(0.5*(x0+x1),y,z);return o
def empty(n,loc):
 o=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(o);o.location=loc;return o
def rectangle_frame(n,x0,x1,z0,z1,y,width,thick,m):
 box(n,(x0+width/2,y,(z0+z1)/2),(width,thick,z1-z0),m,.003);box(n,(x1-width/2,y,(z0+z1)/2),(width,thick,z1-z0),m,.003)
 box(n,((x1+x0)/2,y,z0+width/2),(x1-x0-2*width,thick,width),m,.003);box(n,((x1+x0)/2,y,z1-width/2),(x1-x0-2*width,thick,width),m,.003)
def merge():
 # Bake bevels, join by material (efficient draw calls). Distinct mount nodes remain.
 bpy.ops.object.select_all(action='DESELECT')
 groups={}
 for o in list(bpy.context.scene.objects):
  if o.type!='MESH':continue
  bpy.context.view_layer.objects.active=o;o.select_set(True)
  for mod in list(o.modifiers):
   bpy.ops.object.modifier_apply(modifier=mod.name)
  o.select_set(False)
  groups.setdefault(o.data.materials[0].name,[]).append(o)
 for name,objs in groups.items():
  bpy.ops.object.select_all(action='DESELECT')
  for o in objs:o.select_set(True)
  bpy.context.view_layer.objects.active=objs[0]
  if len(objs)>1:bpy.ops.object.join()
  o=bpy.context.object;o.name=name
  # baked transforms origin = world (all files use known anchor coordinates)
  bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 bpy.ops.object.select_all(action='DESELECT')
def exp(path):
 merge()
 bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',export_yup=True,export_materials='EXPORT',export_apply=False,export_extras=True,export_lights=False,export_cameras=False)
 print('WROTE',path,os.path.getsize(path),flush=True)
# ------------ Industrial press, all dimensions approximate m -----------
def build_machine():
 clear()
 # powder-coated plinth and service doors
 box('Bastidor principal',(0,0,.39),(4.65,1.22,.55),charcoal,.016)
 box('Bancada de fundición',(0,0,.69),(4.63,1.20,.095),gray,.012)
 box('Zócalo inferior',(0,0,.12),(4.47,1.13,.13),black,.008)
 for x in [-2.08,-.95,.80,2.05]:
  for y in [-.49,.49]:
   zc('Pie nivelador',(x,y,.063),.073,.098,black,16);zc('Varilla nivelación',(x,y,.125),.027,.08,polished,12)
 for y in [-.615,.615]:
  for i,(x,w) in enumerate([(-1.75,1.01),(-.64,1.12),(.52,1.08),(1.70,1.10)]):
   box('Puerta de servicio',(x,y,.40),(w,.035,.472),white,.009)
   box('Borde superior',(x,y+(-.020 if y<0 else .020),.627),(w-.05,.013,.025),teal,.002)
   if i in (0,3):
    for k in range(11):box('Rejilla ventilación',(x-.32+k*.060,y+(-.021 if y<0 else .021),.31),(.037,.009,.13),charcoal,.003)
   for dz in [-.11,.11]:bolt('Tornillo panel',(x+w*.45,y+(-.023 if y<0 else .023),.40+dz),'y',.007,.006,darksteel)
   box('Tirador embutido',(x+w*.38,y+(-.025 if y<0 else .025),.47),(.105,.014,.036),charcoal,.004)
 for x in [-2.28,2.28]:box('Tapa testero',(x,0,.40),(.073,1.16,.51),gray,.009)
 # clamp rails, tie rods, three cast platens
 for y in [-.37,.37]:
  box('Guía bancada cierre',(-1.28,y,.765),(1.92,.105,.065),darksteel,.003)
  box('Patín guía',(-1.43,y,.82),(.30,.125,.06),polished,.004)
 for x,w in [(-2.02,.18),(-1.44,.18),(-.41,.20)]:
  box('Plato de cierre',(x,0,1.19),(w,.94,.92),darksteel,.018)
  for y in [-.36,.36]:
   for z in [.88,1.50]:
    xc('Casquillo de tirante',x-w/2-.025,x+w/2+.025,y,z,.062,steel,24)
    xc('Tuerca tirante',x-w/2-.041,x-w/2-.011,y,z,.072,darksteel,10)
  for z in [.82,1.56]:box('Nervio fundición',(x,0,z),(w+.027,.86,.065),gray,.005)
 for y in [-.36,.36]:
  for z in [.88,1.50]:xc('Tirante pulido',-2.18,-.295,y,z,.034,polished,24)
 # drive linkage: paired toggle links mounted behind moving platen
 for y in [-.24,.24]:
  for z in [1.02,1.36]:
   a=Vector((-1.94,y,z));b=Vector((-1.68,y,1.19 if z<1.19 else 1.51));c=Vector((-1.54,y,z))
   for p,q in [(a,b),(b,c)]:
    d=q-p;o=box('Biela del cierre',(p+q)/2,(d.length,.095,.108),steel,.009);o.rotation_euler.y=-math.atan2(d.z,d.x)
   yc('Pasador de biela',y-.059,y+.059,b.x,b.z,.047,darksteel,18)
 xc('Actuador cierre',-2.15,-1.78,0,1.19,.12,darksteel,28)
 xc('Pistón cierre',-1.80,-1.555,0,1.19,.062,polished,24)
 # mould open; two solid halves with inserts and channels, working faces oppose each other
 for cx in [-1.255,-.60]:
  box('Placa de molde',(cx,0,1.19),(.17,.50,.55),steel,.009)
  # tool body and rows of black fastener holes on visible faces
  side=1 if cx<-.9 else -1
  face=cx+side*.10
  box('Inserto del molde',(face,0,1.19),(.042,.34,.39),darksteel,.004)
  for y in [-.19,.19]:
   for z in [1.00,1.38]:xc('Tornillo del molde',face-.021,face+.021,y,z,.022,charcoal,12)
  for yy in [-.255,.255]:
   for z in [1.04,1.29]:yc('Racor refrigeración',yy-.022,yy+.022,cx,z,.016,copper,12)
 for yy in [-.13,.13]:
  for zz in [1.08,1.30]:
   xc('Núcleo guía molde',-.705,-.67,yy,zz,.038,polished,24)
 # safety cage: rear guard, open/slid front door and side posts
 for y in [-.545,.545]:
  for x in [-2.21,-.36]:box('Montante protección',(x,y,1.22),(.052,.052,1.03),charcoal,.004)
  box('Guía superior protección',(-1.285,y,1.748),(1.9,.058,.055),charcoal,.004)
  box('Guía inferior protección',(-1.285,y,.735),(1.9,.054,.055),charcoal,.004)
 rectangle_frame('Protección trasera',-2.19,-.38,.77,1.72,.55,.052,.036,teal)
 box('Ventana trasera',(-1.29,.55,1.25),(1.70,.008,.84),glass,0)
 # front safety panel parked over toggle mechanism, showing open mould
 rectangle_frame('Puerta frontal desplazada',-2.19,-1.40,.77,1.72,-.56,.052,.035,white)
 box('Cristal puerta',(-1.795,-.56,1.27),(.685,.012,.79),glass,0)
 box('Asa puerta',(-1.46,-.59,1.26),(.037,.043,.19),charcoal,.007)
 box('Enclavamiento',(-1.33,-.54,1.73),(.065,.068,.048),amber,.004)
 # injection unit and feed barrel
 for y in [-.30,.30]:
  box('Guía inyectora',(1.01,y,.77),(2.15,.10,.072),darksteel,.006)
  xc('Barra de apoyo inyectora',-.16,2.09,y,.95,.036,polished,24)
  box('Patín inyección',(1.52,y,.84),(.30,.16,.13),gray,.012)
 box('Carro de inyección',(1.40,0,.93),(1.12,.63,.20),gray,.01)
 # coaxial barrel nominal 180 mm + nozzle 70 mm
 xc('Barril nitrurado',-.045,1.23,0,1.19,.090,steel,48)
 xc('Sección de boquilla',-.305,-.155,0,1.19,.035,polished,32)
 xc('Cono de transición',-.17,-.04,0,1.19,.037,steel,32,.089)
 xc('Nariz de boquilla',-.326,-.302,0,1.19,.021,polished,24,.035)
 for x in [.005,1.15]:
  xc('Brida de barril',x-.024,x+.024,0,1.19,.112,darksteel,36)
  for t in range(8):
   a=t*pi/4;bolt('Perno brida',(x-.028,.098*cos(a),1.19+.098*sin(a)),'x',.008,.01)
 # feed throat and power drive
 box('Garganta de alimentación',(1.28,0,1.20),(.31,.30,.33),gray,.015)
 xc('Motor servo',1.46,2.02,0,1.19,.16,charcoal,36)
 for i in range(14):xc('Aleta motor',1.48+i*.036,1.494+i*.036,0,1.19,.177,darksteel,32)
 xc('Tapa motor',2.01,2.10,0,1.19,.151,gray,32)
 xc('Acoplamiento',1.37,1.47,0,1.19,.103,steel,28)
 for y in [-.22,.22]:
  xc('Cilindro avance',.91,1.63,y,1.06,.046,darksteel,20)
  xc('Vástago avance',.65,.94,y,1.06,.023,polished,20)
 # stainless conical hopper, rim and lid (no magic floating components)
 zc('Brida tolva',(1.28,0,1.40),.093,.048,darksteel,28)
 zc('Cuello tolva',(1.28,0,1.49),.069,.14,polished,32)
 zc('Tolva cónica',(1.28,0,1.70),.070,.29,steel,48,.205)
 zc('Cuerpo tolva',(1.28,0,1.94),.205,.19,steel,48)
 zc('Tapa tolva',(1.28,0,2.045),.215,.024,polished,48)
 zc('Racor alimentación',(1.28,0,2.105),.062,.10,darksteel,24)
 # rear barrel heat shield and covers (front left open for illustration)
 box('Escudo térmico posterior',(.51,.31,1.19),(1.26,.045,.57),white,.009)
 for x in [-.075,1.10]:box('Marco protección inyección',(x,.30,1.20),(.04,.095,.60),teal,.005)
 for i in range(16):box('Ranura escudo',(-.055+i*.07,.279,1.38),(.045,.012,.065),charcoal,.003)
 box('Carcasa trasera motor',(1.76,.35,1.28),(.79,.07,.67),white,.013)
 box('Panel trasero servo',(1.76,.35,1.60),(.77,.06,.035),teal,.004)
 for i in range(8):box('Ventilación motor',(1.50 + i*.065,.309,1.41),(.036,.009,.10),charcoal,.003)
 line('Manguera hidráulica',[(2.02,.20,1.17),(2.09,.25,1.06),(2.12,.35,.87),(2.08,.43,.72)],.015,black,10)
 # operator console, tilted front screen, button clusters
 box('Soporte consola',(1.79,-.48,.98),(.15,.12,.58),gray,.01)
 box('Consola HMI',(1.79,-.54,1.34),(.47,.12,.38),charcoal,.018)
 box('Marco pantalla',(1.79,-.607,1.40),(.402,.013,.235),black,.005)
 box('Pantalla HMI',(1.79,-.616,1.40),(.374,.009,.21),screen,.003)
 # graphical controls on screen, tiny panels
 box('Barra interfaz HMI',(1.79,-.622,1.487),(.35,.006,.025),sea,.001)
 for i in range(4):
  x=1.65+i*.092
  box('Tarjeta estado HMI',(x,-.623,1.409),(.068,.006,.092),teal if i<3 else gray,.001)
  for k in range(2):box('Lectura pantalla',(x,-.627,1.426-k*.026),(.046,.004,.009),cyan,.001)
 for i in range(4):box('Tecla membrana',(1.65+i*.095,-.617,1.272),(.058,.008,.029),gray,.002)
 yc('Parada emergencia',-.683,-.615,1.63,1.20,.030,red,20)
 yc('Marcha',-.654,-.616,1.79,1.20,.020,green,20)
 yc('Confirmación',-.654,-.616,1.89,1.20,.020,amber,20)
 # stack light visible atop rear machine cover
 zc('Baliza base',(1.98,.36,1.66),.045,.036,charcoal,18)
 for i,m in enumerate([green,amber,red]):zc('Baliza',(1.98,.36,1.70+i*.055),.032,.050,m,18)
 zc('Tapa baliza',(1.98,.36,1.834),.034,.015,black,18)
 # top entry Cartesian robot; bolted pedestal on fixed platen, crossbeam along depth
 box('Pedestal robot',(-.41,.10,1.735),(.31,.29,.14),gray,.01)
 for y in [-.01,.21]:
  for x in [-.52,-.30]:bolt('Anclaje robot',(x,y,1.81),'z',.012,.012,polished)
 box('Eje longitudinal robot',(-.60,.13,1.90),(.63,.25,.18),white,.009)
 box('Tapa robot',(-.60,.13,1.994),(.63,.242,.03),teal,.004)
 box('Viga transversal robot',(-.79,.10,2.10),(.22,1.30,.19),gray,.007)
 for y in [-.50,.70]:
  box('Tapa extremo robot',(-.79,y,2.10),(.229,.045,.20),charcoal,.004)
 box('Raíl lineal robot',(-.79,.10,2.208),(.155,1.27,.018),polished,.002)
 box('Correa robot',(-.79,.10,2.17),(.035,1.21,.035),charcoal,.001)
 box('Carro robot',(-.79,0,2.10),(.265,.22,.26),white,.006)
 box('Eje vertical robot',(-.777,0,1.71),(.10,.14,.72),alu,.004)
 box('Canal vertical robot',(-.829,0,1.74),(.012,.083,.64),teal,.002)
 box('Cabezal robot',(-.772,0,1.29),(.10,.19,.14),gray,.008)
 xc('Acoplamiento robot',-.862,-.788,0,1.29,.026,darksteel,28)
 line('Cadena portacables',[(-.54,.54,1.99),(-.57,.44,2.12),(-.62,.24,2.25),(-.70,.03,2.25),(-.80,0,2.18)],.033,black,8)
 for i in range(8):box('Segmento cadena',(-.79,.32+i*.045,2.217),(.066,.022,.028),darksteel,.002)
 # HRS trolley with support platform, wheels and realistic cable routed to platen
 cx=-1.78;cy=-1.07
 box('Bandeja superior HRS',(cx,cy,.782),(.57,.45,.032),gray,.007)
 box('Bandeja inferior HRS',(cx,cy,.21),(.53,.41,.031),gray,.007)
 for x in [cx-.245,cx+.245]:
  for y in [cy-.178,cy+.178]:
   box('Pata carro',(x,y,.48),(.035,.035,.60),charcoal,.003)
   zc('Eje rueda',(x,y,.12),.021,.075,steel,12)
   yc('Rueda giratoria',y-.02,y+.02,x,.060,.057,black,20)
 box('Asa carro',(cx,cy+.213,.882),(.47,.029,.029),steel,.004)
 for x in [cx-.22,cx+.22]:box('Soporte asa carro',(x,cy+.213,.832),(.024,.027,.105),steel,.004)
 # HRS: manguera corta recogida junto a la pata trasera del carro, sin cruzar las puertas.
 # El tramo entre carro y bancada va protegido en canaleta baja y termina en un pasacables.
 line('Cable HRS recogido',[(cx+.17,cy+.176,.91),(cx+.195,cy+.218,.865),(cx+.245,cy+.248,.79),(cx+.245,cy+.248,.69),(cx+.245,cy+.248,.32),(cx+.245,cy+.248,.22),(cx+.245,-.70,.18),(cx+.245,-.651,.18)],.012,black,8)
 for z in [.66,.30]:
  box('Abrazadera de cable HRS',(cx+.245,cy+.226,z),(.035,.038,.028),darksteel,0)
 box('Canaleta de protección entre carro y máquina',(cx+.245,-.751,.185),(.064,.145,.048),charcoal,.002)
 yc('Pasacables bancada',-.657,-.623,cx+.245,.18,.023,darksteel,10)
 # Conexión corta al molde en el interior del área protegida, resto del cable oculto en bancada.
 line('Tramo protegido conexión molde',[(-.52,-.42,.83),(-.52,-.39,.91),(-.55,-.33,1.03),(-.6,-.285,1.15)],.012,black,8)
 yc('Conector molde HRS',-.292,-.255,-.60,1.15,.019,darksteel,10)
 # Mounting empties, local coordinates. y-up conversion on export.
 for i,x in enumerate([.105,.345,.585,.825],1):empty('MONTAJE_CILINDRO_Z'+str(i),(x,0,1.19))
 empty('MONTAJE_BOQUILLA',(-.235,0,1.19));empty('MONTAJE_EOAT',(-.92,0,1.29))
 empty('MONTAJE_HRS',(cx,cy,.80));empty('RUTA_CABLE_HRS',(0,0,0))
 exp(os.path.join(OUT,'inyectora-systemplast-v3.glb'))
# ---------- individual fittings ------------------------------------------
def build_ceramic():
 clear()
 # bore 182 mm, width 140 mm. Source terminal box makes total envelope > 230 mm: redesigned scenario has room.
 annulus('Camisa inoxidable',.14,.102,.108,steel,80,.045,0)
 annulus('Cerámica interior',.135,.091,.102,ceramic,80,.04,0)
 # fine segmented ceramic/stainless edges and longitudinal ceramic joints
 for i in range(64):
  t=2*pi*(i+.5)/64
  for x in [-.069,.069]:
   o=box('Pliegue borde',(x,.104*cos(t),.104*sin(t)),(.004,.008,.0024),polished,0)
   o.rotation_euler.x=t
  if i<40:
   t=2*pi*(i+.5)/40
   o=box('Junta cerámica',(0,.0916*cos(t),.0916*sin(t)),(.132,.0012,.0008),beige,0);o.rotation_euler.x=t
 # terminal box on front (Blender -Y)
 box('Caja de bornes',(0,-.117,0),(.078,.040,.060),steel,.004)
 box('Tapa bornes',(0,-.139,0),(.074,.006,.058),polished,.002)
 for x in [-.024,-.008,.008,.024]:box('Ranura ventilación',(x,-.143,.015),(.006,.002,.022),charcoal,.001)
 yc('Salida conexión',-.154,-.141,0,-.013,.008,darksteel,16)
 for x in [-.031,.031]:
  for z in [-.022,.022]:bolt('Fijación bornes',(x,-.145,z),'y',.0035,.004,polished)
 # two tension clamps along axial width, on top right side (rotate about axis via radial orientation)
 for x in [-.045,.045]:
  box('Oreja cierre',(x,.110,0),(.027,.012,.043),steel,.002)
  zc('Cilindro cierre',(x,.114,.018),.009,.028,polished,14)
  zc('Cilindro cierre',(x,.114,-.018),.009,.028,polished,14)
  cyl('Perno tensor',(x,.126,-.020),(x,.126,.022),.0045,darksteel,10)
  bolt('Tuerca tensor',(x,.126,.023),'z',.008,.008,polished)
 # oval insulating inset on visible front-top of shell
 o=yc('Inserto oval',-.111,-.107,-.035,.032,.017,ceramic,32);o.scale.x=.68
 exp(os.path.join(ACC,'acc-resistencia-cilindro.glb'))

def build_mica():
 clear();annulus('Banda de mica',.13,.091,.093,beige,72,.035,0)
 annulus('Camisa inox',.13,.093,.099,polished,72,.035,0)
 for x in [-.063,.063]:
  o=ring_x_instance('Borde enrollado',x-.003,x+.003,0,0,.092,.101,steel,48)
 box('Brida conexión',(0,-.104,0),(.063,.015,.044),darksteel,.003)
 box('Placa conexión',(0,-.114,0),(.050,.007,.037),steel,.002)
 yc('Salida conexión',-.132,-.116,0,0,.009,polished,16)
 for x in [-.022,.022]:
  for z in [-.015,.015]:bolt('Tornillo conexión',(x,-.119,z),'y',.004,.004,polished)
 for x in [-.043,.043]:
  box('Brida cierre',(x,.102,0),(.018,.01,.029),steel,.002)
  zc('Perno cierre',(x,.111,0),.004,.025,polished,12)
  bolt('Tuerca',(x,.111,.013),'z',.007,.006)
 exp(os.path.join(ACC,'acc-resistencia-cilindro-mica.glb'))
def build_nozzle():
 clear();annulus('Banda cobre',.072,.036,.041,copper,72,.025,0)
 # narrow flange on seam, two socket-head bolts, one connector on opposite side
 box('Brida cierre',(0,.044,0),(.070,.009,.021),copper,.0015)
 for x in [-.021,.021]:
  yc('Tornillos de cierre',.048,.054,x,0,.006,polished,12)
  yc('Hueco hexagonal',.054,.055,x,0,.003,darksteel,6)
 box('Borne cobre',(0,-.047,0),(.032,.019,.027),copper,.002)
 yc('Racor corto',-.063,-.056,0,0,.006,copper,16)
 exp(os.path.join(ACC,'acc-resistencia-boquilla.glb'))

def build_eoat():
 clear()
 # face of tooling towards -X; robot coupling on +X.
 # slotted extrusion frame in Y/Z (height z, width y)
 def rail(n,y,z,L,vertical):
  dim=(.034,.034,L) if vertical else (.034,L,.034)
  box(n,(0,y,z),dim,alu,.0016)
  # dark slot + blue infill on faces
  for x in [-.018,.018]:box('Ranura azul',(x,y,z),(.003,.013,L-.006) if vertical else (.003,L-.006,.013),sea,.001)
  if vertical:
   for dz in [-L/2,L/2]:box('Tapa perfil',(0,y,z+dz),(.036,.037,.005),charcoal,.001)
  else:
   for dy in [-L/2,L/2]:box('Tapa perfil',(0,y+dy,z),(.036,.005,.037),charcoal,.001)
 for y,L,z in [(-.20,.26,-.01),(-.055,.37,0),(.05,.37,0),(.21,.27,-.01)]:rail('Perfil vertical',y,z,L,True)
 for z in [-.12,.085]:rail('Perfil transversal',0,z,.47,False)
 # silver mounting backplate behind beams toward working face; holes indicated with rings
 box('Placa mecanizada',(-.062,0,.128),(.026,.492,.091),steel,.003)
 for y in [-.218,-.126,.126,.218]:
  for z in [.108,.15]:xc('Taladro placa',-.077,-.075,y,z,.009,charcoal,12)
 # central mounting ring, concentric opening and hardware
 ring_x_instance('Brida perforada',.026,.072,0,0,.028,.073,darksteel,48)
 ring_x_instance('Contrabrida',.072,.084,0,0,.030,.056,steel,36)
 for i in range(8):
  a=i*pi/4;y=.050*cos(a);z=.050*sin(a)
  xc('Orificio brida',.084,.087,y,z,.008,charcoal,12)
 for i in range(4):
  a=pi/4+i*pi/2;y=.065*cos(a);z=.065*sin(a);xc('Perno brida',.072,.093,y,z,.006,polished,12)
 # two pneumatic vacuum cups on mould side and three grippers
 for y in [-.11,.12]:
  xc('Vástago ventosa',-.120,-.078,y,.124,.010,polished,12)
  xc('Ventosa azul',-.149,-.120,y,.124,.026,blue,24,.013)
  ring_x_instance('Borde ventosa',-.151,-.145,y,.124,.016,.026,blue,24)
 for y,z in [(-.218,.06),(.19,-.056),(-.10,-.065)]:
  box('Soporte pinza',(-.046,y,z),(.055,.033,.040),darksteel,.003)
  xc('Cuerpo pinza',-.106,-.070,y,z,.016,steel,16)
  for sign in [-1,1]:
   box('Dedo pinza',(-.125,y+sign*.017,z),(.055,.012,.018),darksteel,.002)
   box('Mordaza',(-.154,y+sign*.017,z),(.012,.016,.025),black,.001)
 for y in [-.20,-.055,.05,.21]:
  for z in [-.12,.085]:
   bolt('Fijación perfil',(.022,y,z),'x',.005,.008,polished)
 exp(os.path.join(ACC,'acc-eoat.glb'))

def build_hrs():
 clear()
 # box x width, y depth, Z up. face Blender -Y -> glTF +Z; base origin.
 box('Chasis controlador',(0,0,.151),(.45,.276,.272),white,.006)
 box('Cubierta naranja',(0,0,.283),(.454,.28,.026),orange,.004)
 box('Borde naranja inferior',(0,0,.022),(.454,.28,.026),orange,.004)
 for x in [-.216,.216]:
  box('Canto naranja',(x,-.14,.153),(.018,.017,.251),orange,.003)
 for x in [-.172,.172]:
  for y in [-.10,.10]:zc('Pie goma HRS',(x,y,.009),.016,.018,black,16)
 # orange upper/lower side covers and removable side carry handles
 for x in [-.229,.229]:
  box('Tapa lateral',(x,0,.15),(.009,.27,.23),white,.001)
  box('Franja superior',(x,0,.266),(.009,.275,.042),orange,.001)
  box('Franja inferior',(x,0,.039),(.009,.275,.038),orange,.001)
  # wrap handle with brackets
  line('Asa transporte',[(x,-.052,.18),(x*1.06,-.052,.18),(x*1.085,-.041,.18),(x*1.085,.041,.18),(x*1.06,.052,.18),(x,.052,.18)],.006,polished,10)
  for y in [-.052,.052]:xc('Anclaje asa',x-.004,x+.004,y,.18,.011,steel,16)
 # 6 exact front vertical modules, each with digital display, 4 round buttons, handle and power
 for i in range(6):
  x=-.184+i*.059
  box('Módulo '+str(i+1),(x,-.142,.150),(.056,.014,.247),white,.0015)
  for z in [.259,.269]:box('Ventila módulo',(x,-.15,z),(.040,.006,.004),charcoal,.001)
  box('Marco display',(x,-.152,.209),(.047,.009,.064),black,.002)
  box('LCD',(x,-.157,.210),(.041,.004,.058),screen,.001)
  # two rows of segmented numeric digital readouts, created using simple geometry
  for k in range(3):
   dx=x-.012+k*.012
   for z in [.223,.203]:
    # "0"/"1"-like tiny segmented strokes
    for ox in [-.0038,.0038]:box('Segmento LCD',(dx+ox,-.160,z),(.002,.002,.012),cyan if z>.21 else green,.0004)
    for zz in [-.006,.006]:box('Segmento LCD',(dx,-.16,z+zz),(.007,.002,.002),cyan if z>.21 else amber,.0003)
  for z in [.164,.145]:
   for ox in [-.013,.013]:yc('Pulsador HRS',-.158,-.150,x+ox,z,.007,red,12)
  line('Tirador módulo',[(x-.021,-.151,.105),(x-.021,-.168,.105),(x+.021,-.168,.105),(x+.021,-.151,.105)],.003,polished,8)
  yc('Encendido',-.160,-.151,x,.073,.008,red,16)
  bolt('Perno módulo',(x,-.154,.042),'y',.0037,.004,polished)
 # narrow right-most caution panel
 box('Panel de advertencia',(.185,-.143,.150),(.048,.014,.245),white,.002)
 line('Triángulo precaución',[(.17,-.153,.19),(.2,-.153,.19),(.185,-.153,.217),(.17,-.153,.19)],.0024,red,8)
 box('Exclamación',(.185,-.156,.200),(.003,.003,.012),red,.0004)
 for z in [.171,.164,.157]:box('Texto indicativo',(.185,-.153,z),(.031,.003,.0022),ink,0)
 # back cover neutral, simplified and deliberately labeled approximate; terminal recess
 box('Tapa posterior',(0,.143,.15),(.43,.014,.246),white,.002)
 for x in [-.16,-.10,-.04,.02,.08,.14]:
  for z in [.065,.072,.079,.214,.221,.228]:box('Ventilación trasera',(x,.151,z),(.042,.004,.0027),charcoal,.0006)
 for x in [-.205,.205]:
  for z in [.045,.252]:bolt('Fijación trasera',(x,.153,z),'y',.004,.004,steel)
 exp(os.path.join(ACC,'acc-hrs.glb'))
build_machine()
if 'machine-only' not in sys.argv:
 build_ceramic();build_mica();build_nozzle();build_eoat();build_hrs()
