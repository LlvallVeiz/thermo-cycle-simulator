"""Command-line interface: simple, reheat, regen, sweep, props, report."""
import argparse
import json
import pathlib

from .cycles.simple import simple_rankine
from .cycles.reheat import reheat_rankine
from .cycles.regen import regen_rankine
from .properties import ThermoError, sat_liquid, sat_vapor, state_PT, state_Ps, state_Px
from .report import result_markdown, write_report_bundle, write_sweep_csv
from .scenarios import load_scenario, run_scenario
from .sweep import sweep_simple, sweep_summary
from .validation import compare_anchors, compare_textbook


def _add_common(p: argparse.ArgumentParser) -> None:
    p.add_argument("--boiler-mpa", type=float, default=4.0)
    p.add_argument("--superheat-c", type=float, default=400.0)
    p.add_argument("--condenser-kpa", type=float, default=15.0)
    p.add_argument("--eta-turbine", type=float, default=1.0)
    p.add_argument("--eta-pump", type=float, default=1.0)
    p.add_argument("--power-mw", type=float, default=None)
    p.add_argument("--scenario", default=None, help="JSON scenario file (overrides flags)")
    p.add_argument("--outdir", default=None, help="also write a report bundle here")
    p.add_argument("--json", action="store_true", help="print JSON instead of Markdown")


def _emit(result, args) -> int:
    if getattr(args, "outdir", None):
        paths = write_report_bundle(result, args.outdir)
        print("report files:", ", ".join(paths.values()))
    print(json.dumps(result.to_dict(), indent=2) if getattr(args, "json", False)
          else result_markdown(result))
    return 0


def _run_cycle(args, kind: str):
    if args.scenario:
        return run_scenario(load_scenario(args.scenario))
    common = dict(boiler_pressure_MPa=args.boiler_mpa, superheat_temp_C=args.superheat_c,
                  condenser_pressure_kPa=args.condenser_kpa, turbine_efficiency=args.eta_turbine,
                  pump_efficiency=args.eta_pump, power_target_MW=args.power_mw)
    if kind == "simple":
        return simple_rankine(**common)
    if kind == "reheat":
        return reheat_rankine(reheat_pressure_MPa=args.reheat_mpa,
                              reheat_temp_C=args.reheat_c, **common)
    return regen_rankine(fwh_pressure_MPa=args.fwh_mpa, **common)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="thermo-cycle", description="Rankine cycle simulator (IAPWS-IF97)")
    sub = p.add_subparsers(dest="command", required=True)

    for name in ("simple", "reheat", "regen"):
        sp = sub.add_parser(name, help=f"run the {name} Rankine cycle")
        _add_common(sp)
        if name == "reheat":
            sp.add_argument("--reheat-mpa", type=float, default=4.0)
            sp.add_argument("--reheat-c", type=float, default=None)
        if name == "regen":
            sp.add_argument("--fwh-mpa", type=float, default=0.5)

    sp = sub.add_parser("sweep", help="parametric sweep of the simple cycle")
    sp.add_argument("--param", default="boiler_pressure_MPa")
    sp.add_argument("--values", default="2,4,6,8,10", help="comma-separated values")
    sp.add_argument("--outdir", default=None)

    sp = sub.add_parser("props", help="look up water/steam properties")
    sp.add_argument("--p-mpa", type=float, required=True)
    g = sp.add_mutually_exclusive_group(required=True)
    g.add_argument("--t-c", type=float)
    g.add_argument("--x", type=float)
    g.add_argument("--s", type=float)
    g.add_argument("--sat", action="store_true")

    sp = sub.add_parser("report", help="textbook validation + example cycles + sweeps + T-s plots")
    sp.add_argument("--outdir", default="examples/output")
    return p


def _cmd_sweep(args) -> int:
    values = [float(v) for v in args.values.split(",") if v.strip()]
    rows = sweep_simple(args.param, values)
    for row in rows:
        print(", ".join(f"{k}={v:.6g}" for k, v in row.items()))
    for line in sweep_summary(rows, args.param):
        print("-", line)
    if args.outdir:
        out = pathlib.Path(args.outdir); out.mkdir(parents=True, exist_ok=True)
        print("sweep csv:", write_sweep_csv(rows, str(out / f"sweep-{args.param}.csv")))
    return 0


def _cmd_props(args) -> int:
    if args.sat:
        states = [sat_liquid(args.p_mpa), sat_vapor(args.p_mpa)]
    elif args.t_c is not None:
        states = [state_PT(args.p_mpa, args.t_c + 273.15)]
    elif args.x is not None:
        states = [state_Px(args.p_mpa, args.x)]
    else:
        states = [state_Ps(args.p_mpa, args.s)]
    for st in states:
        print(json.dumps(st.to_dict(), indent=2))
    return 0


def _cmd_report(args) -> int:
    from .plotting import plot_sweep, plot_ts
    out = pathlib.Path(args.outdir); out.mkdir(parents=True, exist_ok=True)
    print("== Textbook validation (4 MPa, 400 C, 15 kPa, ideal) ==")
    for row in compare_textbook():
        print(f"{row['quantity']}: program={row['program']:.6g} reference={row['reference']:.6g} "
              f"diff={row['difference']:+.6g}")
    for row in compare_anchors():
        print(f"{row['quantity']}: program={row['program']:.6g} reference={row['reference']:.6g} "
              f"diff={row['difference']:+.6g}")

    simple = simple_rankine(4.0, 400.0, 15.0, power_target_MW=100.0)
    actual = simple_rankine(4.0, 400.0, 15.0, turbine_efficiency=0.85, pump_efficiency=0.85,
                            power_target_MW=100.0)
    actual.name = "simple-rankine-actual"
    reheat = reheat_rankine(15.0, 600.0, 4.0, condenser_pressure_kPa=10.0, power_target_MW=100.0)
    regen = regen_rankine(4.0, 400.0, 15.0, fwh_pressure_MPa=0.5, power_target_MW=100.0)
    for res, order in ((simple, ["1", "2", "3", "4"]), (actual, ["1", "2", "3", "4"]),
                       (reheat, ["1", "2", "3", "4", "5", "6"]), (regen, ["1", "2", "3", "4", "5", "6", "7"])):
        paths = write_report_bundle(res, str(out))
        ts = plot_ts([res.states[k] for k in order], str(out / f"{res.name}-ts.png"),
                     title=f"{res.name} T-s diagram")
        print(f"{res.name}: eta={res.metrics['thermal_efficiency']:.4%} "
              f"w_net={res.metrics['w_net_kJ_per_kg']:.2f} kJ/kg -> {paths['markdown']}, {ts}")

    sweeps = {
        "boiler_pressure_MPa": [2.0, 4.0, 6.0, 8.0, 10.0],
        "superheat_temp_C": [300.0, 400.0, 500.0, 600.0],
        "condenser_pressure_kPa": [5.0, 10.0, 15.0, 25.0, 50.0],
        "turbine_efficiency": [0.7, 0.8, 0.9, 1.0],
    }
    summary_lines = []
    for param, values in sweeps.items():
        rows = sweep_simple(param, values)
        write_sweep_csv(rows, str(out / f"sweep-{param}.csv"))
        plot_sweep(rows, param, str(out / f"sweep-{param}.png"))
        summary_lines += sweep_summary(rows, param)
    (out / "sweep-summary.txt").write_text("\n".join(summary_lines) + "\n")
    for line in summary_lines:
        print("-", line)
    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command in ("simple", "reheat", "regen"):
            return _emit(_run_cycle(args, args.command), args)
        if args.command == "sweep":
            return _cmd_sweep(args)
        if args.command == "props":
            return _cmd_props(args)
        if args.command == "report":
            return _cmd_report(args)
    except (ThermoError, ValueError) as exc:
        print(f"error: {exc}")
        return 2
    return 2
