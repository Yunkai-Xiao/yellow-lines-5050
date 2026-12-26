"""Re-open the master and read evaluated armatures, contacts, cart and camera timing.
This script writes reports to the requested new directory, never to the source .blend.
"""
from pathlib import Path
from collections import Counter
import bpy, sys, csv, math, json
from mathutils import Vector as V
args=sys.argv[sys.argv.index('--')+1:]
project=Path(args[0]).resolve()
out=Path(args[1]).resolve()
out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'01_project/source'))
from performance import action, NAMES, contact_weight, cart_advance
from rig import side_of
from bpy_extras.object_utils import world_to_camera_view
bpy.ops.wm.open_mainfile(filepath=str(project))
sc=bpy.context.scene
assert (sc.frame_start,sc.frame_end,sc.render.fps,sc.render.fps_base)==(1,432,24,1)
assert (sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage)==(1280,720,100)
assert (sc.render.image_settings.color_depth,sc.render.image_settings.file_format)==('16','PNG')
assert sc.unit_settings.system=='METRIC' and sc.unit_settings.scale_length==1.
assert len(bpy.data.libraries)==0 and not list(bpy.utils.blend_paths(absolute=True,packed=False,local=False))
markers=sorted((m.frame,m.camera.name[:3])for m in sc.timeline_markers)
assert markers==[(1,'S01'),(85,'S02'),(192,'S03'),(320,'S04')]
objs=bpy.data.objects
rigs={s:objs['RIG_'+name]for s,name in NAMES.items()}
assert all(len(a.pose.bones)==25 for a in rigs.values())
history={};maxima={};counters=Counter()
def note(k,v,f):
    if k not in maxima or v>maxima[k][0]:maxima[k]=(round(v,8),f)
def xyz(v):
    return [round(n,7)for n in v]
def write(file,columns,records):
    with (out/file).open('w',encoding='utf8',newline='')as dst:
        writer=csv.writer(dst,lineterminator='\n')
        writer.writerow(columns.split())
        writer.writerows(records)
contacts=[];roots=[];framing=[];rays=[]
prev_gap=None;last_cam=None;prev_cart=None
floors={};angles=[]
def ray_count(origin,hand,graph):
    axis=(hand-origin).normalized()
    u=axis.cross(V((0.,1.,0.))).normalized();v=axis.cross(u)
    hits=0
    for i in range(-2,3):
        for j in range(-2,3):
            vec=hand+(i*u+j*v)*.015-origin
            yes,_,_,_,hit,_=sc.ray_cast(graph,origin,vec.normalized(),distance=vec.length+.066)
            if yes and hit.name.startswith(('Kit | Palm','Kit | Finger','Kit | Seam')):hits+=1
    return hits
for f in range(1,433):
    sc.frame_set(f)
    deps=bpy.context.evaluated_depsgraph_get()
    camera=sc.camera
    code=camera.name[:3]
    assert code==[n for a,n in markers if f>=a][-1],(f,camera.name)
    counters[code]+=1
    eye=camera.matrix_world.translation.copy()
    if last_cam and last_cam[0]==code:
        assert (eye-last_cam[1]).length>1e-5,(f,eye)
    last_cam=(code,eye)
    sample=action(f)
    row=[f,code]
    gap=(rigs[1].pose.bones['Spine'].tail-rigs[-1].pose.bones['Spine'].tail).length
    if 250<=f<=335:note('largest_reverse_step_m',max(0.,prev_gap-gap),f)
    prev_gap=gap
    for s,d in sample.items():
        name=NAMES[s];rig=rigs[s]
        bones=rig.pose.bones
        pos=bones['Root'].head.copy()
        row+=xyz(pos)
        crown=bones['Head'].tail+V((0,0,.09))
        head=world_to_camera_view(sc,camera,crown)
        low=world_to_camera_view(sc,camera,bones['Head'].head)
        framing.append([f,code,name,*xyz(head),*xyz(low)])
        note('body_error_m',(pos-d['base']).length,f)
        count=0
        for h in [-1,1]:
            limb=d['limbs'][h]
            ext=side_of(d,h)
            control=objs['Touch_'+name+ext]
            target=control.matrix_world.translation.copy()
            arm=bones['Forearm'+ext]
            palm=bones['Hand'+ext].head.copy()
            foot=bones['Foot'+ext].head.copy()
            err=(palm-target).length
            note('palm_error_m',err,f)
            note('control_error_m',(target-limb['hand']).length,f)
            note('arm_end_error_m',(arm.tail-palm).length,f)
            note('elbow_error_m',(arm.head-limb['elbow']).length,f)
            note('shoe_error_m',(foot-limb['foot']).length,f)
            weight=arm.constraints['Hand contact'].influence
            note('weight_error',abs(weight-contact_weight(f,s)),f)
            firm=bool(limb['firm']);count+=int(firm)
            if firm:note('ground_error_m',abs(foot.z-.093),f)
            previous=history.get((s,h))
            drift=(foot-previous[0]).length if previous and previous[1] and firm else 0.
            note('foot_slide_m',drift,f)
            history[s,h]=(foot,firm)
            if limb['mode']!='free':
                counters[limb['mode']]+=1
                note('contact_error_m',(limb['anchor']-palm).length,f)
            contacts.append([f,code,name,ext[1:],limb['mode'],round(weight,6),*xyz(target),*xyz(palm),round(err*1000,5),*xyz(foot),int(firm),round(drift*1000,5),int(err>.0005 or drift>.0005)])
            if s==0 and 244<=f<=248:
                hits=ray_count(eye,palm,deps)
                rays.append([f,ext[1:],hits,25])
        assert count>0
    travel=cart_advance(f)
    cart=objs['Cart | rail'].matrix_world.translation
    if prev_cart is None:prev_cart=cart.copy()
    note('cart_travel_error_m',abs(cart.y-prev_cart.y-travel),f)
    for ob in [bpy.data.objects.get('Swivel axle'+s) for s in ('','.001','.002','.003')]:
        note('axle_roll_error_m',abs(ob.rotation_euler.x*.077+travel),f)
    roots.append(row+[round(gap,6),*xyz(cart),round(travel,6),*xyz(eye)])
write('contact.csv','frame shot actor side contact IK target_x target_y target_z palm_x palm_y palm_z error_mm foot_x foot_y foot_z planted slip_mm alert',contacts)
write('tracks.csv','frame shot Rowan_X Rowan_Y Rowan_Z Bo_X Bo_Y Bo_Z Kit_X Kit_Y Kit_Z chest_gap cart_X cart_Y cart_Z cart_path_m camera_X camera_Y camera_Z',roots)
write('framing.csv','frame shot actor crown_u crown_v crown_depth neck_u neck_v neck_depth',framing)
write('visibility.csv','frame side first_hits attempts',rays)
report={'frames':432,'fps':24,'duration':18,'armatures':len(rigs),'bones':sum(len(r.pose.bones)for r in rigs.values()),'meshes':len([o for o in sc.objects if o.type=='MESH']),'cycles_samples':sc.cycles.samples,'external_dependencies':0,'markers':markers,'counts':dict(counters),'peak_value_and_frame':maxima,'hands':len(contacts),'contact_samples':sum(counters[n]for n in ('lapel','sleeve','stop')),'intervention_rays':sum(t[2]for t in rays),'rays':len(rays)*25,'cart_travel_m':round(travel,5),'check_alerts':sum(r[-1]for r in contacts)}
(out/'rig.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
print(json.dumps(report))
assert report['contact_samples']==662 and report['hands']==2592
assert report['check_alerts']==0
assert all(t[2]>=12 for t in rays)
assert all(v<.0005 for k,(v,f) in maxima.items()),maxima
