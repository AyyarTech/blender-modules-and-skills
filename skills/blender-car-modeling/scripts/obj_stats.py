"""Audit polygonal OBJ files with global indices. python obj_stats.py car.obj report.json"""
import collections as c,sys,json,pathlib
def scan(path):
 counts=c.Counter()
 obj=group=mat=''
 groups={}
 with path.open(encoding='utf-8-sig',errors='replace') as f:
  for line in f:
   a=line.partition('#')[0].split()
   if not a:continue
   op,*args=a
   counts[op]+=1
   if op=='o':obj=' '.join(args)
   if op=='g':group=' '.join(args)
   if op=='usemtl':mat=' '.join(args)
   if op!='f':continue
   key=(obj,group)
   if key not in groups:groups[key]=dict(object=obj,group=group,sides=c.Counter(),materials=c.Counter(),tris=0,repeated=0)
   r=groups[key]
   ids=[int(x.split('/')[0]) for x in args]
   ids=[i if i>=0 else counts['v']+1+i for i in ids]
   r['repeated']+=int(len(set(ids))!=len(ids))
   r['sides'][len(ids)]+=1
   r['materials'][mat]+=1
   r['tris']+=max(0,len(ids)-2)
 return dict(tokens=counts,sides=sum((r['sides'] for r in groups.values()),c.Counter()),groups=list(groups.values()),nominal_tris=sum(r['tris'] for r in groups.values()),repeated=sum(r['repeated'] for r in groups.values()))
if __name__=='__main__':
 path,out=map(pathlib.Path,sys.argv[1:])
 if out.resolve()==path.resolve():raise ValueError('Choose a separate output')
 out.write_text(json.dumps(scan(path),indent=2),encoding='utf8')
