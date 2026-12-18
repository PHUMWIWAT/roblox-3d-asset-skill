import sand3d as s3d


def build(w=840, d=560, h=420, band=50, band_t=12):
    body = s3d.group("body", make_box(w, d, h), make_coins(w, d, h, band_t))
    body_bands = s3d.at(make_body_band(d, h, band, band_t), on=s3d.grid(2, 1, w - 3 * band))
    lock = s3d.at(make_lock(band * 2, band_t), y=-d / 2 - band_t / 2, z=h - band * 2.4)
    hinge = s3d.local(body, 0, d / 2, h)
    lid = s3d.at(make_lid(w, d, band, band_t), on=hinge)
    s3d.joint("lid_hinge", lid, hinge, axis="-X", range=(0, 110))
    return s3d.assembly("chest", body, body_bands, lock, lid)


def make_box(w, d, h, wall=40):
    box = s3d.shell(s3d.box("box", w, d, h), wall, open="top")
    s3d.chamfer(box, wall / 4, edges="bottom")
    s3d.material(box, "oak", color="#9a5b2e")
    return box


def make_coins(w, d, h, inset, coin_d=90, coin_t=14, count=14):
    pile = s3d.dome("coin_pile", d * 0.8, h / 3)
    pile = s3d.at(pile, scale=(w / d, 1, 1), z=h * 0.8)
    s3d.material(pile, "brass", color="#ffc93c", emission=0.6)
    with s3d.facets(12):
        coin = s3d.cylinder("coin", coin_d, coin_t)
    s3d.material(coin, "brass", color="#ffd75e", emission=0.6)
    coins = s3d.at(coin, on=s3d.scatter(count, pile, seed=3))
    return s3d.group("coins", pile, *coins)


def make_body_band(d, h, band, t):
    strap = s3d.box("body_band", band, d + 2 * t, h + t)
    s3d.material(strap, "painted_metal", color="#3b3f46", metallic=0.8)
    return strap


def make_lock(size, t):
    plate = s3d.box("lock_plate", size, t, size * 1.2)
    s3d.chamfer(plate, t / 3)
    s3d.material(plate, "brass", color="#f2b632", metallic=1)
    with s3d.facets(12):
        keyhole = s3d.cylinder("keyhole", size / 4, t / 2)
    s3d.material(keyhole, "painted_metal", color="#1d1a17")
    keyhole = s3d.at(keyhole, on=s3d.bbox(plate, "-Y"), y=-size * 0.15)
    return s3d.group("lock", plate, keyhole)


def make_lid(w, d, band, t):
    shell = s3d.at(half_drum("lid_shell", d, w), y=-d / 2)
    s3d.material(shell, "oak", color="#a8663a")
    strap = half_drum("lid_band", d + 2 * t, band)
    s3d.material(strap, "painted_metal", color="#3b3f46", metallic=0.8)
    straps = s3d.at(strap, on=s3d.grid(2, 1, w - 3 * band), y=-d / 2)
    hasp = s3d.at(s3d.box("hasp", band, t, band * 1.6), y=-d - t * 1.5, z=-band)
    s3d.material(hasp, "brass", color="#f2b632", metallic=1)
    return s3d.group("lid", shell, *straps, hasp)


def half_drum(name, d, length):
    outline = s3d.poly([s3d.arc(r=d / 2, start=0, end=180)])
    return s3d.at(s3d.extrude(name, outline, length, both=True), rx=90, rz=90)
