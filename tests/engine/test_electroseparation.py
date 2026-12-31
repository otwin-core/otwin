import pytest

from otwin.electroseparation import FARADAY, electrodialysis, faradaic_rate


def stack(**kwargs):
    args = dict(
        diluate_flow=0.001,
        concentrate_flow=0.002,
        diluate_in=10,
        concentrate_in=20,
        current=FARADAY * 0.001,
        voltage=12,
        pairs=4,
        efficiency=0.5,
    )
    return electrodialysis(**(args | kwargs))


def test_charge_and_energy():
    assert faradaic_rate(FARADAY, equivalents=2, efficiency=0.5) == pytest.approx(0.25)
    r = stack()
    assert r.diluate == pytest.approx(8)
    assert r.concentrate == pytest.approx(21)
    assert r.power == pytest.approx(12 * 96.48533212331)
    assert r.specific_energy == pytest.approx(r.power / 3600)


@pytest.mark.parametrize("current", [0, 10, 50])
@pytest.mark.parametrize("g", [0, 0.0001, 0.01])
def test_balances(current, g):
    r = stack(current=current, diffusion_conductance=g)
    assert r.diluate * 0.001 + r.concentrate * 0.002 == pytest.approx(0.05)
    assert r.transfer == pytest.approx(
        2 * current / FARADAY - g * (r.concentrate - r.diluate)
    )
    if not current and g:
        assert r.diluate > 10 and r.concentrate < 20


@pytest.mark.parametrize(
    "args",
    [
        {"current": 5000},
        {"efficiency": 1.1},
        {"equivalents": 0},
        {"pairs": 1.5},
        {"voltage": 0},
        {"concentrate_flow": 0},
        {"current": float("nan")},
        {"diffusion_conductance": -1},
    ],
)
def test_reject(args):
    with pytest.raises(ValueError):
        stack(**args)
