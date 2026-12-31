"""Sampled sensor and linear transmitter models for simulation."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

__all__ = ["Sensor", "Transmitter", "Reading"]


@dataclass(frozen=True)
class Reading:
    """Decoded engineering value, transmitted mA and simulation quality flag."""

    value: float | None
    current_ma: float | None
    quality: Literal["good", "low", "high", "missing"]


@dataclass(frozen=True)
class Transmitter:
    """Linear 4–20 mA conversion with optional uniform ADC quantization."""

    lower: float
    upper: float
    bits: int | None = None

    def __post_init__(self) -> None:
        """Check span and converter resolution."""
        if not math.isfinite(self.upper - self.lower) or self.upper <= self.lower:
            raise ValueError("Expected finite, increasing transmitter limits")
        if self.bits is not None and (
            type(self.bits) is not int or not 1 <= self.bits <= 32
        ):
            raise ValueError("ADC bits must be an integer from 1 to 32")

    def decode(self, current_ma: float | None) -> Reading:
        """Decode mA. Flag out-of-range currents before clipping."""
        if current_ma is None or not math.isfinite(current_ma):
            return Reading(None, None, "missing")
        fraction = min(1.0, max(0.0, (current_ma - 4.0) / 16.0))
        if self.bits is not None:
            top = (1 << self.bits) - 1
            fraction = round(fraction * top) / top
        value = self.lower + (self.upper - self.lower) * fraction
        return Reading(
            value,
            current_ma,
            "low" if current_ma < 4 else "high" if current_ma > 20 else "good",
        )

    def transmit(self, value: float | None) -> Reading:
        """Simulate clipping, then conversion. Retain the pre-clip range flag."""
        if value is None or not math.isfinite(value):
            return Reading(None, None, "missing")
        if value < self.lower:
            return Reading(self.lower, 4.0, "low")
        if value > self.upper:
            return Reading(self.upper, 20.0, "high")
        return self.decode(
            4.0 + 16.0 * ((value - self.lower) / (self.upper - self.lower))
        )


@dataclass(frozen=True)
class Sensor:
    """First-order sensing element, with errors applied after the lag.

    Bias and noise standard deviation use process units. Drift is per
    second, gain is dimensionless and time constant is in seconds.
    """

    transmitter: Transmitter
    time_constant: float = 0.0
    gain: float = 1.0
    bias: float = 0.0
    drift: float = 0.0
    noise_std: float = 0.0

    def __post_init__(self) -> None:
        """Validate error parameters."""
        if (
            not all(
                map(
                    math.isfinite,
                    (
                        self.time_constant,
                        self.gain,
                        self.bias,
                        self.drift,
                        self.noise_std,
                    ),
                )
            )
            or self.time_constant < 0
            or self.noise_std < 0
        ):
            raise ValueError(
                "Expected finite sensor settings and nonnegative lag and noise"
            )

    def sample(
        self,
        truth: float,
        *,
        time: float,
        previous: float | None = None,
        dt: float = 0.0,
        noise: float | None = None,
        dropout: bool = False,
    ) -> tuple[float, Reading]:
        """Return new lag state and reading. Time is elapsed since calibration.

        Supply a standard normal draw when noise is enabled. Dropout
        interrupts the transmitted signal while the sensing element evolves.
        """
        if (
            not all(map(math.isfinite, (truth, time, dt)))
            or time < 0
            or dt < 0
            or (previous is not None and not math.isfinite(previous))
        ):
            raise ValueError("Check time, process value and previous sensor state")
        lag = truth
        if previous is not None and self.time_constant:
            lag = previous + (truth - previous) * (-math.expm1(-dt / self.time_constant))
        if dropout:
            return lag, self.transmitter.transmit(None)
        if (noise is None and self.noise_std) or (
            noise is not None and not math.isfinite(noise)
        ):
            raise ValueError("Provide a finite standardized noise draw")
        value = (
            self.gain * lag
            + self.bias
            + self.drift * time
            + self.noise_std * (noise or 0.0)
        )
        return lag, self.transmitter.transmit(value)
