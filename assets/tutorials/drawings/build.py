"""Build the tutorial drawings: one sheet per tutorial, in the language of its discipline.

* Mechanical equipment (T03, T04, T08, T09): a parametric CAD model (CadQuery,
  OpenCASCADE) rendered shaded with edges, as a SolidWorks viewport shows it.
* Electrical and building installations (T01, T02, T07): the same kind of CAD
  model drawn as an isometric hidden-line view, ISO 5456-3, with ISO 128 pen
  widths.
* Water and process plant (T05, T06, T10): a P&ID, ISO 10628-2 equipment and
  ISA-5.1 instrument symbols.

Every sheet carries item balloons, a parts or equipment list that names the
Otwin component each item becomes, and a title block. Run::

    xvfb-run -a python assets/tutorials/drawings/build.py          # all ten
    xvfb-run -a python assets/tutorials/drawings/build.py 03 08    # some

The shaded renders need an OpenGL context, hence ``xvfb-run`` on a headless
machine. Dependencies: ``pip install cadquery pyvista matplotlib numpy``.
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE.parents[2] / "tutorials" / "images"

import compose  # noqa: E402
import lineart as la  # noqa: E402
import pid  # noqa: E402

# ---------------------------------------------------------------- extras drawn on top of a view


def _t02_breaks(m, view):
    def draw(ax):
        for x in m.BREAK:
            a = la.to2d((x, m.TY0 - 160, 30), view)
            b = la.to2d((x, m.TY1 + 160, 30), view)
            d = b - a
            n = np.array([-d[1], d[0]]) / np.hypot(*d)
            pts = np.array(
                [
                    a,
                    a + d * 0.44,
                    a + d * 0.48 + n * 60,
                    a + d * 0.52 - n * 60,
                    a + d * 0.56,
                    b,
                ]
            )
            ax.plot(pts[:, 0], pts[:, 1], color=compose.sh.INK, lw=0.7, zorder=6)
        c = la.to2d(((m.BREAK[0] + m.BREAK[1]) / 2, (m.TY0 + m.TY1) / 2, 0), view)
        ax.text(
            c[0],
            c[1] + 700,
            "2 km",
            ha="center",
            va="bottom",
            fontsize=10.5,
            color=compose.sh.INK,
        )

    return draw


def _t07_sections(m, view):
    """Cut faces of the near walls, hatched per ISO 128-50: block, insulation, render."""
    from matplotlib.patches import Polygon

    def spans(lo, hi, holes):
        out, a = [], lo
        for h0, h1, *_ in sorted(holes):
            out.append((a, h0))
            a = h1
        out.append((a, hi))
        return [(p, q) for p, q in out if q > p]

    styles = [
        dict(facecolor="white", hatch="////", edgecolor=compose.sh.INK, lw=0),
        dict(facecolor="white", hatch="xxxx", edgecolor="#9a9aa0", lw=0),
        dict(facecolor="#d0d0d4", edgecolor="none", lw=0),
    ]
    off = [0, m.T_IN, m.T_IN + m.T_INS, m.T]
    z = m.CUT

    def draw(ax):
        for a, b in spans(-m.T, m.L + m.T, m.front_open):
            for k in range(3):
                q = [
                    (a, -off[k], z),
                    (b, -off[k], z),
                    (b, -off[k + 1], z),
                    (a, -off[k + 1], z),
                ]
                ax.add_patch(
                    Polygon(
                        [la.to2d(p, view) for p in q], closed=True, zorder=3, **styles[k]
                    )
                )
        for a, b in spans(0, m.W, m.left_open):
            for k in range(3):
                q = [
                    (-off[k], a, z),
                    (-off[k], b, z),
                    (-off[k + 1], b, z),
                    (-off[k + 1], a, z),
                ]
                ax.add_patch(
                    Polygon(
                        [la.to2d(p, view) for p in q], closed=True, zorder=3, **styles[k]
                    )
                )

    return draw


# ---------------------------------------------------------------- the ten sheets

SHEETS = {
    "01": dict(
        kind="iso",
        mod="t01_bess",
        view=(-1, -1.7, 0.8),
        title="Battery energy storage container, 2 MWh",
        number="OTW-T01-001",
        standard="ISO 5456-3",
        viewname="Isometric cutaway",
        layout=dict(draw_box=(0.3, 0.3, 15.4, 8.4)),
        items=[
            ("rack", "Battery rack, 768 V, LFP", "Battery  2600 Ah  R=12 mΩ"),
            ("module", "Module, 30 cells, air-cooled", "Convection  4000 W/K"),
            ("air", "Container air and cabinets", "ThermalMass  1.0e6 J/K"),
            ("hvac", "Rooftop HVAC unit", "HeatSource  hvac (input)"),
            ("envelope", "Container envelope, 40 ft", "ThermalResistance  60 W/K"),
            ("pcs", "Power conversion system", "CurrentSource  pcs (input)"),
            ("combiner", "DC combiner and fire panel", "—"),
        ],
        labels={
            "rack": (0.27, 0.90),
            "module": (0.47, 0.92),
            "air": (0.36, 0.30),
            "hvac": (0.64, 0.93),
            "envelope": (0.84, 0.93),
            "pcs": (0.97, 0.86),
            "combiner": (0.07, 0.84),
        },
    ),
    "02": dict(
        kind="iso",
        mod="t02_feeder",
        view=(-1, -1.5, 1.05),
        extra=_t02_breaks,
        title="DC distribution feeder, 750 V / 48 V",
        number="OTW-T02-001",
        standard="ISO 5456-3",
        viewname="Isometric view",
        layout=dict(draw_box=(0.3, 0.3, 15.4, 8.4), list_xy=(0.5, 9.0 - 0.45 - 9 * 0.27)),
        items=[
            ("source", "Rectifier and DC switchgear", "VoltageSource  750 V"),
            ("cable", "Feeder, 2 km, 240 mm² Al", "Resistor 0.20 Ω + Inductor 2 mH"),
            ("dclink", "DC link capacitor bank", "Capacitor  10 mF"),
            ("conv", "DC/DC converter 750/48 V", "Transformer  ratio 48/750"),
            ("bus", "48 V busway", "—"),
            ("load", "48 V loads", "CurrentSource + Resistor 24 Ω"),
            ("vt1", "Voltage transmitter, 750 V", "dc_link.v"),
            ("vt2", "Voltage transmitter, 48 V", "load.v"),
        ],
        labels={
            "source": (0.03, 0.22),
            "cable": (0.30, 0.10),
            "dclink": (0.47, 0.70),
            "conv": (0.60, 0.86),
            "bus": (0.66, 0.97),
            "load": (0.95, 0.80),
            "vt1": (0.31, 0.62),
            "vt2": (0.80, 0.97),
        },
    ),
    "03": dict(
        kind="render",
        mod="t03_corner",
        view=(1.5, 1.1, 0.55),
        title="McPherson front corner, quarter car",
        number="OTW-T03-001",
        items=[
            ("body", "Body at the strut tower", "Mass 300 kg + ForceSource"),
            ("spring", "Coil spring", "Spring  20 kN/m"),
            ("damper", "Strut damper", "Damper  1.5 kN·s/m"),
            ("hub", "Wheel, hub, knuckle, brake", "Mass  40 kg"),
            ("tyre", "Tyre 205/55 R16", "Spring  180 kN/m"),
            ("road", "Road with a 50 mm bump", "VelocitySource road"),
            ("arm", "Lower control arm", "—"),
            ("tierod", "Tie rod", "—"),
        ],
        labels={
            "body": (0.30, 0.95),
            "spring": (0.70, 0.78),
            "damper": (0.74, 0.60),
            "hub": (0.20, 0.55),
            "tyre": (0.18, 0.78),
            "road": (0.30, 0.06),
            "arm": (0.78, 0.18),
            "tierod": (0.86, 0.42),
        },
    ),
    "04": dict(
        kind="render",
        mod="t04_nacelle",
        view=(0.9, -1.4, 0.75),
        title="Wind turbine nacelle, 2 MW, geared drivetrain",
        number="OTW-T04-001",
        items=[
            ("rotor", "Rotor hub and blades", "Inertia  6.0e6 kg·m²"),
            ("shaft", "Main shaft", "TorsionSpring  2.4e8 N·m/rad"),
            ("bearing", "Main bearing", "RotationalDamper  2.0e4"),
            ("gearbox", "Gearbox, 3 stages, 1:90", "Transformer  ratio 90"),
            ("brake", "Brake disc and caliper", "—"),
            ("coupling", "High-speed coupling", "—"),
            (
                "generator",
                "Induction generator, 1500 rpm",
                "Inertia 120 + RotationalDamper",
            ),
            ("bedplate", "Bedplate and yaw system", "Housing"),
            ("cabinets", "Converter and control cabinets", "SpeedSource grid"),
        ],
        labels={
            "rotor": (0.05, 0.62),
            "shaft": (0.30, 0.86),
            "bearing": (0.20, 0.36),
            "gearbox": (0.46, 0.92),
            "brake": (0.58, 0.95),
            "coupling": (0.70, 0.95),
            "generator": (0.86, 0.90),
            "bedplate": (0.62, 0.12),
            "cabinets": (0.96, 0.62),
        },
    ),
    "05": dict(
        kind="pid",
        mod="t05_pid",
        title="Town water supply: pump station to elevated tank",
        number="OTW-T05-001",
        yoff=150,
    ),
    "06": dict(
        kind="pid",
        mod="t06_pid",
        title="Wastewater disinfection: dosing and contact tank",
        number="OTW-T06-001",
        yoff=90,
    ),
    "07": dict(
        kind="iso",
        mod="t07_building",
        view=(-1, -1.25, 1.25),
        extra=_t07_sections,
        title="Office heating: electric boiler and radiators",
        number="OTW-T07-001",
        standard="ISO 5456-3  ·  ISO 128-50 sections",
        viewname="Isometric cutaway",
        items=[
            ("boiler", "Electric boiler, 12 kW, 230 V", "Resistor 4.4 Ω + Losses"),
            ("water", "Heating water loop, 600 kg", "ThermalMass  2.5e6 J/K"),
            ("radiators", "Column radiators with TRVs", "Convection  900 W/K"),
            ("room", "Office space", "ThermalMass  6.0e6 J/K"),
            ("walls", "External wall, insulated", "ThermalResistance  350 W/K"),
            ("vent", "Ventilation extract", "ThermalResistance  120 W/K"),
            ("gains", "Glazing: sun and occupants", "HeatSource  gains (input)"),
            ("pump", "Circulator, expansion vessel", "—"),
        ],
        labels={
            "boiler": (0.50, 0.95),
            "water": (0.10, 0.62),
            "radiators": (0.26, 0.78),
            "room": (0.40, 0.26),
            "walls": (0.62, 0.10),
            "vent": (0.82, 0.93),
            "gains": (0.30, 0.95),
            "pump": (0.66, 0.86),
        },
    ),
    "08": dict(
        kind="render",
        mod="t08_pump_set",
        view=(1, -1.15, 0.95),
        title="DC motor and gear pump set",
        number="OTW-T08-001",
        items=[
            ("base", "Baseplate, UPN 100 frame", "—"),
            ("motor", "DC motor, 200 V", "DCMotor  R=0.6 Ω  k=0.9 N·m/A"),
            ("tacho", "Tachogenerator", "motor.rotor.angular_velocity"),
            ("guard", "Coupling guard", "—  (rigid coupling)"),
            ("pump", "External gear pump", "Gyrator  D=20 cm³/rev"),
            ("relief", "Relief valve", "—"),
            ("suction", "Suction spool DN50", "—"),
            ("riser", "Riser to head tank, PI", "Pipe 5e7 Pa·s/m³, Tank +4 m"),
        ],
        labels={
            "base": (0.04, 0.22),
            "motor": (0.24, 0.93),
            "tacho": (0.03, 0.80),
            "guard": (0.52, 0.86),
            "pump": (0.97, 0.36),
            "relief": (0.72, 0.62),
            "suction": (0.50, 0.08),
            "riser": (0.97, 0.80),
        },
    ),
    "09": dict(
        kind="render",
        mod="t09_flywheel",
        view=(1.0, -1.1, 0.55),
        title="Flywheel energy storage, 100 kW, section view",
        number="OTW-T09-001",
        items=[
            ("rotor", "Steel rotor, 230 kg, R 0.28 m", "Storage  J = 9.0 kg·m²"),
            ("shaft", "Shaft", "—  (part of the rotor)"),
            ("machine", "PM motor-generator", "Transformer  k = 0.22 N·m/A"),
            ("winding", "Stator winding", "Dissipator  R = 0.03 Ω"),
            ("bearing", "Active magnetic bearings", "Dissipator  c = 1e-4 N·m·s"),
            ("touchdown", "Touchdown bearings", "—"),
            ("housing", "Vacuum housing", "Reference  housing"),
            ("vacuum", "Vacuum pump port", "—"),
            ("feed", "Power feedthrough", "Source  converter (input)"),
        ],
        labels={
            "rotor": (0.08, 0.52),
            "shaft": (0.62, 0.10),
            "machine": (0.06, 0.70),
            "winding": (0.22, 0.86),
            "bearing": (0.08, 0.36),
            "touchdown": (0.66, 0.97),
            "housing": (0.04, 0.88),
            "vacuum": (0.93, 0.92),
            "feed": (0.34, 0.97),
        },
    ),
    "10": dict(
        kind="pid",
        mod="t10_pid",
        title="From model to twin: elevated tank forecast",
        number="OTW-T10-001",
        yoff=180,
    ),
}


def build(key: str) -> Path:
    s = SHEETS[key]
    out = OUT / f"t{key}_drawing.png"
    m = importlib.import_module(s["mod"])
    if s["kind"] == "pid":
        pid.sheet(str(out), m.draw, m.rows, s["title"], s["number"], yoff=s["yoff"])
        return out
    items = s["items"]
    labels = {i + 1: s["labels"][k] for i, (k, *_) in enumerate(items)}
    rows = [(str(i + 1), d, mdl) for i, (_, d, mdl) in enumerate(items)]
    common = dict(
        labels=labels,
        rows=rows,
        title=s["title"],
        number=s["number"],
        **s.get("layout", {}),
    )
    if s["kind"] == "iso":
        lines = la.hlr([shape for shape, _ in m.parts.values()], view=s["view"])
        anchors = {
            i + 1: la.to2d(m.anchors[k], s["view"]) for i, (k, *_) in enumerate(items)
        }
        extra = s["extra"](m, s["view"]) if "extra" in s else None
        compose.figure(
            str(out),
            lines=lines,
            anchors=anchors,
            view=s["viewname"],
            standard=s["standard"],
            extra=extra,
            **common,
        )
    else:
        import shade

        img, project, plotter = shade.render(
            m.parts,
            view=s["view"],
            size=(2400, 1700),
            opacity=getattr(m, "OPACITY", None),
        )
        anchors = {i + 1: project([m.anchors[k]])[0] for i, (k, *_) in enumerate(items)}
        plotter.close()
        compose.figure(
            str(out),
            image=img,
            anchors=anchors,
            view="Shaded isometric view",
            standard="3-D model",
            **common,
        )
    return out


if __name__ == "__main__":
    keys = sys.argv[1:] or sorted(SHEETS)
    for k in keys:
        print("built", build(k).relative_to(HERE.parents[2]))
