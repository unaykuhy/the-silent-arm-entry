"""Session 3: individual pressure-suit portraits. Authored geometry; no external assets."""
import sys, math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from revision import *
from revise_people import sculpt

# Shoulder width, height, stance, suit palette, collar form, individual equipment.
SUITS={
'kian':(.68,1.70,.03,INK,'flight'),
'kilnmoon':(.83,1.62,-.06,(.29,.080,.025),'furnace'),
'lowlight':(.54,1.77,.08,(.018,.15,.20),'cave'),
'dawnline':(.60,1.69,-.09,(.59,.59,.51),'optics'),
'dustmere':(.57,1.61,.12,(.39,.24,.055),'survey'),
'kelana':(.75,1.73,-.10,(.035,.25,.26),'pressure'),
'orrery':(.62,1.84,.00,(.38,.43,.38),'tender'),
'rustwake':(.80,1.66,.13,(.12,.18,.20),'salvage'),
'verdance':(.57,1.79,-.13,(.035,.20,.11),'bio'),
'stormcrown':(.65,1.82,.09,(.16,.075,.27),'storm'),
'lattice':(.59,1.76,-.04,(.22,.035,.15),'signal')}

def tailored(name,w,h,mat):
    vs=[];fs=[];n=64
    for z,ww,d in [(.03,.70,.23),(.18,.76,.25),(.5,.78,.27),(.95,.88,.28),(1.30,1,.30),(1.53,.92,.26),(h,.35,.21)]:
        for i in range(n):
            a=i*math.tau/n;vs.append((math.cos(a)*w*ww,.05+math.sin(a)*d,z))
    for j in range(6):
        for i in range(n):k=j*n+i;fs.append((k,j*n+(i+1)%n,j*n+(i+1)%n+n,k+n))
    fs.extend([tuple(range(n-1,-1,-1)),tuple(6*n+i for i in range(n))])
    ob=mesh(name+' anatomically tailored pressure garment',vs,fs,mat,0,True)
    m=ob.modifiers.new('Smooth stitched garment','SUBSURF');m.levels=2

def portrait(name):
    clean();p=palette();w,h,stance,color,kind=SUITS[name]
    fabric=material(name+' vacuum fabric',color,metallic=.15,rough=.60,texture=.055)
    trim=material(name+' equipment anodizing',mix(color,PALE,.37),metallic=.65,rough=.3)
    glow=material(name+' telemetry',(.13,.55,.8) if kind!='signal' else (.8,.08,.43),emission=1.8)
    if name!='orrery':
        skin,hair=sculpt(name,p)
        # Adult head proportions, subdued sculptural facial lines, no floating comb strands.
        for ob in list(bpy.data.objects):
            if 'combed hair strand' in ob.name or 'Broker combed silver strand' in ob.name:
                bpy.data.objects.remove(ob,do_unlink=True);continue
            if ob.type not in ['MESH','CURVE']:continue
            # Compress the entire continuous head about its chin, retaining individual anatomy.
            M=ob.matrix_world.copy()
            ob.location.z=1.86+(ob.location.z-1.86)*.81
            ob.scale.z*=.81
            if 'neck' in ob.name:continue
            ob.location.x*=.91;ob.scale.x*=.91
            if any(s in ob.name for s in ['upper lip','lower lip']):
                ob.data.bevel_depth*=.58
            if 'age line' in ob.name or 'nasolabial' in ob.name:ob.data.bevel_depth*=.55
            if 'recessed eye' in ob.name:ob.scale.z*=.83
        # Small independent tilt for each portrait, unlike a shared frontal mannequin.
        bpy.context.view_layer.update()
        head=bpy.data.objects.new(name+' independent head posture',None);bpy.context.collection.objects.link(head)
        for ob in list(bpy.data.objects):
            if ob!=head and ob.type in ['MESH','CURVE']:
                mw=ob.matrix_world.copy();ob.parent=head;ob.matrix_world=mw
        head.rotation_euler.z=stance*.8
    else:
        skin=p['white']
        cylinder('Tender flexible neck actuator',(0,.02,1.88),.13,.38,p['steel'],vertices=64)
        organic('Tender elliptical ceramic cranial shell',(0,.02,2.38),(.30,.23,.40),p['white'],.015,4)
        box('Tender vacuum rated dark faceplate',(0,-.22,2.42),(.48,.06,.27),p['glass'],.10)
        for s in [-1,1]:
            curve('Tender spectral eye',[(s*.06,-.26,2.44),(s*.14,-.27,2.46),(s*.21,-.25,2.44)],.009,glow)
            cylinder('Tender temple data coupler',(s*.30,.02,2.42),.09,.08,p['gold'],(0,math.pi/2,0),64)
        curve('Tender optical speech trace',[(-.10,-.22,2.22),(0,-.24,2.21),(.10,-.22,2.22)],.006,p['gold'])
    tailored(name,w,h,fabric)
    # Sealed neck, oxygen pack and articulated gloved hands provide a space context in every portrait.
    for z,r in [(h,.245),(h+.055,.25)]:ring(name+' neck pressure seal',(0,.02,z),r,.035,p['steel'])
    box(name+' oxygen backpack',(0,.30,1.16),(w*1.35,.33,1.20),p['steel'],.17)
    for s in [-1,1]:
        elbow=(s*(w+.18),-.01,1.00+stance*s)
        wrist=(s*(w+.12),-.18-.12*(s==1),.43+stance*s)
        capsule(name+' upper pressure sleeve',(s*w*.80,.03,1.48),elbow,.175 if w>.7 else .14,fabric)
        capsule(name+' articulated forearm',elbow,wrist,.13 if w>.7 else .11,fabric)
        sphere(name+' sculpted shoulder guard',(s*w*.82,-.045,1.46),(.24,.23,.16),trim,48,32)
        for j in range(4):
            zz=1.06+j*.038
            curve(name+' elbow flexure',[(s*(w+.07),-.15,zz),(s*(w+.18),-.18,zz-.035),(s*(w+.26),-.08,zz)],.008,p['black'])
        ring(name+' wrist seal',wrist,.115,.024,p['gold'])
        hands(name+' pressure glove '+str(s),wrist,p['ink'],p,name=='orrery')
        cylinder(name+' oxygen reserve',(s*w*.68,.33,1.2),.12,.89,trim,vertices=64)
    # Equipment is intentionally separate for all eleven occupations and silhouettes.
    if kind=='flight':
        for s in [-1,1]:
            curve('Kian gold harness',[(s*.37,-.22,1.55),(s*.32,-.30,.95),(s*.30,-.22,.15)],.026,p['gold'])
            capsule('Kian helmet side rail',(s*.39,.0,2.27),(s*.34,.0,2.73),.07,p['steel'])
            sphere('Kian helmet ear',(s*.39,.0,2.35),(.09,.14,.17),p['ink'],48,32)
        curve('Kian helmet crown',[(-.38,0,2.61),(-.26,.03,2.86),(0,.04,2.94),(.26,.03,2.86),(.38,0,2.61)],.065,p['ink'])
        box('Kian raised map visor',(0,-.26,2.79),(.62,.075,.16),p['glass'],.055)
        curve('Kian star map visor',[(-.25,-.307,2.77),(-.11,-.307,2.83),(.05,-.307,2.76),(.22,-.307,2.83)],.007,glow)
        for x,z in [(-.25,2.77),(-.11,2.83),(.05,2.76),(.22,2.83)]:sphere('Kian visor star',(x,-.31,z),(.017,)*3,glow,20,12)
        box('Kian navigation computer',(.18,-.31,1.12),(.31,.08,.26),p['steel'],.035)
    elif kind=='furnace':
        box('Smith layered thermal cuirass',(0,-.28,1.05),(1.05,.16,.87),p['steel'],.16)
        for j in range(7):box('Smith radiator lamella',(-.37+j*.12,-.38,1.06),(.055,.05,.52),p['gold'],.02)
        capsule('Smith reinforced left gauntlet',(-w-.16,-.04,.86),(-w-.12,-.18,.48),.18,p['steel'])
        box('Smith welding optic',(-.31,-.22,2.59),(.20,.13,.13),p['glass'],.04)
    elif kind=='cave':
        curve('Caver closed oxygen line',[(-.45,.12,1.55),(-.53,-.24,1.2),(-.25,-.35,.91),(.12,-.34,1.02)],.036,trim)
        for j in range(5):sphere('Caver photon sensor',(.27,-.29,.72+j*.10),(.025,.025,.035),glow,24,16)
        capsule('Caver probe folded mast',(-w,.2,1.3),(-w,.2,2.18),.035,p['steel'])
    elif kind=='optics':
        for s in [-1,1]:
            sphere('Watcher ceramic mantle',(s*.39,-.01,1.53),(.31,.29,.18),p['white'],64,32)
        ring('Watcher chest lens',(0,-.30,1.15),.17,.032,p['gold'],(math.pi/2,0,0))
        sphere('Watcher spectrometer glass',(0,-.32,1.15),(.14,.025,.14),p['glass'],48,32)
        for x in [-.25,.25]:capsule('Watcher orbital telemetry rod',(x,.35,1.5),(x,.35,2.35),.025,p['gold'])
    elif kind=='survey':
        for x in [-.3,0,.3]:box('Surveyor vacuum sample cartridge',(x,-.29,.95),(.21,.13,.44),trim,.06)
        curve('Surveyor breathing loop',[(.3,.24,1.5),(.50,-.04,1.4),(.35,-.34,1.2),(0,-.35,1.3)],.035,p['gold'])
        box('Surveyor isotope counter',(-.43,-.24,1.40),(.19,.10,.23),p['glass'],.04)
    elif kind=='pressure':
        ring('Kelana heavy diving collar',(0,.02,h+.01),.32,.065,p['gold'])
        for s in [-1,1]:
            curve('Kelana pressure hose',[(s*.50,.16,1.61),(s*.60,-.18,1.18),(s*.32,-.33,.8)],.043,trim)
            sphere('Kelana hydrophonic receiver',(s*.45,-.25,1.2),(.12,.07,.12),p['glass'],48,24)
        for j in range(4):curve('Navigator star-song insignia',[(-.21,-.30,1.40-j*.055),(.0,-.33,1.33-j*.055),(.21,-.30,1.40-j*.055)],.007,p['gold'])
    elif kind=='tender':
        for j in range(3):ring('Tender thoracic data orbit',(0,.04,.75+j*.23),w*.85,.025,p['gold'])
        for x in [-.24,0,.24]:capsule('Tender ceramic breast segment',(x,-.24,.85),(x,-.24,1.48),.09,p['white'])
    elif kind=='salvage':
        box('Salvager asymmetrical orange armor',(-.25,-.27,1.12),(.63,.20,.77),p['red'],.13)
        sphere('Salvager reinforced right shoulder',(.68,0,1.5),(.31,.29,.23),p['steel'],64,32)
        for j in range(5):sphere('Salvager visible pressure rivet',(-.5+j*.12,-.38,1.38),(.025,)*3,p['gold'],24,12)
        box('Salvager salvage laser holster',(.50,-.20,.66),(.20,.19,.48),p['steel'],.06)
        box('Salvager ocular filter',(-.18,-.30,2.42),(.16,.06,.08),p['glass'],.03)
    elif kind=='bio':
        box('Xenobiologist sterile chest panel',(0,-.27,1.15),(.64,.14,.53),p['white'],.12)
        for j in range(3):
            cylinder('Xenobiologist sealed culture ampoule',(-.19+j*.19,-.37,1.15),.055,.30,p['glass'],vertices=48)
            organic('Alien culture inside ampoule',(-.19+j*.19,-.42,1.15),(.024,.02,.10),glow,.18,j)
        curve('Xenobiologist filtration tube',[(.4,.25,1.6),(.51,-.07,1.2),(.31,-.35,.88)],.027,trim)
    elif kind=='storm':
        for s in [-1,1]:
            capsule('Storm pilot thruster casing',(s*.58,.30,.7),(s*.58,.30,1.7),.16,trim)
            curve('Storm pilot diagonal arrest harness',[(s*.5,-.22,1.55),(-s*.33,-.30,.60)],.034,p['gold'])
        ring('Storm pilot altitude instrument',(-.26,-.34,1.2),.10,.022,p['gold'],(math.pi/2,0,0))
        capsule('Storm radio antenna',(.6,.27,1.5),(.7,.27,2.45),.019,p['steel'])
    else:
        box('Broker asymmetric signal mantle',(-.34,-.04,1.50),(.67,.52,.25),p['steel'],.10,(0,.13,.10))
        for j in range(3):curve('Broker identity optical conduit',[(.23+j*.06,-.27,1.51),(.30+j*.06,-.33,1.05),(.10+j*.06,-.28,.43)],.011,glow)
        box('Broker holographic wrist console',(.65,-.25,.67),(.25,.12,.20),p['glass'],.04)
    production(768,960,True,14)
    light('Soft stellar key',(-4,-5,6),500,(1,.83,.67),5)
    light('Blue instrumentation fill',(3,-3,3),240,(.43,.64,1),4)
    light('Vacuum rim',(2,3,4),800,(.28,.52,1),3)
    camera((1.25,-10,3.05),(0,0,1.50),3.72)
    if name=='kian':face_camera_text('KIAN',(-.23,-.32,1.36),.069,p['gold'])
    save_render(name+'-portrait','portraits/'+name+'.png')

if __name__=='__main__':
    for name in args() or SUITS:portrait(name)
