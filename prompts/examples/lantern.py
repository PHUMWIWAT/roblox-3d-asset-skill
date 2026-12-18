import sand3d as s3d


def build(w=420, h=700, base_h=60, post=30, cap_h=160, handle_d=180):
    base = make_base(w, base_h)
    posts = s3d.at(make_post(post, h), on=s3d.grid(2, 2, w - post, w - post), z=base_h)
    glass = s3d.at(make_glass(w - 2 * post, h), z=base_h)
    flame = s3d.at(make_flame(w / 4, h / 2), z=base_h + h / 4)
    cap = s3d.at(make_cap(w, cap_h), z=base_h + h)
    handle = s3d.at(make_handle(handle_d), on=s3d.bbox(cap, "+Z"), rx=90)
    s3d.joint("handle_swing", handle, s3d.bbox(cap, "+Z"), axis="+X", range=(-80, 80))
    return s3d.assembly("lantern", base, posts, glass, flame, cap, handle)


def make_base(w, h):
    base = s3d.box("base", w, w, h)
    s3d.chamfer(base, h / 6, edges="top")
    s3d.material(base, "painted_metal", color="#2b2f36")
    return base


def make_post(size, h):
    post = s3d.box("post", size, size, h)
    s3d.material(post, "painted_metal", color="#2b2f36")
    return post


def make_glass(w, h):
    glass = s3d.box("glass", w, w, h)
    s3d.material(glass, "glass")
    return glass


def make_flame(d, h):
    with s3d.facets(16):
        flame = s3d.cone("flame", d, h, d2=d / 4)
    s3d.material(flame, "light", color="#ffb347")
    return flame


def make_cap(w, h):
    corners = [(x, y, 0) for x in (-w / 2, w / 2) for y in (-w / 2, w / 2)]
    cap = s3d.hull("cap", corners + [(0, 0, h)])
    s3d.material(cap, "painted_metal", color="#2b2f36")
    return cap


def make_handle(d):
    with s3d.facets(24):
        handle = s3d.torus("handle", d, d / 10)
    s3d.material(handle, "brushed_steel")
    return handle
