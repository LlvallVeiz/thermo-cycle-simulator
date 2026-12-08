import json
import pathlib

import pytest

from thermo_cycle import simple_rankine
from thermo_cycle.cli import main
from thermo_cycle.plotting import plot_sweep, plot_ts
from thermo_cycle.report import result_html, result_markdown, write_report_bundle, write_sweep_csv
from thermo_cycle.scenarios import load_scenario, run_scenario
from thermo_cycle.sweep import sweep_simple, sweep_summary, trend

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_sweep_boiler_pressure_efficiency_rises():
    rows = sweep_simple("boiler_pressure_MPa", [2.0, 4.0, 6.0, 8.0, 10.0])
    assert trend(rows, "thermal_efficiency") == "increases monotonically"


def test_sweep_boiler_pressure_quality_falls():
    rows = sweep_simple("boiler_pressure_MPa", [2.0, 4.0, 6.0, 8.0, 10.0])
    assert trend(rows, "turbine_exit_quality") == "decreases monotonically"


def test_sweep_superheat_efficiency_and_quality_rise():
    rows = sweep_simple("superheat_temp_C", [300.0, 400.0, 500.0, 600.0])
    assert trend(rows, "thermal_efficiency") == "increases monotonically"
    assert trend(rows, "turbine_exit_quality") == "increases monotonically"


def test_sweep_condenser_pressure_efficiency_falls():
    rows = sweep_simple("condenser_pressure_kPa", [5.0, 10.0, 15.0, 25.0, 50.0])
    assert trend(rows, "thermal_efficiency") == "decreases monotonically"


def test_sweep_turbine_efficiency_efficiency_rises():
    rows = sweep_simple("turbine_efficiency", [0.7, 0.8, 0.9, 1.0])
    assert trend(rows, "thermal_efficiency") == "increases monotonically"


def test_sweep_unknown_param_rejected():
    with pytest.raises(ValueError):
        sweep_simple("nope", [1.0])


def test_sweep_summary_mentions_param():
    rows = sweep_simple("boiler_pressure_MPa", [2.0, 4.0])
    assert all("boiler_pressure_MPa" in line for line in sweep_summary(rows, "boiler_pressure_MPa"))


def test_trend_constant():
    assert trend([{"k": 1.0}, {"k": 1.0}], "k") == "stays constant"


def test_trend_nonmonotonic():
    assert trend([{"k": 1.0}, {"k": 3.0}, {"k": 2.0}], "k") == "is non-monotonic"


def test_markdown_report_contains_metrics():
    md = result_markdown(simple_rankine(4.0, 400.0, 15.0))
    assert "thermal_efficiency" in md and "3-boiler-exit" in md


def test_html_report_is_html():
    doc = result_html(simple_rankine(4.0, 400.0, 15.0))
    assert doc.startswith("<!DOCTYPE html>") and "Metrics" in doc


def test_report_bundle_writes_four_files(tmp_path):
    paths = write_report_bundle(simple_rankine(4.0, 400.0, 15.0), str(tmp_path))
    for p in paths.values():
        assert pathlib.Path(p).exists() and pathlib.Path(p).stat().st_size > 0


def test_report_json_roundtrip(tmp_path):
    paths = write_report_bundle(simple_rankine(4.0, 400.0, 15.0), str(tmp_path))
    data = json.loads(pathlib.Path(paths["json"]).read_text())
    assert data["cycle"] == "simple-rankine"
    assert data["metrics"]["thermal_efficiency"] == pytest.approx(0.341, abs=0.001)


def test_sweep_csv_written(tmp_path):
    rows = sweep_simple("boiler_pressure_MPa", [2.0, 4.0])
    path = write_sweep_csv(rows, str(tmp_path / "s.csv"))
    lines = pathlib.Path(path).read_text().strip().splitlines()
    assert len(lines) == 3


def test_ts_plot_is_png(tmp_path):
    r = simple_rankine(4.0, 400.0, 15.0)
    path = plot_ts([r.states[k] for k in ("1", "2", "3", "4")], str(tmp_path / "ts.png"))
    assert pathlib.Path(path).read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_sweep_plot_is_png(tmp_path):
    rows = sweep_simple("superheat_temp_C", [300.0, 400.0, 500.0])
    path = plot_sweep(rows, "superheat_temp_C", str(tmp_path / "sw.png"))
    assert pathlib.Path(path).read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


@pytest.mark.parametrize("name", ["textbook-ideal", "actual-plant", "reheat-plant", "regen-plant", "high-pressure"])
def test_scenario_files_run(name):
    result = run_scenario(load_scenario(str(ROOT / "examples" / "scenarios" / f"{name}.json")))
    assert 0.0 < result.metrics["thermal_efficiency"] < result.metrics["carnot_efficiency"]


def test_bad_scenario_rejected(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"cycle": "brayton"}))
    with pytest.raises(ValueError):
        load_scenario(str(bad))


def test_cli_simple(capsys):
    assert main(["simple", "--boiler-mpa", "4", "--superheat-c", "400"]) == 0
    assert "thermal_efficiency" in capsys.readouterr().out


def test_cli_simple_json(capsys):
    assert main(["simple", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["cycle"] == "simple-rankine"


def test_cli_props_sat(capsys):
    assert main(["props", "--p-mpa", "3", "--sat"]) == 0
    out = capsys.readouterr().out
    assert "2803.26" in out


def test_cli_sweep(capsys):
    assert main(["sweep", "--param", "superheat_temp_C", "--values", "300,400"]) == 0
    assert "increases monotonically" in capsys.readouterr().out


def test_cli_reheat_and_regen(capsys):
    assert main(["reheat", "--boiler-mpa", "15", "--superheat-c", "600", "--condenser-kpa", "10"]) == 0
    assert main(["regen"]) == 0
    out = capsys.readouterr().out
    assert "reheat-rankine" in out and "bleed_fraction_y" in out


def test_cli_invalid_returns_2(capsys):
    assert main(["simple", "--eta-turbine", "2"]) == 2


def test_cli_scenario(capsys):
    path = str(ROOT / "examples" / "scenarios" / "regen-plant.json")
    assert main(["regen", "--scenario", path]) == 0
    assert "bleed_fraction_y" in capsys.readouterr().out
