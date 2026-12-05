"""Relight existing authored scenes with a hard stellar key; preserve all designs and labels."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from revision import *

NAMES=['kilnmoon','lowlight','dawnline','dustmere','kelana','orrery','rustwake','verdance','stormcrown','lattice']
SHIPS=['wren','squall','anvil','argus','shade','dromedary','layar','tessera','sawtooth','mothlight']

def starlight():
    sc=bpy.context.scene;cam=sc.camera
    for ob in list(sc.objects):
        if ob.type=='LIGHT':bpy.data.objects.remove(ob,do_unlink=True)
    bg=sc.world.node_tree.nodes.get('Background')
    if bg:bg.inputs[0].default_value=(.012,.022,.045,1);bg.inputs[1].default_value=.055
    direction=cam.rotation_euler.to_matrix()@Vector((-.72,.63,.72)).normalized()
    data=bpy.data.lights.new('Hard blue primary starlight','SUN');data.energy=3.0;data.color=(.65,.79,1);data.angle=.012
    ob=bpy.data.objects.new('Hard blue primary starlight',data);sc.collection.objects.link(ob)
    ob.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
    # A much weaker grazing rim separates the night-side silhouette from vacuum.
    rim=cam.rotation_euler.to_matrix()@Vector((.85,.1,-.6)).normalized()
    data=bpy.data.lights.new('Faint lantern rim','SUN');data.energy=.22;data.color=(1,.55,.20);data.angle=.025
    ob=bpy.data.objects.new('Faint lantern rim',data);sc.collection.objects.link(ob);ob.rotation_euler=(-rim).to_track_quat('-Z','Y').to_euler()
    sc.render.threads_mode='FIXED';sc.render.threads=4
    sc.cycles.samples=10;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3
    sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=2
    sc.use_nodes=False
    bpy.context.preferences.filepaths.save_version=0

def subject(name,kind):
    file=name+{'planet':'-planet','site':'-site','native':'-native','portrait':'-portrait','rover':'-rover','ship':''}[kind]
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender'/(file+'.blend')))
    starlight()
    save(file+'.blend')
    if kind=='ship':
        render('ships/'+name+'-hero.png')
        camera((1.1,-12,5.6),(0,0,.1),11 if name=='layar' else 9.6)
        # Text must face the chase camera too, never the back of a hero-facing plaque.
        for ob in bpy.context.scene.objects:
            if ob.type=='FONT':
                ob.rotation_euler=bpy.context.scene.camera.rotation_euler
                if name in ['wren','anvil','dromedary']:
                    ob.location=(0,-1.75,.87) if name!='dromedary' else (0,-1.9,1.12)
        starlight();render('ships/'+name+'-chase.png')
    else:
        folder={'planet':'worlds','site':'worlds','native':'natives','portrait':'portraits','rover':'rovers'}[kind]
        render(folder+'/'+name+('-'+kind if kind in ['planet','site'] else '')+'.png')
    print('VERIFICATION_READY',kind,name,flush=True)

if __name__=='__main__':
    kinds=args() or ['planet','site','portrait','native','ship','rover']
    for kind in kinds:
        for name in SHIPS if kind=='ship' else ['strider','skimmer','burrower'] if kind=='rover' else NAMES:
            subject(name,kind)
