"""Editable parent-local armature keys with palm IK and individual digits."""
import bpy
from mathutils import Vector as V, Matrix
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
import block_shapes
from performance import ramp, pulse, strain, contact_weight
from math import sin, cos, pi
from mathutils import Quaternion

X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
def axes(a,b,roll):
    y=(b-a).normalized()
    x=y.cross(roll).normalized()
    assert x.length>.98, (a,b,roll)
    z=x.cross(y)
    m=Matrix((x,y,z)).transposed().to_4x4()
    m.translation=a
    return m

class Articulation:
    def __init__(self,label,rest):
        self.label=label
        self.rest=rest
        data=bpy.data.armatures.new(label)
        data.display_type='STICK'
        ob=bpy.data.objects.new(label,data)
        self.ob=ob
        block_shapes.active.objects.link(ob)
        bpy.context.view_layer.objects.active=ob
        ob.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT')
        for name,(a,b,roll,parent) in rest.items():
            part=data.edit_bones.new(name)
            part.head=a
            part.tail=b
            part.align_roll(roll)
            if parent:part.parent=data.edit_bones[parent]
            part.inherit_scale='NONE'
        bpy.ops.object.mode_set(mode='OBJECT')
        self.lengths={b.name:b.length for b in data.bones}
        self.pose={p.name:p for p in ob.pose.bones}
        self.prev={}
        ob.select_set(False)

    def key(self,frame,pose):
        mats={}
        for name,(a,b,roll,parent) in pose.items():
            p=self.pose[name]
            target=axes(a,b,roll)
            scale=(b-a).length/self.lengths[name]
            target.col[1]*=scale
            mats[name]=target
            kw=dict(parent_matrix=mats[parent],parent_matrix_local=p.parent.bone.matrix_local) if parent else {}
            local=p.bone.convert_local_to_pose(target,p.bone.matrix_local,invert=True,**kw)
            pos,q,sz=local.decompose()
            if name in self.prev and self.prev[name].dot(q)<0:q.negate()
            self.prev[name]=q
            p.location=pos
            p.rotation_mode='QUATERNION'
            p.rotation_quaternion=q
            p.scale=sz
            for prop in ['location','rotation_quaternion','scale']:
                p.keyframe_insert(data_path=prop,frame=frame,group=name)
    def finish(self):
        act=self.ob.animation_data.action
        act.name=self.label+' | Body'
        for fc in act.fcurves:
            for k in fc.keyframe_points:k.interpolation='LINEAR'
    def bind(self,mesh,bone):
        g=mesh.vertex_groups.new(name=bone)
        g.add(list(range(len(mesh.data.vertices))),1.0,'REPLACE')
        m=mesh.modifiers.new(self.label,'ARMATURE');m.object=self.ob
        mesh.parent=self.ob

def side_of(d,h):
    return '.L' if h*d['side'].dot(Z.cross(d['front']))>0 else '.R'

def looking(s,f,d):
    # Keep eye lines readable from the aisle, then lead each retreat with a look.
    front=d['front'];across=d['side']
    if s==0:
        yaw=-.32+.66*ramp(f,52,75)-.34*ramp(f,109,143)
        yaw+=-.35*ramp(f,239,263)+.75*ramp(f,277,302)-.82*ramp(f,346,371)+.45*ramp(f,393,427)
        pitch=-.07-.21*pulse((f-211)/65)+.084*sin(.20*f)*pulse((f-313)/70)
    else:
        yaw=.48*(ramp(f,225,260)-ramp(f,344+8*s,382+8*s))-.084*(1-strain(f))+.043*sin(f*.091+s)
        pitch=.046*s-.15*strain(f)+.08*sin(f*.24+s)*(1-ramp(f,70,105))-.21*pulse((f-337-13*s)/71)
        pitch+=.037*sin((f-135)*.15+s)*strain(f)
        pitch-=.135*pulse((f-(141 if s==-1 else 113))/33)
        if s==-1:
            pitch-=.134*pulse((f-344)/51)
            yaw-=.155*pulse((f-344)/52)
    horizontal=(front*cos(yaw)+across*sin(yaw)).normalized()
    gaze=horizontal*cos(pitch)+Z*sin(pitch)
    up=Z*cos(pitch)-horizontal*sin(pitch)
    return gaze,up

def finger_layout(s,h,d,f):
    limb=d['limbs'][h]
    palm=limb['hand'];forward=d['front']
    lateral=d['side']*h
    guard=ramp(f,299,323)-ramp(f,371,415) if s==0 else 0.
    if s==1 and h==-1:guard=ramp(f,332,352)-ramp(f,366,391)
    grip=contact_weight(f,s)
    loose=.25+.17*sin(.082*f+s+h)
    flex=.73*grip+.25+loose*(1-grip)
    digits=[]
    for i in range(4):
        j=i-1.5
        root=palm+Z*j*.021-lateral*.032+forward*.023
        tip=root+forward*(.037-.017*flex)+lateral*(.037+.016*flex)-Z*.003
        fan=(lateral*.9+forward*.3).normalized()
        root=root.lerp(palm+Z*.025+fan*(.021*j),guard)
        tip=tip.lerp(palm+Z*(.119-.017*abs(j+.14))+fan*(.038*j),guard)
        digits.append((root,tip,forward))
    root=palm+.024*Z+.008*forward+.022*lateral
    tip=root+.024*Z+.028*forward-(.012*flex)*lateral
    tip=tip.lerp(palm+Z*.067+forward*.009-lateral*.081,guard)
    digits.append((root,tip,lateral if s!=0 else (lateral-forward*1.45).normalized()))
    return digits

def segments(d,s,f):
    front,across=d['front'],d['side']
    b,c=d['base'],d['chest']
    gaze,up=looking(s,f,d)
    neck=c+Z*.087
    pose={'Root':(b,b+front*.14,Z,None),'Spine':(b,c,front,'Root'),
          'Head':(neck,neck+up*.255,gaze,'Spine')}
    for h,v in d['limbs'].items():
        side=side_of(d,h)
        palm=v['hand']
        heading=v.get('heading',(front+across*(h*.18)).normalized())
        foot=v['foot']
        for part,a,end,roll,parent in [
            ('Upper arm',v['shoulder'],v['elbow'],across,'Spine'),
            ('Forearm',v['elbow'],palm,across,'Upper arm'+side),
            ('Hand',palm,palm+front*.085,Z,'Forearm'+side),
            ('Thigh',v['hip'],v['knee'],across,'Root'),
            ('Shin',v['knee'],foot,across,'Thigh'+side),
            ('Foot',foot,foot+heading*.15,Z,'Shin'+side)]:
            pose[part+side]=(a,end,roll,parent)
        for i,(a,z,roll) in enumerate(finger_layout(s,h,d,f)):
            pose[f'Digit_{i+1}'+side]=(a,z,roll,'Hand'+side)
    return pose
