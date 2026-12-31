# Multisolute transport

```python
from otwin.multisolute import Solute, separate

feed = {"salt": Solute(2, 1e-6, 1e5), "organic": Solute(3, 3e-6, 2e5)}
result = separate(feed, feed_flow=.01, area=10, pressure=450000,
                  permeability=1e-11, fouling=1)
assert abs(result.flux - 1e-6) < 1e-15
```

This synthetic case uses m³/s, m², Pa and m/(Pa s). Each effective solute
has concentration in kg/m³, B in m/s and a linear osmotic slope in Pa per
kg/m³. A single water flux J satisfies J/L + Σ πᵢ J/(J+Bᵢ) = ΔP for positive
flow, with L the fouled permeance. The left side increases monotonically.
A perfectly retained species contributes its full osmotic pressure even
at zero flow. Below threshold the forward branch closes.

This steady Python calculation uses the [stage balance](membranes.md) for
each solute. Use neutral solutes or effective salts. There is no charge
balance, activity correction or independent ion prediction. Zero-flow
concentrations are limits. At high recovery inlet properties alone are
insufficient. Compare against measured permeate and concentrate analyses.

For other unit operations, use `transport(flow, concentrations)` to compute
advective rates. Pass totals to `inventory_rate(inlets=..., outlets=...,
sources=...)` for the rate of change of each inventory. Supply explicit zeros
for absent species. Keep the same basis throughout (kg or mol). A negative
source represents consumption. These are instantaneous balances.
