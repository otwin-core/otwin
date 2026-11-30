"""T01: 2 MWh LFP battery container (ISO 40 ft) with rooftop HVAC and a PCS skid (mm).
The long front wall is cut away to show the racks."""

import math

import cadquery as cq
from cadkit import bx, comp, cyl

parts = {}
anchors = {}

L, W, H = 12192, 2438, 2896
FL = 188  # floor top


def _dedupe(pts):
    out = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > 1e-6:
            out.append(p)
    return out


def corrugated_x(x0, x1, y_out, inward, z0, z1, pitch=278, depth=36, flat=70):
    """Wall in the XZ plane at y_out, corrugations running vertically, sheet folded inward."""
    pts = [(x0, y_out)]
    x = x0
    s = inward
    while x + pitch <= x1 + 1:
        pts += [
            (x + flat, y_out),
            (x + flat + 34, y_out + s * depth),
            (x + pitch - 34, y_out + s * depth),
            (x + pitch, y_out),
        ]
        x += pitch
    pts.append((x1, y_out))
    pts += [(x1, y_out + s * (depth + 2)), (x0, y_out + s * (depth + 2))]
    pts = _dedupe(pts)
    w = cq.Workplane("XY").polyline(pts).close().extrude(z1 - z0).translate((0, 0, z0))
    return w.val()


def corrugated_y(y0, y1, x_out, inward, z0, z1, pitch=278, depth=36, flat=70):
    pts = [(x_out, y0)]
    y = y0
    s = inward
    while y + pitch <= y1 + 1:
        pts += [
            (x_out, y + flat),
            (x_out + s * depth, y + flat + 34),
            (x_out + s * depth, y + pitch - 34),
            (x_out, y + pitch),
        ]
        y += pitch
    pts.append((x_out, y1))
    pts += [(x_out + s * (depth + 2), y1), (x_out + s * (depth + 2), y0)]
    pts = _dedupe(pts)
    return (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(z1 - z0)
        .translate((0, 0, z0))
        .val()
    )


# ---------------------------------------------------------------- container structure
rails = [
    bx(0, L, 0, 120, 0, 170),
    bx(0, L, W - 120, W, 0, 170),  # bottom side rails
    bx(0, L, 0, 110, H - 110, H),
    bx(0, L, W - 110, W, H - 110, H),
]  # top side rails
posts = [bx(x, x + 150, y, y + 150, 0, H) for x in (0, L - 150) for y in (0, W - 150)]
end_rails = [
    bx(0, 150, 0, W, 0, 170),
    bx(L - 150, L, 0, W, 0, 170),
    bx(0, 150, 0, W, H - 200, H),
    bx(L - 150, L, 0, W, H - 110, H),
]
roof_bows = [
    bx(x, x + 60, 110, W - 110, H - 110, H - 60)
    for x in range(1400, 150 + 278 * 26, 1400)
]
castings = []
for x in (0, L - 178):
    for y in (0, W - 162):
        for z in (0, H - 118):
            c = bx(x, x + 178, y, y + 162, z, z + 118)
            # oval apertures on the side, end and top faces
            c = c.cut(
                cq.Workplane("XZ")
                .center(x + 89, z + 59)
                .slot2D(78, 50)
                .extrude(-30)
                .val()
                .translate((0, y - 1 if y == 0 else y + 132, 0))
            )
            c = c.cut(
                cq.Workplane("YZ")
                .center(y + 81, z + 59)
                .slot2D(64, 50, 90)
                .extrude(30)
                .val()
                .translate((x - 1 if x == 0 else x + 149, 0, 0))
            )
            castings.append(c)
floor = bx(120, L - 150, 120, W - 120, 150, FL)
back = corrugated_x(150, L - 150, W - 4, -1, 170, H - 110)
front_stub = corrugated_x(150, 1262, 4, 1, 170, H - 110)
roof = []
x = 150 + 278 * 26  # the roof is cut away over the first 26 bays
while x + 278 <= L - 150:  # roof corrugation, transverse ribs
    roof.append(bx(x, x + 200, 110, W - 110, H - 40, H - 12))
    roof.append(bx(x + 200, x + 278, 110, W - 110, H - 60, H - 40))
    x += 278
roof.append(bx(x, L - 150, 110, W - 110, H - 60, H - 40))
roof.append(
    bx(150 + 278 * 26 - 6, 150 + 278 * 26, 110, W - 110, H - 60, H - 12)
)  # cut edge
far_end = corrugated_y(150, W - 150, L - 4, -1, 170, H - 110)
container = comp(
    rails, posts, end_rails, roof_bows, castings, floor, back, front_stub, roof, far_end
)
parts["container"] = (container, "#d9dcdf")

# ---------------------------------------------------------------- door end (x = 0): two leaves, four locking bars
doors = []
leaf_w = (W - 300) / 2
for i in range(2):
    y0 = 150 + i * leaf_w
    doors.append(bx(-30, 0, y0 + 6, y0 + leaf_w - 6, 200, H - 230))
    for z in range(380, H - 300, 330):  # horizontal door ribs
        doors.append(bx(-48, -30, y0 + 40, y0 + leaf_w - 40, z, z + 60))
    for yb in (y0 + leaf_w * 0.22, y0 + leaf_w * 0.72):
        doors.append(cyl(14, H - 420, (-72, yb, 210)))  # locking bar
        doors.append(bx(-82, -48, yb - 30, yb + 30, 175, 215))  # cam keeper, bottom
        doors.append(bx(-82, -48, yb - 30, yb + 30, H - 250, H - 210))  # cam keeper, top
        for z in (700, 1500, 2300):  # bar guides
            doors.append(bx(-84, -48, yb - 26, yb + 26, z, z + 40))
        doors.append(bx(-120, -86, yb - 12, yb + 12, 1220, 1260))  # handle hub
        hy = yb + (130 if i == 0 else -130)
        doors.append(bx(-112, -92, min(yb, hy), max(yb, hy), 1225, 1255))  # handle
    for zh in (420, 1250, 2080, 2500):  # hinges on the outer edges
        doors.append(
            bx(
                -60,
                0,
                (150 if i == 0 else W - 150) - 30,
                (150 if i == 0 else W - 150) + 30,
                zh,
                zh + 90,
            )
        )
parts["doors"] = (comp(doors), "#d9dcdf")
anchors["container"] = (-60, 600, 2600)

# ---------------------------------------------------------------- battery racks along the back wall
RD = 650  # rack depth
ry1 = W - 60
ry0 = ry1 - RD
racks = []
NR = 10
RW = 990
rx0 = 2120
for r in range(NR):
    x0 = rx0 + r * RW
    x1 = x0 + RW - 20
    racks += [
        bx(x0, x0 + 40, ry0, ry1, FL, FL + 2280),
        bx(x1 - 40, x1, ry0, ry1, FL, FL + 2280),  # side frames
        bx(x0, x1, ry0, ry1, FL + 2240, FL + 2280),
        bx(x0, x1, ry0 + 40, ry1, FL, FL + 80),
    ]
    # high-voltage box with isolator and display
    z = FL + 80
    racks.append(bx(x0 + 45, x1 - 45, ry0 - 10, ry1 - 30, z, z + 300))
    racks.append(cyl(38, 20, (x0 + 170, ry0 - 10, z + 160), (0, -1, 0)))
    racks.append(bx(x0 + 150, x0 + 190, ry0 - 60, ry0 - 30, z + 120, z + 200))
    racks.append(bx(x0 + 330, x0 + 560, ry0 - 14, ry0 - 10, z + 110, z + 230))
    for cx in (x1 - 220, x1 - 130):
        racks.append(cyl(22, 34, (cx, ry0 - 10, z + 150), (0, -1, 0)))
    # eight LFP modules, 30 cells each
    for m in range(8):
        z0 = z + 310 + m * 232
        racks.append(bx(x0 + 45, x1 - 45, ry0 - 16, ry1 - 30, z0, z0 + 222))
        for hx in (x0 + 80, x1 - 80):  # handles
            racks.append(bx(hx - 14, hx + 14, ry0 - 60, ry0 - 16, z0 + 60, z0 + 75))
            racks.append(bx(hx - 14, hx + 14, ry0 - 60, ry0 - 16, z0 + 147, z0 + 162))
            racks.append(bx(hx - 14, hx + 14, ry0 - 74, ry0 - 60, z0 + 60, z0 + 162))
        for cx in (x0 + 300, x1 - 300):  # power connectors
            racks.append(cyl(20, 26, (cx, ry0 - 16, z0 + 111), (0, -1, 0)))
        racks.append(
            bx(x0 + 420, x1 - 420, ry0 - 19, ry0 - 16, z0 + 70, z0 + 150)
        )  # label
parts["racks"] = (comp(racks), "#ffffff")
anchors["rack"] = (rx0 + 2 * RW + 500, ry0 - 16, FL + 80 + 310 + 6 * 232 + 40)
anchors["module"] = (rx0 + 6 * RW + 300, ry0 - 16, FL + 80 + 310 + 2 * 232 + 180)

# ---------------------------------------------------------------- DC combiner and fire panel by the door
cab = [bx(1320, 2060, ry1 - 800, ry1, FL, FL + 2200)]
cab.append(bx(1690, 1694, ry1 - 806, ry1 - 800, FL + 40, FL + 2160))
for hx in (1630, 1754):
    cab.append(bx(hx - 10, hx + 10, ry1 - 840, ry1 - 806, FL + 1000, FL + 1180))
for z in range(FL + 200, FL + 600, 50):
    cab.append(bx(1380, 1620, ry1 - 812, ry1 - 806, z, z + 25))
parts["combiner"] = (comp(cab), "#ffffff")
anchors["combiner"] = (1500, ry1 - 806, FL + 1500)

# ---------------------------------------------------------------- cable ladder under the roof
tray = []
ty0, ty1, tz = ry0 + 60, ry0 + 400, H - 330
tray += [
    bx(1400, L - 300, ty0, ty0 + 6, tz, tz + 90),
    bx(1400, L - 300, ty1 - 6, ty1, tz, tz + 90),
]
for xr in range(1450, L - 300, 300):
    tray.append(bx(xr, xr + 30, ty0, ty1, tz + 10, tz + 30))
for xr in range(2000, L - 300, 1500):  # hangers
    tray.append(bx(xr, xr + 40, ty0 - 40, ty0, tz, H - 60))
parts["tray"] = (comp(tray), "#ffffff")

# ---------------------------------------------------------------- rooftop HVAC unit
hx0, hx1 = 8300, 10500
hy0, hy1 = 450, W - 450
hz0 = H
hvac = [
    bx(hx0 - 60, hx1 + 60, hy0 + 80, hy0 + 180, hz0, hz0 + 120),
    bx(hx0 - 60, hx1 + 60, hy1 - 180, hy1 - 80, hz0, hz0 + 120),
]
hvac.append(
    cq.Workplane("XY")
    .box(hx1 - hx0, hy1 - hy0, 760)
    .edges("|Z")
    .fillet(40)
    .val()
    .translate(cq.Vector((hx0 + hx1) / 2, (hy0 + hy1) / 2, hz0 + 120 + 380))
)
for fx in (hx0 + 550, hx1 - 550):  # condenser fans with guards
    fz = hz0 + 880
    c = (fx, (hy0 + hy1) / 2)
    hvac.append(cyl(440, 30, (c[0], c[1], fz)))
    hvac.append(cyl(400, 60, (c[0], c[1], fz)).cut(cyl(380, 70, (c[0], c[1], fz - 5))))
    for rr in (300, 200, 100):
        hvac.append(
            cyl(rr + 6, 62, (c[0], c[1], fz)).cut(cyl(rr, 70, (c[0], c[1], fz - 5)))
        )
    for k in range(4):
        a = k * math.pi / 4
        hvac.append(
            cq.Workplane("XY")
            .box(800, 10, 8)
            .val()
            .rotate((0, 0, 0), (0, 0, 1), math.degrees(a))
            .translate(cq.Vector(c[0], c[1], fz + 64))
        )
    hvac.append(cyl(60, 66, (c[0], c[1], fz)))
for z in range(int(hz0 + 200), int(hz0 + 820), 55):  # louvres on the front face
    hvac.append(bx(hx0 + 150, hx1 - 150, hy0 - 22, hy0, z, z + 22))
hvac.append(
    bx(
        (hx0 + hx1) / 2 - 220,
        (hx0 + hx1) / 2 + 220,
        hy1 - 2,
        hy1 + 120,
        hz0 + 300,
        hz0 + 600,
    )
)
parts["hvac"] = (comp(hvac), "#ffffff")
anchors["hvac"] = (hx0 + 500, hy0 - 22, hz0 + 600)

# ---------------------------------------------------------------- PCS skid beside the far end
px0, px1 = L + 900, L + 900 + 2600
py0, py1 = 500, 500 + 1100
pcs = [bx(px0 - 150, px1 + 150, py0 - 150, py1 + 150, -300, 150)]  # concrete plinth
pcs.append(bx(px0, px1, py0, py1, 150, 150 + 2200))
for i in range(3):  # three door leaves
    dx0 = px0 + 20 + i * (px1 - px0 - 40) / 3
    dx1 = dx0 + (px1 - px0 - 40) / 3 - 10
    pcs.append(bx(dx0, dx1, py0 - 12, py0, 170, 150 + 2180))
    pcs.append(bx(dx1 - 90, dx1 - 60, py0 - 60, py0 - 12, 1100, 1350))
    for z in range(300, 900, 60):
        pcs.append(bx(dx0 + 120, dx1 - 160, py0 - 20, py0 - 12, z, z + 30))
    for z in range(1700, 2250, 60):
        pcs.append(bx(dx0 + 120, dx1 - 160, py0 - 20, py0 - 12, z, z + 30))
pcs.append(bx(px0 + 300, px1 - 300, py0 + 200, py1 - 200, 2350, 2600))  # roof vent hood
parts["pcs"] = (comp(pcs), "#ffffff")
anchors["pcs"] = (px0 + 1300, py0 - 12, 1500)
# DC cable ducts from the container end to the PCS, in a trench cover
duct = [bx(L - 100, px0 - 150, 820, 1280, -40, 0)]
for k in range(2):
    duct.append(cyl(55, px0 - L + 60, (L - 60, 950 + k * 180, 400), (1, 0, 0)))
    duct.append(cyl(55, 400, (px0 - 200, 950 + k * 180, 0)))
parts["duct"] = (comp(duct), "#ffffff")

# ---------------------------------------------------------------- foundation pads
pads = [
    bx(x - 150, x + 450, y - 150, y + 350, -300, 0)
    for x in (0, L - 300)
    for y in (0, W - 200)
]
parts["pads"] = (comp(pads), "#cfcfcf")

anchors["envelope"] = (6000, W - 4, 2300)
anchors["air"] = (5600, 900, FL + 2)
