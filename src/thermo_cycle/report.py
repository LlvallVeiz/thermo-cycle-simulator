"""Report writers: Markdown, HTML, CSV, and JSON from real cycle results."""
import csv
import html
import json
import pathlib

from .cycles.common import CycleResult


def states_table_md(result: CycleResult) -> str:
    lines = ["| State | P (MPa) | T (C) | h (kJ/kg) | s (kJ/kg K) | x | Phase |",
             "|---|---|---|---|---|---|---|"]
    for st in result.states.values():
        x = f"{st.x:.4f}" if st.x is not None else "-"
        lines.append(f"| {st.label} | {st.P_MPa:.4g} | {st.T_C:.2f} | {st.h:.2f} | {st.s:.4f} | {x} | {st.phase} |")
    return "\n".join(lines)


def metrics_table_md(result: CycleResult) -> str:
    lines = ["| Metric | Value |", "|---|---|"]
    for k, v in result.metrics.items():
        lines.append(f"| {k} | {v:.6g} |")
    return "\n".join(lines)


def result_markdown(result: CycleResult) -> str:
    parts = [f"# {result.name}", "", "## Inputs", "",
             "```json", json.dumps(result.inputs, indent=2), "```", "",
             "## States", "", states_table_md(result), "",
             "## Metrics", "", metrics_table_md(result), ""]
    if result.notes:
        parts += ["## Notes", ""] + [f"- {n}" for n in result.notes] + [""]
    return "\n".join(parts)


def result_html(result: CycleResult) -> str:
    rows = "".join(
        f"<tr><td>{html.escape(st.label)}</td><td>{st.P_MPa:.4g}</td><td>{st.T_C:.2f}</td>"
        f"<td>{st.h:.2f}</td><td>{st.s:.4f}</td>"
        f"<td>{st.x:.4f}</td><td>{html.escape(st.phase)}</td></tr>" if st.x is not None else
        f"<tr><td>{html.escape(st.label)}</td><td>{st.P_MPa:.4g}</td><td>{st.T_C:.2f}</td>"
        f"<td>{st.h:.2f}</td><td>{st.s:.4f}</td><td>-</td><td>{html.escape(st.phase)}</td></tr>"
        for st in result.states.values())
    mets = "".join(f"<tr><td>{html.escape(k)}</td><td>{v:.6g}</td></tr>" for k, v in result.metrics.items())
    return ("<!DOCTYPE html><html><head><meta charset='utf-8'>"
            f"<title>{html.escape(result.name)}</title></head><body>"
            f"<h1>{html.escape(result.name)}</h1>"
            "<h2>States</h2><table border='1'><tr><th>State</th><th>P (MPa)</th><th>T (C)</th>"
            "<th>h (kJ/kg)</th><th>s (kJ/kg K)</th><th>x</th><th>Phase</th></tr>"
            f"{rows}</table><h2>Metrics</h2><table border='1'>{mets}</table></body></html>")


def write_states_csv(result: CycleResult, path: str) -> str:
    with open(path, "w", newline="") as fh:
        wtr = csv.writer(fh)
        wtr.writerow(["state", "P_MPa", "T_C", "h_kJ_per_kg", "s_kJ_per_kgK", "v_m3_per_kg", "x_quality", "phase"])
        for st in result.states.values():
            wtr.writerow([st.label, st.P_MPa, st.T_C, st.h, st.s, st.v,
                          "" if st.x is None else st.x, st.phase])
    return path


def write_sweep_csv(rows: list[dict], path: str) -> str:
    with open(path, "w", newline="") as fh:
        wtr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        wtr.writeheader(); wtr.writerows(rows)
    return path


def write_report_bundle(result: CycleResult, outdir: str) -> dict[str, str]:
    """Write Markdown + HTML + CSV + JSON for one result; return the file paths."""
    out = pathlib.Path(outdir); out.mkdir(parents=True, exist_ok=True)
    stem = result.name
    paths = {"markdown": str(out / f"{stem}.md"), "html": str(out / f"{stem}.html"),
             "csv": str(out / f"{stem}-states.csv"), "json": str(out / f"{stem}.json")}
    pathlib.Path(paths["markdown"]).write_text(result_markdown(result))
    pathlib.Path(paths["html"]).write_text(result_html(result))
    write_states_csv(result, paths["csv"])
    pathlib.Path(paths["json"]).write_text(json.dumps(result.to_dict(), indent=2))
    return paths
