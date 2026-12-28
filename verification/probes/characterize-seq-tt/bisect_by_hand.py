"""Drive the pinned klt's own setup/hold bisection by hand, past the grading
that stops `klt characterize` (issue #412).

For a cell whose decks need a DC homotopy at t=0, `klt characterize` fails
its constraint bracket deck on the recovered `dc_homotopy_recovery` note (or
on the recovered stepping narration) and never bisects. This script shows
what the tool's algorithm gives all the same: the request is resolved exactly
as `klt characterize` resolves it, the probe decks are built by
`characterize_bisect_deck.build_deck` and searched by
`characterize_bisect.run_bisection` (klayout-tools 0.10.0, the pinned
package), and each deck runs through the same `klt sim` request builder.
Only the deck runner differs: it reads every probe's value (or its absence)
out of the sim report whatever diagnostics the corner carries, provided the
ngspice log shows the analysis completed (no `simulation(s) aborted`). Each
deck's diagnostic counts are recorded beside the answer.

The result is NOT the pinned tool's verdict: it is the bisection klt would
run, driven by hand. The decision-0012 `klt sim` sweep remains the figure of
record for setup and hold.

usage: bisect_by_hand.py <request.json> <workdir> <out.json>
       (run with the pinned klt's Python: it imports klayout_tools)
"""
import json
import sys
from pathlib import Path

from klayout_tools import characterize as ch
from klayout_tools import sim
from klayout_tools.characterize_bisect import run_bisection
from klayout_tools.characterize_constraints import (
    build_tables,
    derive_cases,
    response_entries,
)
from klayout_tools.characterize_sequential import closing_edge

ABORTED = "simulation(s) aborted"


def main(argv):
    request_path, work, out = argv[:3]
    work = Path(work).resolve()  # klt resolves a deck path against its request dir
    work.mkdir(parents=True, exist_ok=True)
    request_path = str(Path(request_path).resolve())
    request_dir = str(Path(request_path).parent)
    request = ch._load_request(request_path)
    cell = ch._resolve_cell_spec(request["cell"], request_dir, "request.cell")
    corner = ch._resolve_corner(request)
    grid = ch._resolve_grid(request)
    thresholds = ch._resolve_thresholds(request)
    options = ch._resolve_options(request, grid, thresholds, request_dir, backend="local")
    arcs = ch._resolve_arcs(request, cell)
    step_ns = options["tran_step_ns"]
    decks = []

    def run_deck(text, measurements, label, stop_ns):
        deck_dir = work / "constraints" / label
        deck_dir.mkdir(parents=True, exist_ok=True)
        deck_path = deck_dir / "testbench.spice"
        deck_path.write_text(text)
        deck_request = ch._build_sim_request(
            request=request, request_dir=request_dir, testbench_path=str(deck_path),
            corner=corner, plan={"measurements": measurements,
                                 "window": {"step_ns": step_ns, "stop_ns": stop_ns}},
            options=options, keep_artifacts=True,
        )
        request_out = deck_dir / "sim-request.json"
        request_out.write_text(json.dumps(deck_request, indent=2) + "\n")
        report = sim.run_sim(str(request_out), artifacts_dir=str(deck_dir / "sim"),
                             backend="local")
        (deck_dir / "sim-report.json").write_text(json.dumps(report, indent=2) + "\n")
        entry = report["corners"][0]
        logs = list((deck_dir / "sim").glob("*/ngspice.log"))
        log_text = "\n".join(p.read_text(errors="replace") for p in logs)
        if ABORTED in log_text.lower():
            raise SystemExit(f"{label}: ngspice aborted; see {logs}")
        codes = {}
        for d in entry.get("diagnostics") or []:
            codes[d["code"]] = codes.get(d["code"], 0) + 1
        values = {m["name"]: (None if m.get("value") is None else float(m["value"]))
                  for m in entry.get("measurements") or []}
        decks.append({"label": label, "probes": len(measurements), "stop_ns": stop_ns,
                      "corner_status": entry.get("status"), "diagnostics": codes,
                      "values_found": sum(v is not None for v in values.values())})
        print(f"{label}: {len(measurements)} probes, status {entry.get('status')}, "
              f"{decks[-1]['values_found']} crossings, {codes}", flush=True)
        return values

    cases = derive_cases(cell, arcs)
    outcome = run_bisection(
        cell=cell, cases=cases, grid_ns=grid["input_transition_ns"],
        rail_nodes=ch._rail_nodes(cell), vdd=corner["supply_v"], thresholds=thresholds,
        ramps_ns=options["ramps_ns"], settle_ns=options["settle_ns"],
        load_pf=min(grid["output_load_pf"]), options=options["constraint"],
        run_deck=run_deck,
    )
    reference_edge = closing_edge(cell["clock_edge"]) if cell.get("latch") else cell["clock_edge"]
    tables = build_tables(cases, grid["input_transition_ns"], outcome)
    entries = response_entries(tables, outcome, cell["clock_pin"], reference_edge,
                               options["constraint"])
    doc = {
        "note": "klt characterize's own bisection driven by hand; not the tool's verdict",
        "cell": cell["name"],
        "grid_input_transition_ns": list(grid["input_transition_ns"]),
        "load_pf": min(grid["output_load_pf"]),
        "reference_delay_ns": {f"{c},{ci},{di}": v for (c, ci, di), v in outcome["reference_ns"].items()},
        "iterations": outcome["iterations"],
        "decks": decks,
        "constraints": entries,
    }
    Path(out).write_text(json.dumps(doc, indent=1) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main(sys.argv[1:])
