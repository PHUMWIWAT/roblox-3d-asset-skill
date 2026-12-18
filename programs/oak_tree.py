import sand3d as s3d

GOLDEN = 137.508
LEAF_GREENS = ["#3f7d30", "#559a3c", "#74ad48"]
BARK = "#6b4a32"


def build(trunk_d=300, trunk_h=1250, lean=90, ground_d=2300, seed=0):
    ground = make_ground(ground_d, seed)
    base = s3d.local(ground, 0, 0, ground_d / 45)
    roots = s3d.at(make_roots(trunk_d, seed + 1), on=base)
    trunk = s3d.at(make_trunk(trunk_d, trunk_h, lean), on=base)
    s3d.joint("trunk_sway", trunk, base, axis="+X", range=(-5, 5))
    fork = s3d.local(trunk, lean, 0, trunk_h)
    canopy = s3d.at(make_canopy(seed + 2), on=fork)
    s3d.joint("canopy_sway", canopy, fork, axis="+X", follows="trunk_sway", ratio=0.8)
    return s3d.assembly("oak_tree", ground, roots, trunk, canopy)


def make_ground(d, seed):
    with s3d.facets(48, smooth=True):
        mound = s3d.sphere("ground", d)
    mound = s3d.at(mound, scale=(1, 1, 0.06), z=-d * 0.02)
    s3d.displace(mound, d * 0.008, d * 0.2, seed=seed)
    s3d.smooth(mound, 180)
    s3d.material(mound, "grass", color="#5f9a3e")
    with s3d.facets(14, smooth=True):
        stone = s3d.sphere("stone", d / 9)
    s3d.displace(stone, d / 70, d / 25, seed=seed + 1)
    s3d.smooth(stone, 180)
    s3d.material(stone, "rock", color="#8a8a86")
    stones = s3d.at(stone, on=s3d.ring(3, d * 0.36, start=40, angle=200), z=d / 140,
                    scale=[(1.2, 1, 0.6), (0.8, 0.9, 0.5), (1, 0.7, 0.55)])
    sites = [f for f in s3d.scatter(160, mound, seed=seed + 2) if f.normal.z > 0.6]
    grass = s3d.tufts("grass", sites, height=120, width=22, blades=4, lean=25, seed=seed + 3)
    s3d.material(grass, "grass", color="#79b84f")
    return s3d.group("ground_patch", mound, *stones, grass)


def make_roots(d, seed, count=6, spread=480):
    sites = s3d.ring(count, d * 0.2).jitter(rz=14, seed=seed)
    lengths = s3d.vary(spread, spread * 0.2, count, seed=seed + 1)
    roots = []
    with s3d.facets(10, smooth=True):
        for site, length in zip(sites, lengths):
            p = site.origin
            radial = s3d.Frame((p.x, p.y, 0), normal=(p.x, p.y, 0), up=(0, 0, 1))
            root = s3d.loft("root", s3d.station(0, d * 0.45, d * 0.5),
                            s3d.station(length * 0.5, d * 0.25, d * 0.22, y=-d * 0.12),
                            s3d.station(length, 24, 24, y=-d * 0.3))
            roots.append(s3d.at(root, on=radial.move(y=d * 0.28)))
    roots = s3d.merge(*roots)
    s3d.material(roots, "bark", color=BARK, roughness=0.95)
    return roots


def make_trunk(d, h, lean):
    path = s3d.spline([(0, 0, 0), (-lean * 0.4, 20, h * 0.4), (lean, 0, h)])
    with s3d.facets(16, smooth=True):
        trunk = s3d.wire("trunk", path, [(0, d * 1.4), (0.15, d), (1, d * 0.62)])
    s3d.material(trunk, "bark", color=BARK, roughness=0.95)
    return trunk


def make_canopy(seed, limb_len=850, branch_len=540, twig_len=300):
    lifts = s3d.vary(0.92, 0.12, 5, seed=seed)
    limb_lens = s3d.vary(limb_len, limb_len * 0.1, 5, seed=seed + 1)
    reaches = iter(s3d.vary(branch_len, branch_len * 0.12, 15, seed=seed + 2))
    twig_lens = iter(s3d.vary(twig_len, twig_len * 0.15, 45, seed=seed + 3))
    limbs, branches, twigs, leaf_sites = [], [], [], []
    for i, site in enumerate(s3d.ring(5, 80, start=12).jitter(rz=10, seed=seed)):
        p = site.origin
        aim = s3d.Frame((p.x, p.y, 0), normal=(p.x / 80, p.y / 80, lifts[i]), up=(0, 0, 1))
        length = limb_lens[i]
        limb = s3d.spline([aim.point(0, 0, 0), aim.point(0, 40, length * 0.45),
                           aim.point(60, 70, length * 0.8), aim.point(80, 140, length)])
        limbs.append(limb)
        for j, fork in enumerate(s3d.along(limb, count=3, span=(0.4, 0.97))):
            f = fork.turn(rz=(-65, 65, 0)[j], ry=(48, 42, 15)[j])
            reach = next(reaches)
            branch = s3d.spline([f.point(0, 0, 0), f.point(0, 25, reach * 0.5), f.point(50, 50, reach)])
            branches.append(branch)
            leaf_sites.extend(s3d.along(branch, count=5, spin=GOLDEN, span=(0.3, 1)).turn(ry=60))
            for q, ts in enumerate(s3d.along(branch, count=3, span=(0.3, 0.95))):
                tf = ts.turn(rz=(-95, 90, 0)[q], ry=(60, 58, 12)[q])
                size = next(twig_lens)
                twig = s3d.spline([tf.point(0, 0, 0), tf.point(0, 0, size * 0.5), tf.point(30, 20, size)])
                twigs.append(twig)
                spread = s3d.along(twig, count=8, spin=GOLDEN, span=(0.15, 1)).turn(ry=62)
                leaf_sites.extend(spread.jitter(rx=12, ry=12, rz=20, seed=seed + i * 31 + j * 7 + q))
    leader = s3d.spline([(0, 0, 0), (-60, 40, 500), (0, 60, 980)])
    limbs.append(leader)
    for fork in s3d.along(leader, count=4, spin=GOLDEN, span=(0.5, 0.98)):
        f = fork.turn(ry=50)
        branch = s3d.spline([f.point(0, 0, 0), f.point(30, 0, branch_len * 0.5), f.point(50, 50, branch_len * 0.9)])
        branches.append(branch)
        leaf_sites.extend(s3d.along(branch, count=12, spin=GOLDEN, span=(0.25, 1)).turn(ry=62))

    with s3d.facets(8, smooth=True):
        wood = [s3d.wire("limb", p, [(0, 110), (0.5, 48), (1, 28)]) for p in limbs]
    with s3d.facets(6, smooth=True):
        wood += [s3d.wire("branch", p, [(0, 42), (0.7, 24), (1, 10)]) for p in branches]
    with s3d.facets(4, smooth=True):
        wood += [s3d.wire("twig", p, [(0, 20), (1, 6)]) for p in twigs]
    wood = s3d.merge(*wood)
    s3d.material(wood, "bark", color=BARK, roughness=0.95)

    sites = list(leaf_sites)
    sizes = s3d.vary(1, 0.2, len(sites), seed=seed + 5)
    clumps = []
    for k, color in enumerate(LEAF_GREENS):
        leaf = make_leaf(f"leaves_{k}", color)
        copies = s3d.at(leaf, on=s3d.Frames(sites[k::3]), scale=list(sizes[k::3]))
        clumps.append(s3d.merge(*copies))
    return s3d.group("canopy", wood, *clumps)


def make_leaf(name, color, length=260, width=170, thick=6, petiole=30):
    half = [(0.06, 0), (0.3, 0.1), (0.22, 0.22), (0.45, 0.34), (0.3, 0.46),
            (0.5, 0.6), (0.3, 0.72), (0.36, 0.86), (0, 1)]
    right = [(width * x, length * y) for x, y in half]
    left = [(-x, y) for x, y in reversed(right[:-1])]
    blade = s3d.extrude(name, s3d.poly(right + left), thick)
    blade = s3d.at(blade, rx=90, y=thick / 2, z=petiole)
    s3d.material(blade, "leaf", color=color, roughness=0.85)
    return blade
