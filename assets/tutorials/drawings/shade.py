"""SolidWorks-style shaded render ("shaded with edges") of a CadQuery parts dict."""

import os
import tempfile

import numpy as np
import pyvista as pv
import vtk


def render(
    parts,
    view=(1, -1.15, 0.95),
    size=(2200, 1400),
    zoom=1.0,
    edges=True,
    edge_angle=30,
    bg=("#ffffff", "#ffffff"),
    tol=0.25,
    focus=None,
    hide=(),
    opacity=None,
    cut=None,
):
    """Return (RGB image, project(points) -> pixel xy from the top left, plotter)."""
    pv.global_theme.allow_empty_mesh = True
    p = pv.Plotter(off_screen=True, window_size=size, lighting="light_kit")
    p.set_background(bg[0], top=bg[1])
    tmp = tempfile.mkdtemp()
    allpts = []
    for name, (shape, colour) in parts.items():
        if name in hide:
            continue
        s = shape.val() if hasattr(shape, "val") else shape
        f = os.path.join(tmp, f"{name}.stl")
        s.exportStl(f, tolerance=tol, angularTolerance=0.15)
        m = pv.read(f)
        if m.n_points == 0:
            continue
        if cut is not None:
            m = m.clip(normal=cut[0], origin=cut[1], invert=False)
        allpts.append(m.points)
        op = (opacity or {}).get(name, 1.0)
        p.add_mesh(
            m,
            color=colour,
            smooth_shading=True,
            split_sharp_edges=True,
            feature_angle=edge_angle,
            specular=0.35,
            specular_power=30,
            ambient=0.22,
            diffuse=0.85,
            opacity=op,
        )
        if edges and op > 0.6:
            fe = m.extract_feature_edges(
                feature_angle=edge_angle,
                boundary_edges=True,
                non_manifold_edges=False,
                manifold_edges=False,
            )
            if fe.n_points:
                p.add_mesh(fe, color="#141414", line_width=1.25, opacity=op)
    # three-point lighting fixed to the camera, as in a CAD viewport
    p.add_light(
        pv.Light(position=(0.6, -0.4, 1.0), light_type="camera light", intensity=0.35)
    )
    pts = np.vstack(allpts)
    c = (pts.min(0) + pts.max(0)) / 2 if focus is None else np.asarray(focus, float)
    v = np.asarray(view, float)
    v /= np.linalg.norm(v)
    span = np.ptp(pts, 0).max()
    p.camera.focal_point = c
    p.camera.position = c + v * span * 4
    p.camera.up = (0, 0, 1)
    p.enable_parallel_projection()
    p.reset_camera()
    p.camera.Zoom(zoom)
    p.enable_anti_aliasing("ssaa")
    img = p.screenshot(return_img=True)
    ren = p.renderer
    H = img.shape[0]

    def project(points):
        out = []
        coord = vtk.vtkCoordinate()
        coord.SetCoordinateSystemToWorld()
        for q in np.atleast_2d(points):
            coord.SetValue(*map(float, q))
            dx, dy = coord.GetComputedDoubleDisplayValue(ren)
            out.append((dx, H - dy))
        return np.array(out)

    return img, project, p
