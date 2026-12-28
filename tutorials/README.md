# Otwin tutorials

Each page pairs an engineering question with a runnable notebook. For water
systems, start with **05** for hydraulics, **08** for energy conversion, or
**10** for fitting, calibration and forecast acceptance.

## Installation

The notebooks track the source tree. The 2.0.1 release on PyPI lacks the
tutorials extra and modules needed by 06 and 10. From a fresh environment
with Python 3.12, run the following commands at the repository root.

```bash
python -m pip install -e ".[tutorials]"
python tutorials/src/10_from_model_to_twin.py
```

The NumPy backend works without Rust. To build the matching engine locally
with a Rust toolchain, run `python -m pip install ./crates/otwin-engine`.
To edit cells interactively, open the notebook in a Jupyter kernel using the
same environment. No hardware connection is needed.

## Choose a question

| # | Worked example | Engineering question | Code |
|---|---|---|---|
| 01 | [Battery energy storage](01_battery_energy_storage.md) | Where does the heat go during dispatch? | [Notebook](../examples/01_battery_energy_storage.ipynb) |
| 02 | [DC distribution feeder](02_dc_distribution_feeder.md) | How much voltage does the load receive? | [Notebook](../examples/02_dc_distribution_feeder.ipynb) |
| 03 | [Vehicle suspension](03_vehicle_suspension.md) | What does ride comfort cost in suspension travel? | [Notebook](../examples/03_vehicle_suspension.ipynb) |
| 04 | [Wind turbine drivetrain](04_wind_turbine_drivetrain.md) | How does a gust load the shaft? | [Notebook](../examples/04_wind_turbine_drivetrain.ipynb) |
| 05 | [Municipal water supply](05_water_supply.md) | Can a level trace distinguish a leak from a fouled filter? | [Notebook](../examples/05_water_supply.ipynb) |
| 06 | [Wastewater treatment](06_wastewater_disinfection.md) | How does a change in flow affect residence time? | [Notebook](../examples/06_wastewater_disinfection.ipynb) |
| 07 | [Heated building](07_heated_building.md) | How does insulation change heat demand? | [Notebook](../examples/07_heated_building.ipynb) |
| 08 | [Motor-driven pump](08_motor_driven_pump.md) | How much electrical input reaches the water? | [Notebook](../examples/08_motor_driven_pump.ipynb) |
| 09 | [Flywheel storage](09_flywheel_storage.md) | Does the energy balance close over a cycle? | [Notebook](../examples/09_flywheel_storage.ipynb) |
| 10 | [From a model to a digital twin](10_from_model_to_twin.md) | When should a forecast interval be refused? | [Notebook](../examples/10_from_model_to_twin.ipynb) |

## Reproduce the figures

The [drawing sources](../assets/tutorials/drawings) include CadQuery models
and programmatic schematics. These are illustrative systems. The water tower
uses simulated observations. No field validation is implied.

Edit the percent-format scripts under [src](src). Run
`python tutorials/build.py 10` to rebuild page 10 and its notebook.
The [D3.js renderer](inflow.mjs) reads the numerical results from the saved
notebook. To regenerate the SVG from the repository root, run:

```bash
npm install --prefix tutorials --no-save --no-package-lock --ignore-scripts d3@7.9.0
node tutorials/inflow.mjs
```

[Back to Otwin](../README.md) · [Components and units](../docs/reference/components.md)
