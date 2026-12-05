"""Clean star points and a connected luminous spiral atlas with readable typography."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from revision import *
import space

def stars(p,count=850,width=32,height=20):
    rng=random.Random(40319);vs=[];fs=[]
    for j in range(count):
        x=rng.uniform(-width/2,width/2);y=rng.uniform(-height/2,height/2);r=rng.choice([.009,.012,.017,.022])
        k=len(vs)
        for i in range(8):a=i*math.tau/8;vs.append((x+math.cos(a)*r,y+math.sin(a)*r,1))
        fs.append(tuple(k+i for i in range(8)))
    mesh('Round natural stars without cyan diffraction',vs,fs,material('Soft stellar light',(.61,.68,.8),emission=1.4),0)

def atlas():
    clean();p=palette()
    backing=material('Atlas midnight',(.003,.008,.019),emission=1)
    box('Atlas backing',(0,0,-.2),(31,20,.1),backing,0)
    grid=material('Subtle engraved coordinates',(.018,.035,.049),emission=1)
    for x in range(-14,15,2):line('Atlas longitude',[(x,-8,0),(x,8,0)],.004,grid)
    for y in range(-8,9,2):line('Atlas latitude',[(-14,y,0),(14,y,0)],.004,grid)
    # Continuous logarithmic stellar arms emerge directly from a dense bright core.
    dust=material('Spiral lantern dust',(.09,.17,.23),emission=1)
    rng=random.Random(517);vs=[];fs=[]
    for arm in range(3):
        for j in range(2100):
            t=rng.random();r=.08+10*t;a=arm*math.tau/3+4.3*t
            scatter=(.08+.35*t)*rng.gauss(0,1)
            x=math.cos(a)*(r+scatter);y=math.sin(a)*(r+scatter)*.64
            rr=rng.uniform(.008,.025);k=len(vs)
            vs.extend([(x-rr,y,.1),(x,y-rr,.1),(x+rr,y,.1),(x,y+rr,.1)]);fs.append((k,k+1,k+2,k+3))
    mesh('Connected spiral stellar population',vs,fs,dust,0)
    for j in range(12):
        r=.035+j*.024
        mat=material('Galactic core falloff '+str(j),(.28,.19,.08),emission=max(.1,2.0-j*.045))
        ob=sphere('Bright galactic bulge',(0,0,.19+(40-j)*.002),(r,r*.64,.001),mat,48,20)
    stars(p,350,28,17)
    gold=material('High contrast atlas gold',(.95,.69,.27),emission=1)
    white=material('High contrast atlas parchment',(.88,.87,.76),emission=1)
    positions=[(-9,-4),(-9,1),(-6,4.5),(-2.5,2.0),(1.8,4.8),(7,2.7),(9,-1.6),(5,-4.8),(-.5,-4.5),(-4.1,-1.2)]
    for j,((name,old,color),(x,y)) in enumerate(zip(space.COLONIES,positions)):
        glow=material(name+' beacon',color,emission=1.5)
        sphere(name+' beacon',(x,y,1.3),(.10,.10,.025),glow)
        ring(name+' chart circle',(x,y,1.31),.20,.017,gold)
        width=max(2.7,len(name)*.205)
        box(name+' ink label backing',(x,y-.65,1.30),(width,.59,.035),backing,.05)
        text3d(name,(x,y-.72,1.4),.35,white)
        nxt=positions[(j+1)%10]
        a=Vector((x,y,.8));b=Vector((*nxt,.8))
        for k in range(0,24,2):line('Ring of Need route',[a.lerp(b,k/24),a.lerp(b,(k+1)/24)],.009,gold)
    text3d('LANTERN ARM',(-12.6,7.0,1.5),.58,gold,align='LEFT')
    text3d('WAYFINDER ATLAS / FORTY YEARS AFTER SILENCE',(-12.5,6.25,1.5),.20,white,align='LEFT')
    text3d('10 COLONIES / ONE UNFINISHED CHART',(12.5,-7.45,1.5),.26,gold,align='RIGHT')
    production(1280,800,False,6);camera((0,0,30),(0,0,0),29)
    bpy.context.scene.view_settings.view_transform='Standard'
    save_render('lantern-arm-atlas','space/lantern-arm-atlas.png')

if __name__=='__main__':
    for name in args() or ['starfield','atlas']:
        if name=='starfield':space.stars=stars;space.starfield()
        else:atlas()
