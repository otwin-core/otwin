"""Faradaic conversion and steady electrodialysis balances in SI units."""

from __future__ import annotations

import math
from dataclasses import dataclass

__all__ = ["FARADAY", "faradaic_rate", "ElectrodialysisResult", "electrodialysis"]
FARADAY = 96485.33212331002


def faradaic_rate(current: float, *, equivalents: int, efficiency: float) -> float:
    """Moles per second per cell for a specified charge requirement (mol e⁻/mol)."""
    if (
        type(equivalents) is not int
        or equivalents < 1
        or not math.isfinite(current)
        or current < 0
        or not 0 <= efficiency <= 1
    ):
        raise ValueError(
            "Check current, positive integer equivalents and efficiency in [0,1]"
        )
    return current * efficiency / (equivalents * FARADAY)


@dataclass(frozen=True)
class ElectrodialysisResult:
    """Outlet salt concentrations (mol/m³), net mol/s, DC W and kWh/m³ diluate."""

    diluate: float
    concentrate: float
    transfer: float
    power: float
    specific_energy: float


def electrodialysis(
    *,
    diluate_flow: float,
    concentrate_flow: float,
    diluate_in: float,
    concentrate_in: float,
    current: float,
    voltage: float,
    pairs: int,
    efficiency: float,
    equivalents: int = 1,
    diffusion_conductance: float = 0.0,
) -> ElectrodialysisResult:
    """Solve two mixed channels for a single neutral salt, with fixed water flows.

    Supply stack voltage and current, cell pair count and stack-wide
    back-diffusion conductance in m³/s. Efficiency covers migration only.
    """
    if (
        type(pairs) is not int
        or pairs < 1
        or not all(math.isfinite(x) and x > 0 for x in (diluate_flow, concentrate_flow))
        or not all(
            math.isfinite(x) and x >= 0
            for x in (voltage, diluate_in, concentrate_in, diffusion_conductance)
        )
    ):
        raise ValueError(
            "Invalid pair count, flow, voltage, concentration or conductance"
        )
    migration = pairs * faradaic_rate(
        current, equivalents=equivalents, efficiency=efficiency
    )
    if current and not voltage:
        raise ValueError("Supply stack voltage for nonzero current")
    g = diffusion_conductance
    transfer = (migration + g * (diluate_in - concentrate_in)) / (
        1 + g / diluate_flow + g / concentrate_flow
    )
    d = diluate_in - transfer / diluate_flow
    c = concentrate_in + transfer / concentrate_flow
    power = voltage * current
    sec = power / diluate_flow / 3.6e6
    if not all(map(math.isfinite, (d, c, transfer, power, sec))) or min(d, c) < 0:
        raise ValueError("Infeasible transfer or numeric range exceeded")
    return ElectrodialysisResult(d, c, transfer, power, sec)
