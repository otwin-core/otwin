"""P&ID symbols after ISO 10628-2 (equipment, valves, lines) and ISA-5.1 (instruments).

Drawing units are arbitrary millimetres on a 1000 x 840 field. Line weights follow
the usual P&ID hierarchy: main process lines heavy, equipment medium, instrument
connections and signals thin, signals dashed.
"""

import numpy as np
import sheet as sh
from matplotlib.patches import Arc, Circle, Polygon, Rectangle

INK = sh.INK
PROC, EQ, THIN = 1.7, 1.15, 0.6
SIG = dict(lw=0.7, ls=(0, (5, 2.5)), color=INK)
FS = 7.6


class PID:
    def __init__(self, ax):
        self.ax = ax

    # ------------------------------------------------------------------ lines
    def line(self, pts, lw=PROC, arrows=(), **kw):
        pts = np.asarray(pts, float)
        self.ax.plot(
            pts[:, 0],
            pts[:, 1],
            color=INK,
            lw=lw,
            solid_capstyle="butt",
            solid_joinstyle="miter",
            zorder=3,
            **kw,
        )
        for i in arrows:  # flow arrow at the middle of segment i
            a, b = pts[i], pts[i + 1]
            self.arrow((a + b) / 2, b - a)

    def arrow(self, at, d, size=9):
        d = np.asarray(d, float) / np.linalg.norm(d)
        n = np.array([-d[1], d[0]])
        at = np.asarray(at, float)
        tri = [
            at + d * size * 0.6,
            at - d * size * 0.6 + n * size * 0.45,
            at - d * size * 0.6 - n * size * 0.45,
        ]
        self.ax.add_patch(Polygon(tri, closed=True, color=INK, zorder=4))

    def signal(self, pts):
        pts = np.asarray(pts, float)
        self.ax.plot(pts[:, 0], pts[:, 1], zorder=2, **SIG)

    def tap(self, pts):
        """Instrument process connection, thin solid."""
        pts = np.asarray(pts, float)
        self.ax.plot(pts[:, 0], pts[:, 1], color=INK, lw=THIN, zorder=2)

    def label(
        self, x, y, text, ha="left", va="center", fs=FS, rot=0, mono=False, color=INK
    ):
        self.ax.text(
            x,
            y,
            text,
            ha=ha,
            va=va,
            fontsize=fs,
            rotation=rot,
            color=color,
            zorder=6,
            family="Liberation Mono" if mono else "Liberation Sans",
        )

    def line_no(self, x, y, text, rot=0):
        self.label(x, y, text, ha="center", va="bottom", fs=6.6, rot=rot, mono=True)

    def offpage(self, x, y, text, direction=1, w=110, h=26):
        """Off-sheet connector (arrow pentagon), pointing in flow direction."""
        if direction > 0:
            p = [
                (x, y - h / 2),
                (x + w - 14, y - h / 2),
                (x + w, y),
                (x + w - 14, y + h / 2),
                (x, y + h / 2),
            ]
        else:
            p = [
                (x, y - h / 2),
                (x - w + 14, y - h / 2),
                (x - w, y),
                (x - w + 14, y + h / 2),
                (x, y + h / 2),
            ]
        self.ax.add_patch(
            Polygon(p, closed=True, fill=False, edgecolor=INK, lw=EQ, zorder=4)
        )
        cx = x + (w - 14) / 2 if direction > 0 else x - (w - 14) / 2
        self.label(cx, y, text, ha="center", fs=6.6)

    def break_mark(self, x, y, vertical=False, s=9):
        """Double slash on a long line: the run is not drawn to scale."""
        for dx in (-4, 4):
            if vertical:
                self.ax.plot(
                    [x - s, x + s], [y + dx - 5, y + dx + 5], color=INK, lw=1.0, zorder=5
                )
            else:
                self.ax.plot(
                    [x + dx - 5, x + dx + 5], [y - s, y + s], color=INK, lw=1.0, zorder=5
                )
        self.ax.add_patch(
            Rectangle(
                (x - 9, y - 3) if not vertical else (x - 3, y - 9),
                18 if not vertical else 6,
                6 if not vertical else 18,
                color="white",
                zorder=4,
            )
        )

    # ------------------------------------------------------------------ equipment
    def tag(self, x, y, tag, desc=None):
        self.label(x, y, tag, ha="center", va="top", fs=8.2, mono=True)
        if desc:
            self.label(x, y - 14, desc, ha="center", va="top", fs=6.6)

    def open_tank(self, x0, y0, w, h, level=0.7, t=8):
        """Open concrete basin, wall thickness shown, water level marker."""
        ax = self.ax
        outer = [
            (x0 - t, y0 + h),
            (x0 - t, y0 - t),
            (x0 + w + t, y0 - t),
            (x0 + w + t, y0 + h),
        ]
        inner = [(x0, y0 + h), (x0, y0), (x0 + w, y0), (x0 + w, y0 + h)]
        ax.add_patch(
            Polygon(
                outer + inner[::-1],
                closed=True,
                facecolor="white",
                edgecolor=INK,
                lw=EQ,
                hatch="////",
                zorder=3,
            )
        )
        self._level(x0, x0 + w, y0 + h * level)

    def _level(self, xa, xb, yl):
        self.ax.plot([xa + 4, xb - 4], [yl, yl], color=INK, lw=0.6, zorder=3)
        xm = xb - 30
        self.ax.add_patch(
            Polygon(
                [(xm - 6, yl + 10), (xm + 6, yl + 10), (xm, yl)],
                closed=True,
                fill=False,
                edgecolor=INK,
                lw=0.7,
                zorder=4,
            )
        )
        for k, half in enumerate((9, 6, 3)):
            self.ax.plot(
                [xm - half, xm + half], [yl - 5 - 4 * k] * 2, color=INK, lw=0.6, zorder=3
            )

    def vessel(self, cx, y0, w, h, head=None, level=None, media=False):
        """Vertical vessel with semi-elliptical heads (ISO 10628 symbol 'vessel, general')."""
        ax = self.ax
        head = head if head is not None else w * 0.25
        x0 = cx - w / 2
        ax.add_patch(
            Rectangle(
                (x0, y0 + head),
                w,
                h - 2 * head,
                fill=False,
                edgecolor=INK,
                lw=EQ,
                zorder=3,
            )
        )
        ax.add_patch(
            Arc(
                (cx, y0 + h - head),
                w,
                2 * head,
                theta1=0,
                theta2=180,
                edgecolor=INK,
                lw=EQ,
                zorder=3,
            )
        )
        ax.add_patch(
            Arc(
                (cx, y0 + head),
                w,
                2 * head,
                theta1=180,
                theta2=360,
                edgecolor=INK,
                lw=EQ,
                zorder=3,
            )
        )
        ax.add_patch(
            Rectangle((x0 + 1, y0 + head), w - 2, h - 2 * head, color="white", zorder=2)
        )
        if media:  # filter bed: support grid and media
            yb, yt = y0 + head + 0.12 * h, y0 + head + 0.45 * h
            ax.add_patch(
                Rectangle(
                    (x0, yb),
                    w,
                    yt - yb,
                    facecolor="white",
                    edgecolor=INK,
                    lw=0.6,
                    hatch="...",
                    zorder=3,
                )
            )
            ax.plot(
                [x0, x0 + w],
                [yb - 6, yb - 6],
                color=INK,
                lw=0.6,
                ls=(0, (2, 2)),
                zorder=3,
            )
        if level is not None:
            self._level(x0, x0 + w, y0 + head + level * (h - 2 * head))

    def legs(self, cx, y_top, w, y_ground, n_braces=3):
        """Elevated tank tower: four legs in elevation with cross bracing."""
        ax = self.ax
        xl, xr = cx - w / 2, cx + w / 2
        bl, br = cx - w / 2 - 22, cx + w / 2 + 22
        ax.plot([xl, bl], [y_top, y_ground], color=INK, lw=EQ, zorder=3)
        ax.plot([xr, br], [y_top, y_ground], color=INK, lw=EQ, zorder=3)
        ys = np.linspace(y_top, y_ground, n_braces + 1)
        for a, b in zip(ys[:-1], ys[1:], strict=True):
            fa = (y_top - a) / (y_top - y_ground)
            fb = (y_top - b) / (y_top - y_ground)
            la, ra = xl + (bl - xl) * fa, xr + (br - xr) * fa
            lb, rb = xl + (bl - xl) * fb, xr + (br - xr) * fb
            ax.plot([la, rb], [a, b], color=INK, lw=0.5, zorder=2)
            ax.plot([ra, lb], [a, b], color=INK, lw=0.5, zorder=2)
            ax.plot([lb, rb], [b, b], color=INK, lw=0.5, zorder=2)
        ax.plot([bl - 25, br + 25], [y_ground, y_ground], color=INK, lw=EQ, zorder=3)
        for x in np.arange(bl - 22, br + 25, 9):
            ax.plot([x, x - 7], [y_ground, y_ground - 7], color=INK, lw=0.4, zorder=2)

    def pump(self, cx, cy, r=20, out="up", motor="down"):
        """Centrifugal pump (ISO 10628): circle, triangle pointing to the discharge."""
        ax = self.ax
        ax.add_patch(
            Circle((cx, cy), r, facecolor="white", edgecolor=INK, lw=EQ, zorder=5)
        )
        if out == "up":
            tri = [
                (cx - r * 0.87, cy - r * 0.5),
                (cx + r * 0.87, cy - r * 0.5),
                (cx, cy + r),
            ]
        elif out == "right":
            tri = [
                (cx - r * 0.5, cy + r * 0.87),
                (cx - r * 0.5, cy - r * 0.87),
                (cx + r, cy),
            ]
        else:
            tri = [
                (cx - r * 0.87, cy + r * 0.5),
                (cx + r * 0.87, cy + r * 0.5),
                (cx, cy - r),
            ]
        ax.add_patch(
            Polygon(tri, closed=True, fill=False, edgecolor=INK, lw=0.8, zorder=6)
        )
        if motor:
            my = cy - r - 34 if motor == "down" else cy + r + 34
            ax.plot(
                [cx, cx],
                [
                    cy - r if motor == "down" else cy + r,
                    my + (12 if motor == "down" else -12),
                ],
                color=INK,
                lw=0.8,
                ls=(0, (3, 2)),
                zorder=4,
            )
            ax.add_patch(
                Circle((cx, my), 12, facecolor="white", edgecolor=INK, lw=0.9, zorder=5)
            )
            self.label(cx, my, "M", ha="center", fs=7)

    def metering_pump(self, cx, cy, r=18):
        """Positive-displacement (diaphragm) metering pump."""
        ax = self.ax
        ax.add_patch(
            Circle((cx, cy), r, facecolor="white", edgecolor=INK, lw=EQ, zorder=5)
        )
        ax.add_patch(
            Polygon(
                [
                    (cx - r * 0.5, cy + r * 0.87),
                    (cx - r * 0.5, cy - r * 0.87),
                    (cx + r, cy),
                ],
                closed=True,
                fill=False,
                edgecolor=INK,
                lw=0.8,
                zorder=6,
            )
        )
        ax.plot([cx - r, cx - r - 14], [cy, cy], color=INK, lw=0.8, zorder=5)
        ax.add_patch(
            Rectangle(
                (cx - r - 34, cy - 10),
                20,
                20,
                facecolor="white",
                edgecolor=INK,
                lw=0.9,
                zorder=5,
            )
        )
        self.label(cx - r - 24, cy, "M", ha="center", fs=6.5)

    # ------------------------------------------------------------------ valves and line items
    def gate(self, cx, cy, vertical=False, s=10, closed=False):
        ax = self.ax
        if not vertical:
            p1 = [(cx - s, cy - s * 0.6), (cx - s, cy + s * 0.6), (cx, cy)]
            p2 = [(cx + s, cy - s * 0.6), (cx + s, cy + s * 0.6), (cx, cy)]
        else:
            p1 = [(cx - s * 0.6, cy - s), (cx + s * 0.6, cy - s), (cx, cy)]
            p2 = [(cx - s * 0.6, cy + s), (cx + s * 0.6, cy + s), (cx, cy)]
        for p in (p1, p2):
            ax.add_patch(
                Polygon(
                    p,
                    closed=True,
                    facecolor=INK if closed else "white",
                    edgecolor=INK,
                    lw=0.9,
                    zorder=5,
                )
            )

    def check(self, cx, cy, vertical=True, s=10, up=True):
        """Non-return valve: valve body with flow arrow, ISO 10628."""
        self.gate(cx, cy, vertical, s)
        ax = self.ax
        if vertical:
            ax.add_patch(
                Polygon(
                    [
                        (cx - s * 0.6, cy - s if up else cy + s),
                        (cx + s * 0.6, cy - s if up else cy + s),
                        (cx, cy),
                    ],
                    closed=True,
                    color=INK,
                    zorder=6,
                )
            )
        else:
            ax.add_patch(
                Polygon(
                    [(cx - s, cy - s * 0.6), (cx - s, cy + s * 0.6), (cx, cy)],
                    closed=True,
                    color=INK,
                    zorder=6,
                )
            )

    def control_valve(self, cx, cy, vertical=False, s=10):
        """Globe body with diaphragm actuator; returns the actuator top for the signal."""
        self.gate(cx, cy, vertical, s)
        ax = self.ax
        if not vertical:
            ax.plot([cx, cx], [cy, cy + 22], color=INK, lw=0.8, zorder=5)
            ax.add_patch(
                Arc(
                    (cx, cy + 22),
                    22,
                    18,
                    theta1=0,
                    theta2=180,
                    edgecolor=INK,
                    lw=0.9,
                    zorder=5,
                )
            )
            ax.plot([cx - 11, cx + 11], [cy + 22, cy + 22], color=INK, lw=0.9, zorder=5)
            return (cx, cy + 31)
        ax.plot([cx, cx - 22], [cy, cy], color=INK, lw=0.8, zorder=5)
        ax.add_patch(
            Arc(
                (cx - 22, cy),
                18,
                22,
                theta1=90,
                theta2=270,
                edgecolor=INK,
                lw=0.9,
                zorder=5,
            )
        )
        ax.plot([cx - 22, cx - 22], [cy - 11, cy + 11], color=INK, lw=0.9, zorder=5)
        return (cx - 31, cy)

    def orifice(self, cx, cy, vertical=False, s=12):
        ax = self.ax
        for d in (-3, 3):
            if vertical:
                ax.plot([cx - s, cx + s], [cy + d, cy + d], color=INK, lw=1.0, zorder=5)
            else:
                ax.plot([cx + d, cx + d], [cy - s, cy + s], color=INK, lw=1.0, zorder=5)
        if vertical:
            ax.add_patch(Rectangle((cx - 4, cy - 3), 8, 6, color="white", zorder=4))
        else:
            ax.add_patch(Rectangle((cx - 3, cy - 4), 6, 8, color="white", zorder=4))

    def injection(self, cx, cy, s=7):
        """Injection quill / dosing point."""
        self.ax.add_patch(Circle((cx, cy), s * 0.5, color=INK, zorder=6))

    # ------------------------------------------------------------------ instruments (ISA-5.1)
    def bubble(self, cx, cy, letters, number, kind="field", r=17):
        """kind: 'field' (no line), 'panel' (solid line, main control room), 'dcs' (circle in square)."""
        ax = self.ax
        if kind == "dcs":
            ax.add_patch(
                Rectangle(
                    (cx - r, cy - r),
                    2 * r,
                    2 * r,
                    facecolor="white",
                    edgecolor=INK,
                    lw=0.8,
                    zorder=7,
                )
            )
        ax.add_patch(
            Circle((cx, cy), r, facecolor="white", edgecolor=INK, lw=0.9, zorder=7)
        )
        if kind in ("panel", "dcs"):
            ax.plot([cx - r, cx + r], [cy, cy], color=INK, lw=0.8, zorder=8)
        ax.text(
            cx,
            cy + r * 0.38,
            letters,
            ha="center",
            va="center",
            fontsize=6.9,
            color=INK,
            zorder=9,
            family="Liberation Sans",
            weight="bold",
        )
        ax.text(
            cx,
            cy - r * 0.42,
            number,
            ha="center",
            va="center",
            fontsize=6.4,
            color=INK,
            zorder=9,
            family="Liberation Sans",
        )
        return (cx, cy)


def sheet(
    out,
    draw,
    rows,
    title,
    number,
    standard="ISO 10628-2  ·  ISA-5.1",
    list_xy=(10.31, 1.32),
    box=(0.3, 0.3, 10.0, 8.4),
    widths=(0.62, 1.95, 2.85),
    yoff=0,
):
    """A P&ID sheet: frame, drawing field 1000 x 840 units, equipment list, title block."""
    fig = sh.new_sheet()
    sh.frame(fig)
    bx0, by0, w, h = box
    ax = fig.add_axes([bx0 / sh.W, by0 / sh.H, w / sh.W, h / sh.H], zorder=5)
    ax.set_xlim(0, 1000 * w / 10.0)
    ax.set_ylim(yoff, yoff + 840 * h / 8.4)
    ax.set_aspect("equal")
    ax.axis("off")
    draw(PID(ax))
    sh.parts_list(
        fig,
        rows,
        list_xy[0],
        list_xy[1],
        widths=widths,
        head=("TAG", "DESCRIPTION", "IN THE MODEL"),
    )
    sh.title_block(fig, title, number, "P&ID", standard)
    fig.savefig(out, dpi=sh.DPI, facecolor="white")


def computer(ax, cx, cy, letters, number, r=20):
    """ISA-5.1 computer function: hexagon."""
    import math

    pts = [
        (cx + r * 1.15 * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
        for a in range(0, 360, 60)
    ]
    ax.add_patch(
        Polygon(pts, closed=True, facecolor="white", edgecolor=INK, lw=0.9, zorder=7)
    )
    ax.plot([cx - r * 1.15, cx + r * 1.15], [cy, cy], color=INK, lw=0.8, zorder=8)
    ax.text(
        cx,
        cy + r * 0.4,
        letters,
        ha="center",
        va="center",
        fontsize=6.9,
        weight="bold",
        color=INK,
        zorder=9,
    )
    ax.text(
        cx,
        cy - r * 0.42,
        number,
        ha="center",
        va="center",
        fontsize=6.4,
        color=INK,
        zorder=9,
    )
