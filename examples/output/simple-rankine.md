# simple-rankine

## Inputs

```json
{
  "boiler_pressure_MPa": 4.0,
  "superheat_temp_C": 400.0,
  "condenser_pressure_kPa": 15.0,
  "turbine_efficiency": 1.0,
  "pump_efficiency": 1.0,
  "power_target_MW": 100.0
}
```

## States

| State | P (MPa) | T (C) | h (kJ/kg) | s (kJ/kg K) | x | Phase |
|---|---|---|---|---|---|---|
| 1-condenser-exit | 0.015 | 53.97 | 225.94 | 0.7548 | 0.0000 | saturated liquid |
| 2-pump-exit | 4 | 54.12 | 229.97 | 0.7548 | - | compressed liquid |
| 3-boiler-exit | 4 | 400.00 | 3214.37 | 6.7712 | - | superheated vapor |
| 4-turbine-exit | 0.015 | 53.97 | 2194.01 | 6.7712 | 0.8296 | liquid-vapor mixture |

## Metrics

| Metric | Value |
|---|---|
| w_turbine_kJ_per_kg | 1020.37 |
| w_pump_kJ_per_kg | 4.03752 |
| w_net_kJ_per_kg | 1016.33 |
| q_in_kJ_per_kg | 2984.4 |
| q_out_kJ_per_kg | 1968.07 |
| thermal_efficiency | 0.340547 |
| back_work_ratio | 0.00395693 |
| steam_rate_kg_per_kWh | 3.54216 |
| carnot_efficiency | 0.514046 |
| energy_balance_residual_kJ_per_kg | 0 |
| power_target_MW | 100 |
| mass_flow_kg_per_s | 98.3932 |
| turbine_exit_quality | 0.829581 |
