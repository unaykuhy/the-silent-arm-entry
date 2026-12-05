"""Session 3: ten independently authored space-colony arrival sites."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from revision import *
from revise_life import native
from worlds import WORLDS

def stars(p,name):
    rng=random.Random(name)
    st=material('Distant stars',(.66,.79,1),emission=3)
    for j in range(165):
        u=rng.uniform(-18,18);v=rng.uniform(-10,10)
        pos=(-6+.89*u-.20*v,16+.45*u+.40*v,-6+.89*v)
        sphere('Vacuum starfield',pos,(.024+rng.random()*.026,)*3,st,12,8)
    moon=material('Companion moon basalt',(.12,.16,.23),rough=.9,texture=.25)
    organic('Orbital companion moon',(-9,11,3),(1.5,)*3,moon,.02,4)

def rockbase(name,color,p):
    geology=material(name+' local regolith',color,rough=.86,texture=.3)
    organic(name+' surveyed asteroid crust',(0,1,-.7),(9,7,1.1),geology,.12,list(WORLDS).index(name))
    rng=random.Random(name)
    for j in range(9):
        a=j*math.pi/8
        organic('Natural impact escarpment',(8*math.cos(a),4+2*math.sin(a),.5),(.8,1,1+rng.random()*1.5),geology,.18,j)
    return geology

def airlock(name,loc,p,accent,r=.5):
    x,y,z=loc
    cylinder(name+' circular pressure door',(x,y,z),r,.16,p['steel'],(math.pi/2,0,0),64)
    ring(name+' luminous seal',(x,y-.1,z),r*.86,.025,accent,(math.pi/2,0,0))
    box(name+' locking bar',(x,y-.13,z),(.08,.07,r*1.3),p['gold'],.025)
    box(name+' oxygen control panel',(x+r+.16,y-.10,z),(.18,.06,.30),p['glass'],.03)

def vessel(name,loc,scale,p,accent):
    x,y,z=loc
    sphere(name+' continuous pressure shell',loc,scale,p['white'],64,40)
    airlock(name,(x,y-scale[1]-.01,z),p,accent,min(.42,scale[0]*.4))
    for s in [-1,1]:capsule(name+' external service line',(x+s*scale[0]*.65,y-.5,z),(x+s*scale[0]*.65,y+.5,z),.045,p['gold'])

def site(name):
    clean();p=palette();col=WORLDS[name]
    accent=material(name+' colony signal',col[2],metallic=.3,rough=.4,emission=.9)
    dark=p['steel'];stars(p,name)
    if name=='kilnmoon':
        geo=rockbase(name,(.14,.045,.025),p)
        # Volcanic moon foundry: rounded pressure furnaces, pipes and heat radiators.
        for j,(x,y) in enumerate([(-2,2),(1,3),(4,4)]):
            cylinder('Vacuum induction furnace',(x,y,1.45),.95,2.4,dark,vertices=96)
            sphere('Foundry insulated crown',(x,y,2.65),(.95,.95,.35),dark,64,32)
            for z in [.5,1.8,2.5]:ring('Furnace heat exchanger',(x,y,z),1.0,.065,p['gold'])
            for k in range(7):
                a=k*math.tau/7;capsule('Furnace cooling fin',(x+math.cos(a),y+math.sin(a),.6),(x+math.cos(a),y+math.sin(a),2.1),.055,p['steel'])
            airlock('Foundry service',(x,y-.95,1.2),p,accent,.35)
            curve('Molten transfer conduit',[(x,y,.5),(x-.5,y-1,.5),(x-1,y-1.5,.5)],.12,accent)
        curve('Fissure under the colony',[(-8,-4,.1),(-5,-2,.20),(-6,1,.15),(-4,4,.2)],.12,accent)
        for s in [-1,1]:capsule('Ore maglev rail',(-4+s*.45,-3,.3),(-4+s*.45,1,.3),.055,p['gold'])
        vessel('Foundry oxygen refuge',(-4,4,1),(1.3,1,1),p,accent)
    elif name=='lowlight':
        geo=rockbase(name,(.025,.075,.10),p)
        # A carved asteroid grotto has continuous eroded arches, never open pipes.
        for x in [-5,0,5]:
            pts=[(x-2,5,.2),(x-2.1,5,2.4),(x-1.1,5,4.8),(x+.2,5,5.2),(x+1.8,5,3.6),(x+2,5,.2)]
            ob=curve('Eroded asteroid vault',pts,.50,geo)
            for j,bp in enumerate(ob.data.splines[0].bezier_points):bp.radius=1+.15*math.sin(j*3)
        for x,y,z in [(-2,1,.9),(1,2,1.4),(4,3,.8)]:
            vessel('Whispering photon capsule',(x,y,z),(1.1,.7,.65),p,accent)
            capsule('Capsule suspension',(x,y,z+.3),(x,y,3.7),.025,p['gold'])
        for j in range(22):
            a=j*2.4;r=2+j%4
            organic('Glowmind photon culture',(math.cos(a)*r,math.sin(a)*r,.3),(.12,.14,.3),accent,.12,j)
        curve('Colony oxygen umbilical',[(-5,-2,.35),(-2,-1,.35),(0,1,.35),(3,2,.35)],.08,p['steel'])
    elif name=='dawnline':
        geo=rockbase(name,(.26,.25,.21),p)
        # Lunar observatory: one ribbed lens barrel on a tracking gimbal.
        cylinder('Observatory primary pressure drum',(0,3,1.25),1.65,2.2,p['white'],vertices=96)
        sphere('Observatory main dome',(0,3,2.30),(1.65,1.65,1.0),p['white'],64,40)
        airlock('Lunar observatory',(0,1.32,1.2),p,accent,.55)
        for j in range(3):
            x=-4+j*4;y=4 if j!=1 else 6
            capsule('Heliostat tracking pedestal',(x,y,.3),(x,y,2.3),.10,p['gold'])
            ob=ring('Hex-free circular solar reflector',(x,y,2.7),1.05,.065,p['gold'],(.8,.3,.0))
            ob=sphere('Polished concave mirror',(x,y,2.7),(1,.1,1),p['glass'],64,40);ob.rotation_euler.x=-.5
            for k in range(5):curve('Reflector radial calibration',[(x,y-.12,2.7),(x+math.cos(k*math.tau/5),y-.12,2.7+math.sin(k*math.tau/5))],.012,p['gold'])
        ring('Celestial armillary',(0,3,3.6),2.2,.05,p['gold'],(math.pi/2,.3,0))
    elif name=='dustmere':
        geo=rockbase(name,(.28,.17,.06),p)
        # Vacuum caravan: long sealed sandcrawler capsules, no terrestrial tents.
        for j in range(3):
            x=-3+j*3;y=2+j*.8
            vessel('Archaeology crawler',(x,y,1.15),(.85,1.7,.8),p,accent)
            for s in [-1,1]:
                capsule('Crawler levitation skid',(x+s*.9,y-1,.35),(x+s*.9,y+1,.35),.10,dark)
                curve('Saffron micrometeor shield',[(x+s*.95,y-1.3,1.6),(x+s*1.0,y,2.1),(x+s*.95,y+1.3,1.6)],.055,p['gold'])
        cylinder('Subsurface ice bore',(0,-.5,.3),1,.4,p['steel'],vertices=96)
        for z in [.55,.75]:ring('Bore pressure collars',(0,-.5,z),.7,.05,p['gold'])
        capsule('Core sample drill',(0,-.5,.4),(0,-.5,2.0),.11,dark)
        for j in range(4):box('Sealed relic canister',(-4+j*.6,-1,.5),(.34,.5,.7),p['steel'],.12)
    elif name=='kelana':
        sea=material('Exoplanet deep ocean',(.012,.075,.12),.6,.25,texture=.1)
        cylinder('Open alien ocean',(0,0,-.6),70,.2,sea,vertices=128)
        # A flowing crescent ocean habitat, suspended above abyssal alien water.
        pts=[(5*math.cos(a),2+3*math.sin(a),.45) for a in [j*math.pi/22 for j in range(23)]]
        curve('Kelana crescent pressure spine',pts,.37,p['steel'])
        for j in range(5):
            a=j*math.pi/4;x=5*math.cos(a);y=2+3*math.sin(a)
            vessel('Navigator hydrophone bell',(x,y,1.5),(.85,.85,1.35),p,accent)
            for z in [1.0,1.8]:ring('Ocean depth seal',(x,y,z),.86,.035,p['gold'])
        for x,z in [(-1,4.7),(0,5.1),(1,4.7)]:
            capsule('Guide-star antenna',(x,3,2),(x,3,z),.035,p['gold']);sphere('Guide-star navigation beacon',(x,3,z),(.10,)*3,accent,32,20)
        for j in range(5):curve('Deep Singer sonar wave',[(x,-1-j*.6,.01) for x in [-3,-2,-1,0,1,2,3]],.012,accent)
    elif name=='orrery':
        # Radial orbital archive: polished concentric platforms, no rocky village.
        cylinder('Concord radial memory deck',(0,2,.0),6,.35,dark,vertices=128)
        for r in [2,3.5,5.7]:ring('Concord encoded orbit',(0,2,.2),r,.026,p['gold'])
        for j in range(8):
            a=j*math.tau/8;x=4.3*math.cos(a);y=2+4.3*math.sin(a)
            cylinder('Archive cylindrical memory tower',(x,y,1.3),.43,2.2,p['white'],vertices=64)
            for z in [.5,1,1.5,2]:ring('Memory disk',(x,y,z),.47,.035,dark)
            sphere('Memory signal',(x,y,2.5),(.14,)*3,accent,32,20)
        sphere('Core Tender reactor',(0,2,2),(.9,)*3,accent,64,40)
        for j in range(3):ring('Core containment gimbal',(0,2,2),1.3+j*.3,.065,p['gold'],(.5+j*.65,j*.4,0))
        for s in [-1,1]:curve('Concord docking prong',[(s*.7,-5,.2),(s*.7,-3,.2),(s*2,-1,.2)],.08,p['white'])
    elif name=='rustwake':
        geo=rockbase(name,(.12,.065,.045),p)
        # Dismantled spacecraft hangar, gantries and exposed curved rib bulkheads.
        for y in [1,2,3,4,5]:
            pts=[(-3,y,.4),(-3,y,2),(-2,y,3.4),(0,y,3.9),(2,y,3.4),(3,y,2),(3,y,.4)]
            curve('Shipbreaking hull rib',pts,.095,p['steel'])
        for s in [-1,1]:
            box('Split spacecraft hull plate',(s*2.6,3,1.1),(.25,4.5,1.5),p['red'],.15,(0,s*.25,0))
            capsule('Shipyard gantry support',(s*4,3,0),(s*4,3,5),.12,p['gold'])
        capsule('Shipyard attached gantry crossbeam',(-4,3,5),(4,3,5),.15,dark)
        capsule('Suspended cargo cable',(1.5,3,5),(1.5,3,2.6),.016,p['steel'])
        ring('Magnetic crane grapple',(1.5,3,2.5),.3,.06,p['gold'],(math.pi/2,0,0))
        for j in range(7):
            sphere('Recovered spacecraft pressure tank',(-5+j*.6,0,.5),(.22,.50,.22),p['steel'],40,24)
        vessel('Shipyard airlock refuge',(-5,4,1),(.8,1,1.2),p,accent)
    elif name=='verdance':
        # Sealed xenobotany orbital greenhouse: cultures never read as an Earth garden.
        cylinder('Biosphere orbital deck',(0,2,-.1),6.5,.35,p['steel'],vertices=128)
        for j in range(3):
            x=-3+j*3
            cylinder('Sterile xenobiology tower',(x,3,1.6),.85,3,p['glass'],vertices=96)
            for z in [.2,.5,1.3,2.1,3.2]:ring('Sealed bioreactor pressure frame',(x,3,z),.89,.055,p['white'])
            for k in range(9):
                z=.5+k*.27;curve('Alien culture helix',[(x+.5*math.cos(z*3+a),3+.5*math.sin(z*3+a),z+a*.2) for a in [0,.4,.8,1.2]],.045,accent)
        for j in range(7):
            a=j*math.pi/6;curve('Orbital greenhouse meridian',[(6*math.cos(a),2+6*math.sin(a),.1),(4*math.cos(a),2+4*math.sin(a),4),(0,2,5.6),(-4*math.cos(a),2-4*math.sin(a),4),(-6*math.cos(a),2-6*math.sin(a),.1)],.035,p['gold'])
        airlock('Quarantine chamber',(-4,-1,1),p,accent,.6)
        for j in range(3):capsule('Closed nutrient circuit',(-3+j*3,2,.35),(-3+j*3,-1,.35),.055,p['white'])
    elif name=='stormcrown':
        # Aerostat colony above a gas giant, with no island or terrestrial houses.
        cloud=material('Gas giant cloud horizon',(.035,.025,.11),rough=1,texture=.25)
        sphere('Gas giant limb',(0,10,-22),(36,36,22),cloud,96,48)
        for j in range(3):
            x=-4+j*4;y=2+j
            cylinder('Aerostat suspended district',(x,y,1),1.55,.25,dark,vertices=96)
            vessel('Sky pressure cabin',(x,y,1.65),(1,.7,.58),p,accent)
            sphere('Elongated helium lift envelope',(x,y,4.15),(1.2,1.8,.75),p['gold'],64,40)
            for s in [-1,1]:capsule('Aerostat load cable',(x+s*.8,y,1.1),(x+s*.8,y,4.1),.02,p['steel'])
        curve('Sky colony docking bridge',[(-4,2,1),(-2,2.5,1),(0,3,1),(2,3.5,.9),(4,4,1)],.14,p['steel'])
        for x in [-7,7]:curve('Magnetospheric lightning',[(x,7,7),(x-.4,7,5),(x+.5,7,4),(x-.1,7,2)],.018,accent)
    else:
        # Lattice: a fractured orbital trading torus and maglev concourse.
        cylinder('Bazaar central docking deck',(0,2,.0),6.8,.35,p['steel'],vertices=128)
        for s in [-1,1]:
            pts=[]
            for j in range(41):
                a=(-.10+j*1.4/40) if s==1 else (math.pi+.1-j*1.4/40)
                pts.append((6.6*math.cos(a),4,1+5.7*math.sin(a)))
            curve('Fractured station torus '+str(s),pts,.30,dark)
            curve('Station torus power rail '+str(s),[(x,y-.31,z) for x,y,z in pts],.027,accent)
        for j in range(5):
            a=.2+j*.66;x=4.6*math.cos(a);y=2+3*math.sin(a)
            vessel('Orbiting exchange capsule',(x,y,1.25),(.72,.72,1.0),p,accent)
            ring('Exchange floating transaction band',(x,y,1.75),.9,.035,accent)
        for j in range(11):
            y=-3+j*.6;curve('Maglev cargo route',[(-5,y,.22),(0,y,.22),(5,y,.22)],.012,accent if j%2 else p['cyan'])
        for j in range(3):box('Maglev sealed cargo sled',(-3+j*1.3,-1,.5),(.7,1,.5),p['steel'],.15)
        airlock('Station pressure lock',(-5,3,1.4),p,accent,.7)
    native(name,p,col,(3.7,-3,.18 if name not in ['kelana','stormcrown'] else .3),.9 if name!='kelana' else .65)
    production(1000,625,False,12)
    bpy.context.scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.004,.009,.024,1)
    light('Lantern colony worklights',(-4,-3,9),1800,(1,.76,.46),7)
    light('Companion starlight',(5,-5,7),1500,(.34,.57,1),8)
    light('Orbital blue rim',(0,8,9),1800,(.35,.55,1),7)
    camera((12,-22,13),(0,1.5,1.7),23)
    sign=box('Colony arrival identification',(-4.7,-4,1),(4.4,.7,.09),p['ink'],.12)
    sign.rotation_euler=bpy.context.scene.camera.rotation_euler
    normal=sign.rotation_euler.to_matrix()@Vector((0,0,.06))
    face_camera_text(name.upper(),Vector(sign.location)+normal,.36,material('Colony readable gold',(.95,.75,.4),emission=.8))
    save_render(name+'-site','worlds/'+name+'-site.png')

if __name__=='__main__':
    for name in args() or WORLDS:site(name)
