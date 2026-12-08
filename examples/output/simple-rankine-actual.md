# simple-rankine-actual

## Inputs

```json
{
  "boiler_pressure_MPa": 4.0,
  "superheat_temp_C": 400.0,
  "condenser_pressure_kPa": 15.0,
  "turbine_efficiency": 0.85,
  "pump_efficiency": 0.85,
  "power_target_MW": 100.0
}
```

## States

| State | P (MPa) | T (C) | h (kJ/kg) | s (kJ/kg K) | x | Phase |
|---|---|---|---|---|---|---|
| 1-condenser-exit | 0.015 | 53.97 | 225.94 | 0.7548 | 0.0000 | saturated liquid |
| 2-pump-exit | 4 | 54.29 | 230.69 | 0.7570 | - | compressed liquid |
| 3-boiler-exit | 4 | 400.00 | 3214.37 | 6.7712 | - | superheated vapor |
| 4-turbine-exit | 0.015 | 53.97 | 2347.06 | 7.2391 | 0.8941 | liquid-vapor mixture |

## Metrics

| Metric | Value |
|---|---|
| w_turbine_kJ_per_kg | 867.312 |
| w_pump_kJ_per_kg | 4.75002 |
| w_net_kJ_per_kg | 862.562 |
| q_in_kJ_per_kg | 2983.69 |
| q_out_kJ_per_kg | 2121.13 |
| thermal_efficiency | 0.289093 |
| back_work_ratio | 0.00547672 |
| steam_rate_kg_per_kWh | 4.17361 |
| carnot_efficiency | 0.514046 |
| energy_balance_residual_kJ_per_kg | 4.54747e-13 |
| power_target_MW | 100 |
| mass_flow_kg_per_s | 115.934 |
| turbine_exit_quality | 0.894097 |
