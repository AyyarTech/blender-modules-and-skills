"""Blender modeling primitives. Coordinates in meters, local to the given parent."""
import math
import bpy
from mathutils import Vector

def module(name,collection,parent=None,pivot=(0,0,0),data=None):
    if bpy.data.objects.get(name):
        raise ValueError('Object already exists: '+name)
    o=bpy.data.objects.new(name,data)
    collection.objects.link(o)
    o.parent=parent
    o.location=pivot
    if data is None:
        o.empty_display_size=.055
    return o

def patch(name,rows,collection,parent=None,material=None,reverse=False,wrap=False,subd=0):
    """Connect equal-length sections. wrap joins the last section to the first."""
    nr=len(rows)
    nc=len(rows[0])
    if nr<(3 if wrap else 2) or nc<2 or any(len(row)!=nc for row in rows):
        raise ValueError('Insufficient or inconsistent rows')
    faces=[]
    for j in range(nr if wrap else nr-1):
        for k in range(nc-1):
            a=j*nc+k
            d=(j+1)%nr*nc+k
            q=(a,a+1,d+1,d)
            faces.append(q[::-1] if reverse else q)
    m=bpy.data.meshes.new(name)
    m.from_pydata([tuple(v) for row in rows for v in row],[],faces)
    m.update()
    if m.validate() or any(p.area<1e-12 for p in m.polygons):
        raise ValueError('Collapsed patch. Review rails: '+name)
    m.shade_smooth()
    if material:m.materials.append(material)
    o=module(name,collection,parent,data=m)
    if subd:
        mod=o.modifiers.new('Surface','SUBSURF')
        mod.levels=mod.render_levels=subd
    return o

def revolve(name,profile,collection,parent=None,material=None,segments=96,reverse=False):
    """(axial Y, radius) pairs. Increasing Y along tire crown gives outward normals."""
    if min(r for y,r in profile)<=0 or segments<3:
        raise ValueError('Use positive radii and cap the bore separately')
    angles=[i*math.tau/segments for i in range(segments)]
    rows=[[(r*math.cos(t),y,r*math.sin(t)) for y,r in profile] for t in angles]
    return patch(name,rows,collection,parent,material,reverse,True)

def trim(name,points,radius,collection,parent=None,material=None,closed=False):
    """Editable centerline with round profile for piping, bead and seals."""
    if len(points)<(3 if closed else 2) or radius<=0:raise ValueError(name)
    data=bpy.data.curves.new(name,'CURVE')
    data.dimensions='3D'
    data.bevel_depth=radius
    data.bevel_resolution=3
    data.use_fill_caps=True
    line=data.splines.new('POLY')
    line.points.add(len(points)-1)
    for p,v in zip(line.points,points):p.co=(*v,1)
    line.use_cyclic_u=closed
    if material:data.materials.append(material)
    return module(name,collection,parent,data=data)

def cast_skin(o,points,direction,max_distance=.5,stand_off=0):
    """World rays into one evaluated object. Misses are errors, never jump across panels."""
    target=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    M=target.matrix_world
    I=M.inverted()
    d=I.to_3x3()@Vector(direction).normalized()
    hits=[]
    for p in points:
        ok,v,n,_=target.ray_cast(I@Vector(p),d.normalized(),distance=max_distance*d.length)
        if not ok:raise ValueError('Missed '+o.name+' at '+str(p))
        hits.append(M@v+(I.to_3x3().transposed()@n).normalized()*stand_off)
    return hits

def finish(name,linear_rgb,roughness,metal=0,coat=0,sheen=0,grain_mm=0,relief_mm=.07,glass=0):
    """New procedural Principled material. Object scale should be one."""
    m=bpy.data.materials.new(name)
    if not m.node_tree:m.use_nodes=True
    m.diffuse_color=(*linear_rgb,1)
    tree=m.node_tree
    a=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED').inputs
    for k,v in [('Base Color',m.diffuse_color),('Roughness',roughness),('Metallic',metal),
                ('Coat Weight',coat),('Coat Roughness',.1),('Sheen Weight',sheen),
                ('Transmission Weight',glass),('IOR',1.5)]:a[k].default_value=v
    if grain_mm>0:
        def add(kind,x,y):
            node=tree.nodes.new('ShaderNode'+kind)
            node.location=(x,y)
            return node
        coord=add('TexCoord',-1000,0)
        noise=add('TexNoise',-770,0)
        noise.inputs['Scale'].default_value=1000/grain_mm
        noise.inputs['Detail'].default_value=2
        limits=add('MapRange',-490,170)
        limits.inputs[3].default_value=max(.01,roughness-.08)
        limits.inputs[4].default_value=min(1.,roughness+.08)
        normal=add('Bump',-465,-180)
        normal.inputs['Distance'].default_value=relief_mm/1000
        normal.inputs['Strength'].default_value=.4
        link=tree.links.new
        link(coord.outputs['Object'],noise.inputs['Vector'])
        link(noise.outputs['Fac'],limits.inputs[0])
        link(limits.outputs[0],a['Roughness'])
        link(noise.outputs['Fac'],normal.inputs['Height'])
        link(normal.outputs[0],a['Normal'])
    return m
