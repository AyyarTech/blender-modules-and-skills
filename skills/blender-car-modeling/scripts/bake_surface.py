"""Bake a single UV-mapped static mesh in a disposable Blender background session."""
import bpy as b, sys, pathlib,json,numpy as np
cfg_path,dest=map(lambda p:pathlib.Path(p).resolve(),sys.argv[sys.argv.index('--')+1:])
cfg=json.loads(cfg_path.read_text(encoding='utf-8-sig'))
S=b.context.scene
o=S.objects[cfg['target']]
if not b.app.background or o.type!='MESH' or o.hide_render:raise ValueError('Use a visible mesh and background Blender')
uv=o.data.uv_layers.get(cfg['uv'])
if not uv:raise ValueError('Specify a unique existing UV atlas')
if not o.material_slots or any(t.material is None or not t.material.node_tree for t in o.material_slots):raise ValueError('Check material slots')
passes=cfg.get('passes',['NORMAL','ROUGHNESS','AO'])
if not passes or set(passes)-{'NORMAL','ROUGHNESS','AO','BASE_COLOR','METALLIC','OPACITY','EMISSION','HEIGHT'}:raise ValueError('Unknown pass')
size=int(cfg.get('size',2048))
if size<16:raise ValueError('Check size')
coords=np.array([v.uv[:] for v in uv.data])
if not np.isfinite(coords).all() or coords.min() < -1e-5 or coords.max()>1.00001:raise ValueError('Atlas must be in 0–1')
o.data.uv_layers.active=uv
uv.active_render=True
dest.mkdir(exist_ok=False,parents=True)
b.ops.object.select_all(action='DESELECT')
o.select_set(True);b.context.view_layer.objects.active=o
S.render.engine='CYCLES';S.cycles.samples=cfg.get('samples',16)
opts=S.render.bake
opts.use_selected_to_active=False;opts.use_clear=True;opts.margin=int(cfg.get('margin',16))
opts.normal_space='TANGENT';opts.normal_r='POS_X';opts.normal_g='POS_Y';opts.normal_b='POS_Z'
opts.target='IMAGE_TEXTURES'
mats={slot.material for slot in o.material_slots}
for key in passes:
    image=b.data.images.new('Bake '+key,size,size,alpha=False,float_buffer=True)
    image.colorspace_settings.name='sRGB' if key=='BASE_COLOR' else 'Non-Color'
    swaps=[]
    for mat in mats:
        tree=mat.node_tree;nodes=tree.nodes
        if key in ('BASE_COLOR','METALLIC','OPACITY','EMISSION','HEIGHT','ROUGHNESS'):
            out=tree.get_output_node('CYCLES')
            if out is None or not out.inputs['Surface'].is_linked:raise ValueError('Missing Surface')
            old=out.inputs['Surface'].links[0].from_socket
            if old.node.type!='BSDF_PRINCIPLED':raise ValueError('Use a direct Principled surface or supply a custom bake branch')
            if key=='HEIGHT':
                if not out.inputs['Displacement'].is_linked:raise ValueError('HEIGHT needs a connected Displacement node')
                node=out.inputs['Displacement'].links[0].from_node
                if node.type!='DISPLACEMENT':raise ValueError('Scalar displacement only')
                src=node.inputs['Height']
            else:src=old.node.inputs[{'BASE_COLOR':'Base Color','METALLIC':'Metallic','ROUGHNESS':'Roughness','OPACITY':'Alpha','EMISSION':'Emission Color'}[key]]
            em=nodes.new('ShaderNodeEmission')
            if src.is_linked:tree.links.new(src.links[0].from_socket,em.inputs[0])
            else:
                value=src.default_value
                em.inputs[0].default_value=(value,value,value,1.) if src.type=='VALUE' else value
            tree.links.new(em.outputs[0],out.inputs['Surface']);swaps.append((tree,out,old,em))
        node=nodes.new('ShaderNodeTexImage');node.image=image
        for n in nodes:n.select=False
        node.select=True;nodes.active=node
    status=b.ops.object.bake(type='EMIT' if swaps else key,uv_layer=uv.name)
    if 'FINISHED' not in status:raise RuntimeError('Bake failed: '+key)
    for tree,out,old,em in swaps:
        tree.links.new(old,out.inputs['Surface']);tree.nodes.remove(em)
    ext='.png' if key=='BASE_COLOR' else '.exr'
    file=dest/(key+ext)
    image.file_format='PNG' if ext=='.png' else 'OPEN_EXR'
    image.filepath_raw=str(file);image.save()
    if not file.is_file():raise RuntimeError('File missing: '+key)
    print(key,file.stat().st_size)
