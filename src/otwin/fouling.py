"""Resistance growth driven by cumulative permeate per unit membrane area."""

from __future__ import annotations

import math
from dataclasses import dataclass

__all__ = ["FoulingState", "FoulingLaw", "FiltrationStep"]


def _check(**values: float) -> None:
    """Reject invalid inputs before they propagate into a cycle."""
    for key, value in values.items():
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"{key} must be finite and nonnegative")


@dataclass(frozen=True)
class FoulingState:
    """Added resistances divided by clean resistance, relative to a chosen wash."""

    reversible: float = 0.0
    persistent: float = 0.0

    def __post_init__(self) -> None:
        """Validate relative resistances."""
        _check(reversible=self.reversible, persistent=self.persistent, total=self.total)

    @property
    def total(self) -> float:
        """Value for the compiled component's fouling parameter."""
        return self.reversible + self.persistent

    def clean(self, removal: float, *, persistent_removal: float = 0.0) -> FoulingState:
        """Remove specified fractions in an instantaneous maintenance event."""
        _check(removal=removal, persistent_removal=persistent_removal)
        if max(removal, persistent_removal) > 1:
            raise ValueError("Removal fractions cannot exceed one")
        return FoulingState(
            self.reversible * (1 - removal), self.persistent * (1 - persistent_removal)
        )


@dataclass(frozen=True)
class FiltrationStep:
    """End state, cumulative permeate per area (m) and final flux (m/s)."""

    state: FoulingState
    specific_volume: float
    end_flux: float


@dataclass(frozen=True)
class FoulingLaw:
    """Constant resistance increments per metre of specific permeate volume."""

    reversible_rate: float
    persistent_rate: float

    def __post_init__(self) -> None:
        """Validate growth rates in inverse metres."""
        _check(
            reversible_rate=self.reversible_rate,
            persistent_rate=self.persistent_rate,
            total=self.reversible_rate + self.persistent_rate,
        )

    @classmethod
    def from_cycle(
        cls,
        *,
        specific_volume: float,
        before_wash: float,
        after_wash: float,
        removal: float = 1.0,
    ) -> FoulingLaw:
        """Infer rates for one initially clean cycle and known reversible removal.

        Supply normalized added resistances immediately before and after a
        wash that leaves the persistent resistance untouched.
        """
        _check(
            specific_volume=specific_volume,
            before_wash=before_wash,
            after_wash=after_wash,
            removal=removal,
        )
        if not specific_volume or not 0 < removal <= 1:
            raise ValueError("Require positive volume and removal in (0, 1]")
        recovered = (before_wash - after_wash) / removal
        if recovered < 0 or (
            recovered > before_wash
            and not math.isclose(recovered, before_wash, rel_tol=1e-12)
        ):
            raise ValueError("Inconsistent wash observations")
        reversible = min(recovered, before_wash)
        return cls(
            reversible / specific_volume, (before_wash - reversible) / specific_volume
        )

    def advance(self, state: FoulingState, *, specific_volume: float) -> FoulingState:
        """Update from measured or integrated forward volume divided by area."""
        _check(specific_volume=specific_volume)
        return FoulingState(
            state.reversible + self.reversible_rate * specific_volume,
            state.persistent + self.persistent_rate * specific_volume,
        )

    def constant_pressure(
        self, state: FoulingState, *, clean_flux: float, duration: float
    ) -> FiltrationStep:
        """Integrate Darcy filtration exactly at fixed net pressure for duration (s).

        clean_flux is the unfouled flux (m/s) at the same net pressure.
        """
        _check(clean_flux=clean_flux, duration=duration)
        a = 1 + state.total
        k = self.reversible_rate + self.persistent_rate
        z = clean_flux * duration
        _check(clean_specific_volume=z)
        # Positive root of a v + k v² / 2 = z, stable as k tends to zero.
        root = math.hypot(a, math.sqrt(2) * math.sqrt(k) * math.sqrt(z))
        _check(root=root)
        volume = z / (a / 2 + root / 2)
        final = self.advance(state, specific_volume=volume)
        return FiltrationStep(final, volume, clean_flux / (1 + final.total))
