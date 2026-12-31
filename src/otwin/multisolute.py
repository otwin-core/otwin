"""Steady multisolute solution diffusion for neutral or effective salt species."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass

from .components.membrane import StageBalance, stage_balance

__all__ = ["Solute", "MixtureResult", "separate", "transport", "inventory_rate"]


@dataclass(frozen=True)
class Solute:
    """Feed concentration (kg/m³), B (m/s), osmotic slope (Pa per kg/m³)."""

    concentration: float
    permeability: float
    osmotic_slope: float

    def __post_init__(self) -> None:
        """Check effective coefficients."""
        if not all(
            math.isfinite(x) and x >= 0
            for x in (self.concentration, self.permeability, self.osmotic_slope)
        ):
            raise ValueError("Solute inputs must be finite and nonnegative")

    def rejection(self, flux: float) -> float:
        """Return the limiting rejection for zero flux and impermeable solutes."""
        if not math.isfinite(flux) or flux < 0:
            raise ValueError("Expected finite nonnegative flux")
        return flux / (flux + self.permeability) if self.permeability else 1.0


@dataclass(frozen=True)
class MixtureResult:
    """Common water flux (m/s), osmotic drop (Pa) and per-solute balances."""

    flux: float
    osmotic_drop: float
    permeate_flow: float
    concentrate_flow: float
    species: dict[str, StageBalance]


def separate(
    solutes: Mapping[str, Solute],
    *,
    feed_flow: float,
    area: float,
    pressure: float,
    permeability: float,
    fouling: float = 0,
) -> MixtureResult:
    """Solve a common water flux by monotonic bisection at fixed inlet conditions.

    Use SI units and positive feed flow, area and clean water permeance.
    Supply a nonnegative transmembrane pressure. No axial or ionic coupling.
    """
    if not solutes or any(not key.strip() for key in solutes):
        raise ValueError("Name at least one species")
    if not all(
        math.isfinite(x) and x > 0 for x in (feed_flow, area, permeability)
    ) or not all(math.isfinite(x) and x >= 0 for x in (pressure, fouling)):
        raise ValueError("Invalid hydraulic conditions")
    lp = permeability / (1 + fouling)

    def osmotic(j: float) -> float:
        """Add independent osmotic pressure contributions at this flux."""
        return math.fsum(
            s.osmotic_slope * s.concentration * s.rejection(j) for s in solutes.values()
        )

    lo = 0.0
    hi = lp * pressure
    if not lp or not math.isfinite(hi) or not math.isfinite(osmotic(hi)):
        raise ValueError("Conditions outside numeric range")
    if osmotic(0) < pressure:
        for _ in range(160):
            mid = lo + (hi - lo) / 2
            if mid in (lo, hi):
                break
            if mid / lp + osmotic(mid) > pressure:
                hi = mid
            else:
                lo = mid
        else:
            raise ArithmeticError("Water flux did not converge")
    qp = area * lo
    balances = {
        name: stage_balance(
            feed_flow=feed_flow,
            feed_concentration=s.concentration,
            permeate_flow=qp,
            rejection=s.rejection(lo),
        )
        for name, s in solutes.items()
    }
    return MixtureResult(lo, osmotic(lo), qp, feed_flow - qp, balances)


def transport(flow: float, concentrations: Mapping[str, float]) -> dict[str, float]:
    """Advective species rates (kg/s or mol/s) on one consistent basis."""
    if not math.isfinite(flow) or flow < 0 or not concentrations:
        raise ValueError("Expected finite forward flow and named species")
    if any(
        not name.strip() or not math.isfinite(c) or c < 0 or not math.isfinite(flow * c)
        for name, c in concentrations.items()
    ):
        raise ValueError("Invalid species concentration or rate")
    return {name: flow * c for name, c in concentrations.items()}


def inventory_rate(
    *,
    inlets: Mapping[str, float],
    outlets: Mapping[str, float],
    sources: Mapping[str, float] | None = None,
) -> dict[str, float]:
    """Net accumulation from total incoming, outgoing and signed reaction rates.

    Supply explicit zeros for absent species in the inlet and outlet ledgers.
    """
    generation = {} if sources is None else sources
    if inlets.keys() != outlets.keys() or not generation.keys() <= inlets.keys():
        raise ValueError("Inconsistent species ledgers")
    if not all(map(math.isfinite, generation.values())):
        raise ValueError("Invalid source rates")
    for rates in (inlets, outlets):
        transport(1.0, rates)
    return {
        s: math.fsum((v, -outlets[s], generation.get(s, 0.0))) for s, v in inlets.items()
    }
