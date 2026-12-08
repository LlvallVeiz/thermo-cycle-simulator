"""Rankine cycle with one stage of reheat.

State numbering (per kg of steam):
  1 condenser exit (sat. liquid)   2 pump exit (boiler P)
  3 boiler exit (superheated)      4 HP-turbine exit at reheat pressure
  5 reheater exit (superheated)    6 LP-turbine exit at condenser pressure
"""
from ..properties import ThermoError, sat_liquid, state_Ps, state_Ph
from .common import CycleResult, check_efficiency, check_pressures, superheated_or_sat, finish_metrics


def reheat_rankine(boiler_pressure_MPa: float = 15.0, superheat_temp_C: float = 600.0,
                   reheat_pressure_MPa: float = 4.0, reheat_temp_C: float | None = None,
                   condenser_pressure_kPa: float = 10.0, turbine_efficiency: float = 1.0,
                   pump_efficiency: float = 1.0, power_target_MW: float | None = None) -> CycleResult:
    """Evaluate the reheat Rankine cycle (reheat temperature defaults to superheat temp)."""
    check_efficiency("turbine", turbine_efficiency)
    check_efficiency("pump", pump_efficiency)
    p_cond = check_pressures(boiler_pressure_MPa, condenser_pressure_kPa)
    if not (p_cond < reheat_pressure_MPa < boiler_pressure_MPa):
        raise ThermoError("reheat pressure must lie between condenser and boiler pressures")
    if reheat_temp_C is None:
        reheat_temp_C = superheat_temp_C

    s1 = sat_liquid(p_cond, "1-condenser-exit")
    h2s = state_Ps(boiler_pressure_MPa, s1.s).h
    s2 = state_Ph(boiler_pressure_MPa, s1.h + (h2s - s1.h) / pump_efficiency, "2-pump-exit")
    s3 = superheated_or_sat(boiler_pressure_MPa, superheat_temp_C, "3-boiler-exit")

    h4s = state_Ps(reheat_pressure_MPa, s3.s).h
    s4 = state_Ph(reheat_pressure_MPa, s3.h - turbine_efficiency * (s3.h - h4s), "4-hp-turbine-exit")
    s5 = superheated_or_sat(reheat_pressure_MPa, reheat_temp_C, "5-reheater-exit")

    h6s = state_Ps(p_cond, s5.s).h
    s6 = state_Ph(p_cond, s5.h - turbine_efficiency * (s5.h - h6s), "6-lp-turbine-exit")

    w_t = (s3.h - s4.h) + (s5.h - s6.h)
    w_p = s2.h - s1.h
    q_in = (s3.h - s2.h) + (s5.h - s4.h)
    q_out = s6.h - s1.h
    metrics = finish_metrics(w_t, w_p, q_in, q_out, max(s3.T_K, s5.T_K), s1.T_K, power_target_MW)
    metrics["turbine_exit_quality"] = s6.x if s6.x is not None else float("nan")
    metrics["hp_exit_quality"] = s4.x if s4.x is not None else float("nan")
    notes = []
    if s6.x is None:
        notes.append("LP turbine exit is superheated vapor (no quality defined)")
    return CycleResult(
        name="reheat-rankine",
        states={"1": s1, "2": s2, "3": s3, "4": s4, "5": s5, "6": s6},
        metrics=metrics,
        inputs={"boiler_pressure_MPa": boiler_pressure_MPa, "superheat_temp_C": superheat_temp_C,
                "reheat_pressure_MPa": reheat_pressure_MPa, "reheat_temp_C": reheat_temp_C,
                "condenser_pressure_kPa": condenser_pressure_kPa,
                "turbine_efficiency": turbine_efficiency, "pump_efficiency": pump_efficiency,
                "power_target_MW": power_target_MW},
        notes=notes)
