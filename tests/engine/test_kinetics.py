import math

import numpy as np
import pytest

import otwin
from otwin.components.chemical import Accumulator, MixedReactor, Species
from otwin.kinetics import SaturatingReaction, arrhenius, reversible


def batch(rx, backend):
    a = Species(1, concentration=1, name="A")
    b = Species(1, name="B")
    system = otwin.System(a, b, *rx)
    system.connect(a.port, *(r.A for r in rx))
    system.connect(b.port, *(r.B for r in rx))
    return otwin.compile(system, backend=backend)


def test_reversible(backend):
    m = batch(reversible({"A": -1, "B": 1}, forward=2, reverse=1), backend)
    t = np.linspace(0, 3, 601)
    tr = m.simulate(t=t, solver="rk4")
    np.testing.assert_allclose(tr["A.amount"], (1 + 2 * np.exp(-3 * t)) / 3, rtol=1e-8)
    np.testing.assert_allclose(tr["A.amount"] + tr["B.amount"], 1)


def test_saturation(backend):
    rx = SaturatingReaction("A", "B", max_rate=1, half_saturation=0.5, name="sat")
    m = batch([rx.clone()], backend)
    tr = m.simulate(t=np.linspace(0, 1, 201), solver="rk4")
    a = tr["A.amount"][-1]
    assert 1 - a - 0.5 * math.log(a) == pytest.approx(1, abs=1e-9)
    assert tr["B.amount"][-1] == pytest.approx(1 - a)


def test_cstr(backend):
    rx = SaturatingReaction(
        "A", "B", max_rate=2, half_saturation=1, inhibition=2, name="sat"
    )
    reactor = MixedReactor(3, 1, {"A": 1, "B": 2}, [rx.clone()], name="tank")
    a, b = Accumulator(name="a"), Accumulator(name="b")
    system = otwin.System(reactor, a, b)
    system.connect(reactor.out_A, a.port)
    system.connect(reactor.out_B, b.port)
    m = otwin.compile(system, backend=backend)
    assert m.outputs(m.initial_state())["tank.sat.rate"] == pytest.approx(1.5)


def test_temperature():
    assert arrhenius(1, activation_energy=0, temperature=400) == 1
    assert arrhenius(
        2,
        activation_energy=8.31446261815324 * 600 * math.log(2),
        temperature=600,
        reference_temperature=300,
    ) == pytest.approx(4)
    with pytest.raises(ValueError):
        arrhenius(1, activation_energy=1, temperature=0)
