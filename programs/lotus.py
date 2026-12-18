import sand3d as s3d

# petal count, ring radius, spin, length, colour, emission, share of the bloom angle
TIERS = [(10, 70, 0, 330, "#f27fb8", 1.0, 1.25), (8, 52, 20, 290, "#f7a3cb", 1.1, 1.0),
         (6, 34, 42, 245, "#fbc8df", 1.1, 0.7)]
PAD_GREENS = ["#3f8f3a", "#4f9f45"]


def build(pond_d=1500, pond_h=70, seed=0):
    pond = make_pond(pond_d, pond_h, seed)
    water = s3d.local(pond, 0, 0, pond_h)
    pads = make_pads(water, pond_d, seed + 1)
    bloom_at = s3d.local(pond, 0, 0, pond_h + 20)
    center = s3d.at(make_center(seed + 2), on=bloom_at)
    petals = make_bloom(bloom_at)
    bud = s3d.at(make_bud(), on=s3d.local(pond, pond_d * 0.24, -pond_d * 0.2, pond_h))
    return s3d.assembly("lotus", pond, *pads, center, *petals, bud)


def make_pond(d, h, seed, rim=110):
    with s3d.facets(64, smooth=True):
        water = s3d.cylinder("pond", d, h)
    s3d.material(water, "water", color="#2f7f95", transmission=0, roughness=0.15)
    with s3d.facets(32, smooth=True):
        stones = s3d.at(s3d.torus("pond_rim", d + rim * 0.4, rim), z=h * 0.6)
    s3d.displace(stones, rim * 0.18, rim * 0.9, seed=seed + 4, step=rim * 0.5)
    s3d.smooth(stones, 180)
    s3d.material(stones, "rock", color="#7d7b74")
    return s3d.group("pond_group", water, stones)


def make_pads(water, pond_d, seed):
    # x, y, diameter, turn
    specs = [(0, 0, 760, 20), (-pond_d * 0.27, pond_d * 0.12, 420, 140), (pond_d * 0.2, pond_d * 0.24, 360, 250),
             (-pond_d * 0.12, -pond_d * 0.3, 330, 300), (pond_d * 0.32, -pond_d * 0.02, 280, 80)]
    pads = []
    for k, (x, y, d, turn) in enumerate(specs):
        pad = make_pad(f"lily_pad_{k}", d, PAD_GREENS[k % 2], seed + k)
        pads.append(s3d.at(pad, on=water.move(x=x, y=y, z=2).turn(rz=turn)))
    return pads


def make_pad(name, d, color, seed, sectors=16, depth=26, thick=5):
    rim = s3d.ring(sectors, d / 2)
    sizes = s3d.vary(1, 0.06, sectors, seed=seed)
    lifts = s3d.vary(depth, depth * 0.5, sectors, seed=seed + 1)
    outer, middle = [], []
    for k, (f, scale, lift) in enumerate(zip(rim, sizes, lifts)):
        x, y = f.origin.x * scale, f.origin.y * scale
        outer.append((x, y, lift + (depth * 0.3 if k % 2 else 0)))
        middle.append((x * 0.58, y * 0.58, depth * 0.6 + (depth * 0.3 if k % 2 else 0)))
    facets = []
    # The last sector is left open: that gap is the pad's notch.
    for k in range(sectors - 1):
        j = k + 1
        for tri in ([(0, 0, depth * 0.4), middle[k], middle[j]], [middle[k], outer[k], outer[j]],
                    [middle[k], outer[j], middle[j]]):
            facets.append(s3d.hull(f"{name}_facet", tri + [(x, y, z - thick) for x, y, z in tri]))
    pad = s3d.merge(*facets)
    s3d.material(pad, "leaf", color=color, roughness=0.7)
    return pad


def make_petal(name, length, color, emission, width=None, thick=7, cup=0.22):
    width = width or length * 0.52
    reach = length * cup
    petal = s3d.loft(name, s3d.station(0, thick / 2, width * 0.14),
                     s3d.station(length * 0.15, thick, width * 0.66, x=reach * 0.35),
                     s3d.station(length * 0.45, thick, width, x=reach * 0.8),
                     s3d.station(length * 0.78, thick * 0.7, width * 0.62, x=reach),
                     s3d.station(length, 0, 0, x=reach * 0.8), tip="sharp")
    s3d.material(petal, "plastic", color=color, emission=emission, roughness=0.6)
    return petal


def make_bloom(at):
    petals, lead = [], None
    for t, (count, radius, spin, length, color, emission, share) in enumerate(TIERS):
        sites = s3d.ring(count, radius, start=spin, on=at).jitter(rz=4, seed=t)
        sizes = s3d.vary(1, 0.08, count, seed=10 + t)
        with s3d.facets(16, smooth=True):
            petal = make_petal(f"petal_{t}", length, color, emission)
        copies = s3d.at(petal, on=sites, scale=list(sizes), ry=6)
        for i, (p, site) in enumerate(zip(copies, sites)):
            hinge = site.turn(rx=-90)
            if lead is None:
                lead = "bloom"
                s3d.joint(lead, p, hinge, axis="normal", range=(0, 60))
            else:
                s3d.joint(f"petal_{t}_{i}_open", p, hinge, axis="normal", follows=lead, ratio=share / 1.25)
        petals.extend(copies)
    return petals


def make_center(seed, d=120, h=55):
    pod = s3d.extrude("seed_pod", s3d.polygon(12, d * 0.8), h, taper=-12)
    s3d.material(pod, "plastic", color="#ffc93d", emission=5)
    face = s3d.at(s3d.extrude("seed_face", s3d.polygon(12, d), 4), z=h)
    s3d.material(face, "plastic", color="#ffe27a", emission=6)
    with s3d.facets(8, smooth=True):
        dimple = s3d.sphere("seed", d * 0.12)
    s3d.material(dimple, "plastic", color="#c89422", emission=3)
    seeds = s3d.merge(*s3d.at(dimple, on=s3d.ring(7, d * 0.28), z=h + 3))
    with s3d.facets(6, smooth=True):
        stamen = s3d.wire("stamen", s3d.spline([(0, 0, 0), (6, 0, h * 0.5), (14, 0, h * 0.85)]), 6)
    s3d.material(stamen, "plastic", color="#fff1a8", emission=8)
    stamens = s3d.merge(*s3d.at(stamen, on=s3d.ring(22, d * 0.48).jitter(rz=6, seed=seed), z=h * 0.3))
    return s3d.group("flower_center", pod, face, seeds, stamens)


def make_bud(h=260, length=200):
    path = s3d.spline([(0, 0, 0), (20, -10, h * 0.5), (0, 0, h)])
    with s3d.facets(10, smooth=True):
        stem = s3d.wire("bud_stem", path, 18)
    s3d.material(stem, "leaf", color="#4a8a3c", roughness=0.8)
    top = s3d.along(path, count=2)[-1]
    with s3d.facets(14, smooth=True):
        petal = make_petal("bud_petal", length, "#f27fb8", 1.2, width=length * 0.6, cup=0.08)
    closed = s3d.at(petal, on=s3d.ring(5, 22, on=top), ry=12)
    return s3d.group("lotus_bud", stem, *closed)
