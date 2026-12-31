"""Self-test for verification/probes/characterize-seq-tt (offline).

    python3 -I verification/test_characterize_seq.py
    All self-tests at once: python3 verification/run_selftests.py

Covers, under plain python3 with a stubbed klayout_tools:

- the generator importing with no klt installed, and the request shapes it
  builds: the flop declares `clock_pin` + `clock_edge`, the latch
  `enable_pin` + `enable_level` and never a `clock_pin`, the `-clock`
  variants carry no `constrained_pins`, and every grid carries decision
  0012's comparison point (a 10 ps ramp at 20/80 as 0.006 ns, 1.44 fF as the
  smallest load, which is also the load the constraint probes run at);
- main() regenerating every committed 2026-12-28 ``*.request.json`` byte for
  byte, with the committed adapted netlists as the stubbed extraction;
- the committed record carrying the answer it states: the `-clock` reports
  and `.lib` files hold numeric clock-to-output arcs and no setup/hold; the
  requests that asked for setup/hold are error documents on the constraint
  bracket deck, whose sim reports carry the recovered homotopy note (plus,
  on the four-slew decks, the recovered stepping narration);
- the two comparisons the record states, at the tolerances it states: the
  clock-to-output arcs against the decision-0012 `klt sim` sweep within
  0.5 ps, and the by-hand bisection's setup/hold against the same sweep's
  measured values within one step of its offset grid, 2.5 ps;
- the 2026-12-31 rerun on klt 0.10.15: its provenance, all four cell/grid
  setup/hold requests emitting a `.lib` that agrees with its report, only
  the DFFHQNx1 four-slew D-fall hold outside 2.5 ps of the sweep, and the
  committed comparison tables regenerating byte for byte (except for the
  shipped columns, which need the PDK archive).
"""
import contextlib
import importlib.util
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from stub_klt import StubKlt  # noqa: E402

CHAR_SEQ = HERE / "probes" / "characterize-seq-tt"
REC = CHAR_SEQ / "records" / "2026-12-28"
RERUN = CHAR_SEQ / "records" / "2026-12-31"
VARIANTS_WITH_CONSTRAINTS = tuple(f"{c}{s}" for c in ("DFFHQNx1", "DHLx1")
                                  for s in ("", "-2slew"))
SEQ = HERE / "corners" / "records" / "seq-2026-11-08"
OSDI = "scratch/sim/osdi/bsimcmg.osdi"  # the records' normalized osdi_preload
LIB = "ASAP7_75t_R"
CELLS = ("DFFHQNx1", "DHLx1")
SUFFIXES = ("", "-2slew", "-clock")
TOL_DELAY_PS = 0.5
TOL_CONSTRAINT_PS = 2.5


def char_seq():
    """The generator, imported by path (verification/corners owns the bare name)."""
    spec = importlib.util.spec_from_file_location("char_seq_make_requests",
                                                  CHAR_SEQ / "make_requests.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def record(name):
    return json.loads((REC / name).read_text())


def sweep_tt(cell):
    report = json.loads((SEQ / f"{cell}.report.json").read_text())
    corner = next(c for c in report["corners"] if c["corner_id"] == "tt/0.700V/25C")
    return {m["name"]: m["value"] * 1e12 for m in corner["measurements"]}


class RequestShapes(unittest.TestCase):
    def test_module_imports_with_no_klt_and_does_not_dispatch(self):
        self.assertNotIn("klayout_tools", sys.modules)
        mod = char_seq()
        self.assertNotIn("klayout_tools", sys.modules)
        self.assertEqual(mod.SLEWS_NS[0], 0.006)  # a 10 ps ramp at 20/80 (0012)
        self.assertEqual(min(mod.LOADS_PF), 0.00144)  # 0012's load, the probes' load

    def test_flop_is_declared_by_its_clock_the_latch_by_its_enable(self):
        mod = char_seq()
        for base in CELLS:
            cell = mod.CELLS[base]
            for suffix, (slews, constraints) in mod.VARIANTS.items():
                req = mod.request(cell, "sub", {"vdd": "VDD"}, OSDI, slews, constraints)
                spec = req["cell"]
                self.assertEqual(spec["name"], f"{base}_{LIB}")
                with self.subTest(cell=base, variant=suffix):
                    if base == "DFFHQNx1":
                        self.assertEqual((spec["clock_pin"], spec["clock_edge"]), ("CLK", "rising"))
                        self.assertNotIn("enable_pin", spec)
                    else:
                        self.assertEqual((spec["enable_pin"], spec["enable_level"]), ("CLK", "high"))
                        self.assertNotIn("clock_pin", spec)
                    self.assertEqual(spec.get("constrained_pins"), ["D"] if constraints else None)
                    self.assertEqual(req["grid"]["input_transition_ns"], list(slews))
                    self.assertEqual(req["grid"]["output_load_pf"], mod.LOADS_PF)
                    self.assertEqual(req["corner"], {"name": "TT_0p70V_25C", "process": "tt",
                                                     "supply_v": 0.7, "temperature_c": 25})
        self.assertEqual(mod.VARIANTS["-2slew"][0], mod.SLEWS_NS[:2])


@unittest.skipUnless(REC.is_dir(), "no committed records")
class CommittedRecord(unittest.TestCase):
    def test_main_regenerates_every_committed_request_byte_for_byte(self):
        mod = char_seq()
        netlists = {f"{base}_A7S_75t_R": (REC / f"{base}.osdi.spice").read_text() for base in CELLS}
        StubKlt(lambda _gds, top: netlists[top]).install(self)
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        pm = tmp / "7nm_TT_160803.pm"
        pm.write_text("* tt cards\n")
        work = tmp / "run"
        argv = [str(HERE.parent / "layout"), str(pm), OSDI, str(work)]
        with contextlib.redirect_stdout(io.StringIO()):
            mod.main(argv)
        for base in CELLS:
            for suffix in SUFFIXES:
                variant = f"{base}{suffix}"
                with self.subTest(variant=variant):
                    self.assertEqual((work / variant / f"{variant}.request.json").read_text(),
                                     (REC / f"{variant}.request.json").read_text())
                    self.assertEqual((work / variant / f"{base}_{LIB}.osdi.spice").read_text(),
                                     (REC / f"{variant}.osdi.spice").read_text())

    def test_clock_requests_emitted_numeric_arcs_and_no_setup_or_hold(self):
        expected = {
            "DFFHQNx1": {("CLK", "QN", "rising_edge")},
            "DHLx1": {("CLK", "Q", "rising_edge"), ("D", "Q", "combinational")},
        }
        for base in CELLS:
            report = record(f"{base}-clock.report.json")
            self.assertNotIn("error", report)
            self.assertNotIn("constraints", report)
            self.assertEqual(report["simulation"]["status"], "pass")
            self.assertEqual(report["liberty"]["roundtrip"]["status"], "skipped")
            self.assertEqual(report["provenance"]["klt_version"], "0.10.0")
            arcs = {(a["related_pin"], a["output_pin"], a["timing_type"]) for a in report["arcs"]}
            self.assertEqual(arcs, expected[base])
            for arc in report["arcs"]:
                for table in ("cell_rise", "cell_fall", "rise_transition", "fall_transition"):
                    self.assertTrue(all(v > 0 for row in arc[table]["values"] for v in row),
                                    (base, arc["related_pin"], table))
            lib = (REC / f"{base}-clock.lib").read_text()
            self.assertIn("timing_type : rising_edge;", lib)
            self.assertIsNone(re.search(r'timing_type\s*:\s*"?(setup|hold)_', lib))
            self.assertEqual((REC / f"{base}-clock.rc").read_text().strip(),
                             f"{base}-clock: klt characterize exit 0")

    def test_setup_hold_requests_failed_on_the_constraint_bracket_deck(self):
        for base in CELLS:
            for suffix in ("", "-2slew"):
                variant = f"{base}{suffix}"
                with self.subTest(variant=variant):
                    req = record(f"{variant}.request.json")
                    self.assertEqual(req["cell"]["constrained_pins"], ["D"])
                    report = record(f"{variant}.report.json")
                    self.assertEqual((REC / f"{variant}.rc").read_text().strip(),
                                     f"{variant}: klt characterize exit 1")
                    message = report["error"]["message"]
                    self.assertIn("constraints/bracket/sim-request.json", message)
                    bracket = record(f"{variant}.bracket.sim-report.json")
                    corner = bracket["corners"][0]
                    codes = {d["code"] for d in corner["diagnostics"]}
                    self.assertEqual(corner["status"], "error")
                    self.assertIn("measurement", codes)
                    # the blocker the error message does not quote
                    self.assertIn("dc_homotopy_recovery", codes)
                    if suffix == "":
                        self.assertIn("singular_matrix", codes)
                        if base == "DFFHQNx1":
                            self.assertIn("nonconvergence", codes)
                    else:
                        self.assertEqual(codes, {"measurement", "dc_homotopy_recovery"})
                    stepping = (REC / f"{variant}.bracket.stepping.txt").read_text()
                    self.assertIn("Dynamic gmin stepping", stepping)
                    self.assertNotIn("aborted", stepping.lower())
                    self.assertTrue((REC / f"{variant}.bracket.testbench.spice").is_file())

    def test_clock_to_output_agrees_with_the_0012_sweep_at_its_point(self):
        points = {"DFFHQNx1": {"tpd_cq_1": "cell_fall", "tpd_cq_2": "cell_rise"},
                  "DHLx1": {"tpd_cq_3": "cell_rise", "tpd_cq_4": "cell_fall",
                            "tpd_dq_1": "cell_rise", "tpd_dq_2": "cell_fall"}}
        for base in CELLS:
            report = record(f"{base}-clock.report.json")
            sim = sweep_tt(base)
            self.assertEqual(report["grid"]["input_transition_ns"][0], 0.006)
            self.assertEqual(report["grid"]["output_load_pf"][0], 0.00144)
            arcs = {a["related_pin"]: a for a in report["arcs"]}
            for name, table in points[base].items():
                related = "D" if name.startswith("tpd_dq") else "CLK"
                ours = arcs[related][table]["values"][0][0] * 1000  # ns -> ps
                with self.subTest(cell=base, measurement=name):
                    self.assertLessEqual(abs(ours - sim[name]), TOL_DELAY_PS)

    def test_by_hand_bisection_agrees_with_the_0012_sweep_within_a_grid_step(self):
        summary = json.loads((SEQ / "summary.json").read_text())
        for base in CELLS:
            bisect = record(f"{base}-2slew.bisect.json")
            self.assertEqual(bisect["iterations"], 11)
            self.assertEqual(bisect["load_pf"], 0.00144)
            self.assertEqual(bisect["decks"][0]["label"], "bracket")
            self.assertTrue(all("dc_homotopy_recovery" in d["diagnostics"] for d in bisect["decks"]))
            sweep = next(c for c in summary["cells"][base]["corners"]
                         if c["corner"] == "tt/0.700V/25C")["sweep"]
            kinds = {(e["kind"], e["data_edge"]) for e in bisect["constraints"]}
            self.assertEqual(kinds, {(k, e) for k in ("setup", "hold") for e in ("rise", "fall")})
            for entry in bisect["constraints"]:
                ours = entry["constraint"]["values"][0][0] * 1000  # 10 ps clock, 10 ps data
                theirs = sweep[entry["data_edge"][0]][entry["kind"] + "_ps"]
                with self.subTest(cell=base, kind=entry["kind"], edge=entry["data_edge"]):
                    self.assertLessEqual(abs(ours - theirs), TOL_CONSTRAINT_PS)
                    self.assertEqual(entry["tolerance_ns"], 0.002)
                    self.assertEqual(entry["degradation"], 0.1)


class RerunRecord(unittest.TestCase):
    """records/2026-12-31: klt 0.10.15 emits setup/hold (issue #442)."""

    def test_provenance_and_requests(self):
        versions = (RERUN / "versions.txt").read_text()
        self.assertIn("klt: klt 0.10.15\n", versions)
        self.assertIn("klt build git sha: 1b91a1d15f443eec46f0f42506c2b3ff4dcd9fcf", versions)
        self.assertIn("library checkout: 8e4e69dd81a0e95e256aefc1270f112e9990b117 clean", versions)
        for base in CELLS:
            for suffix in SUFFIXES:
                name = f"{base}{suffix}.request.json"
                # same request matrix as the 0.10.0 record
                self.assertEqual((RERUN / name).read_text(), (REC / name).read_text())

    def test_every_setup_hold_request_emitted_liberty_matching_its_report(self):
        summary = json.loads((SEQ / "summary.json").read_text())
        outside = set()
        for variant in VARIANTS_WITH_CONSTRAINTS:
            base = variant.split("-")[0]
            edge_word = "rising" if base == "DFFHQNx1" else "falling"
            with self.subTest(variant=variant):
                self.assertEqual((RERUN / f"{variant}.rc").read_text().strip(),
                                 f"{variant}: klt characterize exit 0")
                report = json.loads((RERUN / f"{variant}.report.json").read_text())
                self.assertEqual(report["provenance"]["klt_version"], "0.10.15")
                entries = report["cells"][0]["constraints"]
                self.assertEqual({(e["kind"], e["data_edge"]) for e in entries},
                                 {(k, e) for k in ("setup", "hold") for e in ("rise", "fall")})
                lib = (RERUN / f"{variant}.lib").read_text()
                for kind in ("setup", "hold"):
                    self.assertIn(f"timing_type : {kind}_{edge_word};", lib)
                sweep = next(c for c in summary["cells"][base]["corners"]
                             if c["corner"] == "tt/0.700V/25C")["sweep"]
                table = (RERUN / f"compare-{variant}-setup-hold.md").read_text()
                for e in entries:
                    self.assertEqual(e["timing_type"], f"{e['kind']}_{edge_word}")
                    self.assertEqual(e["constraint"]["index_1"][0], 0.006)
                    ours = e["constraint"]["values"][0][0] * 1000
                    diff = ours - sweep[e["data_edge"][0]][e["kind"] + "_ps"]
                    within = abs(diff) <= TOL_CONSTRAINT_PS
                    if not within:
                        outside.add((variant, e["kind"], e["data_edge"]))
                    row = (f"| {e['kind']} | {e['data_edge']} | {ours:.3f} |")
                    line = next(l for l in table.splitlines() if l.startswith(row))
                    self.assertIn(f"| {diff:+.3f} | {'yes' if within else 'no'} |", line)
                bracket = json.loads((RERUN / f"{variant}.bracket.sim-report.json").read_text())
                corner = bracket["corners"][0]
                self.assertEqual(corner["status"], "pass")
                self.assertNotIn("error", {d["severity"] for d in corner["diagnostics"]})
        self.assertEqual(outside, {("DFFHQNx1", "hold", "fall")})

    def test_comparison_tables_regenerate_apart_from_the_shipped_columns(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        empty = tmp / "empty.lib"
        for base in CELLS:
            empty.write_text(f"library (x) {{ cell ({base}_{LIB}) {{ }} }}\n")
            for suffix in ("", "-2slew"):
                variant = f"{base}{suffix}"
                out = tmp / f"{variant}.md"
                subprocess.run(
                    [sys.executable, "-I", "-B", str(CHAR_SEQ / "compare_seq.py"),
                     "--constraints", base, variant,
                     str(RERUN / f"{variant}.report.json"), str(RERUN / f"{variant}.lib"),
                     str(empty), str(SEQ / "summary.json"), str(out)],
                    check=True, capture_output=True)
                committed = (RERUN / f"compare-{variant}-setup-hold.md").read_text()

                def drop_shipped(text):
                    return [l.rsplit("|", 2)[0] if l.startswith("|") else l
                            for l in text.splitlines()]

                with self.subTest(variant=variant):
                    self.assertEqual(drop_shipped(out.read_text()), drop_shipped(committed))


if __name__ == "__main__":
    unittest.main()
