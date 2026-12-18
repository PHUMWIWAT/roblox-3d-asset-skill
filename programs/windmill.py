import math

import sand3d as s3d


def build(base_d=1800, base_h=300, tower_d=1400, top_d=900, tower_h=2400, roof_h=850):
    base = make_base(base_d, base_h)
    tower = s3d.at(make_tower(tower_d, top_d, tower_h), z=base_h)
    roof = s3d.at(make_roof(top_d * 1.25, roof_h), z=base_h + tower_h)
    mill = s3d.group("mill", base, tower, roof)
    shaft_z = base_h + tower_h - top_d / 5
    hub_f = s3d.local(mill, 0, -front_at(tower_d, top_d, tower_h, shaft_z - base_h), shaft_z, rx=90)
    shaft = s3d.at(make_shaft(top_d / 5, top_d / 2), on=hub_f)
    sails = s3d.at(make_sails(tower_h * 0.62, top_d / 5), on=hub_f, z=top_d / 2)
    s3d.joint("sails_spin", sails, hub_f, kind="continuous", axis="normal")
    return s3d.assembly("windmill", mill, shaft, sails)


def front_at(d, d2, h, z):
    r = (d + (d2 - d) * z / h) / 2
    return r * math.cos(math.radians(22.5))


def make_base(d, h):
    with s3d.facets(8):
        base = s3d.cylinder("stone_base", d, h)
    s3d.at(base, rz=22.5)
    s3d.chamfer(base, h / 5, edges="top")
    s3d.material(base, "rock", color="#8d8f94")
    return base


def make_tower(d, d2, h, door_w=380, window=220):
    with s3d.facets(8):
        wall = s3d.cone("tower", d, h, d2=d2)
    s3d.at(wall, rz=22.5)
    s3d.material(wall, "painted_metal", color="#f3eee2", metallic=0)
    lean = math.degrees(math.atan((d - d2) / 2 / h))

    def on_wall(part, z, rx=0):
        return s3d.at(part, y=-front_at(d, d2, h, z), z=z, rx=rx - lean)

    door = on_wall(make_door(door_w, door_w * 1.8), 0, rx=90)
    windows = [on_wall(make_window(f"window_{i}", window), z) for i, z in enumerate((h * 0.45, h * 0.72))]
    return s3d.group("tower_group", wall, door, *windows)


def make_door(w, h, t=60):
    outline = s3d.poly([(-w / 2, 0), (w / 2, 0), (w / 2, h - w / 2), s3d.arc(center=(0, h - w / 2), r=w / 2, start=0, end=180)])
    door = s3d.extrude("door", outline, t, both=True)
    s3d.material(door, "pine", color="#5a3a22")
    return door


def make_window(name, size, t=50):
    pane = s3d.box(name, size, t, size)
    s3d.material(pane, "glass", color="#9fd3f0", transmission=0, roughness=0.1)
    return pane


def make_roof(d, h):
    with s3d.facets(8):
        roof = s3d.cone("roof", d, h)
    s3d.at(roof, rz=22.5)
    s3d.material(roof, "painted_metal", color="#c0392b", metallic=0)
    return roof


def make_shaft(d, length):
    with s3d.facets(12):
        shaft = s3d.cylinder("shaft", d, length)
    s3d.material(shaft, "pine", color="#4a3020")
    return shaft


def make_sails(length, hub_d, spar=70, cloth_w=420, bars=6):
    with s3d.facets(12):
        hub = s3d.cylinder("hub", hub_d * 1.6, spar * 1.5)
    s3d.material(hub, "pine", color="#4a3020")
    arm = s3d.group("arm", make_spar(length, spar), make_cloth(length, cloth_w, spar, bars))
    arms = s3d.at(arm, on=s3d.ring(4, hub_d / 2), z=spar * 0.75)
    return s3d.group("sails", hub, *arms)


def make_spar(length, t):
    spar = s3d.at(s3d.box("spar", length, t, t), x=length / 2)
    s3d.material(spar, "pine", color="#4a3020")
    return spar


def make_cloth(length, w, t, bars):
    start = length * 0.18
    cloth = s3d.at(s3d.box("cloth", length - start, w, t / 4), x=(length + start) / 2, y=w / 2 + t / 2)
    s3d.material(cloth, "fabric", color="#efe3c4")
    rail = s3d.at(s3d.box("rail", length - start, t / 2, t), x=(length + start) / 2, y=w + t / 2)
    bar = s3d.box("bar", t / 2, w, t * 0.8)
    s3d.material(bar, "pine", color="#4a3020")
    s3d.material(rail, "pine", color="#4a3020")
    pitch = (length - start) / (bars - 1)
    slats = s3d.at(bar, on=s3d.grid(bars, 1, pitch), x=(length + start) / 2, y=w / 2 + t / 2)
    return s3d.group("sail_frame", cloth, rail, *slats)
