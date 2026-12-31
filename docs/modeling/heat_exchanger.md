# Coupled heat exchange

```python
from otwin.heat_exchanger import CoupledExchanger, exchange
steady = exchange(ua=100, rate_a=100, rate_b=100, inlet_a=330, inlet_b=290)
assert steady.duty == 2000
hx = CoupledExchanger(ua=2, capacity_a=10, capacity_b=20,
                      temperature_a=330, temperature_b=300, name="hx")
```

The steady map reuses Otwin's effectiveness-NTU calculation. Supply UA
and mass flow times specific heat in W/K. Choose counter or parallel flow.
Duty is positive from A to B. Both streams are single phase.

The compiled composite instead represents two perfectly mixed inventories
with capacities in J/K. Connect thermal sources at `hx.a` and `hx.b`.
The wall transfers UA times the temperature difference. Check physical
heat with the sum of capacity times temperature, not the quadratic storage
function. For entropy production use the existing IPHS `heat_exchanger`.
A lumped transient and a distributed counterflow rating need not agree.
