"""T10 P&ID: the elevated tank, its level transmitter, the worn service valve and the twin."""

import pid
from matplotlib.patches import Rectangle

INK = pid.INK


def draw(p):
    # inflow from the pump station, measured
    p.offpage(20, 700, "FROM PUMP STATION", direction=1, w=130)
    p.line([(150, 700), (330, 700), (330, 760), (372, 760)], arrows=(0, 1))
    p.orifice(230, 700)
    p.label(230, 680, "FE-101", ha="center", va="top", fs=6.6, mono=True)
    p.bubble(230, 770, "FT", "101")
    p.tap([(230, 753), (230, 700)])

    # elevated tank with level transmitter
    p.vessel(450, 600, 156, 210, head=24, level=0.6)
    p.legs(450, 600, 130, 360)
    p.tag(450, 890, "TK-102", "ELEVATED TANK, 150 m²")
    p.label(536, 585, "EL +30.0 m", ha="left", va="top", fs=6.6)
    p.ax.plot([528, 590], [600, 600], color=INK, lw=0.5, ls=(0, (6, 2, 1, 2)))
    p.bubble(600, 720, "LT", "102")
    p.tap([(583, 720), (528, 720)])

    # service valve with the unknown, wearing coefficient
    p.line([(470, 600), (470, 280), (640, 280)], arrows=(0, 1))
    p.gate(560, 280, s=12)
    p.label(560, 300, "HV-102", ha="center", va="bottom", fs=6.8, mono=True)
    p.label(560, 262, "c_v unknown, wears", ha="center", va="top", fs=6.4)
    p.offpage(640, 280, "TO TOWN", direction=1, w=96)
    p.ax.add_patch(
        Rectangle(
            (360, 248),
            230,
            660,
            fill=False,
            edgecolor="#6e6e73",
            lw=0.7,
            ls=(0, (8, 3, 2, 3)),
            zorder=1,
        )
    )
    p.label(
        362,
        912,
        "ServiceTower (composite)",
        ha="left",
        va="bottom",
        fs=6.4,
        color="#6e6e73",
    )

    # the twin: a computing function fed by the historian
    pid.computer(p.ax, 800, 620, "UY", "102", r=24)
    p.label(800, 586, "DIGITAL TWIN", ha="center", va="top", fs=6.6)
    p.label(
        800,
        572,
        "fit · forecast · envelope",
        ha="center",
        va="top",
        fs=6.2,
        color="#6e6e73",
    )
    p.signal([(617, 720), (800, 720), (800, 644)])
    p.signal([(247, 770), (300, 770), (300, 835), (880, 835), (880, 620), (828, 620)])
    p.bubble(800, 470, "LI", "102F", kind="dcs")
    p.signal([(800, 560), (800, 487)])
    p.label(822, 470, "LEVEL FORECAST, 6 h, WITH RANGE", ha="left", fs=6.4)
    p.label(
        822,
        456,
        "refuses outside the validity envelope",
        ha="left",
        va="top",
        fs=6.0,
        color="#6e6e73",
    )


rows = [
    ("TK-102", "Elevated tank, 150 m², +30 m", "Tank  (in ServiceTower)"),
    ("HV-102", "Service valve, worn", "Valve  c_v fitted to data"),
    ("FT-101", "Inflow from the pump station", "FlowSource  inflow (input)"),
    ("LT-102", "Level transmitter", "tower.tank.level"),
    ("UY-102", "Digital twin", "TwinManifest + Envelope"),
    ("LI-102F", "Level forecast, 6 h ahead", "calibrated range by horizon"),
]
