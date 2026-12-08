"""Regenerative Rankine cycle with one open (mixing) feedwater heater.

Basis: 1 kg of steam leaving the boiler. A fraction y is bled from the turbine
at the FWH pressure; (1 - y) continues to the condenser.

State numbering:
  1 condenser exit (sat. liquid, flow 1-y)   2 pump-1 exit at FWH pressure (1-y)
  3 FWH exit (sat. liquid at FWH P, flow 1)  4 pump-2 exit at boiler pressure (1)
  5 boiler exit (superheated, flow 1)        6 bleed state at FWH pressure (y)
  7 turbine exhaust at condenser P (1-y)

Open-FWH energy balance:  y*h6 + (1-y)*h2 = h3   ->   y = (h3 - h2)/(h6 - h2)
"""
from ..properties import ThermoError, sat_liquid, state_Ps, state_Ph
from .common import CycleResult, check_efficiency, check_pressures, superheated_or_sat, finish_metrics


def regen_rankine(boiler_pressure_MPa: float = 4.0, superheat_temp_C: float = 400.0,
                  condenser_pressure_kPa: float = 15.0, fwh_pressure_MPa: float = 0.5,
                  turbine_efficiency: float = 1.0, pump_efficiency: float = 1.0,
                  power_target_MW: float | None = None) -> CycleResult:
    """Evaluate the regenerative cycle with one open feedwater heater."""
    check_efficiency("turbine", turbine_efficiency)
    check_efficiency("pump", pump_efficiency)
    p_cond = check_pressures(boiler_pressure_MPa, condenser_pressure_kPa)
    if not (p_cond < fwh_pressure_MPa < boiler_pressure_MPa):
        raise ThermoError("FWH pressure must lie between condenser and boiler pressures")

    s1 = sat_liquid(p_cond, "1-condenser-exit")
    h2s = state_Ps(fwh_pressure_MPa, s1.s).h
    s2 = state_Ph(fwh_pressure_MPa, s1.h + (h2s - s1.h) / pump_efficiency, "2-pump1-exit")
    s3 = sat_liquid(fwh_pressure_MPa, "3-fwh-exit")
    h4s = state_Ps(boiler_pressure_MPa, s3.s).h
    s4 = state_Ph(boiler_pressure_MPa, s3.h + (h4s - s3.h) / pump_efficiency, "4-pump2-exit")
    s5 = superheated_or_sat(boiler_pressure_MPa, superheat_temp_C, "5-boiler-exit")

    h6s = state_Ps(fwh_pressure_MPa, s5.s).h
    s6 = state_Ph(fwh_pressure_MPa, s5.h - turbine_efficiency * (s5.h - h6s), "6-bleed")
    h7s = state_Ps(p_cond, s6.s).h
    s7 = state_Ph(p_cond, s6.h - turbine_efficiency * (s6.h - h7s), "7-turbine-exhaust")

    y = (s3.h - s2.h) / (s6.h - s2.h)
    if not (0.0 < y < 1.0):
        raise ThermoError(f"FWH bleed fraction y={y:.4f} outside (0, 1): check FWH pressure")

    w_t = (s5.h - s6.h) + (1.0 - y) * (s6.h - s7.h)
    w_p = (1.0 - y) * (s2.h - s1.h) + (s4.h - s3.h)
    q_in = s5.h - s4.h
    q_out = (1.0 - y) * (s7.h - s1.h)
    metrics = finish_metrics(w_t, w_p, q_in, q_out, s5.T_K, s1.T_K, power_target_MW)
    metrics["bleed_fraction_y"] = y
    metrics["fwh_balance_residual_kJ_per_kg"] = y * s6.h + (1.0 - y) * s2.h - s3.h
    metrics["turbine_exit_quality"] = s7.x if s7.x is not None else float("nan")
    metrics["bleed_quality"] = s6.x if s6.x is not None else float("nan")
    notes = []
    if s7.x is None:
        notes.append("turbine exhaust is superheated vapor (no quality defined)")
    return CycleResult(
        name="regen-rankine-1-open-fwh",
        states={"1": s1, "2": s2, "3": s3, "4": s4, "5": s5, "6": s6, "7": s7},
        metrics=metrics,
        inputs={"boiler_pressure_MPa": boiler_pressure_MPa, "superheat_temp_C": superheat_temp_C,
                "condenser_pressure_kPa": condenser_pressure_kPa, "fwh_pressure_MPa": fwh_pressure_MPa,
                "turbine_efficiency": turbine_efficiency, "pump_efficiency": pump_efficiency,
                "power_target_MW": power_target_MW},
        notes=notes)
