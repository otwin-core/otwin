"""Hydraulic valve laws, with independent head and power checks."""

import math

import numpy as np
import pytest

import otwin
from otwin.compiler import CompileError
from otwin.components.hydraulic import (
    Atmosphere,
    CheckValve,
    FluidInertance,
    Orifice,
    Tank,
    Valve,
)


def drain(device, backend):
    return otwin.compile(
        Tank(level=2, name="t") >> device >> Atmosphere(), backend=backend
    )


def test_open_and_throttled(backend):
    m = drain(Valve(area=0.1, name="v"), backend)
    t = np.linspace(0, 5, 501)
    ref = drain(Orifice(area=0.1, name="v"), backend)
    np.testing.assert_allclose(m.simulate(t=t)["t.level"], ref.simulate(t=t)["t.level"])
    half = m.with_parameters({"v.opening": 0.5})
    expected = (math.sqrt(2) - 0.6 * 0.05 * math.sqrt(2 * 9.81) * t / 2) ** 2
    np.testing.assert_allclose(
        half.simulate(t=t, solver="rk4")["t.level"], expected, atol=1e-10, rtol=0
    )
    shut = m.with_parameters({"v.opening": 0})
    np.testing.assert_array_equal(shut.simulate(t=t)["t.level"], 2)


def test_command_is_not_a_power_port(backend):
    m = drain(Valve(opening=None, name="v"), backend)
    m = type(m).from_json(m.to_json(), backend=backend)
    assert m.input_names == ["v.opening"]
    assert m.ir().n_ports == 0
    x = m.initial_state()
    for demand, fraction in [(-1, 0), (0, 0), (0.25, 0.25), (1, 1), (2, 1)]:
        u = {"v.opening": demand}
        q = 0.006 * fraction * math.sqrt(2 * 9.81 * 2)
        assert m.outputs(x, u)["v.flow"] == pytest.approx(q)
        assert m.power_balance(x, u)["supplied"] == 0
        assert m.structure(x, u=u)["R"][0, 0] == pytest.approx(q / (2 * 9810))
    t = np.arange(11.0)
    tr = m.simulate(t=t, inputs={"v.opening": (t >= 5).astype(float)})
    assert tr["t.level"][-1] < tr["t.level"][4] == 2


@pytest.mark.parametrize(
    "a,b,leak,scale", [(2, 1, 0.1, 1), (1, 2, 0, 0), (1, 2, 0.1, -0.1), (1, 1, 0.1, 0)]
)
def test_check_valve(backend, a, b, leak, scale):
    m = otwin.compile(
        Tank(level=a, name="a")
        >> CheckValve(leak=leak, name="v")
        >> Tank(level=b, name="b"),
        backend=backend,
    )
    t = np.linspace(0, 5, 501)
    tr = m.simulate(t=t, solver="rk4")
    # Equal areas of 1 m². The head difference changes at twice the flow.
    delta = (
        np.sign(a - b)
        * (math.sqrt(abs(a - b)) - 0.006 * abs(scale) * math.sqrt(2 * 9.81) * t) ** 2
    )
    np.testing.assert_allclose(tr["a.level"] - tr["b.level"], delta, atol=1e-10, rtol=0)
    assert tr["v.flow"][0] == pytest.approx(0.006 * scale * math.sqrt(2 * 9.81))
    np.testing.assert_allclose(tr["a.volume"] + tr["b.volume"], a + b, atol=1e-10, rtol=0)
    assert np.all(np.diff(tr["energy"]) <= 1e-9)
    assert np.all(tr["v.power"] >= 0)
    assert m.check_structure()["R_psd"][0]


@pytest.mark.parametrize("kind", [Valve, CheckValve])
def test_series_inertia(backend, kind):
    def line(v):
        return otwin.compile(
            Tank(level=1) >> FluidInertance(1e6, flow=-0.001) >> v >> Atmosphere(),
            backend=backend,
        )

    with pytest.raises(CompileError, match="leak > 0"):
        line(kind())
    kw = {"opening": None} if kind is Valve else {}
    m = line(kind(name="v", leak=0.1, **kw))
    out = m.outputs(m.initial_state())
    assert out["v.pressure"] == pytest.approx(
        -1000 * 0.001**2 / (2 * (0.6 * 0.01 * 0.1) ** 2)
    )
    assert out["v.power"] > 0
    assert np.isfinite(m.energy(m.step(m.initial_state(), dt=0.001)))


@pytest.mark.parametrize("bad", [-0.01, 1.1, float("nan"), float("inf")])
def test_invalid_fractions(bad):
    with pytest.raises(ValueError, match="opening"):
        Valve(opening=bad)
    for cls in (Valve, CheckValve):
        with pytest.raises(ValueError, match="leak"):
            cls(leak=bad)


def test_command_alongside_inlet(backend):
    from otwin.components.hydraulic import FlowSource

    tank = Tank(level=1, name="t")
    inlet = FlowSource(name="inlet")
    atm = Atmosphere()
    system = tank >> Valve(opening=None, leak=0.1, name="v") >> atm
    system.connect(tank.port, inlet.a).connect(inlet.b, atm.port)
    m = otwin.compile(system, backend=backend)
    assert m.input_names == ["inlet", "v.opening"]
    assert m.port_names == ["inlet"]
    u = {"inlet": 0.001, "v.opening": 0.5}
    x = m.initial_state()
    assert m.outputs(x, u)["v.flow"] == pytest.approx(0.006 * 0.55 * math.sqrt(2 * 9.81))
    assert m.power_balance(x, u)["supplied"] == pytest.approx(9.81)
