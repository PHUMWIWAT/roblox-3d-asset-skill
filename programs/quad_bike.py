import sand3d as s3d


def build(wheel_d=560, tyre_w=260, wheelbase=1300, track=920, deck_z=600):
    frame = make_frame(wheelbase, track, wheel_d, deck_z)
    axle_y = wheelbase / 2

    left_f = s3d.local(frame, -track / 2, -axle_y, wheel_d / 2)
    front_left = s3d.at(make_front_wheel("front_left", wheel_d, tyre_w), on=left_f)
    s3d.joint("front_left_steer", front_left, left_f, axis="+Z", range=(-30, 30))
    right_f = s3d.local(frame, track / 2, -axle_y, wheel_d / 2)
    front_right = s3d.at(make_front_wheel("front_right", wheel_d, tyre_w), on=right_f)
    s3d.joint("front_right_steer", front_right, right_f, axis="+Z", follows="front_left_steer")

    rear_f = s3d.local(frame, -track / 2, axle_y, wheel_d / 2, ry=90)
    rear_left = s3d.at(make_wheel("rear_left_wheel", wheel_d, tyre_w), on=rear_f)
    s3d.joint("rear_left_spin", rear_left, rear_f, kind="continuous", axis="normal")
    rear_right = s3d.transform(
        s3d.copy(rear_left, name={"rear_left_wheel": "rear_right_wheel", "rear_left_spin": "rear_right_spin"}),
        mirror="x",
    )

    bar_f = s3d.local(frame, 0, -axle_y * 0.45, deck_z + wheel_d * 0.6)
    handlebar = s3d.at(make_handlebar(track * 0.8), on=bar_f)
    s3d.joint("handlebar_steer", handlebar, bar_f, axis="+Z", follows="front_left_steer")
    return s3d.assembly("quad_bike", frame, front_left, front_right, rear_left, rear_right, handlebar)


def make_frame(wheelbase, track, wheel_d, deck_z):
    chassis = s3d.at(s3d.box("chassis", track * 0.6, wheelbase * 1.15, wheel_d / 4), z=wheel_d / 2)
    s3d.material(chassis, "painted_metal", color="#5b6168")
    hood = s3d.at(make_body_shell(track * 0.62, wheelbase * 0.9, deck_z - wheel_d * 0.7), z=wheel_d * 0.7)
    fender = make_fender(track + wheel_d / 2, wheel_d * 1.15, wheel_d / 6)
    fenders = s3d.at(fender, on=s3d.grid(1, 2, 0, wheelbase), z=deck_z)
    seat = s3d.at(make_seat(track * 0.45, wheelbase * 0.5), y=wheelbase * 0.18, z=deck_z + wheel_d / 12)
    rack = make_rack(track * 0.95, wheel_d * 0.8)
    racks = s3d.at(rack, on=s3d.grid(1, 2, 0, wheelbase * 1.06), z=deck_z + wheel_d / 6 + 40)
    lamp = make_headlight(wheel_d / 5)
    lamps = s3d.at(lamp, on=s3d.grid(2, 1, track * 0.55), y=-wheelbase / 2 - wheel_d * 0.575, z=deck_z + wheel_d / 12)
    steps = s3d.at(make_footrest(wheelbase * 0.45), on=s3d.grid(2, 1, track * 0.7), z=wheel_d * 0.55)
    return s3d.group("frame", chassis, hood, *fenders, seat, *racks, *lamps, *steps)


def make_body_shell(w, d, h):
    shell = s3d.box("body_shell", w, d, h)
    s3d.chamfer(shell, h / 3, edges="top")
    s3d.material(shell, "glossy_plastic", color="#d7322b")
    return shell


def make_fender(w, d, h):
    fender = s3d.box("fender", w, d, h)
    s3d.chamfer(fender, h * 0.6, edges="top")
    s3d.material(fender, "glossy_plastic", color="#d7322b")
    return fender


def make_seat(w, d, h=140):
    seat = s3d.box("seat", w, d, h)
    s3d.fillet(seat, h / 3, edges="top")
    s3d.material(seat, "leather", color="#1e1f22")
    return seat


def make_rack(w, d, tube=30):
    path = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0)]
    with s3d.facets(8):
        loop = s3d.wire("rack", path, tube, closed=True, fillet=tube * 2)
        bar = s3d.at(s3d.cylinder("rack_bar", tube * 0.8, d), rx=90, y=d / 2)
    s3d.material(loop, "painted_metal", color="#5b6168")
    s3d.material(bar, "painted_metal", color="#5b6168")
    bars = s3d.at(bar, on=s3d.grid(3, 1, w / 3))
    return s3d.merge(loop, *bars)


def make_headlight(d):
    with s3d.facets(16):
        lens = s3d.at(s3d.cylinder("headlight", d, d / 4), rx=90)
    s3d.material(lens, "light", color="#fff6d8", emission=3)
    return lens


def make_footrest(length, w=160, t=30):
    plate = s3d.box("footrest", w, length, t)
    s3d.material(plate, "painted_metal", color="#5b6168")
    return plate


def make_front_wheel(side, wheel_d, tyre_w):
    knuckle = s3d.box(f"{side}_knuckle", tyre_w / 3, tyre_w / 3, tyre_w / 3)
    s3d.material(knuckle, "painted_metal", color="#5b6168")
    knuckle = s3d.at(knuckle, z=-tyre_w / 6)
    spin_f = s3d.local(knuckle, 0, 0, tyre_w / 6, ry=90)
    wheel = s3d.at(make_wheel(f"{side}_wheel", wheel_d, tyre_w), on=spin_f)
    s3d.joint(f"{side}_spin", wheel, spin_f, kind="continuous", axis="normal")
    return s3d.group(f"{side}_knuckle_group", knuckle, wheel)


def make_wheel(name, d, w, lugs=14):
    with s3d.facets(24):
        tyre = s3d.extrude(f"{name}_tyre", s3d.circle(d * 0.94), w, both=True)
    s3d.chamfer(tyre, w / 6, edges="top bottom")
    s3d.material(tyre, "rubber", color="#1e1f22")
    lug = s3d.box("lug", d * 0.05, d * 0.1, w * 0.8)
    s3d.material(lug, "rubber", color="#1e1f22")
    tread = s3d.merge(tyre, *s3d.at(lug, on=s3d.ring(lugs, d * 0.47), z=-w * 0.4))
    with s3d.facets(16):
        rim = s3d.extrude(f"{name}_rim", s3d.circle(d * 0.55), w * 1.04, both=True)
        cap = s3d.extrude(f"{name}_cap", s3d.circle(d * 0.2), w * 1.12, both=True)
    s3d.material(rim, "aluminium", color="#b9bec4")
    s3d.material(cap, "painted_metal", color="#d7322b")
    return s3d.group(name, tread, rim, cap)


def make_handlebar(w, grip=200, tube=36):
    path = [(-w / 2, 60, 80), (-w / 2 + 120, 0, 40), (w / 2 - 120, 0, 40), (w / 2, 60, 80)]
    with s3d.facets(8):
        bar = s3d.wire("handlebar", path, tube, fillet=tube * 2)
        column = s3d.at(s3d.cylinder("steering_column", tube * 1.4, 300), z=-260)
        grip_part = s3d.at(s3d.extrude("grip", s3d.circle(tube * 1.5), grip, both=True), ry=90)
    s3d.material(bar, "painted_metal", color="#5b6168")
    s3d.material(column, "painted_metal", color="#5b6168")
    s3d.material(grip_part, "rubber", color="#1e1f22")
    grips = s3d.at(grip_part, on=s3d.grid(2, 1, w + grip - tube * 4), y=60, z=80)
    return s3d.group("handlebar", bar, column, *grips)
