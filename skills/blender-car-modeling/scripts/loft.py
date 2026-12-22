"""Run in Blender with -- sections.json output.blend. Writes a new guide scene only."""
import bpy as b,json,pathlib,sys
src,dst=map(pathlib.Path,sys.argv[sys.argv.index('--')+1:])
if dst.exists() or dst.suffix!='.blend':raise ValueError('Provide a new .blend output path')
a=json.loads(src.read_text(encoding='utf-8-sig'))
rows=a['stations']
assert len(rows)>=3 and all(i[0]<j[0] for i,j in zip(rows,rows[1:]))
k=len(rows[0])-1
assert k>=3 and all(len(r)==k+1 and r[-1][0]==0 and all(y>=0 for y,z in r[1:]) for r in rows)
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene;S.unit_settings.system='METRIC'
def part(n,v,f):
 m=b.data.meshes.new(n);m.from_pydata(v,[],f);m.update()
 o=b.data.objects.new(n,m);S.collection.objects.link(o);m.shade_smooth()
 return o
v=[(r[0],y,z) for r in rows for y,z in r[1:]]
f=[(i,i+1,i+1+k,i+k) for i in range(len(v)-k) if i%k!=k-1]
o=part('Shell guide',v,f)
mod=o.modifiers.new('Across Y','MIRROR');mod.use_axis=(False,True,False);mod.use_clip=True;mod.merge_threshold=.00001
sub=o.modifiers.new('Surface','SUBSURF');sub.levels=2;sub.render_levels=2
import math
for idx,(x,track) in enumerate([(0,a['front_track']),(-a['wheelbase'],a['rear_track'])]):
 for sign in (-1,1):
  rad=a['radius'];w=a['tire_width']/2
  v=[(rad*math.cos(i*math.tau/64),y,rad*math.sin(i*math.tau/64)) for i in range(64) for y in (-w,w)]
  f=[(i,i+1,(i+3)%128,(i+2)%128) for i in range(0,128,2)]
  wheel=part(('Rear' if idx else 'Front')+('.L' if sign>0 else '.R'),v,f)
  wheel.location=(x,sign*track/2,rad);wheel.display_type='WIRE';wheel.show_in_front=True;wheel.hide_render=True
b.context.view_layer.objects.active=o;o.select_set(True)
b.ops.wm.save_as_mainfile(filepath=str(dst.absolute()))
