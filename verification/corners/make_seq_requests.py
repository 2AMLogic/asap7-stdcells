"""Generate the `klt sim` corner-matrix requests for the sequential cells (T1 item 5).

DFFHQNx1 (positive-edge flop, QN = !captured D) and DHLx1 (latch, transparent
while CLK is high, Q = D, closes on the CLK falling edge). Every constant is
fixed by decision 0012 (and decision 0011 for the corner set, load, slew and the
90 ps delay budget); none is tuned per cell.

Testbench per cell: a prologue of functional cycles (capture checks and the
clock-to-output / D-to-output delays), then, for each data-to-active-edge offset
in -50..+50 ps (2.5 ps step), a rise trial, a steady cycle, a fall trial and a
steady cycle. The output level after each trial is a `.meas` card; the trials at
-SETUP_BUDGET and +HOLD_BUDGET carry limits (the graded setup/hold budget
checks), the others are recorded for the measured setup/hold reduction.

Negative control: the same generation with the cell's input transmission gate
tied off (nmos gate to VSS, pmos gate to VDD), found by connectivity to the D pin,
so data never enters (`<cell>_negctl`).

The request envelope is make_requests.sim_request(), shared with the
combinational half; this half passes timeout_s=1800 and the key order that
places `exclude` last, which is what the committed seq records were written
with.

Scan half (issue #411, decision 0018): `SDFHQNx1` (scan flop, QN = !(SE ? SI : D)
captured on CLK rising) gets one request per pin -- `SDFHQNx1` sweeps `D` with
SE = 0 and SI = !D, `SDFHQNx1_si` sweeps `SI` with SE = 1 and D = !SI, and
`SDFHQNx1_se` sweeps the `SE` edge with D = 1 and SI = 0 -- each with its own
setup/hold budget pair, and one negative control per data input
(`SDFHQNx1_negctl`, `SDFHQNx1_si_negctl`: the devices gated by that input tied
off, nmos gate to VSS and pmos gate to VDD, so it never reaches the mux).

usage: make_seq_requests.py <layout-dir> <hspice-card-dir> <bsimcmg.osdi> <workdir>
           [--single-corner tt] [cell ...]
   cell: DFFHQNx1 | DHLx1 | SDFHQNx1 (the last writes its three requests and
         two controls)
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bsimcmg_env as env  # noqa: E402
import make_requests as mr  # noqa: E402

# --- constants fixed by decision 0012 ---------------------------------------
PERIOD_PS = 300
HIGH_PS = 150
T0_PS = 300  # first clock rise
SETUP_BUDGET_PS = 45
HOLD_BUDGET_PS = 35
OFFSETS_PS = [x / 10 for x in range(-500, 501, 25)]  # -50 .. +50 in 2.5 ps
EARLY_PS = 100  # prologue data lead
BUDGET_S = mr.BUDGET_S  # 90 ps clock-to-output / D-to-output (decision 0011)
TIMEOUT_S = 1800  # per-corner sim timeout; the sequential testbenches are long

# --- constants fixed by decision 0018 (the scan flip-flop) --------------------
SCAN = "SDFHQNx1"
SCAN_DELAY_BUDGET_S = 165e-12  # CLK-to-QN budget (reference_scan_budget.py)
SCAN_BUDGETS_PS = {  # swept pin: (setup budget, hold budget)
    "D": (75, 10), "SI": (60, 15), "SE": (125, 25),
}
SCAN_OFFSETS_PS = [x / 10 for x in range(-1000, 501, 25)]  # -100 .. +50 in 2.5 ps (holds the 75 ps setup trial)
SE_OFFSETS_PS = [-130 + 5 * i for i in range(33)]  # -130 .. +30 in 5 ps (holds the 125 ps setup trial)
SCAN_PINS = {"D": "d", "SI": "si", "SE": "se"}  # swept pin -> its source node
SCAN_NODES = {"CLK": "clk", "D": "d", "SE": "se", "SI": "si", "VDD": "vdd", "VSS": "0", "QN": "o",
               "vsubs": "0"}
# request name: (swept pin, control file stem or None)
SCAN_REQUESTS = {
    "SDFHQNx1": ("D", None), "SDFHQNx1_si": ("SI", None), "SDFHQNx1_se": ("SE", None),
    "SDFHQNx1_negctl": ("D", "SDFHQNx1_negctl"),
    "SDFHQNx1_si_negctl": ("SI", "SDFHQNx1_si_negctl"),
}

CELLS = {  # name: (output pin, inverting, active edge, read delay after it (ps))
    "DFFHQNx1": ("QN", True, "rise", 200),
    "DHLx1": ("Q", False, "fall", 130),
}


def tag(offset_ps):
    t10 = int(round(offset_ps * 10))
    return f"{'m' if t10 < 0 else 'p'}{abs(t10):03d}"


def tie_off_input_tg(text, pin="D"):
    """Negative control: tie the gates of the devices whose channel touches `pin`."""
    out, n = [], 0
    for line in text.splitlines():
        t = line.split()
        if t and re.match(r"N_\d+$", t[0]) and len(t) >= 6 and pin in (t[1], t[3]):
            if t[5].startswith("nmos"):
                t[2] = "VSS"
            elif t[5].startswith("pmos"):
                t[2] = "VDD"
            else:
                raise AssertionError(line)
            n += 1
            line = " ".join(t)
        out.append(line)
    assert n >= 2, "input transmission gate not found"
    return "\n".join(out) + "\n"


def tie_off_gate(text, pin):
    """Negative control of the scan cell (decision 0018 item 6): the gates of every
    device whose gate is `pin` tied off, nmos to VSS and pmos to VDD, so the input
    never reaches the mux. The extracted cards are `N_<n> d g s ...` / `P_<n> ...`."""
    out, n = [], 0
    for line in text.splitlines():
        t = line.split()
        if t and re.match(r"[NP]_\d+$", t[0]) and len(t) >= 6 and t[2] == pin:
            t[2] = "VSS" if t[5].startswith("nmos") else "VDD"
            n += 1
            line = " ".join(t)
        out.append(line)
    assert n >= 2, "no device gated by " + pin
    return "\n".join(out) + "\n"


def build_scan(pin, ours, subckt_ports, include_stem):
    """The decision-0018 request of one scan-cell pin: the flop prologue and offset
    sweep of build(), with `pin` as the swept input and the other two inputs held so
    that a wrong selection cannot pass (SE = 0 / SI = !D for D, SE = 1 / D = !SI for
    SI, D = 1 / SI = 0 for SE). Returns (testbench, stimulus, measurements, tstop, trials)."""
    f = lambda ps: mr.fmt(ps * 1e-12)  # noqa: E731
    slew_ps = mr.SLEW_S * 1e12
    R = lambda j: T0_PS + j * PERIOD_PS  # noqa: E731
    Fl = lambda j: R(j) + HIGH_PS  # noqa: E731
    A = R  # the flop captures on the CLK rise
    read_ps = CELLS["DFFHQNx1"][3]  # the scan cell reads out like the flop it is drawn from
    setup_ps, hold_ps = SCAN_BUDGETS_PS[pin]
    offsets = SE_OFFSETS_PS if pin == "SE" else SCAN_OFFSETS_PS
    one = {"frac_of": mr.SUPPLY_KEY, "fraction": 1.0}
    tb = [
        f"* {SCAN} sequential corner testbench, swept pin {pin} (decision 0018); a predictive-model run, not a measured part.",
        f".include {include_stem}.osdi.spice",
        f"{mr.SUPPLY_KEY} vdd 0 DC 0.7",
        f"Xdut {' '.join(SCAN_NODES[p] for p in subckt_ports)} {ours}",
        f"Cload o 0 {mr.fmt(mr.LOAD_F)}",
        "Bolvl olvl 0 V='v(o)/v(vdd)'",
        "Bomid omid 0 V='v(o)-0.5*v(vdd)'",
        "Bclkmid clkmid 0 V='v(clk)-0.5*v(vdd)'",
        "Bdmid dmid 0 V='v(d)-0.5*v(vdd)'",
    ]
    events = {"d": [], "si": [], "se": []}  # (time ps, bit) after t = 0
    initial = {"d": 0, "si": 0, "se": 0}
    meas, trials = [], []
    inverting = True

    def lvl_limits(bit):  # captured bit -> level limit on the output node (QN = !bit)
        return {"min": mr.HIGH_FRAC} if not bit else {"max": mr.LOW_FRAC}

    def read(name, j, bit, limited=True):
        m = {"name": name, "unit": "VDD",
             "spice": f".meas tran {name} FIND v(olvl) AT={f(A(j) + slew_ps / 2 + read_ps)}"}
        if limited:
            m["limits"] = lvl_limits(bit)
        meas.append(m)

    def tpd(name, trig, tdir, tstart_ps, odir):
        td = f(tstart_ps - 10)
        meas.append({"name": name, "unit": "s", "limits": {"max": SCAN_DELAY_BUDGET_S},
                     "spice": (f".meas tran {name} TRIG v({trig}) VAL=0 {tdir}=1 TD={td} "
                               f"TARG v(omid) VAL=0 {odir}=1 TD={td}")})

    odir = lambda bit: "FALL" if bit else "RISE"  # QN = !bit  # noqa: E731
    # The pin under test moves; the other two inputs are held so that the unselected
    # input always carries the complement of what the swept edge selects.
    other = {"D": "si", "SI": "d"}.get(pin)
    initial["se"] = {"D": 0, "SI": 1, "SE": 1}[pin]
    if pin == "SE":  # D = 1 and SI = 0 throughout; SE 1 selects SI (bit 0), SE 0 selects D (bit 1)
        initial.update({"d": 1, "si": 0})
    else:  # the unselected input carries the complement of the swept one
        initial[other] = 1

    # --- prologue: capture 0, 1, 0 through the pin under test, 100 ps before each edge
    read("cap_p0", 0, 0)
    if pin == "SE":
        events["se"] += [(A(1) - EARLY_PS, 0), (A(2) - EARLY_PS, 1), (A(3) - EARLY_PS, 0)]
    else:
        for k, bit in ((1, 1), (2, 0)):
            events[SCAN_PINS[pin]].append((A(k) - EARLY_PS, bit))
            events[other].append((A(k) - EARLY_PS, 1 - bit))
    for k, bit in ((1, 1), (2, 0)):
        read(f"cap_p{k}", k, bit)
        tpd(f"tpd_cq_{k}", "clkmid", "RISE", R(k), odir(bit))
    j = 4 if pin == "SE" else 3  # the SE sweep starts from SE = 0 after one return cycle
    # --- sweep: the pin's edge at each offset; new_bit is the value it selects ----
    for off in offsets:
        for pol in ("r", "f"):
            at = A(j) + off
            if pin == "SE":
                new_se, new = (1, 0) if pol == "r" else (0, 1)
                events["se"].append((at, new_se))
            else:
                new = 1 if pol == "r" else 0
                events[SCAN_PINS[pin]].append((at, new))
                events[other].append((at, 1 - new))
            name = f"sw{pol}_{tag(off)}"
            lim = None
            if off == -setup_ps:
                lim = new  # must capture the newly selected value
            elif off == hold_ps:
                lim = 1 - new  # must keep the old one
            read(name, j, lim if lim is not None else 0, limited=lim is not None)
            trials.append({"name": name, "pol": pol, "offset_ps": off, "new_bit": new, "cycle": j})
            j += 2  # trial cycle + steady cycle
    last = j - 1
    tstop_ps = A(last) + slew_ps / 2 + read_ps + 100
    clk_events = []
    for k in range(last + 1):
        clk_events += [{"t_s": R(k) * 1e-12, "level": one}, {"t_s": Fl(k) * 1e-12, "level": 0.0}]
    stim = [{"source": "vclk", "node": "clk", "ref": "0", "initial": 0.0,
             "rise_s": mr.SLEW_S, "fall_s": mr.SLEW_S, "events": clk_events}]
    for p in ("d", "si", "se"):
        ev = [{"t_s": t * 1e-12, "level": one if b else 0.0} for t, b in sorted(events[p])]
        if not ev:  # a held input: klt wants a non-empty event list, so restate its level at t = 0
            ev = [{"t_s": 0.0, "level": one if initial[p] else 0.0}]
        stim.append({"source": "v" + p, "node": p, "ref": "0", "initial": float(initial[p]),
                     "rise_s": mr.SLEW_S, "fall_s": mr.SLEW_S, "events": ev})
    return "\n".join(tb) + "\n", stim, meas, tstop_ps * 1e-12, trials


def write_scan(layout, cards, osdi, work, single, only):
    """The decision-0018 requests of SDFHQNx1: one per pin plus one control per data input."""
    mr.write_model_lib(cards, work)
    ours = f"{SCAN}_A7S_75t_R"
    adapted = env.extract_adapted(layout / f"{ours}.gds", ours, work / f"{SCAN}.spice")
    (work / f"{SCAN}.osdi.spice").write_text(adapted)
    for name, ctl in (("SDFHQNx1_negctl", "D"), ("SDFHQNx1_si_negctl", "SI")):
        (work / f"{name}.osdi.spice").write_text(tie_off_gate(adapted, ctl))
    ports = env.subckt_pins(adapted, ours)[1]
    for name in only or list(SCAN_REQUESTS):
        pin, ctl = SCAN_REQUESTS[name]
        tb, stim, meas, tstop, trials = build_scan(pin, ours, ports, ctl or SCAN)
        (work / f"{name}.tb.spice").write_text(tb)
        req = mr.sim_request(name, meas, stim, tstop, osdi, TIMEOUT_S, single, exclude_last=True)
        (work / f"{name}.request.json").write_text(json.dumps(req, indent=1) + "\n")
        limited = [m["name"] for m in meas if m["name"].startswith("sw") and "limits" in m]
        assert len(limited) == 4, f"{name}: the budget trials are not all inside the swept range ({limited})"
        (work / f"{name}.trials.json").write_text(json.dumps(
            {"inverting": True, "setup_budget_ps": SCAN_BUDGETS_PS[pin][0],
             "hold_budget_ps": SCAN_BUDGETS_PS[pin][1], "trials": trials}, indent=1) + "\n")
        print(f"wrote {work / (name + '.request.json')} ({len(meas)} measurements)")


def build(base, out_pin, inverting, active, read_ps, ours, subckt_ports, negctl):
    """Return (testbench text, stimulus signals, measurements, tstop_s, trials)."""
    f = lambda ps: mr.fmt(ps * 1e-12)  # noqa: E731
    slew_ps = mr.SLEW_S * 1e12
    R = lambda j: T0_PS + j * PERIOD_PS  # clock rise start of cycle j  # noqa: E731
    Fl = lambda j: R(j) + HIGH_PS  # clock fall start  # noqa: E731
    A = R if active == "rise" else Fl  # active-edge start
    nodes = {"CLK": "clk", "D": "d", out_pin: "o", "VDD": "vdd", "VSS": "0", "vsubs": "0"}
    inst = " ".join(nodes[p] for p in subckt_ports)
    tb = [
        f"* {base} sequential corner testbench (decision 0012); a predictive-model run, not a measured part.",
        f".include {base}{'_negctl' if negctl else ''}.osdi.spice",
        f"{mr.SUPPLY_KEY} vdd 0 DC 0.7",
        f"Xdut {inst} {ours}",
        f"Cload o 0 {mr.fmt(mr.LOAD_F)}",
        "Bolvl olvl 0 V='v(o)/v(vdd)'",
        "Bomid omid 0 V='v(o)-0.5*v(vdd)'",
        "Bclkmid clkmid 0 V='v(clk)-0.5*v(vdd)'",
        "Bdmid dmid 0 V='v(d)-0.5*v(vdd)'",
    ]
    one = {"frac_of": mr.SUPPLY_KEY, "fraction": 1.0}
    d_events, meas, trials = [], [], []

    def lvl_limits(bit):  # captured bit -> level limit on the output node
        high = (not bit) if inverting else bool(bit)
        return {"min": mr.HIGH_FRAC} if high else {"max": mr.LOW_FRAC}

    def read(name, j, bit, limited=True):
        m = {"name": name, "unit": "VDD",
             "spice": f".meas tran {name} FIND v(olvl) AT={f(A(j) + slew_ps / 2 + read_ps)}"}
        if limited:
            m["limits"] = lvl_limits(bit)
        meas.append(m)

    def tpd(name, trig, tdir, tstart_ps, odir):
        td = f(tstart_ps - 10)
        meas.append({"name": name, "unit": "s", "limits": {"max": BUDGET_S},
                     "spice": (f".meas tran {name} TRIG v({trig}) VAL=0 {tdir}=1 TD={td} "
                               f"TARG v(omid) VAL=0 {odir}=1 TD={td}")})

    odir = lambda bit: "FALL" if (inverting and bit) or (not inverting and not bit) else "RISE"  # noqa: E731
    # --- prologue -----------------------------------------------------------
    read("cap_p0", 0, 0)
    if base == "DFFHQNx1":
        d_events += [(A(1) - EARLY_PS, 1), (A(2) - EARLY_PS, 0)]
        for k, bit in ((1, 1), (2, 0)):
            read(f"cap_p{k}", k, bit)
            tpd(f"tpd_cq_{k}", "clkmid", "RISE", R(k), odir(bit))
        j = 3
    else:
        d_events += [(R(1) + 10, 1), (R(2) + 10, 0), (R(3) - EARLY_PS, 1), (R(4) - EARLY_PS, 0)]
        for k, bit in ((1, 1), (2, 0)):
            read(f"cap_p{k}", k, bit)
            tpd(f"tpd_dq_{k}", "dmid", "RISE" if bit else "FALL", R(k) + 10, odir(bit))
        for k, bit in ((3, 1), (4, 0)):
            read(f"cap_p{k}", k, bit)
            tpd(f"tpd_cq_{k}", "clkmid", "RISE", R(k), odir(bit))
        j = 5
    # --- sweep --------------------------------------------------------------
    for d in OFFSETS_PS:
        for pol, new in (("r", 1), ("f", 0)):
            at = A(j) + d  # D edge start = active-edge start + offset (equal slews)
            d_events.append((at, new))
            name = f"sw{pol}_{tag(d)}"
            lim = None
            if d == -SETUP_BUDGET_PS:
                lim = new  # must capture the new value
            elif d == HOLD_BUDGET_PS:
                lim = 1 - new  # must keep the old value
            read(name, j, lim if lim is not None else 0, limited=lim is not None)
            trials.append({"name": name, "pol": pol, "offset_ps": d, "new_bit": new, "cycle": j})
            j += 2  # trial cycle + steady cycle
    last = j - 1
    tstop_ps = A(last) + slew_ps / 2 + read_ps + 100
    clk_events = []
    for k in range(last + 1):
        clk_events += [{"t_s": R(k) * 1e-12, "level": one}, {"t_s": Fl(k) * 1e-12, "level": 0.0}]
    stim = [
        {"source": "vclk", "node": "clk", "ref": "0", "initial": 0.0,
         "rise_s": mr.SLEW_S, "fall_s": mr.SLEW_S, "events": clk_events},
        {"source": "vd", "node": "d", "ref": "0", "initial": 0.0,
         "rise_s": mr.SLEW_S, "fall_s": mr.SLEW_S,
         "events": [{"t_s": t * 1e-12, "level": one if b else 0.0} for t, b in d_events]},
    ]
    return "\n".join(tb) + "\n", stim, meas, tstop_ps * 1e-12, trials


def main(argv):
    single = mr.pop_single_corner(argv)
    layout, cards, osdi, work = argv[:4]
    only = argv[4:]
    layout, cards, work = Path(layout), Path(cards), Path(work)
    work.mkdir(parents=True, exist_ok=True)
    if SCAN in only:
        write_scan(layout, cards, osdi, work, single,
                   [n for n in only if n in SCAN_REQUESTS and n != SCAN])
        only = [n for n in only if n in CELLS]
        if not only:
            return
    mr.write_model_lib(cards, work)
    for base in only or list(CELLS):
        out_pin, inverting, active, read_ps = CELLS[base]
        ours = f"{base}_A7S_75t_R"
        adapted = env.extract_adapted(layout / f"{ours}.gds", ours, work / f"{base}.spice")
        for negctl, text in ((False, adapted), (True, tie_off_input_tg(adapted))):
            name = f"{base}_negctl" if negctl else base
            (work / f"{name}.osdi.spice").write_text(text)
            ports = env.subckt_pins(text, ours)[1]
            tb, stim, meas, tstop, trials = build(base, out_pin, inverting, active, read_ps,
                                                  ours, ports, negctl)
            (work / f"{name}.tb.spice").write_text(tb)
            req = mr.sim_request(name, meas, stim, tstop, osdi, TIMEOUT_S, single,
                                 exclude_last=True)
            (work / f"{name}.request.json").write_text(json.dumps(req, indent=1) + "\n")
            (work / f"{name}.trials.json").write_text(json.dumps(
                {"inverting": inverting, "setup_budget_ps": SETUP_BUDGET_PS,
                 "hold_budget_ps": HOLD_BUDGET_PS, "trials": trials}, indent=1) + "\n")
            print(f"wrote {work / (name + '.request.json')} ({len(meas)} measurements)")


if __name__ == "__main__":
    main(sys.argv[1:])
