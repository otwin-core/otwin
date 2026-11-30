"""T04: 2 MW geared wind turbine nacelle, cover cut away (mm). x downwind along the shaft, z up."""

import math

import cadquery as cq
from cadkit import box, bx, comp, cyl, fuse, hex_head, place

parts = {}
anchors = {}

AX = 1900  # shaft axis height above the yaw bearing

# ---------------------------------------------------------------- tower top and yaw system
tower = fuse(cyl(1600, 2400, (1200, 0, -2400)), cyl(1750, 90, (1200, 0, -90)))
tower = tower.cut(cyl(1560, 2500, (1200, 0, -2450)))
parts["tower"] = (tower, "#e9ebee")
yaw_ring = cyl(1700, 160, (1200, 0, 0)).cut(cyl(1450, 200, (1200, 0, -20)))
for k in range(36):  # ring gear teeth (outer)
    a = 2 * math.pi * k / 36
    yaw_ring = yaw_ring.fuse(
        box(60, 40, 120, (1200 + 1720 * math.cos(a), 1720 * math.sin(a), 80)).rotate(
            cq.Vector(1200 + 1720 * math.cos(a), 1720 * math.sin(a), 0),
            cq.Vector(1200 + 1720 * math.cos(a), 1720 * math.sin(a), 1),
            math.degrees(a),
        )
    )
parts["yaw_ring"] = (yaw_ring, "#8a8f96")
drives = []
for a_deg in (40, 140, 220, 320):  # four yaw drives: motor on a planetary gearbox
    a = math.radians(a_deg)
    p = (1200 + 1350 * math.cos(a), 1350 * math.sin(a))
    drives += [
        cyl(170, 520, (p[0], p[1], 160)),
        cyl(200, 40, (p[0], p[1], 680)),
        cyl(150, 420, (p[0], p[1], 720)),
        cyl(160, 30, (p[0], p[1], 1140)),
    ]
parts["yaw_drives"] = (comp(drives), "#3d4f63")

# ---------------------------------------------------------------- bedplate (cast front, welded rear frame)
bed = (
    cq.Workplane("XY")
    .box(4200, 2600, 650)
    .edges("|Z")
    .fillet(300)
    .edges(">Z")
    .fillet(60)
    .val()
    .translate(cq.Vector(800, 0, 160 + 325))
)
bed = bed.cut(cyl(1100, 900, (1200, 0, 100)))
for y in (-1000, 1000):  # rear frame girders
    bed = bed.fuse(bx(2900, 8600, y - 150, y + 150, 300, 800))
bed = bed.fuse(bx(8400, 8600, -1150, 1150, 300, 800))
bed = bed.fuse(bx(5400, 5600, -1150, 1150, 300, 800))
parts["bedplate"] = (bed, "#7c8288")
anchors["bedplate"] = (6500, -1150, 650)

# ---------------------------------------------------------------- main shaft and main bearing
shaft = fuse(
    cyl(700, 120, (-1700, 0, AX), (1, 0, 0)),  # hub flange
    place(cq.Solid.makeCone(520, 330, 500), (-1580, 0, AX), (1, 0, 0)),
    cyl(330, 3000, (-1080, 0, AX), (1, 0, 0)),
)
for k in range(24):  # flange bolts
    a = 2 * math.pi * k / 24
    shaft = shaft.fuse(
        hex_head(70, 40, (-1700, 610 * math.cos(a), AX + 610 * math.sin(a)), (-1, 0, 0))
    )
parts["shaft"] = (shaft, "#b6bcc3")
anchors["shaft"] = (-500, -330, AX + 120)
mb = fuse(
    cyl(640, 520, (-1000, 0, AX), (1, 0, 0)),
    bx(-1060, -340, -800, 800, 810, AX - 200),
    bx(-1160, -240, -1000, 1000, 810, 950),
)
mb = mb.cut(cyl(340, 600, (-1040, 0, AX), (1, 0, 0)))
for y in (-880, 880):
    for x in (-1080, -320):
        mb = mb.fuse(hex_head(80, 50, (x, y, 950)))
mb = mb.fuse(cyl(660, 40, (-1020, 0, AX), (1, 0, 0))).fuse(
    cyl(660, 40, (-500, 0, AX), (1, 0, 0))
)
parts["main_bearing"] = (mb, "#4f6f8f")
anchors["bearing"] = (-760, -640, AX + 200)

# ---------------------------------------------------------------- three-stage gearbox with torque arms
GX = 1900
gb = fuse(
    cyl(1050, 950, (GX, 0, AX), (1, 0, 0)),  # planetary stage
    cyl(1100, 80, (GX, 0, AX), (1, 0, 0)),
    cyl(1100, 80, (GX + 870, 0, AX), (1, 0, 0)),
    cq.Workplane("XY")
    .box(1300, 1700, 2100)
    .edges("|Y")
    .fillet(250)
    .val()
    .translate(cq.Vector(GX + 1600, 0, AX + 250)),
    cyl(500, 260, (GX - 260, 0, AX), (1, 0, 0)),
)
for y in (-1350, 1350):  # torque arms on elastomer mounts
    gb = gb.fuse(
        bx(
            GX + 200,
            GX + 750,
            -1350 if y < 0 else 900,
            -900 if y < 0 else 1350,
            AX - 400,
            AX + 400,
        )
    )
    gb = gb.fuse(cyl(260, 320, (GX + 315, y * 0.83, AX - 700)))
for k in range(16):
    a = 2 * math.pi * k / 16
    gb = gb.fuse(
        hex_head(
            55, 30, (GX + 950, 1010 * math.cos(a), AX + 1010 * math.sin(a)), (1, 0, 0)
        )
    )
for z in range(int(AX - 600), int(AX + 1100), 220):  # cooling ribs on the parallel stages
    gb = gb.fuse(bx(GX + 1000, GX + 2200, -880, -850, z, z + 60))
parts["gearbox"] = (gb, "#5d7f6a")
anchors["gearbox"] = (GX + 1700, -880, AX + 600)
HSZ = AX + 900  # high-speed shaft, offset upwards
hss = cyl(110, 900, (GX + 2250, 0, HSZ), (1, 0, 0))
disc = cyl(560, 50, (GX + 2400, 0, HSZ), (1, 0, 0))
cal = box(260, 220, 380, (GX + 2425, 0, HSZ + 560))
coup = fuse(
    cyl(300, 120, (GX + 2550, 0, HSZ), (1, 0, 0)),
    cyl(170, 700, (GX + 2670, 0, HSZ), (1, 0, 0)),
    cyl(300, 120, (GX + 3370, 0, HSZ), (1, 0, 0)),
)
parts["hss"] = (comp(hss, disc), "#c4c9cf")
parts["brake"] = (cal, "#a8322d")
parts["coupling"] = (coup, "#2f3236")
anchors["brake"] = (GX + 2400, -420, HSZ - 300)
anchors["coupling"] = (GX + 3000, -170, HSZ)

# ---------------------------------------------------------------- induction generator with top-mounted cooler
GEN = GX + 3490
gen = fuse(
    cq.Workplane("XY")
    .box(2100, 1500, 1500)
    .edges("|X")
    .fillet(200)
    .val()
    .translate(cq.Vector(GEN + 1050, 0, HSZ)),
    cyl(420, 120, (GEN - 120, 0, HSZ), (1, 0, 0)),
    bx(GEN + 100, GEN + 2000, -820, 820, 800, HSZ - 700),
)
for x in range(int(GEN + 200), int(GEN + 2000), 120):  # cooling fins
    gen = gen.fuse(bx(x, x + 30, -800, 800, HSZ + 740, HSZ + 800))
tbox = box(500, 400, 500, (GEN + 1200, -950, HSZ + 200), fillet=30)
cooler = fuse(
    bx(GEN + 300, GEN + 1900, -650, 650, HSZ + 800, HSZ + 1350),
    cyl(380, 120, (GEN + 1500, 0, HSZ + 1350)),
    cyl(380, 120, (GEN + 700, 0, HSZ + 1350)),
)
parts["generator"] = (comp(gen, tbox), "#2f5d8a")
parts["gen_cooler"] = (cooler, "#9aa0a8")
anchors["generator"] = (GEN + 600, -750, HSZ - 100)

# ---------------------------------------------------------------- rotor hub, pitch bearings, blade roots
HX = -2800
hub = (
    cq.Workplane("XY")
    .sphere(1450)
    .val()
    .translate(cq.Vector(HX, 0, AX))
    .cut(cq.Solid.makeBox(2000, 4000, 4000, cq.Vector(HX + 1000, -2000, AX - 2000)))
)
hub = hub.fuse(cyl(800, 300, (HX + 700, 0, AX), (1, 0, 0)))
blades = []
for k in range(3):
    a = math.radians(90 + 120 * k)
    d = (0, math.cos(a), math.sin(a))
    root = (HX, 1250 * d[1], AX + 1250 * d[2])
    hub = hub.fuse(cyl(1000, 180, root, d))
    for j in range(32):  # pitch bearing bolts
        b = 2 * math.pi * j / 32
        u = (1, 0, 0)
        v = (0, -d[2], d[1])
        p = (
            root[0] + 900 * math.cos(b) * u[0],
            root[1] + 900 * (math.cos(b) * u[1] + math.sin(b) * v[1]),
            root[2] + 900 * (math.cos(b) * u[2] + math.sin(b) * v[2]),
        )
        hub = hub.fuse(
            hex_head(55, 30, (p[0] + 0, p[1] + 180 * d[1], p[2] + 180 * d[2]), d)
        )
    r0 = (HX, 1430 * d[1], AX + 1430 * d[2])
    blade = place(cq.Solid.makeCone(880, 760, 2600), r0, d)
    blades.append(blade)
parts["hub"] = (hub, "#e3e5e8")
parts["blades"] = (comp(blades), "#f1f2f4")
anchors["rotor"] = (HX - 500, -1050, AX + 600)
spinner = place(cq.Solid.makeCone(1900, 200, 2400), (HX + 300, 0, AX), (-1, 0, 0))
spinner = spinner.cut(
    place(cq.Solid.makeCone(1880, 180, 2380), (HX + 300, 0, AX), (-1, 0, 0))
)
spinner = spinner.cut(
    cq.Solid.makeBox(4000, 3000, 4000, cq.Vector(HX - 3000, -3000, AX - 2000))
)  # front half cut away
for k in range(3):
    a = math.radians(90 + 120 * k)
    spinner = spinner.cut(cyl(1050, 3000, (HX, 0, AX), (0, math.cos(a), math.sin(a))))
parts["spinner"] = (spinner, "#e3e5e8")

# ---------------------------------------------------------------- nacelle cover: only the far half and the floor shown
cover = (
    cq.Workplane("XY")
    .box(10600, 3800, 3900)
    .edges("|X")
    .fillet(700)
    .edges("|Y")
    .fillet(500)
    .val()
    .translate(cq.Vector(3600, 0, 1900))
)
inner = (
    cq.Workplane("XY")
    .box(10520, 3720, 3820)
    .edges("|X")
    .fillet(660)
    .edges("|Y")
    .fillet(460)
    .val()
    .translate(cq.Vector(3600, 0, 1900))
)
cover = cover.cut(inner)
cover = cover.cut(
    cq.Solid.makeBox(12000, 2000, 6000, cq.Vector(-2500, -2000, -1000))
)  # near half removed
cover = cover.cut(cyl(1150, 800, (-1800, 0, AX), (1, 0, 0)))
cover = cover.cut(cyl(1500, 1000, (1200, 0, -200)))
parts["cover"] = (cover, "#eef0f2")
anchors["cover"] = (7500, 1850, 1600)

# ---------------------------------------------------------------- control cabinets, hydraulic unit, crane beam, met mast
cab = []
for k in range(2):
    x0 = 7300 + k * 650
    cab += [
        bx(x0, x0 + 600, 600, 1150, 800, 2700),
        bx(x0 + 20, x0 + 580, 580, 600, 820, 2680),
        bx(x0 + 500, x0 + 520, 560, 580, 1600, 1800),
    ]
cab += [
    bx(5700, 6500, -1150, -600, 800, 1500),
    cyl(150, 500, (5900, -870, 1500)),
    cyl(60, 300, (6300, -870, 1500)),
]
parts["cabinets"] = (comp(cab), "#dcdfe3")
anchors["cabinets"] = (7600, 580, 2200)
beam = comp(bx(3000, 8600, -120, 120, 3500, 3700), bx(5000, 5300, -200, 200, 3300, 3500))
parts["crane"] = (beam, "#e0b21a")
mast = comp(
    cyl(40, 1400, (8300, 600, 3850)),
    cyl(90, 60, (8300, 600, 5250)),
    bx(8150, 8450, 560, 640, 5000, 5040),
)
parts["mast"] = (mast, "#9aa0a8")
OPACITY = {"cover": 0.22}
