"""T02: 750 V DC feeder, substation to a building, with a DC link and a 750/48 V converter (mm)."""

from cadkit import bx, cabinet, comp, cyl, hex_head

parts = {}
anchors = {}

# ---------------------------------------------------------------- substation: rectifier, DC breaker, feeder cubicle
sub = [bx(-200, 2700, -300, 1100, -150, 0)]  # concrete plinth
sub += cabinet(0, 0, 900, 800, 2200, leaves=1)  # rectifier
sub += cabinet(
    900, 0, 800, 800, 2200, leaves=1, louvres=(False, True), window=True
)  # DC breaker
sub += cabinet(
    1700, 0, 800, 800, 2200, leaves=1, louvres=(False, False), window=True
)  # feeder
sub.append(bx(1080, 1520, -36, -22, 1500, 1720))  # breaker mimic panel
for k in range(3):
    sub.append(cyl(22, 20, (1150 + k * 150, -22, 1350), (0, -1, 0)))
parts["substation"] = (comp(sub), "#ffffff")
anchors["source"] = (450, -40, 1500)
anchors["vt1"] = (2100, -26, 1530)

# ---------------------------------------------------------------- cable trench with the + and - cables, broken to show 2 km
TY0, TY1 = 100, 900  # trench walls (y)
TD = 420  # depth
trench = []
cable = []
segments = [(2500, 4500), (5300, 7100)]
for xa, xb in segments:
    trench += [
        bx(xa, xb, TY0 - 100, TY0, -TD, 0),
        bx(xa, xb, TY1, TY1 + 100, -TD, 0),
        bx(xa, xb, TY0 - 100, TY1 + 100, -TD - 100, -TD),
    ]
    # covers on part of the run, the rest left open
    for x in range(xa, xb - 600, 600):
        if (x - xa) // 600 % 3 == 0:
            trench.append(bx(x + 5, x + 595, TY0 - 100, TY1 + 100, 0, 50))
            for ly in (TY0 + 120, TY1 - 140):
                trench.append(bx(x + 270, x + 330, ly, ly + 20, 50, 70))
    # cable ladder on brackets on the far wall
    for x in range(xa + 150, xb, 500):  # cable cleats on the floor
        trench.append(bx(x, x + 60, TY0 + 200, TY1 - 200, -TD, -TD + 40))
    for y in (TY0 + 330, TY1 - 330):
        cable.append(cyl(40, xb - xa, (xa, y, -TD + 80), (1, 0, 0)))
    cable.append(
        cyl(14, xb - xa, (xa, (TY0 + TY1) / 2, -TD + 54), (1, 0, 0))
    )  # earth conductor
parts["trench"] = (comp(trench), "#ffffff")
parts["cables"] = (comp(cable), "#ffffff")
# riser from the feeder cubicle down into the trench
riser = []
for y in (TY0 + 330, TY1 - 330):
    riser.append(cyl(40, TD - 80 + 100, (2300, y, -TD + 80), (0, 0, 1)))
    riser.append(cyl(40, 200, (2300, y, -TD + 80), (1, 0, 0)))
parts["riser"] = (comp(riser), "#ffffff")
anchors["cable"] = (2950, TY0 + 330, -TD + 120)
BREAK = (4500, 5300)

# ---------------------------------------------------------------- converter station: DC link bay (open) and DC/DC converter
CX = 7300
st = [bx(CX - 200, CX + 4200, -300, 1100, -150, 0)]
st += cabinet(
    CX, 0, 1000, 800, 2200, leaves=1, open_leaf=0, louvres=(False, False)
)  # DC link bay
st += cabinet(CX + 1000, 0, 1200, 800, 2200, leaves=2)  # converter
st += cabinet(
    CX + 2200, 0, 900, 800, 2200, leaves=1, louvres=(False, False), window=True
)  # 48 V board
parts["station"] = (comp(st), "#ffffff")
# capacitor bank inside the open bay: two shelves of cans with terminals
caps = []
for sz in (520, 1220):
    caps.append(bx(CX + 40, CX + 960, 40, 770, sz - 20, sz))
    for i in range(5):
        for j in range(2):
            cx, cy = CX + 140 + i * 180, 260 + j * 260
            caps.append(cyl(75, 420, (cx, cy, sz)))
            for dx in (-28, 28):
                caps.append(hex_head(19, 12, (cx + dx, cy, sz + 420)))
    caps.append(
        bx(CX + 100, CX + 900, 300, 330, sz + 440, sz + 450)
    )  # busbar across the cans
parts["caps"] = (comp(caps), "#ffffff")
anchors["dclink"] = (CX + 320, 190, 1220 + 300)
anchors["conv"] = (CX + 1600, -30, 1200)
anchors["vt2"] = (CX + 2420, -26, 1600)

# ---------------------------------------------------------------- 48 V busbar trunking into the building, and the building corner
# 48 V distribution to the loads: busway over a row of 48 V racks
LX = CX + 3300
bus = [
    bx(CX + 2500, CX + 2800, 250, 550, 2240, 2400),
    bx(CX + 2500, LX + 3000, 250, 550, 2400, 2560),
]
for x in range(int(CX + 3000), int(LX + 3000), 600):
    bus.append(bx(x, x + 40, 230, 570, 2390, 2580))
for k in range(4):
    x0 = LX + k * 700
    bus.append(bx(x0 + 300, x0 + 400, 360, 440, 2200 + 40, 2400))  # tap-off drop
parts["busway"] = (comp(bus), "#ffffff")
anchors["bus"] = (CX + 3000, 250, 2480)
loads = [bx(LX - 200, LX + 3000, -300, 1100, -150, 0)]
for k in range(4):
    x0 = LX + k * 700
    loads += [
        bx(x0, x0 + 680, 0, 1000, 0, 2200),
        bx(x0 - 5, x0 + 685, -5, 1005, 2200, 2240),
    ]
    door = bx(x0 + 20, x0 + 660, -20, 0, 40, 2160)
    for zz in range(140, 2080, 70):  # perforation rows
        door = door.cut(bx(x0 + 80, x0 + 600, -25, 5, zz, zz + 28))
    loads.append(door)
    loads.append(bx(x0 + 600, x0 + 630, -55, -20, 1000, 1220))
parts["loads"] = (comp(loads), "#ffffff")
anchors["load"] = (LX + 1750, -20, 1500)
