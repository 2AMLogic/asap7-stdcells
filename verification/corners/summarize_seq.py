"""Reduce the sequential-cell `klt sim` reports to per-cell, per-corner records.

Reads `<out>/<cell>.request/report.json` for the sequential requests (the `-o`
directory of `klt sim --batch-set`) and `<work>/<cell>.trials.json` (written by
make_seq_requests.py) and writes, under <records-dir>:

  summary.json   schema asap7-stdcells.corners-seq/1: per cell and corner the klt
                 verdict, capture-check failures, worst clock-to-output / D-to-
                 output delay and its margin against the 90 ps budget, the
                 measured setup and hold from the offset sweep (both data
                 polarities) with margin against the decision-0012 budgets, the
                 metastable offsets, and the batch job id; plus the negative-
                 control verdicts
  summary.md     the same as a table
  <cell>.report.json   klt's raw report, copied unchanged; common.sh normalises
                       its host paths afterwards (verification/normalize_paths.py)

The scan flip-flop (issue #411, decision 0018) is a second family, `scan`: its
three per-pin requests (SDFHQNx1 for D, SDFHQNx1_si, SDFHQNx1_se) and its two
per-input controls, reduced the same way with each request's own budgets and the
165 ps CLK-to-QN budget of the request itself.

Verdicts are klt's own (measurement limits in each request). Setup and hold
are reduced here from the unlimited sweep levels (decision 0012 item 7):
setup = minus the largest offset below which every swept offset captures the new
value; hold = the smallest offset above which every swept offset keeps the old
value; None with a reason when the boundary is outside the swept range.

The report-level reduction (job id, delay budget, per-corner delays, the
report copy and the output files) is shared with summarize.py.

usage: summarize_seq.py <klt-sim-out-dir> <work-dir> <records-dir> [seq|scan]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import summarize as sm  # noqa: E402

SCHEMA = "asap7-stdcells.corners-seq/1"
FAMILIES = {  # family: (cells, negative controls)
    "seq": (("DFFHQNx1", "DHLx1"), ("DFFHQNx1_negctl", "DHLx1_negctl")),
    "scan": (("SDFHQNx1", "SDFHQNx1_si", "SDFHQNx1_se"),
             ("SDFHQNx1_negctl", "SDFHQNx1_si_negctl")),
}
CELLS, NEGCTLS = FAMILIES["seq"]
LOW, HIGH = 0.10, 0.90


def outcome(level, inverting, new_bit):
    """NEW / OLD / META for one trial's output level."""
    bit_hi = (level <= LOW) if inverting else (level >= HIGH)
    bit_lo = (level >= HIGH) if inverting else (level <= LOW)
    if bit_hi:
        bit = 1
    elif bit_lo:
        bit = 0
    else:
        return "META"
    return "NEW" if bit == new_bit else "OLD"


def boundaries(rows):
    """rows: [(offset_ps, outcome)] ascending. Returns (setup_ps, hold_ps, meta, notes)."""
    notes = []
    if not rows:
        return None, None, [], ["no trial level measured"]
    last_new = None
    for off, o in rows:
        if o != "NEW":
            break
        last_new = off
    first_old = None
    for off, o in reversed(rows):
        if o != "OLD":
            break
        first_old = off
    setup = -last_new if last_new is not None else None
    if last_new is None:
        notes.append(f"setup outside range: the earliest swept offset {rows[0][0]} ps does not capture")
    elif last_new == rows[-1][0]:
        notes.append("hold outside range: every swept offset captures the new value")
    if first_old is None:
        notes.append(f"hold outside range: the latest swept offset {rows[-1][0]} ps is not held")
    elif first_old == rows[0][0]:
        notes.append("setup outside range: every swept offset keeps the old value")
    meta = [off for off, o in rows if o == "META"]
    return setup, first_old, meta, notes


def reduce_report(report, trials_doc):
    inv = trials_doc["inverting"]
    sb, hb = trials_doc["setup_budget_ps"], trials_doc["hold_budget_ps"]
    trials = {t["name"]: t for t in trials_doc["trials"]}
    job_id, budget = sm.report_header(report)
    rows_out = []
    for c in report["corners"]:
        ms = {m["name"]: m for m in c["measurements"]}
        delays, over_budget, worst, margin = sm.reduce_delays(ms.values(), budget)
        caps = [m for n, m in ms.items() if n.startswith("cap_")]
        sweep = {}
        for pol in ("r", "f"):
            rows = sorted(
                (t["offset_ps"], outcome(ms[n]["value"], inv, t["new_bit"]))
                for n, t in trials.items() if t["pol"] == pol and ms[n].get("value") is not None)
            setup, hold, meta, notes = boundaries(rows)
            sweep[pol] = {
                "setup_ps": setup, "hold_ps": hold, "metastable_offsets_ps": meta,
                "setup_margin_ps": None if setup is None else sb - setup,
                "hold_margin_ps": None if hold is None else hb - hold,
                "notes": notes,
            }
        rows_out.append({
            "corner": c["corner_id"], "status": c["status"],
            "captures_checked": len(caps),
            "captures_failed": sorted(m["name"] for m in caps if m["status"] != "pass"),
            "budget_trials_failed": sorted(
                n for n, m in ms.items() if n.startswith("sw") and m["status"] != "pass"),
            "delays_measured": delays,
            "delays_over_budget": over_budget,
            "worst_delay_s": worst,
            "delay_margin_s": margin,
            "sweep": sweep,
        })
    return {"status": report["status"], "job_id": job_id,
            "delay_budget_s": budget, "setup_budget_ps": sb, "hold_budget_ps": hb,
            "corners": rows_out}


def timing_rows(summary, family):
    """Yield one row per required pin request and corner, keeping its own budgets."""
    names, controls = FAMILIES[family]
    unexpected = summary["cells"].keys() - set(names) - set(controls)
    if unexpected:
        raise ValueError(f"unexpected {family} requests: {sorted(unexpected)}")
    for name in names:
        if name not in summary["cells"]:
            raise ValueError(f"missing {family} corner request {name}")
        request = summary["cells"][name]
        for r in request["corners"]:
            rise, fall = r["sweep"]["r"], r["sweep"]["f"]
            setup = (rise["setup_ps"], fall["setup_ps"])
            hold = (rise["hold_ps"], fall["hold_ps"])
            margins = [r["delay_margin_s"] * 1e12 if r["delay_margin_s"] is not None else None]
            margins.extend(edge[key] for edge in (rise, fall) for key in ("setup_margin_ps", "hold_margin_ps"))
            margin = min(margins) if None not in margins else None
            function = r["captures_checked"] > 0 and not r["captures_failed"]
            passed = (function and request["status"] == r["status"] == "pass"
                      and not r["budget_trials_failed"] and margin is not None and margin >= 0)
            yield name, r["corner"], {
                "status": "pass" if passed else "fail", "function": function,
                "delay_ps": None if r["worst_delay_s"] is None else r["worst_delay_s"] * 1e12,
                "margin_ps": margin,
                "setup_ps": max(setup) if None not in setup else None,
                "hold_ps": max(hold) if None not in hold else None,
            }


def controls_flagged(summary, family):
    controls = summary["negative_controls"]
    return all(controls.get(name, {}).get("present") and controls[name]["flagged_at_all_corners"]
               for name in FAMILIES[family][1])


def main(argv):
    global CELLS, NEGCTLS
    out, work, rec = Path(argv[0]), Path(argv[1]), Path(argv[2])
    CELLS, NEGCTLS = FAMILIES[argv[3] if len(argv) > 3 else "seq"]
    rec.mkdir(parents=True, exist_ok=True)
    cells = {}
    for name, report in sm.load_reports(out, rec):
        cells[name] = reduce_report(report, json.loads((work / f"{name}.trials.json").read_text()))
    for n in NEGCTLS:  # a stuck output has no setup/hold: do not report one
        for r in cells.get(n, {"corners": []})["corners"]:
            r["sweep"] = None
    neg = {}
    for n in NEGCTLS:
        c = cells.get(n)
        neg[n] = {"present": c is not None,
                  "flagged_at_all_corners": bool(c) and all(r["captures_failed"] for r in c["corners"])}
    flagged = all(v["flagged_at_all_corners"] for v in neg.values())
    summary = {
        "schema": SCHEMA, "cells": cells, "negative_controls": neg,
        "all_cells_pass": all(r["status"] == "pass" for n in CELLS if n in cells
                              for r in cells[n]["corners"]) and all(n in cells for n in CELLS),
        "finding": None if flagged else
        "a negative control is not flagged at every corner: the sweep proves nothing for that cell",
    }
    f = lambda x: "" if x is None else f"{x:.1f}"  # noqa: E731
    lines = ["| cell | corner | verdict | caps failed | worst delay (ps) | delay margin (ps) "
             "| setup r/f (ps) | hold r/f (ps) | setup margin r/f | hold margin r/f | job |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, v in cells.items():
        for r in v["corners"]:
            s = r["sweep"] or {k: dict.fromkeys(("setup_ps", "hold_ps", "setup_margin_ps", "hold_margin_ps"))
                               for k in ("r", "f")}
            lines.append(
                f"| {name} | {r['corner']} | {r['status']} | {len(r['captures_failed'])}/{r['captures_checked']}"
                f" | {sm.fmt_ps(r['worst_delay_s'])} | {sm.fmt_ps(r['delay_margin_s'])}"
                f" | {f(s['r']['setup_ps'])}/{f(s['f']['setup_ps'])}"
                f" | {f(s['r']['hold_ps'])}/{f(s['f']['hold_ps'])}"
                f" | {f(s['r']['setup_margin_ps'])}/{f(s['f']['setup_margin_ps'])}"
                f" | {f(s['r']['hold_margin_ps'])}/{f(s['f']['hold_margin_ps'])} | {v['job_id']} |")
    sm.write_outputs(rec, summary, lines)
    print("negative controls flagged at every corner:", flagged)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
