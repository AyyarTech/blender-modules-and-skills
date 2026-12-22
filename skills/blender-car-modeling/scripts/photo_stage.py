"""Create new editable guides from traced image points in a dedicated background process."""
import bpy as b, sys, pathlib, json, math
from mathutils import Vector
src,dst=map(lambda s:pathlib.Path(s).resolve(),sys.argv[sys.argv.index('--')+1:])
if dst.exists() or dst.suffix.lower()!='.blend':raise ValueError('Choose a new blend destination')
a=json.loads(src.read_text(encoding='utf-8-sig'))
im=(src.parent/a['image']).resolve()
if not b.app.background or not im.is_file():raise ValueError('Background Blender and a local image are required')
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene;S.unit_settings.system='METRIC';D=b.data
asset=D.images.load(str(im));asset.pack();W,H=asset.size
S.render.resolution_x=W;S.render.resolution_y=H;S.render.resolution_percentage=100
S.render.film_transparent=True
def obj(name,data,collection):
 if collection not in D.collections:S.collection.children.link(D.collections.new(collection))
 o=D.objects.new(name,data);D.collections[collection].objects.link(o);return o
def mesh(name,verts,faces,collection):
 m=D.meshes.new(name);m.from_pydata(verts,[],faces);m.update()
 if m.validate():raise ValueError(name+' has invalid geometry')
 m.shade_smooth();return obj(name,m,collection)
def marker(name,p):
 o=obj(name,None,'Survey');o.location=p;o.empty_display_type='SPHERE';o.empty_display_size=.018;return o
c=D.cameras.new('Reference');cam=obj('Reference',c,'Survey');S.camera=cam
c.show_background_images=True;bg=c.background_images.new();bg.image=asset;bg.alpha=.55;bg.display_depth='BACK'
c.sensor_fit='HORIZONTAL';c.clip_start=.01;c.clip_end=1000
S['scale_evidence']=a.get('scale_evidence','provisional')
S['reference_kind']=a['mode']
if a['mode']=='perspective':
 from mathutils import Matrix
 if a['size']!=[W,H]:raise ValueError('Camera image dimensions changed')
 c.lens=a['f_px']*c.sensor_width/W
 cam.matrix_world=Matrix(a['camera_world'])
 for pt in a['points']:marker(pt['name'],pt['xyz'])
else:
 if a['mode']!='side':raise ValueError('Expected side or perspective')
 uf,vf=a['front'];ur,vr=a['rear'];wb=a['wheelbase']
 if wb<=0 or abs(uf-ur)<10 or abs(vf-vr)>abs(uf-ur)*.015:raise ValueError('Level the side view first and check wheel centers')
 direction=1 if uf<ur else -1
 scale=wb/abs(uf-ur);ground=a['ground']
 X=lambda u:direction*(uf-u)*scale
 Z=lambda v:(ground-v)*scale
 c.type='ORTHO';c.ortho_scale=W*scale
 cam.location=(X(W/2),direction*max(10,W*scale),Z(H/2))
 cam.rotation_euler=Vector((0,-direction,0)).to_track_quat('-Z','Y').to_euler()
 S['metres_per_pixel']=scale
 for name,u,v in a.get('marks',[]):marker(name,(X(u),0,Z(v)))
 # Rows give a longitudinal pixel and matched transverse rails as [half width in m, pixel row].
 rows=sorted(a['rails'],key=lambda r:X(r[0]));k=len(rows[0])-1
 if k<3 or len(rows)<3 or len(set(r[0] for r in rows))!=len(rows):raise ValueError('Need distinct stations and at least three rails')
 if not all(len(r)==k+1 and r[-1][0]==0 and all(y>=0 for y,v in r[1:]) for r in rows):raise ValueError('Inconsistent sections or missing centerline')
 vertices=[(X(r[0]),y,Z(v)) for r in rows for y,v in r[1:]]
 faces=[(i,i+1,i+1+k,i+k) for i in range(len(vertices)-k) if i%k!=k-1]
 shell=mesh('01 Shell cage',vertices,faces,'Design')
 mod=shell.modifiers.new('Vehicle center','MIRROR');mod.use_axis=(False,True,False);mod.use_clip=True;mod.merge_threshold=.00001
 sub=shell.modifiers.new('Curvature','SUBSURF');sub.levels=2;sub.render_levels=2
 for axle,x,v,track in [('F',0,vf,a['front_track']),('R',-wb,vr,a['rear_track'])]:
  radius=Z(v);w=a['tire_width']/2
  if min(radius,w,track)<=0:raise ValueError('Check ground and track')
  for sign in (-1,1):
   n=96;name=axle+('L' if sign>0 else 'R')
   verts=[(radius*math.cos(j*math.tau/n),y,radius*math.sin(j*math.tau/n)) for j in range(n) for y in (-w,w)]
   faces=[(i,i+1,(i+3)%(2*n),(i+2)%(2*n)) for i in range(0,2*n,2)]
   wheel=mesh('Envelope.'+name,verts,faces,'Survey')
   wheel.location=(x,sign*track/2,radius);wheel.display_type='WIRE';wheel.show_in_front=True;wheel.hide_render=True
   marker('Hub.'+name,wheel.location)
 b.context.view_layer.objects.active=shell;shell.select_set(True)
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
b.ops.wm.save_as_mainfile(filepath=str(dst))
