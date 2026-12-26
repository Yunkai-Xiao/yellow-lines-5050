"""Reconstruct the editable Yellow Lines master. Run via Blender --background."""
import sys,os
from pathlib import Path
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
import bpy
import block_shapes as G, design, shots, actors

def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    path=(Path(args[0]) if args else src.parent/'YellowLines.blend').resolve()
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists() and '--replace' not in args:
        raise FileExistsError('Only overwrite a disposable build. Choose another filename.')
    sc=G.scene(1280,720)
    sc.name='Yellow Lines | Bay 06'
    sc.frame_start=1;sc.frame_end=432
    sc.render.fps=24;sc.render.fps_base=1.
    sc.unit_settings.scale_length=1.
    sc.render.filepath='//../04_render/Review/PL_'
    sc.render.use_file_extension=True
    sc.render.use_stamp=False
    for prop in sc.render.bl_rna.properties:
        if prop.identifier.startswith('use_stamp_') and prop.type=='BOOLEAN':
            setattr(sc.render,prop.identifier,False)
    sc.render.image_settings.compression=27
    sc.world.color=(.119,.144,.211)
    sc.cycles.samples=24
    sc.cycles.use_adaptive_sampling=False
    sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2
    sc.cycles.glossy_bounces=2;sc.cycles.sample_clamp_indirect=4
    sc.cycles.seed=6
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=-.44
    design.paints()
    design.depot()
    design.trolley()
    design.lighting()
    actors.cast()
    cameras=shots.cameras(sc)
    for ac in bpy.data.actions:
        for curve in ac.fcurves:
            for key in curve.keyframe_points:key.interpolation='LINEAR'
    bpy.context.view_layer.objects.active=None
    sc.frame_set(1)
    for space in bpy.data.screens:
        for area in space.areas:
            for item in area.spaces:
                if item.type=='FILE_BROWSER' and item.params:
                    # RNA strings are null-terminated, the previous trailing bytes
                    # would otherwise be retained inside the file browser block.
                    item.params.directory=b'/'*max(2,len(item.params.directory))
                    item.params.directory=b'//'
            if area.type!='VIEW_3D':continue
            view=area.spaces.active
            view.region_3d.view_perspective='CAMERA'
            view.region_3d.view_camera_zoom=7
            view.shading.color_type='MATERIAL'
            view.shading.light='STUDIO'
            view.overlay.show_overlays=False
            view.camera=cameras[0]
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=False,relative_remap=False)
    print('Yellow Lines',len(sc.objects),'objects',len(bpy.data.armatures),'rigs',len(bpy.data.actions),'actions')
if __name__=='__main__':main()
