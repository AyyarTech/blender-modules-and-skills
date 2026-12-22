"""Compare measured mesh landmarks to photo pixels through the active Blender camera."""
import bpy as b,pathlib,sys,json,math
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
src,out=map(lambda s:pathlib.Path(s).resolve(),sys.argv[sys.argv.index('--')+1:])
if out.exists() or out.suffix!='.json':raise ValueError('Choose a fresh JSON report')
a=json.loads(src.read_text(encoding='utf-8-sig'))
S=b.context.scene;cam=S.camera;dg=b.context.evaluated_depsgraph_get()
if S.render.use_border:raise ValueError('Disable render border')
w,h=S.render.resolution_x,S.render.resolution_y
if a.get('size',[w,h])!=[w,h]:raise ValueError('Check original pixel dimensions')
results=[]
for pt in a['points']:
 o=S.objects[pt.get('object',pt['name'])].evaluated_get(dg)
 if 'vertex' in pt:v=o.matrix_world@o.data.vertices[pt['vertex']].co
 elif 'local' in pt:v=o.matrix_world@Vector(pt['local'])
 else:v=o.matrix_world.translation
 p=world_to_camera_view(S,cam,v)
 if p.z<=0:raise ValueError('Point behind camera')
 uv=[p.x*w,(1-p.y)*h];d=[i-j for i,j in zip(uv,pt['uv'])]
 results.append(dict(name=pt['name'],object=o.name,uv=uv,delta_px=d,error_px=math.hypot(*d),holdout=pt.get('holdout',False)))
if not results:raise ValueError('No checks')
summary={'max_px':max(p['error_px'] for p in results)}
for flag,label in [(False,'fit'),(True,'holdout')]:
 r=[p['error_px'] for p in results if p['holdout']==flag]
 if r:summary[label+'_rms_px']=math.sqrt(sum(i*i for i in r)/len(r))
print(summary);out.write_text(json.dumps(dict(summary=summary,landmarks=results),indent=2),encoding='utf8')
