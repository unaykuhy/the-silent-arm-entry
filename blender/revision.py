"""Session two: shared smooth sculpture and reproducible render settings."""
from atelier import *
from mathutils import noise

def mix(a,b,t):
    t=max(0,min(1,t))
    return tuple(x*(1-t)+y*t for x,y in zip(a,b))

def organic(name,loc,scale,mat,amount=.08,seed=0):
    ob=sphere(name,loc,scale,mat,64,40)
    for v in ob.data.vertices:
        q=v.co*3.1+Vector((seed*.73,seed*.19,seed*.37))
        v.co*=1+amount*noise.noise_vector(q).x
    return ob

def capsule(name,a,b,width,mat,flatten=1):
    a,b=Vector(a),Vector(b)
    ob=sphere(name,(a+b)/2,(width,width*flatten,(b-a).length/2+width*.5),mat,48,32)
    ob.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    return ob

def curve(name,points,r,mat):
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D'
    data.resolution_u=16;data.bevel_depth=r;data.bevel_resolution=5
    data.use_fill_caps=True
    sp=data.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
    for p,co in zip(sp.bezier_points,points):
        p.co=co;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
    ob=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(ob)
    data.materials.append(mat)
    return ob

def production(w,h,transparent=True,samples=12):
    setup(w,h,transparent,samples)
    sc=bpy.context.scene
    sc.cycles.max_bounces=3;sc.cycles.glossy_bounces=2
    sc.render.image_settings.compression=65
    sc.use_nodes=False
    sc.render.film_transparent=transparent
    bpy.context.preferences.filepaths.save_version=0

def face_camera_text(body,loc,size,mat):
    ob=text3d(body,loc,size,mat)
    ob.rotation_euler=bpy.context.scene.camera.rotation_euler
    return ob

def hands(name,wrist,mat,p,robot=False):
    x,y,z=wrist
    palm=sphere(name+' palm',(x,y-.015,z-.07),(.105,.065,.13),mat,40,24)
    for j in range(4):
        xx=x+(j-1.5)*.045
        end=(xx,y-.035,z-.25+abs(j-1.5)*.018)
        capsule(name+' articulated finger',(xx,y-.02,z-.11),end,.022,mat)
        sphere(name+' knuckle',(xx,y-.063,z-.12),(.024,.013,.025),p['gold'] if robot else mat,20,12)
    capsule(name+' thumb',(x-.085,y-.015,z-.025),(x-.145,y-.06,z-.12),.03,mat)

def save_render(scene_name,path):
    save(scene_name+'.blend');render(path)
