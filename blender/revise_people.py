"""Individually sculpted adult representatives with complete arms and hands."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from revision import *
from worlds import WORLDS

# Age, contour widths (chin/jaw/cheek/temple/brow), eye spacing, nose projection,
# mouth width, skin, hair, hair design. Explicit sculptures, never recolored heads.
PEOPLE={
'kian':(29,[.22,.34,.40,.39,.37],.178,.17,.15,(.36,.205,.125),(.025,.019,.016),'crop'),
'kilnmoon':(56,[.29,.43,.48,.43,.42],.205,.215,.19,(.31,.15,.08),(.14,.11,.095),'bald'),
'lowlight':(37,[.17,.27,.35,.34,.36],.19,.12,.145,(.43,.40,.34),(.018,.025,.035),'hood'),
'dawnline':(68,[.19,.29,.37,.36,.38],.17,.18,.16,(.49,.31,.20),(.56,.53,.43),'bun'),
'dustmere':(63,[.22,.32,.37,.34,.32],.16,.24,.135,(.32,.17,.085),(.39,.34,.24),'wrap'),
'kelana':(42,[.23,.36,.44,.40,.38],.21,.135,.205,(.32,.15,.075),(.025,.018,.015),'braids'),
'rustwake':(46,[.27,.39,.40,.36,.35],.175,.19,.18,(.45,.235,.13),(.19,.075,.035),'shave'),
'verdance':(31,[.16,.28,.36,.35,.36],.185,.125,.17,(.23,.105,.055),(.035,.022,.018),'curls'),
'stormcrown':(34,[.23,.32,.35,.33,.34],.158,.175,.16,(.53,.35,.23),(.10,.045,.023),'sweep'),
'lattice':(51,[.17,.26,.34,.33,.35],.195,.155,.18,(.37,.21,.16),(.58,.53,.43),'bob')}

def sculpt(name,p):
    age,widths,eye,nose,mouth,skincol,haircol,style=PEOPLE[name]
    skin=material(name+' skin pores',skincol,rough=.58,texture=.028)
    skin.node_tree.nodes.get('Principled BSDF').inputs['Subsurface Weight'].default_value=.055
    hair=material(name+' individual hair',haircol,rough=.67,texture=.13)
    crease=material(name+' warm shadow',tuple(v*.48 for v in skincol),rough=.8)
    lips=material(name+' lips',mix(skincol,(.35,.10,.08),.32),rough=.6)
    # Continuous face surface; anatomy is displacement in the same mesh.
    levels=[(1.88,.05,.16),(1.94,widths[0],.23),(2.08,widths[1],.29),
            (2.30,widths[2],.32),(2.52,widths[3],.32),(2.72,widths[4],.30),
            (2.91,widths[4]*.94,.27),(3.06,widths[4]*.67,.20),(3.13,.035,.04)]
    def profile(z):
        for a,b in zip(levels,levels[1:]):
            if a[0]<=z<=b[0]:
                t=(z-a[0])/(b[0]-a[0]);k=levels.index(a)
                p0=levels[max(0,k-1)];p3=levels[min(len(levels)-1,k+2)]
                def cubic(q):
                    return .5*((2*a[q])+(-p0[q]+b[q])*t+(2*p0[q]-5*a[q]+4*b[q]-p3[q])*t*t+(-p0[q]+3*a[q]-3*b[q]+p3[q])*t*t*t)
                return max(.01,cubic(1)),max(.01,cubic(2))
        return .03,.03
    def front(x,z):
        w,d=profile(z);base=-d*math.sqrt(max(.01,1-(x/max(w,.05))**2))
        # Integrated bridge, tip, philtrum, chin and shallow cheekbones.
        bridge=nose*.68*math.exp(-(x/.065)**2-((z-2.49)/.22)**2)
        tip=nose*math.exp(-(x/.091)**2-((z-2.32)/.075)**2)
        cheek=.032*(math.exp(-((x-.25)/.13)**2)+math.exp(-((x+.25)/.13)**2))*math.exp(-((z-2.32)/.14)**2)
        sockets=.022*(math.exp(-((x-eye)/.11)**2)+math.exp(-((x+eye)/.11)**2))*math.exp(-((z-2.54)/.08)**2)
        return base-bridge-tip-cheek+sockets
    vs=[];fs=[];nz=105;na=128
    for j in range(nz):
        z=1.881+(3.129-1.881)*j/(nz-1);w,d=profile(z)
        for i in range(na):
            a=i*math.tau/na;x=math.cos(a)*w;y=math.sin(a)*d
            if y<0:y=front(x,z)
            vs.append((x,y,z))
    for j in range(nz-1):
        for i in range(na):
            k=j*na+i;q=j*na+(i+1)%na;fs.append((k,q,q+na,k+na))
    fs.extend([tuple(range(na-1,-1,-1)),tuple((nz-1)*na+i for i in range(na))])
    mesh(name+' unique continuous facial sculpture',vs,fs,skin,0,True)
    capsule(name+' neck',(0,.025,1.63),(0,.025,2.0),.19,skin)
    eye_shapes={'kian':(.087,.034),'kilnmoon':(.085,.029),'lowlight':(.096,.044),
                'dawnline':(.079,.030),'dustmere':(.078,.028),'kelana':(.105,.038),
                'rustwake':(.081,.033),'verdance':(.095,.046),'stormcrown':(.080,.041),'lattice':(.103,.031)}
    ew,eh=eye_shapes[name]
    for s in [-1,1]:
        sphere(name+' ear',(s*widths[2],.015,2.48),(.075,.08,.135),skin,40,24)
        curve(name+' ear helix',[(s*(widths[2]+.01),-.063,2.57),(s*(widths[2]+.049),-.07,2.50),(s*(widths[2]+.02),-.06,2.41)],.015,skin)
        x=s*eye;z=2.55+(.015 if name=='rustwake' and s<0 else 0)
        fy=front(x,z)
        sphere(name+' recessed eye',(x,fy+.005,z),(ew,.038,eh),p['white'],48,28)
        iris=material(name+' iris '+str(s),(.13,.22,.18) if name in ['kian','lowlight'] else (.24,.14,.055),rough=.3)
        sphere(name+' iris',(x,fy-.032,z),(.027,.008,.029),iris,32,20)
        sphere(name+' pupil',(x,fy-.04,z),(.012,.005,.019),p['black'],24,16)
        sphere(name+' eye glint',(x-.008,fy-.046,z+.012),(.006,.003,.007),p['white'],16,8)
        curve(name+' upper eyelid',[(x-ew,fy+.006,z),(x-ew*.44,fy-.025,z+eh*.83),(x+ew*.4,fy-.026,z+eh*.80),(x+ew,fy+.006,z)],.012,skin)
        curve(name+' lower eyelid',[(x-ew,fy+.006,z),(x,fy-.029,z-eh*.84),(x+ew,fy+.006,z)],.009,skin)
        browz=z+.095
        curve(name+' brow',[(x-.085,front(x-.085,browz)-.008,browz-.008),(x,front(x,browz)-.012,browz+.015),(x+.087,front(x+.087,browz)-.008,browz)],.016 if name not in ['kilnmoon','dustmere'] else .023,hair)
        sphere(name+' nostril',(s*.052,front(s*.052,2.29)-.005,2.29),(.023,.009,.011),crease,24,16)
        if age>45:
            for k in range(2):
                zz=2.46-k*.028
                curve(name+' under eye age line',[(x-.065,front(x-.065,zz)-.007,zz),(x,front(x,zz)-.007,zz-.012),(x+.07,front(x+.07,zz)-.005,zz)],.0035,crease)
            curve(name+' nasolabial fold',[(s*.10,front(s*.1,2.29)-.008,2.29),(s*.15,front(s*.15,2.21)-.007,2.21),(s*.17,front(s*.17,2.15)-.005,2.15)],.004,crease)
    mz=2.15 if name!='kilnmoon' else 2.125
    corner={'kian':-.008,'kilnmoon':-.018,'lowlight':.003,'dawnline':.009,'dustmere':-.013,'kelana':.018,'rustwake':.007,'verdance':.02,'stormcrown':-.004,'lattice':.014}[name]
    pts=[(-mouth,front(-mouth,mz)-.007,mz+corner),(-mouth*.4,front(-mouth*.4,mz)-.014,mz+.011),(0,front(0,mz)-.017,mz+.004),(mouth*.4,front(mouth*.4,mz)-.014,mz+.011),(mouth,front(mouth,mz)-.007,mz+corner)]
    curve(name+' upper lip',pts,.011,lips)
    curve(name+' lower lip',[(-mouth*.85,front(-mouth*.85,mz)-.01,mz-.009),(0,front(0,mz)-.022,mz-.025),(mouth*.85,front(mouth*.85,mz)-.01,mz-.009)],.014,lips)
    curve(name+' quiet mouth crease',[(x,y-.009,z-.009) for x,y,z in pts],.004,crease)
    if age>45:
        for j in range(3):
            zz=2.79+j*.04
            curve(name+' forehead age line',[(-.20,front(-.20,zz)-.003,zz),(0,front(0,zz)-.006,zz-.01),(.20,front(.20,zz)-.003,zz)],.003,crease)
    if name=='kian':
        scar=material('Kian healed cheek scar',(.68,.39,.25),rough=.68)
        curve('Kian visible diagonal healed cheek scar',[(.24,front(.24,2.43)-.016,2.43),(.28,front(.28,2.36)-.016,2.36),(.30,front(.30,2.27)-.016,2.27)],.012,scar)
    # Independent hair silhouettes and visible fine strands.
    if style in ['crop','sweep','bob','curls','braids','bun','shave']:
        if style=='curls':
            for j in range(48):
                a=j*2.4;r=.37*math.sqrt((j+.5)/48)
                organic('Botanist tight curl',(math.cos(a)*r,math.sin(a)*r*.72,3.04+.12*(1-r/.4)),(.085,.075,.085),hair,.12,j)
        elif style=='braids':
            for s in [-1,1]:
                for j in range(12):
                    z=3.01-j*.087
                    sphere('Navigator braided lock',(s*(.34+.02*math.sin(j*2)),.10,z),(.065,.07,.065),hair,24,16)
            sphere('Navigator swept crown',(0,.05,3.04),(.36,.25,.13),hair,64,32)
        elif style=='bob':
            sphere('Broker sleek asymmetrical bob',(0,.07,2.87),(.39,.29,.36),hair,64,40)
            # Face remains unobstructed: swept fringe above the brow.
            for j in range(12):
                x=-.32+j*.058
                curve('Broker combed silver strand',[(x,.03,3.13),(x-.02,-.20,3.04),(x+.05,-.29,2.84)],.006,p['white'])
        else:
            sphere(name+' tailored hair cap',(0,.045,3.04),(.36,.26,.13 if style!='bun' else .12),hair,64,32)
            if style=='bun':organic('Watcher silver chignon',(0,.28,3.03),(.19,.17,.19),hair,.035,6)
            for j in range(0 if name=='kian' else 25):
                x=-.31+j*.025
                curve(name+' combed hair strand',[(x,.12,3.1),(x-.035,-.05,3.15),(x+.04,-.21,3.06)],.0035,hair)
    if style=='hood':
        # A connected fabric shell with a complete forehead arch and side folds.
        vs=[];fs=[];nr=24;nn=64
        for j in range(nr):
            z=1.61+j*1.66/(nr-1);r=.52*math.sin(math.pi*(j/(nr-1))*.72)+.16
            for i in range(nn):
                a=-.12+math.pi*1.24*i/(nn-1)
                vs.append((math.cos(a)*r,.08+math.sin(a)*r*.74,z))
        for j in range(nr-1):
            for i in range(nn-1):k=j*nn+i;fs.append((k,k+1,k+nn+1,k+nn))
        hood=mesh('Lowlight continuous woven hood',vs,fs,p['ink'],0,True)
        solid=hood.modifiers.new('Hood cloth thickness','SOLIDIFY');solid.thickness=.035
        curve('Lowlight connected face opening',[(-.43,-.07,1.92),(-.48,-.06,2.62),(-.34,-.10,3.13),(0,-.12,3.22),(.34,-.10,3.13),(.48,-.06,2.62),(.43,-.07,1.92)],.045,p['ink'])
    if style=='wrap':
        cloth=material('Dustmere woven saffron',(.49,.29,.08),rough=.88,texture=.17)
        for j in range(6):
            ob=ring('Elder wrapped linen',(0,.045,2.94+j*.035),.35-j*.012,.045,cloth);ob.scale.y=.79
        curve('Elder shoulder scarf',[(.31,.05,3.0),(.46,.14,2.5),(.48,.17,1.7),(.55,.08,.95)],.11,cloth)
    if name=='kilnmoon':
        beard=material('Smith dense iron grey beard',(.12,.095,.075),rough=.88,texture=.2)
        for j in range(30):
            x=-.28+j*.019
            zz=2.055-.055*(1-abs(x)/.28)
            curve('Smith individually combed beard',[(x,front(x,2.12)-.009,2.12),(x,front(x,2.05)-.025,2.05),(x*.9,-.24,zz-.04)],.009,beard)
    return skin,hair

def attire(name,p,skin):
    accent=WORLDS[name][2] if name in WORLDS else INK
    main=p['ink'] if name=='kian' else material(name+' tailored cloth',mix(INK,accent,.4),rough=.78,texture=.1)
    trim=p['gold'];torso=sphere(name+' fitted jacket',(0,.08,1.03),(.59,.28,.72),main,64,48)
    # Less bulbous tailored waist and continuous shoulder slope.
    for v in torso.data.vertices:
        v.co.x*=.8+.2*(v.co.z+1)/2
    cylinder('Garment raised collar',(0,.015,1.73),.23,.16,main,vertices=64)
    for s in [-1,1]:
        shoulder=(s*.54,.04,1.51);elbow=(s*.77,-.02,1.04);wrist=(s*.72,-.16,.68)
        capsule(name+' shaped upper sleeve',shoulder,elbow,.18,main)
        capsule(name+' shaped forearm',elbow,wrist,.135,main)
        sphere(name+' elbow articulation',elbow,(.145,.13,.15),main,40,24)
        capsule(name+' cuff',(s*.727,-.15,.72),(s*.72,-.16,.66),.137,trim)
        hands(name+str(s),wrist,skin,p,name=='orrery')
        curve(name+' sewn shoulder piping',[(s*.2,-.20,1.65),(s*.48,-.21,1.56),(s*.62,-.13,1.4)],.012,trim)
        for j in range(3):
            curve(name+' sleeve fabric fold',[(s*.67,-.15,1.16+j*.07),(s*.78,-.17,1.12+j*.07),(s*.83,-.08,1.13+j*.07)],.007,main)
    curve('Jacket closure',[(0,-.199,.38),(0,-.218,1.1),(0,-.23,1.65)],.011,trim)
    if name=='kilnmoon':
        leather=material('Smith worn leather',(.19,.065,.024),rough=.85,texture=.25)
        box('Smith curved apron',(0,-.235,.97),(.72,.065,.84),leather,.12)
        for s in [-1,1]:curve('Apron shoulder strap',[(s*.23,-.23,1.63),(s*.27,-.26,1.25)],.035,leather)
        box('Smith hammer at belt',(.45,-.27,.65),(.27,.13,.15),p['steel'],.04)
    elif name=='dawnline':
        for s in [-1,1]:capsule('Watcher ivory mantle',(s*.2,.0,1.65),(s*.61,.0,1.48),.16,p['white'])
        # Fitted forehead circlet follows the skull instead of floating.
        curve('Fitted astronomer circlet',[(-.35,-.07,2.85),(-.26,-.23,2.85),(0,-.30,2.86),(.26,-.23,2.85),(.35,-.07,2.85)],.022,p['gold'])
        sphere('Observatory circlet jewel',(0,-.32,2.86),(.04,.025,.055),p['cyan'])
    elif name=='kelana':
        coral=material('Navigator coral beads',(.64,.22,.11),rough=.65)
        for j in range(15):
            t=j/14; sphere('Kelana shell necklace',(-.31+.62*t,-.25,1.65-.23*math.sin(t*math.pi)),(.028,.022,.035),coral,20,12)
        for s in [-1,1]:
            for j in range(3):curve('Navigator cheek song tattoo',[(s*.27,-.29,2.37-j*.035),(s*.32,-.24,2.35-j*.035)],.006,p['ink'])
    elif name=='rustwake':
        capsule('Salvager shoulder reinforcement',(-.54,-.01,1.55),(-.68,-.03,1.3),.19,p['steel'])
        curve('Salvager stitched repair seam',[(.19,-.23,1.38),(.38,-.22,1.17),(.40,-.23,.94)],.009,p['gold'])
    elif name=='verdance':
        for j in range(3):
            cylinder('Botanist specimen capsule',(.21+j*.1,-.255,1.08),.035,.20,p['glass'],vertices=32)
            organic('Seed inside capsule',(.21+j*.1,-.291,1.08),(.02,.013,.045),p['gold'],.1,j)
    elif name=='stormcrown':
        for j in range(3):
            ob=ring('Sky sailor scarf wrap',(0,.02,1.72+j*.05),.26,.045,main);ob.scale.y=.8
        sphere('Sky sailor brass barometer',(-.30,-.25,1.17),(.105,.035,.105),p['gold'])
    elif name=='lattice':
        box('Broker cybernetic ocular',(.19,-.327,2.55),(.16,.04,.07),p['glass'],.025)
        curve('Broker magenta signal',[(.13,-.352,2.55),(.2,-.355,2.57),(.25,-.35,2.55)],.008,material('Broker magenta',(.8,.035,.26),emission=1.2))
    if name=='kian':
        from people import helmet
        # Original detailed helmet translated to the new adult proportions.
        before=set(bpy.data.objects);helmet(p)
        for ob in set(bpy.data.objects)-before:ob.location.z+=.48
        curve('Kian brass flight stripe',[(-.40,-.21,.45),(-.43,-.23,1.14),(-.36,-.23,1.55)],.018,p['gold'])

def portrait(name):
    clean();p=palette()
    if name=='orrery':
        skin=p['white'];attire(name,p,skin)
        cylinder('Tender neck actuator',(0,0,1.9),.14,.48,p['steel'],vertices=64)
        box('Tender sculpted porcelain head',(0,0,2.52),(.65,.50,.80),p['white'],.19)
        box('Tender curved facial screen',(0,-.26,2.56),(.54,.045,.35),p['glass'],.10)
        for s in [-1,1]:curve('Tender expressive eye',[(s*.08,-.291,2.57),(s*.15,-.30,2.61),(s*.22,-.291,2.57)],.017,p['cyan'])
        curve('Tender mouth',[(-.1,-.27,2.30),(0,-.28,2.28),(.1,-.27,2.30)],.01,p['gold'])
        for s in [-1,1]:cylinder('Tender temple actuator',(s*.35,0,2.54),.13,.08,p['gold'],(0,math.pi/2,0),64)
    else:
        skin,hair=sculpt(name,p);attire(name,p,skin)
    production(768,960,True,10)
    light('Portrait broad warm softbox',(-3,-5,6),600,(1,.82,.67),4)
    light('Portrait cool fill',(3,-4,3),240,(.53,.71,1),4)
    light('Portrait lantern rim',(2,2,4),650,(.32,.53,1),3)
    camera((.7,-10,3.3),(0,0,1.77),3.85)
    if name=='kian':face_camera_text('KIAN',(-.27,-.29,1.25),.075,p['gold'])
    save_render(name+'-portrait','portraits/'+name+'.png')

def cockpit():
    from people import cockpit_silhouette
    cockpit_silhouette()
    p=palette()
    for s in [-1,1]:
        capsule('Seated pilot wrist',(s*.35,-.51,.94),(s*.46,-.55,1.0),.07,p['ink'])
        sphere('Pilot gloved hand on controls',(s*.46,-.55,1.015),(.09,.095,.055),p['ink'],40,24)
        for j in range(4):capsule('Pilot glove finger',(s*.46+(j-1.5)*.026,-.58,1.02),(s*.46+(j-1.5)*.026,-.67,1.0),.014,p['ink'])
    production(512,640,True,12)
    save_render('kian-cockpit','portraits/kian-cockpit.png')

if __name__=='__main__':
    for name in args() or ['kian']+list(WORLDS):
        if name=='cockpit':cockpit()
        else:portrait(name)
