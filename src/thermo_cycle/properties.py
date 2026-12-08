"""Water/steam thermodynamic properties from IAPWS-IF97 (via the `iapws` package).

All properties come from IAPWS97 evaluations; nothing is hard-coded from steam
tables except the validation anchors in `validation.py`, which are used only to
*check* the computed values. Units: pressure MPa, temperature K (helpers accept
degC where named), enthalpy kJ/kg, entropy kJ/(kg*K), specific volume m3/kg.
"""
from dataclasses import dataclass

from iapws import IAPWS97

P_MIN_MPA = 0.000611657  # triple-point pressure of water, approx.
P_MAX_MPA = 100.0        # IF97 validity limit
T_MIN_K = 273.15
T_MAX_K = 1073.15        # IF97 region limit used by this project


class ThermoError(ValueError):
    """Raised for out-of-range or physically inconsistent property requests."""


@dataclass(frozen=True)
class State:
    """A thermodynamic state point of water/steam."""
    label: str
    P_MPa: float
    T_K: float
    h: float          # kJ/kg
    s: float          # kJ/(kg K)
    v: float          # m3/kg
    x: float | None   # quality 0..1 in the dome, else None
    phase: str

    @property
    def T_C(self) -> float:
        return self.T_K - 273.15

    def to_dict(self) -> dict:
        return {"label": self.label, "P_MPa": self.P_MPa, "T_K": self.T_K, "T_C": self.T_C,
                "h_kJ_per_kg": self.h, "s_kJ_per_kgK": self.s, "v_m3_per_kg": self.v,
                "x_quality": self.x, "phase": self.phase}


def _check_P(P_MPa: float) -> None:
    if not (P_MIN_MPA <= P_MPa <= P_MAX_MPA):
        raise ThermoError(f"pressure {P_MPa} MPa outside IF97 range [{P_MIN_MPA}, {P_MAX_MPA}] MPa")


def _check_T(T_K: float) -> None:
    if not (T_MIN_K <= T_K <= T_MAX_K):
        raise ThermoError(f"temperature {T_K} K outside supported range [{T_MIN_K}, {T_MAX_K}] K")


def _phase(P_MPa: float, T_K: float, x: float | None) -> str:
    if x is not None:
        if x <= 0.0:
            return "saturated liquid"
        if x >= 1.0:
            return "saturated vapor"
        return "liquid-vapor mixture"
    tsat = saturation_temp_K(P_MPa)
    return "superheated vapor" if T_K > tsat + 1e-6 else "compressed liquid"


def _from_iapws(label: str, P_MPa: float, st, x: float | None) -> State:
    return State(label=label, P_MPa=P_MPa, T_K=float(st.T), h=float(st.h), s=float(st.s),
                 v=float(st.v), x=x, phase=_phase(P_MPa, float(st.T), x))


def saturation_temp_K(P_MPa: float) -> float:
    """Saturation temperature at a pressure."""
    _check_P(P_MPa)
    return float(IAPWS97(P=P_MPa, x=0).T)


def saturation_pressure_MPa(T_K: float) -> float:
    """Saturation pressure at a temperature."""
    _check_T(T_K)
    return float(IAPWS97(T=T_K, x=0).P)


def sat_liquid(P_MPa: float, label: str = "sat-liquid") -> State:
    """Saturated liquid state (x=0)."""
    _check_P(P_MPa)
    return _from_iapws(label, P_MPa, IAPWS97(P=P_MPa, x=0), 0.0)


def sat_vapor(P_MPa: float, label: str = "sat-vapor") -> State:
    """Saturated vapor state (x=1)."""
    _check_P(P_MPa)
    return _from_iapws(label, P_MPa, IAPWS97(P=P_MPa, x=1), 1.0)


def state_PT(P_MPa: float, T_K: float, label: str = "PT") -> State:
    """Single-phase state from pressure and temperature (must not be in the dome)."""
    _check_P(P_MPa); _check_T(T_K)
    tsat = saturation_temp_K(P_MPa)
    if abs(T_K - tsat) < 1e-6:
        raise ThermoError("P,T on the saturation curve: use state_Px to fix the quality")
    return _from_iapws(label, P_MPa, IAPWS97(P=P_MPa, T=T_K), None)


def state_Px(P_MPa: float, x: float, label: str = "Px") -> State:
    """Two-phase (or saturated) state from pressure and quality."""
    _check_P(P_MPa)
    if not (0.0 <= x <= 1.0):
        raise ThermoError(f"quality x={x} outside [0, 1]")
    return _from_iapws(label, P_MPa, IAPWS97(P=P_MPa, x=x), float(x))


def quality_from_s(P_MPa: float, s: float) -> float | None:
    """Quality implied by (P, s); None when the state is single-phase."""
    sf, sg = sat_liquid(P_MPa).s, sat_vapor(P_MPa).s
    if sf <= s <= sg:
        return (s - sf) / (sg - sf)
    return None


def quality_from_h(P_MPa: float, h: float) -> float | None:
    """Quality implied by (P, h); None when the state is single-phase."""
    hf, hg = sat_liquid(P_MPa).h, sat_vapor(P_MPa).h
    if hf <= h <= hg:
        return (h - hf) / (hg - hf)
    return None


def _mixture(P_MPa: float, x: float, label: str) -> State:
    f, g = sat_liquid(P_MPa), sat_vapor(P_MPa)
    return State(label=label, P_MPa=P_MPa, T_K=f.T_K,
                 h=f.h + x * (g.h - f.h), s=f.s + x * (g.s - f.s),
                 v=f.v + x * (g.v - f.v), x=float(x), phase=_phase(P_MPa, f.T_K, x))


def state_Ps(P_MPa: float, s: float, label: str = "Ps") -> State:
    """State from pressure and entropy (mixture handled via quality)."""
    _check_P(P_MPa)
    x = quality_from_s(P_MPa, s)
    if x is not None:
        return _mixture(P_MPa, x, label)
    return _from_iapws(label, P_MPa, IAPWS97(P=P_MPa, s=s), None)


def state_Ph(P_MPa: float, h: float, label: str = "Ph") -> State:
    """State from pressure and enthalpy (mixture handled via quality)."""
    _check_P(P_MPa)
    x = quality_from_h(P_MPa, h)
    if x is not None:
        return _mixture(P_MPa, x, label)
    return _from_iapws(label, P_MPa, IAPWS97(P=P_MPa, h=h), None)


def dome_points(n: int = 60) -> tuple[list[float], list[float], list[float]]:
    """(s_f, s_g, T_sat) arrays along the saturation dome, for T-s plotting."""
    import math
    lo, hi = math.log10(0.001), math.log10(22.0)
    sf, sg, ts = [], [], []
    for i in range(n):
        P = 10 ** (lo + (hi - lo) * i / (n - 1))
        f, g = sat_liquid(P), sat_vapor(P)
        sf.append(f.s); sg.append(g.s); ts.append(f.T_K)
    return sf, sg, ts
