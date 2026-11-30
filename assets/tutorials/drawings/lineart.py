"""Hidden-line isometric drawings from CadQuery models (OCCT exact HLR).

Edges are split the way a draughtsman would weight them (ISO 128-20):
silhouettes and outlines thick, sharp feature edges medium, tangent (smooth)
edges thin. Hidden lines are removed.
"""

import logging

import cadquery as cq
import numpy as np
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

logger = logging.getLogger(__name__)


def _unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def projector(view):
    """Parallel projection looking along -view, world Z drawn up."""
    n = _unit(view)
    x = _unit(np.cross([0, 0, 1], n))
    ax = gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*n), gp_Dir(*x))
    return HLRAlgo_Projector(ax), n, x, np.cross(n, x)


def _polylines(compound, defl):
    out = []
    if compound is None or compound.IsNull():
        return out
    exp = TopExp_Explorer(compound, TopAbs_EDGE)
    while exp.More():
        e = TopoDS.Edge_s(exp.Current())
        try:
            c = BRepAdaptor_Curve(e)
            d = GCPnts_QuasiUniformDeflection(c, defl)
            if d.IsDone() and d.NbPoints() > 1:
                pts = [d.Value(i) for i in range(1, d.NbPoints() + 1)]
                out.append(np.array([[p.X(), p.Y()] for p in pts]))
        except Exception:
            logger.exception("Skipping edge during polyline generation")
        exp.Next()
    return out


def hlr(shapes, view=(1, -1, 1), defl=0.3):
    """Return dict(outline=[...], sharp=[...], smooth=[...]) of 2-D polylines."""
    algo = HLRBRep_Algo()
    for s in shapes:
        s = s.val() if isinstance(s, cq.Workplane) else s
        s = s.wrapped if hasattr(s, "wrapped") else s
        algo.Add(s)
    proj, *_ = projector(view)
    algo.Projector(proj)
    algo.Update()
    algo.Hide()
    h = HLRBRep_HLRToShape(algo)
    return {
        "outline": _polylines(h.OutLineVCompound(), defl),
        "sharp": _polylines(h.VCompound(), defl),
        "smooth": _polylines(h.Rg1LineVCompound(), defl),
    }


def to2d(p, view=(1, -1, 1)):
    """Project a 3-D point with the same projector, for leaders and labels."""
    _, n, x, y = projector(view)
    p = np.asarray(p, float)
    return np.array([p @ x, p @ y])


# ISO 128 pen widths in points at the final figure size
PEN = {"outline": 1.05, "sharp": 0.62, "smooth": 0.28}
INK = "#1d1d1f"


def draw(ax, lines, pens=PEN, ink=INK, zorder=2):
    for kind in ("smooth", "sharp", "outline"):
        for pl in lines[kind]:
            ax.plot(
                pl[:, 0],
                pl[:, 1],
                color=ink,
                lw=pens[kind],
                solid_capstyle="round",
                solid_joinstyle="round",
                zorder=zorder,
            )


def bounds(lines):
    pts = np.vstack([pl for k in lines for pl in lines[k]])
    return pts.min(0), pts.max(0)
