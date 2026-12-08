import pytest

from thermo_cycle.properties import (
    ThermoError, dome_points, quality_from_h, quality_from_s, sat_liquid, sat_vapor,
    saturation_pressure_MPa, saturation_temp_K, state_Ph, state_PT, state_Ps, state_Px)


def test_anchor_3mpa_hg():
    assert sat_vapor(3.0).h == pytest.approx(2803.26, abs=0.05)


def test_anchor_3mpa_sg():
    assert sat_vapor(3.0).s == pytest.approx(6.1858, abs=0.0005)


def test_textbook_state3_h():
    assert state_PT(4.0, 673.15).h == pytest.approx(3214.4, abs=0.1)


def test_textbook_state3_s():
    assert state_PT(4.0, 673.15).s == pytest.approx(6.7712, abs=0.0005)


@pytest.mark.parametrize("P", [0.01, 0.1, 1.0, 3.0, 10.0, 20.0])
def test_sat_liquid_below_vapor_enthalpy(P):
    assert sat_liquid(P).h < sat_vapor(P).h


@pytest.mark.parametrize("P", [0.01, 0.1, 1.0, 3.0, 10.0, 20.0])
def test_sat_liquid_below_vapor_entropy(P):
    assert sat_liquid(P).s < sat_vapor(P).s


@pytest.mark.parametrize("P", [0.05, 0.5, 5.0])
def test_sat_states_share_temperature(P):
    assert sat_liquid(P).T_K == pytest.approx(sat_vapor(P).T_K, abs=1e-6)


@pytest.mark.parametrize("P,x", [(1.0, 0.0), (1.0, 0.5), (1.0, 1.0), (0.015, 0.83), (5.0, 0.25)])
def test_mixture_enthalpy_interpolation(P, x):
    f, g = sat_liquid(P), sat_vapor(P)
    assert state_Px(P, x).h == pytest.approx(f.h + x * (g.h - f.h), rel=1e-9)


@pytest.mark.parametrize("P,x", [(1.0, 0.3), (0.015, 0.83), (5.0, 0.7)])
def test_mixture_entropy_interpolation(P, x):
    f, g = sat_liquid(P), sat_vapor(P)
    assert state_Px(P, x).s == pytest.approx(f.s + x * (g.s - f.s), rel=1e-9)


def test_state_ps_recovers_mixture_quality():
    st = state_Ps(0.015, 6.771191993865394)
    assert st.x == pytest.approx(0.8296, abs=0.001)
    assert st.phase == "liquid-vapor mixture"


def test_state_ph_recovers_mixture_quality():
    st = state_Ph(0.015, 2194.0060574950994)
    assert st.x == pytest.approx(0.8296, abs=0.001)


def test_quality_from_s_none_when_superheated():
    assert quality_from_s(0.015, 9.5) is None


def test_quality_from_h_none_when_superheated():
    assert quality_from_h(0.015, 3000.0) is None


def test_superheated_phase_label():
    assert state_PT(4.0, 673.15).phase == "superheated vapor"


def test_compressed_liquid_phase_label():
    assert state_PT(4.0, 300.0).phase == "compressed liquid"


def test_saturation_roundtrip():
    P = 2.0
    assert saturation_pressure_MPa(saturation_temp_K(P)) == pytest.approx(P, rel=1e-6)


def test_state_to_dict_keys():
    d = sat_vapor(1.0).to_dict()
    assert set(d) == {"label", "P_MPa", "T_K", "T_C", "h_kJ_per_kg", "s_kJ_per_kgK",
                      "v_m3_per_kg", "x_quality", "phase"}


def test_dome_points_lengths_and_order():
    sf, sg, ts = dome_points(25)
    assert len(sf) == len(sg) == len(ts) == 25
    assert all(a < b for a, b in zip(sf, sg))


@pytest.mark.parametrize("bad_P", [0.0, -1.0, 200.0])
def test_pressure_out_of_range(bad_P):
    with pytest.raises(ThermoError):
        sat_liquid(bad_P)


@pytest.mark.parametrize("bad_T", [200.0, 2000.0])
def test_temperature_out_of_range(bad_T):
    with pytest.raises(ThermoError):
        state_PT(1.0, bad_T)


@pytest.mark.parametrize("bad_x", [-0.1, 1.5])
def test_quality_out_of_range(bad_x):
    with pytest.raises(ThermoError):
        state_Px(1.0, bad_x)


def test_pt_on_saturation_curve_rejected():
    with pytest.raises(ThermoError):
        state_PT(1.0, saturation_temp_K(1.0))
