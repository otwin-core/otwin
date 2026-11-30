"""T03: McPherson front corner, 205/55 R16 wheel, ventilated disc, coil-over strut (mm).
x forward, y inboard (+), z up; wheel centre at (0, 0, RW)."""

import math

import cadquery as cq
from cadkit import comp, cyl, fuse, hex_head, place

parts = {}
anchors = {}

RW = 316  # loaded radius
RR = 203  # rim seat radius (16 in)
TW = 205  # section width


# ---------------------------------------------------------------- tyre with four circumferential grooves
tyre = (
    cq.Workplane("XZ")
    .polyline(
        [
            (RR, -TW / 2 + 12),
            (RR + 18, -TW / 2),
            (RW - 30, -TW / 2),
            (RW, -TW / 2 + 30),
            (RW, TW / 2 - 30),
            (RW - 30, TW / 2),
            (RR + 18, TW / 2),
            (RR, TW / 2 - 12),
        ]
    )
    .close()
    .revolve(360, (0, 0, 0), (0, 1, 0))
)
tyre = tyre.val()
for a in (-62, -22, 22, 62):
    g = (
        cq.Workplane("XZ")
        .polyline([(RW - 9, a - 5), (RW + 2, a - 5), (RW + 2, a + 5), (RW - 9, a + 5)])
        .close()
        .revolve(360, (0, 0, 0), (0, 1, 0))
        .val()
    )
    tyre = tyre.cut(g)
parts["tyre"] = (place(tyre, (0, 0, RW), (0, -1, 0)), "#2c2d30")
anchors["tyre"] = (0, -TW / 2 + 10, RW - 300)

# ---------------------------------------------------------------- alloy wheel: barrel, five spokes, nuts, cap
rim_prof = [
    (RR - 8, -TW / 2 + 4),
    (RR + 14, -TW / 2 + 4),
    (RR + 14, -TW / 2 + 16),
    (RR - 2, -TW / 2 + 22),
    (RR - 2, TW / 2 - 22),
    (RR + 14, TW / 2 - 16),
    (RR + 14, TW / 2 - 4),
    (RR - 8, TW / 2 - 4),
    (RR - 14, TW / 2 - 24),
    (RR - 14, -TW / 2 + 24),
]
barrel = (
    cq.Workplane("XZ").polyline(rim_prof).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
)
face_z = TW / 2 - 64  # spoke disc, outer face at TW/2 - 30 (outboard)
disc = cq.Solid.makeCylinder(RR - 10, 34, cq.Vector(0, 0, face_z))
hubpad = cq.Solid.makeCylinder(78, 40, cq.Vector(0, 0, face_z))
for k in range(10):  # windows between ten split spokes
    a = math.radians(90 + 36 * k + 18)
    win = (
        cq.Workplane("XY")
        .polyline([(96, -15), (188, -44), (188, 44), (96, 15)])
        .close()
        .extrude(60)
        .edges("|Z")
        .fillet(9)
        .val()
        .rotate((0, 0, 0), (0, 0, 1), math.degrees(a))
        .translate(cq.Vector(0, 0, face_z - 10))
    )
    disc = disc.cut(win)
wheel = barrel.fuse(disc).fuse(hubpad)
wheel = wheel.cut(cq.Solid.makeCylinder(30, 80, cq.Vector(0, 0, face_z - 10)))
nuts = []
for k in range(5):
    a = math.radians(90 + 72 * k)
    p = (57 * math.cos(a), 57 * math.sin(a), face_z)
    wheel = wheel.cut(cq.Solid.makeCylinder(13, 60, cq.Vector(p[0], p[1], face_z - 10)))
    nuts.append(hex_head(19, 16, (p[0], p[1], face_z + 34)))
cap = cq.Solid.makeCylinder(31, 10, cq.Vector(0, 0, face_z + 34))
parts["wheel"] = (place(wheel, (0, 0, RW), (0, -1, 0)), "#c9cdd3")
parts["nuts"] = (place(comp(nuts, cap), (0, 0, RW), (0, -1, 0)), "#7a7f86")
anchors["wheel"] = (120, -(TW / 2 - 30), RW + 120)

# ---------------------------------------------------------------- ventilated disc and caliper (behind the spokes)
DY = 30  # disc mid-plane, inboard of the wheel centre
dsc = cyl(140, 26, (0, DY - 13, RW), (0, 1, 0)).cut(
    cyl(80, 40, (0, DY - 20, RW), (0, 1, 0))
)
hat = cyl(82, 46, (0, DY - 60, RW), (0, 1, 0)).cut(
    cyl(70, 40, (0, DY - 56, RW), (0, 1, 0))
)
parts["disc"] = (fuse(dsc, hat), "#9ea2a8")
ca = math.radians(150)  # caliper at the rear, above the axle
cx, cz = 120 * math.cos(ca), RW + 120 * math.sin(ca)
cal = (
    cq.Workplane("XY")
    .box(150, 90, 80)
    .edges()
    .fillet(12)
    .val()
    .rotate((0, 0, 0), (0, 1, 0), -(90 - math.degrees(ca)) + 90)
    .translate(cq.Vector(cx, DY, cz))
)
parts["caliper"] = (cal, "#a8322d")

# ---------------------------------------------------------------- knuckle, hub
KN = 95  # knuckle plane, inboard
knuckle = (
    cq.Workplane("XZ")
    .polyline(
        [
            (-70, RW - 180),
            (70, RW - 180),
            (90, RW - 40),
            (60, RW + 80),
            (40, RW + 170),
            (-40, RW + 170),
            (-60, RW + 80),
            (-90, RW - 40),
        ]
    )
    .close()
    .extrude(-40)
    .val()
    .translate(cq.Vector(0, KN, 0))
)
knuckle = knuckle.fuse(cyl(70, 70, (0, KN - 30, RW), (0, 1, 0)))
arm = (
    cq.Workplane("XZ")
    .polyline([(-60, RW - 20), (-200, RW - 60), (-200, RW - 90), (-60, RW - 80)])
    .close()
    .extrude(-30)
    .val()
    .translate(cq.Vector(0, KN + 5, 0))
)
knuckle = knuckle.fuse(arm)
parts["knuckle"] = (knuckle, "#8a8f96")

# ---------------------------------------------------------------- strut: damper, spring seats, coil spring, top mount
TILT = 10  # kingpin inclination, top inboard
base = (0, KN + 60, RW + 120)


def strut_part(shape):
    return shape.rotate(cq.Vector(*base), cq.Vector(base[0] + 1, base[1], base[2]), -TILT)


clamp = fuse(
    cyl(40, 110, (0, base[1], base[2]), (0, 0, 1)),
    cq.Workplane("XY")
    .box(30, 60, 110)
    .val()
    .translate(cq.Vector(0, base[1] - 40, base[2] + 55)),
)
for dz in (25, 85):
    clamp = clamp.fuse(hex_head(19, 12, (16, base[1] - 70, base[2] + dz), (1, 0, 0)))
tube = cyl(32, 330, (0, base[1], base[2]), (0, 0, 1))
seat_lo = fuse(
    cyl(92, 6, (0, base[1], base[2] + 300), (0, 0, 1)),
    place(cq.Solid.makeCone(38, 92, 26), (0, base[1], base[2] + 274)),
)
rod = cyl(11, 260, (0, base[1], base[2] + 330), (0, 0, 1))
boot = cyl(26, 150, (0, base[1], base[2] + 336), (0, 0, 1))
for k in range(8):  # bellows on the dust boot
    boot = boot.fuse(cyl(30, 6, (0, base[1], base[2] + 344 + k * 17), (0, 0, 1)))
NC, PITCH, RC, RWIRE = 5.2, 60, 82, 9.5
z_s0 = base[2] + 306
helix = cq.Wire.makeHelix(PITCH, NC * PITCH, RC, center=cq.Vector(0, base[1], z_s0))
prof = cq.Wire.makeCircle(RWIRE, cq.Vector(RC, base[1], z_s0), cq.Vector(0, 1, 0))
spring = cq.Solid.sweep(prof, [], helix, isFrenet=True)
z_s1 = z_s0 + NC * PITCH
seat_hi = fuse(
    cyl(96, 8, (0, base[1], z_s1 + 6), (0, 0, 1)),
    cyl(70, 40, (0, base[1], z_s1 + 14), (0, 0, 1)),
)
mount = fuse(
    cyl(82, 16, (0, base[1], z_s1 + 54), (0, 0, 1)),
    cyl(46, 30, (0, base[1], z_s1 + 70), (0, 0, 1)),
    hex_head(22, 14, (0, base[1], z_s1 + 100)),
)
parts["damper"] = (strut_part(comp(clamp, tube, rod, boot)), "#3a3d42")
parts["seats"] = (strut_part(comp(seat_lo, seat_hi, mount)), "#5a5f66")
parts["spring"] = (strut_part(spring), "#c9a227")
ztop = z_s1 + 86


def tilt_point(p):
    v = cq.Vector(*p) - cq.Vector(*base)
    a = math.radians(-TILT)
    y = v.y * math.cos(a) - v.z * math.sin(a)
    z = v.y * math.sin(a) + v.z * math.cos(a)
    return (base[0] + v.x, base[1] + y, base[2] + z)


anchors["spring"] = tilt_point((RC * 0.3, base[1] + RC, z_s0 + 2.75 * PITCH))
anchors["damper"] = tilt_point((-30, base[1] - 25, base[2] + 200))

# ---------------------------------------------------------------- body: strut tower and inner wing (sprung mass)
tp = tilt_point((0, base[1], ztop))
cone = place(cq.Solid.makeCone(135, 100, 120), (tp[0], tp[1] + 10, tp[2] - 120))
cone = cone.cut(place(cq.Solid.makeCone(127, 92, 112), (tp[0], tp[1] + 10, tp[2] - 120)))
skirt = cyl(175, 6, (tp[0], tp[1] + 10, tp[2] - 126)).cut(
    cyl(127, 10, (tp[0], tp[1] + 10, tp[2] - 128))
)
tower = comp(cone, skirt, cyl(104, 8, (tp[0], tp[1] + 10, tp[2])))
for k in range(3):
    a = math.radians(90 + 120 * k)
    tower = comp(
        tower,
        hex_head(
            17, 10, (tp[0] + 62 * math.cos(a), tp[1] + 10 + 62 * math.sin(a), tp[2] + 8)
        ),
    )
for k in range(8):  # spot-weld dimples on the skirt
    a = math.radians(22.5 + 45 * k)
    tower = comp(
        tower,
        cyl(
            6, 2, (tp[0] + 152 * math.cos(a), tp[1] + 10 + 152 * math.sin(a), tp[2] - 120)
        ),
    )
parts["body"] = (tower, "#d4d8dd")
anchors["body"] = (tp[0] + 80, tp[1] + 60, tp[2] - 60)

# ---------------------------------------------------------------- lower control arm, ball joint, bushings, tie rod
BJ = (0, KN + 10, RW - 190)
lca = (
    cq.Workplane("XY")
    .polyline(
        [(-30, BJ[1]), (30, BJ[1]), (260, 470), (260, 520), (-200, 520), (-200, 470)]
    )
    .close()
    .extrude(28)
    .edges("|Z")
    .fillet(10)
    .val()
    .translate(cq.Vector(0, 0, BJ[2] - 14))
)
lca = lca.cut(
    cq.Workplane("XY")
    .polyline([(10, BJ[1] + 70), (180, 470), (-130, 470)])
    .close()
    .extrude(40)
    .edges("|Z")
    .fillet(10)
    .val()
    .translate(cq.Vector(0, 0, BJ[2] - 20))
)
bush = comp(
    cyl(36, 80, (-240, 495, BJ[2]), (1, 0, 0)), cyl(36, 80, (180, 495, BJ[2]), (1, 0, 0))
)
balljoint = comp(
    place(cq.Solid.makeSphere(30), BJ), cyl(26, 40, (BJ[0], BJ[1], BJ[2] + 10), (0, 0, 1))
)
tie = comp(
    cyl(10, 420, (-195, KN + 20, RW - 75), (0, 1, 0)),
    place(cq.Solid.makeSphere(22), (-195, KN + 30, RW - 75)),
    cyl(20, 90, (-195, KN + 230, RW - 75), (0, 1, 0)),
    *[
        cyl(30 if k % 2 else 25, 14, (-195, KN + 320 + k * 14, RW - 75), (0, 1, 0))
        for k in range(10)
    ],
)
parts["arm"] = (comp(lca, bush, balljoint), "#45494f")
parts["tierod"] = (tie, "#6a6f76")
anchors["arm"] = (60, 330, BJ[2] + 14)

# ---------------------------------------------------------------- road with a 50 mm bump
road = cq.Workplane("XY").box(1100, 700, 40).val().translate(cq.Vector(80, 60, -20))
bump = (
    cq.Workplane("XZ")
    .ellipse(140, 50)
    .extrude(-700)
    .val()
    .translate(cq.Vector(420, -290, 0))
)
bump = bump.cut(
    cq.Workplane("XY").box(400, 1000, 100).val().translate(cq.Vector(420, 50, -50))
)
parts["road"] = (fuse(road, bump), "#bfc3c8")
anchors["road"] = (500, -300, 40)

anchors["hub"] = (-20, KN - 20, RW + 60)
anchors["tyre"] = (0, 40, RW + 300)
anchors["tierod"] = (-195, KN + 200, RW - 65)
