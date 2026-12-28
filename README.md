<div align="center">

<img src="https://github.com/otwin-core/otwin/blob/8cb34fda06b087cf42c16cb95de3545d6bc4f11f/assets/brand/logo-2400.png" width="44%" alt="Otwin">

<br><br>

[![PyPI](https://img.shields.io/pypi/v/otwin?style=flat-square&logo=pypi&logoColor=white&label=PyPI&labelColor=1d1d1f&color=7a2ffc)](https://pypi.org/project/otwin/)
[![crates.io](https://img.shields.io/crates/v/otwin-core?style=flat-square&logo=rust&logoColor=white&label=crates.io&labelColor=1d1d1f&color=7a2ffc)](https://crates.io/crates/otwin-core)
[![PyPI provenance](https://img.shields.io/badge/provenance-verified%20by%20PyPI-7a2ffc?style=flat-square&logo=pypi&logoColor=white&labelColor=1d1d1f)](https://pypi.org/project/otwin/#files)
[![SLSA 3](https://img.shields.io/badge/SLSA-Build%20L3-7a2ffc?style=flat-square&labelColor=1d1d1f)](https://github.com/otwin-core/otwin/attestations)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/otwin-core/otwin?style=flat-square&label=OpenSSF%20Scorecard&labelColor=1d1d1f&color=7a2ffc)](https://scorecard.dev/viewer/?uri=github.com/otwin-core/otwin)
[![License](https://img.shields.io/badge/license-Apache--2.0-7a2ffc?style=flat-square&logo=apache&logoColor=white&labelColor=1d1d1f)](https://github.com/otwin-core/otwin/blob/main/LICENSE)

</div>

**How much of a system’s behavior can we explain with the laws of physics,
what must we learn from data, and how confidently can we tell the two apart?**

Otwin is a Python library for building and testing digital twins. Start with
the equations that govern the equipment, use measurements to estimate what
you don’t know, then test the predictions on operating data the model has
never seen.

[Documentation](https://otwin.readthedocs.io/) · [Tutorials and notebooks](https://github.com/otwin-core/otwin/tree/main/tutorials) · [Component reference](https://github.com/otwin-core/otwin/blob/main/docs/reference/components.md) · [Julia](https://github.com/otwin-core/otwin/tree/main/julia/Otwin.jl)

## Quickstart

Install Otwin with Python 3.10 or later.

```bash
python -m pip install otwin
```

A pump transfers water from an open reservoir to a tank whose base is
30 m higher. The water in the upper tank starts at a depth of 2 m.
How high will it be after one hour?

![Process flow diagram from reservoir TK-101 through pump P-101 and rising main W-101 to elevated tank TK-102.](https://raw.githubusercontent.com/otwin-core/otwin/94b8a7cab13a2125dd57bda66d520ecd53e570bf/assets/engineering/pump.png)

[Download the editable drawing (DXF)](https://raw.githubusercontent.com/otwin-core/otwin/94b8a7cab13a2125dd57bda66d520ecd53e570bf/assets/engineering/pump.dxf)

```python
import otwin
from otwin.components.hydraulic import Pipe, Pump, Tank

reservoir = Tank(400.0, level=3.0, name="reservoir")
tower = Tank(300.0, level=2.0, base_elevation=30.0, name="tower")
pump = Pump(shutoff=4.6e5, max_flow=0.13, inertance=1000 * 1200 / 0.0314, name="pump")
pipe = Pipe(friction=8e6, name="main")

model = otwin.compile(reservoir >> pump >> pipe >> tower)
run = model.simulate(t_span=(0, 3600), dt=10.0)
print(f"Tower level: {run['tower.level'][-1]:.3f} m")
```

Expected output: `Tower level: 2.827 m`.

The level rises by **82.7 cm**. With no other inlets or outlets, every cubic
metre gained by the upper tank must come from the reservoir. This gives
us a check on the simulation before we compare it with measurements.

## From physical systems to engineering applications

![Equipment and instrumentation feed a physical model and parameter estimation. Validation on unseen data supports diagnosis, forecasting and optimization.](https://raw.githubusercontent.com/otwin-core/otwin/94b8a7cab13a2125dd57bda66d520ecd53e570bf/assets/engineering/architecture.png)

The equations tell us how a difference between inflow and outflow changes
the water level. A level sensor alone cannot tell us whether an unexpected
rise came from more water entering or less water leaving. A flow meter on
the inlet gives us an independent measurement that helps separate the two.

## Worked example — estimating valve flow and testing a forecast

[Tutorial 10](https://github.com/otwin-core/otwin/blob/main/tutorials/10_from_model_to_twin.md)
models a different elevated tank, with a 150 m² cross-section and a service
valve supplying a town. The experiment uses synthetic measurements, so we
can check the estimate against the value used to generate them.

**Physics.** The water balance relates the rate of change of level to the
net flow. The valve model relates outflow to opening and pressure drop.

**Data.** The valve’s flow coefficient is unknown. With measured inflow,
level and a known valve opening, Otwin estimates the coefficient from the
first three days. The estimate agrees with the simulated value to four
significant figures.

**Confidence.** Does that agreement make the level forecast reliable?
We calibrate prediction intervals on the next seven days and test them on
the final four. Then we let the pump deliver more water than scheduled
without telling the forecasting model.

![D3 chart of simulated coverage across 36 horizons. Coverage falls from 92% to 28.6% when inflow exceeds the schedule by 1%.](https://raw.githubusercontent.com/otwin-core/otwin/94b8a7cab13a2125dd57bda66d520ecd53e570bf/assets/engineering/inflow.png)

At **1% excess inflow**, the six-hour mean absolute error rises from
**1.02 cm to 8.06 cm**. Across all horizons, only **28.6%** of observations
fall inside the intervals. With a 90% minimum, Otwin rejects the intervals
once the audit is updated.

Giving the model the actual future inflow restores coverage to 92% in
simulation. That control isolates the source of the error. In operation,
we would need to account for uncertainty in the pump schedule itself.

[Run the notebook](https://github.com/otwin-core/otwin/blob/main/examples/10_from_model_to_twin.ipynb)
using the [source installation](https://github.com/otwin-core/otwin/tree/main/tutorials#installation).
The Quickstart also runs on PyPI 2.0.1.

[Interoperability specification](https://github.com/otwin-core/otwin-spec) · [Contributing](https://github.com/otwin-core/otwin/blob/main/CONTRIBUTING.md) · [Apache 2.0](https://github.com/otwin-core/otwin/blob/main/LICENSE) · [Notice](https://github.com/otwin-core/otwin/blob/main/NOTICE)
