#!/usr/bin/env python3
"""`klt pex` testbench-mode requests for the drawn ASAP7 cells.

Writes, per cell, the three files `klt pex` testbench mode needs: a schematic
DUT (`dut.spice`: the CDL with its `M` cards adapted to OSDI `N` cards, as
klt leaves the schematic leg to the caller), a testbench body (`tb.spice`,
one `.include` of that DUT) and a `klt sim` request (`req.json`). klt swaps the
`.include` for the extracted netlist (which it adapts itself), runs both sides
and computes every delta.

The DUT's `.SUBCKT` header is rewritten to the pin order of the extracted
netlist (pins are bound by NAME here; `klt pex` binds them by position). The
extracted substrate pin `vsubs` is added to the header and tied to ground in
the testbench; the schematic devices do not use it.

Per cell the deck drives the cell with every input vector in Gray-code order
(a functional check: the output is sampled at the end of each vector and the
`.meas` limits require a clean logic level equal to the cell's function), then
measures one 50% to 50% propagation delay per input and direction through a
sensitising assignment of the other inputs. DHLx1 and DFFHQNx1 use a short
clocked sequence; the two tie cells have no arc and are checked for the correct
constant output level only.

Rows reported per side, at TT 0.70 V 25 C (single corner):
  chk_<i>              sampled output voltage, limited to the expected level
  tpd_<pin>_<e>_<t>    propagation delay in seconds; `<e>` is `r2r`, `r2f`,
                       `f2r` or `f2f` (input edge to output edge), `<t>` the
                       stimulus edge in ps. A threshold never crossed gives an
                       `error` row.
"""
import itertools
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "design"))
import a7s_logic as logic  # noqa: E402
import bsimcmg_env as env  # noqa: E402

VDD = 0.7
HALF = VDD / 2
LOW_MAX, HIGH_MIN = 0.3 * VDD, 0.7 * VDD
STEP = 250  # ps between stimulus events
RAMP = 10  # ps input transition time
LOAD_FF = 1
SUFFIX = "_A7S_75t_R"

# cell -> (input pins in declaration order, output pin, function of a pin dict);
# the table is shared with make_requests.py (design/a7s_logic.py). The order
# below is this script's own run order, not the shared table's.
COMB_ORDER = ("INVx1", "BUFx1", "NAND2x1", "NOR2x1", "AND2x1", "OR2x1", "XOR2x1",
              "XNOR2x1", "NAND3x1", "NOR3x1", "AOI21x1", "OAI21x1", "AOI22x1", "OAI22x1",
              "INVx2", "INVx4", "BUFx2", "BUFx4", "NAND2x2", "NOR2x2")
COMB = {c: logic.CELLS[c] for c in COMB_ORDER}
SEQ = ("DHLx1", "DFFHQNx1")
TIES = {c: (logic.CELLS[c][1], logic.CELLS[c][2]({})) for c in logic.TIES}
CELLS = list(COMB) + list(TIES) + list(SEQ)


class Plan:
    """Stimulus, expected output samples and delay measurements for one cell."""

    def __init__(self, inputs, out, init):
        self.inputs, self.out = inputs, out
        self.levels = dict(init)
        self.init = dict(init)
        self.events = []  # (t_ps, pin, level)
        self.checks = []  # (t_ps, expected)
        self.delays = []  # (name, in_pin, in_edge, t_ps, out_edge)
        self.t_end = STEP

    def set(self, t, **pins):
        for pin, lvl in pins.items():
            if self.levels[pin] != lvl:
                self.events.append((t, pin, lvl))
                self.levels[pin] = lvl

    def check(self, t, expected):
        self.checks.append((t, expected))
        self.t_end = max(self.t_end, t + 20)

    def delay(self, in_pin, t, out_before, out_after):
        in_edge = "r" if self.levels[in_pin] else "f"  # level AFTER the event
        out_edge = "r" if out_after > out_before else "f"
        name = f"tpd_{in_pin}_{in_edge}2{out_edge}"
        self.delays.append((name, in_pin, in_edge, t, out_edge))


def gray(n):
    for i in range(2**n):
        g = i ^ (i >> 1)
        yield [(g >> b) & 1 for b in range(n)]


def plan_comb(cell):
    inputs, out, fn = COMB[cell]
    plan = Plan(inputs, out, {p: 0 for p in inputs})
    t = 0
    for vec in gray(len(inputs)):
        v = dict(zip(inputs, vec))
        if t:
            plan.set(t, **v)
        plan.check(t + STEP - 10, fn(v))
        t += STEP
    for pin in inputs:  # one sensitised arc per input, first assignment that toggles Y
        others = [p for p in inputs if p != pin]
        for assign in itertools.product((0, 1), repeat=len(others)):
            base = dict(zip(others, assign))
            lo, hi = fn({**base, pin: 0}), fn({**base, pin: 1})
            if lo != hi:
                break
        else:
            raise ValueError(f"{cell}: input {pin} never toggles the output")
        plan.set(t, **base, **{pin: 0})
        t += STEP
        plan.set(t, **{pin: 1})
        plan.delay(pin, t, lo, hi)
        plan.check(t + STEP - 10, hi)
        t += STEP
        plan.set(t, **{pin: 0})
        plan.delay(pin, t, hi, lo)
        plan.check(t + STEP - 10, lo)
        t += STEP
    return plan


def plan_latch():
    """DHLx1: Q follows D while CLK is high, holds while CLK is low."""
    plan = Plan(["CLK", "D"], "Q", {"CLK": 1, "D": 0})
    plan.check(STEP - 10, 0)
    plan.set(STEP, D=1)
    plan.delay("D", STEP, 0, 1)
    plan.check(2 * STEP - 10, 1)
    plan.set(2 * STEP, D=0)
    plan.delay("D", 2 * STEP, 1, 0)
    plan.check(3 * STEP - 10, 0)
    plan.set(3 * STEP, D=1)
    plan.check(4 * STEP - 10, 1)
    plan.set(4 * STEP, CLK=0)  # closes: Q must hold 1
    plan.check(5 * STEP - 10, 1)
    plan.set(5 * STEP, D=0)  # opaque: Q must still hold 1
    plan.check(6 * STEP - 10, 1)
    plan.set(6 * STEP, CLK=1)  # opens: Q follows D=0
    plan.delay("CLK", 6 * STEP, 1, 0)
    plan.check(7 * STEP - 10, 0)
    return plan


def plan_dff():
    """DFFHQNx1: positive-edge capture, QN is the complement of the captured D."""
    plan = Plan(["CLK", "D"], "QN", {"CLK": 0, "D": 0})
    plan.set(STEP, CLK=1)  # captures D=0 -> QN=1
    plan.check(2 * STEP - 10, 1)
    plan.set(2 * STEP, CLK=0)
    plan.set(3 * STEP, D=1)  # clock low: QN must not move
    plan.check(4 * STEP - 10, 1)
    plan.set(4 * STEP, CLK=1)  # captures D=1 -> QN falls
    plan.delay("CLK", 4 * STEP, 1, 0)
    plan.check(5 * STEP - 10, 0)
    plan.set(5 * STEP, CLK=0)
    plan.set(6 * STEP, D=0)
    plan.check(7 * STEP - 10, 0)
    plan.set(7 * STEP, CLK=1)  # captures D=0 -> QN rises
    plan.delay("CLK", 7 * STEP, 0, 1)
    plan.check(8 * STEP - 10, 1)
    return plan


def plan_tie(cell):
    pin, level = TIES[cell]
    plan = Plan([], pin, {})
    plan.check(STEP, level)
    plan.check(2 * STEP, level)
    return plan


def make_plan(cell):
    if cell in COMB:
        return plan_comb(cell)
    if cell == "DHLx1":
        return plan_latch()
    if cell == "DFFHQNx1":
        return plan_dff()
    if cell in TIES:
        return plan_tie(cell)
    raise KeyError(cell)


def pwl(plan, pin):
    pts, lvl = [(0, plan.init[pin])], plan.init[pin]
    for t, p, new in plan.events:
        if p != pin:
            continue
        pts += [(t, lvl), (t + RAMP, new)]
        lvl = new
    return " ".join(f"{t}p {l * VDD:g}" for t, l in pts)


def schematic_dut(cdl_text, cell, pins):
    """The adapted CDL with its `.SUBCKT` header in the order of `pins`."""
    name = cell + SUFFIX
    text = env.adapt_netlist(cdl_text)
    own = env.subckt_pins(text, name)[1]
    if sorted(own) != sorted(p for p in pins if p != "vsubs"):
        raise ValueError(f"{name}: CDL pins {own} do not match extracted pins {pins}")
    return re.sub(rf"^(\.SUBCKT[ \t]+{name}\b).*$", lambda m: f"{m[1]} {' '.join(pins)}",
                  text, count=1, flags=re.M | re.I)


def build_deck(cell, plan, dut_file, pins):
    node = {}
    for p in pins:
        if p == "VDD":
            node[p] = "vdd"
        elif p in ("VSS", "vsubs"):
            node[p] = "0"  # substrate/ground; the schematic has no vsubs pin
        elif p == plan.out:
            node[p] = "out"
        elif p in plan.inputs:
            node[p] = f"in_{p}"
        else:
            raise ValueError(f"unexpected pin {p} on {cell}{SUFFIX}")
    lines = [f".include {dut_file}", "Vdd vdd 0 0.7"]
    for p in plan.inputs:
        lines.append(f"Vin_{p} in_{p} 0 PWL({pwl(plan, p)})")
    lines.append(f"Xdut {' '.join(node[p] for p in pins)} {cell}{SUFFIX}")
    lines.append(f"Cl out 0 {LOAD_FF}f")
    return "\n".join(lines) + "\n"


def meas_cards(plan):
    cards = [
        {"name": f"chk_{i}", "spice": f".meas tran chk_{i} FIND v(out) AT={t}p",
         "limits": {"min": HIGH_MIN} if expected else {"max": LOW_MAX}}
        for i, (t, expected) in enumerate(plan.checks)
    ]
    edge = {"r": "RISE", "f": "FALL"}
    for name, pin, in_edge, t, out_edge in plan.delays:
        cards.append({
            "name": name + f"_{t}",
            "spice": f".meas tran {name}_{t} TRIG v(in_{pin}) VAL={HALF:g} "
            f"{edge[in_edge]}=1 TD={t}p TARG v(out) VAL={HALF:g} "
            f"{edge[out_edge]}=1 TD={t}p",
        })
    return cards


# The request names its models by bare file name, resolved beside req.json, so
# the committed file is byte for byte the one that ran; the runner copies the two
# files there for the duration of the run.
LIB_NAME, OSDI_NAME = "asap7_bsimcmg.lib", "bsimcmg.osdi"


def build_request(plan):
    return {
        "netlist": "tb.spice",
        "models": {"lib": LIB_NAME},
        "analysis": {"kind": "tran", "args": f"1p {plan.t_end}p"},
        "corners": {"process": ["tt"], "supply_v": {"vdd": [VDD]}, "temperature_c": [25]},
        "measurements": meas_cards(plan),
        "options": {"osdi_preload": [OSDI_NAME]},
    }


def write_testbench(outdir, cell, cdl_text, pins):
    """Write dut.spice, tb.spice and req.json into `outdir`; return the request."""
    plan = make_plan(cell)
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "dut.spice").write_text(schematic_dut(cdl_text, cell, pins))
    (outdir / "tb.spice").write_text(build_deck(cell, plan, "dut.spice", pins))
    req = outdir / "req.json"
    req.write_text(json.dumps(build_request(plan), indent=1) + "\n")
    return req
