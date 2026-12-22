"""Blender -b --factory-startup car.blend -P audit.py -- report.json"""
import bpy as b, sys, json, numpy as np, pathlib
dg=b.context.evaluated_depsgraph_get()
rows=[]
for src in b.context.scene.objects:
 if src.type!='MESH' or src.hide_render: continue
 o=src.evaluated_get(dg)
 m=o.to_mesh()
 try:
  if not len(m.vertices):continue
  def read(seq,name,size=1,dtype='f'):
   a=np.empty(len(seq)*size,dtype=dtype)
   seq.foreach_get(name,a)
   return a.reshape(-1,size) if size>1 else a
  M=np.array(o.matrix_world)
  v=read(m.vertices,'co',3)@M[:3,:3].T+M[:3,3]
  counts=read(m.polygons,'loop_total',1,'i')
  usage=np.bincount(read(m.loops,'edge_index',1,'i'),minlength=len(m.edges))
  dots=(read(m.polygons,'normal',3)[np.arange(len(counts)).repeat(counts)]*read(m.corner_normals,'vector',3)).sum(1)
  rows.append(dict(name=o.name,group=src.get('source',''),collection=src.users_collection[0].name,lo=v.min(0).tolist(),hi=v.max(0).tolist(),center=((v.min(0)+v.max(0))/2).tolist(),vertices=len(v),faces=len(counts),quads=int((counts==4).sum()),tris=len(m.loop_triangles),boundary=int((usage==1).sum()),multi=int((usage>2).sum()),wire=int((usage==0).sum()),opposed=int((dots<-.05).sum()),tiny=int((read(m.polygons,'area')<1e-12).sum()),negative=bool(np.linalg.det(M[:3,:3])<0),uv=len(m.uv_layers),materials=[x.name if x else None for x in m.materials]))
 finally:o.to_mesh_clear()
def extent(items):
 return (np.max([r['hi'] for r in items],0)-np.min([r['lo'] for r in items],0)).tolist()
summary={k:sum(r[k] for r in rows) for k in 'vertices faces quads tris boundary multi wire opposed tiny negative'.split()}
summary.update(objects=len(rows),size_BU=extent(rows),unit_scale=b.context.scene.unit_settings.scale_length,packed=[i.name for i in b.data.images if i.packed_file])
print(summary)
pathlib.Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(dict(summary=summary,parts=rows),indent=2),encoding='utf8')
