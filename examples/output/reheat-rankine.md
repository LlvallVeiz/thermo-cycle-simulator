# reheat-rankine

## Inputs

```json
{
  "boiler_pressure_MPa": 15.0,
  "superheat_temp_C": 600.0,
  "reheat_pressure_MPa": 4.0,
  "reheat_temp_C": 600.0,
  "condenser_pressure_kPa": 10.0,
  "turbine_efficiency": 1.0,
  "pump_efficiency": 1.0,
  "power_target_MW": 100.0
}
```

## States

| State | P (MPa) | T (C) | h (kJ/kg) | s (kJ/kg K) | x | Phase |
|---|---|---|---|---|---|---|
| 1-condenser-exit | 0.01 | 45.81 | 191.81 | 0.6492 | 0.0000 | saturated liquid |
| 2-pump-exit | 15 | 46.31 | 206.91 | 0.6492 | - | compressed liquid |
| 3-boiler-exit | 15 | 600.00 | 3583.31 | 6.6797 | - | superheated vapor |
| 4-hp-turbine-exit | 4 | 374.72 | 3153.98 | 6.6797 | - | superheated vapor |
| 5-reheater-exit | 4 | 600.00 | 3674.85 | 7.3704 | - | superheated vapor |
| 6-lp-turbine-exit | 0.01 | 45.81 | 2335.59 | 7.3704 | 0.8962 | liquid-vapor mixture |

## Metrics

| Metric | Value |
|---|---|
| w_turbine_kJ_per_kg | 1768.59 |
| w_pump_kJ_per_kg | 15.0962 |
| w_net_kJ_per_kg | 1753.49 |
| q_in_kJ_per_kg | 3897.27 |
| q_out_kJ_per_kg | 2143.78 |
| thermal_efficiency | 0.449928 |
| back_work_ratio | 0.00853573 |
| steam_rate_kg_per_kWh | 2.05305 |
| carnot_efficiency | 0.634705 |
| energy_balance_residual_kJ_per_kg | 0 |
| power_target_MW | 100 |
| mass_flow_kg_per_s | 57.0291 |
| turbine_exit_quality | 0.896202 |
| hp_exit_quality | nan |
