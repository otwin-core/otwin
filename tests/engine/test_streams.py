import math

import pytest

from otwin.streams import Stream, TankInventory, mix, recycle


def test_mix_split():
    x = mix(Stream(2, {"A": 1, "B": 0}), Stream(1, {"A": 4, "B": 3}))
    assert x.concentrations == {"A": 2, "B": 1}
    assert mix(*x.split(0.25)) == x


def test_recycle():
    def process(x):
        return Stream(x.flow, {"s": x.concentrations["s"] / 2})

    product, loop = recycle(Stream(1, {"s": 3}), process, 0.5)
    assert loop.flow == pytest.approx(1)
    assert product.flow == pytest.approx(1)
    assert product.concentrations["s"] == pytest.approx(1)
    with pytest.raises(RuntimeError):
        recycle(Stream(1, {"s": 1}), process, 0.99, max_iter=2)


@pytest.mark.parametrize(
    "q,expected", [(0, 1), (1, 2 / math.e), (1 + 1e-12, 2 / math.e), (1.5, 0.5)]
)
def test_tank(q, expected):
    t = TankInventory(1, {"A": 2})
    end = t.advance(Stream(1, {"A": 0}), outflow=q, duration=1)
    assert end.volume == pytest.approx(2 - q)
    assert end.concentrations["A"] == pytest.approx(expected)


def test_reject():
    x = Stream(1, {"A": 1})
    with pytest.raises(ValueError):
        mix(x, Stream(1, {"B": 1}))
    with pytest.raises(ValueError):
        TankInventory(1, {"A": 1}).advance(x, outflow=2, duration=1)
    with pytest.raises(ValueError):
        recycle(x, lambda y: y, 1)
