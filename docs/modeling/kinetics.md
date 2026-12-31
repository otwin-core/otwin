# Reactor kinetics

```python
from otwin.components.chemical import MixedReactor
from otwin.kinetics import SaturatingReaction, reversible, arrhenius
k = arrhenius(1, activation_energy=10000, temperature=310)
pair = reversible({"A": -1, "B": 1}, forward=k, reverse=.2)
rx = SaturatingReaction("B", "C", max_rate=.1, half_saturation=1, inhibition=2)
tank = MixedReactor(3, .01, {"A": 1, "B": 0, "C": 0}, [*pair, rx])
```

Connect doses to inlet ports and accumulators or downstream reactors to all
outlets. Each direction has its own mass-action order and rate units. Supply
physically consistent rate constants. The model does not infer equilibrium
from thermodynamic data. Arrhenius adjusts a reference rate once per
temperature interval (K, J/mol), without a heat balance.

Saturation converts one mole to one mole. The volumetric rate is
k S/(K + S) divided by (1 + P/Ki) when product inhibition is enabled.
The compiled k is the maximum rate in mol/(m³ s). Both concentration
constants are in mol/m³. Clone before reusing a reaction in another vessel.
