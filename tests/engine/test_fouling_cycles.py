"""Cycle balances, calibration and coupling to compiled hydraulics."""

import math

import pytest

import otwin
from otwin.components.hydraulic import Atmosphere, Filter, Tank
from otwin.fouling import FoulingLaw, FoulingState


def test_cycle_balance_and_subdivision():
    law = FoulingLaw(3, 1)
    start = FoulingState(0.4, 0.1)

    def step(state, t):
        return law.constant_pressure(state, clean_flux=1e-4, duration=t)

    full = step(start, 10000)
    v = full.specific_volume
    assert 1.5 * v + 2 * v**2 == pytest.approx(1)
    assert full.end_flux == pytest.approx(1e-4 / math.sqrt(1.5**2 + 8))
    first = step(start, 3000)
    second = step(first.state, 7000)
    assert first.specific_volume + second.specific_volume == pytest.approx(v)
    assert second.state.total == pytest.approx(full.state.total)
    assert full.state.reversible == pytest.approx(0.4 + 3 * v)
    assert full.state.persistent == pytest.approx(0.1 + v)


@pytest.mark.parametrize("rate", [0, 1e-20, 2])
@pytest.mark.parametrize("flux,duration", [(0, 10), (1, 0), (1, 10)])
def test_limits(rate, flux, duration):
    start = FoulingState(0.5, 0.5)
    result = FoulingLaw(rate, 0).constant_pressure(
        start, clean_flux=flux, duration=duration
    )
    v = result.specific_volume
    assert 2 * v + rate * v * v / 2 == pytest.approx(flux * duration)
    if not flux * duration:
        assert result.state == start


def test_repeat_cycles():
    law = FoulingLaw(1, 1)
    state = FoulingState()
    for i in range(10):
        state = law.advance(state, specific_volume=0.1).clean(1)
        assert state.reversible == 0
        assert state.persistent == pytest.approx(0.1 * (i + 1))
    assert state.clean(1, persistent_removal=0.9).total == pytest.approx(0.1)


def test_partial_calibration():
    law = FoulingLaw.from_cycle(
        specific_volume=0.2, before_wash=0.8, after_wash=0.5, removal=0.5
    )
    assert law.reversible_rate == pytest.approx(3)
    assert law.persistent_rate == pytest.approx(1)
    end = law.advance(FoulingState(), specific_volume=0.2)
    assert end.clean(0.5).total == pytest.approx(0.5)


def test_filter(backend):
    m = otwin.compile(
        Tank(level=2) >> Filter(resistance=2e6, name="f") >> Atmosphere(), backend=backend
    )
    state = FoulingLaw(1, 2).advance(FoulingState(), specific_volume=0.5)
    for s in [state, state.clean(0.8), state.clean(1, persistent_removal=1)]:
        updated = m.with_parameters({"f.fouling": s.total})
        assert updated.outputs(updated.initial_state())["f.flow"] == pytest.approx(
            19620 / 2e6 / (1 + s.total)
        )
    assert m.parameters["f.fouling"] == 0


@pytest.mark.parametrize("bad", [-1, float("inf"), float("nan")])
def test_bad_inputs(bad):
    with pytest.raises(ValueError):
        FoulingLaw(0, bad)
    with pytest.raises(ValueError):
        FoulingState(bad)
    with pytest.raises(ValueError):
        FoulingState().clean(bad)
    with pytest.raises(ValueError):
        FoulingLaw(0, 0).constant_pressure(FoulingState(), clean_flux=1, duration=bad)


@pytest.mark.parametrize(
    "v,after,r", [(0, 0, 1), (1, 2, 1), (1, 0, 0.5), (1, 0, 0), (1, 0, 2)]
)
def test_unidentifiable_or_inconsistent(v, after, r):
    with pytest.raises(ValueError):
        FoulingLaw.from_cycle(
            specific_volume=v, before_wash=1, after_wash=after, removal=r
        )
