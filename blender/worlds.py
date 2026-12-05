"""Lantern Arm: ten procedural worlds, inhabited sites, and ten native peoples."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atelier import *

# Name, landscape shadows, landscape lights, community accent, living light.
WORLDS={
 'kilnmoon':((.055,.012,.009),(.39,.10,.025),(1,.25,.025),(1,.075,.008)),
 'lowlight':((.006,.019,.035),(.025,.12,.17),(.045,.6,.75),(.04,.85,1)),
 'dawnline':((.22,.16,.07),(.75,.68,.43),(.95,.79,.35),(1,.81,.26)),
 'dustmere':((.18,.065,.023),(.69,.37,.09),(.9,.54,.1),(1,.66,.23)),
 'kelana':((.006,.045,.075),(.015,.28,.29),(.88,.22,.13),(.04,.8,.7)),
 'orrery':((.025,.04,.05),(.27,.32,.32),(.46,.7,.12),(.6,1,.2)),
 'rustwake':((.07,.025,.016),(.34,.14,.055),(.04,.43,.43),(.03,.8,.72)),
 'verdance':((.005,.035,.018),(.045,.24,.055),(.1,.62,.32),(.37,.92,.19)),
 'stormcrown':((.035,.013,.095),(.23,.095,.37),(.65,.39,.13),(.49,.32,1)),
 'lattice':((.018,.014,.045),(.13,.08,.22),(.75,.055,.48),(.02,.65,1)),
}


def globe_material(name, colors):
    low,high,accent,glow=colors
    mat=material(name+' planetary geology',high,.3 if name in ['orrery','lattice'] else .08,.63)
    nt=mat.node_tree
    bsdf=nt.nodes.get('Principled BSDF')
    tex=nt.nodes.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value=3.7
    tex.inputs['Detail'].default_value=6
    tex.inputs['Roughness'].default_value=.74
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.25
    ramp.color_ramp.elements[0].color=(*low,1)
    ramp.color_ramp.elements[1].position=.72
    ramp.color_ramp.elements[1].color=(*high,1)
    el=ramp.color_ramp.elements.new(.51)
    el.color=(*(v*.8 for v in accent),1)
    nt.links.new(tex.outputs['Fac'],ramp.inputs[0])
    nt.links.new(ramp.outputs['Color'],bsdf.inputs['Base Color'])
    bump=nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.34
    bump.inputs['Distance'].default_value=.13
    nt.links.new(tex.outputs['Fac'],bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'],bsdf.inputs['Normal'])
    if name in ['kilnmoon','lowlight','rustwake']:
        crack=nt.nodes.new('ShaderNodeTexVoronoi')
        crack.feature='DISTANCE_TO_EDGE'
        crack.inputs['Scale'].default_value=12 if name=='kilnmoon' else 18
        threshold=nt.nodes.new('ShaderNodeMath')
        threshold.operation='LESS_THAN'
        threshold.inputs[1].default_value=.019
        nt.links.new(crack.outputs['Distance'],threshold.inputs[0])
        strength=nt.nodes.new('ShaderNodeMath')
        strength.operation='MULTIPLY'
        strength.inputs[1].default_value=3.2
        nt.links.new(threshold.outputs[0],strength.inputs[0])
        nt.links.new(strength.outputs[0],bsdf.inputs['Emission Strength'])
        bsdf.inputs['Emission Color'].default_value=(*glow,1)
    if name=='stormcrown':
        wave=nt.nodes.new('ShaderNodeTexWave')
        wave.bands_direction='Z'
        wave.inputs['Scale'].default_value=5
        wave.inputs['Distortion'].default_value=7
        wave.inputs['Detail'].default_value=5
        nt.links.new(wave.outputs['Color'],ramp.inputs[0])
    return mat


def atmosphere(color):
    mat=bpy.data.materials.new('Thin luminous atmosphere')
    mat.use_nodes=True
    nt=mat.node_tree
    nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    trans=nt.nodes.new('ShaderNodeBsdfTransparent')
    emit=nt.nodes.new('ShaderNodeEmission')
    emit.inputs[0].default_value=(*color,1)
    emit.inputs[1].default_value=1.1
    fres=nt.nodes.new('ShaderNodeFresnel')
    fres.inputs['IOR'].default_value=1.11
    mix=nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(fres.outputs[0],mix.inputs[0])
    nt.links.new(trans.outputs[0],mix.inputs[1])
    nt.links.new(emit.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],out.inputs[0])
    sphere('Atmospheric limb',(0,0,0),(2.59,)*3,mat,96,64)


def planetary(name,colors):
    clean()
    p=palette()
    planet=sphere(name+' globe',(0,0,0),(2.5,)*3,globe_material(name,colors),128,80)
    planet.rotation_euler=(.2,-.4,.3)
    atmosphere(colors[3])
    if name in ['kelana','verdance','dawnline']:
        cloud=material('High stratospheric cloud',(.63,.77,.79),0,.95)
        for i in range(30):
            a=RNG.uniform(0,math.tau)
            b=RNG.uniform(-1.1,1.1)
            loc=(2.52*math.cos(b)*math.cos(a),2.52*math.cos(b)*math.sin(a),2.52*math.sin(b))
            obj=sphere('Weather system',loc,(.28,.13,.035),cloud,24,12)
            obj.rotation_euler=Vector(loc).to_track_quat('Z','Y').to_euler()
    if name in ['orrery','lattice']:
        for a in [-.9,0,.9]:
            ring('Ancient orbital meridian',(0,0,0),2.57,.024,p['gold'],(math.pi/2,a,0))
        for z in [-1.6,-.8,0,.8,1.6]:
            ring('Planetary machine latitude',(0,0,z),math.sqrt(2.52**2-z*z),.026,p['steel'])
    if name in ['stormcrown','rustwake','lattice']:
        for i in range(3):
            ring('Orbital debris belt',(0,0,0),3.0+i*.16,.032,p['gold'] if i==1 else p['steel'],(.3,.25,0))
        for i in range(25):
            a=i*math.tau/25
            ico('Orbiting fragment',(3.4*math.cos(a),3.4*math.sin(a),.3*math.cos(a)),(.08,.13,.07),p['steel'],1)
    # A physically modeled colony beacon on the near hemisphere.
    anchor=Vector((-.7,-2.3,1.15)).normalized()*2.5
    beam('Orbital tether',anchor,anchor*1.28,.025,p['gold'])
    sphere('Colony signal',anchor*1.28,(.085,)*3,material('Colony signal glow',colors[3],emission=5))
    light('Distant sunrise',(-5,-6,7),1700,(1,.71,.43),5)
    light('Night limb', (4,3,1),850,colors[3],4)
    setup(640,640,True,6)
    camera((7,-11,6),(0,0,0),8.6 if name in ['stormcrown','rustwake','lattice'] else 7.2)
    save(name+'-planet.blend')
    render('worlds/'+name+'-planet.png')


def ground(name,colors,p):
    mat=material(name+' site geology',colors[1],.17,.8,texture=.55)
    n=38
    verts=[]
    for j in range(n+1):
        for i in range(n+1):
            x,y=(i/n-.5)*21,(j/n-.5)*19
            z=.13*math.sin(x*1.5+y)+.11*math.sin(y*2.3-x*.8)
            if name in ['kelana','stormcrown','lattice','orrery']:
                z=-.25
            verts.append((x,y,z))
    mesh('Undulating surveyed landscape',verts,
         [(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],mat,0,True)
    if name in ['kelana','stormcrown']:
        water=material('Tidal liquid' if name=='kelana' else 'Violet cloud sea',colors[0],.65,.21,texture=.18)
        box('Reflective sea',(0,0,-.12),(23,22,.12),water,.02)
    if name in ['lattice','orrery']:
        for x in range(-10,11,2):
            for y in range(-8,9,2):
                box('Ancient machine paving',(x,y,-.15),(1.94,1.94,.15),mat,.035)
                if (x+y)%6==0:
                    box('Conduit in paving',(x,y,-.05),(.028,1.8,.025),p['cyan'])
    for i in range(22):
        x=RNG.uniform(-10,10)
        y=RNG.uniform(3.8,8.5)
        h=RNG.uniform(1,4)
        if name in ['kelana','stormcrown']:
            h*=.4
        ico('Weathered escarpment',(x,y,h*.35),(.8+RNG.random(),1,h),mat,2)
    return mat


def relay(x,y,z,p,accent):
    cylinder('Relay foundation',(x,y,z+.12),.65,.22,p['steel'])
    beam('Lantern relay mast',(x,y,z+.2),(x,y,z+3.4),.09,p['gold'])
    ring('Relay receiving hoop',(x,y,z+2.8),.65,.055,p['gold'],(math.pi/2,.2,0))
    sphere('Lantern relay signal',(x,y,z+3.45),(.13,)*3,accent)
    for s in [-1,1]:
        beam('Relay tension cable',(x+s*.55,y,z+.2),(x,y,z+2.7),.015,p['steel'])


def habitat(x,y,z,p,accent,style='dome'):
    cylinder('Habitat plinth',(x,y,z+.16),1.05,.35,p['steel'])
    if style=='dome':
        sphere('Insulated pressure dome',(x,y,z+.48),(1,1,.7),p['white'])
    else:
        box('Modular inhabited block',(x,y,z+.7),(1.8,1.65,1.15),p['ink'],.13)
        box('Layered roof',(x,y,z+1.34),(2,1.85,.2),p['steel'])
    box('Habitat door',(x,y-.9,z+.45),(.44,.13,.75),p['black'])
    for dx in [-.6,.6]:
        box('Occupied window',(x+dx,y-.83,z+.65),(.26,.055,.18),accent,.025)
    beam('Roof service pipe',(x-.7,y+.2,z+.85),(x+.7,y+.2,z+.85),.035,p['gold'])


def native(name,p,colors,loc=(4,-3,0),scale=1):
    before=set(bpy.data.objects)
    stone=material(name+' native body',colors[1],.4,.58,texture=.38)
    glow=material(name+' native living light',colors[3],.1,.3,4)
    dark=p['black']
    if name=='kilnmoon':
        ico('Emberborn molten torso',(0,0,1.5),(.66,.4,.85),stone,2)
        ico('Emberborn obsidian face',(0,-.08,2.35),(.4,.35,.4),stone,2)
        for s in [-1,1]:
            beam('Crusted lava leg',(s*.33,0,.8),(s*.5,-.1,.15),.22,stone)
            beam('Emberborn arm',(s*.55,0,1.9),(s*.95,-.25,1.1),.23,stone)
            sphere('Molten palm',(s*.95,-.25,1.05),(.2,.18,.2),glow)
            box('Emberborn eye',(s*.16,-.39,2.38),(.16,.045,.065),glow,.02)
        for pts in [[(-.35,-.36,1.05),(.1,-.43,1.5),(-.2,-.37,2.0)],[(.5,-.1,1.7),(.1,-.4,1.6),(.3,-.33,1.1)]]:
            line('Living magma fissure',pts,.035,glow)
        for i in range(5):
            ico('Floating ember',(RNG.uniform(-.9,.9),RNG.uniform(-.4,.4),RNG.uniform(2.6,3.2)),(.035,)*3,glow,1)
    elif name=='lowlight':
        for i in range(19):
            x,y=RNG.uniform(-.8,.8),RNG.uniform(-.45,.45)
            h=RNG.uniform(.5,2.2)
            line('Glowmind communal filament',[(x,y,0),(x+.12,y,h*.5),(x-.1,y,h)],.025,glow)
            sphere('Collective algae lantern',(x-.1,y,h),(.18,.13,.27),glow)
        ring('Glowmind consensus pool',(0,0,.06),1,.07,glow)
        for s in [-1,1]:
            sphere('Shared consciousness eye',(s*.18,-.52,1.45),(.09,.05,.09),p['white'])
    elif name=='dawnline':
        sphere('Sunmoth radiant body',(0,0,1.7),(.18,.2,.65),glow)
        for s in [-1,1]:
            outline=[(s*.15,0),(s*1.45,-.15),(s*1.8,.5),(s*1,1.4),(s*.2,.5)]
            obj=wing('Sunmoth light wing',outline,0,.03,p['gold'])
            obj.rotation_euler=(math.pi/2,0,0)
            obj.location.z=1.5
            line('Sunmoth wing veins',[(s*.1,-.05,1.6),(s*1.6,-.1,1.8),(s*.9,-.1,2.8)],.025,glow)
            line('Sunmoth antenna',[(s*.08,0,2.2),(s*.23,0,2.6),(s*.45,0,2.7)],.02,glow)
    elif name=='dustmere':
        for j in range(13):
            z=.2+j*.16
            r=.6*(1-j/16)
            ring('Sand Singer suspended grains',(math.sin(j*.4)*.2,0,z),r,.025,glow if j%3==0 else stone)
        sphere('Sand spirit face',(0,-.02,2.1),(.28,.16,.38),stone)
        for s in [-1,1]:
            sphere('Sand Singer eye',(s*.1,-.17,2.15),(.035,.03,.035),glow)
            line('Singing sand arm',[(s*.2,0,1.8),(s*.7,0,1.55),(s*1.1,0,1.9)],.065,stone)
        for i in range(35):
            a=RNG.uniform(0,math.tau)
            ico('Orbiting sand grain',(math.cos(a)*RNG.uniform(.4,1),math.sin(a)*.45,RNG.uniform(.1,2.6)),(.025,)*3,p['gold'],1)
    elif name=='kelana':
        sphere('Deep Singer enormous body',(0,.4,.25),(1.25,2.6,.75),stone,48,28)
        sphere('Deep Singer domed head',(0,-1.5,.5),(1,.95,.7),stone)
        for s in [-1,1]:
            wing('Deep Singer long fin',[(s*.7,.2),(s*2.25,-.3),(s*1.7,1.4),(s*.5,1.2)],.08,.12,stone)
            sphere('Deep Singer watchful eye',(s*.77,-1.94,.72),(.13,.09,.12),glow)
            line('Deep Singer luminous songline',[(s*.6,-2.1,.75),(s*.9,-.5,.9),(s*.9,1,.65),(s*.3,2.6,.3)],.035,glow)
        wing('Deep Singer tail',[(-.4,2.2),(-1.2,3.2),(0,2.9),(1.2,3.2),(.4,2.2)],.1,.14,stone)
        for i in range(7):
            line('Deep Singer throat ripple',[(-.55,-2.12+i*.14,.35),(.55,-2.12+i*.14,.35)],.018,glow)
    elif name=='orrery':
        for r,z in [(.9,1.2),(.6,1.8),(.45,2.3)]:
            ring('First Choir levitating halo',(0,0,z),r,.08,p['steel'],(.1,z*.2,0))
            ring('First Choir memory light',(0,0,z),r+.09,.018,glow, (.1,z*.2,0))
        ico('Old Machine spirit core',(0,0,1.6),(.37,)*3,glow,2)
        for s in [-1,1]:
            box('Ancient guardian pillar',(s*.65,0,.5),(.3,.4,.85),stone)
            beam('Guardian floating arm',(s*.8,0,1.6),(s*1.2,-.1,1),.08,p['gold'])
        cylinder('First Choir dais',(0,0,.08),1.1,.15,p['steel'])
    elif name=='rustwake':
        box('Scrapborn welded torso',(0,0,1.35),(.8,.5,.9),stone)
        box('Scrapborn mismatched head',(.05,-.05,2.03),(.6,.55,.4),p['steel'])
        sphere('Scrapborn single searchlight',(.05,-.36,2.05),(.16,.09,.13),glow)
        for s in [-1,1]:
            beam('Scrapborn piston thigh',(s*.25,0,.95),(s*.4,-.05,.55),.12,p['steel'])
            beam('Scrapborn shin',(s*.4,-.05,.55),(s*.45,-.1,.12),.1,stone)
            box('Scrapborn salvaged boot',(s*.45,-.22,.12),(.35,.55,.2),p['steel'])
            beam('Scrapborn arm',(s*.5,0,1.65),(s*.85,-.2,.95),.1,p['gold'])
            for j in [-1,1]:
                beam('Salvage claw',(s*.85,-.2,.95),(s*.85+j*.12,-.35,.7),.04,p['steel'])
        ring('Scrapborn chest flywheel',(0,-.3,1.4),.24,.04,p['gold'],(math.pi/2,0,0))
    elif name=='verdance':
        cylinder('Treefolk ancient trunk',(0,0,1.25),.43,1.9,stone,r2=.28)
        for s in [-1,1]:
            line('Treefolk root leg',[(s*.2,0,.7),(s*.4,-.1,.25),(s*.8,-.3,.05)],.13,stone)
            line('Treefolk branch arm',[(s*.25,0,1.8),(s*.8,-.15,1.5),(s*1.2,-.1,2.05)],.12,stone)
            sphere('Treefolk amber eye',(s*.13,-.32,1.88),(.07,.045,.045),glow)
        for i in range(16):
            a=i*2.4
            pos=(math.cos(a)*RNG.uniform(.3,.9),math.sin(a)*.5,2.3+RNG.random()*.65)
            beam('Crown branch',(0,0,2),pos,.06,stone)
            ico('Treefolk living crown',pos,(.48,.4,.28),material('Foliage '+str(i),(.06+i*.003,.23+i*.008,.025),rough=.65),2)
    elif name=='stormcrown':
        for j in range(9):
            sphere('Cloud Rider vapor form',(math.sin(j)*.35,0,.6+j*.2),(.6-j*.025,.32,.3),stone)
        for s in [-1,1]:
            line('Cloud Rider lightning wing',[(s*.2,0,1.8),(s*.7,0,2.5),(s*1.4,0,2.1),(s*1.1,0,1.6)],.035,glow)
            sphere('Cloud Rider eye',(s*.15,-.34,2.15),(.055,)*3,glow)
        line('Storm spirit tail',[(0,0,.8),(.4,0,.3),(-.1,0,0),(.3,0,-.25)],.06,glow)
    else:
        sphere('Drift Ghost veiled head',(0,0,2),(.35,.25,.42),stone)
        for j in range(7):
            a=j*math.tau/7
            line('Drift Ghost memory ribbon',[(math.cos(a)*.2,math.sin(a)*.2,1.9),(math.cos(a)*.5,math.sin(a)*.3,1),(math.cos(a+.5)*.8,math.sin(a+.5)*.4,.2)],.04,glow)
        for s in [-1,1]:
            sphere('Drift Ghost lantern eye',(s*.12,-.25,2.05),(.045,)*3,p['cyan'])
        for z in [.6,1.1,1.6]:
            ring('Ghost archive fragment',(0,0,z),.65,.02,p['gold'],(.2,0,z))
    group=bpy.data.objects.new(name+' native pose',None)
    bpy.context.collection.objects.link(group)
    for obj in set(bpy.data.objects)-before-{group}:
        obj.parent=group
    group.location=loc
    group.scale=(scale,)*3
    return group


def settlement(name,colors,p):
    accent=material(name+' settlement light',colors[2],.2,.35,3)
    geology=ground(name,colors,p)
    # A small landing circle and survey path anchor every inhabited site.
    cylinder('Landing platform',(-3,-1,.05),1.65,.18,p['steel'])
    ring('Landing pad lantern rim',(-3,-1,.17),1.45,.035,p['gold'])
    for i in range(4):
        a=i*math.pi/2
        box('Landing approach light',(-3+math.cos(a)*1.5,-1+math.sin(a)*1.5,.22),(.12,.12,.08),accent)
    text3d('L-07',(-3,-1,.155),.45,p['gold'])
    for i in range(7):
        box('Survey trail light',(-1.5+i*.55,-.3+i*.4,.2),(.16,.16,.06),accent)
    relay(-4,2.3,.15,p,accent)
    if name=='kilnmoon':
        for x,y in [(-1,2),(1.2,3),(3,4)]:
            cylinder('Guild furnace tower',(x,y,1.45),.8,2.7,p['steel'],vertices=12)
            ring('Furnace collar',(x,y,1.2),.84,.09,p['gold'])
            cylinder('Molten furnace crown',(x,y,2.85),.55,.05,accent)
            for s in [-1,1]:
                beam('Foundry buttress',(x+s*1.1,y,.1),(x+s*.5,y,2.2),.1,p['steel'])
        for k in range(5):
            line('Lava river',[(-9+k*.25,-6,-.01),(-6+k*.3,-3,.08),(-5+k*.2,1,.11),(-7+k*.3,6,.13)],.075,accent)
    elif name=='lowlight':
        for x in [-7,-3,2,7]:
            for y in [3,6]:
                cylinder('Cave basalt column',(x,y,2.3),.6,4.6,geology,vertices=7,r2=.3)
                line('Cave vault rib',[(x,y,3.6),(x+1.5,y,5.4),(x+3,y,4.7)],.38,geology)
        for x,y in [(-1,1),(1,3),(-2,4)]:
            habitat(x,y,.05,p,accent)
        for i in range(20):
            x,y=RNG.uniform(-8,8),RNG.uniform(-4,6)
            beam('Luminous cave fungus stem',(x,y,.1),(x,y,.5),.035,p['steel'])
            sphere('Luminous cave fungus cap',(x,y,.55),(.23,.23,.1),accent)
    elif name=='dawnline':
        habitat(0,3,.1,p,accent)
        for x,y in [(-1,0),(2,2),(-3,5),(4,5)]:
            beam('Astronomer mirror pedestal',(x,y,.1),(x,y,1.6),.09,p['gold'])
            obj=box('Cracked solar mirror',(x,y,1.8),(1.55,.12,1.1),p['glass'],.04,(.25,0,.25))
            line('Mirror fracture',[(x-.65,y-.08,1.9),(x-.1,y-.09,1.75),(x+.15,y-.1,2.2)],.017,p['gold'])
        ring('Watcher observatory armillary',(0,3,2.3),1.4,.055,p['gold'],(math.pi/2,0,0))
    elif name=='dustmere':
        for x,y in [(-1,2),(1.5,3.5),(-3,4)]:
            for s in [-1,1]:
                beam('Caravan tent upright',(x+s*.9,y,.1),(x+s*.9,y,1.5),.045,p['gold'])
            mesh('Saffron caravan canopy',[(x-1,y-1,1.2),(x+1,y-1,1.2),(x,y,2),(x-1,y+1,1.2),(x+1,y+1,1.2)],[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],material('Woven saffron cloth',colors[2],rough=.85,texture=.3))
        cylinder('Failed well masonry',(1,-.2,.28),.9,.5,p['white'])
        cylinder('Dry well opening',(1,-.2,.55),.65,.03,p['black'])
        beam('Well hoist',(.2,-.2,.7),(.2,-.2,2),.07,p['steel'])
        beam('Well crane',(.2,-.2,2),(1.5,-.2,2),.06,p['gold'])
    elif name=='kelana':
        for x,y in [(-1,1.5),(-3,4),(1,4.5)]:
            for s in [-1,1]:
                beam('Tidal stilt',(x+s*.7,y,-.4),(x+s*.7,y,1),.07,p['gold'])
            habitat(x,y,.9,p,accent,'block')
            wing('Ocean shelter coral roof',[(x-1,y-1),(x+1,y-1),(x+.7,y+1),(x-.7,y+1)],2.25,.1,material('Coral roof',colors[2],.3,.4))
        for i in range(9):
            box('Wayfinder floating walkway',(-3+i*.52,2, .5),(.48,1,.1),p['gold'])
        for x,y,z in [(-1,3,3.2),(0,3,3.7),(1,3,3.2)]:
            beam('Three guide-star navigation pillar',(x,y,1),(x,y,z),.05,p['gold'])
            sphere('Three guide-star lantern',(x,y,z),(.12,)*3,p['cyan'])
    elif name=='orrery':
        cylinder('Core Tender chamber',(0,2,1),1.6,1.8,p['steel'],vertices=12)
        for i in range(8):
            a=i*math.tau/8
            box('Core Tender containment fin',(math.cos(a)*1.6,2+math.sin(a)*1.6,1.3),(.2,.35,2),p['white'],.04,(0,0,a))
        sphere('Sleeping Core Tender',(0,2,2.1),(.8,)*3,accent)
        for r,z in [(1.2,2.2),(1,2.8)]:
            ring('Core containment ring',(0,2,z),r,.07,p['gold'],(.2,0,0))
        for x in [-3,3]:
            habitat(x,4,.1,p,accent,'block')
    elif name=='rustwake':
        for x,y in [(-1,2),(2,3),(-3,5)]:
            habitat(x,y,.1,p,accent,'block')
            for j in range(3):
                box('Salvage containers',(x+j*.4,y+1,1),(.55,1.3,.55),p['red'],.03,(0,.2,j*.1))
        for i in range(25):
            x,y=RNG.uniform(-8,8),RNG.uniform(3,7)
            box('Shipbreaking debris',(x,y,RNG.uniform(.1,.7)),(RNG.uniform(.3,1.4),.6,.3),p['steel'],.02,(RNG.random(),RNG.random(),RNG.random()))
        beam('Salvage crane',(-2,3,0),(-2,3,4.7),.13,p['gold'])
        beam('Salvage crane boom',(-2,3,4.7),(2,3,4),.12,p['gold'])
    elif name=='verdance':
        for x,y in [(-1,2),(2,3.5),(-3,4)]:
            habitat(x,y,.1,p,accent)
            ring('Garden greenhouse frame',(x,y,.5),1.1,.035,p['gold'])
        for i in range(28):
            x,y=RNG.uniform(-9,9),RNG.uniform(1,7)
            h=RNG.uniform(1.2,3.2)
            beam('Verdance tree trunk',(x,y,0),(x,y,h),.07,geology)
            for j in range(3):
                ico('Emerald canopy',(x+RNG.uniform(-.3,.3),y,h+j*.25),(.6,.6,.42),accent if i%9==0 else material('Garden foliage',(.025,.16+RNG.random()*.13,.055),rough=.8),2)
        for x in [-1,0,1]:
            box('Botanical field bed',(x,0,.1),(.75,1.8,.2),p['gold'])
    elif name=='stormcrown':
        for x,y,z in [(-1,2,1.1),(2,4,.7),(-4,5,1.4)]:
            cylinder('Suspended sky district',(x,y,z),1.6,.25,p['steel'])
            habitat(x,y,z+.1,p,accent,'block')
            sphere('District lift balloon',(x,y,z+2.8),(1,.8,.7),material('Brass gas envelope',colors[2],.65,.38,texture=.2))
            for s in [-1,1]:
                beam('Suspension rigging',(x+s*.6,y,z+.7),(x+s*.6,y,z+2.4),.018,p['gold'])
        line('Fractured skybridge',[(-1,2,1.1),(.3,2.8,1),(1.1,3.5,.4)],.13,p['gold'])
        for x in [-6,6]:
            line('Lightning strike',[(x,5,6),(x-.5,5,4),(x+.3,5,3),(x-.1,5,1)],.025,accent)
    else:
        for x,y in [(-2,2),(1,2.8),(3.7,4),(-4,5)]:
            habitat(x,y,.1,p,accent,'block')
            text3d('TRADE',(x,y-.87,1.15),.2,p['cyan'],(math.pi/2,0,0))
        for x in [-6,6]:
            beam('Station hull arch',(x,3,0),(x,3,5.5),.3,p['steel'])
        line('Fractured station hull', [(-6,3,5.5),(-2,3,6.4),(-.5,3,6),(0,3,6.6)],.23,p['steel'])
        line('Fractured station hull',[(.5,3,6.8),(2,3,6.4),(6,3,5.5)],.23,p['steel'])
        for i in range(7):
            box('Market hanging lantern',(-3+i*.85,2,2.6+math.sin(i)*.1),(.18,.18,.25),accent if i%2 else p['cyan'])
    native(name,p,colors,(3.5,-3.3,.05),.95 if name!='kelana' else .85)
    # Physical survey sign, not interface: colonists have charted this place.
    box('Survey marker plaque',(-5,-3.2,.55),(1.85,.15,.65),p['ink'])
    text3d(name.upper(),(-5,-3.29,.55),.18,p['gold'],(math.pi/2,0,0))
    for s in [-1,1]:
        beam('Survey marker post',(-5+s*.65,-3.2,0),(-5+s*.65,-3.2,.6),.035,p['gold'])


def surface(name,colors):
    clean()
    p=palette()
    settlement(name,colors,p)
    setup(800,500,False,6)
    bpy.context.scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.008,.016,.04,1)
    light('Colony horizon light',(-4,3,9),2100,(1,.7,.43),7)
    light('Native bioluminescence',(5,-5,5),1400,colors[3],6)
    light('Ambient starlight',(-5,-6,6),1100,(.25,.5,1),7)
    camera((11,-16,10),(0,1,.9),21)
    save(name+'-site.blend')
    render('worlds/'+name+'-site.png')


def main():
    selected=args() or list(WORLDS)
    for requested in selected:
        if requested.endswith('-planet'):
            name=requested[:-7]
            planetary(name,WORLDS[name])
        elif requested.endswith('-site'):
            name=requested[:-5]
            surface(name,WORLDS[name])
        else:
            name=requested
            planetary(name,WORLDS[name])
            surface(name,WORLDS[name])


if __name__=='__main__':
    main()
