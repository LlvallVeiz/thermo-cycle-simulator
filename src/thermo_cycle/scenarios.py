"""JSON scenario loading and dispatch to the cycle models."""
import json
import pathlib

from .cycles.simple import simple_rankine
from .cycles.reheat import reheat_rankine
from .cycles.regen import regen_rankine

RUNNERS = {"simple": simple_rankine, "reheat": reheat_rankine, "regen": regen_rankine}


def load_scenario(path: str) -> dict:
    """Load a scenario JSON file: {"cycle": ..., "params": {...}}."""
    data = json.loads(pathlib.Path(path).read_text())
    if data.get("cycle") not in RUNNERS:
        raise ValueError(f"scenario cycle must be one of {sorted(RUNNERS)}")
    return data


def run_scenario(scenario: dict):
    """Run a loaded scenario dict and return its CycleResult."""
    return RUNNERS[scenario["cycle"]](**scenario.get("params", {}))
