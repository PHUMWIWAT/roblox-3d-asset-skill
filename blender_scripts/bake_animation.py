"""Bake every action on an armature to keyframes and export a GLB with the animations.

blender --background --python blender_scripts/bake_animation.py -- rig.blend out.glb [start end]

Roblox imports animation only on a rigged, skinned mesh. Constraints, drivers and IK are baked
into plain bone keys so the GLB plays the same as the viewport.
"""
import sys
from pathlib import Path

import bpy


def script_args() -> list[str]:
    return sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []


def find_armature() -> bpy.types.Object:
    armatures = [obj for obj in bpy.data.objects if obj.type == "ARMATURE"]
    if len(armatures) != 1:
        raise SystemExit(f"expected one armature, found {len(armatures)}")
    return armatures[0]


def bake_actions(armature: bpy.types.Object, start: int | None, end: int | None) -> list[str]:
    bpy.context.view_layer.objects.active = armature
    armature.select_set(True)
    bpy.ops.object.mode_set(mode="POSE")
    bpy.ops.pose.select_all(action="SELECT")

    baked = []
    for action in list(bpy.data.actions):
        armature.animation_data_create().action = action
        first, last = action.frame_range
        bpy.ops.nla.bake(
            frame_start=int(start if start is not None else first),
            frame_end=int(end if end is not None else last),
            only_selected=True,
            visual_keying=True,
            clear_constraints=False,
            use_current_action=True,
            bake_types={"POSE"},
        )
        action.use_fake_user = True
        baked.append(action.name)

    bpy.ops.object.mode_set(mode="OBJECT")
    return baked


def export_glb(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format="GLB",
        export_image_format="AUTO",
        export_apply=True,
        export_animations=True,
        export_animation_mode="ACTIONS",
    )


def main() -> None:
    args = script_args()
    if len(args) not in (2, 4):
        raise SystemExit("usage: ... -- IN.blend OUT.glb [START END]")
    bpy.ops.wm.open_mainfile(filepath=args[0])
    start, end = (int(args[2]), int(args[3])) if len(args) == 4 else (None, None)
    baked = bake_actions(find_armature(), start, end)
    export_glb(Path(args[1]))
    print(f"baked {', '.join(baked) or 'no actions'}; wrote {args[1]}")


if __name__ == "__main__":
    main()
