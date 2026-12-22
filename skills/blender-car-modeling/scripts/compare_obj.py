"""Blender background exact ordered mesh comparison with fresh OBJ import."""
import bpy as b, sys, pathlib, numpy as np, json, hashlib, math
argv=sys.argv[sys.argv.index('--')+1:]
path,out=map(lambda x:pathlib.Path(x).resolve(),argv[:2])
cfg=json.loads(pathlib.Path(argv[2]).read_text(encoding='utf-8-sig')) if len(argv)>2 else {}
if out in (path,pathlib.Path(b.data.filepath).resolve()) or out.suffix!='.json': raise ValueError('Choose a JSON report')
def read(seq,attr,size,dtype='f'):
 a=np.empty(len(seq)*size,dtype=dtype)
 seq.foreach_get(attr,a)
 return a.reshape(-1,size)
def digest(a):return hashlib.sha256(a.tobytes()).hexdigest()
def material(m):
 if not m:return None
 bs=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None) if m.node_tree else None
 return [m.name,list(m.diffuse_color),[(s.identifier,s.default_value if isinstance(s.default_value,(float,int,str)) else list(s.default_value)) for s in bs.inputs if s.type in ('VALUE','RGBA','VECTOR')] if bs else []]
def snapshot():
 data={};dg=b.context.evaluated_depsgraph_get()
 for obj in b.context.scene.objects:
  if obj.type!='MESH':continue
  name=obj.get('source',obj.name)
  if name in data:raise ValueError('Expected one object per group: '+name)
  o=obj.evaluated_get(dg);m=o.to_mesh()
  try:
   M=np.array(o.matrix_world);v=read(m.vertices,'co',3);xyz=v@M[:3,:3].T+M[:3,3]
   data[name]=(xyz,dict(vertices=len(v),faces=len(m.polygons),tris=len(m.loop_triangles),local=digest(v),matrix=M.tolist(),hidden=bool(obj.hide_render or obj.hide_viewport),edges=digest(read(m.edges,'vertices',2,'i')),loop_vertices=digest(read(m.loops,'vertex_index',1,'i')),face_sizes=digest(read(m.polygons,'loop_total',1,'i')),smooth=digest(read(m.polygons,'use_smooth',1,'?')),uv=[digest(read(t.data,'uv',2)) for t in m.uv_layers],normals=digest(read(m.corner_normals,'vector',3)),indices=digest(read(m.polygons,'material_index',1,'i')),slots=[material(x.material) for x in o.material_slots]))
  finally:o.to_mesh_clear()
 return data
target=snapshot()
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.wm.obj_import(filepath=str(path),**cfg.get('import',{'use_split_groups':True}))
for o in b.context.selected_objects:
 if 'rotation_z_deg' in cfg:o.rotation_euler=(0,0,math.radians(cfg['rotation_z_deg']))
 if 'translation' in cfg:o.location=cfg['translation']
b.context.view_layer.update()
ref=snapshot();rows=[]
for name in sorted(set(ref)&set(target)):
 a,x=ref[name];c,y=target[name];err=np.linalg.norm(a-c,axis=1) if a.shape==c.shape else None
 rows.append(dict(group=name,vertices=x['vertices'],faces=x['faces'],tris=x['tris'],changed=[k for k in x if x[k]!=y[k]],max_BU=float(err.max(initial=0)) if err is not None else None,world_equal=np.array_equal(a,c)))
v=np.vstack([q[0] for q in ref.values()])
report=dict(source=path.name,config=cfg,groups=len(rows),missing=sorted(set(ref)-set(target)),extra=sorted(set(target)-set(ref)),extent_BU=np.ptp(v,axis=0).tolist(),changed=sum(bool(q['changed'] or not q['world_equal']) for q in rows),**{k:sum(r[k] for r in rows) for k in ['vertices','faces','tris']})
report['pass']=bool(rows) and not any(report[k] for k in ['changed','missing','extra'])
print(report);report['parts']=rows;out.write_text(json.dumps(report,indent=2),encoding='utf-8')
if not report['pass']:raise ValueError('See mismatches in JSON')
