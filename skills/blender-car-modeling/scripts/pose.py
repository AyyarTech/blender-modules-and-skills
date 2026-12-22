"""Fit a pinhole camera to tentative landmarks. Python with numpy and opencv-python."""
import sys,json,pathlib,math
import numpy as np, cv2
src,dst=map(lambda s:pathlib.Path(s).resolve(),sys.argv[1:])
if dst.exists() or dst.suffix!='.json':raise ValueError('Provide a fresh JSON path')
a=json.loads(src.read_text(encoding='utf-8-sig'))
im=(src.parent/a['image']).resolve()
img=cv2.imdecode(np.fromfile(im,dtype=np.uint8),cv2.IMREAD_UNCHANGED)
h,w=img.shape[:2];points=a['points']
X=np.array([p['xyz'] for p in points],float);uv=np.array([p['uv'] for p in points],float)
fit=np.array([not p.get('holdout',False) for p in points],bool)
x=X[fit];u=uv[fit]
if len(x)<6 or np.linalg.matrix_rank(x-x.mean(0))<3:raise ValueError('Need at least six noncoplanar fit points. Use manual matching for weaker evidence.')
def solve(f):
 K=np.array([[f,0,w/2],[0,f,h/2],[0,0,1.]],float)
 try:ok,r,t=cv2.solvePnP(x,u,K,None,flags=cv2.SOLVEPNP_ITERATIVE)
 except cv2.error:return None
 if not ok:return None
 R=cv2.Rodrigues(r)[0];v=X@R.T+t.reshape(3)
 if np.min(v[:,2])<=0:return None
 err=np.linalg.norm((v@K.T)[:,:2]/v[:,2:]-uv,axis=1)
 rms=lambda sel:float(np.sqrt(np.mean(err[sel]**2)))
 world=np.eye(4);world[:3,:3]=R.T@np.diag([1.,-1.,-1.]);world[:3,3]=-R.T@t.reshape(3)
 return dict(f_px=float(f),fit_rms_px=rms(fit),holdout_rms_px=rms(~fit) if (~fit).any() else None,camera_world=world.tolist(),errors_px=err.tolist())
fs=[a['f_px']] if 'f_px' in a else np.geomspace(.42*w,4*w,90)
results=[v for f in fs if (v:=solve(f)) is not None]
if not results:raise ValueError('No valid camera. Recheck labels and initial dimensions.')
best=min(results,key=lambda v:v['fit_rms_px'])
if len(fs)>1:
 more=[v for f in np.linspace(.975*best['f_px'],1.025*best['f_px'],51) if (v:=solve(f)) is not None]
 best=min([best]+more,key=lambda v:v['fit_rms_px'])
 print('Near search boundary:',best['f_px']<=min(fs)*1.03 or best['f_px']>=max(fs)*.97)
a.update(best);a.update(mode='perspective',image=str(im),size=[w,h])
dst.write_text(json.dumps(a,indent=2),encoding='utf8')
print(best)
