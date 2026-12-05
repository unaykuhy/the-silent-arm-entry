"""Authored star cartography, nebula backdrop, parchment, and three rover rigs."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atelier import *
from fleet import engine, panel, cockpit


def nebula_material():
    mat=bpy.data.materials.new('Cartographer Night fractal nebula')
    mat.use_nodes=True
    nt=mat.node_tree
    nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    emit=nt.nodes.new('ShaderNodeEmission')
    noise=nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=3.4
    noise.inputs['Detail'].default_value=7
    noise.inputs['Roughness'].default_value=.72
    noise.inputs['Distortion'].default_value=1.6
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    colors=[(.18,(.001,.003,.012,1)),(.39,(.004,.012,.031,1)),(.54,(.014,.041,.075,1)),
            (.65,(.052,.061,.13,1)),(.75,(.12,.045,.135,1)),(.87,(.22,.18,.15,1))]
    ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1])
    ramp.color_ramp.elements[0].position=colors[0][0]
    ramp.color_ramp.elements[0].color=colors[0][1]
    for pos,color in colors[1:]:
        ramp.color_ramp.elements.new(pos).color=color
    nt.links.new(noise.outputs['Fac'],ramp.inputs[0])
    nt.links.new(ramp.outputs[0],emit.inputs[0])
    nt.links.new(emit.outputs[0],out.inputs[0])
    return mat


def stars(p,count=1100,width=32,height=20):
    # A single mesh of luminous star diamonds avoids object overhead.
    verts=[]
    faces=[]
    for i in range(count):
        x,y=RNG.uniform(-width/2,width/2),RNG.uniform(-height/2,height/2)
        r=RNG.choices([.009,.016,.027,.04],[.5,.34,.14,.02])[0]
        start=len(verts)
        verts.extend([(x-r,y,1),(x,y-r,1),(x+r,y,1),(x,y+r,1)])
        faces.append((start,start+1,start+2,start+3))
    mesh('Charted stars',verts,faces,material('Stellar pinpoints',(.65,.78,1),emission=2.7),0)
    for i in range(25):
        x,y=RNG.uniform(-width/2,width/2),RNG.uniform(-height/2,height/2)
        r=RNG.uniform(.025,.05)
        sphere('Bright stellar core',(x,y,1),(r,r,.01),p['white'],12,6)
        line('Stellar diffraction horizontal',[(x-r*3,y,1),(x+r*3,y,1)],.004,p['gold'])
        line('Stellar diffraction vertical',[(x,y-r*3,1),(x,y+r*3,1)],.004,p['cyan'])


def starfield():
    clean()
    p=palette()
    box('Nebula emission canvas',(0,0,-.1),(33,21,.1),nebula_material(),0)
    stars(p)
    setup(1280,800,False,8)
    camera((0,0,25),(0,0,0),32)
    bpy.context.scene.view_settings.view_transform='Standard'
    save('starfield.blend')
    render('space/cartographers-night.png')


COLONIES=[
 ('KILNMOON',(-8,-4),(.95,.25,.04)),('LOWLIGHT DEEP',(-9,1),(.05,.7,.85)),
 ('DAWNLINE',(-5,5),(.9,.8,.4)),('DUSTMERE',(-2,1.8),(.82,.5,.13)),
 ('KELANA DEEP',(1.5,5),(.05,.75,.66)),('ORRERY CONCORD',(5.5,2.4),(.5,.85,.2)),
 ('RUSTWAKE',(8,-1.8),(.63,.25,.1)),('VERDANCE',(4,-5),(.07,.7,.27)),
 ('STORMCROWN',(-.5,-4),(.55,.27,.92)),('LATTICE BAZAAR',(-4,-1.5),(.9,.07,.6)),
]


def galaxy_map():
    clean()
    p=palette()
    box('Ink-blue atlas backing',(0,0,-.2),(30,20,.1),material('Atlas midnight',(.004,.011,.024),emission=1),0)
    grid=material('Quiet cartographic grid',(.025,.07,.09),emission=.6)
    for x in range(-14,15):
        line('Chart longitude',[(x,-9,0),(x,9,0)],.006,grid)
    for y in range(-9,10):
        line('Chart latitude',[(-14,y,0),(14,y,0)],.006,grid)
    for r in [3,6,9]:
        ring('Galactic distance contour',(0,0,0),r,.009,grid)
    dust=material('Lantern Arm stellar dust',(.12,.23,.31),emission=1.3)
    for arm in range(4):
        for i in range(6):
            points=[]
            for j in range(100):
                t=j/99
                r=.4+10.7*t
                a=arm*math.pi/2+t*3.7+i*.022
                points.append((math.cos(a)*r,math.sin(a)*r*.7,.05))
            line('Spiral stellar stream',points,.012,dust)
    stars(p,500,28,17)
    for i,(name,xy,color) in enumerate(COLONIES):
        x,y=xy
        glow=material(name+' chart light',color,emission=3)
        sphere(name+' colony marker',(x,y,1.2),(.105,.105,.06),glow)
        ring(name+' signal radius',(x,y,1.15),.25,.015,p['gold'])
        text3d(name,(x,y-.6,1.2),.21,p['gold'])
        text3d('0'+str(i+1) if i<9 else '10',(x+.34,y+.17,1.2),.14,p['white'])
        nextxy=COLONIES[(i+1)%len(COLONIES)][1]
        a,b=Vector((x,y,1.1)),Vector((*nextxy,1.1))
        for j in range(0,20,2):
            line('Dormant Ring of Need route',[a.lerp(b,j/20),a.lerp(b,(j+1)/20)],.012,p['gold'])
    text3d('L A N T E R N   A R M',(-12,7.9,1.3),.4,p['gold'],align='LEFT')
    text3d('WAYFINDER ATLAS   /   FORTY YEARS AFTER SILENCE',(-12,7.2,1.3),.16,p['white'],align='LEFT')
    text3d('10 COLONIES   /   ONE UNFINISHED CHART',(12,-7.9,1.3),.18,p['gold'],align='RIGHT')
    for s in [-1,1]:
        line('Atlas corner ornament',[(s*12.9,7.7,1),(s*12.9,8.5,1),(s*12.1,8.5,1)],.025,p['gold'])
        line('Atlas corner ornament',[(s*12.9,-7.7,1),(s*12.9,-8.5,1),(s*12.1,-8.5,1)],.025,p['gold'])
    setup(1280,800,False,8)
    camera((0,0,30),(0,0,0),28.5)
    bpy.context.scene.view_settings.view_transform='Standard'
    save('lantern-arm-atlas.blend')
    render('space/lantern-arm-atlas.png')


def parchment():
    clean()
    p=palette()
    paper=material('Parchment log fibers',(.6,.43,.23),rough=.93,texture=.3)
    box('Warm log parchment',(0,0,0),(12,8,.08),paper,.07)
    for s in [-1,1]:
        line('Parchment ruled border',[(s*5.6,-3.5,.06),(s*5.6,3.5,.06)],.013,p['gold'])
    for y in [-3.5,3.5]:
        line('Parchment ruled border',[(-5.6,y,.06),(5.6,y,.06)],.013,p['gold'])
    for i in range(9):
        line('Faint log writing rule',[(-5,-2.8+i*.7,.06),(5,-2.8+i*.7,.06)],.004,material('Faded log ink',(.25,.19,.12),rough=1))
    setup(1200,800,True,8)
    light('Paper soft light',(0,0,5),450,(1,.84,.6),10)
    camera((0,0,12),(0,0,0),12.5)
    save('log-parchment.blend')
    render('space/log-parchment.png')


def rover(name):
    clean()
    p=palette()
    hullmat=material(name+' rover enamel',(.12,.21,.26) if name=='strider' else (.07,.35,.37) if name=='skimmer' else (.6,.28,.045),.55,.34,texture=.18)
    box('Rover armored body',(0,0,.8),(1.45,2.25,.7),hullmat,.15)
    cockpit(.48,1.22,p,.42,.66)
    for s in [-1,1]:
        for y in [-.7,.6]:
            panel(s*.5,y,1.2,.3,.5,p)
    beam('Rover scan mast',(-.4,-.55,1.1),(-.4,-.55,2.1),.035,p['gold'])
    box('Rover stereo scanner',(-.4,-.55,2.1),(.48,.18,.14),p['steel'])
    for x in [-.55,-.25]:
        sphere('Rover stereo lens',(x,-.66,2.1),(.055,.035,.055),p['cyan'])
    if name=='strider':
        for s in [-1,1]:
            for j,y in enumerate([-.85,0,.85]):
                knee=(s*1.3,y-.15,.72)
                foot=(s*1.65,y+.18,.06)
                beam('Strider upper articulated leg',(s*.65,y,.75),knee,.1,p['steel'])
                beam('Strider climbing tibia',knee,foot,.075,p['gold'])
                sphere('Strider rotary hip',(s*.67,y,.76),(.16,)*3,hullmat)
                sphere('Strider knee actuator',knee,(.14,)*3,p['steel'])
                box('Magnetic climbing foot',foot,(.35,.4,.1),p['black'])
                beam('Strider hydraulic piston',(s*.8,y,.7),(s*1.43,y,.35),.035,p['cyan'])
    elif name=='skimmer':
        for s in [-1,1]:
            box('Hover outrigger',(s*.99,0,.5),(.45,2.5,.34),hullmat)
            for y in [-.8,.8]:
                cylinder('Hover lift shroud',(s*1.05,y,.3),.39,.18,p['steel'])
                ring('Hover ion cushion',(s*1.05,y,.18),.33,.04,p['cyan'])
                cylinder('Hover lift core',(s*1.05,y,.2),.2,.035,p['cyan'])
            line('Hover running light',[(s*1.2,-1,.58),(s*1.2,1,.58)],.023,p['cyan'])
    else:
        for s in [-1,1]:
            box('Burrower continuous track',(s*.92,-.1,.34),(.4,2.6,.65),p['black'],.16)
            for y in [-1,-.5,0,.5,1]:
                cylinder('Burrower road wheel',(s*1.14,y,.34),.22,.08,p['steel'],(0,math.pi/2,0))
                box('Burrower tread shoe',(s*.92,y,.69),(.46,.23,.07),p['gold'],.015)
        cylinder('Geological drill spindle',(0,1.7,.66),.58,1.3,p['steel'],(math.pi/2,0,0),r2=.05)
        pts=[]
        for i in range(200):
            t=i/199
            r=.55*(1-t)+.035
            a=t*math.tau*5
            pts.append((math.cos(a)*r,1.05+1.3*t,.66+math.sin(a)*r))
        line('Burrower tungsten auger helix',pts,.055,p['gold'])
        box('Core sample locker',(0,-.6,1.28),(.6,.7,.22),hullmat)
    setup(960,720,True,20)
    studio()
    camera((5,7,4.7),(0,0,.8),6.1)
    save(name+'-rover.blend')
    render('rovers/'+name+'.png')


if __name__=='__main__':
    for name in args() or ['starfield','map','parchment','strider','skimmer','burrower']:
        if name=='starfield':
            starfield()
        elif name=='map':
            galaxy_map()
        elif name=='parchment':
            parchment()
        else:
            rover(name)
