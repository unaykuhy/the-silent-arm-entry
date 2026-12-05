"""THE SILENT ARM — original Blender 4.5 atelier, authored for this entry."""
import bpy
import math
import random
from mathutils import Vector
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'game' / 'assets'
RNG = random.Random(40319)
INK = (0.016, 0.033, 0.073)
GOLD = (0.83, 0.47, 0.12)
PALE = (0.78, 0.87, 0.91)
TEAL = (0.04, 0.65, 0.77)


def clean():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for collection in list(bpy.data.collections):
        if collection.name != 'Collection' and not collection.objects:
            bpy.data.collections.remove(collection)


def material(name, color, metallic=0.0, rough=0.4, emission=0.0, texture=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = rough
    if emission:
        bsdf.inputs['Emission Color'].default_value = (*color, 1)
        bsdf.inputs['Emission Strength'].default_value = emission
    if texture:
        noise = nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 32
        noise.inputs['Detail'].default_value = 4
        noise.inputs['Roughness'].default_value = 0.75
        bump = nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = texture
        bump.inputs['Distance'].default_value = 0.055
        mat.node_tree.links.new(noise.outputs['Fac'], bump.inputs['Height'])
        mat.node_tree.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
        ramp = nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.12
        ramp.color_ramp.elements[0].color = (*(v * 0.45 for v in color), 1)
        ramp.color_ramp.elements[1].position = 0.85
        ramp.color_ramp.elements[1].color = (*color, 1)
        mat.node_tree.links.new(noise.outputs['Fac'], ramp.inputs[0])
        mat.node_tree.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    return mat


def palette():
    return {
        'ink': material('Midnight enamel', INK, .6, .29, texture=.15),
        'steel': material('Brushed gunmetal', (.13, .19, .23), .85, .32, texture=.15),
        'gold': material('Lantern brass', GOLD, .72, .28, texture=.08),
        'white': material('Ivory ceramic', PALE, .35, .29, texture=.08),
        'glass': material('Polarized star-map glass', (.015, .12, .19), .85, .12),
        'cyan': material('Ion cyan', (.07, .76, 1), .2, .22, 6),
        'amber': material('Lantern amber', (1, .34, .045), .2, .25, 5),
        'black': material('Carbon', (.008, .013, .021), .25, .48, texture=.12),
        'red': material('Coral repair patch', (.58, .11, .065), .5, .36, texture=.2),
    }


def finish(obj, name, mat, bevel=0.0, smooth=False):
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new('Manufactured edge radii', 'BEVEL')
        mod.width = bevel
        mod.segments = 3
        mod = obj.modifiers.new('Weighted corner normals', 'WEIGHTED_NORMAL')
    if smooth and obj.type == 'MESH':
        for face in obj.data.polygons:
            face.use_smooth = True
    return obj


def box(name, loc, scale, mat, bevel=.07, rotation=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if rotation:
        obj.rotation_euler = rotation
    return finish(obj, name, mat, bevel)


def sphere(name, loc, scale, mat, segments=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=1, location=loc)
    obj = bpy.context.object
    obj.scale = scale
    return finish(obj, name, mat, smooth=True)


def ico(name, loc, scale, mat, subdivisions=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdivisions, radius=1, location=loc)
    obj = bpy.context.object
    obj.scale = scale
    return finish(obj, name, mat)


def cylinder(name, loc, radius, depth, mat, rotation=None, vertices=32, r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius,
                                  radius2=radius if r2 is None else r2,
                                  depth=depth, location=loc)
    obj = bpy.context.object
    if rotation:
        obj.rotation_euler = rotation
    return finish(obj, name, mat, .025, True)


def beam(name, a, b, radius, mat, vertices=12):
    a, b = Vector(a), Vector(b)
    obj = cylinder(name, (a+b)/2, radius, (b-a).length, mat, vertices=vertices)
    obj.rotation_euler = (b-a).to_track_quat('Z', 'Y').to_euler()
    return obj


def line(name, points, radius, mat):
    curve = bpy.data.curves.new(name, 'CURVE')
    curve.dimensions = '3D'
    curve.resolution_u = 2
    curve.bevel_depth = radius
    curve.bevel_resolution = 3
    spline = curve.splines.new('POLY')
    spline.points.add(len(points)-1)
    for p, co in zip(spline.points, points):
        p.co = (*co, 1)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def ring(name, loc, radius, tube, mat, rotation=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=tube,
                                   major_segments=48, minor_segments=8, location=loc)
    obj = bpy.context.object
    if rotation:
        obj.rotation_euler = rotation
    return finish(obj, name, mat, smooth=True)


def mesh(name, verts, faces, mat, bevel=.04, smooth=False):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    return finish(obj, name, mat, bevel, smooth)


def hull(name, stations, mat):
    """Eight-sided loft: stations are longitudinal Y, half width, half height, Z."""
    verts = []
    profile = [(-.72,-1),(.72,-1),(1,-.4),(1,.45),(.62,1),(-.62,1),(-1,.45),(-1,-.4)]
    for y, w, h, z in stations:
        verts.extend((x*w, y, z+v*h) for x,v in profile)
    faces = [tuple(range(7,-1,-1))]
    for s in range(len(stations)-1):
        for j in range(8):
            k=s*8+j
            faces.append((k,s*8+(j+1)%8,(s+1)*8+(j+1)%8,k+8))
    faces.append(tuple((len(stations)-1)*8+j for j in range(8)))
    return mesh(name, verts, faces, mat, .07)


def wing(name, outline, z, thickness, mat):
    verts = [(x,y,z) for x,y in outline] + [(x,y,z-thickness) for x,y in outline]
    n=len(outline)
    faces=[tuple(range(n)),tuple(range(n*2-1,n-1,-1))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return mesh(name, verts, faces, mat, .05)


def text3d(body, loc, size, mat, rotation=(0,0,0), align='CENTER'):
    curve=bpy.data.curves.new('Engraving '+body, 'FONT')
    curve.body=body
    curve.size=size
    curve.align_x=align
    curve.extrude=.001
    obj=bpy.data.objects.new('Engraving '+body, curve)
    bpy.context.collection.objects.link(obj)
    obj.location=loc
    obj.rotation_euler=rotation
    obj.data.materials.append(mat)
    return obj


def light(name, loc, energy, color, size=5, target=(0,0,0)):
    data=bpy.data.lights.new(name, 'AREA')
    data.energy=energy
    data.color=color
    data.shape='DISK'
    data.size=size
    obj=bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location=loc
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    return obj


def camera(loc, target=(0,0,0), ortho=11, lens=45):
    obj=bpy.data.objects.get('Camera')
    if not obj:
        data=bpy.data.cameras.new('Camera')
        obj=bpy.data.objects.new('Camera', data)
        bpy.context.collection.objects.link(obj)
    obj.location=loc
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    obj.data.type='ORTHO' if ortho else 'PERSP'
    obj.data.ortho_scale=ortho or 10
    obj.data.lens=lens
    bpy.context.scene.camera=obj
    return obj


def setup(width=960, height=720, transparent=True, samples=24):
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=samples
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=5
    scene.cycles.diffuse_bounces=2
    scene.cycles.glossy_bounces=3
    scene.cycles.transparent_max_bounces=4
    scene.render.threads_mode='FIXED'
    scene.render.threads=4
    scene.render.resolution_x=width
    scene.render.resolution_y=height
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.image_settings.color_depth='8'
    scene.render.image_settings.compression=65
    scene.render.film_transparent=transparent
    scene.world.color=(.025,.025,.025)
    scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.035,.055,.09,1)
    scene.world.node_tree.nodes['Background'].inputs[1].default_value=.35
    scene.view_settings.view_transform='AgX'
    scene.use_nodes=True
    tree=scene.node_tree
    tree.nodes.clear()
    source=tree.nodes.new('CompositorNodeRLayers')
    glow=tree.nodes.new('CompositorNodeGlare')
    glow.glare_type='FOG_GLOW'
    glow.quality='HIGH'
    glow.threshold=1.8
    glow.size=7
    out=tree.nodes.new('CompositorNodeComposite')
    tree.links.new(source.outputs['Image'],glow.inputs['Image'])
    tree.links.new(glow.outputs['Image'],out.inputs['Image'])
    scene.render.use_file_extension=True
    return scene


def studio(extent=10):
    light('Warm lantern key', (4,2,8), 1500, (1,.78,.52), 6)
    light('Cold stellar rim', (-5,-3,5), 1900, (.19,.56,1), 5)
    light('Top softbox', (0,-1,9), 950, (.72,.84,1), 7)
    light('Forward fill', (-1,6,3), 500, (.6,.81,1), 5)


def render(relative):
    path=ASSETS/relative
    path.parent.mkdir(parents=True,exist_ok=True)
    bpy.context.scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    print('FINISHED_ASSET',relative,flush=True)


def save(name):
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender'/name))


def args():
    import sys
    return sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
