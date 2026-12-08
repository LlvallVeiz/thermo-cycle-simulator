import pytest

from thermo_cycle import regen_rankine, reheat_rankine, simple_rankine
from thermo_cycle.properties import ThermoError


def test_reheat_energy_balance():
    r = reheat_rankine(15.0, 600.0, 4.0, condenser_pressure_kPa=10.0)
    assert r.metrics["energy_balance_residual_kJ_per_kg"] == pytest.approx(0.0, abs=1e-6)


def test_reheat_below_carnot():
    r = reheat_rankine(15.0, 600.0, 4.0, condenser_pressure_kPa=10.0)
    assert r.metrics["thermal_efficiency"] < r.metrics["carnot_efficiency"]


def test_reheat_raises_exit_quality():
    simple = simple_rankine(15.0, 600.0, 10.0)
    reheat = reheat_rankine(15.0, 600.0, 4.0, condenser_pressure_kPa=10.0)
    assert reheat.metrics["turbine_exit_quality"] > simple.metrics["turbine_exit_quality"]


def test_reheat_raises_efficiency_at_example():
    simple = simple_rankine(15.0, 600.0, 10.0)
    reheat = reheat_rankine(15.0, 600.0, 4.0, condenser_pressure_kPa=10.0)
    assert reheat.metrics["thermal_efficiency"] > simple.metrics["thermal_efficiency"]


def test_reheat_default_temp_equals_superheat():
    r = reheat_rankine(15.0, 600.0, 4.0, condenser_pressure_kPa=10.0)
    assert r.states["5"].T_C == pytest.approx(600.0)


def test_reheat_has_six_states():
    r = reheat_rankine(15.0, 600.0, 4.0, condenser_pressure_kPa=10.0)
    assert set(r.states) == {"1", "2", "3", "4", "5", "6"}


@pytest.mark.parametrize("bad_rp", [0.005, 15.0, 20.0])
def test_reheat_pressure_must_be_between(bad_rp):
    with pytest.raises(ThermoError):
        reheat_rankine(15.0, 600.0, bad_rp, condenser_pressure_kPa=10.0)


def test_regen_energy_balance():
    r = regen_rankine(4.0, 400.0, 15.0, fwh_pressure_MPa=0.5)
    assert r.metrics["energy_balance_residual_kJ_per_kg"] == pytest.approx(0.0, abs=1e-6)


def test_regen_fwh_balance():
    r = regen_rankine(4.0, 400.0, 15.0, fwh_pressure_MPa=0.5)
    assert r.metrics["fwh_balance_residual_kJ_per_kg"] == pytest.approx(0.0, abs=1e-9)


def test_regen_bleed_fraction_in_range():
    r = regen_rankine(4.0, 400.0, 15.0, fwh_pressure_MPa=0.5)
    assert 0.0 < r.metrics["bleed_fraction_y"] < 1.0


def test_regen_below_carnot():
    r = regen_rankine(4.0, 400.0, 15.0, fwh_pressure_MPa=0.5)
    assert r.metrics["thermal_efficiency"] < r.metrics["carnot_efficiency"]


def test_regen_beats_simple_same_conditions():
    simple = simple_rankine(4.0, 400.0, 15.0)
    regen = regen_rankine(4.0, 400.0, 15.0, fwh_pressure_MPa=0.5)
    assert regen.metrics["thermal_efficiency"] > simple.metrics["thermal_efficiency"]


def test_regen_actual_beats_simple_actual():
    simple = simple_rankine(4.0, 400.0, 15.0, turbine_efficiency=0.85, pump_efficiency=0.85)
    regen = regen_rankine(4.0, 400.0, 15.0, fwh_pressure_MPa=0.5,
                          turbine_efficiency=0.85, pump_efficiency=0.85)
    assert regen.metrics["thermal_efficiency"] > simple.metrics["thermal_efficiency"]


def test_regen_feedwater_heated():
    r = regen_rankine(4.0, 400.0, 15.0, fwh_pressure_MPa=0.5)
    assert r.states["4"].h > r.states["1"].h


def test_regen_has_seven_states():
    r = regen_rankine(4.0, 400.0, 15.0, fwh_pressure_MPa=0.5)
    assert set(r.states) == {"1", "2", "3", "4", "5", "6", "7"}


@pytest.mark.parametrize("bad_fp", [0.01, 4.0, 9.0])
def test_fwh_pressure_must_be_between(bad_fp):
    with pytest.raises(ThermoError):
        regen_rankine(4.0, 400.0, 15.0, fwh_pressure_MPa=bad_fp)
