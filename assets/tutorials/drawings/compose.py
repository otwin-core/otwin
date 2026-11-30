"""Compose a tutorial figure: drawing, balloons, parts list, title block."""

import numpy as np
import sheet as sh


def figure(
    out,
    *,
    image=None,
    lines=None,
    anchors,
    labels,
    rows,
    title,
    number,
    view,
    standard,
    draw_box=(0.3, 0.3, 10.0, 8.4),
    list_xy=(10.31, 1.32),
    widths=(0.42, 1.9, 3.05),
    pad=0.04,
    valign="center",
    extra=None,
):
    """`anchors`: item -> 2-D point in drawing coords (pixels for an image, mm for lines).
    `labels`: item -> (u, v) position in [0,1]^2 of the drawing box for the balloon."""
    fig = sh.new_sheet()
    sh.frame(fig)
    x0, y0, w, h = draw_box
    ax = fig.add_axes([x0 / sh.W, y0 / sh.H, w / sh.W, h / sh.H], zorder=5)
    ax.axis("off")
    if image is not None:
        H, Wd = image.shape[:2]
        ax.imshow(image, extent=(0, Wd, H, 0), interpolation="lanczos")
        # crop to content
        ys, xs = np.nonzero(_content_mask(image))
        bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max()
        _fit(ax, bx0, bx1, by1, by0, w, h, pad, invert=True, valign=valign)
    else:
        import lineart as la

        la.draw(ax, lines)
        (bx0, by0), (bx1, by1) = la.bounds(lines)
        _fit(ax, bx0, bx1, by0, by1, w, h, pad, valign=valign)
    ax.set_aspect("equal")
    if extra is not None:
        extra(ax)
    xl, yl = ax.get_xlim(), ax.get_ylim()
    for k, a in anchors.items():
        u, v = labels[k]
        lx = xl[0] + u * (xl[1] - xl[0])
        ly = yl[0] + v * (yl[1] - yl[0])
        sh.balloon(ax, a, (lx, ly), k)
    sh.parts_list(fig, rows, list_xy[0], list_xy[1], widths=widths)
    sh.title_block(fig, title, number, view, standard)
    fig.savefig(out, dpi=sh.DPI, facecolor="white")
    return fig


def _content_mask(img):
    """Pixels that differ from the vertical background gradient."""
    rgb = img[..., :3].astype(int)
    bg = np.stack([rgb[:, :6].mean(1)] * rgb.shape[1], axis=1)
    return np.abs(rgb - bg).sum(2) > 24


def _fit(ax, x0, x1, y0, y1, w, h, pad, invert=False, valign="center"):
    dx, dy = x1 - x0, abs(y1 - y0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ar = w / h
    top = max(y0, y1) if not invert else min(y0, y1)
    if dx / dy > ar:
        dy = dx / ar
    else:
        dx = dy * ar
    dx *= 1 + 2 * pad
    dy *= 1 + 2 * pad
    if valign == "top":
        m = pad * dx
        cy = (top + m - dy / 2) if not invert else (top - m + dy / 2)
    ax.set_xlim(cx - dx / 2, cx + dx / 2)
    if invert:
        ax.set_ylim(cy + dy / 2, cy - dy / 2)
    else:
        ax.set_ylim(cy - dy / 2, cy + dy / 2)
