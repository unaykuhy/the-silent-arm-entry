"""Complete head-to-boot Kian, retaining the authored face, scar, visor and pressure suit."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from revision import *
import session3_people


def full_body(cockpit=False):
    # Build the same face and garment from source without rendering the superseded bust.
    session3_people.save_render=lambda *a:None
    session3_people.portrait('kian')
    p=palette()
    fabric=bpy.data.materials.get('kian vacuum fabric')
    sphere('Kian fitted pressure-suit pelvis',(0,.05,-.05),(.47,.25,.31),fabric,64,40)
    belt=ring('Kian life-support utility belt',(0,.04,.10),.48,.055,p['steel']);belt.scale.y=.56
    box('Kian belt pressure latch',(0,-.245,.10),(.17,.07,.14),p['gold'],.035)
    for side in [-1,1]:
        x=side*.30
        hip=(x,.03,-.15)
        knee=(x,-.78 if cockpit else -.025,-.96)
        ankle=(x,-.84 if cockpit else .04,-1.91)
        capsule('Kian reinforced thigh',hip,knee,.235,fabric,.90)
        capsule('Kian articulated shin',knee,ankle,.19,fabric,.94)
        sphere('Kian ceramic kneecap',(x,knee[1]-.16,knee[2]),(.20,.09,.19),p['steel'],48,32)
        for j in range(4):
            z=knee[2]-.18+j*.047
            curve('Kian flexible knee bellows',[(x-.16,knee[1]-.10,z),(x,knee[1]-.18,z-.025),(x+.16,knee[1]-.10,z)],.009,p['black'])
        curve('Kian gold leg seam',[(x+side*.19,.01,-.22),(x+side*.20,knee[1],-.85),(x+side*.16,ankle[1],-1.87)],.018,p['gold'])
        ring('Kian sealed ankle coupling',(x,ankle[1],-1.89),.18,.034,p['gold'])
        box('Kian vacuum boot',(x,ankle[1]-.13,-2.10),(.40,.62,.41),p['ink'],.13)
        box('Kian magnetic boot sole',(x,ankle[1]-.15,-2.31),(.42,.65,.09),p['steel'],.035)
        for j in range(5):
            box('Kian boot traction rib',(x,ankle[1]-.39+j*.12,-2.36),(.35,.045,.018),p['gold'],.008)
        sphere('Kian boot toe guard',(x,ankle[1]-.39,-2.08),(.20,.18,.16),p['steel'],48,24)
        box('Kian thigh oxygen fitting',(x+side*.10,knee[1]*.25-.22,-.42),(.18,.08,.26),p['steel'],.045)
    if cockpit:
        box('Kian spacecraft crash couch',(0,.47,.28),(1.12,.25,2.35),p['ink'],.19)
        for side in [-1,1]:
            capsule('Kian couch restraint rail',(side*.59,.38,-.63),(side*.59,.38,1.43),.055,p['gold'])
        # The full seated figure remains visible down to both magnetic boot soles.
        camera((1.4,-10,2.05),(0,-.22,.27),6.15)
    else:
        camera((.95,-11,2.25),(0,0,.27),6.15)
    for ob in list(bpy.data.objects):
        if ob.type=='LIGHT':bpy.data.objects.remove(ob,do_unlink=True)
    production(768,1120,True,16)
    bg=bpy.context.scene.world.node_tree.nodes['Background'];bg.inputs[1].default_value=.035
    light('Kian hard blue stellar key',(-4,-5,7),1100,(.62,.78,1),.45,(0,0,.6))
    light('Kian warm cockpit instrument bounce',(2,-3,.5),65,(1,.56,.18),1,(0,0,.6))
    light('Kian narrow stellar rim',(3,2,4),950,(.28,.52,1),.55,(0,0,.6))
    name='kian-cockpit' if cockpit else 'kian-portrait'
    save_render(name,'portraits/'+('kian-cockpit' if cockpit else 'kian')+'.png')

if __name__=='__main__':
    full_body(False)
    full_body(True)
