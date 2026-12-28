#!/usr/bin/env python3
"""Check a dated `klt pex` record directory (offline; reads committed files only).

usage: check_pex_records.py <records-dir>

Fails (exit 1) unless, in <records-dir>/summary.json and the per-cell reports:
  * every cell the harness lists has extract-only, untied and tied reports;
  * every one of those reports was taken on the current layout: its
    `provenance.input.content_hash` is the sha256 of layout/<cell>.gds (stale
    cells are named); negative controls are broken copies and are exempt;
  * in testbench mode, the committed req.json, tb.spice and dut.spice are the
    files the report ran, and the CDL dut.spice was made from is unchanged;
  * every tied report is status `pass`, has no null delta (except a level
    check whose schematic value is exactly 0), a body_bias status
    of `tied` (every tie `source: declared`) or `biased`, and no model_mismatch;
  * the summary agrees with the per-cell tied reports;
  * every negative control is `flagged` (its tied run is not `pass` AND the
    broken layout extracts to a different netlist than the intact one); in
    testbench mode a level check must have failed on a simulated leg (an
    interface mismatch, which simulates nothing, does not count).
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
REPORTS = ("extract-only", "untied", "tied")


def sha(path):
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def stale(rec, base, name):
    """Errors for reports of `base` not taken on the current layout."""
    layout = REPO / "layout" / f"{name}.gds"
    if not layout.is_file():
        return [f"{base}: no layout {layout.name}"]
    now = sha(layout)
    bad = {}
    for report in REPORTS:
        f = rec / base / f"{report}.json"
        if f.is_file():
            prov = json.loads(f.read_text()).get("provenance") or {}
            got = (prov.get("input") or {}).get("content_hash")
            if got != now:
                bad[report] = str(got)
    if not bad:
        return []
    return [f"{base}: stale record, layout/{layout.name} is {now[:19]} but "
            + ", ".join(f"{r}.json was taken on {h[:19]}" for r, h in bad.items())]


def control_reason(rec, cid):
    """A testbench-mode control must be caught by simulation."""
    errs = []
    for f in sorted((rec / "negative-controls" / cid).glob("*/tied.json")):
        doc = json.loads(f.read_text())
        if (doc.get("measurement") or {}).get("mode") != "testbench":
            continue
        if doc.get("pin_count_mismatch") or doc.get("pin_order_mismatch") or not any(
            str(r.get("spec_row")).startswith("chk_") and r.get("extracted_status") == "fail"
            for r in doc.get("delta", [])
        ):
            errs.append(f"negative control {cid}: no level check failed in simulation")
    return errs


def check(rec):
    errs = []
    summary = json.loads((rec / "summary.json").read_text())
    if not summary["cells"]:
        errs.append("no production cells in PEX record")
    for cell in summary["cells"]:
        base = cell["cell"].split("_A7S")[0]
        errs += stale(rec, base, cell["cell"])
        for name in REPORTS:
            if not (rec / base / f"{name}.json").is_file():
                errs.append(f"{base}: missing {name}.json")
        tied = json.loads((rec / base / "tied.json").read_text())
        if tied.get("status") != "pass":
            errs.append(f"{base}: tied status {tied.get('status')}")
        for r in tied.get("delta", []):
            zero_level = str(r.get("spec_row")).startswith("chk_") and r.get("schematic_value") == 0
            if r.get("extracted_value") is None or (r.get("delta_pct") is None and not zero_level):
                errs.append(f"{base}: null delta in {r.get('spec_row')}")
        if (tied.get("measurement") or {}).get("mode") == "testbench":
            bench = (tied.get("testbenches") or [{}])[0]
            for name, digest in (("req.json", bench.get("request_sha256")),
                                 ("tb.spice", bench.get("netlist_sha256")),
                                 ("dut.spice", tied.get("reference_netlist_sha256"))):
                f = rec / base / name
                if not f.is_file() or sha(f) != digest:
                    errs.append(f"{base}: {name} is not the file the report ran")
            cdl = REPO / "design" / f"{cell['cell']}.cdl"
            if sha(cdl) != cell.get("cdl_sha256"):
                errs.append(f"{base}: {cdl.name} changed since the record")
        bb = tied.get("body_bias") or {}
        if bb.get("status") not in ("tied", "biased"):
            errs.append(f"{base}: body_bias {bb.get('status')}")
        if bb.get("status") == "tied" and any(
            t.get("source") != "declared" for t in bb.get("tied", [])
        ):
            errs.append(f"{base}: a tie is not declared")
        if tied.get("model_mismatch"):
            errs.append(f"{base}: model_mismatch reported")
        if cell["tied"]["status"] != tied.get("status") or \
                cell["tied"]["body_bias_status"] != bb.get("status"):
            errs.append(f"{base}: summary disagrees with tied.json")
    if not summary["negative_controls"]:
        errs.append("no negative controls recorded")
    for c in summary["negative_controls"]:
        if not (c["flagged"] and c["tied_status"] != "pass" and c["extracted_netlist_changed"]):
            errs.append(f"negative control {c['id']} not flagged")
        errs += control_reason(rec, c["id"])
    return errs


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    errs = check(Path(argv[0]))
    for e in errs:
        print("FAIL", e)
    print("pex records: " + ("FAIL" if errs else "ok"))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
