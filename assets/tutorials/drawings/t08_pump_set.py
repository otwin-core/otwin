"""T08: a 200 V DC motor driving an external gear pump on a fabricated baseplate (mm)."""

import math

import cadquery as cq
from cadkit import box, cyl, elbow, flange, fuse, hex_head, place, tube

parts = {}  # name -> (shape, colour)
anchors = {}  # balloon item -> 3-D point on the part

# ---------------------------------------------------------------- baseplate
L, W, HB = 1060, 380, 100  # length, width, height to the deck top
X0 = -640  # left end
xc = X0 + L / 2


def upn(length, h, b, tw, tf, at, flip):
    """UPN channel running along X, web outside."""
    s = 1 if not flip else -1
    web = box(length, tw, h, (at[0], at[1] + s * (b - tw / 2) * 0, at[2] + h / 2))
    top = box(length, b, tf, (at[0], at[1] - s * (b / 2 - tw / 2), at[2] + h - tf / 2))
    bot = box(length, b, tf, (at[0], at[1] - s * (b / 2 - tw / 2), at[2] + tf / 2))
    return fuse(web, top, bot)


rail_l = upn(L, HB - 10, 60, 8, 10, (xc, -W / 2 + 4, 0), False)
rail_r = upn(L, HB - 10, 60, 8, 10, (xc, W / 2 - 4, 0), True)
ends = fuse(
    box(8, W - 16, HB - 10, (X0 + 4, 0, (HB - 10) / 2)),
    box(8, W - 16, HB - 10, (X0 + L - 4, 0, (HB - 10) / 2)),
)
deck = box(L, W, 10, (xc, 0, HB - 5))
deck = deck.cut(cyl(28, 30, (xc - 40, 0, HB - 20)))  # grout hole
deck = deck.cut(cyl(28, 30, (xc + 260, 0, HB - 20)))
base = fuse(rail_l, rail_r, ends, deck)
# machined pads under the feet
PAD = 8
pads = [box(90, 70, PAD, (x, y, HB + PAD / 2)) for x in (-500, -290) for y in (-125, 125)]
pads += [box(170, 70, PAD, (160, y, HB + PAD / 2)) for y in (-85, 85)]
base = fuse(base, *pads)
# anchor bolts through the bottom flanges
for x in (X0 + 70, xc, X0 + L - 70):
    for y in (-W / 2 + 34, W / 2 - 34):
        base = base.fuse(hex_head(24, 13, (x, y, 10)))
        base = base.fuse(cyl(7, 30, (x, y, 10)))
parts["base"] = (base, "#7a8089")
anchors["base"] = (X0 + 120, -W / 2, 60)

# ---------------------------------------------------------------- DC motor
R = 95
TOP = HB + PAD
AX = 290  # shaft axis height
mx0, mx1 = -560, -230  # frame
frame = cyl(R, mx1 - mx0, (mx0, 0, AX), (1, 0, 0))
for x in (mx0 + 40, mx1 - 40):  # yoke bands
    frame = frame.fuse(cyl(R + 3, 14, (x - 7, 0, AX), (1, 0, 0)))
de = fuse(
    cyl(R + 6, 26, (mx1, 0, AX), (1, 0, 0)),
    place(cq.Solid.makeCone(R + 6, 54, 30), (mx1 + 26, 0, AX), (1, 0, 0)),
    cyl(54, 16, (mx1 + 56, 0, AX), (1, 0, 0)),
)
for k in range(4):  # tie-bolts
    a = math.pi / 4 + k * math.pi / 2
    de = de.fuse(
        hex_head(
            17,
            9,
            (mx1 + 26, (R - 14) * math.cos(a), AX + (R - 14) * math.sin(a)),
            (1, 0, 0),
        )
    )
nde = fuse(
    cyl(R + 6, 30, (mx0 - 30, 0, AX), (1, 0, 0)),
    cyl(R - 10, 12, (mx0 - 42, 0, AX), (1, 0, 0)),
)
for k in range(4):
    a = math.pi / 4 + k * math.pi / 2
    nde = nde.fuse(
        hex_head(
            17,
            9,
            (mx0 - 30, (R - 14) * math.cos(a), AX + (R - 14) * math.sin(a)),
            (-1, 0, 0),
        )
    )
for ang in (-55, 55, 180 + 55, 180 - 55):  # brush inspection caps on the commutator end
    a = math.radians(ang)
    d = (0, math.sin(a), math.cos(a))
    p = (mx0 - 15, (R + 6) * d[1], AX + (R + 6) * d[2])
    nde = nde.fuse(cyl(22, 10, p, d)).fuse(
        hex_head(30, 9, (p[0], p[1] + 10 * d[1], p[2] + 10 * d[2]), d)
    )
tacho = fuse(
    cyl(48, 70, (mx0 - 112, 0, AX), (1, 0, 0)),
    cyl(52, 8, (mx0 - 112, 0, AX), (1, 0, 0)),
    cyl(11, 26, (mx0 - 80, 0, AX + 48), (0, 0, 1)),
)
feet = []
for x in (-500, -290):
    feet.append(box(70, 2 * R + 60, 16, (x, 0, TOP + 8)))
    web = (
        cq.Workplane("YZ")
        .polyline(
            [(-R - 10, TOP + 16), (R + 10, TOP + 16), (R * 0.55, AX), (-R * 0.55, AX)]
        )
        .close()
        .extrude(36)
        .val()
        .translate(cq.Vector(x - 18, 0, 0))
    )
    feet.append(web)
    for y in (-125, 125):
        feet.append(hex_head(24, 13, (x, y, TOP + 16)))
        feet.append(cyl(8, 26, (x, y, TOP + 16)))
tbx = (mx0 + mx1) / 2
tbox = box(150, 140, 80, (tbx, 0, AX + R + 34), fillet=8)
tlid = box(160, 150, 10, (tbx, 0, AX + R + 79), fillet=10)
for sx in (-1, 1):
    for sy in (-1, 1):
        tlid = tlid.fuse(cyl(6, 4, (tbx + sx * 66, sy * 61, AX + R + 84)))
glands = [
    fuse(
        cyl(16, 22, (tbx + dx, -70, AX + R + 30), (0, -1, 0)),
        hex_head(34, 10, (tbx + dx, -92, AX + R + 30), (0, -1, 0)),
    )
    for dx in (-35, 35)
]
eye = fuse(
    cyl(16, 14, (mx1 - 30, 0, AX + R - 2)),
    place(cq.Solid.makeTorus(26, 7), (mx1 - 30, 0, AX + R + 40), (1, 0, 0)),
)
plate = box(110, 3, 64, (tbx, -R - 1, AX - 10))
for sx in (-1, 1):
    for sz in (-1, 1):
        plate = plate.fuse(
            cyl(2.5, 2, (tbx + sx * 48, -R - 2.5, AX - 10 + sz * 25), (0, -1, 0))
        )
motor = fuse(frame, de, nde, *feet, tbox, tlid, *glands, eye, plate)
parts["motor"] = (motor, "#2f5d8a")
parts["tacho"] = (tacho, "#2a2d31")
anchors["motor"] = (mx0 + 60, -R * 0.55, AX + R * 0.83)
anchors["tacho"] = (mx0 - 70, -30, AX + 40)
shaft = cyl(21, 70, (mx1 + 72, 0, AX), (1, 0, 0))
parts["shaft"] = (shaft, "#b9bdc3")

# ---------------------------------------------------------------- coupling and guard
cx = -88
gx = -60
hub1 = fuse(
    cyl(48, 52, (cx - 60, 0, AX), (1, 0, 0)), cyl(56, 10, (cx - 18, 0, AX), (1, 0, 0))
)
hub2 = fuse(
    cyl(48, 52, (cx + 8, 0, AX), (1, 0, 0)), cyl(56, 10, (cx + 8, 0, AX), (1, 0, 0))
)
spider = cyl(52, 16, (cx - 8, 0, AX), (1, 0, 0))
parts["coupling"] = (fuse(hub1, hub2), "#9aa0a8")
parts["spider"] = (spider, "#1f1f22")
GR, GL, GT = 82, 210, 3
g_out = (
    cq.Workplane("YZ")
    .moveTo(-GR, TOP - AX)
    .lineTo(-GR, 0)
    .threePointArc((0, GR), (GR, 0))
    .lineTo(GR, TOP - AX)
    .close()
)
g_in = (
    cq.Workplane("YZ")
    .moveTo(-GR + GT, TOP - AX)
    .lineTo(-GR + GT, 0)
    .threePointArc((0, GR - GT), (GR - GT, 0))
    .lineTo(GR - GT, TOP - AX)
    .close()
)
shell = (
    g_out.extrude(GL)
    .val()
    .cut(g_in.extrude(GL).val())
    .translate(cq.Vector(gx - GL / 2, 0, AX))
)
for x in (gx - GL / 2 + 24, gx + GL / 2 - 24):  # stiffening ribs
    rib = (
        cq.Workplane("YZ")
        .moveTo(-GR - 6, TOP - AX + 30)
        .lineTo(-GR - 6, 0)
        .threePointArc((0, GR + 6), (GR + 6, 0))
        .lineTo(GR + 6, TOP - AX + 30)
        .lineTo(GR, TOP - AX + 30)
        .lineTo(GR, 0)
        .threePointArc((0, GR), (-GR, 0))
        .lineTo(-GR, TOP - AX + 30)
        .close()
        .extrude(12)
        .val()
        .translate(cq.Vector(x - 6, 0, AX))
    )
    shell = shell.fuse(rib)
for y in (-GR - 20, GR + 20):  # bolting flanges
    shell = shell.fuse(box(GL, 40, 5, (gx, y * 0.97, TOP + 2.5)))
    for x in (gx - 70, gx + 70):
        shell = shell.fuse(hex_head(17, 8, (x, y, TOP + 5)))
parts["guard"] = (shell, "#e0b21a")
anchors["guard"] = (gx - 20, -GR * 0.55, AX + GR * 0.84)

# ---------------------------------------------------------------- gear pump
G = 54  # gear chamber radius
GS = 92  # distance between gear centres (drive on top)
ZL = AX - GS
px0, px1 = 70, 200


def eight(r, x0, length):
    a = cq.Solid.makeCylinder(r, length, cq.Vector(x0, 0, AX), cq.Vector(1, 0, 0))
    b = cq.Solid.makeCylinder(r, length, cq.Vector(x0, 0, ZL), cq.Vector(1, 0, 0))
    mid = box(length, 2 * r * 0.9, GS, (x0 + length / 2, 0, (AX + ZL) / 2))
    return fuse(a, b, mid)


body = eight(G + 6, px0 + 26, px1 - px0 - 52)
rear = eight(G + 10, px0, 26)
front = eight(G + 10, px1 - 26, 26)
for x0, sgn in ((px0, -1), (px1, 1)):
    for zc in (AX, ZL):
        for ang in (30, 90, 150) if zc == AX else (210, 270, 330):
            a = math.radians(ang)
            p = (x0, (G - 2) * math.cos(a) * 1.05, zc + (G - 2) * math.sin(a))
            body = body.fuse(hex_head(17, 9, p, (sgn, 0, 0)))
seal = fuse(
    cyl(34, 22, (px0 - 22, 0, AX), (1, 0, 0)), cyl(15, 110, (px0 - 110, 0, AX), (1, 0, 0))
)
relief = fuse(
    box(70, 54, 40, (px1 - 50, 0, AX + G + 22), fillet=6),
    cyl(20, 40, (px1 + 20, 0, AX + G + 22), (1, 0, 0)),
    hex_head(30, 14, (px1 + 60, 0, AX + G + 22), (1, 0, 0)),
)
foot = fuse(
    box(170, 240, 16, (160, 0, TOP + 8)),
    box(110, 100, ZL - G - TOP, (160, 0, TOP + (ZL - G - TOP) / 2 + 8)),
)
for y in (-85, 85):
    for x in (110, 210):
        foot = foot.fuse(hex_head(24, 13, (x, y, TOP + 16)))
ZP = (AX + ZL) / 2  # port height, between the gears
ports = fuse(
    cyl(34, 44, (135, -G - 4, ZP), (0, -1, 0)), cyl(28, 44, (135, G + 4, ZP), (0, 1, 0))
)
pump = fuse(body, rear, front, seal, relief, foot, ports)
parts["pump"] = (pump, "#7d838b")
anchors["pump"] = (px1, -30, ZL - 20)
anchors["relief"] = (px1 + 40, -18, AX + G + 30)

# ---------------------------------------------------------------- pipework
# suction: flanged spool running off the -Y edge
sf = flange(150, 64, 18, 4, 112, 22, (135, -G - 48, ZP), (0, -1, 0))
sp = tube(34, 29, 150, (135, -G - 66 - 2 * 18, ZP), (0, -1, 0))
sf2 = flange(150, 64, 18, 4, 112, 22, (135, -G - 66, ZP), (0, -1, 0), bolts=False)
se = flange(150, 64, 18, 4, 112, 22, (135, -G - 66 - 2 * 18 - 150, ZP), (0, -1, 0))
parts["suction"] = (fuse(sf, sf2, sp, se), "#9aa0a8")
anchors["suction"] = (135, -G - 160, ZP + 34)
# discharge: flange, elbow up, riser with a pressure gauge
df = flange(130, 54, 16, 4, 96, 19, (135, G + 48, ZP), (0, 1, 0))
d1 = tube(28, 24, 60, (135, G + 64, ZP), (0, 1, 0))
el = elbow(28, 70, 90, (135, G + 124, ZP), (0, 1, 0), (0, 0, 1))
riser = tube(28, 24, 330, (135, G + 194, ZP + 70), (0, 0, 1))
top_f = flange(130, 54, 16, 4, 96, 19, (135, G + 194, ZP + 400), (0, 0, 1))
gz = ZP + 250
yr = G + 194
gauge = fuse(
    cyl(8, 70, (135, yr - 20, gz), (0, -1, 0)),
    hex_head(22, 12, (135, yr - 52, gz), (0, -1, 0)),
    cyl(54, 28, (135, yr - 90, gz), (0, -1, 0)),
    tube(55, 47, 5, (135, yr - 118, gz), (0, -1, 0)),
)
parts["discharge"] = (fuse(df, d1, el, riser, top_f), "#9aa0a8")
parts["gauge"] = (gauge, "#2a2d31")
anchors["riser"] = (135 + 38, yr - 122, gz + 38)
