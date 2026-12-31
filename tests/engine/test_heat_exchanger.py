import numpy as np
import pytest

import otwin
from otwin.components.thermal import HeatSource
from otwin.heat_exchanger import CoupledExchanger, exchange


@pytest.mark.parametrize("flow", ["parallel", "counter"])
@pytest.mark.parametrize("ta,tb", [(330, 290), (290, 330), (300, 300)])
def test_steady(flow, ta, tb):
    r = exchange(ua=100, rate_a=100, rate_b=100, inlet_a=ta, inlet_b=tb, flow=flow)
    assert r.effectiveness == pytest.approx(
        0.5 if flow == "counter" else (1 - np.exp(-2)) / 2
    )
    assert r.duty == pytest.approx(100 * (ta - r.outlet_a))
    assert r.duty == pytest.approx(100 * (r.outlet_b - tb))


@pytest.mark.parametrize("ua", [-1, float("nan")])
def test_bad_ua(ua):
    with pytest.raises(ValueError):
        exchange(ua=ua, rate_a=10, rate_b=20, inlet_a=333, inlet_b=320)


@pytest.mark.parametrize("power", [0.0, 5.0])
def test_dynamic(backend, power):
    hx = CoupledExchanger(
        ua=2,
        capacity_a=10,
        capacity_b=20,
        temperature_a=330,
        temperature_b=300,
        name="hx",
    )
    source = HeatSource(power, name="heater")
    sink = HeatSource(0, name="sink")
    system = otwin.System(hx, source, sink)
    system.connect(source.port, hx.a)
    system.connect(sink.port, hx.b)
    m = otwin.compile(system, backend=backend)
    t = np.linspace(0, 10, 101)
    tr = m.simulate(t=t, solver="rk4")
    a, b = tr["hx.side_a.temperature"], tr["hx.side_b.temperature"]
    np.testing.assert_allclose(10 * a + 20 * b, 9300 + power * t, rtol=1e-12)
    if not power:
        np.testing.assert_allclose(a - b, 30 * np.exp(-0.3 * t), rtol=1e-7)
