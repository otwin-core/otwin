# Mixing, splitting, recycle and storage

```python
from otwin.streams import Stream, TankInventory, mix, recycle
fresh = Stream(.01, {"salt": 1})
combined = mix(fresh, Stream(.005, {"salt": 4}))
product, bypass = combined.split(.8)
tank = TankInventory(10, {"salt": 0})
end = tank.advance(product, outflow=.01, duration=600)
out, loop = recycle(fresh, lambda x: x, .25)
```

Use constant density, m³/s, m³ and seconds. Use identical species keys and
consistent concentration units. Mixing conserves component rates. Recycle
takes a steady, deterministic outlet function and a return fraction. It
raises on nonconvergence. The process owns any losses or other outlets.

The tank integrates V dC/dt = Qin (Cin − C) with dV/dt = Qin − Qout
analytically per constant interval. Split at every change of conditions.
Stop before emptying. These Python operations do not solve pressure networks.
