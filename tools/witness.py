"""Three unmarked camera angles for hand/boot inspection. Disposable scene changes only."""
import bpy,sys,tempfile
from pathlib import Path
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render import clean
args=sys.argv[sys.argv.index('--')+1:]
src=Path(args[0]).resolve();dest=Path(args[1]).resolve()
dest.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(src))
sc=bpy.context.scene
sc.cycles.samples=16
sc.cycles.device='CPU'
sc.render.use_persistent_data=True
eye=bpy.data.objects.new("Inspection",bpy.data.cameras.new("Inspection"))
sc.collection.objects.link(eye)
for marker in list(sc.timeline_markers):sc.timeline_markers.remove(marker)
sc.camera=eye
eye.rotation_mode='QUATERNION'
eye.data.clip_start=.01
eye.data.dof.use_dof=False
with tempfile.TemporaryDirectory() as tmp:
    tmpfile=Path(tmp)/'inspection.png'
    for f,where,point,lens in [
        (123,(1.71,.352,.18),(.648,.337,.148),46),
        (165,(.053,-1.778,1.08),(.017,.023,1.203),47),
        (246,(.033,1.12,2.862),(0,.193,1.296),32)]:
        if len(args)>2 and str(f)not in args[2:]:continue
        path=dest/f'side-{f}.png'
        if path.exists():raise FileExistsError(path)
        sc.frame_set(f)
        eye.location=where
        eye.rotation_quaternion=(V(point)-V(where)).to_track_quat('-Z','Y')
        eye.data.lens=lens
        sc.render.filepath=str(tmpfile)
        bpy.ops.render.render(write_still=True)
        path.write_bytes(clean(tmpfile.read_bytes()))
        tmpfile.unlink()
        print('Inspection',path.name,flush=True)
