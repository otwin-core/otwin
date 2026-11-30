"""T07: single-storey office heated by a 12 kW electric boiler, water loop and radiators (mm).
Cutaway: the near walls are cut at 1.1 m and the roof is removed."""

import cadquery as cq
from cadkit import bx, comp, cyl, hex_head, place

parts = {}
anchors = {}

L, W, H = 8400, 6200, 3000
T_IN, T_INS, T_OUT = 150, 100, 30  # block, insulation, render
T = T_IN + T_INS + T_OUT
CUT = 1100  # cut height of the near walls


def wall_x(y_in, outward, x0, x1, z1, openings=()):
    """Wall along X: three layers from the inner face y_in towards `outward` (+1/-1)."""
    out = []
    y = y_in
    for t in (T_IN, T_INS, T_OUT):
        y2 = y + outward * t
        s = bx(x0, x1, min(y, y2), max(y, y2), 0, z1)
        for a, b, za, zb in openings:
            s = s.cut(bx(a, b, min(y, y2) - 1, max(y, y2) + 1, za, zb))
        out.append(s)
        y = y2
    return out


def wall_y(x_in, outward, y0, y1, z1, openings=()):
    out = []
    x = x_in
    for t in (T_IN, T_INS, T_OUT):
        x2 = x + outward * t
        s = bx(min(x, x2), max(x, x2), y0, y1, 0, z1)
        for a, b, za, zb in openings:
            s = s.cut(bx(min(x, x2) - 1, max(x, x2) + 1, a, b, za, zb))
        out.append(s)
        x = x2
    return out


def window_x(a, b, y_in, outward, za, zb):
    """Frame, mullion, glazing line and sill for an opening in a wall along X."""
    yo = y_in + outward * T
    ym = y_in + outward * (T_IN + 40)
    f = [
        bx(a, b, min(ym, ym + outward * 70), max(ym, ym + outward * 70), za, zb).cut(
            bx(
                a + 60,
                b - 60,
                min(ym, ym + outward * 70) - 1,
                max(ym, ym + outward * 70) + 1,
                za + 60,
                zb - 60,
            )
        )
    ]
    f.append(
        bx(
            (a + b) / 2 - 30,
            (a + b) / 2 + 30,
            min(ym, ym + outward * 70),
            max(ym, ym + outward * 70),
            za,
            zb,
        )
    )
    f.append(
        bx(
            a - 40,
            b + 40,
            min(y_in, y_in - outward * 40),
            max(y_in, y_in - outward * 40),
            za - 30,
            za,
        )
    )  # inner sill
    f.append(
        bx(
            a - 60,
            b + 60,
            min(yo, yo + outward * 60),
            max(yo, yo + outward * 60),
            za - 50,
            za - 20,
        )
    )  # outer sill
    return f


def window_y(a, b, x_in, outward, za, zb):
    xm = x_in + outward * (T_IN + 40)
    xo = x_in + outward * T
    lo, hi = min(xm, xm + outward * 70), max(xm, xm + outward * 70)
    f = [
        bx(lo, hi, a, b, za, zb).cut(bx(lo - 1, hi + 1, a + 60, b - 60, za + 60, zb - 60))
    ]
    f.append(bx(lo, hi, (a + b) / 2 - 30, (a + b) / 2 + 30, za, zb))
    f.append(
        bx(
            min(x_in, x_in - outward * 40),
            max(x_in, x_in - outward * 40),
            a - 40,
            b + 40,
            za - 30,
            za,
        )
    )
    f.append(
        bx(
            min(xo, xo + outward * 60),
            max(xo, xo + outward * 60),
            a - 60,
            b + 60,
            za - 50,
            za - 20,
        )
    )
    return f


# ---------------------------------------------------------------- envelope
slab = [
    bx(-T, L + T, -T, W + T, -250, 0),
    bx(-T - 300, L + T + 300, -T - 300, W + T + 300, -400, -250),
]
WIN_Z = (900, 2300)
back_open = [(x, x + 1600, *WIN_Z) for x in (900, 3500)]
right_open = [(y, y + 1600, *WIN_Z) for y in (1000,)]
front_open = [(x, x + 1600, *WIN_Z) for x in (1000, 4200)]
left_open = [(y, y + 1600, *WIN_Z) for y in (2200,)]
walls = []
walls += wall_x(W, 1, -T, L + T, H, back_open)  # back, full height
walls += wall_y(L, 1, -T, W + T, H, right_open)  # right, full height
walls += wall_x(0, -1, -T, L + T, CUT, front_open)  # front, cut
walls += wall_y(0, -1, 0, W, CUT, left_open)  # left, cut
win = []
for a, b, za, zb in back_open:
    win += window_x(a, b, W, 1, za, zb)
for a, b, za, zb in right_open:
    win += window_y(a, b, L, 1, za, zb)
for a, b, za, _ in front_open:
    win += window_x(a, b, 0, -1, za, CUT)
for a, b, za, _ in left_open:
    win += window_y(a, b, 0, -1, za, CUT)
PX = L - 2700  # plant corner
parts["envelope"] = (comp(slab, walls), "#ffffff")
parts["windows"] = (comp(win), "#ffffff")
anchors["walls"] = (3200, -T / 2, CUT)
anchors["gains"] = (3500 + 400, W, 2000)
anchors["room"] = (2600, 2700, 2)

# ---------------------------------------------------------------- radiators (column type) with TRV and lockshield


def radiator(x0, y_wall, n, outward=-1, along="x"):
    """Column radiator of n sections, 600 high, standing 150 off the floor, in front of a wall."""
    out = []
    depth = 110
    for i in range(n):
        if along == "x":
            xs = x0 + i * 60
            yb = y_wall + outward * 60
            ya, yb2 = min(yb, yb + outward * depth), max(yb, yb + outward * depth)
            out.append(bx(xs + 4, xs + 56, ya + 15, yb2 - 15, 210, 690))
            out.append(cyl(28, 60, (xs, (ya + yb2) / 2, 180), (1, 0, 0)))
            out.append(cyl(28, 60, (xs, (ya + yb2) / 2, 720), (1, 0, 0)))
        else:
            ys = x0 + i * 60
            xb = y_wall + outward * 60
            xa, xb2 = min(xb, xb + outward * depth), max(xb, xb + outward * depth)
            out.append(bx(xa + 15, xb2 - 15, ys + 4, ys + 56, 210, 690))
            out.append(cyl(28, 60, ((xa + xb2) / 2, ys, 180), (0, 1, 0)))
            out.append(cyl(28, 60, ((xa + xb2) / 2, ys, 720), (0, 1, 0)))
    return out


rads, pipes, valves = [], [], []
YF, YR = W - 50, W - 100  # flow and return pipe lines along the back wall
for a, b, *_ in back_open:
    n = 18
    x0 = (a + b) / 2 - n * 30
    rads += radiator(x0, W, n, -1, "x")
    yc = W - 60 - 55
    valves += [
        cyl(18, 70, (x0 - 70, yc, 720), (1, 0, 0)),
        cyl(24, 60, (x0 - 70, yc, 770)),  # TRV
        cyl(14, 540, (x0 - 70, yc, 180)),
        cyl(18, 70, (x0 + n * 60, yc, 180), (1, 0, 0)),
        hex_head(30, 30, (x0 + n * 60 + 70, yc, 160), (0, 0, 1)),
    ]
for a, b, *_ in right_open:
    n = 18
    y0 = (a + b) / 2 - n * 30
    rads += radiator(y0, L, n, -1, "y")
    xc = L - 60 - 55
    valves += [
        cyl(18, 70, (xc, y0 - 70, 720), (0, 1, 0)),
        cyl(24, 60, (xc, y0 - 70, 770)),
        cyl(14, 540, (xc, y0 - 70, 180)),
    ]
parts["radiators"] = (comp(rads), "#ffffff")
parts["valves"] = (comp(valves), "#ffffff")
anchors["radiators"] = (3500 + 500, W - 175, 690)

# flow and return mains along the skirting of the back and right walls
for z in (110, 160):
    pipes.append(cyl(14, PX + 780 - 600, (600, W - 120, z), (1, 0, 0)))
    pipes.append(cyl(14, W - 2800 - 600, (L - 120, 600, z), (0, 1, 0)))
parts["pipes"] = (comp(pipes), "#ffffff")

# ---------------------------------------------------------------- plant room: boiler, pump, expansion vessel, board
BXc = PX + 900
boiler = [
    cq.Workplane("XY")
    .box(520, 340, 820)
    .edges("|Y")
    .fillet(20)
    .val()
    .translate(cq.Vector(BXc, W - 170, 1550))
]
boiler.append(bx(BXc - 150, BXc + 150, W - 342, W - 340, 1700, 1820))  # display
for k in range(3):
    boiler.append(cyl(14, 4, (BXc - 100 + k * 100, W - 340, 1640), (0, -1, 0)))
for dx in (-120, 0, 120):  # flow, return, cable
    boiler.append(cyl(16 if dx else 12, 800, (BXc + dx, W - 140, 340)))
boiler.append(
    bx(BXc + 200, BXc + 260, W - 140 - 30, W - 140 + 30, 340, 1140)
)  # pressure relief line
pump = [
    cyl(16, 260, (BXc - 120, W - 140, 340 - 260 + 100)),
    cyl(55, 140, (BXc - 120, W - 140 - 30, 500), (0, -1, 0)),
    cyl(50, 90, (BXc - 120, W - 140 - 170, 500), (0, -1, 0)),
    bx(BXc - 170, BXc - 70, W - 340, W - 300, 470, 540),
]
vessel = [
    cyl(170, 380, (BXc + 650, W - 220, 900)),
    place(
        cq.Solid.makeSphere(170, angleDegrees1=0, angleDegrees2=90),
        (BXc + 650, W - 220, 1280),
    ),
    place(
        cq.Solid.makeSphere(170, angleDegrees1=-90, angleDegrees2=0),
        (BXc + 650, W - 220, 900),
    ),
    cyl(12, 400, (BXc + 650, W - 220, 330)),
    cyl(12, 530, (BXc + 120, W - 220, 340), (1, 0, 0)),
]
board = [
    bx(PX + 150, PX + 650, W - 160, W - 0, 1300, 1900),
    bx(PX + 200, PX + 600, W - 170, W - 160, 1350, 1850),
    cyl(14, 1300, (PX + 400, W - 80, 1900)),
    cyl(14, BXc - PX - 400, (PX + 400, W - 80, 2700), (1, 0, 0)),
]
parts["boiler"] = (comp(boiler), "#ffffff")
parts["pump"] = (comp(pump, vessel), "#ffffff")
parts["board"] = (comp(board), "#ffffff")
anchors["boiler"] = (BXc - 200, W - 340, 1400)
anchors["pump"] = (BXc - 120, W - 340, 500)
anchors["water"] = (2700, W - 120, 160)

# ---------------------------------------------------------------- ventilation unit and outdoor sensor on the right wall
VY = 2900
vent = [
    cyl(220, 120, (L - 120, VY, 2550), (-1, 0, 0)),
    cyl(180, 20, (L - 240, VY, 2550), (-1, 0, 0)),
]
for k in range(5):
    vent.append(bx(L - 262, L - 240, VY - 170, VY + 170, 2470 + k * 40, 2480 + k * 40))
parts["vent"] = (comp(vent), "#ffffff")
anchors["vent"] = (L - 250, VY - 100, 2650)

# ---------------------------------------------------------------- office furniture: four desks
desks = []
for dx, dy in ((900, 1300), (3100, 1300), (900, 3300), (3100, 3300)):
    desks += [
        bx(dx, dx + 1600, dy, dy + 800, 720, 750),
        bx(dx, dx + 40, dy, dy + 800, 0, 720),
        bx(dx + 1560, dx + 1600, dy, dy + 800, 0, 720),
        bx(dx + 40, dx + 1560, dy + 700, dy + 720, 300, 700),
    ]
parts["desks"] = (comp(desks), "#ffffff")
