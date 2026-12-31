import pytest

from otwin.multisolute import Solute, separate


def run(species, pressure=1e6):
    return separate(
        species, feed_flow=0.01, area=10, pressure=pressure, permeability=1e-11, fouling=1
    )


def test_known_flux_and_balance():
    salts = {"a": Solute(2, 1e-6, 1e5), "b": Solute(3, 3e-6, 2e5)}
    result = run(salts, 200000 + 100000 + 150000)
    assert result.flux == pytest.approx(1e-6)
    assert result.osmotic_drop == pytest.approx(250000)
    assert result.permeate_flow + result.concentrate_flow == pytest.approx(0.01)
    for name, s in salts.items():
        b = result.species[name]
        assert b.permeate_concentration * result.flux == pytest.approx(
            s.permeability * (s.concentration - b.permeate_concentration)
        )
        assert (
            b.permeate_concentration * result.permeate_flow
            + b.concentrate_concentration * result.concentrate_flow
            == pytest.approx(0.01 * s.concentration)
        )
    assert result == run(dict(reversed(list(salts.items()))), 450000)


@pytest.mark.parametrize("p", [0, 1e5, 2e5, 3e5])
def test_threshold(p):
    r = run({"salt": Solute(2, 0, 1e5)}, p)
    assert r.flux == pytest.approx(max(0, p - 2e5) * 5e-12)
    assert r.species["salt"].permeate_concentration == 0


@pytest.mark.parametrize("x", [-1, float("nan"), float("inf")])
def test_invalid(x):
    with pytest.raises(ValueError):
        Solute(1, x, 1)
    with pytest.raises(ValueError):
        run({"a": Solute(1, 1, 1)}, x)


def test_infeasible():
    with pytest.raises(ValueError):
        run({})
    with pytest.raises(ValueError):
        run({"a": Solute(0, 0, 0)}, 1e10)


def test_reactive_inventory():
    from otwin.multisolute import inventory_rate, transport

    inputs = transport(0.5, {"A": 4, "B": 0})
    outputs = transport(0.5, {"A": 1, "B": 2})
    assert inventory_rate(inlets=inputs, outlets=outputs, sources={"A": -1, "B": 1}) == {
        "A": 0.5,
        "B": 0,
    }
    with pytest.raises(ValueError):
        inventory_rate(inlets=inputs, outlets={"A": 0})
    with pytest.raises(ValueError):
        transport(-1, {"A": 1})
