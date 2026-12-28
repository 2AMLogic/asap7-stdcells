#!/usr/bin/env python3
"""Run `klt pex` over every device-bearing drawn cell and write the records.

Per cell, three runs, all at TT 0.70 V 25 C on one corner (local backend),
in `klt pex` testbench mode (requests written by pex_testbench.py into
<records-dir>/<cell>/):
  extract-only  `klt pex --extract-only`: the body_bias block of the drawn layout
  untied        full pex, no tie: the well floats; non-convergence is recorded
  tied          full pex with `--tie-net <each unbiased net>=VDD` (klt's declared
                tie, reported in body_bias.tied[]); the measurement of record
Plus negative controls: copies of NAND2x1 with one V0 via deleted, compared
against the intact CDL; the comparison must not come back `pass`.

Run with the klt tool's Python, from the repo root (done by run.sh):
  run_pex.py <scratch> <tt-model-cards> <osdi> <records-dir>
Paths in the committed JSON are normalised by verification/normalize_paths.py:
<scratch> -> scratch, the repo root -> ., the interpreter -> python,
ngspice -> ngspice. Nothing else is rewritten.
"""
import concurrent.futures
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import klayout.db as db

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(REPO / "verification"))
sys.path.insert(0, str(REPO / "design"))
sys.path.insert(0, str(HERE))
import bsimcmg_env as env  # noqa: E402
import normalize_paths as norm  # noqa: E402
import pex_testbench as tb  # noqa: E402
SUFFIX = "_A7S_75t_R"
V0 = (18, 0)
# (id, deleted V0 shape index, what it opens) -- index into the layer's shapes in
# stream order; asserted below to change the extracted netlist.
CONTROLS = [
    ("nand2-open-input-A", 5, "input A disconnected from both gates"),
    ("nand2-open-output-Y", 4, "output Y split: one pull-up drain left on a floating node"),
]


TIMEOUT_S = os.environ.get("PEX_TIMEOUT_S")  # per-corner simulation cap; klt's default when unset
# PEX_JOBS runs that many cells (then that many controls) at once; each has its own
# out dir, testbench dir and model copies, so the runs share nothing but the cores.
JOBS = int(os.environ.get("PEX_JOBS", "1"))


def klt_pex(gds, base, outdir, request, tie_nets):
    """One `klt pex` run; `request` None means `--extract-only`.

    PEX_TIMEOUT_S (seconds) raises klt's per-corner simulation timeout
    (`--timeout-s`), for a loaded host; the limits and the comparison are unchanged."""
    cmd = ["klt", "pex", str(gds)]
    if request is not None:
        cmd.append(str(request))
        if TIMEOUT_S:  # testbench mode only; --extract-only has no simulation to cap
            cmd += ["--timeout-s", TIMEOUT_S]
    cmd += ["--deck", "asap7", "--top", base + SUFFIX,
            "--backend", "local", "--format", "json",
            "-o", str(outdir / "extracted.spice"), "--outdir", str(outdir / "work")]
    if request is None:
        cmd.append("--extract-only")
    for net in tie_nets:
        cmd += ["--tie-net", f"{net}=VDD"]
    outdir.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO, check=False)
    try:
        doc = json.loads(proc.stdout)
    except ValueError:
        doc = {"status": "no_report", "stderr_tail": proc.stderr[-500:]}
    return proc.returncode, doc, proc.stderr.strip()


def save(path, doc, scratch):
    text = json.dumps(doc, indent=1) + "\n"
    text = norm.normalize_json_text(text, scratch=str(scratch), repo=str(REPO),
                                    interpreter=sys.executable)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def rows(doc):
    return [
        {k: r.get(k) for k in ("spec_row", "schematic_value", "extracted_value",
                               "delta_pct", "status")} for r in doc.get("delta", [])
    ]


def summarise(doc, rc, err):
    bb = doc.get("body_bias") or {}
    return {
        "exit_code": rc,
        "status": doc.get("status"),
        "body_bias_status": bb.get("status"),
        "unbiased_nets": bb.get("unbiased_nets"),
        "tied": bb.get("tied"),
        "model_mismatch": (doc.get("model_mismatch") or {}).get("kind"),
        "rows": rows(doc),
        "error": err or None,
    }


def extracted_pins(netlist, base):
    return env.subckt_pins(netlist.read_text(), base + SUFFIX)[1]


def run_cell(scratch, lib, osdi, base, gds, rec):
    """Three runs of `gds`. The DUT is bound to this layout's own extracted pin
    order (by name), so a broken control is judged by simulation and not by a
    positional `pin_order_mismatch`."""
    # a control record dir is <rec>/negative-controls/<id>: it gets its own out dir too,
    # so controls may run concurrently (PEX_JOBS)
    run_name = f"{rec.parent.name}-{rec.name}" if rec.parent.name == "negative-controls" else rec.name
    out = scratch / "run" / run_name / base
    cdl = REPO / "design" / f"{base}{SUFFIX}.cdl"
    result = {"cell": base + SUFFIX,
              "cdl_sha256": "sha256:" + hashlib.sha256(cdl.read_bytes()).hexdigest()}
    rc, doc, err = klt_pex(gds, base, out / "xo", None, [])
    save(rec / base / "extract-only.json", doc, scratch)
    nets = (doc.get("body_bias") or {}).get("unbiased_nets") or []
    result["extract_only"] = {"body_bias": doc.get("body_bias"), "exit_code": rc}
    pins = extracted_pins(out / "xo" / "extracted.spice", base)
    req = tb.write_testbench(rec / base, base, cdl.read_text(), pins)
    models = [(lib, req.parent / tb.LIB_NAME), (osdi, req.parent / tb.OSDI_NAME)]
    try:
        for src, dst in models:
            shutil.copy(src, dst)
        rc, doc, err = klt_pex(gds, base, out / "untied", req, [])
        save(rec / base / "untied.json", doc, scratch)
        result["untied"] = summarise(doc, rc, err)
        rc, doc, err = klt_pex(gds, base, out / "tied", req, nets)
        save(rec / base / "tied.json", doc, scratch)
        result["tied"] = summarise(doc, rc, err)
    finally:
        for _src, dst in models:
            dst.unlink(missing_ok=True)
    return result


def make_broken(src, dst, index):
    ly = db.Layout()
    ly.read(str(src))
    top = ly.top_cell()
    li = ly.find_layer(*V0)
    shapes = list(top.shapes(li).each())
    top.shapes(li).erase(shapes[index])
    ly.write(str(dst))


def extracted_devices(gds, base, scratch):
    out = scratch / "neg-extract" / (Path(gds).stem + ".spice")
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["klt", "extract", "--deck", "asap7", "--top", base + SUFFIX,
                    str(gds), "-o", str(out)], check=True, capture_output=True, cwd=REPO)
    return [ln.split()[1:4] for ln in out.read_text().splitlines() if ln.startswith("M")]


def main(argv):
    scratch, pm, osdi, rec = (Path(a).resolve() for a in argv[:4])
    lib = scratch / "asap7_bsimcmg.lib"
    env.write_corner_lib({"tt": pm}, lib)
    results = []
    # Optional cell names (argv[5:]) narrow the sweep to those cells; the two
    # NAND2x1 controls always run. Used for the dated record of cells added later
    # (#409), whose unchanged neighbours keep their earlier dated record.
    only = set(argv[4:]) or None
    bases = [b for b in tb.CELLS if not only or b in only]

    def one(base):
        r = run_cell(scratch, lib, osdi, base, REPO / "layout" / f"{base}{SUFFIX}.gds", rec)
        t = r["tied"]
        print(f"{base}: tied status={t['status']} body_bias={t['body_bias_status']} "
              f"untied status={r['untied']['status']}", flush=True)
        return r

    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, min(JOBS, len(bases)))) as pool:
        results = list(pool.map(one, bases))
    controls = []
    intact = extracted_devices(REPO / "layout" / f"NAND2x1{SUFFIX}.gds", "NAND2x1", scratch)

    def one_control(ctl_spec):
        cid, idx, what = ctl_spec
        bad = scratch / "neg" / f"{cid}{SUFFIX}.gds"
        bad.parent.mkdir(parents=True, exist_ok=True)
        # the broken stream keeps the cell name so --top and the reference CDL bind
        make_broken(REPO / "layout" / f"NAND2x1{SUFFIX}.gds", bad, idx)
        changed = extracted_devices(bad, "NAND2x1", scratch) != intact
        ctl_dir = scratch / "neg" / cid
        ctl_dir.mkdir(parents=True, exist_ok=True)
        stage = ctl_dir / f"NAND2x1{SUFFIX}.gds"
        stage.write_bytes(bad.read_bytes())
        res = run_cell(scratch, lib, osdi, "NAND2x1", stage, rec / "negative-controls" / cid)
        flagged = res["tied"]["status"] != "pass"
        print(f"control {cid}: status={res['tied']['status']} flagged={flagged and changed}",
              flush=True)
        return {"id": cid, "broken": what, "v0_shape_deleted": idx,
                "extracted_netlist_changed": changed,
                "tied_status": res["tied"]["status"],
                "tied_rows": res["tied"]["rows"], "flagged": flagged and changed}

    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, min(JOBS, len(CONTROLS)))) as pool:
        controls = list(pool.map(one_control, CONTROLS))
    summary = {"schema": "asap7-stdcells.pex-summary/1", "corner": "TT 0.70 V 25 C",
               "cells": results, "negative_controls": controls}
    save(rec / "summary.json", summary, scratch)
    return 0 if all(c["flagged"] for c in controls) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
