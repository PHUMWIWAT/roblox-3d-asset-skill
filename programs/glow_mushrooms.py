import sand3d as s3d

CAPS = [("#2fd6e0", "#9ff3f6"), ("#8f6bff", "#d6c8ff")]


def build(rock_d=1000, rock_h=330, seed=0):
    rock = make_rock(rock_d, rock_h, seed)
    grass = make_grass(rock, seed + 1)
    pebbles = make_pebbles(rock, seed + 2)
    # x, y, height, cap diameter, stem bend
    swaying = [(0, 0, 560, 340, 40), (260, 140, 380, 240, -50), (-250, 150, 320, 200, 60), (90, -260, 260, 175, -35)]
    parts, lead = [], "mushroom_0_sway"
    for i, (x, y, h, cap_d, bend) in enumerate(swaying):
        f = ground_frame(rock, x, y, rock_h, sink=h * 0.05)
        shroom = s3d.at(make_mushroom(f"mushroom_{i}", h, cap_d, bend, CAPS[i % 2], seed + 10 + i), on=f)
        axis = "+X" if i % 2 == 0 else "+Y"
        if i == 0:
            s3d.joint(lead, shroom, f, axis=axis, range=(-12, 12))
        else:
            s3d.joint(f"mushroom_{i}_sway", shroom, f, axis=axis, follows=lead, ratio=-1 if i % 2 else 0.8)
        parts.append(shroom)
    babies = [(-120, -150, 150, 110, 25), (330, -90, 130, 95, -20), (-360, -60, 120, 85, 30)]
    for i, (x, y, h, cap_d, bend) in enumerate(babies):
        f = ground_frame(rock, x, y, rock_h, sink=h * 0.08)
        parts.append(s3d.at(make_mushroom(f"baby_{i}", h, cap_d, bend, CAPS[(i + 1) % 2], seed + 20 + i), on=f))
    return s3d.assembly("glow_mushrooms", rock, grass, pebbles, *parts)


def ground_frame(rock, x, y, top, sink):
    hit = s3d.snap(rock, [(x, y, top * 2)], direction="-Z")[0]
    return s3d.local(rock, x, y, hit.origin.z - sink)


def make_rock(d, h, seed):
    with s3d.facets(40, smooth=True):
        rock = s3d.sphere("rock", d)
    rock = s3d.at(rock, scale=(1, 0.85, h / d))
    s3d.displace(rock, d * 0.05, d * 0.35, seed=seed)
    s3d.smooth(rock, 180)
    s3d.material(rock, "moss", color="#4f7a3a")
    return rock


def make_grass(rock, seed, count=110):
    sites = [f for f in s3d.scatter(count, rock, seed=seed) if f.normal.z > 0.35]
    grass = s3d.tufts("grass", sites, height=160, width=24, blades=5, lean=30, seed=seed)
    s3d.material(grass, "grass", color="#6fae4a")
    return grass


def make_pebbles(rock, seed, count=9):
    sites = [f for f in s3d.scatter(40, rock, seed=seed) if f.normal.z > 0.6][:count]
    with s3d.facets(10, smooth=True):
        pebble = s3d.sphere("pebble", 70)
    s3d.displace(pebble, 8, 30, seed=seed)
    s3d.material(pebble, "rock", color="#7e7d78")
    sizes = s3d.vary(1, 0.35, len(sites), seed=seed + 1)
    copies = s3d.at(pebble, on=s3d.Frames(sites), scale=[(s, s * 0.8, s * 0.5) for s in sizes])
    return s3d.merge(*copies)


def make_mushroom(name, h, cap_d, bend, colors, seed):
    cap_color, glow_color = colors
    path = s3d.spline([(0, 0, 0), (bend * 0.5, bend * 0.2, h * 0.5), (bend * 0.2, bend * 0.1, h)])
    r = cap_d * 0.17
    with s3d.facets(20, smooth=True):
        stem = s3d.wire(f"{name}_stem", path, [(0, r * 2.6), (0.18, r * 2.0), (1, r * 1.6)])
    s3d.material(stem, "ceramic", color="#ece3cf", roughness=0.75)
    top = s3d.along(path, count=2)[-1]
    head = s3d.at(make_cap(name, cap_d, cap_color, glow_color, seed), on=top.move(z=-cap_d * 0.04))
    return s3d.group(name, stem, head)


def make_cap(name, cap_d, cap_color, glow_color, seed):
    r, cap_h = cap_d / 2, cap_d * 0.5
    outline = s3d.poly([(0, cap_h * 0.12),
                        s3d.spline([(r * 0.3, cap_h * 0.1), (r * 0.88, 0), (r, cap_h * 0.18),
                                    (r * 0.78, cap_h * 0.72), (0, cap_h)])])
    with s3d.facets(32, smooth=True):
        cap = s3d.revolve(f"{name}_cap", outline)
    s3d.material(cap, "plastic", color=cap_color, emission=2.5)
    gill = s3d.box(f"{name}_gill", r * 0.62, cap_d * 0.012, cap_h * 0.1)
    s3d.material(gill, "plastic", color=glow_color, emission=4)
    gills = s3d.merge(*s3d.at(gill, on=s3d.ring(28, r * 0.52), z=cap_h * 0.06))
    with s3d.facets(12, smooth=True):
        dot = s3d.sphere(f"{name}_spot", cap_d * 0.1)
    s3d.material(dot, "plastic", color="#f4fffd", emission=6)
    sites = [f for f in s3d.scatter(12, cap, seed=seed) if f.normal.z > 0.35]
    sizes = s3d.vary(1, 0.3, len(sites), seed=seed + 1)
    spots = s3d.merge(*s3d.at(dot, on=s3d.Frames(sites), scale=[(s, s, s * 0.4) for s in sizes]))
    return s3d.group(f"{name}_head", cap, gills, spots)
