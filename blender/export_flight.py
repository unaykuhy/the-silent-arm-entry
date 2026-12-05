"""Export the four authored Tier 1 spacecraft as compressed triangle streams, never JSON."""
import bpy,sys,struct,gzip
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def export(name):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender'/f'{name}.blend'))
    out=bytearray();count=0
    for ob in bpy.context.scene.objects:
        if ob.type=='MESH' and len(ob.data.polygons)>256:
            lod=ob.modifiers.new('Flight mesh curvature-preserving reduction','DECIMATE');lod.ratio=.55
    deps=bpy.context.evaluated_depsgraph_get();deps.update()
    for ob in list(bpy.context.scene.objects):
        if ob.type not in ['MESH','CURVE','FONT'] or ob.hide_render:continue
        ev=ob.evaluated_get(deps);me=ev.to_mesh()
        if not me:continue
        me.calc_loop_triangles();M=ob.matrix_world;N=M.to_3x3().inverted().transposed()
        for tri in me.loop_triangles:
            mat=me.materials[tri.material_index] if len(me.materials)>tri.material_index else None
            col=(.16,.22,.27);emit=0
            if mat:
                col=tuple(mat.diffuse_color[:3])
                bs=mat.node_tree.nodes.get('Principled BSDF') if mat.use_nodes else None
                if bs:
                    col=tuple(bs.inputs['Base Color'].default_value[:3])
                    emit=min(1,bs.inputs['Emission Strength'].default_value*.16)
            for li in tri.loops:
                v=me.vertices[me.loops[li].vertex_index];pos=M@v.co;normal=(N@me.corner_normals[li].vector).normalized()
                # Blender +Y is the ship nose. Flight coordinates use -Z forward, +Y up.
                out.extend(struct.pack('<10f',pos.x,pos.z,-pos.y,normal.x,normal.z,-normal.y,*col,emit));count+=1
        ev.to_mesh_clear()
    target=ROOT/'game/assets/meshes'/f'{name}.mesh.gz';target.parent.mkdir(parents=True,exist_ok=True)
    with gzip.open(target,'wb',compresslevel=9) as f:f.write(out)
    print('EXPORTED',name,count,len(out),target.stat().st_size,flush=True)

for name in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['wren','squall','anvil','argus']):export(name)
