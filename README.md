<div align="center">

<img src="https://github.com/otwin-core/otwin/blob/8cb34fda06b087cf42c16cb95de3545d6bc4f11f/assets/brand/logo-2400.png" width="44%" alt="Otwin">

<br><br>

![PyPI Version](https://shieldcn.dev/pypi/otwin?variant=branded&size=sm&color=7a2ffc)
![Crate Version](https://shieldcn.dev/crates/v/otwin-core?variant=branded&size=sm&color=7a2ffc)
[![License](https://shieldcn.dev/badge/License-Apache%202.0-abcde3.svg?logo=apache&color=7a2ffc&valueColor=c1cada&size=sm)](https://github.com/otwin-core/otwin/blob/main/LICENSE)

<br>

</div>

**How much of a system’s behavior can we explain with the laws of physics,
what must we learn from data, and how confidently can we tell the two apart?**

Otwin is a Python library for building and testing digital twins. Start with
the equations that govern the equipment, use measurements to estimate what
you don’t know, then test the predictions on operating data the model has
never seen.

<div align="center">

<br>

[![Documentation](https://shieldcn.dev/badge/Docs-badge.svg?variant=outline&size=lg&theme=zinc&logo=readthedocs)](https://otwin.readthedocs.io/)
&nbsp;
[![Tutorials](https://shieldcn.dev/badge/Tutorials-badge.svg?variant=outline&size=lg&theme=zinc&logo=lu%3ALibraryBig)](https://github.com/otwin-core/otwin/tree/main/tutorials)
&nbsp;
[![badge](https://shieldcn.dev/badge/Components%20list-badge.svg?variant=outline&size=lg&theme=zinc&logo=lu%3ALayoutList)](https://github.com/otwin-core/otwin/blob/main/docs/reference/components.md)

</div>

<br>

## Quickstart

Install Otwin with Python 3.10 or later.

```bash
pip install otwin
```

From Julia console, with Julia 1.10 or later

```julia
using Pkg

Pkg.add(
    url = "https://github.com/otwin-core/otwin",
    subdir = "julia/Otwin.jl"
)
```
then:
```julia
using Otwin
```

Example: A pump transfers water from an open reservoir to a tank whose base is
30 m higher. The water in the upper tank starts at a depth of 2 m.
How high will it be after one hour?

<div align="center">

<br>

<img src="https://raw.githubusercontent.com/otwin-core/otwin/94b8a7cab13a2125dd57bda66d520ecd53e570bf/assets/engineering/pump.png" width="90%" >

<br>

[![badge](https://shieldcn.dev/badge/Download-.dxf.svg?size=sm&theme=neutral&logo=ri%3AFaFileDownload)](https://raw.githubusercontent.com/otwin-core/otwin/94b8a7cab13a2125dd57bda66d520ecd53e570bf/assets/engineering/pump.dxf)
</div>

<br>

Python:

<!-- otwin-quickstart -->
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

Julia:

```julia
using Otwin

h = components(:hydraulic)

reservoir = h.Tank(400.0; level=3.0, name="reservoir")
tower = h.Tank(300.0; level=2.0, base_elevation=30.0, name="tower")

pump = h.Pump(
    shutoff=4.6e5,
    max_flow=0.13,
    inertance=1000*1200/0.0314,
    name="pump"
)

pipe = h.Pipe(; friction=8e6, name="main")

model = Otwin.compile(
    Otwin.chain(reservoir, pump, pipe, tower)
)

tr = simulate(model, 0.0:10.0:3600.0)

println("Tower level: ", round(tr["tower.level"][end]; digits=3), " m")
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

> [!TIP]
> **Physics.** The water balance relates the rate of change of level to the net flow. The valve model relates outflow to opening and pressure drop.

> [!TIP]
> **Data.** The valve’s flow coefficient is unknown. With measured inflow, level and a known valve opening, Otwin estimates the coefficient from the first three days. The estimate agrees with the simulated value to four significant figures.

> [!IMPORTANT]
> **Confidence.** Does that agreement make the level forecast reliable? We calibrate prediction intervals on the next seven days and test them on the final four. Then we let the pump deliver more water than scheduled without telling the forecasting model.

<br>

![D3 chart of simulated coverage across 36 horizons. Coverage falls from 92% to 28.6% when inflow exceeds the schedule by 1%.](https://raw.githubusercontent.com/otwin-core/otwin/94b8a7cab13a2125dd57bda66d520ecd53e570bf/assets/engineering/inflow.png)

<br>

> Output: At **1% excess inflow**, the six-hour mean absolute error rises from **1.02 cm to 8.06 cm**. Across all horizons, only **28.6%** of observations fall inside the intervals. With a 90% minimum, Otwin rejects the intervals once the audit is updated. Giving the model the actual future inflow restores coverage to 92% in simulation. That control isolates the source of the error. In operation, we would need to account for uncertainty in the pump schedule itself.


<div align="center">

<sub> [Interoperability](https://github.com/otwin-core/otwin-spec) &nbsp;&nbsp; [Contributing](https://github.com/otwin-core/otwin/blob/main/CONTRIBUTING.md) &nbsp;&nbsp;  [Notice](https://github.com/otwin-core/otwin/blob/main/NOTICE) &nbsp;&nbsp;
Copyright Otwin 2026 </sub>

</div>
