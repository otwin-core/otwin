# Valve design and scope

[Modelica.Fluid.Valves.ValveIncompressible](https://doc.modelica.org/om/Modelica.Fluid.Valves.ValveIncompressible.html)
already covers liquid valves for Modelica users, including reverse-flow options.
Keep vendor characteristics, actuator dynamics and detailed valve sizing in
dedicated models. Otwin needs a smaller primitive for scientists checking
dissipation or fitting a restriction in a compiled hydraulic network.

Reuse the existing Orifice branch, scaling the flow by the effective area
fraction. A command changes dissipation and has no conjugate power port.
At zero leakage, imposed flow has no finite inverse for a closed valve.
Reject such topologies even for a currently open parameter, since the
parameter can change after compilation. A positive leakage fraction is an
explicit physical assumption, never a hidden numerical regularizer.
This is a quasi-steady liquid model. It does not predict water hammer,
cavitation, valve travel or switching transients.

## Reproduce the half-open drain

For a 1 m² tank starting at 2 m, integrate the orifice law up to 5 s,
before the tank empties. With a 0.1 m² outlet, a discharge coefficient
of 0.6 and zero leakage, 50% opening gives 0.05 m² of effective area.

```python
import math
import otwin
from otwin.components.hydraulic import Atmosphere, Tank, Valve

v = Valve(area=0.1, opening=None, name="outlet")
m = otwin.compile(Tank(level=2, name="tank") >> v >> Atmosphere())
tr = m.simulate(t_span=(0, 5), dt=0.01, solver="rk4", inputs={"outlet.opening": 0.5})
expected = (math.sqrt(2) - 0.6 * 0.05 * math.sqrt(2 * 9.81) * 5 / 2) ** 2
assert abs(tr["tank.level"][-1] - expected) < 1e-8
```

With a fixed opening, use `Valve(opening=0.5)`. For isolation use
`Valve(opening=0)`. For a non-return device use `CheckValve()` oriented
from port a to b. With `CheckValve(leak=0.1)` a reversed head produces
10% of the flow magnitude at the corresponding forward head.
A very small leak can make the dynamics stiff. Check time-step convergence.
