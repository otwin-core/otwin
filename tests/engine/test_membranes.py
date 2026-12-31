"""Analytical checks independent of the quadratic implementation."""

import numpy as np
import pytest

import otwin
from otwin.components.hydraulic import Atmosphere, Tank
from otwin.components.membrane import (
    Microfiltration,
    Nanofiltration,
    ReverseOsmosis,
    Ultrafiltration,
    stage_balance,
)


def build(kind, backend, **kwargs):
    device = kind(area=10, permeability=1e-9, name="m", **kwargs)
    m = otwin.compile(Tank(level=2, name="t") >> device >> Atmosphere(), backend=backend)
    return type(m).from_json(m.to_json(), backend=backend)


@pytest.mark.parametrize("kind", [Microfiltration, Ultrafiltration])
def test_darcy(kind, backend):
    m = build(kind, backend)
    t = np.linspace(0, 1000, 101)
    for f in [0, 1, 3]:
        run = m.with_parameters({"m.fouling": f})
        result = run.simulate(t=t, solver="rk4")
        expected = 2 * np.exp(-9810 * 1e-8 * t / (1 + f))
        np.testing.assert_allclose(result["t.level"], expected, rtol=1e-10)
        np.testing.assert_allclose(result["m.flow"], 10 * result["m.flux"])
        np.testing.assert_allclose(result["m.pressure_drop"], 9810 * expected)


@pytest.mark.parametrize("kind", [Nanofiltration, ReverseOsmosis])
@pytest.mark.parametrize(
    "pi,b",
    [
        (0, 1e-6),
        (30000, 1e-7),
        (10000, 1e-7),
        (19620, 0),
        (30000, 0),
        (10000, 0),
        (1e6, 1e-14),
    ],
)
def test_solution_diffusion(kind, backend, pi, b):
    m = build(kind, backend, feed_osmotic_pressure=pi, solute_permeability=b, fouling=1)
    out = m.outputs(m.initial_state())
    j, r = out["m.flux"], out["m.rejection"]
    assert 0 <= r <= 1 and j >= 0
    assert j == pytest.approx(5e-10 * max(19620 - pi * r, 0), abs=1e-19)
    assert j * (1 - r) == pytest.approx(b * r, abs=1e-19)
    assert out["m.osmotic_drop"] == pytest.approx(pi * r)
    assert out["m.flow"] == pytest.approx(10 * j, abs=1e-22)
    if not b:
        assert r == 1
    else:
        assert j > 0


def test_two_outlets():
    stage = stage_balance(
        feed_flow=0.01, feed_concentration=2, permeate_flow=0.008, rejection=0.98
    )
    assert stage.recovery == pytest.approx(0.8)
    assert stage.concentrate_flow == pytest.approx(0.002)
    assert stage.permeate_concentration == pytest.approx(0.04)
    assert (
        stage.concentrate_flow * stage.concentrate_concentration
        + 0.008 * stage.permeate_concentration
        == pytest.approx(0.02)
    )


@pytest.mark.parametrize("q,r", [(1, 1), (-1, 1), (0, 1.1), (0, -0.1), (float("nan"), 0)])
def test_invalid_balance(q, r):
    with pytest.raises(ValueError):
        stage_balance(feed_flow=1, feed_concentration=1, permeate_flow=q, rejection=r)


@pytest.mark.parametrize(
    "param",
    ["area", "permeability", "fouling", "solute_permeability", "feed_osmotic_pressure"],
)
def test_invalid_input(param):
    args = dict(
        area=10, permeability=1e-9, feed_osmotic_pressure=0, solute_permeability=0
    )
    args[param] = -1
    with pytest.raises(ValueError):
        ReverseOsmosis(**args)
