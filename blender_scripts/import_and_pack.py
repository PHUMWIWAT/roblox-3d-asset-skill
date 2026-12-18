"""Import an OBJ, FBX or glTF and export one GLB with its textures embedded.

blender --background --python blender_scripts/import_and_pack.py -- in.fbx out.glb
"""
import re
import sys
from pathlib import Path

import bpy

IMPORTERS = {
    ".obj": lambda path: bpy.ops.wm.obj_import(filepath=path),
    ".fbx": lambda path: bpy.ops.import_scene.fbx(filepath=path),
    ".gltf": lambda path: bpy.ops.import_scene.gltf(filepath=path),
    ".glb": lambda path: bpy.ops.import_scene.gltf(filepath=path),
}


def script_args() -> list[str]:
    return sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []


def snake_case(name: str) -> str:
    return re.sub(r"[^0-9a-z]+", "_", name.lower()).strip("_") or "part"


def import_model(path: Path) -> None:
    importer = IMPORTERS.get(path.suffix.lower())
    if importer is None:
        raise SystemExit(f"cannot import {path.suffix}; use one of {', '.join(IMPORTERS)}")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    importer(str(path))
    for obj in bpy.data.objects:
        obj.name = snake_case(obj.name)


def missing_images() -> list[str]:
    missing = []
    for image in bpy.data.images:
        if image.source != "FILE" or image.packed_file:
            continue
        if not Path(bpy.path.abspath(image.filepath)).exists():
            missing.append(f"{image.name}: {image.filepath}")
    return missing


def export_glb(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format="GLB",
        export_image_format="AUTO",
        export_apply=True,
    )


def main() -> None:
    args = script_args()
    if len(args) != 2:
        raise SystemExit("usage: blender --background --python import_and_pack.py -- IN OUT.glb")
    source, target = Path(args[0]), Path(args[1])
    import_model(source)
    missing = missing_images()
    if missing:
        raise SystemExit("textures not found, fix the paths first:\n" + "\n".join(missing))
    export_glb(target)
    print(f"wrote {target}")


if __name__ == "__main__":
    main()
