"""Two-stream exchanger outlet calculation and coupled thermal hold-ups."""

import math
from dataclasses import dataclass

from .components.base import Composite
from .components.thermal import Convection, ThermalMass
from .model import effectiveness_ntu

__all__ = ["Exchange", "exchange", "CoupledExchanger"]


@dataclass(frozen=True)
class Exchange:
    """Signed duty from side A to B (W), outlet temperatures (K), effectiveness."""

    duty: float
    outlet_a: float
    outlet_b: float
    effectiveness: float


def exchange(
    *,
    ua: float,
    rate_a: float,
    rate_b: float,
    inlet_a: float,
    inlet_b: float,
    flow: str = "counter",
) -> Exchange:
    """Solve steady sensible heat transfer with capacity rates in W/K."""
    if (
        flow not in ("counter", "parallel")
        or not all(math.isfinite(x) and x > 0 for x in (rate_a, rate_b, inlet_a, inlet_b))
        or not math.isfinite(ua)
        or ua < 0
    ):
        raise ValueError("Invalid exchanger conditions or flow arrangement")
    eff = effectiveness_ntu(ua, rate_a, rate_b, flow) if ua else 0.0
    duty = eff * min(rate_a, rate_b) * (inlet_a - inlet_b)
    return Exchange(duty, inlet_a - duty / rate_a, inlet_b + duty / rate_b, eff)


class CoupledExchanger(Composite):
    """Two finite thermal stores linked by UA, with exposed thermal ports a and b.

    Capacities in J/K, temperatures in K and UA in W/K. For mixed flowing
    inventories attach one Convection per port with conductance equal to
    mass flow times specific heat, terminated at the inlet temperature.
    """

    domain = "thermal"
    type_name = "coupled_exchanger"

    def __init__(
        self,
        *,
        ua: float,
        capacity_a: float,
        capacity_b: float,
        temperature_a: float,
        temperature_b: float,
        name: str | None = None,
    ):
        super().__init__(name)
        if not all(
            math.isfinite(x) and x > 0
            for x in (ua, capacity_a, capacity_b, temperature_a, temperature_b)
        ):
            raise ValueError("Expected finite positive thermal properties")
        a = ThermalMass(capacity_a, temperature=temperature_a, name="side_a")
        b = ThermalMass(capacity_b, temperature=temperature_b, name="side_b")
        wall = Convection(ua, name="wall")
        self.add(a, b, wall)
        self.connect(a.ports["port"], wall.ports["a"])
        self.connect(b.ports["port"], wall.ports["b"])
        self.expose("a", a.ports["port"])
        self.expose("b", b.ports["port"])
