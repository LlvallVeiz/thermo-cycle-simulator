# Research notes: Rankine cycle and IAPWS-IF97

## Rankine cycle

The Rankine cycle models a steam power plant as four steady-flow processes:
isentropic pumping of liquid water to boiler pressure, constant-pressure heat
addition (boiling plus superheat), expansion through a turbine, and
constant-pressure condensation. The specific works and heats follow from
steady-flow energy balances on each component: turbine work `w_t = h3 - h4`,
pump work `w_p = h2 - h1`, heat input `q_in = h3 - h2`, heat rejected
`q_out = h4 - h1`, and thermal efficiency `eta = (w_t - w_p)/q_in`. Real
turbines and pumps are modeled with isentropic efficiencies comparing the
actual enthalpy change to the isentropic one between the same pressures.
The worked example used for validation here — ideal cycle, steam at 4 MPa and
400 °C, condenser at 15 kPa, giving h3 = 3214.4 kJ/kg, s3 = 6.7712 kJ/kg K,
x4 = 0.830, w_net = 1016 kJ/kg, eta = 34.1% — is published with its formulas
at https://coplain.com/learn/thermodynamics/rankine-cycle , where the
formulas are attributed to the textbooks by Cengel & Boles and by Moran et
al. This project reproduces that example from IF97 properties (program:
h3 = 3214.37 kJ/kg, w_net = 1016.33 kJ/kg,
eta = 0.3405); the small differences are steam-table
rounding in the published example.

## Reheat and regeneration

In a reheat cycle the steam expands partway, returns to the boiler for
reheating, and expands again; the practical benefit is a drier (higher
quality) turbine exhaust at high boiler pressures, with a modest efficiency
gain. In a regenerative cycle, steam bled from the turbine preheats the
feedwater. For one open (mixing) feedwater heater with bleed fraction y per
kg of boiler steam, the heater balance `y*h_bleed + (1-y)*h_condensate =
h_fwh_exit` fixes y; this project solves it directly and verifies the balance
residual is numerically zero. Background on IF97-based Rankine and reheat
calculations: https://www.fibub.com/science/steam-tables/ .

## IAPWS-IF97

IAPWS-IF97 is the industrial formulation for water/steam properties, split
into regions: region 1 (compressed liquid), region 2 (superheated vapor),
region 3 (near-critical), region 4 (saturation curve), and region 5
(high-temperature vapor). It replaces printed steam tables with polynomial
equations fitted to experimental data, which is why this project evaluates
every state with the `iapws` implementation of IF97 instead of interpolating
tables. A region-by-region overview is at
https://www.industrialunitconverter.com/blog/steam-tables-iapws-if97-deep-dive/ .
Two-phase states are handled through quality: at fixed pressure,
`x = (s - sf)/(sg - sf)` and `h = hf + x*(hg - hf)`, exact for equilibrium
mixtures.

## How the references map to the code

- Cycle formulas, isentropic efficiencies, and the validation example:
  `cycles/simple.py`, `cycles/reheat.py`, `validation.py`.
- Regenerative bleed-fraction balance: `cycles/regen.py`.
- IF97 property evaluation and two-phase handling: `properties.py`.
- Carnot bound reported with every result (`1 - T_cond/T_max`) as a sanity
  ceiling; the test suite asserts every computed efficiency stays below it.

## References

- https://coplain.com/learn/thermodynamics/rankine-cycle
- https://www.industrialunitconverter.com/blog/steam-tables-iapws-if97-deep-dive/
- https://www.fibub.com/science/steam-tables/
- Cengel & Boles, *Thermodynamics: An Engineering Approach* (textbook).
- Moran et al., *Fundamentals of Engineering Thermodynamics* (textbook).
