"""Shared cycle result types, input validation, and metric computation."""
from dataclasses import dataclass, field

from ..properties import State, ThermoError, saturation_temp_K


@dataclass
class CycleResult:
    """Result of one cycle evaluation: states, metrics, inputs, notes."""
    name: str
    states: dict[str, State]
    metrics: dict[str, float]
    inputs: dict
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {"cycle": self.name, "inputs": self.inputs,
                "states": {k: v.to_dict() for k, v in self.states.items()},
                "metrics": self.metrics, "notes": self.notes}


def check_efficiency(name: str, eta: float) -> None:
    if not (0.0 < eta <= 1.0):
        raise ThermoError(f"{name} efficiency {eta} outside (0, 1]")


def check_pressures(boiler_MPa: float, condenser_kPa: float) -> float:
    """Validate boiler/condenser pressures; return condenser pressure in MPa."""
    p_cond = condenser_kPa / 1000.0
    if condenser_kPa <= 0:
        raise ThermoError("condenser pressure must be positive")
    if boiler_MPa <= p_cond:
        raise ThermoError("boiler pressure must exceed condenser pressure")
    return p_cond


def superheated_or_sat(P_MPa: float, T_C: float, label: str) -> State:
    """Boiler-exit state: saturated vapor at Tsat, superheated above it."""
    from ..properties import sat_vapor, state_PT
    tsat_C = saturation_temp_K(P_MPa) - 273.15
    if T_C < tsat_C - 1e-6:
        raise ThermoError(f"steam temperature {T_C} C below saturation {tsat_C:.2f} C at {P_MPa} MPa")
    if abs(T_C - tsat_C) <= 1e-6:
        return sat_vapor(P_MPa, label)
    return state_PT(P_MPa, T_C + 273.15, label)


def finish_metrics(w_t: float, w_p: float, q_in: float, q_out: float,
                   T_max_K: float, T_cond_K: float, power_target_MW: float | None) -> dict[str, float]:
    """Derived performance metrics from the four specific energy flows (kJ/kg)."""
    w_net = w_t - w_p
    if q_in <= 0 or w_t <= 0:
        raise ThermoError("non-positive heat input or turbine work: check cycle inputs")
    m = {
        "w_turbine_kJ_per_kg": w_t,
        "w_pump_kJ_per_kg": w_p,
        "w_net_kJ_per_kg": w_net,
        "q_in_kJ_per_kg": q_in,
        "q_out_kJ_per_kg": q_out,
        "thermal_efficiency": w_net / q_in,
        "back_work_ratio": w_p / w_t,
        "steam_rate_kg_per_kWh": 3600.0 / w_net,
        "carnot_efficiency": 1.0 - T_cond_K / T_max_K,
        "energy_balance_residual_kJ_per_kg": q_in - (w_net + q_out),
    }
    if power_target_MW is not None:
        if power_target_MW <= 0:
            raise ThermoError("power target must be positive")
        m["power_target_MW"] = power_target_MW
        m["mass_flow_kg_per_s"] = power_target_MW * 1000.0 / w_net
    return m
