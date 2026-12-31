# Membrane separation

A branch connects feed pressure to permeate pressure. Its flow is **only the
permeate**. Pin both pressures with storage or pressure boundaries. Use a
separate material balance for a concentrate outlet. Avoid imposing the flow
or inserting an unpinned algebraic junction. Reverse transport is blocked.

```python
import otwin
from otwin.components.hydraulic import Tank, Atmosphere
from otwin.components.membrane import ReverseOsmosis, stage_balance

ro = ReverseOsmosis(area=40, permeability=1e-11, feed_osmotic_pressure=2e5,
                    solute_permeability=1e-7, name="ro")
model = otwin.compile(Tank(level=100) >> ro >> Atmosphere())
y = model.outputs(model.initial_state())
balance = stage_balance(feed_flow=0.005, feed_concentration=2,
                        permeate_flow=y["ro.flow"], rejection=y["ro.rejection"])
```

This illustrative head represents pressure. Feed flow (m³/s) and concentration
(kg/m³) are external inputs. The example uses inlet conditions as representative
of the stage. At high recovery, resolve the changing concentration along the
module before using an effective rejection. The helper conserves volume and
solute mass and requires positive concentrate flow.

For all four classes supply active area in m² and clean permeance in m/(Pa s)
(divide L/(m² h bar) by 3.6e11). The hydraulic coefficient L is clean permeance
divided by (1 + fouling). MF and UF use J = L max(ΔP, 0). Supply observed
rejection separately to the balance for these classes.

NF and RO share a reduced single-solute solution-diffusion model. For forward
flow, J = L (ΔP − π R) and J (1 − R) = B R. Here π is local feed osmotic
pressure in Pa, B is solute permeability in m/s and R is rejection. The model
assumes osmotic pressure proportional to concentration. B = 0 gives ideal
rejection and zero flow below the osmotic threshold. At zero flux rejection
is a limit, not a quality measurement. The model omits polarization, axial
losses, ionic partitioning and energy recovery. Hydraulic power includes
separation work, with no explicit chemical energy state.

For comparison see the solvent and solute equations in WaterTAP's
[0D RO model](https://watertap.readthedocs.io/en/latest/technical_reference/unit_models/reverse_osmosis_0D.html).
