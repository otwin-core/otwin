# Faradaic conversion and electrodialysis

```python
from otwin.electroseparation import electrodialysis
result = electrodialysis(diluate_flow=.001, concentrate_flow=.002,
                         diluate_in=10, concentrate_in=20, current=10,
                         voltage=12, pairs=4, efficiency=.5)
```

All inputs are illustrative. Flows are in m³/s and concentrations in mol
of neutral salt per m³. For an electrochemical conversion, the function
`faradaic_rate` gives η I/(z F) mol/s. For salt transfer z counts charge
equivalents per formula unit on **one** side of the salt, avoiding double
counting. N cell pairs multiply migration, not stack electrical power.

Two well-mixed channels exchange salt at net rate
N η I/(z F) − G (Cconcentrate,out − Cdiluate,out). G in m³/s represents
the entire stack. Leave it at zero if empirical current efficiency already
includes back diffusion. Negative net transfer means diffusion dominates.
DC power is measured stack voltage times current. Specific energy excludes
pumps and conversion losses.

This screening balance rejects depletion beyond available salt. It does
not predict voltage, limiting current, co-ion selectivity, electrode
chemistry, water transport or safe operating limits.
