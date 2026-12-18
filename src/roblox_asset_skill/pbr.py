"""PBR maps for a built sand3d scene, which has no UVs or textures of its own."""

import numpy as np

RECIPES = {
    "bark": {"stretch": (1, 10), "beta": 1.4, "contrast": 0.45, "rough": 0.08, "bump": 6.0},
    "pine": {"stretch": (1, 12), "beta": 1.5, "contrast": 0.3, "rough": 0.06, "bump": 3.0},
    "oak": {"stretch": (1, 12), "beta": 1.5, "contrast": 0.3, "rough": 0.06, "bump": 3.0},
    "leaf": {"stretch": (1, 1), "beta": 2.0, "contrast": 0.22, "rough": 0.1, "bump": 1.5},
    "moss": {"stretch": (1, 1), "beta": 1.1, "contrast": 0.35, "rough": 0.04, "bump": 4.0},
    "grass": {"stretch": (1, 6), "beta": 1.2, "contrast": 0.3, "rough": 0.05, "bump": 3.0},
    "rock": {"stretch": (1, 1), "beta": 1.8, "contrast": 0.3, "rough": 0.08, "bump": 8.0},
    "soil": {"stretch": (1, 1), "beta": 1.3, "contrast": 0.3, "rough": 0.05, "bump": 4.0},
    "sand": {"stretch": (1, 1), "beta": 0.9, "contrast": 0.12, "rough": 0.04, "bump": 2.0},
    "water": {"stretch": (1, 1), "beta": 2.6, "contrast": 0.18, "rough": 0.05, "bump": 3.0},
}
DEFAULT = {"stretch": (1, 1), "beta": 2.2, "contrast": 0.12, "rough": 0.06, "bump": 1.0}


def texture_scene(size=256, tile_mm=400.0, seed=0):
    import bpy

    rng = np.random.default_rng(seed)
    textured = set()
    for mat in bpy.data.materials:
        bsdf = _principled(mat)
        if bsdf is None or bsdf.inputs["Transmission Weight"].default_value > 0:
            continue
        kind = mat.name.split()[0]
        _add_maps(mat, bsdf, RECIPES.get(kind, DEFAULT), size, rng)
        textured.add(mat.name)
    for ob in bpy.context.scene.objects:
        if ob.type == "MESH" and any(m and m.name in textured for m in ob.data.materials):
            _box_uvs(ob, tile_mm)


def _principled(mat):
    if not mat.use_nodes:
        return None
    return next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def _noise(size, beta, stretch, rng):
    fy = np.fft.fftfreq(size)[:, None] * stretch[1]
    fx = np.fft.fftfreq(size)[None, :] * stretch[0]
    f = np.hypot(fx, fy)
    f[0, 0] = 1
    spectrum = np.fft.fft2(rng.standard_normal((size, size))) / f**beta
    spectrum[0, 0] = 0
    n = np.real(np.fft.ifft2(spectrum))
    return (n - n.mean()) / n.std()


def _to_srgb(linear):
    linear = np.clip(linear, 0, 1)
    return np.where(linear <= 0.0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - 0.055)


def _image(name, rgb, non_color):
    import bpy

    size = rgb.shape[0]
    image = bpy.data.images.new(name, size, size, alpha=False)
    if non_color:
        image.colorspace_settings.name = "Non-Color"
    rgba = np.concatenate([rgb, np.ones((size, size, 1))], axis=2).astype(np.float32)
    image.pixels.foreach_set(rgba.ravel())
    image.pack()
    return image


def _add_maps(mat, bsdf, recipe, size, rng):
    height = _noise(size, recipe["beta"], recipe["stretch"], rng)
    tint = np.array(bsdf.inputs["Base Color"].default_value[:3])
    albedo = _to_srgb(tint * (1 + recipe["contrast"] * height)[..., None])

    rough = np.clip(bsdf.inputs["Roughness"].default_value + recipe["rough"] * height, 0.02, 1)
    metal = np.full_like(rough, bsdf.inputs["Metallic"].default_value)
    orm = np.stack([np.ones_like(rough), rough, metal], axis=2)

    h = height * recipe["bump"] / size
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * size / 2
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * size / 2
    normal = np.stack([-dx, -dy, np.ones_like(h)], axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)

    base = mat.name.split()[0]
    tree, links = mat.node_tree.nodes, mat.node_tree.links
    # A linked Base Color is a sand3d colour function; keep it rather than flatten it.
    if not bsdf.inputs["Base Color"].is_linked:
        color_tex = tree.new("ShaderNodeTexImage")
        color_tex.image = _image(f"{base}_color", albedo, non_color=False)
        links.new(color_tex.outputs["Color"], bsdf.inputs["Base Color"])

    orm_tex = tree.new("ShaderNodeTexImage")
    orm_tex.image = _image(f"{base}_orm", orm, non_color=True)
    split = tree.new("ShaderNodeSeparateColor")
    links.new(orm_tex.outputs["Color"], split.inputs["Color"])
    links.new(split.outputs["Green"], bsdf.inputs["Roughness"])
    links.new(split.outputs["Blue"], bsdf.inputs["Metallic"])

    normal_tex = tree.new("ShaderNodeTexImage")
    normal_tex.image = _image(f"{base}_normal", normal * 0.5 + 0.5, non_color=True)
    normal_map = tree.new("ShaderNodeNormalMap")
    links.new(normal_tex.outputs["Color"], normal_map.inputs["Color"])
    links.new(normal_map.outputs["Normal"], bsdf.inputs["Normal"])


def _box_uvs(ob, tile_mm):
    mesh = ob.data
    if mesh.uv_layers:
        return
    layer = mesh.uv_layers.new(name="UVMap")
    world = ob.matrix_world
    normal_world = world.to_3x3().inverted().transposed()
    for poly in mesh.polygons:
        n = normal_world @ poly.normal
        axis = max(range(3), key=lambda i: abs(n[i]))
        u_axis, v_axis = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[axis]
        for li in poly.loop_indices:
            co = world @ mesh.vertices[mesh.loops[li].vertex_index].co
            layer.data[li].uv = (co[u_axis] / tile_mm, co[v_axis] / tile_mm)
