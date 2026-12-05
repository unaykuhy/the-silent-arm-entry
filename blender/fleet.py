"""Ten original flight silhouettes. +Y is the bow; aft chase camera looks +Y."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atelier import *


def engine(x,y,z,r,p,kind='cyan',length=.9):
    cylinder('Ceramic thruster shroud',(x,y,z),r,length,p['steel'],(math.pi/2,0,0))
    for offset in [-.32,-.05,.22]:
        ring('Nozzle thermal baffle',(x,y+offset,z),r*1.03,.045,p['gold'],(math.pi/2,0,0))
    cylinder('Dark exhaust throat',(x,y-length*.52,z),r*.79,.045,p['black'],(math.pi/2,0,0))
    cylinder('Luminous exhaust core',(x,y-length*.56,z),r*.52,.05,p[kind],(math.pi/2,0,0))
    ring('Ionized nozzle lip',(x,y-length*.57,z),r*.73,.035,p[kind],(math.pi/2,0,0))
    for a in range(0,360,60):
        rad=math.radians(a)
        beam('Nozzle petal',(x+math.cos(rad)*r*.85,y-.25,z+math.sin(rad)*r*.85),
             (x+math.cos(rad)*r*.97,y+.25,z+math.sin(rad)*r*.97),.035,p['steel'])


def cockpit(y,z,p,width=.68,length=1.25):
    sphere('Armored cockpit collar',(0,y,z-.13),(width*1.16,length*1.05,.5),p['gold'])
    sphere('Smoked star-map canopy',(0,y,z),(width,length,.5),p['glass'])
    for side in [-1,1]:
        line('Canopy luminous frame',[(side*width*.8,y-length*.65,z+.15),
             (side*width*.76,y+.05,z+.4),(side*width*.36,y+length*.86,z+.2)],.025,p['gold'])
    line('Cockpit central rib',[(0,y-length*.98,z+.11),(0,y,z+.5),(0,y+length*.97,z+.08)],.028,p['steel'])
    sphere('Kian helmet silhouette',(0,y-.12,z+.17),(.15,.16,.16),p['black'],16,12)
    box('Helmet lantern',(0,y-.21,z+.19),(.14,.04,.035),p['amber'],.015)
    for i in range(5):
        sphere('Canopy chart star',(-.3+i*.14,y+.25+(i%2)*.22,z+.43-(i%2)*.03),(.018,.018,.018),p['cyan'],8,4)


def panel(x,y,z,w,h,p,mat=None):
    box('Recessed access panel',(x,y,z),(w,h,.055),mat or p['steel'],.025)
    for dx in [-w*.4,w*.4]:
        for dy in [-h*.38,h*.38]:
            cylinder('Captive fastener',(x+dx,y+dy,z+.035),.025,.018,p['gold'],vertices=8)


def vents(x,y,z,p,count=5):
    for i in range(count):
        box('Heat exchanger slit',(x,y+i*.17,z),(.48,.065,.04),p['black'],.01)


def nav(x,y,z,p):
    sphere('Navigation beacon',(x,y,z),(.06,.09,.06),p['amber'],12,8)


def markings(name,y,z,p):
    text3d(name.upper(),(0,y,z),.22,p['gold'])
    for s in [-1,1]:
        box('Lantern Arm flight stripe',(s*.77,y-.05,z),(.09,1.2,.025),p['gold'],.015)


def wren(p):
    hull('Wren patched keel',[(-2.7,.7,.36,0),(-1.9,1.0,.56,0),(.5,.89,.42,.08),(2.8,.29,.21,0)],p['ink'])
    for s in [-1,1]:
        wing('Stub stabilizer',[(s*.7,-1.4),(s*2.5,-1.9),(s*2.65,-.9),(s*.85,.5)],0,.16,p['white'])
        box('Repair wing patch',(s*1.8,-1.05,.10),(.65,.68,.065),p['red'] if s==1 else p['ink'])
        beam('Outrigger spar',(s*.8,-1.2,-.08),(s*2,-1.8,-.05),.1,p['gold'])
        engine(s*1.2,-2.15,-.05,.48,p)
        nav(s*2.5,-1.75,.16,p)
        panel(s*.55,-1.1,.55,.6,.66,p)
        vents(s*.85,-.45,.42,p,4)
    cockpit(.9,.51,p,.6,1.0)
    box('Field-welded hull patch',(.43,1.9,.28),(.44,.62,.06),p['red'])
    beam('Bent communications aerial',(-.55,-.7,.5),(-.8,-.9,1.35),.025,p['steel'])
    sphere('Repair lantern',(.63,-.62,.65),(.13,.13,.14),p['amber'])
    markings('WREN',-1.7,.62,p)


def anvil(p):
    armor=material('Kilnmoon furnace armor',(.32,.085,.025),.78,.35,texture=.22)
    box('Steel freight citadel',(0,-.15,0),(3.35,4.4,1.25),armor,.22)
    for s in [-1,1]:
        box('Load-bearing corner rail',(s*1.75,-.25,.05),(.3,4.9,1.55),p['steel'])
        for j in range(4):
            panel(s*.86,-1.7+j*.95,.69,1.15,.77,p,armor)
            box('Ribbed cargo lock',(s*1.94,-1.7+j*.95,.1),(.18,.15,1.2),p['gold'])
        engine(s*1.06,-2.7,-.05,.7,p,'amber')
        box('Asteroid impact ram',(s*.92,2.4,0),(1.3,.65,1.2),p['steel'])
        for j in range(4):
            box('Furnace hazard chevron',(s*.92+(j-1.5)*.22,2.76,.1),(.12,.035,.72),p['gold'],.01,(0,-.38,0))
        vents(s*1.73,-1.0,.86,p,9)
    cockpit(1.4,.89,p,.58,.65)
    cylinder('Ore induction core',(0,-.5,1),.57,.6,p['steel'])
    ring('Furnace containment',(0,-.5,1.33),.44,.07,p['amber'])
    markings('ANVIL',-1.8,.75,p)


def shade(p):
    obsidian=material('Shade obsidian interference skin',(.014,.022,.042),.9,.19,texture=.07)
    hull('Obsidian teardrop',[(-3.25,.08,.07,-.1),(-2.3,.78,.32,0),(-.3,1.36,.58,0),(1.7,.83,.4,.02),(3.0,.06,.08,0)],obsidian)
    for s in [-1,1]:
        wing('Blade fin',[(s*.6,-.7),(s*2.3,-2.0),(s*1.8,.6),(s*.4,2)],-.13,.09,obsidian)
        line('Cloak interference vein',[(s*.25,2.3,.21),(s*.9,.4,.49),(s*.74,-1.2,.38),(s*.25,-2.7,.13)],.021,p['cyan'])
        engine(s*.54,-2.0,-.12,.26,p)
        for j in range(5):
            panel(s*.93,-.8+j*.33,.47,.21,.21,p,obsidian)
    cockpit(.9,.41,p,.4,.85)
    for r in [1.5,1.8]:
        line('Cloak emitter arc',[(math.cos(a)*r,-1.35,math.sin(a)*r*.33) for a in [i*math.pi/24 for i in range(49)]],.017,p['cyan'])


def argus(p):
    box('Observatory avionics spine',(0,-.2,0),(1.2,5.8,.82),p['white'])
    for y in [.0,1.1,2.1,3.0]:
        cylinder('Telescope barrel',(0,y,.25),.72,.78,p['white'],(math.pi/2,0,0))
        ring('Optical barrel bracing',(0,y+.35,.25),.73,.065,p['gold'],(math.pi/2,0,0))
    cylinder('Deep Scan objective',(0,3.48,.25),.6,.06,p['glass'],(math.pi/2,0,0))
    ring('Scan emitter aperture',(0,3.53,.25),.5,.037,p['cyan'],(math.pi/2,0,0))
    for s in [-1,1]:
        wing('Instrument wing',[(s*.5,-1.5),(s*2.7,-1.8),(s*2.3,.7),(s*.5,1.5)],-.16,.15,p['white'])
        engine(s*1.28,-2.7,-.06,.48,p)
        for j in range(4):
            panel(s*1.65,-1.1+j*.42,.03,.7,.29,p,p['glass'])
        beam('Optical truss',(s*.65,1.5,.36),(s*1.5,-1.4,.4),.05,p['gold'])
    cockpit(-1.8,.55,p,.49,.65)
    ring('Dorsal interferometer',(0,-.1,1.25),.75,.045,p['gold'],(math.pi/2,0,0))
    beam('Sensor mast',(0,-.1,.45),(0,-.1,1.2),.05,p['steel'])


def dromedary(p):
    saffron=material('Dustmere saffron ceramic',(.65,.36,.075),.43,.42,texture=.2)
    box('Long caravan chassis',(0,0,-.25),(2.1,6.0,.7),p['steel'])
    for s in [-1,1]:
        cylinder('Long-range fuel vessel',(s*.81,-.4,.35),.66,4.2,saffron,(math.pi/2,0,0))
        sphere('Pressure vessel endcap',(s*.81,1.7,.35),(.66,.6,.66),saffron)
        for y in [-2,-.7,.7,1.6]:
            ring('Tank retention hoop',(s*.81,y,.35),.69,.065,p['gold'],(math.pi/2,0,0))
        engine(s*.84,-2.9,.2,.54,p,'amber')
        box('Rover loading side-bay',(s*1.57,-.1,-.18),(.55,2.4,.6),p['ink'])
        for j in range(5):
            box('Rover bay hinge',(s*1.88,-1+j*.43,-.18),(.07,.12,.45),p['gold'])
    sphere('Humped reserve tank',(0,-.25,1.12),(.7,1.15,.7),saffron)
    box('Forward command cabin',(0,2.05,.22),(1.1,1.6,.78),saffron)
    cockpit(2.0,.75,p,.46,.75)
    beam('Caravan pennant mast',(-.4,-.3,1.4),(-.4,-.3,2.25),.035,p['gold'])
    mesh('Caravan pennant',[(-.4,-.3,2.2),(-.4,.7,2.08),(-.4,-.3,1.83)],[(0,1,2)],p['red'],0)
    markings('DROMEDARY',-1.8,1.04,p)


def layar(p):
    coral=material('Kelana coral lacquer',(.68,.16,.105),.4,.3,texture=.1)
    solar=material('Turquoise photovoltaic silk',(.025,.32,.39),.7,.23,texture=.12)
    hull('Layar ocean-keel',[(-2.6,.26,.23,0),(-.5,.47,.37,0),(1.8,.3,.25,0),(3,.07,.1,.1)],coral)
    cockpit(1.0,.42,p,.35,.85)
    for s in [-1,1]:
        beam('Curved outrigger root',(s*.25,.9,-.15),(s*2.3,.3,-.32),.075,p['gold'])
        beam('Aft outrigger root',(s*.3,-1.2,-.15),(s*2.3,-1,-.32),.075,p['gold'])
        hull_obj=hull('Outrigger float',[(-1.9,.16,.19,-.25),(.3,.21,.2,-.25),(1.7,.02,.04,-.25)],p['ink'])
        hull_obj.location.x=s*2.3
        outline=[(s*.65,-1.4),(s*4.25,-2.1),(s*3.45,1.6),(s*.7,2.3)]
        wing('Solar sail membrane',outline,.5,.025,solar)
        line('Golden sail perimeter',[(x,y,.55) for x,y in outline+[outline[0]]],.04,p['gold'])
        for j in range(1,9):
            t=j/9
            x=s*(.7+2.9*t)
            line('Solar lattice warp',[(x,-1.4-.7*t,.54),(x,2.3-.7*t,.54)],.012,p['gold'])
        for j in range(1,7):
            y=-1.4+j*.48
            line('Solar lattice weft',[(s*.7,y,.54),(s*(4.05-(y+1.4)*.25),y-.3,.54)],.012,p['gold'])
        nav(s*4.2,-2.1,.55,p)
    beam('Navigation sail mast',(0,-.4,.2),(0,-.4,1.9),.055,p['gold'])
    mesh('Upright coral sail',[(0,-.4,1.9),(0,-1.9,.65),(0,.9,.65)],[(0,1,2)],coral,0)
    for i in range(3):
        sphere('Guide-star navigation bead',(0,-.5+i*.34,1.84),(.06,.06,.06),p['cyan'])


def tessera(p):
    lime=material('Concord signal lime',(.47,.85,.12),.3,.3,3)
    for x,y,z,sz in [(0,0,0,1.3),(-1.5,-.5,0,1), (1.5,-.5,0,1),(0,-1.65,0,1.15),(0,1.5,0,.95),(-1.2,1.1,.25,.75),(1.2,1.1,.25,.75)]:
        box('Independent Tessera module',(x,y,z),(sz,sz*1.2,sz*.8),p['white'])
        panel(x,y,z+sz*.42,sz*.7,sz*.65,p)
        for dx in [-.38,.38]:
            box('Lime module coupling',(x+dx*sz,y,z+sz*.43),(.035,sz*.9,.03),lime)
    for s in [-1,1]:
        beam('Modular load lattice',(0,-.3,0),(s*1.5,-.5,0),.13,p['steel'])
        engine(s*1.5,-1.5,0,.4,p)
    cockpit(1.3,.56,p,.4,.56)
    for x,y,z in [(-2.4,.75,1.05),(2.35,.9,1.1),(.1,-2.25,1.4)]:
        box('Autonomous repair drone',(x,y,z),(.45,.5,.38),p['white'])
        sphere('Drone eye',(x,y-.26,z),(.13,.07,.1),lime)
        for s in [-1,1]:
            beam('Drone manipulator',(x+s*.17,y,z-.12),(x+s*.36,y+.1,z-.4),.025,p['gold'])
        ring('Drone ion levitator',(x,y,z-.25),.24,.025,p['cyan'])


def sawtooth(p):
    rust=material('Rustwake oxidized salvage plate',(.4,.12,.055),.78,.45,texture=.32)
    hull('Sawtooth armored wedge',[(-2.5,1.1,.52,0),(-.5,1.4,.7,0),(2.5,.62,.35,0)],rust)
    for s in [-1,1]:
        box('Cutter support armor',(s*1.5,.15,-.1),(.55,4.3,.65),p['steel'])
        for j in range(7):
            y=-1.6+j*.6
            wing('Tungsten cutter tooth',[(s*1.5,y-.25),(s*2.45,y),(s*1.5,y+.35)],.15,.35,p['white'])
            box('Cutter induction feed',(s*1.45,y,.35),(.14,.25,.12),p['cyan'])
        engine(s*.9,-2.65,0,.61,p,'amber')
        panel(s*.74,-.8,.75,.7,1.1,p,rust)
        for j in range(4):
            box('Armor weld seam',(s*.9,-1.5+j*.5,.77),(.9,.045,.04),p['gold'])
    cockpit(.7,.73,p,.5,.68)
    cylinder('Asteroid cutting spindle',(0,2.2,-.02),.47,.8,p['steel'],(math.pi/2,0,0))
    for i in range(8):
        a=i*math.tau/8
        sphere('Cutting plasma node',(math.cos(a)*.38,2.65,math.sin(a)*.38),(.055,.055,.055),p['amber'])


def mothlight(p):
    leaf=material('Verdance grown emerald hull',(.025,.2,.095),.55,.28,texture=.2)
    vein=material('Living repair veins',(.12,.8,.36),.3,.3,2)
    hull('Mothlight seed fuselage',[(-2.6,.15,.18,0),(-.6,.68,.4,0),(1.5,.5,.3,0),(2.7,.06,.08,.05)],leaf)
    for s in [-1,1]:
        verts=[]
        for i in range(13):
            t=i/12
            y=-2.1+4.2*t
            width=math.sin(math.pi*t)**.75*2.8+.35
            verts.extend([(s*.45,y,.12),(s*width,y,.2+math.sin(math.pi*t)*.65)])
        mesh('Curving leaf wing',verts,[(i*2,i*2+1,i*2+3,i*2+2) for i in range(12)],leaf,.03,True)
        line('Bioluminescent leading vein',[(s*(math.sin(math.pi*i/12)**.75*2.8+.35),-2.1+4.2*i/12,.2+math.sin(math.pi*i/12)*.65) for i in range(13)],.035,vein)
        for j in range(1,7):
            t=j/8
            y=-2.1+4.2*t
            width=math.sin(math.pi*t)**.75*2.8+.35
            line('Repair capillary',[(s*.45,y-.35,.18),(s*width*.6,y,.45),(s*width,y+.12,.2+math.sin(math.pi*t)*.65)],.02,vein)
        engine(s*.59,-2.0,-.1,.35,p)
    cockpit(.8,.48,p,.41,.8)
    for y in [-1.7,-1,-.3]:
        sphere('Self-repair seed capsule',(0,y,.5),(.2,.27,.17),vein)


def squall(p):
    violet=material('Stormcrown violet enamel',(.16,.055,.28),.7,.25,texture=.1)
    hull('Squall needle fuselage',[(-2.5,.67,.35,0),(-.4,.6,.38,0),(3.4,.05,.05,.02)],violet)
    for s in [-1,1]:
        wing('Severely swept racing wing',[(s*.4,1.1),(s*3.9,-2.65),(s*3.7,-3.0),(s*.4,-1.9)],-.08,.12,violet)
        line('Brass wing edge',[(s*.4,1.1,.03),(s*3.9,-2.65,.03),(s*3.7,-3,.03)],.045,p['gold'])
        engine(s*.67,-2.5,0,.44,p,'cyan',1.25)
        mesh('Upturned tail vane',[(s*.5,-1.7,.05),(s*.65,-2.7,.05),(s*.65,-2.5,1.2)],[(0,1,2)],violet,0)
        beam('Tail vane support',(s*.5,-2.2,0),(s*.65,-2.2,1),.055,p['gold'])
        for j in range(3):
            panel(s*1.45+s*j*.45,-1.2-j*.4,.04,.26,.4,p,violet)
        nav(s*3.8,-2.7,.06,p)
    cockpit(.65,.4,p,.42,.95)
    for y in [-1.9,-1.5,-1.1]:
        box('Dash capacitor spine',(0,y,.46),(.22,.2,.13),p['cyan'])


BUILDERS={'wren':wren,'anvil':anvil,'shade':shade,'argus':argus,'dromedary':dromedary,
          'layar':layar,'tessera':tessera,'sawtooth':sawtooth,'mothlight':mothlight,'squall':squall}


def main():
    selected=args() or list(BUILDERS)
    for name in selected:
        clean()
        p=palette()
        BUILDERS[name](p)
        setup(960,720,True,24)
        studio()
        extent=11.0 if name=='layar' else 9.6
        camera((7.8,11.2,7.8),(0,0,.15),extent)
        save(name+'.blend')
        render('ships/'+name+'-hero.png')
        camera((1.1,-12,5.6),(0,0,.1),extent)
        render('ships/'+name+'-chase.png')


if __name__=='__main__':
    main()
