"""Assemble the T1 item 5 `model-run` envelope from the committed corner records.

`klt signoff` accepts, for item 5, a `kind: model-run` envelope whose
`measurements[]` carry the spec row they grade (`docs/cli/signoff.md`, "Model-run
evidence"). The combinational/tie sweep (decision 0011, issue #83) and the
sequential sweeps (decisions 0012 and 0018) are `klt sim` batch runs whose reports
are committed, but those requests carry no `spec_row` tags, so this script reduces
the `summary.json` files (which are themselves reductions of klt's per-corner
verdicts) into one tagged envelope. klt does not re-execute it
(`executed_by_klt: false`); the sources and their hashes are listed in
`verification/corners/item5-sources.json`, which the envelope's
`provenance.input` pins.

Rows (declared under `spec_rows."5"` in the manifest):
  cell-set       per cell: every functional check (truth-table / capture levels) passes
  pvt-corners    per cell: klt's verdict is pass at all three corners (TT, FF, SS)
  timing-margin  per cell with a timing arc: minimum margin over the cell's
                 measured delay/setup/hold against its decision budget is >= 0
Level and capture controls must flag at every corner. The timing control must
exceed the delay budget at one or more corners with all logic levels intact.

usage: make_item5_envelope.py [--inventory cells.json] [--scan scan-summary.json] <comb-summary.json> [<comb-summary.json> ...] <seq-summary.json> <envelope-out> <sources-out>

Every combinational summary is one recorded sweep at decision 0011's corners (the
2026-11-07 sweep of the x1 cells; later sweeps add cells, issue #409). A sweep that
carries the level control must have it flagged at every corner, and at least one must
carry it. Sweeps from before the timing control was introduced have no timing verdict.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import summarize_seq  # noqa: E402
from regression_cases import library_cells  # noqa: E402


def sha(p):
    return "sha256:" + hashlib.sha256(Path(p).read_bytes()).hexdigest()


def comb_rows(summary):
    for name, v in summary["cells"].items():
        if name.endswith("_negctl") or name == "INVx1_slow":
            continue
        for r in v["corners"]:
            margin = r["margin_s"] * 1e12 if r["margin_s"] is not None else None
            yield name, r["corner"], {
                "function": len(r["levels_failed"]) == 0,
                "verdict": r["status"] == "pass",
                "margin_ps": margin,
            }


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", type=Path, default=Path("verification/cells.json"),
                        help="inventory of the device-bearing RVT library cells")
    parser.add_argument("--scan", type=Path, help="decision-0018 per-pin scan summary")
    parser.add_argument("comb", type=Path, nargs="+")
    parser.add_argument("sequential", type=Path)
    parser.add_argument("envelope", type=Path)
    parser.add_argument("sources", type=Path)
    args = parser.parse_args([str(a) for a in argv])
    comb_ps, seq_p, env_p, src_p = args.comb, args.sequential, args.envelope, args.sources
    inventory = json.loads(args.inventory.read_text())
    expected = {c["name"].removesuffix("_A7S_75t_R") for c in library_cells(inventory) if c.get("cdl")}
    combs = [json.loads(Path(p).read_text()) for p in comb_ps]
    sequential = {"seq": json.loads(seq_p.read_text())}
    if args.scan:
        sequential["scan"] = json.loads(args.scan.read_text())
    rows = {}  # (cell, corner) -> dict
    for comb in combs:
        for name, corner, d in comb_rows(comb):
            key = (name, corner)
            if key in rows:
                previous = rows[key]
                # A repeated nominal run must also pass. Keep its worst margin.
                if (previous["margin_ps"] is None) != (d["margin_ps"] is None):
                    raise SystemExit(f"{name}/{corner}: nominal runs disagree on timing arc coverage")
                if d["margin_ps"] is not None:
                    d["margin_ps"] = min(d["margin_ps"], previous["margin_ps"])
                d["function"] &= previous["function"]
                d["verdict"] &= previous["verdict"]
            rows[key] = d
    for family, summary in sequential.items():
        for name, corner, d in summarize_seq.timing_rows(summary, family):
            rows[(name, corner)] = {"function": d["function"], "verdict": d["status"] == "pass",
                                    "margin_ps": d["margin_ps"]}
    cells = sorted({c for c, _ in rows})
    corners = ("tt/0.700V/25C", "ff/0.770V/0C", "ss/0.630V/100C")
    # The three scan requests grade distinct pins on one physical cell.
    scan, *scan_inputs = summarize_seq.FAMILIES["scan"][0]
    covered = {scan if c in scan_inputs else c for c in cells}
    missing = sorted(expected - covered)
    unexpected = sorted(covered - expected)
    for cell in cells:
        if {k for c, k in rows if c == cell} != set(corners):
            raise SystemExit(f"{cell}: expected TT, FF and SS nominal records")
    meas, per_corner = [], {k: [] for k in corners}

    def add(cell, row, suffix, limits, value_of, ok_of):
        name = f"{cell}.{suffix}"
        statuses = []
        for k in corners:
            d = rows[(cell, k)]
            ok = ok_of(d)
            statuses.append(ok)
            per_corner[k].append({"name": name, "status": "pass" if ok else "fail",
                                  "value": value_of(d)})
        meas.append({"name": name, "spec_row": row, "limits": limits,
                     "status": "pass" if all(statuses) else "fail"})

    for c in cells:
        add(c, "cell-set", "functional_checks_pass", {"min": 1.0},
            lambda d: 1.0 if d["function"] else 0.0, lambda d: d["function"])
        add(c, "pvt-corners", "klt_verdict_pass", {"min": 1.0},
            lambda d: 1.0 if d["verdict"] else 0.0, lambda d: d["verdict"])
        if all(rows[(c, k)]["margin_ps"] is not None for k in corners):
            add(c, "timing-margin", "min_margin_ps", {"min": 0.0},
                lambda d: round(d["margin_ps"], 3), lambda d: d["margin_ps"] >= 0)
    level_controls = [comb["negative_control"] for comb in combs]
    timing_controls = [comb["timing_control"] for comb in combs if "timing_control" in comb]
    timing_present = all("timing_control" in comb for comb in combs if "INVx1_slow" in comb["cells"])
    controls = {"combinational": next((c for c in level_controls if c["present"]), level_controls[0]),
                "sequential": sequential["seq"]["negative_controls"]}
    if args.scan:
        controls["scan"] = sequential["scan"]["negative_controls"]
    if len(level_controls) > 1:
        controls["combinational_runs"] = level_controls
    if timing_controls:
        controls["timing"] = timing_controls
    flagged = (any(c["present"] for c in level_controls)
               and all(c["flagged_at_all_corners"] for c in level_controls if c["present"])
               and timing_present and all(c["present"] and c["flagged"] for c in timing_controls)
               and all(summarize_seq.controls_flagged(s, f) for f, s in sequential.items()))
    all_pass = all(m["status"] == "pass" for m in meas)
    env = {
        "schema_version": 1,
        "kind": "model-run",
        "status": "pass" if all_pass and flagged and not (missing or unexpected) else "fail",
        "coverage": {"missing_cells": missing, "unexpected_cells": unexpected},
        "method": ("ngspice transient simulations of RVT cell netlists at TT 0.70 V 25 C, "
                   "FF 0.77 V 0 C and SS 0.63 V 100 C. Budgets follow decision 0011 for "
                   "combinational cells, 0012 for the latch and plain flop, and 0018 for scan "
                   "pin sweeps. All values are predictive-model results."),
        "measurements": meas,
        "corners": [{"corner_id": k, "status": "pass" if all(
            m["status"] == "pass" for m in per_corner[k]) else "fail",
            "measurements": per_corner[k]} for k in corners],
        "negative_controls": controls,
        "provenance": {"input": {"path": "verification/corners/item5-sources.json",
                                 "content_hash": None}},
    }
    source_paths = [*comb_ps, seq_p]
    if args.scan:
        source_paths.append(args.scan)
    sources = {
        "note": "inputs of the item-5 model-run envelope; regenerate with make_item5_envelope.py",
        "inventory": {"path": str(args.inventory), "content_hash": sha(args.inventory)},
        "sources": [{"path": str(Path(p)), "content_hash": sha(p)} for p in source_paths],
    }
    Path(src_p).write_text(json.dumps(sources, indent=1) + "\n")
    env["provenance"]["input"]["content_hash"] = sha(src_p)
    Path(env_p).write_text(json.dumps(env, indent=1) + "\n")
    print(f"{len(meas)} measurements, envelope status {env['status']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
