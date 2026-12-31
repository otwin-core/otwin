"""Kinetic laws for Otwin's batch, mixed and tanks-in-series reactors."""

from __future__ import annotations

import math
from collections.abc import Mapping

from .components.chemical import Concentrations, Reaction
from .expr import Expr

__all__ = ["arrhenius", "reversible", "SaturatingReaction"]


def arrhenius(
    reference_rate: float,
    *,
    activation_energy: float,
    temperature: float,
    reference_temperature: float = 298.15,
) -> float:
    """Scale a reference rate at a specified temperature (K), with Ea in J/mol."""
    if not all(
        math.isfinite(x) and x > 0
        for x in (reference_rate, temperature, reference_temperature)
    ) or not math.isfinite(activation_energy):
        raise ValueError("Check temperatures, energy and reference rate")
    try:
        rate = reference_rate * math.exp(
            activation_energy
            / 8.31446261815324
            * (1 / reference_temperature - 1 / temperature)
        )
    except OverflowError as exc:
        raise ValueError("Rate outside numeric range") from exc
    if not math.isfinite(rate) or rate <= 0:
        raise ValueError("Rate outside numeric range")
    return rate


def reversible(
    stoichiometry: Mapping[str, float],
    *,
    forward: float,
    reverse: float,
    volume: float = 1.0,
    name: str = "pair",
) -> tuple[Reaction, Reaction]:
    """Build two one-way mass-action reactions for positivity-preserving stepping."""
    if not all(map(math.isfinite, (*stoichiometry.values(), forward, reverse, volume))):
        raise ValueError("Expected finite stoichiometry and parameters")
    return (
        Reaction(stoichiometry, forward, volume=volume, name=name + "_forward"),
        Reaction(
            {s: -n for s, n in stoichiometry.items()},
            reverse,
            volume=volume,
            name=name + "_reverse",
        ),
    )


class SaturatingReaction(Reaction):
    """Single-substrate conversion to product with optional product inhibition."""

    def __init__(
        self,
        substrate: str,
        product: str,
        *,
        max_rate: float,
        half_saturation: float,
        inhibition: float | None = None,
        volume: float = 1.0,
        name: str | None = None,
    ):
        if (
            substrate == product
            or not all(
                math.isfinite(x) and x > 0 for x in (max_rate, half_saturation, volume)
            )
            or (
                inhibition is not None
                and (not math.isfinite(inhibition) or inhibition <= 0)
            )
        ):
            raise ValueError(
                "Require distinct species and finite positive kinetic parameters"
            )
        super().__init__(
            {substrate: -1.0, product: 1.0}, max_rate, order={}, volume=volume, name=name
        )
        self._source = substrate
        self._product = product
        self._half = self.add_parameter(
            "half_saturation", half_saturation, "mol/m^3", "half-saturation concentration"
        )
        self._inhib = (
            None
            if inhibition is None
            else self.add_parameter(
                "inhibition", inhibition, "mol/m^3", "product inhibition concentration"
            )
        )

    def molar_rate(self, c: Concentrations) -> Expr:
        """Rate in mol/s with noncompetitive product inhibition."""
        s = c[self._source]
        r = self.V * self.k * s / (self._half + s)
        return r if self._inhib is None else r / (1 + c[self._product] / self._inhib)

    def clone(self, name: str | None = None) -> SaturatingReaction:
        """Preserve the custom law and independent parameters in each reactor."""
        return SaturatingReaction(
            self._source,
            self._product,
            max_rate=self.value("k"),
            half_saturation=self.value("half_saturation"),
            inhibition=None if self._inhib is None else self.value("inhibition"),
            volume=self.value("volume"),
            name=name or self.name,
        )
