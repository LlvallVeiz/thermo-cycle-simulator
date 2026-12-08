"""Validation against the textbook worked example and property anchors.

Textbook example (ideal Rankine, 4 MPa / 400 C / 15 kPa): the reference values
below are the rounded steam-table results published with the worked example.
The program recomputes every quantity from IAPWS-IF97 and reports the
difference; small differences come from steam-table rounding in the reference.
"""
from .cycles.simple import simple_rankine
from .properties import sat_vapor

TEXTBOOK = {
    "h3_kJ_per_kg": 3214.4,
    "s3_kJ_per_kgK": 6.7712,
    "x4": 0.830,
    "w_net_kJ_per_kg": 1016.0,
    "thermal_efficiency": 0.341,
}
ANCHORS_3MPA = {"hg_kJ_per_kg": 2803.26, "sg_kJ_per_kgK": 6.1858}


def compare_textbook() -> list[dict]:
    """Program vs textbook reference for the 4 MPa / 400 C / 15 kPa ideal cycle."""
    r = simple_rankine(4.0, 400.0, 15.0, 1.0, 1.0)
    program = {
        "h3_kJ_per_kg": r.states["3"].h,
        "s3_kJ_per_kgK": r.states["3"].s,
        "x4": r.states["4"].x,
        "w_net_kJ_per_kg": r.metrics["w_net_kJ_per_kg"],
        "thermal_efficiency": r.metrics["thermal_efficiency"],
    }
    return [{"quantity": k, "program": program[k], "reference": TEXTBOOK[k],
             "difference": program[k] - TEXTBOOK[k]} for k in TEXTBOOK]


def compare_anchors() -> list[dict]:
    """Program vs anchor saturated-vapor properties at 3 MPa."""
    g = sat_vapor(3.0)
    program = {"hg_kJ_per_kg": g.h, "sg_kJ_per_kgK": g.s}
    return [{"quantity": k, "program": program[k], "reference": ANCHORS_3MPA[k],
             "difference": program[k] - ANCHORS_3MPA[k]} for k in ANCHORS_3MPA]
