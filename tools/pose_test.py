"""Change and restore a wrist, lens, material and cart after a clean open."""
from pathlib import Path
from mathutils import Vector
import bpy,json,sys,hashlib
args=sys.argv[sys.argv.index('--')+1:]
file=Path(args[0]).resolve()
out=Path(args[1]).resolve()
out.mkdir(exist_ok=True,parents=True)
before=hashlib.sha256(file.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(file))
sc=bpy.context.scene
print('source',file.name,'version',bpy.app.version_string)
orphans={k:[o.name for o in getattr(bpy.data,k) if o.users==0]for k in ('meshes','actions','materials','cameras','armatures')}
assert not any(orphans.values()),orphans
assert not bpy.data.libraries and not bpy.data.movieclips and not bpy.data.sounds
assert not [v for v in bpy.data.images if v.source=='FILE' and v.packed_file is None and v.filepath]
assert all(m.type!='ARMATURE' or m.object for o in sc.objects for m in o.modifiers)
assert not [o for o in sc.objects if o.type=='MESH' and len(o.data.vertices)<3]
def sync():bpy.context.view_layer.update()
def centroid(ob):
    ob=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    center=sum((v.co for v in ob.data.vertices),Vector((0,0,0)))/len(ob.data.vertices)
    return ob.matrix_world@center
sc.frame_set(246)
hand=bpy.data.objects['Kit | Palm.L']
target=bpy.data.objects['Touch_Kit.L']
rig=bpy.data.objects['RIG_Kit']
wrist=rig.pose.bones['Hand.L']
start=centroid(hand)
old=target.location.copy()
assert (start-wrist.head).length<.00005
target.location+=Vector((.018,.006,.012))
sync()
new=centroid(hand)
distance=(new-start).length
follow=(target.location-new).length
assert distance>.018 and follow<.0003,(distance,follow)
target.location=old
sync()
restored=(centroid(hand)-start).length
assert restored<.00005
camera=sc.camera
original=camera.data.lens
camera.data.lens=original+8.
sync()
assert abs(camera.data.lens-original-8)<.0001
camera.data.lens=original
shader=bpy.data.materials['Scarlet'].node_tree.nodes['Principled BSDF']
socket=shader.inputs['Base Color']
swatch=tuple(socket.default_value)
socket.default_value=(.1,.4,.7,1.)
sync()
assert abs(socket.default_value[2]-.7)<.0001
socket.default_value=swatch
cart=bpy.data.objects['Cart | rail']
deck=bpy.data.objects['Transfer carton']
pos=centroid(deck)
cart.location.x+=.11
sync()
moved=(centroid(deck)-pos).length
assert abs(moved-.11)<.00005,moved
cart.location.x-=.11
sync()
assert (centroid(deck)-pos).length<.00005
sc.frame_set(1);sc.frame_set(246)
assert (centroid(hand)-start).length<.00005 and file.read_bytes()
assert hashlib.sha256(file.read_bytes()).hexdigest()==before
summary={'master_sha256':before,'Blender':bpy.app.version_string,'frame':246,
         'edited_control':target.name,'skinned_surface':hand.name,'hand_moved_mm':round(distance*1000,5),
         'target_residual_mm':round(follow*1000,5),'restored_delta_mm':round(restored*1000,5),
         'lens_edit_mm':8,'color_edit_restored':list(socket.default_value)==list(swatch),
         'parcel_followed_mm':round(moved*1000,5),'orphans':orphans,'source_unchanged':True}
(out/'edit.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8')
print(summary)
