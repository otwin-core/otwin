"""T05 P&ID: river intake, reservoir, pump station, filter, rising main, elevated tank."""

import pid


def draw(p):
    # river intake into the raw-water reservoir
    p.offpage(20, 720, "FROM RIVER INTAKE", direction=1, w=118)
    p.line([(138, 720), (230, 720), (230, 600)], arrows=(0, 1))
    p.gate(180, 720)
    p.label(180, 735, "HV-100", ha="center", fs=6.6, mono=True)
    p.open_tank(110, 430, 190, 160, level=0.72)
    p.tag(205, 418, "TK-101", "RAW-WATER RESERVOIR")
    p.bubble(290, 660, "LT", "101")
    p.tap([(290, 643), (290, 562)])

    # suction, pump, non-return valve
    p.line([(308, 455), (390, 455)], arrows=())
    p.gate(345, 455)
    p.label(345, 470, "HV-101", ha="center", fs=6.6, mono=True)
    p.pump(410, 455, out="up")
    p.tag(410, 382, "P-101", "PUMP STATION")
    p.line([(410, 475), (410, 720), (560, 720), (560, 690)], arrows=(1, 2))
    p.check(410, 520, vertical=True)
    p.line_no(432, 620, "DN200-W-101", rot=90)
    p.bubble(350, 610, "PT", "101")
    p.tap([(367, 610), (410, 610)])

    # pressure sand filter with differential pressure across it
    p.vessel(560, 440, 84, 250, media=True)
    p.tag(655, 640, "F-101", "SAND FILTER")
    p.bubble(482, 610, "PDT", "101")
    p.tap([(482, 627), (482, 720)])
    p.tap([(482, 593), (482, 412), (560, 412)])

    # rising main, flow element and transmitter
    p.line([(560, 440), (560, 400), (760, 400), (760, 760), (782, 760)], arrows=(1, 2, 3))
    p.break_mark(598, 400)
    p.line_no(652, 407, "DN200-W-102 · 1.2 km")
    p.orifice(715, 400)
    p.label(715, 380, "FE-102", ha="center", va="top", fs=6.6, mono=True)
    p.bubble(715, 470, "FT", "102")
    p.tap([(715, 453), (715, 400)])

    # elevated tank on its tower
    p.vessel(840, 620, 116, 190, head=20, level=0.55)
    p.legs(840, 620, 96, 420)
    p.tag(840, 868, "TK-102", "ELEVATED TANK")
    p.label(908, 605, "EL +30.0 m", ha="left", va="top", fs=6.6)
    p.ax.plot([898, 950], [620, 620], color=pid.INK, lw=0.5, ls=(0, (6, 2, 1, 2)))
    p.label(330, 404, "EL 0.0 m", ha="left", va="top", fs=6.6)
    p.ax.plot([330, 380], [415, 415], color=pid.INK, lw=0.5, ls=(0, (6, 2, 1, 2)))
    p.bubble(932, 770, "LT", "102")
    p.tap([(915, 770), (898, 770)])

    # service outlet to the town
    p.line([(860, 620), (860, 300), (660, 300)], arrows=(0, 1))
    p.gate(815, 300)
    p.label(815, 315, "HV-103", ha="center", fs=6.6, mono=True)
    p.offpage(660, 300, "TO TOWN (DEMAND)", direction=-1, w=128)

    # leak scenario at the tank base
    p.line([(898, 700), (945, 700), (945, 664)], lw=0.9)
    p.orifice(922, 700, s=8)
    p.label(922, 712, "RO-102", ha="center", va="bottom", fs=6.6, mono=True)
    p.ax.plot([937, 953, 945, 937], [664, 664, 652, 664], color=pid.INK, lw=0.8)
    p.label(975, 646, "LEAK, 2 cm²", ha="right", va="top", fs=6.2)


rows = [
    ("—", "River intake, gravity line", "PressureSource + Pipe"),
    ("TK-101", "Raw-water reservoir, 400 m²", "Tank  reservoir"),
    ("P-101", "Pump, 47 m shut-off", "Pump  max 0.13 m³/s"),
    ("F-101", "Pressure sand filter", "Filter  1.2e6 Pa·s/m³"),
    ("—", "Rising main DN200, 1.2 km", "Pipe  K = 8.0e6"),
    ("TK-102", "Elevated tank, 300 m²", "Tank  tower, +30 m"),
    ("HV-103", "Service outlet to the town", "FlowSource  demand"),
    ("RO-102", "Leak scenario, 2 cm²", "Orifice  leak"),
    ("LT-101/2", "Level transmitters", "reservoir.level, tower.level"),
    ("FT-102", "Flow transmitter", "pump.flow"),
    ("PDT-101", "Filter differential pressure", "filter.pressure"),
]
