"""Correct visible ship lettering and recover chase silhouettes."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from revision import *
import fleet

def ship(name):
    clean();p=palette();fleet.BUILDERS[name](p)
    if name=='dromedary':
        hump=bpy.data.objects['Humped reserve tank'];hump.scale=(.43,.64,.36);hump.location=(0,-.65,.68)
        for ob in bpy.data.objects:
            if 'Caravan pennant' in ob.name:ob.location.x-=.65
    if name=='shade':
        mat=bpy.data.materials.get('Shade obsidian interference skin')
        bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=.7;bs.inputs['Roughness'].default_value=.28
        for node in mat.node_tree.nodes:
            if node.type=='VALTORGB':
                node.color_ramp.elements[0].color=(.008,.015,.028,1);node.color_ramp.elements[1].color=(.025,.045,.075,1)
    production(960,720,True,16);studio()
    light('Chase readable upper hull',(1,-5,7),1150,(.52,.7,1),6)
    extent=9.6
    for view,position in [('hero',(7.8,11.2,7.8)),('chase',(1.1,-12,5.6))]:
        camera(position,(0,0,.15),extent)
        for ob in list(bpy.data.objects):
            if ob.type=='FONT':bpy.data.objects.remove(ob,do_unlink=True)
        if name!='shade':
            if view=='hero':
                location={'wren':(1.45,-.9,.40),'anvil':(1.10,.20,.94),'dromedary':(1.05,-.35,1.10)}[name]
            else:
                location=(0,-1.75,.87) if name!='dromedary' else (0,-1.9,1.12)
            mark=face_camera_text(name.upper(),location,.30 if name!='dromedary' else .255,p['white'])
            bpy.context.view_layer.update()
            rot=bpy.context.scene.camera.rotation_euler
            offset=rot.to_matrix()@Vector((0,.11,-.025))
            plaque=box(name+' mounted identification plate',Vector(location)+offset,(mark.dimensions.x+.16,.40,.035),p['ink'],.035)
            plaque.rotation_euler=rot
        if view=='hero':save(name+'.blend')
        render('ships/'+name+'-'+view+'.png')

if __name__=='__main__':
    for name in args() or ['wren','anvil','shade','dromedary']:ship(name)
