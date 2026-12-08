"""Parametric sweeps over the simple Rankine cycle, with data-derived trends."""
from .cycles.simple import simple_rankine

SWEEP_PARAMS = ("boiler_pressure_MPa", "superheat_temp_C", "condenser_pressure_kPa", "turbine_efficiency")


def sweep_simple(param: str, values: list[float], base: dict | None = None) -> list[dict]:
    """Run the simple cycle varying one parameter; return one row per value."""
    if param not in SWEEP_PARAMS:
        raise ValueError(f"unknown sweep parameter {param!r}; choose from {SWEEP_PARAMS}")
    base = dict(base or {})
    rows = []
    for v in values:
        kwargs = dict(base); kwargs[param] = v
        r = simple_rankine(**kwargs)
        row = {param: v}
        row.update({k: r.metrics[k] for k in
                    ("thermal_efficiency", "w_net_kJ_per_kg", "q_in_kJ_per_kg",
                     "turbine_exit_quality", "steam_rate_kg_per_kWh", "back_work_ratio")})
        rows.append(row)
    return rows


def trend(rows: list[dict], key: str) -> str:
    """Describe the direction of `key` across sweep rows, derived from the data."""
    vals = [r[key] for r in rows]
    diffs = [b - a for a, b in zip(vals, vals[1:])]
    if all(d > 0 for d in diffs):
        return "increases monotonically"
    if all(d < 0 for d in diffs):
        return "decreases monotonically"
    if all(d == 0 for d in diffs):
        return "stays constant"
    return "is non-monotonic"


def sweep_summary(rows: list[dict], param: str) -> list[str]:
    """One-line trend statements for the key outputs of a sweep."""
    return [f"As {param} rises across the sweep, {key} {trend(rows, key)} "
            f"({rows[0][key]:.4g} -> {rows[-1][key]:.4g})."
            for key in ("thermal_efficiency", "w_net_kJ_per_kg", "turbine_exit_quality")]
