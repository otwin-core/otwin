"""T06 P&ID: hypochlorite dosing and a four-cell serpentine chlorine contact tank."""

import pid
from matplotlib.patches import Polygon, Rectangle

INK = pid.INK


def contact_tank(p, x0, y0, w, h, n=4, t=10):
    """Serpentine contact tank in plan: outer walls hatched, baffles alternating."""
    ax = p.ax
    outer = Rectangle(
        (x0 - t, y0 - t),
        w + 2 * t,
        h + 2 * t,
        facecolor="white",
        edgecolor=INK,
        lw=pid.EQ,
        hatch="////",
        zorder=2,
    )
    ax.add_patch(outer)
    ax.add_patch(
        Rectangle((x0, y0), w, h, facecolor="white", edgecolor=INK, lw=pid.EQ, zorder=3)
    )
    cw = w / n
    gap = 70
    for k in range(1, n):
        x = x0 + k * cw
        if not k % 2:  # baffle from the bottom, gap at the top
            ax.add_patch(
                Rectangle(
                    (x - 4, y0),
                    8,
                    h - gap,
                    facecolor="white",
                    edgecolor=INK,
                    lw=0.9,
                    hatch="////",
                    zorder=4,
                )
            )
        else:
            ax.add_patch(
                Rectangle(
                    (x - 4, y0 + gap),
                    8,
                    h - gap,
                    facecolor="white",
                    edgecolor=INK,
                    lw=0.9,
                    hatch="////",
                    zorder=4,
                )
            )
    # flow path
    for k in range(n):
        cx = x0 + (k + 0.5) * cw
        up = k % 2 == 1
        p.ax.annotate(
            "",
            xy=(cx, y0 + h - 40 if up else y0 + 40),
            xytext=(cx, y0 + 40 if up else y0 + h - 40),
            arrowprops=dict(arrowstyle="-|>", color="#6e6e73", lw=0.8, ls=(0, (4, 3))),
            zorder=5,
        )
        p.label(
            cx + 16,
            y0 + h / 2,
            f"CELL {k + 1}",
            ha="center",
            fs=6.4,
            rot=90,
            color="#6e6e73",
        )


def draw(p):
    # effluent in, flow measurement, dosing point, static mixer
    p.offpage(20, 640, "SECONDARY EFFLUENT", direction=1, w=130)
    p.line([(150, 640), (430, 640)], arrows=(0,))
    p.ax.add_patch(
        Rectangle((196, 628), 28, 24, facecolor="white", edgecolor=INK, lw=0.9, zorder=5)
    )
    p.label(210, 640, "M", ha="center", fs=6.5)
    p.label(210, 620, "FE-201", ha="center", va="top", fs=6.6, mono=True)
    p.bubble(210, 712, "FT", "201")
    p.tap([(210, 695), (210, 652)])
    p.injection(300, 640)
    p.ax.add_patch(
        Rectangle((330, 628), 60, 24, facecolor="white", edgecolor=INK, lw=0.9, zorder=5)
    )
    p.ax.plot(
        [330, 345, 360, 375, 390], [628, 652, 628, 652, 628], color=INK, lw=0.7, zorder=6
    )
    p.label(360, 620, "MX-201", ha="center", va="top", fs=6.6, mono=True)

    # contact tank
    contact_tank(p, 440, 470, 380, 230)
    p.line([(430, 640), (446, 640)])
    p.tag(630, 456, "CT-201", "CHLORINE CONTACT TANK, 2600 m³")
    # outlet weir and channel
    p.line([(830, 650), (905, 650)], arrows=(0,))
    p.ax.add_patch(
        Polygon([(820, 635), (838, 635), (838, 665)], closed=True, color=INK, zorder=5)
    )
    p.offpage(905, 650, "OUTFALL", direction=1, w=92)
    p.label(848, 628, "WEIR", ha="left", va="top", fs=6.2)
    p.bubble(880, 712, "AT", "202")
    p.tap([(880, 695), (880, 650)])
    p.label(898, 700, "Cl₂", ha="left", va="center", fs=6.2)

    # hypochlorite storage, bund, metering pump
    p.vessel(150, 250, 110, 170, head=18, level=0.6)
    p.ax.plot(
        [150, 150, 165, 165], [420, 440, 440, 430], color=INK, lw=0.9
    )  # gooseneck vent
    p.ax.add_patch(
        Rectangle((75, 235), 150, 70, fill=False, edgecolor=INK, lw=0.7, ls=(0, (6, 3)))
    )
    p.label(80, 240, "BUND", ha="left", va="bottom", fs=6.0)
    p.tag(150, 228, "TK-201", "NaOCl 12.5 %")
    p.bubble(60, 370, "LT", "201")
    p.tap([(77, 370), (95, 370)])
    p.line([(205, 280), (270, 280)], lw=1.2)
    p.gate(240, 280, s=8)
    p.metering_pump(300, 280)
    p.tag(300, 255, "P-201", "METERING PUMP")
    p.line(
        [(318, 280), (360, 280), (360, 560), (300, 560), (300, 635)],
        lw=1.2,
        arrows=(1, 3),
    )
    p.check(360, 340, vertical=True, s=8)
    p.label(372, 420, "DOSING LINE", ha="left", fs=6.2, rot=90)

    # control: flow-paced dose with residual trim (cascade)
    p.bubble(470, 790, "FIC", "201", kind="dcs")
    p.bubble(760, 790, "AIC", "202", kind="dcs")
    p.signal([(210, 729), (210, 790), (453, 790)])
    p.signal([(880, 729), (880, 790), (777, 790)])
    p.signal([(743, 790), (487, 790)])
    p.label(615, 794, "SP", ha="center", va="bottom", fs=6.0)
    p.signal([(470, 773), (470, 750), (415, 750), (415, 330), (300, 330), (300, 298)])
    p.label(306, 316, "SC", ha="left", fs=6.4)


rows = [
    ("—", "Secondary effluent, 0.35 m³/s", "Dose  effluent organics"),
    ("TK-201", "Sodium hypochlorite storage", "—"),
    ("P-201", "Metering pump, flow-paced", "Dose  hypochlorite"),
    ("CT-201", "Contact tank, 4 cells, 2600 m³", "TanksInSeries  n = 4"),
    ("—", "Chlorine decay, first order", "Reaction  0.4 per hour"),
    ("—", "Chlorine demand of organics", "Reaction  2.0e-2 m³/(mol·s)"),
    ("AT-202", "Residual chlorine at outfall", "Accumulator  discharged_cl"),
    ("FT-201", "Effluent flow", "Q = 0.35 m³/s"),
    ("FIC/AIC", "Dose control, residual trim", "—"),
]
