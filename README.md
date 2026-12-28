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

# Physical models and forecast validation for engineering systems

Otwin is a Python library for building and testing digital twins. Connect
components, simulate the equipment, fit parameters to measurements and check
how well predictions hold up on new data. The same forecast audit can run on
predictions from an external model.

[Documentation](https://otwin.readthedocs.io/) · [Tutorials and notebooks](https://github.com/otwin-core/otwin/tree/main/tutorials) · [Component reference](https://github.com/otwin-core/otwin/blob/main/docs/reference/components.md) · [Julia](https://github.com/otwin-core/otwin/tree/main/julia/Otwin.jl)

## Can you trust a six-hour forecast?

A pump fills a water tower. The operator knows the schedule, but what happens
if the actual inflow exceeds the plan by just 1%?

![Simulated water tower. Coverage across forecast horizons drops from 92% to 29% when inflow exceeds the plan by 1%.](https://raw.githubusercontent.com/otwin-core/otwin/main/tutorials/images/inflow.svg)

In this **synthetic experiment**, the six-hour mean absolute level error
rises from **1.02 cm to 8.06 cm**. Giving the model the actual future
inflow restores coverage in simulation. In service, future flow is uncertain.
[Reproduce the experiment](https://github.com/otwin-core/otwin/blob/main/tutorials/10_from_model_to_twin.md)
to see how a measured coverage floor can block an interval after a failed audit.

## Run a pump model

Python 3.10+. Install `python -m pip install otwin` for NumPy and SciPy,
or `python -m pip install "otwin[engine]"` for the optional Rust backend.
This example also works with the published 2.0.1 package. For the forecast
audit and all ten notebooks, use the [source installation](https://github.com/otwin-core/otwin/tree/main/tutorials#installation).

Two open tanks exchange water through a pump and a pipe. The tower base is
30 m above the reservoir base. How far does the water rise in one hour?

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

Expected output: `Tower level: 2.827 m`. The tanks have no other inlets or
outlets, so their combined volume should stay constant.

## From equations to decisions

- **Model.** Connect hydraulic, mechanical, electrical, thermal and chemical
  components. Inspect the compiled equations, units and representation.
  The energy check has a first-law interpretation for power-conjugate ports.
- **Identify.** Fit unknown parameters and inspect which ones the observations
  can distinguish. Add a learned residual when the data justify it.
- **Validate.** Reserve separate time periods for fitting, calibration and
  audit. Check coverage by forecast horizon before relying on an interval.
- **Decide.** Configure an `Envelope` to reject requests outside the tested
  range. Refresh its evidence when operating conditions change.

[Interoperability specification](https://github.com/otwin-core/otwin-spec) · [Contributing](https://github.com/otwin-core/otwin/blob/main/CONTRIBUTING.md) · [Apache 2.0](https://github.com/otwin-core/otwin/blob/main/LICENSE) · [Notice](https://github.com/otwin-core/otwin/blob/main/NOTICE)
