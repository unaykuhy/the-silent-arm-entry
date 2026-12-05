"""Kian and ten colony representatives: sculpted busts with authored clothing."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atelier import *
from worlds import WORLDS, native


def skin_material(color):
    mat=material('Skin with fine natural grain',color,0,.53,texture=.075)
    bsdf=mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Subsurface Weight'].default_value=.075
    bsdf.inputs['Subsurface Radius'].default_value=(1,.4,.2)
    return mat


def face(p,skin,hair,age=29,beard=False):
    # A shaped jaw, cheekbone, temple and forehead loft rather than a sphere head.
    rings=[(1.44,.19,.23),(1.5,.29,.3),(1.66,.39,.37),(1.88,.47,.4),
           (2.08,.46,.39),(2.28,.43,.36),(2.43,.35,.29),(2.51,.16,.16)]
    verts=[]
    n=40
    for z,w,d in rings:
        for i in range(n):
            a=i*math.tau/n
            y=math.sin(a)*d
            if y<0:
                y*=.92
            verts.append((math.cos(a)*w,y,z))
    faces=[]
    for j in range(len(rings)-1):
        for i in range(n):
            faces.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    faces.extend([tuple(range(n-1,-1,-1)),tuple((len(rings)-1)*n+i for i in range(n))])
    head=mesh('Sculpted jaw cheeks and brow',verts,faces,skin,0,True)
    sub=head.modifiers.new('Portrait sculpture subdivision','SUBSURF')
    sub.levels=2
    cylinder('Neck',(0,.04,1.35),.22,.48,skin,vertices=32)
    for s in [-1,1]:
        sphere('Ear cartilage',(s*.46,.015,1.99),(.105,.1,.18),skin)
        sphere('Ear concha',(s*.49,-.072,2.0),(.048,.02,.085),hair)
        sphere('Cheek plane',(s*.27,-.275,1.88),(.19,.115,.18),skin)
        sphere('Eye socket',(s*.2,-.348,2.075),(.155,.045,.1),hair)
        sphere('Eye sclera',(s*.2,-.383,2.075),(.123,.035,.061),p['white'])
        sphere('Hazel iris',(s*.2,-.414,2.075),(.044,.014,.051),p['gold'])
        sphere('Pupil',(s*.2,-.427,2.075),(.021,.008,.031),p['black'])
        sphere('Eye catchlight',(s*.2-.012,-.435,2.095),(.009,.004,.009),p['white'],12,8)
        line('Upper eyelid',[(s*.07,-.393,2.07),(s*.17,-.416,2.132),(s*.28,-.39,2.12),(s*.33,-.35,2.07)],.022,skin)
        line('Lower eyelid',[(s*.08,-.386,2.06),(s*.21,-.408,2.024),(s*.32,-.36,2.06)],.014,skin)
        line('Expressive eyebrow',[(s*.08,-.378,2.22),(s*.2,-.39,2.235),(s*.34,-.337,2.2)],.029,hair)
        sphere('Nostril wing',(s*.08,-.405,1.9),(.07,.075,.05),skin)
        sphere('Nostril',(s*.073,-.458,1.886),(.026,.012,.015),hair)
    mesh('Sculpted nose bridge',[(-.058,-.34,2.18),(.058,-.34,2.18),(-.082,-.48,1.94),
         (.082,-.48,1.94),(0,-.54,1.935),(0,-.37,1.87)],[(0,1,4),(0,4,2),(1,3,4),(2,4,5),(4,3,5)],skin,.04,True)
    lips=material('Warm natural lips',(.3,.09,.075),rough=.58)
    line('Upper lip',[(-.14,-.341,1.739),(-.055,-.378,1.76),(0,-.384,1.746),(.06,-.376,1.76),(.14,-.341,1.74)],.016,lips)
    line('Lower lip',[(-.12,-.35,1.724),(0,-.385,1.707),(.12,-.35,1.724)],.023,lips)
    line('Mouth crease',[(-.13,-.358,1.735),(0,-.39,1.733),(.13,-.358,1.735)],.008,hair)
    if beard:
        for i in range(100):
            x=RNG.uniform(-.3,.3)
            z=RNG.uniform(1.51,1.8)
            y=-.29*math.sqrt(max(.1,1-(x/.38)**2))
            line('Short beard stubble',[(x,y-.025,z),(x+.006,y-.03,z+.028)],.004,hair)
    # Individually shaped hair locks retain a mature, readable silhouette.
    for i in range(34):
        a=RNG.uniform(0,math.tau)
        r=RNG.uniform(.15,.43)
        x,y=math.cos(a)*r,math.sin(a)*r*.76+.045
        z=2.39+.18*(1-r/.48)
        lock=sphere('Sculpted hair lock',(x,y,z),(.14,.11,.07),hair,16,10)
        lock.rotation_euler=(0,.2,a+.5)


def uniform(p,main,trim,style='flight'):
    # Curved shoulder armor and separately tailored lapels.
    sphere('Tailored torso',(0,.12,.68),(.77,.37,.7),main)
    for s in [-1,1]:
        sphere('Shoulder cap',(s*.68,.1,.92),(.34,.36,.24),main)
        line('Tailored shoulder seam',[(s*.95,-.06,.9),(s*.65,-.24,1.05),(s*.26,-.28,1.12)],.02,trim)
        mesh('Angular collar lapel',[(s*.16,-.25,1.34),(s*.46,-.28,1.02),(s*.3,-.38,.8),(s*.08,-.34,1.18)],[(0,1,2,3)],trim,.025)
    line('Suit central fastening',[(0,-.25,.06),(0,-.28,.7),(0,-.3,1.2)],.016,trim)
    box('Flight badge',(-.39,-.267,.77),(.17,.055,.23),trim,.02)
    for j in range(3):
        box('Rank stitch',(.36,-.283,.7+j*.07),(.19,.02,.018),trim,.005)
    cylinder('High collar',(0,.02,1.27),.29,.18,main,vertices=32)
    ring('Collar piping',(0,.02,1.37),.29,.022,trim)


def helmet(p):
    # Open facial aperture; the star-map visor is raised above the brow.
    for s in [-1,1]:
        sphere('Helmet ear housing',(s*.52,.04,2.05),(.16,.22,.27),p['ink'])
        cylinder('Helmet ear brass ring',(s*.64,.0,2.08),.14,.05,p['gold'],(0,math.pi/2,0))
        sphere('Helmet status lamp',(s*.67,-.08,2.13),(.035,.035,.055),p['amber'])
    line('Helmet armored crown',[(-.53,.04,2.1),(-.47,.04,2.48),(0,.04,2.68),(.47,.04,2.48),(.53,.04,2.1)],.09,p['ink'])
    line('Golden helmet crown seam',[(-.53,-.025,2.1),(-.47,-.025,2.48),(0,-.025,2.68),(.47,-.025,2.48),(.53,-.025,2.1)],.02,p['gold'])
    verts=[(-.45,-.26,2.36),(.45,-.26,2.36),(.37,-.25,2.59),(-.37,-.25,2.59)]
    mesh('Raised star-map visor',verts,[(0,1,2,3)],p['glass'],.03)
    stars=[(-.3,-.275,2.44),(-.13,-.275,2.52),(.05,-.275,2.43),(.26,-.275,2.52)]
    line('Visor constellation',stars,.009,p['cyan'])
    for pos in stars:
        sphere('Visor plotted star',pos,(.021,.008,.021),p['cyan'],12,8)


def person(name):
    clean()
    p=palette()
    if name=='kian':
        main=p['ink']
        trim=p['gold']
        skin=skin_material((.42,.235,.145))
        hair=material('Kian dark cropped hair',(.025,.018,.014),rough=.72,texture=.2)
        uniform(p,main,trim)
        face(p,skin,hair,beard=True)
        helmet(p)
        scar=material('Healed cheek scar',(.66,.36,.25),rough=.68)
        line('Kian right cheek scar',[(.3,-.35,1.98),(.34,-.34,1.9),(.32,-.31,1.82)],.011,scar)
        text3d('KIAN',(-.36,-.31,.84),.08,p['gold'],(math.pi/2,0,0))
        box('Wayfinder field notebook',(.5,-.24,.38),(.24,.13,.32),p['red'],.025)
        line('Lantern suit gold stripe',[(-.58,-.27,.3),(-.55,-.28,.7),(-.55,-.23,1.06)],.025,p['gold'])
    elif name=='orrery':
        uniform(p,p['white'],p['gold'])
        box('Tender articulated neck',(0,0,1.47),(.23,.25,.4),p['steel'])
        box('Courteous Tender porcelain head',(0,0,2.04),(.78,.59,.83),p['white'],.16)
        box('Tender black facial display',(0,-.306,2.09),(.66,.07,.39),p['glass'],.09)
        for s in [-1,1]:
            line('Tender friendly eye',[(s*.1,-.35,2.1),(s*.19,-.36,2.15),(s*.28,-.35,2.1)],.025,p['cyan'])
            cylinder('Tender brass temple',(s*.44,0,2.06),.16,.08,p['gold'],(0,math.pi/2,0))
        line('Tender smile',[(-.13,-.327,1.83),(0,-.344,1.8),(.13,-.327,1.83)],.015,p['gold'])
        sphere('Concord chest core',(0,-.31,.73),(.13,.055,.13),material('Concord lime core',WORLDS[name][3],emission=4))
        ring('Concord memory halo',(0,.2,2.1),.7,.027,p['gold'],(math.pi/2,0,0))
    else:
        c=WORLDS[name]
        main=material(name+' tailored fabric',c[2],.1,.62,texture=.2)
        trim=p['gold']
        skin_colors={'kilnmoon':(.34,.16,.09),'lowlight':(.43,.45,.43),'dawnline':(.49,.29,.18),
                     'dustmere':(.33,.18,.095),'kelana':(.34,.17,.085),'rustwake':(.42,.21,.13),
                     'verdance':(.27,.13,.065),'stormcrown':(.54,.33,.22),'lattice':(.38,.21,.16)}
        skin=skin_material(skin_colors[name])
        hair=material(name+' hair',(.035,.018,.012) if name not in ['dawnline','lattice'] else (.27,.24,.17),rough=.7,texture=.2)
        uniform(p,main,trim)
        face(p,skin,hair,beard=name in ['kilnmoon','dustmere','rustwake'])
        if name=='kilnmoon':
            for s in [-1,1]:
                sphere('Smith heat goggle',(s*.22,-.31,2.37),(.18,.08,.12),p['steel'])
                sphere('Smith orange goggle lens',(s*.22,-.38,2.37),(.135,.027,.075),p['amber'])
            box('Smith leather apron',(0,-.31,.55),(.63,.08,.75),p['red'],.04)
            beam('Smith hammer handle',(.69,-.12,.4),(.69,-.12,1.14),.055,p['gold'])
            box('Smith forged hammer head',(.69,-.12,1.2),(.48,.27,.24),p['steel'])
        elif name=='lowlight':
            for s in [-1,1]:
                line('Whispering cave hood',[(s*.6,.03,1.55),(s*.59,.07,2.23),(s*.39,.08,2.65),(0,.08,2.72)],.13,p['ink'])
            for z in [1.22,1.31,1.4]:
                ring('Whisper scarf wrap',(0,.015,z),.34,.07,main)
            line('Cave bioluminescent shoulder thread',[(-.85,-.16,.94),(-.5,-.3,1.05),(-.2,-.3,1.26)],.014,p['cyan'])
        elif name=='dawnline':
            ring('Watcher observatory circlet',(0,0,2.4),.43,.035,p['gold'])
            sphere('Watcher brow lens',(0,-.4,2.4),(.09,.05,.09),p['cyan'])
            for s in [-1,1]:
                box('White astronomer mantle',(s*.55,-.1,1.06),(.5,.48,.16),p['white'],.08,(0,s*.2,0))
            ring('Astronomer armillary brooch',(-.41,-.3,.76),.12,.015,p['gold'],(math.pi/2,0,0))
        elif name=='dustmere':
            for j in range(5):
                obj=ring('Caravan woven headwrap',(0,.045,2.37+j*.045),.43-j*.018,.055,main)
                obj.scale.y=.83
                obj.rotation_euler.y=.08*j
            mesh('Caravan trailing scarf',[(.39,.1,2.39),(.52,.1,2.3),(.58,.2,1.1),(.32,.2,1.13)],[(0,1,2,3)],main,.015)
            box('Archaeologist field relic',(-.6,-.27,.7),(.22,.12,.29),p['white'])
        elif name=='kelana':
            turquoise=material('Wayfinder turquoise wrap',(.025,.36,.35),rough=.65,texture=.2)
            mesh('Kelana ocean shawl',[(-.9,-.07,1.0),(-.2,-.33,1.22),(.78,-.25,.4),(.25,-.33,.18)],[(0,1,2,3)],turquoise,.025)
            for i in range(13):
                a=math.pi+i*math.pi/12
                sphere('Coral navigator necklace',(math.cos(a)*.3,-.32,1.24+math.sin(a)*.19),(.035,)*3,main,12,8)
            ring('Three-star compass',(.45,-.32,.86),.17,.02,p['gold'],(math.pi/2,0,0))
            for x,z in [(.37,.86),(.45,.95),(.53,.86)]:
                sphere('Compass guide star',(x,-.35,z),(.025,)*3,p['cyan'])
        elif name=='rustwake':
            for s in [-1,1]:
                sphere('Salvager welding goggle',(s*.22,-.32,2.38),(.19,.095,.12),p['steel'])
                sphere('Salvager teal lens',(s*.22,-.4,2.38),(.13,.026,.075),p['cyan'])
            for j in range(4):
                box('Salvage repair patch',(-.5+j*.1,-.31,.55+j*.08),(.08,.025,.22),p['red'],.01,(0,0,-.4))
            cylinder('Salvager breather',(.63,-.18,1.03),.15,.3,p['steel'])
        elif name=='verdance':
            for i in range(5):
                leaf=sphere('Botanist living lapel',(-.52+i*.08,-.29,1.1+i*.05),(.09,.025,.04),main)
                leaf.rotation_euler.y=i*.25
            for i in range(3):
                cylinder('Seed specimen ampoule',(.3+i*.12,-.31,.71),.043,.26,p['glass'])
                sphere('Luminous seed',(.3+i*.12,-.36,.71),(.025,.02,.06),p['cyan'])
        elif name=='stormcrown':
            helmet(p)
            for i in range(3):
                ring('Sky sailor scarf',(0,.015,1.29+i*.05),.32,.05,main)
            mesh('Violet scarf trailing tail',[(.25,-.05,1.4),(.45,-.05,1.3),(.95,.1,.52),(.7,.1,.5)],[(0,1,2,3)],main,.02)
            box('Brass sky barometer',(-.43,-.3,.7),(.21,.08,.27),p['gold'])
        else:
            box('Broker cybernetic eyepiece',(.25,-.39,2.09),(.26,.06,.14),p['ink'])
            line('Magenta eyepiece glyph',[(.14,-.43,2.08),(.22,-.44,2.13),(.34,-.42,2.08)],.012,material('Bazaar neon magenta',(.9,.02,.45),emission=4))
            line('Neon jacket lapel',[(-.7,-.21,.9),(-.4,-.3,1.15),(-.2,-.34,.8)],.025,p['cyan'])
            for j in range(3):
                ring('Broker stacked ear cuff',(-.5,-.04,1.95+j*.07),.07,.012,p['gold'],(0,math.pi/2,0))
    setup(768,960,True,20)
    light('Portrait lantern key',(-3,-4,5),500,(1,.76,.53),3)
    light('Portrait ink rim',(3,1,4),650,(.12,.5,1),2.5)
    light('Face softbox',(2,-4,3),150,(.6,.8,1),3)
    camera((2.2,-9,3.0),(0,0,1.45),3.45)
    save(name+'-portrait.blend')
    render('portraits/'+name+'.png')


def cockpit_silhouette():
    clean()
    p=palette()
    box('Pilot seat',(0,.2,.9),(.8,.55,1.5),p['black'],.2)
    sphere('Seated Kian torso',(0,0,1.0),(.36,.25,.55),p['ink'])
    sphere('Pilot sealed helmet',(0,-.08,1.68),(.3,.29,.34),p['ink'])
    sphere('Helmet dark visor',(0,-.3,1.72),(.25,.08,.18),p['glass'])
    line('Helmet lantern gold stripe',[(-.25,-.2,1.87),(0,-.33,1.94),(.25,-.2,1.87)],.025,p['gold'])
    box('Helmet lamp',(0,-.379,1.77),(.18,.025,.035),p['amber'],.01)
    for s in [-1,1]:
        beam('Pilot forearm',(s*.25,-.06,1.2),(s*.35,-.56,.9),.11,p['ink'])
        beam('Pilot seated leg',(s*.17,-.05,.6),(s*.24,-.65,.2),.13,p['ink'])
        box('Cockpit side control',(s*.52,-.4,.9),(.16,.5,.18),p['steel'])
        for j in range(3):
            box('Cockpit control lamp',(s*.52,-.5+j*.12,1.0),(.06,.05,.025),p['cyan'])
    setup(512,640,True,16)
    light('Cockpit blue instrument glow',(0,-2,1.2),12,(.05,.4,1),1)
    light('Cockpit rear rim',(0,2,3),45,(.12,.3,.6),2)
    camera((1,-5,2.4),(0,-.1,1),2.6)
    save('kian-cockpit.blend')
    render('portraits/kian-cockpit.png')


def native_portrait(name):
    clean()
    p=palette()
    native(name,p,WORLDS[name],(0,0,0),1)
    rock=material('Native home fragment',WORLDS[name][0],rough=.7,texture=.35)
    cylinder('Fragment of home',(0,0,-.13),2.1,.25,rock,vertices=64)
    if name in ['kelana','lowlight']:
        ring('Native tidal luminescence',(0,0,.02),1.6,.025,p['cyan'])
    setup(800,800,True,16)
    light('Native soft lantern',(-4,-5,7),1000,(1,.7,.4),5)
    light('Native home light',(3,2,4),1200,WORLDS[name][3],4)
    camera((4,-9,4),(0,0,1),6.4 if name=='kelana' else 4.9)
    save(name+'-native.blend')
    render('natives/'+name+'.png')


if __name__=='__main__':
    selected=args() or ['kian']+list(WORLDS)+['cockpit']
    for name in selected:
        if name=='cockpit':
            cockpit_silhouette()
        elif name.startswith('native-'):
            native_portrait(name[7:])
        else:
            person(name)
