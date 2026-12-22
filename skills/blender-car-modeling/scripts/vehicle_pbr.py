"""Blender 5.3. Build a new Principled graph from a vehicle surface definition."""
from pathlib import Path
import bpy, math

SOCKETS={'color':'Base Color','roughness':'Roughness','metallic':'Metallic',
         'opacity':'Alpha','emission':'Emission Color','coat':'Coat Weight',
         'coat_roughness':'Coat Roughness','transmission':'Transmission Weight',
         'sheen':'Sheen Weight','ior':'IOR','emission_strength':'Emission Strength',
         'anisotropy':'Anisotropic','subsurface':'Subsurface Weight'}
EXTRA={'normal','height','gloss','orm','ao','bump','coat_normal'}

def surface(name, values, maps=None, *, uv='', repeat=(1.,1.), normal_y='GL',
            strength=1., method='BUMP', height_mm=None, midlevel=.5,
            bump_mm=.06, pack=True):
    """Map paths refer to ordinary RGB or grayscale files. Assign explicitly after building."""
    maps=maps or {}
    if set(values)-set(SOCKETS) or set(maps)-(set(SOCKETS)|EXTRA):
        raise ValueError('Unknown material field')
    if normal_y not in ('GL','DX') or method not in ('BUMP','DISPLACEMENT','BOTH'):
        raise ValueError('Check normal_y and method')
    if 'orm' in maps and {'ao','roughness','gloss','metallic'}&maps.keys():
        raise ValueError('Choose packed or individual channels')
    if 'gloss' in maps and 'roughness' in maps:raise ValueError('Conflicting roughness inputs')
    if method!='BUMP' and 'height' not in maps:raise ValueError('Missing displacement height')
    if 'height' in maps and (height_mm is None or height_mm<=0):raise ValueError('Specify positive height_mm')
    if method=='BUMP' and 'bump' in maps and 'height' in maps:raise ValueError('Avoid duplicate bump')
    if min(repeat)<=0 or len(repeat)!=2 or not 0<=midlevel<=1 or strength<0 or bump_mm<=0:
        raise ValueError('Check scale and strengths')
    paths={k:Path(v).expanduser().resolve(strict=True) for k,v in maps.items()}
    m=bpy.data.materials.new(name)
    if not m.node_tree:m.use_nodes=True
    m.displacement_method=method
    tree=m.node_tree
    link=tree.links.new
    bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
    bs.location=(350,280);out.location=(780,280)
    def node(t,x,y,label):
        n=tree.nodes.new('ShaderNode'+t);n.location=(x,y);n.label=label;return n
    for key,v in values.items():
        bs.inputs[SOCKETS[key]].default_value=(*v,1.) if key in ('color','emission') else v
    m.diffuse_color=bs.inputs['Base Color'].default_value
    if 'emission' in maps and 'emission_strength' not in values:bs.inputs['Emission Strength'].default_value=1.
    if paths:
        coords=node('UVMap',-1740,400,'Surface UV');coords.uv_map=uv
        mapping=node('Mapping',-1490,400,'Tile count')
        mapping.inputs['Scale'].default_value=(*repeat,1.)
        link(coords.outputs[0],mapping.inputs['Vector'])
    sources={}
    for i,(key,path) in enumerate(paths.items()):
        tex=node('TexImage',-1200,550-320*i,key)
        image=bpy.data.images.load(str(path),check_existing=False)
        image.colorspace_settings.name='sRGB' if key in ('color','emission') else 'Non-Color'
        if not all(image.size):raise ValueError('Unreadable image '+str(path))
        if pack:image.pack()
        tex.image=image;tex.extension='REPEAT'
        link(mapping.outputs[0],tex.inputs['Vector'])
        sources[key]=tex.outputs['Color']
    if 'orm' in sources:
        sep=node('SeparateColor',-785,430,'R AO   G Rough   B Metal')
        link(sources.pop('orm'),sep.inputs[0])
        for i,k in enumerate(('ao','roughness','metallic')):sources[k]=sep.outputs[i]
    if 'ao' in sources:
        ao=node('Math',-450,655,'AO for export only');ao.operation='MULTIPLY'
        ao.inputs[1].default_value=1;link(sources.pop('ao'),ao.inputs[0])
    if 'gloss' in sources:
        inv=node('Math',-470,370,'1 - gloss');inv.operation='SUBTRACT';inv.inputs[0].default_value=1.
        link(sources.pop('gloss'),inv.inputs[1]);sources['roughness']=inv.outputs[0]
    for key,source in sources.items():
        if key in SOCKETS:link(source,bs.inputs[SOCKETS[key]])
    def tangent(key,y):
        if key not in sources:return None
        data=sources[key]
        if normal_y=='DX':
            split=node('SeparateColor',-870,y,'DirectX')
            inv=node('Math',-670,y-80,'Invert green');inv.operation='SUBTRACT';inv.inputs[0].default_value=1
            join=node('CombineColor',-460,y,'OpenGL')
            link(data,split.inputs[0]);link(split.outputs[1],inv.inputs[1])
            for i in range(3):link(inv.outputs[0] if i==1 else split.outputs[i],join.inputs[i])
            data=join.outputs[0]
        normal=node('NormalMap',-220,y,key)
        normal.space='TANGENT';normal.uv_map=uv;normal.inputs['Strength'].default_value=strength
        link(data,normal.inputs['Color'])
        return normal.outputs[0]
    n=tangent('normal',-180)
    cn=tangent('coat_normal',-620)
    if cn is not None:link(cn,bs.inputs['Coat Normal'])
    if method!='BUMP':
        disp=node('Displacement',340,-1060,'Relief in meters')
        disp.space='WORLD';disp.inputs['Scale'].default_value=height_mm*.001
        disp.inputs['Midlevel'].default_value=midlevel
        link(sources['height'],disp.inputs['Height']);link(disp.outputs[0],out.inputs['Displacement'])
    if 'bump' in sources or (method=='BUMP' and 'height' in sources):
        bump=node('Bump',50,-370,'Fine relief')
        key='bump' if 'bump' in sources else 'height'
        bump.inputs['Distance'].default_value=(bump_mm if key=='bump' else height_mm)*.001
        link(sources[key],bump.inputs['Height'])
        if n is not None:link(n,bump.inputs['Normal'])
        n=bump.outputs[0]
    if n is not None:link(n,bs.inputs['Normal'])
    m['car_uv']=uv;m['car_mapped']=bool(paths)
    return m

def assign(o,mat,slot=0):
    """Use on a chosen mesh only. Avoid implicit changes to instances."""
    if o.type!='MESH' or slot<0 or slot>len(o.data.materials):raise ValueError(o.name)
    if mat.get('car_mapped'):
        layer=mat['car_uv']
        uv=o.data.uv_layers.get(layer) if layer else o.data.uv_layers.active
        if uv is None:raise ValueError('Missing UV on '+o.name)
    if o.data.users>1:o.data=o.data.copy()
    if slot==len(o.data.materials):o.data.materials.append(mat)
    else:o.data.materials[slot]=mat
    return mat
