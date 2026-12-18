"""Render an animated GIF preview of a sand3d program, for the README.

python scripts/render_preview.py programs/chest.py docs/previews/chest.gif --pose lid=0,110,110,0
python scripts/render_preview.py programs/windmill.py docs/previews/windmill.gif --spin sails=90 --orbit 40
"""

import argparse
import math
import runpy
import shutil
import subprocess
import tempfile
from pathlib import Path

import bpy
import mathutils
import sand3d as s3d


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("program")
    parser.add_argument("output")
    parser.add_argument("--pose", action="append", default=[], metavar="PART=V0,V1,...",
                        help="eased keyframes for a jointed part, or a joint by name, over the loop")
    parser.add_argument("--spin", action="append", default=[], metavar="PART=DEG",
                        help="turn a continuous joint by DEG over the loop, at constant speed")
    parser.add_argument("--orbit", type=float, default=0, help="degrees the camera turns over the loop")
    parser.add_argument("--pbr", action="store_true", help="add generated PBR texture maps first")
    parser.add_argument("--glow", metavar="V0,V1,...", help="eased emission strength keyframes, as a multiple")
    parser.add_argument("--zoom", type=float, default=1, help="move the camera closer (> 1) or further")
    parser.add_argument("--night", action="store_true", help="dark sky, moonlight and bloom, for glowing parts")
    parser.add_argument("--frames", type=int, default=48)
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--size", type=int, default=480)
    parser.add_argument("--elevation", type=float, default=22)
    parser.add_argument("--azimuth", type=float, default=-35, help="camera angle from the front (-Y)")
    return parser.parse_args()


def split_spec(spec):
    name, values = spec.split("=")
    return name, [float(v) for v in values.split(",")]


def find_target(name):
    if name in bpy.data.objects:
        return bpy.data.objects[name], None
    for ob in bpy.data.objects:
        if name in str(ob.get("s3d~joints", "")):
            return ob, name
    raise SystemExit(f"no part or joint named {name}")


def move(name, value):
    ob, joint = find_target(name)
    s3d.pose(ob, value, joint=joint)


def eased(keys, t):
    if len(keys) == 1:
        return keys[0]
    span = t * (len(keys) - 1)
    i = min(int(span), len(keys) - 2)
    f = span - i
    f = f * f * (3 - 2 * f)
    return keys[i] + (keys[i + 1] - keys[i]) * f


def emissive_inputs():
    sockets = []
    for mat in bpy.data.materials:
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if mat.use_nodes else None
        if bsdf and bsdf.inputs["Emission Strength"].default_value > 0:
            socket = bsdf.inputs["Emission Strength"]
            sockets.append((socket, socket.default_value))
    return sockets


def world_bounds():
    bpy.context.view_layer.update()
    points = []
    for ob in bpy.context.scene.objects:
        if ob.type == "MESH":
            points += [ob.matrix_world @ mathutils.Vector(c) for c in ob.bound_box]
    lo = mathutils.Vector([min(p[i] for p in points) for i in range(3)])
    hi = mathutils.Vector([max(p[i] for p in points) for i in range(3)])
    return lo, hi


def setup_scene(args, size):
    scene = bpy.context.scene
    try:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    except TypeError:
        scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.eevee.taa_render_samples = 32

    world = bpy.data.worlds.new("preview_world")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.03, 0.05, 0.12, 1) if args.night else (0.62, 0.72, 0.85, 1)
    bg.inputs[1].default_value = 1.6 if args.night else 0.9
    scene.world = world

    lo, hi = world_bounds()
    centre = (lo + hi) / 2
    radius = (hi - lo).length / 2

    bpy.ops.mesh.primitive_plane_add(size=radius * 40, location=(centre.x, centre.y, lo.z))
    ground = bpy.context.active_object
    mat = bpy.data.materials.new("ground")
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.1, 0.16, 0.1, 1) if args.night else (0.42, 0.62, 0.32, 1)
    bsdf.inputs["Roughness"].default_value = 1
    ground.data.materials.append(mat)

    sun_data = bpy.data.lights.new("sun", "SUN")
    sun_data.energy = 0.5 if args.night else 3.5
    sun_data.color = (0.6, 0.7, 1.0) if args.night else (1, 1, 1)
    sun_data.angle = math.radians(8)
    sun = bpy.data.objects.new("sun", sun_data)
    sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
    scene.collection.objects.link(sun)

    pivot = bpy.data.objects.new("orbit", None)
    pivot.location = centre
    scene.collection.objects.link(pivot)
    cam_data = bpy.data.cameras.new("cam")
    cam_data.lens = 50
    cam = bpy.data.objects.new("cam", cam_data)
    scene.collection.objects.link(cam)
    cam.parent = pivot
    distance = radius / math.tan(cam_data.angle / 2) * 0.95 / args.zoom
    el, az = math.radians(args.elevation), math.radians(args.azimuth)
    cam.location = (
        distance * math.cos(el) * math.sin(az),
        -distance * math.cos(el) * math.cos(az),
        distance * math.sin(el),
    )
    direction = -mathutils.Vector(cam.location)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_data.clip_end = distance * 10
    scene.camera = cam
    if args.night:
        add_bloom(scene)
    return pivot


def add_bloom(scene):
    tree = bpy.data.node_groups.new("bloom", "CompositorNodeTree")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    layers = tree.nodes.new("CompositorNodeRLayers")
    glare = tree.nodes.new("CompositorNodeGlare")
    glare.inputs["Type"].default_value = "Bloom"
    glare.inputs["Threshold"].default_value = 0.8
    glare.inputs["Strength"].default_value = 0.8
    out = tree.nodes.new("NodeGroupOutput")
    tree.links.new(layers.outputs["Image"], glare.inputs["Image"])
    tree.links.new(glare.outputs["Image"], out.inputs[0])
    scene.compositing_node_group = tree


def main():
    args = parse_args()
    s3d.empty_scene()
    namespace = runpy.run_path(args.program, run_name="sand3d_program")
    namespace["build"]()
    if args.pbr:
        from roblox_asset_skill.pbr import texture_scene

        texture_scene()
    glow_keys = [float(v) for v in args.glow.split(",")] if args.glow else None
    glowing = emissive_inputs()
    poses = [split_spec(p) for p in args.pose]
    spins = [split_spec(p) for p in args.spin]

    pivot = setup_scene(args, args.size)
    scene = bpy.context.scene
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix == ".png":
        for name, keys in poses:
            move(name, keys[0])
        scene.render.filepath = str(out.resolve())
        bpy.ops.render.render(write_still=True)
        return
    with tempfile.TemporaryDirectory() as tmp:
        for i in range(args.frames):
            t = i / args.frames
            for name, keys in poses:
                move(name, eased(keys, t))
            for name, (deg,) in spins:
                move(name, deg * t)
            if glow_keys:
                for socket, strength in glowing:
                    socket.default_value = strength * eased(glow_keys, t)
            pivot.rotation_euler.z = math.radians(args.orbit * t)
            scene.render.filepath = str(Path(tmp) / f"f{i:03d}.png")
            bpy.ops.render.render(write_still=True)
        ffmpeg = shutil.which("ffmpeg")
        frames = str(Path(tmp) / "f%03d.png")
        palette = str(Path(tmp) / "palette.png")
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-framerate", str(args.fps), "-i", frames,
                        "-vf", "palettegen=stats_mode=diff", palette], check=True)
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-framerate", str(args.fps), "-i", frames,
                        "-i", palette, "-lavfi", "paletteuse=dither=sierra2_4a", "-loop", "0", str(out)],
                       check=True)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
