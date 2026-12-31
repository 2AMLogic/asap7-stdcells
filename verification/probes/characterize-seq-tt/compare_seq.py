"""Tabulate the characterize-seq-tt probe's arcs against the two comparison
points of issue #412: the shipped asap7sc7p5t RVT TT Liberty (comparison
only) and the decision-0012 `klt sim` sweep (verification/corners/records/
seq-2026-11-08) at its own stimulus point.

The probe .lib is in ns/pF with klt's default 20/80 slew thresholds; the
shipped library is ps/fF at 10/90. Every probe slew index that is also a
shipped index (10/20/40 ps) is looked up directly, no interpolation; the
0.006 ns row (a 10 ps 0-to-100 % ramp, decision 0012's edge) has no shipped
point and reads `n/a` there. Units are normalised here. For the shipped cell
only the unconditioned `timing` group per related pin is used (the
`when`-qualified groups are state-dependent power splits).

The decision-0012 point is 1.44 fF and 10 ps 0-to-100 % edges on clock and
data, read 50 % to 50 %: the probe's 0.006 ns / 1.44 fF point is the same
stimulus. Decision 0012's delay names map one to one onto the probe's output
edges: the flop captures 1 then 0 (`tpd_cq_1` = QN falling, `tpd_cq_2` = QN
rising); the latch is checked transparent for a rise and a fall (`tpd_dq_1`,
`tpd_dq_2`) and opened with the data already set (`tpd_cq_3` = Q rising,
`tpd_cq_4` = Q falling).

This is a comparison table, not a pass/fail check. The tolerance the record
states for the two-method point is printed beside each difference.

Setup and hold: `--constraints` tabulates what `klt characterize` itself
emitted (0.10.15, issue #442). With klt 0.10.0 the tool emits none (its constraint decks fail on
the recovered operating-point homotopy note), so the third table puts the
tool's own bisection -- driven by hand past that grading, `bisect_by_hand.py`
-- beside the sweep's measured setup and hold at the same 10 ps / 10 ps
stimulus. The tolerance there is one step of the sweep's offset grid, 2.5 ps
(the by-hand bisection's own step is 3 ns / 2^11 = 1.46 ps), and the two
definitions differ (a 10 % clock-to-output delay degradation against the
sweep's captured level within 0.10/0.90 of VDD), so a difference of about a
step is the agreement to expect.

usage: compare_seq.py <cell> <probe.lib> <shipped.lib> <klt-sim-report.json>
       <bisect.json|-> <klt-sim-summary.json> <out.md> [<klt-version>]
       compare_seq.py --constraints <cell> <variant> <report.json> <probe.lib>
       <shipped.lib> <klt-sim-summary.json> <out.md>
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "corners"))
from liberty_budget import block, cell_body, decode_table

CONSTRAINT_MODE = sys.argv[1:2] == ["--constraints"]
if CONSTRAINT_MODE:
    cell, variant, report_path, ours_path, ref_path, summary_path, out_path = sys.argv[2:9]
else:
    (cell, ours_path, ref_path, sim_path, bisect_path, summary_path, out_path
     ) = sys.argv[1:8]
    klt_version = sys.argv[8] if len(sys.argv) > 8 else "0.10.0"
FULL = f"{cell}_ASAP7_75t_R"
TABLES = ["cell_rise", "cell_fall", "rise_transition", "fall_transition"]
CONSTRAINTS = ["rise_constraint", "fall_constraint"]  # shipped setup/hold only
TOL_PS = 0.5  # two-method tolerance at the decision-0012 point (record)
TOL_CONSTRAINT_PS = 2.5  # one step of the 0012 sweep's offset grid
POINT_NS, POINT_PF = 0.006, 0.00144  # 10 ps ramp at 20/80, 1.44 fF
# the same point as the parsed probe table's key (ps, fF)
POINT = (round(POINT_NS * 1000, 4), round(POINT_PF * 1000, 5))

# decision-0012 measurement -> (related pin, probe table)
SIM_POINTS = {
    "DFFHQNx1": {"tpd_cq_1": ("CLK", "cell_fall"), "tpd_cq_2": ("CLK", "cell_rise")},
    "DHLx1": {"tpd_cq_3": ("CLK", "cell_rise"), "tpd_cq_4": ("CLK", "cell_fall"),
              "tpd_dq_1": ("D", "cell_rise"), "tpd_dq_2": ("D", "cell_fall")},
}


def parse(path, scale_t, scale_c):
    """{(related_pin, timing_type, table): {(slew, load): value}} in ps / fF."""
    out = {}
    body = cell_body(Path(path).read_text().replace("\\\n", " "), cell)
    for m in re.finditer(r"\btiming\s*\(\s*\)", body):
        t = block(body, m.start())
        if re.search(r"\bwhen\s*:", t):
            continue
        rp = re.search(r'related_pin\s*:\s*"?(\w+)"?', t).group(1)
        tt = re.search(r'timing_type\s*:\s*"?(\w+)"?', t)
        tt = tt.group(1) if tt else "combinational"
        for name in TABLES + CONSTRAINTS:
            table = decode_table(t, name)
            if table is None or (rp, tt, name) in out:
                continue
            slews, loads, rows = table
            out[(rp, tt, name)] = {
                (round(s * scale_t, 4), round(c * scale_c, 5)): v * scale_t
                for s, row in zip(slews, rows) for c, v in zip(loads, row)
            }
    return out


def sim_tt(path):
    """{measurement name: value in ps} at the TT corner of the 0012 report."""
    report = json.loads(Path(path).read_text())
    corner = next(c for c in report["corners"] if c["corner_id"] == "tt/0.700V/25C")
    return {m["name"]: m["value"] * 1e12 for m in corner["measurements"]
            if m.get("value") is not None}


def sweep_values():
    """The 0012 sweep's measured TT setup/hold, {"r"|"f": {"setup_ps", ...}}."""
    summary = json.loads(Path(summary_path).read_text())
    return next(c for c in summary["cells"][cell]["corners"]
                if c["corner"] == "tt/0.700V/25C")["sweep"]


def constraint_tables():
    """`--constraints`: setup/hold `klt characterize` itself emitted."""
    report = json.loads(Path(report_path).read_text())
    ref = parse(ref_path, 1.0, 1.0)
    lib = parse(ours_path, 1000.0, 1000.0)
    sweep = sweep_values()
    version = report["provenance"]["klt_version"]
    active = "rising" if cell == "DFFHQNx1" else "falling"
    (result,) = report["cells"]
    entries = sorted(result["constraints"],
                     key=lambda e: (e["kind"] != "setup", e["data_edge"] != "rise"))
    lines = [
        f"# {variant}: setup and hold emitted by `klt characterize` {version} (ps)",
        "",
        f"D against the {active} edge of CLK, TT 0.70 V 25 C, load 1.44 fF. Values are",
        "the tool's own, from the request's report and `.lib`. A probe, not a",
        "characterization of record.",
        "",
        "## Decision-0012 point: 10 ps 0-to-100 % ramp on D and CLK, 1.44 fF",
        "",
        "Index 0.006 ns at 20/80 on both axes. Compared with the decision-0012",
        "`klt sim` sweep (`verification/corners/records/seq-2026-11-08`, 2.5 ps",
        f"offset grid). Stated absolute tolerance: {TOL_CONSTRAINT_PS:g} ps, one sweep step. The",
        "definitions differ: `klt characterize` passes a probe whose clock-to-output",
        f"delay is within {entries[0]['degradation'] * 100:g} % of its reference (bisection to "
        f"{entries[0]['tolerance_ns'] * 1000:g} ps), the sweep reads",
        "the captured level within 0.10/0.90 of VDD. The shipped value (asap7sc7p5t",
        "RVT TT, 10/90 slew thresholds, the publisher's own driver and constraint",
        "criterion) is context only.",
        "",
        "| kind | data edge | characterize | 0012 sweep | delta | within tol | shipped 10/10 ps |",
        "|---|---|---|---|---|---|---|",
    ]
    grid_lines = [
        "",
        "## Every emitted index, with the shipped value where its index exists",
        "",
        "Data slew is Liberty's `constrained_pin_transition`, clock slew its",
        "`related_pin_transition`. The probe's slew indices are measured 20/80",
        "and the shipped library's 10/90, so equal indices are not equal edges;",
        "the 6 ps index (0.006 ns) has no shipped point.",
        "",
        "| kind | data edge | data slew | clock slew | characterize | shipped |",
        "|---|---|---|---|---|---|",
    ]
    for e in entries:
        kind, edge = e["kind"], e["data_edge"]
        key = (e["related_pin"], e["timing_type"], edge + "_constraint")
        table, shipped = lib[key], ref.get(key) or {}
        ours_v = table[(6.0, 6.0)]
        # the .lib and the report must be the same result
        if abs(ours_v - e["constraint"]["values"][0][0] * 1000) > 1e-3:
            raise SystemExit(f"{variant}: .lib and report disagree on {kind} {edge}")
        sim_v = sweep[edge[0]][kind + "_ps"]
        diff = ours_v - sim_v
        rv = shipped.get((10.0, 10.0))
        rs = f"{rv:.2f}" if rv is not None else "n/a"
        lines.append(f"| {kind} | {edge} | {ours_v:.3f} | {sim_v:.1f} | {diff:+.3f} | "
                     f"{'yes' if abs(diff) <= TOL_CONSTRAINT_PS else 'no'} | {rs} |")
        for (data, clock), v in sorted(table.items()):
            rv = shipped.get((data, clock))
            rs = f"{rv:.2f}" if rv is not None else "n/a"
            grid_lines.append(f"| {kind} | {edge} | {data:g} | {clock:g} | {v:.3f} | {rs} |")
    Path(out_path).write_text("\n".join(lines + grid_lines) + "\n")
    print(f"wrote {out_path}")


if CONSTRAINT_MODE:
    constraint_tables()
    sys.exit(0)

ours = parse(ours_path, 1000.0, 1000.0)  # ns->ps, pF->fF
ref = parse(ref_path, 1.0, 1.0)  # shipped lib is already ps / fF
sim = sim_tt(sim_path)
types = sorted({k[1] for k in ours})

lines = [
    f"# {FULL}: probe vs shipped asap7sc7p5t RVT TT (ps; slew in ps, load in fF)",
    "",
    f"Probe = `klt characterize` {klt_version} on this repo's drawn cell (`-clock`",
    "request: clock-to-output arcs only), TT 0.70 V 25 C, BSIM-CMG OSDI,",
    "default 20/80 slew thresholds. Shipped = asap7sc7p5t RVT TT NLDM Liberty",
    "(SEQ library), 10/90 thresholds. Index values coincide at 10/20/40 ps;",
    "the 0.006 ps row is a 10 ps 0-to-100 % ramp and has no shipped point.",
    "A probe, not a characterization of record.",
    "",
    "Timing types emitted: " + ", ".join(f"`{t}`" for t in types) + ".",
    "",
]
for key, tab in sorted(ours.items()):
    rp, tt, name = key
    r = ref.get((rp, tt, name)) or ref.get((rp, "combinational", name))
    lines += [f"## {rp}->out {name} (`{tt}`)", "",
              "| slew | load | probe | shipped | probe/shipped |", "|---|---|---|---|---|"]
    for (s, c), v in sorted(tab.items()):
        rv = r.get((s, c)) if r else None
        ratio = f"{v / rv:.2f}" if rv else "n/a"
        rs = f"{rv:.2f}" if rv is not None else "n/a"
        lines.append(f"| {s:g} | {c:g} | {v:.3f} | {rs} | {ratio} |")
    lines.append("")

lines += [
    f"## Decision-0012 point: {POINT_NS * 1000:g} ps 0-to-100 % ramp, {POINT_PF * 1000:g} fF",
    "",
    "`klt characterize` (this probe) against the decision-0012 `klt sim` sweep",
    "(`verification/corners/records/seq-2026-11-08`, TT 0.70 V 25 C, ngspice-46,",
    "OSDI 4e755d14) at the same netlist, cards, load and edges; delay is 50 % to",
    "50 % in both. Tolerance stated in the record: "
    f"{TOL_PS:g} ps absolute. The shipped value at its 10 ps index is context,",
    "not a party to the two-method comparison (different thresholds and driver).",
    "",
    "| 0012 measurement | arc / table | characterize | klt sim | diff | within tol | shipped 10 ps / 1.44 fF |",
    "|---|---|---|---|---|---|---|",
]
for name, (rp, table) in SIM_POINTS[cell].items():
    tt = next(t for p, t, n in ours if p == rp and n == table)
    ours_v = ours[(rp, tt, table)][POINT]
    sim_v = sim[name]
    diff = ours_v - sim_v
    r = ref.get((rp, tt, table)) or ref.get((rp, "combinational", table))
    rv = r.get((10.0, 1.44)) if r else None
    rs = f"{rv:.2f}" if rv is not None else "n/a"
    lines.append(f"| `{name}` | {rp}->{table} (`{tt}`) | {ours_v:.3f} | {sim_v:.3f} | {diff:+.3f} | "
                 f"{'yes' if abs(diff) <= TOL_PS else 'no'} | {rs} |")
if bisect_path != "-":
    lines += [
        "## Setup and hold: klt's bisection by hand against the decision-0012 sweep",
        "",
        "`klt characterize` emitted no setup or hold: its constraint bracket deck",
        "fails on the recovered operating-point homotopy note (`DFFHQNx1-2slew` /",
        "`DHLx1-2slew` records). The pinned package's own bisection, driven by hand",
        "past that grading (`bisect_by_hand.py`, 2 slews x 2 slews, load 1.44 fF),",
        "is put here beside the sweep's measured setup and hold (TT, 2.5 ps offset",
        "grid; data edge r = rise, f = fall). Not the tool's verdict. Tolerance: "
        f"{TOL_CONSTRAINT_PS:g} ps,",
        "one step of the sweep's grid (the bisection's own step is 1.46 ps). The",
        "definitions differ: the bisection passes a probe whose clock-to-output delay",
        "is within 10 % of its reference, the sweep reads the captured level. The",
        "shipped value at 10 ps / 10 ps is context only.",
        "",
        "| kind | data edge | klt bisection by hand | 0012 sweep | diff | within tol | shipped |",
        "|---|---|---|---|---|---|---|",
    ]
    bisect = json.loads(Path(bisect_path).read_text())
    sweep = sweep_values()
    for e in bisect["constraints"]:
        kind, edge = e["kind"], e["data_edge"]
        ours_v = e["constraint"]["values"][0][0] * 1000  # clock 10 ps ramp, data 10 ps ramp
        sim_v = sweep[edge[0]][kind + "_ps"]  # the sweep keys its polarities r / f
        diff = ours_v - sim_v
        r = ref.get((e["related_pin"], e["timing_type"], edge + "_constraint")) or {}
        rv = r.get((10.0, 10.0))  # shipped: data 10 ps, clock 10 ps
        rs = f"{rv:.2f}" if rv is not None else "n/a"
        lines.append(f"| {kind} | {edge} | {ours_v:.3f} | {sim_v:.1f} | {diff:+.3f} | "
                     f"{'yes' if abs(diff) <= TOL_CONSTRAINT_PS else 'no'} | {rs} |")
lines.append("")
Path(out_path).write_text("\n".join(lines))
print(f"wrote {out_path}")
