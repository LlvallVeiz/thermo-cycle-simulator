# thermo-cycle-simulator

A Rankine-cycle simulator for steam power plants: simple, reheat, and
regenerative (one open feedwater heater) cycles computed end to end from
IAPWS-IF97 water/steam properties, with parametric sweeps, T-s diagrams, and
Markdown/HTML/CSV/JSON reports. Every number in this README comes from a real
run of the code in this repository.

## Headline results (real runs)

| Cycle | Conditions | Efficiency | w_net (kJ/kg) | Turbine-exit quality |
|---|---|---|---|---|
| Simple, ideal | 4 MPa, 400 °C, 15 kPa | 34.05% | 1016.33 | 0.8296 |
| Simple, actual (eta_t = eta_p = 0.85) | 4 MPa, 400 °C, 15 kPa | 28.91% | 862.56 | 0.8941 |
| Reheat | 15 MPa, 600 °C, reheat 4 MPa, 10 kPa | 44.99% | 1753.49 | 0.8962 |
| Regenerative, 1 open FWH | 4 MPa, 400 °C, 15 kPa, FWH 0.5 MPa | 36.10% | 927.93 | 0.8296 |

The regenerative cycle beats the simple cycle at the same boiler/condenser
conditions (36.10% vs 34.05%),
with a bleed fraction y = 0.1655. Reheat raises the
turbine-exit quality from 0.8041 (simple cycle at
15 MPa/600 °C/10 kPa) to 0.8962, i.e. drier steam at the
turbine exhaust, and raises efficiency from 43.03% to
44.99% in this example. For a 100 MW target the ideal
4 MPa plant needs 98.39 kg/s of steam
(steam rate 3.542 kg/kWh, back-work ratio
0.0040, Carnot bound 51.40% between
the condenser saturation temperature and the 400 °C steam temperature).

## Background

The Rankine cycle is the vapor power cycle behind most steam power plants:
water is pumped to boiler pressure, heated and superheated in the boiler,
expanded through a turbine, and condensed back to liquid. With state points
numbered 1 (condenser exit) to 4 (turbine exit) for the simple cycle, the
specific energy flows are

- turbine work `w_t = h3 - h4`
- pump work `w_p = h2 - h1`
- heat input `q_in = h3 - h2`
- heat rejected `q_out = h4 - h1`
- thermal efficiency `eta = (w_t - w_p) / q_in`

Actual components use isentropic efficiencies: `eta_t = (h3 - h4)/(h3 - h4s)`
and `eta_p = (h2s - h1)/(h2 - h1)`, where the `s` subscript denotes the
isentropic exit state at the same pressure. Reheat expands the steam in two
turbine stages with reheating between them, which mainly dries the exhaust
steam. Regeneration bleeds a fraction of steam to a feedwater heater so the
boiler heats already-warm feedwater, raising the average temperature of heat
addition. All water/steam properties are evaluated with the IAPWS-IF97
industrial formulation (regions 1-5: compressed liquid, superheated vapor,
near-critical, saturation, and high-temperature vapor) through the `iapws`
Python package; two-phase states are resolved from quality, e.g.
`x = (s - sf)/(sg - sf)` at fixed pressure. See `docs/RESEARCH.md` for the
sourced background.

## Validation against the textbook example

Ideal Rankine cycle at 4 MPa, 400 °C, condenser 15 kPa, compared with the
published worked example (steam-table values, rounded). Differences are the
program value minus the reference:

| Quantity | Program (IF97) | Reference | Difference |
|---|---|---|---|
| h3 (kJ/kg) | 3214.37 | 3214.4 | -0.0265 |
| s3 (kJ/kg K) | 6.7712 | 6.7712 | -0.000008 |
| x4 | 0.8296 | 0.830 | -0.000419 |
| w_net (kJ/kg) | 1016.33 | 1016 | +0.3299 |
| efficiency | 0.3405 | 0.341 | -0.000453 |

Property anchor at 3 MPa: program hg = 2803.26 kJ/kg
(reference 2803.26, diff +0.0047) and
sg = 6.1858 kJ/kg K (reference 6.1858,
diff -0.000012). The test suite also asserts, across a
parameter grid, that efficiency stays below the Carnot bound and that the
energy balance closes (`q_in = w_net + q_out`, residual < 1e-6 kJ/kg), that
reheat raises exhaust quality, and that the regenerative cycle beats the
simple cycle at identical conditions.

Ideal-cycle state table from the run above:

| State | P (MPa) | T (C) | h (kJ/kg) | s (kJ/kg K) | x | Phase |
|---|---|---|---|---|---|---|
| 1-condenser-exit | 0.015 | 53.97 | 225.94 | 0.7548 | 0.0000 | saturated liquid |
| 2-pump-exit | 4 | 54.12 | 229.97 | 0.7548 | - | compressed liquid |
| 3-boiler-exit | 4 | 400.00 | 3214.37 | 6.7712 | - | superheated vapor |
| 4-turbine-exit | 0.015 | 53.97 | 2194.01 | 6.7712 | 0.8296 | liquid-vapor mixture |

## Parametric sweep findings

From `examples/output/sweep-summary.txt` (simple cycle, one parameter varied
at a time around 4 MPa / 400 °C / 15 kPa):

```
As boiler_pressure_MPa rises across the sweep, thermal_efficiency increases monotonically (0.3096 -> 0.3759).
As boiler_pressure_MPa rises across the sweep, w_net_kJ_per_kg increases monotonically (935.2 -> 1076).
As boiler_pressure_MPa rises across the sweep, turbine_exit_quality decreases monotonically (0.8789 -> 0.7527).
As superheat_temp_C rises across the sweep, thermal_efficiency increases monotonically (0.3283 -> 0.3718).
As superheat_temp_C rises across the sweep, w_net_kJ_per_kg increases monotonically (896.9 -> 1281).
As superheat_temp_C rises across the sweep, turbine_exit_quality increases monotonically (0.7734 -> 0.9122).
As condenser_pressure_kPa rises across the sweep, thermal_efficiency decreases monotonically (0.373 -> 0.2984).
As condenser_pressure_kPa rises across the sweep, w_net_kJ_per_kg decreases monotonically (1146 -> 856.4).
As condenser_pressure_kPa rises across the sweep, turbine_exit_quality increases monotonically (0.7951 -> 0.8736).
As turbine_efficiency rises across the sweep, thermal_efficiency increases monotonically (0.238 -> 0.3405).
As turbine_efficiency rises across the sweep, w_net_kJ_per_kg increases monotonically (710.2 -> 1016).
As turbine_efficiency rises across the sweep, turbine_exit_quality decreases monotonically (0.9586 -> 0.8296).
```

## Project structure

```
src/thermo_cycle/
  properties.py       IAPWS-IF97 wrapper: saturation, superheated, compressed
                      liquid, two-phase states from (P,s)/(P,x)/(P,h), range checks
  cycles/
    common.py         CycleResult, input validation, metric computation
    simple.py         simple Rankine cycle (ideal + actual efficiencies)
    reheat.py         one-stage reheat cycle
    regen.py          regenerative cycle, one open feedwater heater
  sweep.py            parametric sweeps + data-derived trend statements
  plotting.py         T-s diagrams (saturation dome + cycle path), sweep plots
  report.py           Markdown / HTML / CSV / JSON report writers
  scenarios.py        JSON scenario loading and dispatch
  validation.py       textbook-example and property-anchor comparisons
  cli.py              subcommands: simple, reheat, regen, sweep, props, report
tests/                pytest suite (properties, cycles, sweeps, reports, CLI)
examples/scenarios/   JSON scenarios (textbook, actual, reheat, regen, high-pressure)
examples/output/      generated reports, sweep CSVs, T-s PNGs from real runs
docs/RESEARCH.md      sourced background on the Rankine cycle and IAPWS-IF97
```

## How to run

```bash
pip install -r requirements.txt          # iapws, numpy, matplotlib
PYTHONPATH=src python -m thermo_cycle simple --boiler-mpa 4 --superheat-c 400 --condenser-kpa 15
PYTHONPATH=src python -m thermo_cycle reheat --boiler-mpa 15 --superheat-c 600 --reheat-mpa 4 --condenser-kpa 10
PYTHONPATH=src python -m thermo_cycle regen --fwh-mpa 0.5
PYTHONPATH=src python -m thermo_cycle sweep --param boiler_pressure_MPa --values 2,4,6,8,10
PYTHONPATH=src python -m thermo_cycle props --p-mpa 3 --sat
PYTHONPATH=src python -m thermo_cycle simple --scenario examples/scenarios/textbook-ideal.json
PYTHONPATH=src python -m thermo_cycle report --outdir examples/output
python -m pytest -q                      # 132 tests
```

Example output (real run, `simple` defaults):

```
w_net_kJ_per_kg | 1016.33
thermal_efficiency | 0.340547
turbine_exit_quality | 0.829581
steam_rate_kg_per_kWh | 3.54216
```

## Design decisions

- **Properties only from IF97.** No steam-table values are hard-coded in the
  model; the textbook numbers live in `validation.py` purely as checks.
- **Two-phase states via quality.** `(P, s)` and `(P, h)` lookups inside the
  dome are resolved by linear quality interpolation between saturated liquid
  and vapor, which is exact for equilibrium mixtures.
- **Pump work from IF97, not the incompressible shortcut.** The pump exit
  enthalpy comes from `IAPWS97(P, s)`; a test confirms it matches the
  `v1 * (P2 - P1)` estimate to within 1%.
- **One efficiency per component type.** Both turbine stages in the reheat
  and regenerative cycles share `turbine_efficiency`; both pumps share
  `pump_efficiency`. Stage-specific efficiencies are a possible extension.
- **Trends are derived, not asserted.** Sweep summaries compute monotonicity
  from the computed rows, so the text can never claim a trend the numbers do
  not show.

## Limitations

- Steady-state, per-kg analysis only: no pressure drops, no heat losses, no
  transient or part-load behavior.
- One reheat stage and one open feedwater heater; no closed (surface)
  heaters, no supercritical cycles above the IF97 region handling used here
  beyond what `iapws` evaluates, and no other working fluids.
- The Carnot bound uses the condenser saturation temperature and the maximum
  steam temperature; it is an upper bound, not an achievable target.
- Moisture limits (e.g. a minimum exhaust quality for blade erosion) are
  reported as quality values but not enforced as constraints.

## References

- Rankine cycle formulas and the 4 MPa / 400 °C / 15 kPa worked example:
  https://coplain.com/learn/thermodynamics/rankine-cycle (formulas there are
  attributed to Cengel & Boles and Moran et al.)
- IAPWS-IF97 regions 1-5 and steam-table background:
  https://www.industrialunitconverter.com/blog/steam-tables-iapws-if97-deep-dive/
- IF97 properties, Rankine and reheat cycle background:
  https://www.fibub.com/science/steam-tables/
- Cengel & Boles, *Thermodynamics: An Engineering Approach* (textbook;
  Rankine-cycle analysis and isentropic efficiencies).
- Moran et al., *Fundamentals of Engineering Thermodynamics* (textbook;
  vapor power cycles, reheat and regenerative configurations).

## License

MIT — see `LICENSE`.
