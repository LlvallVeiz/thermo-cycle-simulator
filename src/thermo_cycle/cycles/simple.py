"""Simple Rankine cycle: boiler, turbine, condenser, pump.

State numbering (per kg of steam):
  1  condenser exit, saturated liquid at condenser pressure
  2  pump exit at boiler pressure (isentropic efficiency applied)
  3  boiler exit, superheated (or saturated) vapor
  4  turbine exit at condenser pressure (isentropic efficiency applied)
"""
from ..properties import sat_liquid, state_Ps, state_Ph
from .common import CycleResult, check_efficiency, check_pressures, superheated_or_sat, finish_metrics


def simple_rankine(boiler_pressure_MPa: float = 4.0, superheat_temp_C: float = 400.0,
                   condenser_pressure_kPa: float = 15.0, turbine_efficiency: float = 1.0,
                   pump_efficiency: float = 1.0, power_target_MW: float | None = None) -> CycleResult:
    """Evaluate the simple Rankine cycle. Efficiencies of 1.0 give the ideal cycle."""
    check_efficiency("turbine", turbine_efficiency)
    check_efficiency("pump", pump_efficiency)
    p_cond = check_pressures(boiler_pressure_MPa, condenser_pressure_kPa)

    s1 = sat_liquid(p_cond, "1-condenser-exit")
    h2s = state_Ps(boiler_pressure_MPa, s1.s).h
    h2 = s1.h + (h2s - s1.h) / pump_efficiency
    s2 = state_Ph(boiler_pressure_MPa, h2, "2-pump-exit")

    s3 = superheated_or_sat(boiler_pressure_MPa, superheat_temp_C, "3-boiler-exit")

    h4s = state_Ps(p_cond, s3.s).h
    h4 = s3.h - turbine_efficiency * (s3.h - h4s)
    s4 = state_Ph(p_cond, h4, "4-turbine-exit")

    w_t, w_p = s3.h - s4.h, s2.h - s1.h
    q_in, q_out = s3.h - s2.h, s4.h - s1.h
    metrics = finish_metrics(w_t, w_p, q_in, q_out, s3.T_K, s1.T_K, power_target_MW)
    metrics["turbine_exit_quality"] = s4.x if s4.x is not None else float("nan")
    notes = []
    if s4.x is None:
        notes.append("turbine exit is superheated vapor (no quality defined)")
    return CycleResult(
        name="simple-rankine",
        states={"1": s1, "2": s2, "3": s3, "4": s4},
        metrics=metrics,
        inputs={"boiler_pressure_MPa": boiler_pressure_MPa, "superheat_temp_C": superheat_temp_C,
                "condenser_pressure_kPa": condenser_pressure_kPa,
                "turbine_efficiency": turbine_efficiency, "pump_efficiency": pump_efficiency,
                "power_target_MW": power_target_MW},
        notes=notes)
