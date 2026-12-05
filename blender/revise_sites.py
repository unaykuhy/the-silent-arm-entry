"""Smooth colony terrain and bespoke landing infrastructure; no shared marker props."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import worlds
from revision import *
from revise_life import native
from worlds import WORLDS

def ground(name,colors,p):
    mat=material(name+' eroded surface',colors[1],rough=.86,texture=.42)
    seed=list(WORLDS).index(name)+2;vs=[(0,0,0)];fs=[];count=128;nr=48
    for j in range(1,nr+1):
        t=j/nr
        for i in range(count):
            a=i*math.tau/count
            edge=1+.10*math.sin(a*5+seed)+.06*math.sin(a*9-seed)
            x=math.cos(a)*10*t*edge;y=math.sin(a)*8.5*t*edge
            h=.13*n3(Vector((x,y,seed)),.6)+.09*math.sin(x*.7+y*.9)
            if name=='dustmere':h=.27*math.sin(x*.75+y*.3)*(t*.6+.4)
            if name in ['kelana','stormcrown']:h=-.15
            if t>.91:h-=((t-.91)/.09)**2*.9
            vs.append((x,y,h))
    for i in range(count):fs.append((0,1+i,1+(i+1)%count))
    for j in range(nr-1):
        for i in range(count):
            a=1+j*count+i;b=1+j*count+(i+1)%count;fs.append((a,b,b+count,a+count))
    ob=mesh(name+' organic surveyed island',vs,fs,mat,0,True)
    sol=ob.modifiers.new('Stratified island depth','SOLIDIFY');sol.thickness=.45
    if name in ['kelana','stormcrown']:
        sea=material(name+' continuous sea',colors[0],.3,.32,texture=.13)
        cylinder('Unbounded sea',(0,0,-1.35),90,.15,sea,vertices=128)
    rng=random.Random(name)
    for j in range(18):
        x=rng.uniform(-9,9);y=rng.uniform(4.5,7.5);h=rng.uniform(.8,3)
        organic(name+' eroded outcrop',(x,y,h*.35),(.6+rng.random(),.8,h),mat,.23,j+seed)
    return mat

def n3(v,s):return noise.noise_vector(v*s).x

_cylinder=worlds.cylinder
def smooth_cylinder(name,loc,radius,depth,mat,rotation=None,vertices=32,r2=None):
    return _cylinder(name,loc,radius,depth,mat,rotation,max(64,vertices),r2)

def smooth_ico(name,loc,scale,mat,subdivisions=2):
    return organic(name,loc,scale,mat,.13,len(bpy.data.objects)%41)

def surface(name):
    clean();p=palette();worlds.ground=ground;worlds.native=native
    worlds.ico=smooth_ico;worlds.cylinder=smooth_cylinder
    worlds.settlement(name,WORLDS[name],p)
    shared=['Landing platform','Landing pad lantern rim','Landing approach light','Lantern relay','Relay ','Survey marker','Engraving L-07','Engraving '+name.upper(),'Survey trail light']
    for ob in list(bpy.data.objects):
        if any(ob.name.startswith(prefix) for prefix in shared):bpy.data.objects.remove(ob,do_unlink=True)
    if name=='lowlight':
        for ob in list(bpy.data.objects):
            if 'Cave vault rib' in ob.name:
                points=[tuple(p.co[:3]) for p in ob.data.splines[0].points]
                bpy.data.objects.remove(ob,do_unlink=True)
                curve('Naturally eroded continuous cave vault',points,.38,bpy.data.materials[name+' site geology'] if name+' site geology' in bpy.data.materials else bpy.data.materials[name+' eroded surface'])
    # Ten different arrival landmarks and navigation hardware.
    accent=material(name+' arrival lantern',WORLDS[name][2],rough=.5,emission=.45)
    if name=='kilnmoon':
        for s in [-1,1]:
            capsule('Foundry unloading rail',(-4+s*.8,-2,.2),(-4+s*.8,1,.2),.07,p['steel'])
        box('Foundry quenching trough',(-4,-.4,.23),(1.3,1.8,.35),p['steel'],.18)
    elif name=='lowlight':
        for j in range(5):organic('Algae shore stepping stone',(-4+j*.6,-1+j*.22,.05),(.4,.5,.13),p['steel'],.15,j)
        curve('Suspended cave lantern chain',[(-5,1,3),(-4,1,2.5),(-3,1,3)],.025,p['gold'])
    elif name=='dawnline':
        cylinder('Observatory sundial',(-3,-1,.12),1.2,.22,p['white'],vertices=96)
        capsule('Sundial gnomon',(-3,-1,.23),(-3,-.6,1.1),.055,p['gold'])
        for j in range(12):
            a=j*math.tau/12;curve('Sundial hour ray',[(-3+math.cos(a)*.8,-1+math.sin(a)*.8,.25),(-3+math.cos(a)*1.08,-1+math.sin(a)*1.08,.25)],.015,p['gold'])
    elif name=='dustmere':
        for j in range(3):
            organic('Caravan engraved waystone',(-4+j*.8,-1,.4+j*.15),(.26,.23,.5+j*.12),p['white'],.16,j)
        curve('Caravan hitching rope',[(-5,0,.7),(-4,0,.4),(-3,0,.7)],.025,p['gold'])
    elif name=='kelana':
        for j in range(9):box('Tidal curved timber pier',(-4+j*.35,-1+math.sin(j*.3)*.5,.4),(.32,1,.10),p['gold'],.04,(0,0,math.cos(j*.3)*.2))
        organic('Coral mooring stone',(-4,-1,.15),(.45,.6,.4),accent,.2,3)
    elif name=='orrery':
        for j in range(5):
            a=j*math.tau/5;box('Concord docking petal',(-3+math.cos(a)*.8,-1+math.sin(a)*.8,.1),(.6,.7,.15),p['white'],.15,(0,0,a))
        sphere('Concord handshake terminal',(-3,-1,.5),(.25,.25,.45),p['steel'])
    elif name=='rustwake':
        box('Salvage rectangular cargo cradle',(-3,-1,.15),(2.3,1.5,.25),p['steel'],.15)
        # Visible triangulation, bearing and hanging hook connect the boom.
        sphere('Crane pivot bearing',(-2,3,4.7),(.23,)*3,p['steel'])
        capsule('Crane boom brace',(-2,3,3.4),(1.9,3,4.0),.055,p['steel'])
        curve('Crane load cable',[(1.9,3,4),(1.9,3,2.2),(1.9,3,1.5)],.018,p['black'])
        curve('Crane attached hook',[(1.9,3,1.5),(2.05,3,1.3),(2.18,3,1.45)],.04,p['gold'])
    elif name=='verdance':
        for j in range(7):
            a=j*2.4;organic('Garden stepping root',(-3+math.cos(a)*.9,-1+math.sin(a)*.9,.03),(.35,.3,.09),p['white'],.17,j)
        curve('Living trellis',[(-4,-.3,0),(-4,-.3,1.5),(-3,-.3,2),(-2,-.3,1.5),(-2,-.3,0)],.045,p['gold'])
    elif name=='stormcrown':
        for s in [-1,1]:
            capsule('Sky docking fork',(-3+s*.6,-2,.6),(-3+s*.6,0,.6),.09,p['gold'])
        organic('Sky mooring gas buoy',(-3,-1,2.0),(.4,.3,.6),accent,.025,4)
        curve('Gas buoy mooring',[(-3,-1,.5),(-3,-1,1.4)],.018,p['steel'])
    else:
        for j in range(3):
            box('Bazaar cargo maglev sled',(-4+j*.8,-1,.18),(.62,1.1,.27),p['steel'],.14)
            curve('Sled luminous guide',[(-4+j*.8,-1.5,.35),(-4+j*.8,-.5,.35)],.012,accent)
    # Existing architectural panels retain manufactured edges; geological and living
    # meshes receive smooth shading and sculptural subdivision where necessary.
    for ob in bpy.data.objects:
        if ob.type=='MESH':
            if any(s in ob.name for s in ['canopy','Cave vault','Treefolk','Weathered','Emerald canopy']):
                for f in ob.data.polygons:f.use_smooth=True
            if 'caravan canopy' in ob.name.lower():
                m=ob.modifiers.new('Tensioned fabric subdivision','SUBSURF');m.levels=3
    if name=='kilnmoon':
        for mat in bpy.data.materials:
            if 'settlement light' in mat.name:
                mat.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.5
    production(1000,625,False,6)
    light('Colony lantern sunrise',(-4,1,10),2000,(1,.77,.55),8)
    light('Colony readable front',(2,-8,7),1500,(.44,.63,1),8)
    camera((10,-17,10),(0,1,1.0),21)
    # Board and engraving share a front-facing transform; readable in every world.
    sign=box(name+' bespoke arrival plaque',(-4.6,-4,1.0),(4.4,.8,.09),p['ink'],.12)
    sign.rotation_euler=bpy.context.scene.camera.rotation_euler
    normal=sign.rotation_euler.to_matrix()@Vector((0,0,.06))
    labelmat=material('Readable '+name+' sign',(.95,.75,.40),rough=.6,emission=.9)
    face_camera_text(name.upper(),Vector(sign.location)+normal,.39,labelmat)
    save_render(name+'-site','worlds/'+name+'-site.png')

if __name__=='__main__':
    for name in args() or list(WORLDS):surface(name)
