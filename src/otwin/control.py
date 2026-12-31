"""Discrete feedback laws with explicit memory for sampled simulations."""

from __future__ import annotations

import math
from dataclasses import dataclass

from .instrumentation import Reading

__all__ = ["PID", "PIDState", "Relay"]


@dataclass(frozen=True)
class PIDState:
    """Last command, integral contribution, filtered slope and last valid value."""

    command: float
    integral: float = 0.0
    slope: float = 0.0
    previous: float | None = None
    tracking: bool = False

    def __post_init__(self) -> None:
        """Reject corrupted controller memory."""
        if not all(map(math.isfinite, (self.command, self.integral, self.slope))) or (
            self.previous is not None and not math.isfinite(self.previous)
        ):
            raise ValueError("Controller memory must be finite")


@dataclass(frozen=True)
class PID:
    """Parallel PID with derivative on measurement and conditional integration.

    Use signed gains (negative for an outlet valve regulating tank level).
    Output limits apply in manipulated-variable units.
    """

    kp: float
    ki: float = 0.0
    kd: float = 0.0
    bias: float = 0.0
    lower: float = 0.0
    upper: float = 1.0
    derivative_time: float = 0.0

    def __post_init__(self) -> None:
        """Check gains, actuator range and filter time."""
        if (
            not all(
                map(
                    math.isfinite,
                    (
                        self.kp,
                        self.ki,
                        self.kd,
                        self.bias,
                        self.lower,
                        self.upper,
                        self.derivative_time,
                    ),
                )
            )
            or self.lower >= self.upper
            or self.derivative_time < 0
        ):
            raise ValueError("Invalid PID settings")

    def update(
        self,
        reading: Reading,
        *,
        target: float,
        dt: float,
        state: PIDState | None = None,
        manual: float | None = None,
        fallback: float | None = None,
    ) -> PIDState:
        """Compute a bounded command for the next hold interval.

        Manual has priority. On a bad reading require an explicit fallback.
        The first automatic PI/PID sample tracks the last manual or fallback
        output. P/PD resumes directly. Integration uses the current error.
        """
        if not math.isfinite(dt) or dt <= 0 or not math.isfinite(target):
            raise ValueError("Require positive finite dt and finite target")
        if state is not None and not self.lower <= state.command <= self.upper:
            raise ValueError("Previous command outside controller limits")
        measured = reading.value
        if (
            manual is not None
            or reading.quality != "good"
            or measured is None
            or not math.isfinite(measured)
        ):
            forced = manual if manual is not None else fallback
            if forced is None or not self.lower <= forced <= self.upper:
                raise ValueError("Supply an in-range manual or fallback command")
            return PIDState(forced, tracking=True)
        error = target - measured
        slope = 0.0
        if self.kd and state is not None and state.previous is not None:
            slope = (self.derivative_time * state.slope + measured - state.previous) / (
                self.derivative_time + dt
            )
        base = self.bias + self.kp * error - self.kd * slope
        integral = 0.0
        if self.ki:
            if state is not None and state.tracking:
                return PIDState(state.command, state.command - base, slope, measured)
            integral = state.integral if state is not None else 0.0
            change = self.ki * error * dt
            # Admit only the part of this increment that fits the remaining range.
            if change > 0:
                integral += min(change, max(0.0, self.upper - base - integral))
            else:
                integral += max(change, min(0.0, self.lower - base - integral))
        raw = base + integral
        if not math.isfinite(raw):
            raise ValueError("Nonfinite PID output")
        return PIDState(min(self.upper, max(self.lower, raw)), integral, slope, measured)


@dataclass(frozen=True)
class Relay:
    """Two-position strategy with hysteresis and selectable acting direction."""

    low: float
    high: float
    on_high: bool = True

    def __post_init__(self) -> None:
        """Require distinct finite switching thresholds."""
        if (
            not math.isfinite(self.low)
            or not math.isfinite(self.high)
            or self.low >= self.high
        ):
            raise ValueError("Expected low < high")

    def update(
        self, reading: Reading, *, running: bool, fallback: bool | None = None
    ) -> bool:
        """Switch at thresholds, retaining prior state inside the band."""
        value = reading.value
        if reading.quality != "good" or value is None or not math.isfinite(value):
            if fallback is None:
                raise ValueError("Supply a fallback state for invalid measurements")
            return fallback
        if value >= self.high:
            return self.on_high
        if value <= self.low:
            return not self.on_high
        return running
