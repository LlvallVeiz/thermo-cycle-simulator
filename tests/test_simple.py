import pytest

from thermo_cycle import simple_rankine
from thermo_cycle.properties import ThermoError
from thermo_cycle.validation import compare_anchors, compare_textbook


def test_textbook_h3():
    r = simple_rankine(4.0, 400.0, 15.0)
    assert r.states["3"].h == pytest.approx(3214.4, abs=0.1)


def test_textbook_s3():
    r = simple_rankine(4.0, 400.0, 15.0)
    assert r.states["3"].s == pytest.approx(6.7712, abs=0.0005)


def test_textbook_x4():
    r = simple_rankine(4.0, 400.0, 15.0)
    assert r.states["4"].x == pytest.approx(0.830, abs=0.002)


def test_textbook_w_net():
    r = simple_rankine(4.0, 400.0, 15.0)
    assert r.metrics["w_net_kJ_per_kg"] == pytest.approx(1016.0, abs=1.0)


def test_textbook_efficiency():
    r = simple_rankine(4.0, 400.0, 15.0)
    assert r.metrics["thermal_efficiency"] == pytest.approx(0.341, abs=0.001)


def test_compare_textbook_differences_small():
    for row in compare_textbook():
        assert abs(row["difference"]) < 1.0


def test_compare_anchors_differences_small():
    for row in compare_anchors():
        assert abs(row["difference"]) < 0.01


GRID = [(2.0, 300.0, 10.0), (4.0, 400.0, 15.0), (6.0, 500.0, 5.0), (10.0, 600.0, 25.0), (3.0, 350.0, 50.0)]


@pytest.mark.parametrize("Pb,T,Pc", GRID)
def test_energy_balance_closes(Pb, T, Pc):
    r = simple_rankine(Pb, T, Pc)
    assert r.metrics["energy_balance_residual_kJ_per_kg"] == pytest.approx(0.0, abs=1e-6)


@pytest.mark.parametrize("Pb,T,Pc", GRID)
def test_efficiency_below_carnot(Pb, T, Pc):
    r = simple_rankine(Pb, T, Pc)
    assert r.metrics["thermal_efficiency"] < r.metrics["carnot_efficiency"]


@pytest.mark.parametrize("Pb,T,Pc", GRID)
def test_steam_rate_consistent(Pb, T, Pc):
    r = simple_rankine(Pb, T, Pc)
    assert r.metrics["steam_rate_kg_per_kWh"] * r.metrics["w_net_kJ_per_kg"] == pytest.approx(3600.0, rel=1e-9)


@pytest.mark.parametrize("Pb,T,Pc", GRID)
def test_back_work_ratio_small_positive(Pb, T, Pc):
    r = simple_rankine(Pb, T, Pc)
    assert 0.0 < r.metrics["back_work_ratio"] < 0.05


def test_actual_less_efficient_than_ideal():
    ideal = simple_rankine(4.0, 400.0, 15.0)
    actual = simple_rankine(4.0, 400.0, 15.0, turbine_efficiency=0.85, pump_efficiency=0.85)
    assert actual.metrics["thermal_efficiency"] < ideal.metrics["thermal_efficiency"]


def test_actual_exit_quality_higher():
    ideal = simple_rankine(4.0, 400.0, 15.0)
    actual = simple_rankine(4.0, 400.0, 15.0, turbine_efficiency=0.85)
    assert actual.metrics["turbine_exit_quality"] > ideal.metrics["turbine_exit_quality"]


def test_mass_flow_for_power_target():
    r = simple_rankine(4.0, 400.0, 15.0, power_target_MW=100.0)
    assert r.metrics["mass_flow_kg_per_s"] * r.metrics["w_net_kJ_per_kg"] == pytest.approx(100000.0, rel=1e-9)


def test_pump_work_matches_incompressible_estimate():
    r = simple_rankine(4.0, 400.0, 15.0)
    v1 = r.states["1"].v
    approx = v1 * (4000.0 - 15.0)
    assert r.metrics["w_pump_kJ_per_kg"] == pytest.approx(approx, rel=0.01)


def test_saturated_steam_inlet_allowed():
    from thermo_cycle.properties import saturation_temp_K
    tsat_c = saturation_temp_K(1.0) - 273.15
    r = simple_rankine(1.0, tsat_c, 10.0)
    assert r.states["3"].x == 1.0


@pytest.mark.parametrize("kwargs", [
    {"turbine_efficiency": 0.0}, {"turbine_efficiency": 1.2}, {"pump_efficiency": -0.5},
    {"boiler_pressure_MPa": 0.01, "condenser_pressure_kPa": 15.0},
    {"superheat_temp_C": 100.0}, {"power_target_MW": -5.0}, {"condenser_pressure_kPa": 0.0},
])
def test_invalid_inputs_rejected(kwargs):
    with pytest.raises(ThermoError):
        simple_rankine(**kwargs)
