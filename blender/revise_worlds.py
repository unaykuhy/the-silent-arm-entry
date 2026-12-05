"""Session two planetary sculpture. Every world has its own geography algorithm."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from revision import *
from worlds import WORLDS

RADII={'kilnmoon':1.23,'lowlight':1.58,'dawnline':1.83,'dustmere':1.05,'kelana':2.17,
       'orrery':1.7,'rustwake':1.4,'verdance':1.95,'stormcrown':2.55,'lattice':.83}

def n3(v,s,seed=0):
    return noise.noise_vector(v*s+Vector((seed*3.7,seed*.39,seed*1.8))).x

def mix(a,b,t):
    t=max(0,min(1,t));return tuple(x*(1-t)+y*t for x,y in zip(a,b))

def geography(name,v):
    x,y,z=v;lat=math.asin(max(-1,min(1,z)));lon=math.atan2(y,x)
    broad=n3(v,2.4,3);fine=n3(v,17,9)
    if name=='kilnmoon':
        ridge=abs(n3(v,3.8,1)+.27*n3(v,10,2))
        lava=max(0,1-ridge/.075)
        c=mix((.025,.018,.026),(.19,.07,.025),fine*.5+.5)
        return mix(c,(1,.19,.015),lava),lava*1.8,.85
    if name=='lowlight':
        ice=n3(v,4.1,20)+.28*math.sin(lon*9+z*13)
        channel=max(0,1-abs(ice)/.055)
        c=mix((.018,.038,.085),(.16,.37,.47),ice*.7+.5)
        return mix(c,(.035,.65,.8),channel*.7),channel*.3,.43
    if name=='dawnline':
        desert=n3(v,2.8,7);rifts=abs(math.sin(lon*2+lat*4+n3(v,5,2)*2))
        c=mix((.19,.075,.025),(.7,.47,.19),desert*.8+.5)
        c=mix(c,(.09,.18,.26),max(0,(.19-rifts)*5))
        cap=max(0,(abs(z)+fine*.07-.82)*6)
        return mix(c,(.88,.85,.72),cap),0,.7
    if name=='dustmere':
        dunes=.5+.5*math.sin(lat*88+lon*8+n3(v,6,14)*6)
        c=mix((.28,.12,.035),(.77,.49,.18),dunes*.43+.3)
        # Large impact basin and terraced circular escarpments.
        d=(v-Vector((.35,-.85,.39)).normalized()).length
        rim=math.exp(-((d-.48)/.035)**2)
        c=mix(c,(.89,.67,.32),rim*.75)
        c=mix(c,(.16,.075,.025),max(0,(.43-d)*2.5))
        return c,0,.9
    if name=='kelana':
        depth=n3(v,3.3,32)+.25*n3(v,9,1)
        land=max(0,min(1,(depth-.18)*8))
        c=mix((.008,.045,.16),(.018,.28,.39),depth*.8+.5)
        c=mix(c,(.045,.31,.16),land)
        reef=max(0,1-abs(depth-.18)/.035)
        c=mix(c,(.15,.64,.57),reef*.8)
        return c,0,.2+land*.6
    if name=='orrery':
        # Weathered mineral terraces: curved, discontinuous ancient cities.
        stone=n3(v,5.2,6);plate=.5+.5*math.sin(lat*26+n3(v,4,17)*3)
        c=mix((.055,.09,.105),(.43,.46,.39),stone*.5+.5)
        c=mix(c,(.17,.22,.17),plate*.4)
        city=max(0,1-abs(n3(v,12,43))/.025)*max(0,stone)*1.5
        return mix(c,(.64,.83,.27),city),city*.55,.48
    if name=='rustwake':
        strata=.5+.5*math.sin(lat*21+lon*2+n3(v,4,6)*3)
        canyon=abs(n3(v,2.8,25)+n3(v,9,6)*.16)
        c=mix((.15,.045,.019),(.59,.25,.085),strata)
        c=mix(c,(.035,.10,.095),max(0,(.11-canyon)*7))
        return c,0,.88
    if name=='verdance':
        height=n3(v,2.4,14)+n3(v,6,17)*.4
        land=max(0,min(1,(height+.04)*9))
        c=mix((.012,.075,.13),(.055,.23,.075),land)
        c=mix(c,(.28,.42,.095),max(0,(height-.19)*2))
        snow=max(0,(abs(z)+height*.25-.84)*7)
        return mix(c,(.78,.86,.82),snow),0,.23+land*.58
    if name=='stormcrown':
        bands=.5+.5*math.sin(lat*25+n3(v,7,19)*2.5)
        c=mix((.075,.035,.18),(.49,.34,.59),bands)
        storm=(v-Vector((.25,-.94,.22)).normalized()).length
        swirl=.5+.5*math.sin(storm*44+math.atan2(z-.22,x-.25)*2)
        c=mix(c,mix((.28,.075,.19),(.83,.52,.29),swirl),max(0,1-storm/.5))
        return c,0,.54
    # Small moon beneath the independent Lattice station and debris arc.
    craters=n3(v,14,41);basalt=n3(v,3.1,29)
    c=mix((.08,.075,.13),(.39,.34,.42),basalt*.5+.5)
    c=mix(c,(.16,.13,.21),max(0,craters)*.75)
    return c,0,.92

def globe(name,r):
    mat=material(name+' unique surveyed geography',(.3,.3,.3),rough=.7)
    nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
    attr=nt.nodes.new('ShaderNodeVertexColor');attr.layer_name='Geography'
    nt.links.new(attr.outputs['Color'],bs.inputs['Base Color'])
    nt.links.new(attr.outputs['Color'],bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=.035
    tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=75
    tex.inputs['Detail'].default_value=5
    bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22
    bump.inputs['Distance'].default_value=.035 if name!='stormcrown' else .006
    nt.links.new(tex.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
    ob=sphere(name+' continuous spherical terrain',(0,0,0),(r,)*3,mat,192,128)
    ca=ob.data.color_attributes.new(name='Geography',type='FLOAT_COLOR',domain='POINT')
    for v in ob.data.vertices:
        c,em,rough=geography(name,v.co.normalized());ca.data[v.index].color=(*c,1)
    return ob

def annulus(name,r1,r2,tilt,mat,phase=0):
    vs=[];fs=[];count=256
    for i in range(count):
        a=i*math.tau/count
        for r in [r1,r2]:vs.append((r*math.cos(a),r*math.sin(a),0))
    for i in range(count):
        j=(i+1)%count;fs.append((i*2,j*2,j*2+1,i*2+1))
    ob=mesh(name,vs,fs,mat,0,True);ob.rotation_euler=tilt
    return ob

def planet(name):
    clean();p=palette();r=RADII[name];globe(name,r)
    if name in ['lowlight','dawnline','kelana','verdance','stormcrown']:
        # Fresnel atmosphere conforms to globe, never flat cloud stickers.
        from worlds import atmosphere
        atmosphere(WORLDS[name][3]);bpy.data.objects['Atmospheric limb'].scale=(r*1.025,)*3
    configs={
      'orrery':(2.05,2.55,(.65,.15,.2),12,(.43,.53,.3)),
      'rustwake':(1.9,2.9,(-.2,.65,-.4),5,(.39,.21,.095)),
      'stormcrown':(2.95,3.8,(.25,-.15,.1),30,(.57,.43,.31)),
      'lattice':(1.25,2.15,(1.05,.3,.6),3,(.23,.28,.4))}
    if name in configs:
        inner,outer,tilt,count,color=configs[name]
        rng=random.Random(name)
        for j in range(count):
            a=inner+(outer-inner)*j/count
            width=(outer-inner)/count*(.7 if name!='lattice' else .17)
            mat=material(name+' ring dust '+str(j),mix(color,(.68,.62,.48),rng.random()*.5),.18,.72)
            annulus(name+' independent ring band '+str(j),a,a+width,tilt,mat)
    moons={'kilnmoon':1,'dawnline':1,'kelana':2,'orrery':2,'rustwake':1,'verdance':1,'stormcrown':3,'lattice':1}
    for j in range(moons.get(name,0)):
        pos=[(-2.5,.1,1.8),(2.7,.4,-1.55),(-2.5,1,-1.6)][j]
        moonmat=material(name+' moon regolith',(.27+j*.12,.25+j*.07,.23+j*.1),rough=.9,texture=.4)
        organic('Natural satellite '+str(j+1),pos,(.11+.07*j,)*3,moonmat,.025,j+3)
    production(800,800,True,10)
    light('Broad solar day',(-4,-7,7),1450,(1,.83,.65),4)
    light('Readable night limb',(5,1,2),260,(.19,.39,.7),5)
    camera((5,-10,5),(0,0,0),8.4)
    save_render(name+'-planet','worlds/'+name+'-planet.png')

if __name__=='__main__':
    for name in args() or list(WORLDS):planet(name)
