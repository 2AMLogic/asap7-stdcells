"""Power cases and offline checks for the item 8 report. No simulator imports."""
from __future__ import annotations

import itertools
import math
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "corners"))
import make_requests as mr  # noqa: E402
import make_seq_requests as seq  # noqa: E402

PVT = {p: (v, t) for p, v, t in mr.CORNERS}
RUN = "2027-01-01"
RECORDS = {p: f"verification/characterization/records/{RUN}/{p}.json" for p in PVT}
DRIVES = ("INVx2", "INVx4", "BUFx2", "BUFx4", "NAND2x2", "NOR2x2")
CELLS = [*mr.CELLS, *seq.CELLS, seq.SCAN]
SETTLE_PS = round(mr.SETTLE_S * 1e12)
WINDOW_PS = round(mr.STEP_S * 1e12)
SLEW_PS = round(mr.SLEW_S * 1e12)
SHUNT_OHM = 1_000_000
LIMIT_PW = 10_000
SWITCH_ABSTOL_A = 5e-13
SWITCH_STEP_PS = 0.03125
SWITCH_CHECK_STEP_PS = 2 * SWITCH_STEP_PS
LEAKAGE_GMIN_S = 1e-15


def isolated_stack(cell, state):
    """An adjacent off pair in the three-device chain isolates its shared node."""
    if cell not in ("NOR3x1", "NAND3x1"):
        return False
    pins = state.inputs
    off = 1 if cell == "NOR3x1" else 0
    return pins["B"] == off and off in (pins["A"], pins["C"])


def leakage_settings(cell, state, *, crosscheck=False):
    """The second solve changes both current tolerance and maximum timestep."""
    if not state.inputs:  # The ties draw as little as half a picoamp.
        primary, tighter = 1e-14, 1e-15
    elif ((cell == "NOR3x1" and all(state.inputs.values()))
          or (cell == "NAND3x1" and not any(state.inputs.values()))):
        primary, tighter = 1e-13, 8e-14
    elif ((cell == "NOR3x1" and not any(state.inputs.values()))
          or (cell == "NAND3x1" and all(state.inputs.values()))):
        # Three conducting devices. Smaller tolerances stall NOR3x1 at SS.
        primary, tighter = 1e-12, 8e-13
    else:
        primary, tighter = 3e-13, 2.5e-13
    return {"abstol_a": tighter if crosscheck else primary,
            "max_step_ns": 0.25 if crosscheck else 1,
            "stop_us": 6 if isolated_stack(cell, state) else 2}


def timing_report(cell):
    folder = "2026-11-07/run"
    if cell in DRIVES:
        folder = "drive-2026-12-28/run"
    elif cell in seq.CELLS:
        folder = "seq-2026-11-08"
    elif cell == seq.SCAN:
        folder = "scan-2026-12-28"
    return f"verification/corners/records/{folder}/{cell}.report.json"


@dataclass
class State:
    inputs: dict
    output: str
    level: int
    stored: int | None = None

    def label(self):
        pins = dict(self.inputs)
        if self.stored is not None:
            pins["stored"] = self.stored
        pins[self.output] = self.level
        return " ".join(f"{p}={v}" for p, v in pins.items())


def comb_cases(cell):
    """Use the same bit order, directed walk and tpd indices as decision 0011."""
    pins, output, function = mr.CELLS[cell]
    states = []
    for bits in range(1 << len(pins)):
        vec = {pin: (bits >> i) & 1 for i, pin in enumerate(pins)}
        states.append(State(vec, output, function(vec)))
    walk = mr.euler_walk(len(pins))
    arcs = {f"tpd_{k:03d}": (states[a], states[b])
            for k, (a, b) in enumerate(zip(walk, walk[1:]), 1)
            if states[a].level != states[b].level}
    return states, arcs


def seq_cases(cell):
    """All legal stable pin/stored-bit combinations and the functional timing arcs."""
    latch = cell == "DHLx1"
    scan = cell == seq.SCAN

    def state(clk, stored, d, si=None, se=None):
        pins = {"CLK": clk, "D": d}
        if scan:
            pins.update(SI=si, SE=se)
        return State(pins, "Q" if latch else "QN", stored if latch else 1 - stored, stored)

    # A transparent latch cannot hold the complement of its input.
    states = [state(clk, bit, d, *rest)
              for clk, bit, d, *rest in itertools.product((0, 1), repeat=5 if scan else 3)
              if not (latch and clk and bit != d)]
    arcs = {}
    for k, new in enumerate((1, 0), 1):
        old = 1 - new
        if scan:
            # As in build_scan: complement on the unselected data pin, or
            # constant D=1 and SI=0 while SE chooses the captured bit.
            for pin, data in (("D", (new, old, 0)), ("SI", (old, new, 1)), ("SE", (1, 0, old))):
                arcs[f"{pin}/tpd_cq_{k}"] = (state(0, old, *data), state(1, new, *data))
        elif latch:
            arcs[f"tpd_dq_{k}"] = (state(1, old, old), state(1, new, new))
            arcs[f"tpd_cq_{k + 2}"] = (state(0, old, new), state(1, new, new))
        else:
            arcs[f"tpd_cq_{k}"] = (state(0, old, new), state(1, new, new))
    return states, arcs


def cases(cell):
    return comb_cases(cell) if cell in mr.CELLS else seq_cases(cell)


def energy_fj(vdd, charge_fc, before_pw, after_pw):
    """Signed VDD draw, changing the leakage baseline at the input midpoint."""
    half = SLEW_PS / 2
    return -vdd * charge_fc - (half * before_pw + (WINDOW_PS - half) * after_pw) * 1e-9


def timing_hashes(environment):
    """The timing testbench includes exactly one adapted device file."""
    tb, dut = environment["netlist_closure"]
    if tb["sha256"] != environment["netlist_sha256"]:
        raise ValueError("unexpected timing netlist closure")
    return (dut["sha256"], environment["models_lib_sha256"], environment["osdi_preload"][0]["sha256"])


def number(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("expected a finite number")
    return value


def check_level(volts, expected, vdd):
    fraction = number(volts) / vdd
    if (expected and fraction < mr.HIGH_FRAC) or (not expected and fraction > mr.LOW_FRAC):
        raise ValueError("wrong output level")


def settled(pw, prior):
    return number(pw) > 0 and number(prior) > 0 and math.isclose(pw, prior, rel_tol=0.01)


def check_sample(sample, state, vdd, settings):
    check_level(sample["output_v"], state.level, vdd)
    if not settled(sample["leakage_pw"], sample["prior_pw"]):
        raise ValueError(f"unsettled leakage at {state.label()}")
    # A nonphysical operating point can repeat at both timesteps.
    if max(sample["leakage_pw"], sample["prior_pw"]) > LIMIT_PW:
        raise ValueError(f"nominal leakage exceeds power screen at {state.label()}")
    current_a = sample["leakage_pw"] * 1e-12 / vdd
    if sample["abstol_a"] != settings["abstol_a"] or current_a < 10 * settings["abstol_a"]:
        raise ValueError(f"invalid current tolerance at {state.label()}")
    if any(number(sample[k]) != settings[k] for k in ("max_step_ns", "stop_us")):
        raise ValueError(f"wrong timestep or settling window at {state.label()}")


def check_cell(cell, row, vdd):
    states, arcs = cases(cell)
    if (not isinstance(row["states"], dict) or not isinstance(row["arcs"], dict)
            or set(row["states"]) != {state.label() for state in states} or set(row["arcs"]) != set(arcs)):
        raise ValueError("wrong state or arc coverage")
    for state in states:
        sample = row["states"][state.label()]
        other = sample["crosscheck"]
        check_sample(sample, state, vdd, leakage_settings(cell, state))
        check_sample(other, state, vdd, leakage_settings(cell, state, crosscheck=True))
        if not settled(sample["leakage_pw"], other["leakage_pw"]):
            raise ValueError(f"leakage disagrees across timesteps at {state.label()}")
    for key, (start, end) in arcs.items():
        arc = row["arcs"][key]
        if (arc["from"], arc["to"]) != (start.label(), end.label()):
            raise ValueError(f"wrong states for {key}")
        other = arc["crosscheck"]
        before = row["states"][start.label()]["leakage_pw"]
        after = row["states"][end.label()]["leakage_pw"]
        for sample, step in ((arc, SWITCH_STEP_PS), (other, SWITCH_CHECK_STEP_PS)):
            if number(sample["max_step_ps"]) != step:
                raise ValueError(f"wrong switching timestep for {key}")
            check_level(sample["start_v"], start.level, vdd)
            check_level(sample["end_v"], end.level, vdd)
            expected = energy_fj(vdd, number(sample["charge_fc"]), before, after)
            if not math.isclose(number(sample["energy_fj"]), expected, abs_tol=1e-12):
                raise ValueError(f"inconsistent energy for {key}")
        # Charge drawn and returned can nearly cancel. Compare the signed
        # net energies after leakage subtraction, with no absolute allowance.
        if not math.isclose(arc["energy_fj"], other["energy_fj"], rel_tol=0.01):
            raise ValueError(f"energy disagrees across timesteps for {key}")


def check_control(control, nominal, vdd):
    state = "A=0 Y=1"
    normal, fault = number(control["nominal_pw"]), number(control["fault_pw"])
    check_level(control["fault_output_v"], 1, vdd)
    if (control["cell"] != "INVx1" or control["state"] != state
            or control["limit_pw"] != LIMIT_PW or control["shunt_ohm"] != SHUNT_OHM
            or normal != nominal["states"][state]["leakage_pw"]
            or not settled(fault, control["fault_prior_pw"])
            or not normal <= LIMIT_PW < fault or control["flagged"] is not True
            or not math.isclose(fault - normal, 1e12 * vdd**2 / SHUNT_OHM, rel_tol=0.001)):
        raise ValueError("power control did not reproduce the expected shunt fault")


def validate(record, process, hashes, pdk):
    """Check the observations against the timing evidence, even after re-pinning."""
    vdd, temp = PVT[process]
    if (record["process"] != process or number(record["temperature_c"]) != temp
            or record["vdd_v"] != vdd or record["slew_ps"] != SLEW_PS
            or record["load_f"] != mr.LOAD_F):
        raise ValueError("incorrect power corner, slew or load")
    if record["switch_abstol_a"] != SWITCH_ABSTOL_A:
        raise ValueError("incorrect switching current tolerance")
    if record["leakage_reference"] != "VDD" or record["leakage_gmin_s"] != LEAKAGE_GMIN_S:
        raise ValueError("incorrect leakage voltage reference or gmin")
    if any(not isinstance(record["tools"][name], str) or not record["tools"][name]
           for name in ("ngspice", "klayout-tools", "klayout")):
        raise ValueError("missing tool version")
    models = record["models"]
    if models["lambdapdk"] != pdk["version"] or models["tarball_sha256"] != pdk["tarball_sha256"]:
        raise ValueError("wrong lambdapdk pin")
    cells = record["cells"]
    if not isinstance(cells, dict) or set(cells) != set(CELLS):
        raise ValueError("wrong power cell coverage")
    for cell, row in cells.items():
        if (row["netlist_sha256"], models["lib_sha256"], models["osdi_sha256"]) != hashes[cell]:
            raise ValueError(f"{cell}: device netlist or model differs from timing run")
        try:
            check_cell(cell, row, vdd)
        except (KeyError, TypeError, ValueError) as e:
            raise ValueError(f"{cell}: {e}") from e
    check_control(record["control"], cells["INVx1"], vdd)
