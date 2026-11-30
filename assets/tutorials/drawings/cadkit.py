"""Small parametric parts library for the tutorial models (mm, Z up)."""

import math

import cadquery as cq
import numpy as np
from OCP.gp import gp_Ax3, gp_Dir, gp_Pnt, gp_Trsf


def _rot_to(axis):
    """Rotation (axis, angle) that takes +Z onto `axis`."""
    a = np.asarray(axis, float)
    a = a / np.linalg.norm(a)
    z = np.array([0, 0, 1.0])
    c = float(np.clip(z @ a, -1, 1))
    if c > 1 - 1e-9:
        return None
    if c < -1 + 1e-9:
        return (1, 0, 0), 180.0
    k = np.cross(z, a)
    return tuple(k / np.linalg.norm(k)), math.degrees(math.acos(c))


def place(shape, at=(0, 0, 0), axis=(0, 0, 1), spin=0.0):
    """Move a shape built along +Z at the origin to `at`, pointing along `axis`."""
    s = shape.val() if isinstance(shape, cq.Workplane) else shape
    if spin:
        s = s.rotate((0, 0, 0), (0, 0, 1), spin)
    r = _rot_to(axis)
    if r is not None:
        s = s.rotate((0, 0, 0), r[0], r[1])
    return s.translate(cq.Vector(*at))


def cyl(r, h, at=(0, 0, 0), axis=(0, 0, 1)):
    return place(cq.Solid.makeCylinder(r, h), at, axis)


def tube(ro, ri, h, at=(0, 0, 0), axis=(0, 0, 1)):
    return place(cq.Solid.makeCylinder(ro, h).cut(cq.Solid.makeCylinder(ri, h)), at, axis)


def box(dx, dy, dz, at=(0, 0, 0), fillet=0.0, fillet_sel="|Z"):
    """Box centred at `at`."""
    w = cq.Workplane("XY").box(dx, dy, dz)
    if fillet:
        w = w.edges(fillet_sel).fillet(fillet)
    return w.val().translate(cq.Vector(*at))


def hex_head(af, k, at=(0, 0, 0), axis=(0, 0, 1), spin=0.0):
    """Hex bolt head or nut, across flats `af`, height `k`, with the 30 deg chamfer."""
    ac = af / math.cos(math.pi / 6)
    prism = cq.Workplane("XY").polygon(6, ac).extrude(k).val()
    cone = cq.Solid.makeCone(ac * 0.5 + k * 0.9, ac * 0.5 - k * 0.25, k)
    head = prism.intersect(cone)
    return place(head, at, axis, spin)


def stud(af, k, length, at, axis):
    """Hex nut with a protruding threaded end."""
    a = np.asarray(axis, float) / np.linalg.norm(axis)
    d = af / 1.6
    nut = hex_head(af, k, at, axis)
    end = cyl(d / 2, k + length, at, axis)
    end = end.fuse(cyl(d / 2 * 0.8, 1.0, tuple(np.asarray(at) + a * (k + length)), axis))
    return nut.fuse(end)


def flange(od, bore, t, n, pcd, bolt_af, at, axis, raised=True, spin=0.0, bolts=True):
    """Weld-neck style flange with bolt holes and hex nuts on the outer face."""
    f = cq.Solid.makeCylinder(od / 2, t)
    if raised:
        f = f.fuse(cq.Solid.makeCylinder(bore / 2 + (od - bore) * 0.18, t + 2))
    f = f.cut(cq.Solid.makeCylinder(bore / 2, t + 4))
    hole = bolt_af / 1.6 * 0.6
    parts = []
    for i in range(n):
        a = 2 * math.pi * i / n + math.pi / n + math.radians(spin)
        f = f.cut(
            cq.Solid.makeCylinder(
                hole, t + 4, cq.Vector(pcd / 2 * math.cos(a), pcd / 2 * math.sin(a), -1)
            )
        )
        if bolts:
            parts.append(
                hex_head(
                    bolt_af,
                    bolt_af * 0.55,
                    (pcd / 2 * math.cos(a), pcd / 2 * math.sin(a), t),
                )
            )
            parts.append(
                cq.Solid.makeCylinder(
                    hole * 0.95,
                    t + bolt_af * 0.55 + 4,
                    cq.Vector(pcd / 2 * math.cos(a), pcd / 2 * math.sin(a), 0),
                )
            )
    for p in parts:
        f = f.fuse(p)
    return place(f, at, axis)


def elbow(r_pipe, r_bend, angle, at, start_axis, bend_toward):
    """Pipe elbow swept from `at` along `start_axis`, turning toward `bend_toward`."""
    # build in local frame: start at origin going +Z, bend toward +X
    a = math.radians(angle)
    arc = cq.Edge.makeThreePointArc(
        cq.Vector(0, 0, 0),
        cq.Vector(r_bend * (1 - math.cos(a / 2)), 0, r_bend * math.sin(a / 2)),
        cq.Vector(r_bend * (1 - math.cos(a)), 0, r_bend * math.sin(a)),
    )
    prof = cq.Wire.makeCircle(r_pipe, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1))
    sol = cq.Solid.sweep(prof, [], cq.Wire.assembleEdges([arc]))
    # orient: local +Z -> start_axis, local +X -> bend_toward
    z = np.asarray(start_axis, float)
    z /= np.linalg.norm(z)
    x = np.asarray(bend_toward, float)
    x = x - (x @ z) * z
    x /= np.linalg.norm(x)

    t = gp_Trsf()
    t.SetDisplacement(gp_Ax3(), gp_Ax3(gp_Pnt(*map(float, at)), gp_Dir(*z), gp_Dir(*x)))
    return sol.moved(cq.Location(t))


def fuse(*shapes):
    out = shapes[0]
    for s in shapes[1:]:
        out = out.fuse(s)
    return out.clean() if hasattr(out, "clean") else out


def comp(*shapes):
    """Group solids without boolean work (touching parts keep their own edges)."""
    flat = []
    for s in shapes:
        if isinstance(s, (list, tuple)):
            flat.extend(s)
        else:
            flat.append(s.val() if isinstance(s, cq.Workplane) else s)
    return cq.Compound.makeCompound(flat)


def bx(x0, x1, y0, y1, z0, z1):
    """Box from corner coordinates."""
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def cabinet(
    x0,
    y0,
    w,
    d,
    h,
    z0=0,
    leaves=1,
    louvres=(True, True),
    front=-1,
    open_leaf=None,
    handle=True,
    plinth=100,
    window=None,
):
    """Floor-standing enclosure, front face at y0 (front=-1 means the door faces -Y).

    Returns a list of solids. `open_leaf`: index of a leaf drawn open by 100 deg."""
    out = [
        bx(x0, x0 + w, y0, y0 + d, z0, z0 + plinth),
        bx(x0, x0 + w, y0, y0 + d, z0 + plinth, z0 + h),
        bx(x0 - 10, x0 + w + 10, y0 - 10, y0 + d + 10, z0 + h, z0 + h + 40),
    ]
    if open_leaf is not None:
        out[1] = out[1].cut(
            bx(x0 + 30, x0 + w - 30, y0 - 1, y0 + d - 30, z0 + plinth + 30, z0 + h - 30)
        )
    lw = w / leaves
    for i in range(leaves):
        a, b = x0 + i * lw + 8, x0 + (i + 1) * lw - 8
        za, zb = z0 + plinth + 10, z0 + h - 10
        leaf = [bx(a, b, y0 - 22, y0, za, zb)]
        if handle:
            hx = b - 60 if i % 2 == 0 else a + 40
            leaf.append(
                bx(hx, hx + 20, y0 - 60, y0 - 22, z0 + h * 0.48, z0 + h * 0.48 + 160)
            )
        if louvres[0]:
            for z in range(int(za + 120), int(za + 560), 45):
                leaf.append(bx(a + 90, b - 90, y0 - 32, y0 - 22, z, z + 22))
        if louvres[1]:
            for z in range(int(zb - 560), int(zb - 120), 45):
                leaf.append(bx(a + 90, b - 90, y0 - 32, y0 - 22, z, z + 22))
        if window is not None and i == 0:
            wz = z0 + h * 0.62
            leaf.append(bx(a + 120, b - 120, y0 - 26, y0 - 22, wz, wz + 220))
        if open_leaf == i:
            hinge = cq.Vector(a, y0, 0)
            leaf = [s.rotate(hinge, hinge + cq.Vector(0, 0, 1), -100) for s in leaf]
        out += leaf
    return out
