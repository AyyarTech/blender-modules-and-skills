"""Render named existing cameras from a saved Blender scene. Output goes to a fresh folder."""
import bpy as b, pathlib,sys,json,hashlib,time,math,re
S=b.context.scene
args=sys.argv[sys.argv.index('--')+1:]
config,folder=map(lambda p:pathlib.Path(p).resolve(),args)
cfg=json.loads(config.read_text(encoding='utf-8-sig'))
shots=cfg['shots']
if not b.app.background or not b.data.filepath or not shots:raise ValueError('Use a saved blend in background mode')
names=[s['name'] for s in shots]
if len(set(n.casefold() for n in names))!=len(names) or any(not re.fullmatch('[a-zA-Z0-9_-]+',n) for n in names):
    raise ValueError('Use distinct simple shot IDs')
if cfg.get('composite',False):raise ValueError('Use a reviewed compositor render separately')
for shot in shots:
    if 'camera' in shot and S.objects[shot['camera']].type!='CAMERA':raise ValueError(shot['name'])
folder.mkdir(parents=True,exist_ok=False)
R=S.render;R.engine='CYCLES';R.use_compositing=False;R.use_sequencer=False
R.use_border=False;R.resolution_percentage=100
R.use_file_extension=True
C=S.cycles;C.use_denoising=cfg.get('denoise',True);C.use_adaptive_sampling=True
C.adaptive_threshold=cfg.get('threshold',.015);C.seed=cfg.get('seed',17);C.use_animated_seed=False
if 'transform' in cfg:S.view_settings.view_transform=cfg['transform']
if 'look' in cfg:S.view_settings.look=cfg['look']
ev=S.view_settings.exposure
history=[]
for shot in shots:
    S.frame_set(shot.get('frame',1))
    if 'camera' in shot:S.camera=S.objects[shot['camera']]
    else:
        markers=[m.camera for m in S.timeline_markers if m.camera and m.frame==S.frame_current]
        if len(markers)!=1:raise ValueError('Specify a camera or one exact marker for '+shot['name'])
        S.camera=markers[0]
    if not S.camera or S.camera.type!='CAMERA':raise ValueError('No camera')
    w,h=shot.get('size',cfg.get('size',[1920,1080]))
    R.resolution_x=w;R.resolution_y=h
    R.film_transparent=shot.get('transparent',cfg.get('transparent',False))
    S.view_settings.exposure=shot.get('exposure',ev)
    C.samples=shot.get('samples',cfg.get('samples',128))
    R.image_settings.file_format='PNG'
    R.image_settings.color_mode='RGBA' if R.film_transparent else 'RGB'
    R.image_settings.color_depth='16'
    start=time.monotonic()
    path=folder/(shot['name']+'.png');R.filepath=str(path)
    if 'FINISHED' not in b.ops.render.render(write_still=True):raise RuntimeError('Render cancelled')
    if not path.is_file():raise RuntimeError('Missing PNG')
    image=b.data.images.load(str(path),check_existing=False)
    if tuple(image.size)!=(w,h):raise RuntimeError('Unexpected size')
    b.data.images.remove(image)
    if cfg.get('exr',False):
        R.image_settings.file_format='OPEN_EXR';R.image_settings.color_mode='RGBA'
        R.image_settings.color_depth='16';R.image_settings.exr_codec='ZIP'
        exr=path.with_suffix('.exr')
        b.data.images['Render Result'].save_render(str(exr),scene=S)
        if not exr.is_file():raise RuntimeError('Missing EXR')
    history.append(dict(name=shot['name'],frame=S.frame_current,camera=S.camera.name,
        size=[w,h],lens=S.camera.data.lens,engine=R.engine,sample_cap=C.samples,
        exposure=S.view_settings.exposure,transform=S.view_settings.view_transform,
        seconds=round(time.monotonic()-start,2),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    (folder/'renders.json').write_text(json.dumps(history,indent=2),encoding='utf8')
    print('Verified',history[-1])
