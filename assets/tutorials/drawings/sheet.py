"""Drawing sheet for the tutorial figures: balloons, parts list, title block.

The conventions are those of a SolidWorks/AutoCAD drawing: item balloons with a
leader ending in a dot on the part, a parts list keyed by item number, and an
ISO 7200 style title block.
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Rectangle  # noqa: E402

plt.rcParams["font.family"] = "Liberation Sans"
INK = "#1d1d1f"
GREY = "#6e6e73"
RULE = "#c7c7cc"
VIOLET = "#7a2ffc"

W, H = 16.0, 9.0  # sheet, inches
DPI = 150


def new_sheet():
    fig = plt.figure(figsize=(W, H), dpi=DPI, facecolor="white")
    return fig


def balloon(ax, anchor, label, n, r=None, fs=11):
    """Item balloon at `label` with a leader to `anchor` (data coordinates)."""
    import numpy as np

    a, b = np.asarray(anchor, float), np.asarray(label, float)
    r = r if r is not None else _balloon_r(ax)
    d = a - b
    u = d / (np.hypot(*d) + 1e-9)
    s = b + u * r
    ax.plot(
        [s[0], a[0]], [s[1], a[1]], color=INK, lw=0.7, zorder=20, solid_capstyle="butt"
    )
    ax.add_patch(Circle(a, r * 0.11, color=INK, zorder=21))
    ax.add_patch(Circle(b, r, facecolor="white", edgecolor=INK, lw=0.9, zorder=22))
    ax.text(
        b[0], b[1], str(n), ha="center", va="center", fontsize=fs, color=INK, zorder=23
    )


def _balloon_r(ax):
    """Balloon radius in data units for about 11 pt on the page."""
    fig = ax.figure
    bbox = ax.get_window_extent()
    x0, x1 = ax.get_xlim()
    px_per_unit = bbox.width / abs(x1 - x0)
    return 0.135 * fig.dpi / px_per_unit


def parts_list(
    fig,
    rows,
    x,
    y,
    widths=(0.42, 2.05, 2.9),
    rh=0.27,
    fs=8.6,
    head=("ITEM", "DESCRIPTION", "IN THE MODEL"),
):
    """Parts list with its header at the bottom, as in ISO 7573 (inches from lower left)."""
    ax = fig.add_axes([0, 0, 1, 1], zorder=30)
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    total = sum(widths)
    allrows = list(reversed(rows)) + [head]
    for i, row in enumerate(allrows):
        yy = y + i * rh
        is_head = i == len(allrows) - 1
        if is_head:
            ax.add_patch(
                Rectangle(
                    (x, yy), total, rh, facecolor="#f2f2f4", edgecolor="none", zorder=1
                )
            )
        cx = x
        for j, (txt, w) in enumerate(zip(row, widths, strict=True)):
            ax.text(
                cx + (w / 2 if j == 0 else 0.08),
                yy + rh / 2,
                txt,
                fontsize=fs - (1 if is_head else 0),
                ha="center" if j == 0 else "left",
                va="center",
                color=INK if not is_head else GREY,
                family="Liberation Mono"
                if (j == 2 and not is_head)
                else "Liberation Sans",
                weight="bold" if is_head else "normal",
                zorder=3,
            )
            cx += w
    n = len(allrows)
    ax.add_patch(
        Rectangle((x, y), total, n * rh, fill=False, edgecolor=INK, lw=0.9, zorder=4)
    )
    for i in range(1, n):
        ax.plot(
            [x, x + total],
            [y + i * rh] * 2,
            color=INK if i == n - 1 else RULE,
            lw=0.6 if i == n - 1 else 0.5,
            zorder=4,
        )
    cx = x
    for w in widths[:-1]:
        cx += w
        ax.plot([cx, cx], [y, y + n * rh], color=INK, lw=0.5, zorder=4)
    return ax


def title_block(fig, title, number, view, standard, x=None, y=0.32, w=5.37, h=0.78):
    """Title block, bottom right."""
    x = W - 0.32 - w if x is None else x
    ax = fig.add_axes([0, 0, 1, 1], zorder=31)
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    ax.add_patch(Rectangle((x, y), w, h, fill=False, edgecolor=INK, lw=1.1))
    split = y + h * 0.5
    ax.plot([x, x + w], [split, split], color=INK, lw=0.5)
    c1 = x + 1.05
    ax.plot([c1, c1], [y, y + h], color=INK, lw=0.5)
    ax.text(
        x + 0.12,
        y + h * 0.75,
        "otwin",
        fontsize=13,
        weight="bold",
        color=INK,
        va="center",
    )
    ax.text(
        x + 0.12,
        y + h * 0.25,
        number,
        fontsize=8,
        color=GREY,
        va="center",
        family="Liberation Mono",
    )
    ax.text(c1 + 0.12, y + h * 0.75, title, fontsize=11, color=INK, va="center")
    ax.text(
        c1 + 0.12,
        y + h * 0.25,
        f"{view}   ·   {standard}   ·   NTS   ·   sheet 1/1",
        fontsize=8,
        color=GREY,
        va="center",
    )
    return ax


def frame(fig, m=0.18):
    ax = fig.add_axes([0, 0, 1, 1], zorder=0)
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    ax.add_patch(
        Rectangle((m, m), W - 2 * m, H - 2 * m, fill=False, edgecolor=INK, lw=1.2)
    )
    return ax
