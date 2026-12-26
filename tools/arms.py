"""Read arm and hand positions directly from the saved scene, without the generator."""
from pathlib import Path
import sys
import csv
from mathutils import Vector
import bpy

def xyz(p):
    return [round(c, 7) for c in p]


def capture(src, dest):
    bpy.ops.wm.open_mainfile(filepath=str(src))
    scene = bpy.context.scene
    objects = bpy.data.objects
    result = []
    for frame in range(1, 433):
        scene.frame_set(frame)
        dg = bpy.context.evaluated_depsgraph_get()
        for actor in ('Rowan', 'Bo', 'Kit'):
            rig = objects['RIG_' + actor].evaluated_get(dg)
            bones = rig.pose.bones
            world = rig.matrix_world
            for side in ('L', 'R'):
                suffix = '.' + side
                target = objects['Touch_' + actor + suffix].evaluated_get(dg)
                palm = objects[actor + ' | Palm' + suffix].evaluated_get(dg)
                elbow = world @ bones['Forearm' + suffix].head
                wrist = world @ bones['Forearm' + suffix].tail
                joint = world @ bones['Hand' + suffix].head
                knuckle = world @ bones['Hand' + suffix].tail
                tip = world @ bones['Digit_2' + suffix].tail
                vertices = palm.data.vertices
                mean = sum((v.co for v in vertices), Vector((0, 0, 0))) / len(vertices)
                center = palm.matrix_world @ mean
                goal = target.matrix_world.translation
                deviation = (center - goal).length * 1000
                if deviation > .5 or (wrist - joint).length > .0005:
                    raise ValueError((frame, actor, side, deviation))
                result.append([frame, scene.camera.name[:3], actor, side, *xyz(elbow), *xyz(wrist),
                               *xyz(center), *xyz(knuckle), *xyz(tip), *xyz(goal), round(deviation, 6)])
    axes = [name + '_' + axis for name in ('elbow', 'wrist', 'palm_mesh', 'hand_tip', 'digit_2_tip', 'target')
            for axis in 'xyz']
    dest.mkdir(exist_ok=True, parents=True)
    with (dest / 'arms.csv').open('x', encoding='utf8', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['frame', 'shot', 'actor', 'side', *axes, 'palm_mesh_to_target_mm'])
        writer.writerows(result)
    print('ARM POSITIONS', len(result), 'peak mesh to control, mm', max(r[-1] for r in result))


if __name__ == '__main__':
    src, dest = sys.argv[sys.argv.index('--') + 1:]
    capture(Path(src).resolve(), Path(dest).resolve())
