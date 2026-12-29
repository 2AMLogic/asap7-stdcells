"""Generate the per-cell `klt sim` corner-matrix requests (T1 item 5, combinational).

For each combinational cell (and the two tie cells) this extracts the drawn GDS
with `klt extract --deck asap7`, adapts the netlist and the TT/FF/SS model cards
with klayout_tools.asap7_bsimcmg, ties each pmos body to VDD (stand-in for the
separate TAP cell), wraps the cell in a testbench and writes one request JSON.
The netlist and model-card preparation is the one every SPICE generator shares
(verification/bsimcmg_env.py). Decision 0011 fixes every constant below (corner
set, load, input transition, step length, logic thresholds, delay budget); none
is tuned per cell.

Testbench: the inputs walk an Eulerian circuit of the directed n-cube, so every
single-input transition from every input vector happens exactly once. After each
step, `lvl_<k>` is Y / VDD at the end of the step (graded against the truth
table) and, when Y is expected to change, `tpd_<k>` is the input-50% to
Y-50% delay (graded against the budget). The levels and 50% thresholds are
behavioural-source node voltages (Y/VDD, Y-VDD/2) of the corner's own supply, so
one request carries all three corners.

Negative controls: the same generation for INVx1, twice.
  `INVx1_negctl`: the nmos gate cut from the input, so Y falls only through
  leakage and gmin on the floating gate node (slowly, not never); the sweep must
  flag the A=1 level (`lvl_001`) as fail.
  `INVx1_slow`: an odd chain of the drawn INVx1 between A and Y. It is still an
  inverter, so every level is right, but its delay is a dead time of several
  stage delays with sharp edges; the sweep must flag a `tpd_*` against the delay
  budget while all `lvl_*` pass. (A single-pole slow edge cannot do this: it
  would have to settle below 0.10 VDD inside one 250 ps step and still cross
  50% after 90 ps.) Step, load and budget are not changed for the control.

Run with the klt tool's Python (it carries klayout_tools).

The request envelope itself is `sim_request()` below and the model library is
`write_model_lib()`, both shared with the sequential half (make_seq_requests.py,
decision 0012) the way liberty_budget.py is shared by the two budget scripts;
only `timeout_s` and the `exclude` key position differ between the halves.

usage: make_requests.py <layout-dir> <hspice-card-dir> <bsimcmg.osdi> <workdir>
           [--single-corner tt] [cell ...]
"""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "design"))
import a7s_logic  # noqa: E402
import bsimcmg_env as env  # noqa: E402

# klayout_tools is imported inside bsimcmg_env's functions, so the pure parts
# (euler_walk, build) can be self-tested without the klt tool's Python.

# --- constants fixed by decision 0011 --------------------------------------
CORNERS = [  # (process section, VDD volts, temperature C)
    ("tt", 0.70, 25),
    ("ff", 0.77, 0),
    ("ss", 0.63, 100),
]
# Output load: decision 0011's 1.44 fF (a shipped load-grid point), or the
# A7S_LOAD_F override (farads) for a recorded matched-load comparison
# (issue #409: the x2/x4 drive cells against their x1 counterparts). The
# drivers never set it; the 2026-11-07 and seq-2026-11-08 records ran at 1.44 fF.
LOAD_F = 1.44e-15
SLEW_S = 10e-12  # input transition, 0 -> 100% of the ramp
STEP_S = 250e-12  # one input vector held this long
SETTLE_S = 500e-12  # initial settle before the first transition
LOW_FRAC, HIGH_FRAC = 0.10, 0.90  # logic levels, fraction of VDD
BUDGET_S = 90e-12  # delay budget, see decision 0011 and reference_budget.py
SUPPLY_KEY = "vsup"  # the supply source element (klt alters it per corner)
TIMEOUT_S = 600  # per-corner sim timeout for the combinational cells

CELLS = a7s_logic.CELLS  # name: (inputs, output, function of the input dict)
NEGCTL_CELL = "INVx1"
# Timing control: stages of the chain (odd, so the chain inverts). A chained
# stage sees only the next stage's gate, so it is ~2.4 ps (FF) to ~4.4 ps (SS),
# far below the loaded single cell. Local single-corner probes (15 stages: SS
# 71 ps, FF 38 ps; 39 stages: SS 172, TT 120, FF 93 ps) put 43 stages over the
# 90 ps budget at every corner, with the SS delay (~190 ps) still inside the
# 240 ps the level check waits. The fleet record is the evidence.
SLOW_STAGES = 43


def disconnect_nmos_gate(text):
    """Negative control: cut the nmos gate from the input.

    The nmos gate is rewired to a new internal node `NCgate` that nothing
    drives, so the pull-down never turns on: Y falls only slowly, through
    leakage and gmin on that floating node, so the A=1 truth table row must
    fail the 0.10 VDD level at the end of its step.
    """
    out, n = re.subn(
        r"^(N_\S+ \S+ )\S+( \S+ \S+ nmos_rvt)", r"\1NCgate\2", text, flags=re.M
    )
    assert n >= 1, "no nmos instance found to break"
    return out


def chain_subckt(name, cell, ports, a_port, y_port, stages):
    """Subcircuit `name`, same ports as `cell`: `stages` copies of it in series.

    Stage i's `a_port` is the previous stage's `y_port` (the first is the chain
    input, the last drives the chain output); every other port is shared. An odd
    `stages` keeps the chain an inverter.
    """
    assert stages % 2 == 1, "chain must be odd to stay an inverter"
    assert a_port in ports and y_port in ports
    lines = [f".SUBCKT {name} {' '.join(ports)}"]
    for i in range(stages):
        prev = a_port if i == 0 else f"c{i}"
        nxt = y_port if i == stages - 1 else f"c{i + 1}"
        conn = {a_port: prev, y_port: nxt}
        lines.append(f"Xs{i} " + " ".join(conn.get(p, p) for p in ports) + f" {cell}")
    lines.append(".ENDS")
    return "\n".join(lines) + "\n"


def euler_walk(n):
    """Closed walk using every directed edge of the n-cube exactly once.

    Hierholzer on the digraph v -> v ^ (1 << i); deterministic (lowest bit first).
    Returns the vertex list starting and ending at 0; step k flips the bit
    walk[k] ^ walk[k+1].
    """
    nxt = {v: list(range(n)) for v in range(1 << n)}
    stack, path = [0], []
    while stack:
        v = stack[-1]
        if nxt[v]:
            stack.append(v ^ (1 << nxt[v].pop(0)))
        else:
            path.append(stack.pop())
    return path[::-1]


def fmt(x):
    return f"{x:.6e}"


def build(base, inputs, out, func, ours, subckt_ports, suffix="", load_f=LOAD_F):
    """Return (testbench text, stimulus block, measurements list)."""
    n = len(inputs)
    walk = euler_walk(n) if n else [0]
    nodes = {p: ("0" if p in ("VSS", "vsubs") else p.lower() if p != "VDD" else "vdd")
             for p in subckt_ports}
    nodes.update({p: f"in_{p.lower()}" for p in inputs})
    nodes[out] = "y"
    inst = " ".join(nodes[p] for p in subckt_ports)
    tb = [
        f"* {base} corner testbench (decision 0011); a predictive-model run, not a measured part.",
        f".include {base}{suffix}.osdi.spice",
        f"{SUPPLY_KEY} vdd 0 DC 0.7",
        f"Xdut {inst} {ours}",
        f"Cload y 0 {fmt(load_f)}",
        # Supply-relative views as node voltages: ngspice allows at most 99
        # par() calls per input file, which the 4-input cells exceed.
        "Bylvl ylvl 0 V='v(y)/v(vdd)'",
        "Bymid ymid 0 V='v(y)-0.5*v(vdd)'",
    ] + [f"Bimid_{p.lower()} imid_{p.lower()} 0 V='v(in_{p.lower()})-0.5*v(vdd)'" for p in inputs]
    stim, meas = [], []
    vec = {p: bool((walk[0] >> i) & 1) for i, p in enumerate(inputs)}
    events = {p: [] for p in inputs}
    # step k (k = 1..len(walk)-1) starts at t_k; step 0 is the initial vector.
    t = lambda k: SETTLE_S + (k - 1) * STEP_S  # noqa: E731  start of step k's edge
    exp = [func(vec)]
    arcs = []
    for k in range(1, len(walk)):
        i = (walk[k - 1] ^ walk[k]).bit_length() - 1
        pin = inputs[i]
        vec[pin] = not vec[pin]
        events[pin].append({"t_s": t(k), "level": ({"frac_of": SUPPLY_KEY, "fraction": 1.0}
                                                   if vec[pin] else 0.0)})
        exp.append(func(vec))
        arcs.append((k, pin, vec[pin], exp[k] != exp[k - 1]))
    for p in inputs:
        stim.append({"source": f"V{p.lower()}", "node": f"in_{p.lower()}", "ref": "0",
                     "initial": ({"frac_of": SUPPLY_KEY, "fraction": 1.0}
                                 if (walk[0] >> inputs.index(p)) & 1 else 0.0),
                     "rise_s": SLEW_S, "fall_s": SLEW_S, "events": events[p]})

    def level_card(name, at, expected):
        lim = {"min": HIGH_FRAC} if expected else {"max": LOW_FRAC}
        meas.append({"name": name, "unit": "VDD", "limits": lim,
                     "spice": f".meas tran {name} FIND v(ylvl) AT={fmt(at)}"})

    last = max(len(walk) - 1, 0)
    if n:
        level_card("lvl_000", SETTLE_S - 10e-12, exp[0])
    else:  # tie cell: no stimulus; one level at 100 ps
        level_card("lvl_000", 100e-12, exp[0])
    for k, pin, rising, toggles in arcs:
        level_card(f"lvl_{k:03d}", t(k) + STEP_S - 10e-12, exp[k])
        if toggles:
            ydir = "RISE" if exp[k] else "FALL"
            idir = "RISE" if rising else "FALL"
            td = fmt(t(k) - 1e-12)
            meas.append({
                "name": f"tpd_{k:03d}", "unit": "s", "limits": {"max": BUDGET_S},
                "spice": (f".meas tran tpd_{k:03d} TRIG v(imid_{pin.lower()}) "
                          f"VAL=0 {idir}=1 TD={td} TARG v(ymid) VAL=0 {ydir}=1 TD={td}"),
            })
    tstop = (SETTLE_S + last * STEP_S) if n else 200e-12
    return "\n".join(tb) + "\n", stim, meas, tstop, arcs, exp


def exclude_rules():
    """The corner axes cross (3 x 3 x 3); keep only the three named PVT points."""
    keep = {(p, v, t) for p, v, t in CORNERS}
    rules = []
    for p, _, _ in CORNERS:
        for v in (c[1] for c in CORNERS):
            for t in (c[2] for c in CORNERS):
                if (p, v, t) not in keep:
                    rules.append({"process": p, "supply_v": {SUPPLY_KEY: v}, "temperature_c": t})
    return rules


def pop_single_corner(argv):
    """Pop `--single-corner <process>` out of `argv`; return the process or None.

    A debug affordance of both halves of item 5: narrow the matrix to one PVT
    point for a local probe. Neither run.sh nor run_seq.sh passes it, so no
    recorded sweep is narrowed.
    """
    if "--single-corner" not in argv:
        return None
    i = argv.index("--single-corner")
    if i + 1 >= len(argv):
        raise SystemExit("--single-corner needs a process section")
    single = argv[i + 1]
    known = [p for p, _, _ in CORNERS]
    if single not in known:
        raise SystemExit(f"--single-corner {single}: not one of {known}")
    del argv[i : i + 2]
    return single


def sim_request(tag, meas, stim, tstop, osdi, timeout_s, single=None, exclude_last=False):
    """The item-5 `klt sim` corner-matrix request document, for either half.

    One envelope for both halves of item 5: make_requests (combinational,
    decision 0011, `timeout_s=600`) and make_seq_requests (sequential, decision
    0012, `timeout_s=1800`). Every other value is fixed by decision 0011 and is
    not tuned per cell or per class.

    `stim` empty (a tie cell) drops `stimulus`. `single` narrows `corners` to
    that one process section and drops `exclude`, since there is then nothing
    to exclude. `exclude_last` puts `exclude` after `options` instead of
    between `corners` and `analysis`: the two committed record families were
    written with the two key orders, and both must keep reproducing.
    """
    corners = CORNERS if not single else [c for c in CORNERS if c[0] == single]
    req = {
        "netlist": f"{tag}.tb.spice",
        "engine": "ngspice",
        "models": {"lib": "asap7_bsimcmg.lib"},
        "corners": {
            "process": [p for p, _, _ in corners],
            "supply_v": {SUPPLY_KEY: sorted({v for _, v, _ in corners})},
            "temperature_c": sorted({t for _, _, t in corners}),
        },
        "exclude": None if single else exclude_rules(),
        "analysis": {"kind": "tran", "args": f"1p {fmt(tstop)}"},
        "stimulus": {"signals": stim} if stim else None,
        "measurements": meas,
        "options": {
            "osdi_preload": [str(osdi)],
            "stage_model_inputs": True,
            "timeout_s": timeout_s,
            "ngspice_init": ["set measureprec=9"],
        },
    }
    if exclude_last and req["exclude"] is not None:
        req["exclude"] = req.pop("exclude")  # re-insert at the end (dicts keep order)
    return {k: v for k, v in req.items() if v is not None}


def write_model_lib(cards, work):
    """Write the sweep's asap7_bsimcmg.lib into `work`: every CORNERS process, adapted.

    `cards` is the pinned `asap7/base/spice/hspice` directory (`7nm_<PROC>_160803.pm`
    per process). Shared with the sequential half like sim_request, so the
    library the two committed record families ran against cannot drift apart.
    """
    procs = [p for p, _, _ in CORNERS]
    env.write_corner_lib({p: Path(cards) / f"7nm_{p.upper()}_160803.pm" for p in procs},
                         Path(work) / "asap7_bsimcmg.lib")


def main(argv):
    load_f = float(os.environ.get("A7S_LOAD_F", LOAD_F))
    single = pop_single_corner(argv)
    layout, cards, osdi, work = argv[:4]
    only = argv[4:]
    layout, cards, work = Path(layout), Path(cards), Path(work)
    work.mkdir(parents=True, exist_ok=True)
    write_model_lib(cards, work)
    for base in only or list(CELLS):
        inputs, out, func = CELLS[base]
        ours = f"{base}_A7S_75t_R"
        adapted = env.extract_adapted(layout / f"{ours}.gds", ours, work / f"{base}.spice")
        variants = [("", adapted, ours)]
        if base == NEGCTL_CELL:
            variants.append(("_negctl", disconnect_nmos_gate(adapted), ours))
            subckt_ports = env.subckt_pins(adapted, ours)[1]
            slow = f"{base}_slow_A7S_75t_R"
            variants.append(("_slow", adapted + chain_subckt(
                slow, ours, subckt_ports, inputs[0], out, SLOW_STAGES), slow))
        for suffix, text, top in variants:
            tag = f"{base}{suffix}"
            (work / f"{tag}.osdi.spice").write_text(text)
            ports = env.subckt_pins(text, top)[1]
            tb, stim, meas, tstop, arcs, exp = build(base, inputs, out, func, top, ports, suffix, load_f)
            (work / f"{tag}.tb.spice").write_text(tb)
            req = sim_request(tag, meas, stim, tstop, osdi, TIMEOUT_S, single)
            (work / f"{tag}.request.json").write_text(json.dumps(req, indent=1) + "\n")
            print(f"wrote {work / (tag + '.request.json')} ({len(meas)} measurements)")


if __name__ == "__main__":
    main(sys.argv[1:])
