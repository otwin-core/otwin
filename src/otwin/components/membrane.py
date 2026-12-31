"""Forward filtration through a local membrane patch, in SI units."""

from __future__ import annotations

import math
from dataclasses import dataclass

from .. import expr as ex
from ..expr import Expr
from .base import Branch, Component, ComponentQuantities, Port, ResistorBranch

__all__ = [
    "Microfiltration",
    "Ultrafiltration",
    "Nanofiltration",
    "ReverseOsmosis",
    "StageBalance",
    "stage_balance",
]


@dataclass(frozen=True)
class StageBalance:
    """Single solute outlet balance in m³/s, kg/m³ and dimensionless recovery."""

    concentrate_flow: float
    concentrate_concentration: float
    permeate_concentration: float
    recovery: float


def stage_balance(
    *, feed_flow: float, feed_concentration: float, permeate_flow: float, rejection: float
) -> StageBalance:
    """Close a constant-density stage using an effective feed-based rejection.

    At zero permeate flow, permeate concentration is a limiting value only.
    """
    if not all(
        map(math.isfinite, (feed_flow, feed_concentration, permeate_flow, rejection))
    ):
        raise ValueError("Stage inputs must be finite")
    if not 0 <= permeate_flow < feed_flow:
        raise ValueError("Require 0 <= permeate_flow < feed_flow")
    if feed_concentration < 0 or not 0 <= rejection <= 1:
        raise ValueError("Require nonnegative concentration and rejection in [0, 1]")
    brine = feed_flow - permeate_flow
    return StageBalance(
        brine,
        feed_concentration * (1 + rejection * permeate_flow / brine),
        feed_concentration * (1 - rejection),
        permeate_flow / feed_flow,
    )


class _Membrane(Component):
    """Two hydraulic ports with a pressure-driven permeate flow."""

    domain = "hydraulic"
    a: Port
    b: Port

    def __init__(
        self,
        *,
        area: float,
        permeability: float,
        fouling: float = 0,
        name: str | None = None,
    ):
        super().__init__(name)
        self.add_port("a")
        self.add_port("b")
        self.area = self.add_parameter("area", area, "m^2", "active area")
        self.lp = self.add_parameter(
            "permeability",
            permeability,
            "m/(Pa s)",
            "clean water permeance at operating temperature",
        )
        self.f = self.add_parameter(
            "fouling", fouling, "", "added resistance relative to clean", False, True
        )

    def _flux(self, dp: Expr) -> Expr:
        """Darcy filtration with reverse flow blocked."""
        return self.lp * ex.maximum(dp, 0) / (1 + self.f)

    def branches(self) -> list[Branch]:
        """Pass only forward permeate from feed to permeate port."""
        return [
            ResistorBranch(
                self, self.a, self.b, law=lambda dp: self.area * self._flux(dp)
            )
        ]

    def extra_outputs(self, q: ComponentQuantities) -> dict[str, tuple[str, Expr]]:
        """Report transmembrane pressure and superficial water velocity."""
        return {
            "pressure_drop": ("Pa", q.across[self.name]),
            "flux": ("m/s", q.through[self.name] / self.area),
        }


class Microfiltration(_Membrane):
    """Darcy microfiltration. Supply measured clean permeance in m/(Pa s)."""

    type_name = "microfiltration"


class Ultrafiltration(_Membrane):
    """Darcy ultrafiltration. Supply measured clean permeance in m/(Pa s)."""

    type_name = "ultrafiltration"


class _Selective(_Membrane):
    """Solution diffusion with one effective solute and linear osmotic pressure."""

    def __init__(
        self,
        *,
        area: float,
        permeability: float,
        feed_osmotic_pressure: float,
        solute_permeability: float,
        fouling: float = 0,
        name: str | None = None,
    ):
        super().__init__(area=area, permeability=permeability, fouling=fouling, name=name)
        self.pi = self.add_parameter(
            "feed_osmotic_pressure",
            feed_osmotic_pressure,
            "Pa",
            "local feed osmotic pressure",
            False,
            True,
        )
        self.s = self.add_parameter(
            "solute_permeability",
            solute_permeability,
            "m/s",
            "solute transport coefficient B",
            False,
            True,
        )

    def _flux(self, dp: Expr) -> Expr:
        """Solve J² + (B + L(π - P))J - LPB = 0 without cancellation."""
        p = ex.maximum(dp, 0)
        permeance = self.lp / (1 + self.f)
        b = self.s + permeance * (self.pi - p)
        c = permeance * p * self.s
        d = ex.sqrt(b * b + 4 * c)
        # Both branches can be evaluated eagerly, even at B = 0.
        denom = ex.where(b > 0, d + b, 1)
        return ex.where(b > 0, 2 * c / denom, (d - b) / 2)

    def extra_outputs(self, q: ComponentQuantities) -> dict[str, tuple[str, Expr]]:
        """Add local rejection and the effective osmotic pressure difference."""
        out = super().extra_outputs(q)
        j = out["flux"][1]
        r = ex.where(j + self.s > 0, j / ex.where(j + self.s > 0, j + self.s, 1), 1)
        out.update(rejection=("", r), osmotic_drop=("Pa", self.pi * r))
        return out


class ReverseOsmosis(_Selective):
    """Reverse osmosis with pressure-dependent rejection and fixed feed conditions."""

    type_name = "reverse_osmosis"


class Nanofiltration(_Selective):
    """Effective single-solute nanofiltration. Excludes ion-specific selectivity."""

    type_name = "nanofiltration"
