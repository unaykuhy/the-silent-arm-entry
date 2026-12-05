"""Export authored rover parts around real joints for gait, hover and drill animation."""
import bpy,sys,struct,gzip
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]

def export(name):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender'/(name+'-rover.blend')))
    groups={'body':(Vector((0,0,0)),bytearray())}
    for ob in bpy.context.scene.objects:
        if ob.type=='MESH' and len(ob.data.polygons)>256:
            lod=ob.modifiers.new('Joint curvature preserving reduction','DECIMATE');lod.ratio=.42
    deps=bpy.context.evaluated_depsgraph_get();deps.update()
    for ob in list(bpy.context.scene.objects):
        if ob.type not in ['MESH','CURVE','FONT'] or ob.hide_render:continue
        key='body';pivot=Vector((0,0,0));center=ob.matrix_world@(sum((Vector(c) for c in ob.bound_box),Vector())/8)
        if name=='strider' and any(t in ob.name for t in ['articulated leg','climbing tibia','rotary hip','knee actuator','climbing foot','hydraulic piston']):
            side=1 if center.x>0 else -1;j=min(range(3),key=lambda j:abs(center.y-[-.85,0,.85][j]));key='leg-'+str((3 if side>0 else 0)+j);pivot=Vector((side*.67,[-.85,0,.85][j],.76))
        if name=='burrower':
            if 'road wheel' in ob.name:
                side=1 if center.x>0 else -1;j=min(range(5),key=lambda j:abs(center.y-(-1+j*.5)));key='wheel-'+str((5 if side>0 else 0)+j);pivot=Vector((side*1.14,-1+j*.5,.34))
            elif 'drill spindle' in ob.name or 'auger helix' in ob.name:key='drill';pivot=Vector((0,1.7,.66))
        if key not in groups:groups[key]=(pivot,bytearray())
        out=groups[key][1];ev=ob.evaluated_get(deps);me=ev.to_mesh()
        if not me:continue
        me.calc_loop_triangles();M=ob.matrix_world;N=M.to_3x3().inverted().transposed()
        for tri in me.loop_triangles:
            mat=me.materials[tri.material_index] if len(me.materials)>tri.material_index else None
            col=tuple(mat.diffuse_color[:3]) if mat else (.16,.22,.27);emit=0
            bs=mat.node_tree.nodes.get('Principled BSDF') if mat and mat.use_nodes else None
            if bs:col=tuple(bs.inputs['Base Color'].default_value[:3]);emit=min(1,bs.inputs['Emission Strength'].default_value*.16)
            for li in tri.loops:
                pos=M@me.vertices[me.loops[li].vertex_index].co-pivot;normal=(N@me.corner_normals[li].vector).normalized()
                out.extend(struct.pack('<10f',pos.x,pos.z,-pos.y,normal.x,normal.z,-normal.y,*col,emit))
        ev.to_mesh_clear()
    for key,(pivot,out) in groups.items():
        path=ROOT/'game/assets/meshes'/(name+'-'+key+'.mesh.gz')
        with gzip.GzipFile(filename=str(path),mode='wb',compresslevel=9,mtime=0) as f:f.write(out)
        print('ROVER_PART',name,key,len(out)//40,path.stat().st_size,flush=True)

for name in sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['strider','skimmer','burrower']:export(name)
