"""Rounded solids and shader constructors for Yellow Lines. No file imports."""
from pathlib import Path
from math import pi,sin,cos,sqrt
from mathutils import Vector as V, Matrix
import bpy
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0))
def scene(w=840,h=520):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine="CYCLES";s.cycles.samples=8;s.cycles.use_denoising=True
    s.render.resolution_percentage=100
    s.unit_settings.system='METRIC'
    s.render.resolution_x=w;s.render.resolution_y=h
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='16'
    s.view_settings.view_transform='AgX'
    s.world=bpy.data.worlds.new('Evening')
    s.world.color=(.25,.31,.42)
    s.render.fps=24
    return s
def coat(name,rgb,rough=.55,metal=0):
    raw=tuple(int(rgb[k:k+2],16)/255 for k in [0,2,4])
    color=tuple(((c+.055)/1.055)**2.4 if c>.04045 else c/12.92 for c in raw)
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    shader=m.node_tree.nodes['Principled BSDF']
    for key,t in [('Base Color',(*color,1)),('Metallic',metal),('Roughness',rough)]:shader.inputs[key].default_value=t
    return m
active=None
def layer(name):
    global active
    active=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(active)
    return active
def obj(name,data=None,loc=(0,0,0),rot=None):
    o=bpy.data.objects.new(name,data)
    (active or bpy.context.scene.collection).objects.link(o)
    o.location=loc
    if rot is not None:
        o.rotation_mode='QUATERNION'
        o.rotation_quaternion=rot
    return o
def look(p,target):
    return (V(target)-V(p)).to_track_quat('-Z','Y')
def orient(axis):return V(axis).to_track_quat('Z','Y')
def basis(fwd):
    f=V(fwd);f.z=0;f.normalize()
    return Matrix((f,Z.cross(f),Z)).transposed().to_quaternion()
def light(key,where,to,energy,span,rgb=(1,1,1)):
    data=bpy.data.lights.new(key,'AREA')
    data.energy=energy;data.color=rgb;data.shape='DISK';data.size=span
    return obj(key,data,where,look(where,to))
def camera(where,to,lens=54):
    c=bpy.data.cameras.new('Camera');c.lens=lens;c.clip_start=.025
    item=obj('Camera',c,where,look(where,to));bpy.context.scene.camera=item
    return item
def mesh(name,pts,faces,m,loc,rot=None,smooth=True):
    data=bpy.data.meshes.new(name);data.from_pydata(pts,[],faces);data.materials.append(m);data.update()
    if smooth:
        for face in data.polygons:face.use_smooth=True
    return obj(name,data,loc,rot)
def hull(label,loc,dimensions,m,fillet=.02,rot=None):
    a,b,c=(s*.5 for s in dimensions)
    pts=[(a*x,b*y,c*z)for x,y in [(1,1),(-1,1),(-1,-1),(1,-1)]for z in [-1,1]]
    polys=[(6,4,2,0),(1,3,5,7)]+[(i,(i+2)%8,(i+3)%8,i+1)for i in [0,2,4,6]]
    ob=mesh(label,pts,polys,m,loc,rot,False)
    if fillet:
        b=ob.modifiers.new('Round','BEVEL');b.width=min(fillet,.45*min(dimensions));b.segments=3;b.harden_normals=True
        ob.modifiers.new('Soft highlights','WEIGHTED_NORMAL')
    return ob
def ring(name,loc,profiles,mat,rot=None,N=20):
    pts=[];polys=[]
    for i,row in enumerate(profiles):
        z,rx,ry,ox,oy=tuple(row)+(0,)*(5-len(row))
        for k in range(N):
            a=k*2*pi/N
            pts.append((ox+rx*cos(a),oy+ry*sin(a),z))
            x=(k+1)%N
            if i>0:polys.append(((i-1)*N+k,(i-1)*N+x,i*N+x,i*N+k))
    polys += [tuple(reversed(range(N))),tuple(range(len(pts)-N,len(pts)))]
    return mesh(name,pts,polys,mat,loc,rot)
def orb(name,loc,r,mat,rot=None):
    if isinstance(r,(float,int)):r=(r,)*3
    a,b,c=r
    return ring(name,loc,[(c*sin(t),a*cos(t),b*cos(t))for t in [-1.56,-1.37,-1.1,-.75,-.4,0,.4,.75,1.1,1.37,1.56]],mat,rot)
def link(label,a,b,r0,r1,mat):
    a,b=V(a),V(b);d=(b-a).length
    return ring(label,a,[(-.72*r0,.35*r0,.35*r0),(-.49*r0,.79*r0,.79*r0),(0,r0,r0),(d*.28,r0*1.015,r0*1.015),(d*.90,r1*1.03,r1*1.03),(d,r1,r1),(d+.58*r1,r1*.66,r1*.66),(d+.8*r1,r1*.17,r1*.17)],mat,orient(b-a))
def rod(label,a,b,r,mat):
    a,b=V(a),V(b)
    return ring(label,a,[(0,r,r),((b-a).length,r,r)],mat,orient(b-a),16)
def bar(label,a,b,r,mat):
    a,b=V(a),V(b)
    return hull(label,(a+b)*.5,(r,r,(b-a).length),mat,r*.18,orient(b-a))
