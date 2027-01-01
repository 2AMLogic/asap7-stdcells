#!/usr/bin/env python3
"""Rebuild the characterization report and its T1 item 8 envelope from committed records.

Reads only committed GDS cell boundaries, corner summaries, local power sweeps,
timing netlist identities, PDK inventory, klt pex records and the counter8
mapping histogram. Runs no simulation. Every input is pinned
by sha256 in inputs.json; a missing, edited or failing input makes the envelope
`status: fail` (the report is still written, with the failure listed first).

usage:
  generate.py [--root DIR] [--report PATH] [--envelope PATH]   rebuild
  generate.py --pin                                            re-pin inputs.json
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "corners"))
import gds_bbox  # noqa: E402
import power  # noqa: E402
import summarize_seq  # noqa: E402

SITE_M, HEIGHT_M = 54e-9, 270e-9
COMB_SUM = "verification/corners/records/2026-11-07/run/summary.json"
SEQ_SUM = "verification/corners/records/seq-2026-11-08/summary.json"
SCAN_SUM = "verification/corners/records/scan-2026-12-28/summary.json"
PEX_DIR = "verification/pex/records/2026-12-25"
DRIVE_PEX_DIR = "verification/pex/records/2026-12-28"
DRIVE_CELLS = power.DRIVES
HIST = "sim/yosys_map_smoke.txt"
CORNERS = ["tt/0.700V/25C", "ff/0.770V/0C", "ss/0.630V/100C"]
PEX_CELLS = ["INVx1", "BUFx1", "NAND2x1", "NAND3x1", "NOR2x1", "NOR3x1", "AND2x1", "OR2x1",
         "AOI21x1", "OAI21x1", "AOI22x1", "OAI22x1", "XOR2x1", "XNOR2x1", "DHLx1",
         "DFFHQNx1", "TIEHIx1", "TIELOx1", *DRIVE_CELLS]
SCAN, *SCAN_INPUTS = summarize_seq.FAMILIES["scan"][0]
CELLS = [*PEX_CELLS, SCAN]
TIMING_ROWS = [*CELLS, *SCAN_INPUTS]
AREA_LAYOUTS = {
    cell: f"layout/{cell}_A7S_75t_R.gds"
    for cell in CELLS + ["FILLER1", "FILLER2", "FILLER4", "TAP"]
}


def sha(p):
    return "sha256:" + hashlib.sha256(Path(p).read_bytes()).hexdigest()


def pex_report(cell):
    directory = DRIVE_PEX_DIR if cell in DRIVE_CELLS else PEX_DIR
    return f"{directory}/{cell}/tied.json"


def input_paths(inputs):
    return ([*inputs["corner_record_commits"], HIST]
            + list(AREA_LAYOUTS.values())
            + [pex_report(c) for c in PEX_CELLS]
            + ["verification/cells.json", *power.RECORDS.values()]
            + [power.timing_report(c) for c in CELLS])


def pin(root, inputs_path):
    inputs = json.loads(inputs_path.read_text())
    inputs["pins"] = {p: sha(root / p) for p in input_paths(inputs)}
    inputs_path.write_text(json.dumps(inputs, indent=1) + "\n")


def load(root, rel, problems):
    try:
        return json.loads((root / rel).read_text())
    except (OSError, ValueError) as e:
        problems.append("%s: unreadable (%s)" % (rel, e.__class__.__name__))
        return None


def read_power(root, problems):
    records = {}
    path = "verification/cells.json"
    try:
        pdk = load(root, path, problems)["pdk"]
        hashes = {}
        for cell in CELLS:
            path = power.timing_report(cell)
            hashes[cell] = power.timing_hashes(load(root, path, problems)["environment"])
        for process in ("tt", "ff", "ss"):  # table column order
            path = power.RECORDS[process]
            record = load(root, path, problems)
            power.validate(record, process, hashes, pdk)
            records[process] = record
    except (KeyError, TypeError, ValueError, IndexError, OverflowError) as e:
        problems.append(f"power: invalid evidence in {path} ({e})")
        return None
    return records


def build(root, inputs):
    problems, pins = [], inputs["pins"]
    for path in input_paths(inputs):
        if path not in pins:
            problems.append(f"{path}: missing hash pin")
    for p, h in pins.items():
        f = root / p
        if not f.is_file():
            problems.append("%s: record missing" % p)
        elif sha(f) != h:
            problems.append("%s: hash drift (pinned %s, found %s)" % (p, h[:19], sha(f)[:19]))
    # --- area
    area = {}
    for c, rel in AREA_LAYOUTS.items():
        try:
            boxes, _ = gds_bbox.boundary_boxes((root / rel).read_bytes(), 100, 0)
            x0, y0, x1, y1 = boxes["%s_A7S_75t_R" % c]
            w, h = x1 - x0, y1 - y0
            assert abs(h - HEIGHT_M) < 1e-12
            sites = round(w / SITE_M)
            assert abs(sites * SITE_M - w) < 1e-12
            area[c] = (sites, w * 1e9, w * h * 1e12)
        except Exception as e:  # missing file, no boundary, off-grid
            area[c] = None
            problems.append(f"{rel}: no valid 100/0 boundary ({e.__class__.__name__})")
    # --- corner records
    rows = {name: {} for name in TIMING_ROWS}
    for source in inputs["corner_record_commits"]:
        if source in (SEQ_SUM, SCAN_SUM):
            continue
        comb = load(root, source, problems)
        if comb is None:
            continue
        if not comb.get("all_cells_pass") or not comb["negative_control"]["flagged_at_all_corners"]:
            problems.append("%s: not all cells pass or negative control not flagged" % source)
        if "timing_control" in comb and not comb["timing_control"]["flagged"]:
            problems.append(f"{source}: timing control did not flag")
        for c, v in comb["cells"].items():
            if c not in rows:
                continue
            if v["status"] != "pass":
                problems.append("%s: %s status %s" % (source, c, v["status"]))
            for r in v["corners"]:
                rows[c][r["corner"]] = {"src": source, "status": r["status"],
                                        "delay_ps": None if r["worst_arc_delay_s"] is None else r["worst_arc_delay_s"] * 1e12,
                                        "margin_ps": None if r["margin_s"] is None else r["margin_s"] * 1e12}
    for source, family in ((SEQ_SUM, "seq"), (SCAN_SUM, "scan")):
        summary = load(root, source, problems)
        if summary is None:
            continue
        if not summary["all_cells_pass"] or not summarize_seq.controls_flagged(summary, family):
            problems.append(f"{source}: not all cells pass or a negative control not flagged")
        try:
            for name, corner, row in summarize_seq.timing_rows(summary, family):
                rows[name][corner] = {**row, "src": source}
        except ValueError as exc:
            problems.append(f"{source}: {exc}")
    for c in TIMING_ROWS:
        for k in CORNERS:
            r = rows[c].get(k)
            if r is None:
                problems.append("no corner record for %s at %s" % (c, k))
            elif r["status"] != "pass":
                problems.append("%s at %s: record status %s" % (c, k, r["status"]))
    # --- pex
    pex = {}
    for c in PEX_CELLS:
        rel = pex_report(c)
        d = load(root, rel, problems)
        if d is None:
            pex[c] = None
            continue
        if d.get("status") != "pass" or d.get("failed") or d.get("errored"):
            problems.append("%s: status %s" % (rel, d.get("status")))
        pex[c] = (rel, d.get("status"), max((abs(x["delta_pct"]) for x in d["delta"]
                                              if x.get("spec_row", "").startswith("tpd_")
                                              and x.get("delta_pct") is not None), default=None))
    power_records = read_power(root, problems)
    # --- Fmax bound from the committed counter8 mapping histogram
    hist = {}
    try:
        for m in re.finditer(r"^\s+(\d+) (\w+)_A7S_75t_R$", (root / HIST).read_text(), re.M):
            hist[m.group(2)] = int(m.group(1))
    except OSError:
        pass
    fmax = {}
    if not hist or "DFFHQNx1" not in hist:
        problems.append("%s: no mapped-cell histogram" % HIST)
    else:
        ncomb = sum(n for c, n in hist.items() if c != "DFFHQNx1")
        for k in CORNERS:
            try:
                dd = max(rows[c][k]["delay_ps"] for c in hist if c != "DFFHQNx1")
                ff = rows["DFFHQNx1"][k]
                period = ff["delay_ps"] + ncomb * dd + ff["setup_ps"]
                fmax[k] = (ff["delay_ps"], ncomb, dd, ff["setup_ps"], period, 1e6 / period)
            except (KeyError, TypeError):
                problems.append("Fmax bound: missing record at %s" % k)
    return {"problems": problems, "area": area, "rows": rows, "pex": pex, "hist": hist,
            "power": power_records,
            "fmax": fmax, "corner_record_commits": inputs["corner_record_commits"], "pins": pins}


def f1(x):
    return "n/a" if x is None else "%.1f" % x


def write_power(w, records):
    if not records:
        w("Power evidence failed validation. See failures above.")
        return
    w("Local ngspice results from the drawn RVT devices, with the PMOS wells tied to VDD, "
      "10 ps input ramps and a 1.44 fF output load. The lambdapdk 0.2.17 cards declare version "
      "107. BSIM-CMG 111.0.0 ignores coremod, capmod and nseg (decision 0002). "
      "The uncertainty in absolute power is unquantified.")
    w("")
    w(f"The {power.RUN} records give each cell's full adapted netlist SHA-256, checked against the "
      "timing run, and its `states` and `arcs` by the keys below. See [replay and method](README.md).")
    w("")
    for p, (v, t) in power.PVT.items():
        path = power.RECORDS[p].removeprefix("verification/characterization/")
        w(f"- [{p.upper()} {v:.2f} V / {t} °C]({path})")
    w("")
    w("Maximum settled leakage over input states and maximum signed dynamic energy over "
      "output-changing transitions. TIEHIx1 and TIELOx1 have constant outputs and no input "
      "transition, so their switching energy is n/a.")
    w("")
    w("| Cell | Netlist SHA-256 prefix | TT (pW) | FF (pW) | SS (pW) | TT (fJ) | FF (fJ) | SS (fJ) |")
    w("|---|---|---|---|---|---|---|---|")
    for c in CELLS:
        rows = [r["cells"][c] for r in records.values()]
        values = [f"{max(s['leakage_pw'] for s in row['states'].values()):.4g}" for row in rows]
        values += [f"{max(a['energy_fj'] for a in row['arcs'].values()):.5f}" if row["arcs"] else "n/a"
                   for row in rows]
        w(f"| {c} | `{rows[0]['netlist_sha256'][:12]}` | " + " | ".join(values) + " |")
    w("")
    w("**Leakage control.** All nominal states must draw at most 10,000 pW. For INVx1 at A=0, a 1 MΩ VDD-to-VSS "
      "shunt must exceed that limit while Y stays high. Both powers use the 1.5–2 µs window.")
    w("")
    w("| Corner | Nominal (pW) | With shunt (pW) | Fault Y (V) | Power fault |")
    w("|---|---|---|---|---|")
    for p, record in records.items():
        ctl = record["control"]
        w(f"| {p.upper()} | {ctl['nominal_pw']:.2f} | {ctl['fault_pw']:.2f} | "
          f"{ctl['fault_output_v']:.5f} | caught |")
    w("")
    w("<details><summary>Leakage by state (pW)</summary>")
    w("")
    w("Average −VDD × I(Vsup) with the VDD current probe at 0 V. "
      "Use 5.5–6 µs for an adjacent pair of off devices in the NOR3x1 or NAND3x1 stack, "
      "and 1.5–2 µs otherwise. "
      "Every 1 ns maximum-step result must agree within 1% with a second solve at 0.25 ns "
      "and a tighter current tolerance. Each state stores that reading under `crosscheck`. "
      "The stored bit is the captured data before output inversion. A transparent latch follows D.")
    w("")
    w("| Cell | Stable state | TT (pW) | FF (pW) | SS (pW) |")
    w("|---|---|---|---|---|")
    for c in CELLS:
        rows = [r["cells"][c]["states"] for r in records.values()]
        for key in rows[0]:
            values = " | ".join(f"{row[key]['leakage_pw']:.4g}" for row in rows)
            w(f"| {c} | `{key}` | {values} |")
    w("")
    w("</details>")
    w("")
    w("<details><summary>Dynamic energy by transition (fJ)</summary>")
    w("")
    w("Signed energy from VDD over 250 ps from ramp start, less state leakage split at the "
      "ramp midpoint. Includes load charging and excludes input drivers. Negative values mean "
      "net energy returned to VDD after leakage subtraction. "
      f"The table uses a {power.SWITCH_STEP_PS} ps maximum timestep. Each signed energy must "
      f"agree with the {power.SWITCH_CHECK_STEP_PS} ps `crosscheck` within 1% of the larger "
      "magnitude. The scan prefix names the pin used to prepare each capture. "
      "The clock arc includes only the rising clock and its response.")
    w("")
    w("| Cell | Timing arc | From | To | TT (fJ) | FF (fJ) | SS (fJ) |")
    w("|---|---|---|---|---|---|---|")
    for c in CELLS:
        rows = [r["cells"][c]["arcs"] for r in records.values()]
        for key, arc in rows[0].items():
            values = " | ".join(f"{row[key]['energy_fj']:.5f}" for row in rows)
            w(f"| {c} | `{key}` | `{arc['from']}` | `{arc['to']}` | {values} |")
    w("")
    w("</details>")


def report(r):
    L = []
    w = L.append
    w("# ASAP7 standard-cell characterization report")
    w("")
    w("Generated by `verification/characterization/generate.py`. Each input is pinned by "
      "SHA-256 in `inputs.json`. The corner summaries first appeared in these commits:")
    w("")
    for source, commit in r["corner_record_commits"].items():
        w(f"- `{source}` at `{commit}`")
    w("")
    w("**Read this first.** ASAP7 is a predictive 7 nm PDK. There is no silicon here. "
      "Timing and power are ngspice simulations of the drawn cells, using pre-layout or "
      "extracted netlists. The BSIM-CMG models were adapted to the open flow, which limits "
      "the accuracy of every electrical result (decisions 0002 and 0011). There is no timing "
      "closure claim. The library has no timing Liberty and Fmax is a SPICE-derived bound.")
    w("")
    w("**Status: %s**" % ("PASS" if not r["problems"] else "FAIL"))
    for p in r["problems"]:
        w("- FAIL: %s" % p)
    w("")
    w("## Area")
    w("")
    w("Source: GDS 100/0 cell boundary of `layout/<cell>_A7S_75t_R.gds`; 270 nm height, 54 nm site.")
    w("")
    w("| Cell | Sites | Width (nm) | Area (um^2) |")
    w("|---|---|---|---|")
    for c, a in r["area"].items():
        w("| %s | %s | %s | %s |" % ((c,) + (("n/a",) * 3 if a is None else (a[0], "%.0f" % a[1], "%.5f" % a[2]))))
    w("")
    w("## Delay and timing margin per corner")
    w("")
    w("Worst recorded arc delay (comb: `worst_arc_delay_s`; sequential: clock-to-output), minimum "
      "margin against the decision budget (0011 comb 90 ps; 0012 clk->Q 90 ps, setup 45 ps, hold "
      "35 ps; scan: decision 0018 per-pin budgets). SDFHQNx1, SDFHQNx1_si and SDFHQNx1_se report the D, SI and SE sweeps. Setup/hold are the larger of the rise/fall sweep values. Each row is "
      "one record entry, named in the Source column.")
    w("")
    w("| Cell | Corner | Delay (ps) | Setup (ps) | Hold (ps) | Min margin (ps) | Source |")
    w("|---|---|---|---|---|---|---|")
    for c in TIMING_ROWS:
        for k in CORNERS:
            x = r["rows"][c].get(k)
            if x is None:
                w("| %s | %s | n/a | n/a | n/a | n/a | record missing |" % (c, k))
            else:
                w("| %s | %s | %s | %s | %s | %s | `%s` |" % (
                    c, k, f1(x["delay_ps"]), f1(x.get("setup_ps")), f1(x.get("hold_ps")),
                    f1(x["margin_ps"]), x["src"]))
    w("")
    w("Setup/hold are `n/a` for combinational cells (no such arc); delay is `n/a` for tie cells "
      "(no arc, static level only).")
    w("")
    w("## Extracted-versus-schematic delta (TT)")
    w("")
    w("Largest absolute propagation-delay delta between the schematic and the klt pex extracted "
      "result, tied-body run (testbench mode). The 24 core and drive cells have PEX records. The scan flop has no recorded PEX run. Tie cells have no arc: `n/a`.")
    w("")
    w("| Cell | Status | Max abs delay delta (%) | Source |")
    w("|---|---|---|---|")
    for c in PEX_CELLS:
        p = r["pex"][c]
        w("| %s | %s |" % (c, "n/a | n/a | record missing" if p is None else
                           "%s | %s | `%s`" % (p[1], f1(p[2]), p[0])))
    w("")
    w("## Power")
    w("")
    write_power(w, r["power"])
    w("")
    w("## Fmax bound for `sim/counter8.v`")
    w("")
    if r["fmax"]:
        w("Bound, not a closed-timing claim: period >= clk->Q(DFFHQNx1) + N * d_max + setup(DFFHQNx1). "
          "N is the total combinational instance count of the committed mapped netlist histogram "
          "(`%s`, %s), i.e. the path is conservatively assumed to cross every "
          "combinational instance once; d_max is the slowest recorded worst-arc delay among the "
          "combinational cell types that occur. Recorded delays use each cell's own testbench load, "
          "not in-path loads or wire RC, so this is a SPICE-derived bound on the predictive model only."
          % (HIST, ", ".join("%s %d" % (c, n) for c, n in sorted(r["hist"].items()))))
        w("")
        w("| Corner | clk->Q (ps) | N | d_max (ps) | setup (ps) | Period bound (ps) | Fmax bound (GHz) | Source |")
        w("|---|---|---|---|---|---|---|---|")
        for k, v in r["fmax"].items():
            w("| %s | %s | %d | %s | %s | %s | %.2f | `%s`, `%s`, `%s` |" % (
                k, f1(v[0]), v[1], f1(v[2]), f1(v[3]), f1(v[4]), v[5] / 1e3, COMB_SUM, SEQ_SUM, HIST))
    else:
        w("not computed (see failures above).")
    w("")
    w("## Pinned inputs")
    w("")
    w("| Path | sha256 |")
    w("|---|---|")
    for p, h in r["pins"].items():
        w("| `%s` | `%s` |" % (p, h))
    w("")
    return "\n".join(L)


def envelope(r, report_text, inputs_hash):
    ok = not r["problems"]
    return {
        "schema_version": 1, "kind": "generic", "status": "pass" if ok else "fail",
        "t1_item": 8,
        "summary": ("T1 item 8 covers %d cells x %d corners with area, delay/margin, "
                    "extracted delta for the 24 core and drive cells, settled leakage power, signed switching "
                    "energy and an Fmax bound. %s. Predictive model, "
                    "no silicon, no timing closure." % (
                        len(CELLS), len(CORNERS),
                        "All pinned records present, unchanged and passing" if ok
                        else "%d problem(s), first: %s" % (len(r["problems"]), r["problems"][0]))),
        "corner_record_commits": r["corner_record_commits"],
        "report": {"path": "verification/characterization/REPORT.md",
                   "content_hash": "sha256:" + hashlib.sha256(report_text.encode()).hexdigest()},
        "inputs": {"path": "verification/characterization/inputs.json", "pinned_records": len(r["pins"])},
        "provenance": {"input": {"path": "verification/characterization/inputs.json",
                                 "content_hash": inputs_hash}},
        "problems": r["problems"],
    }


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(HERE.parent.parent))
    ap.add_argument("--inputs", default=str(HERE / "inputs.json"))
    ap.add_argument("--report", default=str(HERE / "REPORT.md"))
    ap.add_argument("--envelope", default=str(HERE.parent.parent / "manifests" / "t1-item8.envelope.json"))
    ap.add_argument("--pin", action="store_true")
    a = ap.parse_args(argv)
    root = Path(a.root)
    if a.pin:
        pin(root, Path(a.inputs))
        return 0
    r = build(root, json.loads(Path(a.inputs).read_text()))
    text = report(r)
    Path(a.report).write_text(text)
    Path(a.envelope).write_text(json.dumps(envelope(r, text, sha(a.inputs)), indent=1) + "\n")
    print("envelope status %s, %d problem(s)" % ("fail" if r["problems"] else "pass", len(r["problems"])))
    return 1 if r["problems"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
