"""Conservative operations for constant-density process streams."""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from types import MappingProxyType

__all__ = ["Stream", "mix", "recycle", "TankInventory"]


@dataclass(frozen=True)
class Stream:
    """Forward flow in m³/s and concentrations in a common mass or molar basis."""

    flow: float
    concentrations: Mapping[str, float]

    def __post_init__(self) -> None:
        """Freeze a copy and require nonnegative SI values."""
        if (
            not self.concentrations
            or not math.isfinite(self.flow)
            or self.flow < 0
            or any(
                not s.strip() or not math.isfinite(c) or c < 0
                for s, c in self.concentrations.items()
            )
        ):
            raise ValueError("Invalid stream")
        object.__setattr__(
            self, "concentrations", MappingProxyType(dict(self.concentrations))
        )

    def split(self, fraction: float) -> tuple[Stream, Stream]:
        """Split without changing composition."""
        if not 0 <= fraction <= 1:
            raise ValueError("Fraction must be in [0,1]")
        return Stream(self.flow * fraction, self.concentrations), Stream(
            self.flow * (1 - fraction), self.concentrations
        )


def mix(*streams: Stream) -> Stream:
    """Mix streams by flow with explicit zeros for absent species."""
    if not streams or any(
        x.concentrations.keys() != streams[0].concentrations.keys() for x in streams
    ):
        raise ValueError("Provide matching species")
    q = math.fsum(x.flow for x in streams)
    if not q:
        raise ValueError("No flow to mix")
    return Stream(
        q,
        {
            s: math.fsum(x.flow * x.concentrations[s] for x in streams) / q
            for s in streams[0].concentrations
        },
    )


def recycle(
    feed: Stream,
    process: Callable[[Stream], Stream],
    fraction: float,
    *,
    rtol: float = 1e-10,
    max_iter: int = 500,
) -> tuple[Stream, Stream]:
    """Return converged product and return stream for a deterministic process.

    Split the process outlet, recycle fraction to the inlet, iterate to
    relative tolerance on both flow and each concentration.
    """
    if not 0 <= fraction < 1 or not 0 < rtol < 1 or not feed.flow:
        raise ValueError("Require positive feed, recycle below one and valid tolerance")
    inlet = feed
    for _ in range(max_iter):
        returned, product = process(inlet).split(fraction)
        new = mix(feed, returned)
        if math.isclose(new.flow, inlet.flow, rel_tol=rtol) and all(
            math.isclose(c, inlet.concentrations[s], rel_tol=rtol)
            for s, c in new.concentrations.items()
        ):
            return product, returned
        inlet = new
    raise RuntimeError("Recycle did not converge")


@dataclass(frozen=True)
class TankInventory:
    """Perfectly mixed tank of positive volume in m³."""

    volume: float
    concentrations: Mapping[str, float]

    def __post_init__(self) -> None:
        """Validate volume and composition."""
        if self.volume <= 0:
            raise ValueError("Empty tank")
        object.__setattr__(
            self,
            "concentrations",
            Stream(self.volume, self.concentrations).concentrations,
        )

    def advance(self, feed: Stream, *, outflow: float, duration: float) -> TankInventory:
        """Exact variable-volume mixing step at constant rates for duration in seconds."""
        if feed.concentrations.keys() != self.concentrations.keys() or not all(
            math.isfinite(x) and x >= 0 for x in (outflow, duration)
        ):
            raise ValueError("Check species, outflow and duration")
        delta = feed.flow - outflow
        v = self.volume + delta * duration
        if not math.isfinite(v) or v <= 0:
            raise ValueError("Invalid terminal volume")
        exposure = (
            duration / self.volume
            if delta == 0
            else math.log1p(delta * duration / self.volume) / delta
        )
        weight = -math.expm1(-feed.flow * exposure)
        return TankInventory(
            v,
            {
                s: (1 - weight) * c + weight * feed.concentrations[s]
                for s, c in self.concentrations.items()
            },
        )
