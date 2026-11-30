"""T09: 100 kW steel flywheel in a vacuum housing, magnetic bearings, PM motor-generator (mm).
Section view: the quarter x > 0, y < 0 is removed from every part."""

import math

import cadquery as cq
from cadkit import comp, cyl, fuse, hex_head, place

parts = {}
anchors = {}
CUTBOX = cq.Solid.makeBox(2000, 2000, 3000, cq.Vector(0, -2000, -500))


def sec(shape):
    return shape.cut(CUTBOX)


Z0 = 120  # housing bottom
ZR = 470  # rotor mid-plane
RO = 280  # rotor radius (230 kg, 120 mm thick)

# ---------------------------------------------------------------- base frame
base = fuse(
    cq.Workplane("XY")
    .box(1200, 1200, 40)
    .edges("|Z")
    .fillet(60)
    .val()
    .translate(cq.Vector(0, 0, 20)),
    cyl(470, 80, (0, 0, 40)),
)
for sx in (-1, 1):
    for sy in (-1, 1):
        base = base.fuse(hex_head(36, 20, (sx * 520, sy * 520, 40)))
parts["base"] = (sec(base), "#4b5057")

# ---------------------------------------------------------------- vacuum housing with bolted cover
shell = cyl(440, 900, (0, 0, Z0)).cut(cyl(415, 900, (0, 0, Z0 + 25)))
shell = shell.fuse(cyl(490, 30, (0, 0, Z0 + 870)))
for k in range(10):  # stiffening ribs
    a = 2 * math.pi * k / 10 + 0.15
    shell = shell.fuse(
        cq.Workplane("XY")
        .box(16, 60, 820)
        .val()
        .translate(cq.Vector(470 * math.cos(a), 470 * math.sin(a), Z0 + 450))
        .rotate(
            cq.Vector(470 * math.cos(a), 470 * math.sin(a), 0),
            cq.Vector(470 * math.cos(a), 470 * math.sin(a), 1),
            math.degrees(a),
        )
    )
cover = cyl(490, 40, (0, 0, Z0 + 900))
for k in range(24):
    a = 2 * math.pi * k / 24
    cover = cover.fuse(hex_head(30, 18, (460 * math.cos(a), 460 * math.sin(a), Z0 + 940)))
for a in (90, 270):  # lifting lugs
    r = math.radians(a)
    lug = (
        cq.Workplane("XZ")
        .center(0, 60)
        .circle(55)
        .extrude(-25)
        .val()
        .cut(cq.Workplane("XZ").center(0, 60).circle(25).extrude(-25).val())
    )
    lug = lug.fuse(
        cq.Workplane("XY").box(110, 25, 60).val().translate(cq.Vector(0, 12.5, 30))
    )
    cover = cover.fuse(
        lug.rotate((0, 0, 0), (0, 0, 1), a).translate(
            cq.Vector(330 * math.cos(r), 330 * math.sin(r), Z0 + 940)
        )
    )
port = fuse(cyl(45, 260, (300, 300, Z0 + 940)), cyl(90, 22, (300, 300, Z0 + 1200)))
feed = fuse(
    cq.Workplane("XY")
    .box(220, 160, 140)
    .edges("|Z")
    .fillet(15)
    .val()
    .translate(cq.Vector(-260, 180, Z0 + 1010)),
    cyl(30, 60, (-260, 260, Z0 + 1010), (0, 1, 0)),
    cyl(30, 60, (-200, 260, Z0 + 1010), (0, 1, 0)),
)
parts["housing"] = (sec(shell), "#b8bec5")
parts["cover"] = (sec(fuse(cover, port)), "#9aa0a8")
parts["feedthrough"] = (feed, "#3a3d42")
anchors["housing"] = (-300, -340, Z0 + 600)
anchors["vacuum"] = (300, 300, Z0 + 1150)

# ---------------------------------------------------------------- rotor: disc, hub, shaft
disc = fuse(cyl(RO, 120, (0, 0, ZR - 60)), cyl(150, 200, (0, 0, ZR - 100)))
for r in (240, 200):  # turned grooves on the faces
    disc = disc.cut(cyl(r, 6, (0, 0, ZR + 56)).cut(cyl(r - 8, 6, (0, 0, ZR + 56))))
shaft = cyl(42, 900, (0, 0, ZR - 340))
parts["rotor"] = (sec(disc), "#8c939b")
parts["shaft"] = (sec(shaft), "#c4c9cf")
anchors["rotor"] = (-200, -200, ZR + 60)

# ---------------------------------------------------------------- PM motor-generator above the rotor
ZM = ZR + 200
pm_rotor = cyl(95, 150, (0, 0, ZM))
stator = cyl(220, 150, (0, 0, ZM)).cut(cyl(105, 150, (0, 0, ZM)))
for k in range(24):  # slots
    a = 2 * math.pi * k / 24
    stator = stator.cut(
        cq.Workplane("XY")
        .box(30, 14, 150)
        .val()
        .translate(cq.Vector(118 * math.cos(a), 118 * math.sin(a), ZM + 75))
        .rotate(
            cq.Vector(118 * math.cos(a), 118 * math.sin(a), 0),
            cq.Vector(118 * math.cos(a), 118 * math.sin(a), 1),
            math.degrees(a),
        )
    )
ends = comp(
    place(cq.Solid.makeTorus(150, 28), (0, 0, ZM - 18)),
    place(cq.Solid.makeTorus(150, 28), (0, 0, ZM + 168)),
)
spider = cyl(415, 20, (0, 0, ZM + 190)).cut(cyl(200, 20, (0, 0, ZM + 190)))
for k in range(6):
    a = 2 * math.pi * k / 6
    spider = spider.cut(cyl(60, 20, (310 * math.cos(a), 310 * math.sin(a), ZM + 190)))
parts["pm_rotor"] = (sec(pm_rotor), "#3a3d42")
parts["stator"] = (sec(stator), "#5b6067")
parts["windings"] = (sec(ends), "#b5651d")
parts["spider"] = (sec(spider), "#9aa0a8")
anchors["machine"] = (-150, -120, ZM + 170)

# ---------------------------------------------------------------- magnetic bearings, top and bottom, and touchdown bearings
mags = []
for zb in (ZM + 240, ZR - 260):
    st = cyl(150, 70, (0, 0, zb)).cut(cyl(52, 70, (0, 0, zb)))
    for k in range(8):  # pole pieces
        a = 2 * math.pi * k / 8
        st = st.cut(
            cq.Workplane("XY")
            .box(40, 40, 70)
            .val()
            .translate(cq.Vector(105 * math.cos(a), 105 * math.sin(a), zb + 35))
        )
    mags.append(st)
    mags.append(
        cyl(150, 15, (0, 0, zb - 25)).cut(
            cyl(200, 15, (0, 0, zb - 40)).cut(cyl(200, 15, (0, 0, zb - 25)))
        )
    )
thrust = cyl(120, 20, (0, 0, ZR - 170))
td = [
    cyl(70, 30, (0, 0, ZR + 520)).cut(cyl(44, 30, (0, 0, ZR + 520))),
    cyl(70, 30, (0, 0, ZR - 340)).cut(cyl(44, 30, (0, 0, ZR - 340))),
]
mounts = [cyl(415, 20, (0, 0, ZR - 280)).cut(cyl(150, 20, (0, 0, ZR - 280)))]
parts["mag_bearings"] = (sec(comp(mags, thrust)), "#2f5d8a")
parts["touchdown"] = (sec(comp(td)), "#e0b21a")
parts["mounts"] = (sec(comp(mounts)), "#9aa0a8")
anchors["bearing"] = (-60, -120, ZM + 300)
anchors["touchdown"] = (-50, -50, ZR + 500)

anchors.update(
    {
        "shaft": (21, 0, ZR - 150),
        "machine": (-207, -75, ZM + 75),
        "winding": (-51, -141, ZM + 196),
        "bearing": (-141, -51, ZR - 220),
        "touchdown": (57, 0, ZR + 535),
        "housing": (-413, -150, Z0 + 500),
        "feed": (-260, 100, Z0 + 1080),
    }
)
