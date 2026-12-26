"""Surface intersections on evaluated, world-space triangulations.
Checks actor against actor and against the cart. It does not test self-intersections,
containment of disjoint shells, or interpolated times between frame samples.
"""
import sys,bpy,csv,json,itertools
from collections import defaultdict,Counter
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
source=Path(args[0]).resolve()
out=Path(args[1]).resolve()
out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(source))
sc=bpy.context.scene
actors=['Rowan','Bo','Kit','Props']
groups={k:[o for o in next(c for c in bpy.data.collections if c.name.startswith(k+' |')).objects if o.type=='MESH']for k in actors}
soles=[o for o in groups['Bo']if 'Sole' in o.name]
guard=next(o for o in groups['Props']if o.name=='Rubber guard')
def build(ob):
    geo=ob.data
    pts=[ob.matrix_world @ v.co for v in geo.vertices]
    return BVHTree.FromPolygons(pts,[p.vertices[:] for p in geo.polygons])
def extent(ob):
    coords=[ob.matrix_world@Vector(c) for c in ob.bound_box]
    xs,ys,zs=zip(*coords)
    return (min(xs),max(xs),min(ys),max(ys),min(zs),max(zs))
def separate(a,b):
    return a[1]<b[0] or a[0]>b[1] or a[3]<b[2] or a[2]>b[3] or a[5]<b[4] or a[4]>b[5]
def grip_zone(a,b,frame):
    def parts(name):
        who,label=name.split(' | ',1) if ' | 'in name else ('Props',name)
        return who,label.split('.')[0].split(' ')[0]
    pair=[parts(a),parts(b)]
    if 'Props'in [x[0]for x in pair]:return False
    gloves=[idx for idx,(_,m) in enumerate(pair) if m in ('Palm','Finger','Seam')]
    if len(gloves)!=1:return False
    hand=gloves[0]
    if pair[hand][0]=='Kit':
        return 225<=frame<=311 and pair[1-hand][1]in ('Arm','Sleeve')
    return 101<=frame<=263 and pair[1-hand][0]!='Kit' and pair[1-hand][1] in ('Coat','Retroreflector','Cuff')
events=defaultdict(list)
shoe_clearance=[]
ticks=range(1,433) if len(args)<3 else [int(k)for k in args[2:]]
for f in ticks:
    sc.frame_set(f)
    deps=bpy.context.evaluated_depsgraph_get()
    info={}
    for k in actors:
        items=[ob.evaluated_get(deps)for ob in groups[k]]
        info[k]=[(ob,extent(ob)) for ob in items]
    cache={}
    def shape(o):
        if o.name not in cache:cache[o.name]=build(o)
        return cache[o.name]
    for a,b in itertools.combinations(actors,2):
        for m,e in info[a]:
            for n,g in info[b]:
                if separate(e,g):continue
                if shape(m).overlap(shape(n)):
                    events[(m.name,n.name)].append(f)
    if 114<=f<=150:
        bumper=guard.evaluated_get(deps)
        path=shape(bumper)
        dist=[]
        for o in soles:
            ev=o.evaluated_get(deps)
            dist.append(min(path.find_nearest(ev.matrix_world @ v.co)[3] for v in ev.data.vertices))
        shoe_clearance.append([f,round(min(dist)*1000,5)])
    if f%50==0:print('scanned',f,len(events),flush=True)
with (out/'mesh_pairs.csv').open('w',encoding='utf8',newline='')as dst:
    wr=csv.writer(dst,lineterminator='\n');wr.writerow(['first_mesh','second_mesh','frames','count'])
    for key,frames in sorted(events.items()):
        wr.writerow([*key,' '.join(map(str,frames)),len(frames)])
        print(key,len(frames),min(frames),max(frames))
with (out/'bumper.csv').open('w',encoding='utf8',newline='')as dst:
    wr=csv.writer(dst,lineterminator='\n');wr.writerow(['frame','nearest_sample_mm']);wr.writerows(shoe_clearance)
print('surfaces',len(events),'frames',len(ticks),'first boot range',sorted(shoe_clearance,key=lambda x:x[1])[:6])
unexpected=[(a,b,f)for (a,b),when in events.items()for f in when if not grip_zone(a,b,f)]
summary={'frames':len(ticks),'overlapping_mesh_pairs':len(events),'pair_frame_samples':sum(map(len,events.values())),
         'off_grip_samples':len(unexpected),'first_off_grip':unexpected[:5],
         'bumper_near_frames':[f for f,v in shoe_clearance if v<.5]}
(out/'surfaces.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8')
print(summary)
assert not unexpected,unexpected[:5]
if len(ticks)==432:assert summary['bumper_near_frames']==[122,123,124,125]
