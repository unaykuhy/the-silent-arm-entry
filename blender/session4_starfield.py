"""Dense original stellar field with a visible spiral galaxy, authored as emissive geometry."""
import sys,math,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from revision import *
from revise_space import emissive
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender/starfield.blend'))
rng=random.Random(34544190)
# This distant galaxy lies behind the navigational ships, not over the instruments.
vs=[];fs=[]
for arm in range(3):
    for j in range(2400):
        t=rng.random();r=.05+4.4*t;a=arm*math.tau/3+t*5.4;scatter=rng.gauss(0,.035+.17*t)
        x=4.9+math.cos(a)*(r+scatter);y=2.0+math.sin(a)*(r+scatter)*.49
        rr=rng.uniform(.008,.026)*(1.1-.45*t);k=len(vs)
        vs.extend([(x-rr,y,1.4),(x,y-rr,1.4),(x+rr,y,1.4),(x,y+rr,1.4)]);fs.append((k,k+1,k+2,k+3))
mesh('Three connected logarithmic galaxy arms',vs,fs,emissive('Distant spiral starlight',(.24,.42,.63),2.0),0)
for j in range(14):
    r=.04+j*.035
    sphere('Spiral nuclear population',(4.9,2,1.5-j*.001),(r,r*.49,.002),emissive('Nuclear amber '+str(j),(.55,.37,.18),max(.2,1.3-j*.07)),48,16)
vs=[];fs=[]
for j in range(2100):
    x=rng.uniform(-16,16);y=rng.uniform(-10,10);r=rng.choices([.009,.015,.023,.035,.055],[40,35,17,6,2])[0];k=len(vs)
    for i in range(12):
        a=i*math.tau/12;vs.append((x+math.cos(a)*r,y+math.sin(a)*r,1.8))
    fs.append(tuple(k+i for i in range(12)))
mesh('Dense varied stellar magnitudes',vs,fs,emissive('Bright natural stellar points',(.74,.85,1),2),0)
production(1280,800,False,8);camera((0,0,25),(0,0,0),32)
save_render('starfield','space/cartographers-night.png')
