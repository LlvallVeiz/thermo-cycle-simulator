# regen-rankine-1-open-fwh

## Inputs

```json
{
  "boiler_pressure_MPa": 4.0,
  "superheat_temp_C": 400.0,
  "condenser_pressure_kPa": 15.0,
  "fwh_pressure_MPa": 0.5,
  "turbine_efficiency": 1.0,
  "pump_efficiency": 1.0,
  "power_target_MW": 100.0
}
```

## States

| State | P (MPa) | T (C) | h (kJ/kg) | s (kJ/kg K) | x | Phase |
|---|---|---|---|---|---|---|
| 1-condenser-exit | 0.015 | 53.97 | 225.94 | 0.7548 | 0.0000 | saturated liquid |
| 2-pump1-exit | 0.5 | 53.99 | 226.43 | 0.7548 | - | compressed liquid |
| 3-fwh-exit | 0.5 | 151.84 | 640.19 | 1.8606 | 0.0000 | saturated liquid |
| 4-pump2-exit | 4 | 152.23 | 644.01 | 1.8606 | - | compressed liquid |
| 5-boiler-exit | 4 | 400.00 | 3214.37 | 6.7712 | - | superheated vapor |
| 6-bleed | 0.5 | 151.84 | 2727.12 | 6.7712 | 0.9900 | liquid-vapor mixture |
| 7-turbine-exhaust | 0.015 | 53.97 | 2194.01 | 6.7712 | 0.8296 | liquid-vapor mixture |

## Metrics

| Metric | Value |
|---|---|
| w_turbine_kJ_per_kg | 932.16 |
| w_pump_kJ_per_kg | 4.23093 |
| w_net_kJ_per_kg | 927.929 |
| q_in_kJ_per_kg | 2570.37 |
| q_out_kJ_per_kg | 1642.44 |
| thermal_efficiency | 0.36101 |
| back_work_ratio | 0.00453885 |
| steam_rate_kg_per_kWh | 3.87961 |
| carnot_efficiency | 0.514046 |
| energy_balance_residual_kJ_per_kg | -4.54747e-13 |
| power_target_MW | 100 |
| mass_flow_kg_per_s | 107.767 |
| bleed_fraction_y | 0.165458 |
| fwh_balance_residual_kJ_per_kg | -1.13687e-13 |
| turbine_exit_quality | 0.829581 |
| bleed_quality | 0.990043 |
