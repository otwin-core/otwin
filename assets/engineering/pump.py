"""Generate the editable quickstart process schematic and static README figures."""

from pathlib import Path

import ezdxf
from ezdxf.addons.drawing import Frontend, RenderContext, config, layout, svg
from ezdxf.enums import TextEntityAlignment
from resvg_py import svg_to_bytes

out = Path(__file__).parent
doc = ezdxf.new("R2010", units=ezdxf.units.MM)
m = doc.modelspace()
for name, color, weight in [
    ("EQUIPMENT", 0x162B40, 60),
    ("PIPE", 0x135EA1, 80),
    ("LEVEL", 0x138987, 50),
    ("NOTES", 0x162B40, 25),
    ("FRAME", 0x8394A5, 25),
]:
    layer = doc.layers.add(name, lineweight=weight)
    layer.rgb = ezdxf.colors.int2rgb(color)


def line(*pts, layer="EQUIPMENT"):
    m.add_lwpolyline(pts, dxfattribs={"layer": layer})


def label(x, y, s, h=4, layer="NOTES"):
    m.add_text(s, height=h, dxfattribs={"layer": layer}).set_placement(
        (x, y), align=TextEntityAlignment.MIDDLE_CENTER
    )


def arrow(x, y):
    m.add_solid(
        [(x - 5, y + 2.2), (x - 5, y - 2.2), (x, y)], dxfattribs={"layer": "PIPE"}
    )


def tank(x, y, level):
    line((x - 30, y + 39), (x - 30, y), (x + 30, y), (x + 30, y + 39))
    line((x - 30, y + level), (x + 30, y + level), layer="LEVEL")
    for i in range(3):
        w = 5 - i * 1.6
        line((x - w, y + level - i * 2), (x + w, y + level - i * 2), layer="LEVEL")


line((0, 0), (360, 0), (360, 134), (0, 134), (0, 0), layer="FRAME")
line((0, 17), (360, 17), layer="FRAME")
for xx in [183, 279]:
    line((xx, 0), (xx, 17), layer="FRAME")
label(91, 8.5, "OTWIN   /   WATER TRANSFER     -     PROCESS FLOW", 4)
label(231, 8.5, "OTW-PFD-001    /    REV  A", 3.9)
label(319, 8.5, "NOT TO SCALE", 3.7)
tank(48, 38, 25)
label(48, 98, "TK-101   RESERVOIR", 4.8)
label(48, 87, "400 m²    /    h0 = 3 m", 4)
label(48, 28, "BASE   +0 m", 3.8)
line((78, 48), (117, 48), layer="PIPE")
arrow(103, 48)
m.add_circle((129, 48), 12, dxfattribs={"layer": "EQUIPMENT"})
line((120, 40), (116, 33), (142, 33), (138, 40))
line((124, 54), (136, 48), (124, 42), (124, 54))
line((129, 60), (129, 83), (279, 83), layer="PIPE")
arrow(186, 83)
arrow(273, 83)
label(129, 25, "P-101   PUMP", 4)
label(204, 94, "W-101   RISING MAIN", 4.6)
label(204, 72, "Flow to elevated tank", 4, "PIPE")
tank(309, 74, 20)
label(309, 125, "TK-102   TOWER", 4.8)
label(309, 115, "300 m²    /    h0 = 2 m", 4)
for xx in [288, 330]:
    line((xx, 74), (xx, 38))
    line((xx - 4, 38), (xx + 4, 38))
line((288, 74), (330, 38), layer="FRAME")
line((330, 74), (288, 38), layer="FRAME")
label(309, 28, "BASE   +30 m", 3.8)
doc.saveas(out / "pump.dxf")
drawing = ezdxf.readfile(out / "pump.dxf")
assert not drawing.audit().has_errors
backend = svg.SVGBackend()
cfg = config.Configuration(background_policy=config.BackgroundPolicy.WHITE)
Frontend(RenderContext(drawing), backend, config=cfg).draw_layout(drawing.modelspace())
sheet = backend.get_string(
    layout.Page(370, 144), settings=layout.Settings(max_stroke_width=0.003)
)
(out / "pump.png").write_bytes(
    svg_to_bytes(svg_string=sheet.replace("370mm", "2220").replace("144mm", "864"))
)
for name in ["architecture", "inflow"]:
    src = (
        out / "architecture.svg"
        if name == "architecture"
        else out.parents[1] / "tutorials/images/inflow.svg"
    )
    (out / f"{name}.png").write_bytes(
        svg_to_bytes(svg_path=str(src), zoom=2 if name == "architecture" else 2.5)
    )
