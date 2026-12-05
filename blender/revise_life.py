"""Ten independent native anatomies; smooth organic surfaces and articulated machines."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from revision import *
from worlds import WORLDS

def leaf(name,base,tip,width,mat):
    a,b=Vector(base),Vector(tip);d=b-a;side=d.cross(Vector((0,1,.2))).normalized()
    vs=[];fs=[]
    for j in range(25):
        t=j/24;c=a+d*t+Vector((0,-.13*math.sin(t*math.pi),0));w=width*math.sin(t*math.pi)**.8
        for i in range(9):
            u=(i-4)/4;v=c+side*w*u+Vector((0,-.10*(1-u*u)*math.sin(t*math.pi),0));vs.append(v)
    for j in range(24):
        for i in range(8):k=j*9+i;fs.append((k,k+1,k+10,k+9))
    ob=mesh(name,vs,fs,mat,0,True);so=ob.modifiers.new('Living membrane thickness','SOLIDIFY');so.thickness=.012
    return ob

def native(name,p,colors=None,loc=(0,0,0),scale=1):
    before=set(bpy.data.objects);c=WORLDS[name]
    body=material(name+' native dermis',c[1],.15,.68,texture=.22)
    glow=material(name+' living light',c[3],rough=.4,emission=.8)
    if name=='kilnmoon':
        body=material('Emberborn cooled obsidian',(.065,.028,.021),.25,.65,texture=.5)
        organic('Emberborn fused volcanic thorax',(0,0,1.3),(.62,.35,.8),body,.15,1)
        organic('Emberborn weathered cranium',(0,-.03,2.23),(.34,.29,.37),body,.1,2)
        for s in [-1,1]:
            capsule('Emberborn heavy thigh',(s*.3,0,.9),(s*.42,0,.5),.23,body)
            organic('Emberborn basalt foot',(s*.43,-.15,.2),(.24,.34,.22),body,.12,4)
            capsule('Emberborn curved shoulder',(s*.49,0,1.78),(s*.75,0,1.3),.22,body)
            capsule('Emberborn wrist',(s*.75,0,1.3),(s*.89,-.16,.97),.18,body)
            hands('Emberborn fingers '+str(s),(s*.89,-.16,.97),body,p)
            curve('Molten eyelid',[(s*.08,-.31,2.28),(s*.20,-.31,2.3)],.022,glow)
        for j in range(7):
            x=-.44+j*.14
            curve('Irregular cooling fissure',[(x,-.29,1.85),(x+.08,-.36,1.64),(x-.03,-.37,1.35),(x+.07,-.29,1.0)],.012,glow)
    elif name=='lowlight':
        algae=material('Glowmind translucent algae',(.035,.21,.24),rough=.32,emission=.35)
        for j in range(25):
            a=j*2.4;r=.78*math.sqrt((j+.5)/25);x,y=math.cos(a)*r,math.sin(a)*r*.65
            h=.9+(j%7)*.18
            curve('Glowmind branching communal stem',[(x,y,.05),(x+.13,y,h*.55),(x-.09,y,h)],.016,algae)
            organic('Glowmind translucent vesicle',(x-.09,y,h),(.10,.07,.21),algae,.08,j)
            for k in range(3):sphere('Algae intracellular light',(x-.09+.025*math.sin(k),y-.06,h-.09+k*.08),(.014,)*3,glow,16,8)
    elif name=='dawnline':
        membrane=material('Sunmoth luminous gold membrane',(.63,.37,.055),.3,.46,emission=.15,texture=.12)
        capsule('Sunmoth segmented abdomen',(0,0,1.1),(0,0,2.15),.13,body)
        for j in range(8):ring('Sunmoth abdominal segment',(0,0,1.15+j*.12),.13,.014,p['gold'])
        organic('Sunmoth sensory head',(0,-.01,2.27),(.17,.14,.18),membrane,.02)
        for s in [-1,1]:
            for upper in [True,False]:
                tip=(s*(1.45 if upper else 1.05),.12,2.65 if upper else .92)
                leaf('Sunmoth curved scale wing',(s*.10,.04,1.85),tip,.55 if upper else .39,membrane)
                for k in range(4):
                    t=(k+1)/5
                    curve('Sunmoth wing venation',[(s*.12,-.02,1.85),(s*(.4+t*.65),-.10,1.7+t*.65),(tip[0]*.92,-.02,tip[2]-.1)],.007,glow)
            curve('Sunmoth sensitive antenna',[(s*.08,0,2.37),(s*.18,0,2.65),(s*.39,.02,2.76)],.012,p['gold'])
    elif name=='dustmere':
        sand=material('Sand Singer granular vortex',(.55,.31,.085),rough=.87,texture=.65)
        pts=[]
        for j in range(360):
            t=j/359;a=t*math.tau*7;r=.68*(1-t)+.08
            pts.append((r*math.cos(a)+.15*math.sin(t*6),r*math.sin(a),.1+t*2.1))
        curve('Sand Singer continuous whirling grain veil',pts,.055,sand)
        organic('Sand Singer eroded mask',(0,-.04,2.14),(.24,.17,.32),sand,.11,8)
        for s in [-1,1]:
            curve('Sand spirit flowing arm',[(s*.12,0,1.8),(s*.55,.06,1.54),(s*.93,.02,1.92)],.055,sand)
            sphere('Sand Singer amber eye',(s*.08,-.21,2.17),(.025,.012,.035),glow)
        for j in range(90):
            a=j*2.4;z=(j%23)/23*2.3;r=.3+(j%11)/11*.65
            sphere('Individual suspended sand grains',(math.cos(a)*r,math.sin(a)*r,z),(.013,)*3,p['gold'],12,8)
    elif name=='kelana':
        whale=material('Deep Singer pebbled blue hide',(.025,.15,.19),rough=.49,texture=.19)
        organic('Deep Singer hydrodynamic body',(0,.3,.65),(1,2.45,.67),whale,.025,2)
        organic('Deep Singer broad brow',(0,-1.6,.7),(.86,.9,.62),whale,.02,4)
        for s in [-1,1]:
            leaf('Deep Singer curved pectoral fin',(s*.65,-.4,.55),(s*2.0,.7,.25),.60,whale)
            leaf('Deep Singer fluke',(s*.1,2.2,.55),(s*1.35,3.0,.45),.40,whale)
            sphere('Deep Singer intelligent eye',(s*.72,-2.0,.95),(.09,.055,.075),p['gold'])
            for j in range(4):curve('Deep Singer luminous flank song',[(s*.67,-1.9,.85-j*.08),(s*.94,-.5,.95-j*.07),(s*.75,1.1,.85-j*.06),(s*.26,2.45,.65)],.012,glow)
        curve('Deep Singer mouth',[(-.61,-2.23,.55),(0,-2.48,.45),(.61,-2.23,.55)],.017,p['black'])
    elif name=='orrery':
        for j in range(3):
            ob=ring('First Choir independent gyroscope',(0,0,1.55),.55+j*.24,.047,p['steel'],(.4+j*.5,.2+j*.6,.1));
            ring('Gyroscope engraved memory',(0,0,1.55),.57+j*.24,.012,glow,(.4+j*.5,.2+j*.6,.1))
        organic('First Choir smooth living core',(0,0,1.55),(.3,)*3,glow,.025,5)
        for j in range(6):
            a=j*math.tau/6
            capsule('Ancient orbiting articulated finger',(math.cos(a)*.65,math.sin(a)*.65,.6),(math.cos(a)*.9,math.sin(a)*.9,.35),.06,p['gold'])
        cylinder('First Choir engraved pedestal',(0,0,.12),.72,.23,p['steel'],vertices=96)
    elif name=='rustwake':
        # Asymmetrical salvaged crab body differs from the humanoid Tender.
        organic('Scrapborn riveted engine shell',(0,0,1.0),(.62,.42,.38),p['steel'],.06,2)
        ring('Scrapborn exposed flywheel',(0,-.44,1.0),.28,.055,p['gold'],(math.pi/2,0,0))
        for s in [-1,1]:
            for j in range(3):
                hip=(s*.5,(j-1)*.3,1.0);knee=(s*(.95+j*.08),(j-1)*.5,.62);foot=(s*(1.18+j*.08),(j-1)*.62,.08)
                capsule('Scrapborn jointed upper leg',hip,knee,.07,p['steel']);capsule('Scrapborn piston lower leg',knee,foot,.055,p['gold'])
                sphere('Scrapborn universal bearing',knee,(.105,)*3,p['steel'])
        capsule('Scrapborn telescopic eye stalk',(.2,-.12,1.2),(.34,-.15,1.85),.065,p['gold'])
        sphere('Scrapborn searchlight housing',(.34,-.16,1.86),(.22,.18,.18),p['steel'])
        sphere('Scrapborn single optic',(.34,-.33,1.86),(.14,.035,.12),glow)
        for j in range(12):
            a=j*math.tau/12;sphere('Scrapborn hull rivet',(math.cos(a)*.5,-.38,1+math.sin(a)*.25),(.025,)*3,p['gold'],16,10)
    elif name=='verdance':
        bark=material('Treefolk deeply weathered bark',(.13,.08,.035),rough=.9,texture=.65)
        organic('Treefolk gnarled living trunk',(0,0,1.38),(.35,.28,.95),bark,.16,4)
        for s in [-1,1]:
            curve('Treefolk root stride',[(s*.14,0,.7),(s*.38,-.05,.3),(s*.73,-.3,.08)],.12,bark)
            curve('Treefolk branching arm',[(s*.24,0,1.85),(s*.58,-.04,1.62),(s*.95,-.02,2.1)],.09,bark)
            for k in range(3):curve('Treefolk twig fingers',[(s*.92,0,2.05),(s*(1.04+k*.08),.02,2.22+k*.07)],.022,bark)
            sphere('Treefolk patient amber eye',(s*.10,-.28,1.95),(.048,.018,.038),p['gold'])
        for j in range(55):
            a=j*2.4;r=.85*math.sqrt((j+.5)/55);pos=(math.cos(a)*r,math.sin(a)*r*.6,2.45+.38*(1-r))
            curve('Treefolk crown branch',[(0,0,2.1),(pos[0]*.6,pos[1]*.6,pos[2]-.2),pos],.018,bark)
            leaf('Treefolk individual broadleaf',pos,(pos[0]+.24*math.cos(a),pos[1]-.05,pos[2]+.18),.12,body)
    elif name=='stormcrown':
        cloud=material('Cloud Rider pearlescent vapor',(.23,.18,.34),rough=.91,texture=.18)
        # A flowing asymmetric ribbon of cloud, no stack of detached spheres.
        pts=[(.28*math.sin(j*.7),.08*math.cos(j),.15+j*.14) for j in range(18)]
        cyclone=curve('Cloud Rider continuous cyclone body',pts,.25,cloud)
        for i,bp in enumerate(cyclone.data.splines[0].bezier_points):
            bp.radius=.05+.95*math.sin(math.pi*i/17)**.65
        for s in [-1,1]:
            for j in range(3):curve('Cloud Rider streaming vapor wing',[(s*.1,0,1.9),(s*.65,.1,2.2+j*.13),(s*1.35,.1,1.9+j*.18)],.07-j*.015,cloud)
            sphere('Cloud Rider electric eye',(s*.10,-.25,2.13),(.035,.018,.03),glow)
            curve('Cloud Rider lightning filament',[(s*.2,-.05,2),(s*.7,0,2.35),(s*.85,0,2.1),(s*1.3,0,2.4)],.012,glow)
    else:
        veil=material('Drift Ghost ancient violet veil',(.095,.07,.17),rough=.38,emission=.08,texture=.12)
        organic('Drift Ghost elongated mask',(0,0,2.1),(.23,.18,.39),veil,.04,8)
        for j in range(11):
            a=j*math.tau/11;x,y=math.cos(a),math.sin(a)
            ribbon=curve('Ghost flowing archive ribbon',[(x*.12,y*.1,2.12),(x*.30,y*.2,1.4),(x*.64,y*.38,.65),(x*.72+.15,y*.45,.13)],.025 if j%2 else .045,veil)
            ribbon.data.splines[0].bezier_points[-1].radius=.04
            if j%2==0:curve('Ghost illuminated memory seam',[(x*.12,y*.1-.015,2.0),(x*.30,y*.2-.015,1.4),(x*.64,y*.38-.015,.65)],.006,glow)
        for s in [-1,1]:sphere('Drift Ghost quiet eye',(s*.075,-.18,2.19),(.027,.014,.032),glow)
    group=bpy.data.objects.new(name+' native sculpture',None);bpy.context.collection.objects.link(group)
    for ob in set(bpy.data.objects)-before-{group}:ob.parent=group
    group.location=loc;group.scale=(scale,)*3
    return group

def portrait(name):
    clean();p=palette();native(name,p)
    production(640,640,True,10)
    light('Native warm softbox',(-4,-6,6),850,(1,.78,.56),5)
    light('Native blue rim',(3,2,4),650,(.23,.46,.8),4)
    camera((3,-9,4),(0,0,1.35),6.4 if name=='kelana' else 4.4)
    save_render(name+'-native','natives/'+name+'.png')

if __name__=='__main__':
    for name in args() or list(WORLDS):portrait(name)
