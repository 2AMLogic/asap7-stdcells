"""Self-check for the corner sweep: runs without klt, ngspice or the PDK.

    python3 -m unittest verification.corners.test_corners   (from the repo root)
    python3 verification/corners/test_corners.py

All self-tests at once: python3 verification/run_selftests.py
(pnpm run check:ci).

Checks the generator's pure parts (the Eulerian walk, the testbench and the
measurement cards), the shared `klt sim` request envelope (regenerated
byte-for-byte against every committed request record), the summarisers' verdict
logic including the negative-control finding, every committed record
directory (schema, three corners per cell, the negative control flagged,
margin = budget - worst delay, no host paths), and that the summarisers
regenerate those records byte-for-byte from the committed reports.
"""
import contextlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import make_item5_envelope as env5  # noqa: E402
import make_requests as mr  # noqa: E402
import make_seq_requests as msq  # noqa: E402
import reference_scan_budget  # noqa: E402
import reference_seq_budget  # noqa: E402
import summarize as sm  # noqa: E402
import summarize_seq as ss  # noqa: E402
from liberty_budget import decode_table, table_value  # noqa: E402
from stub_klt import StubKlt  # noqa: E402

RECORDS = sorted((HERE / "records").glob("*/run"))
DRIVE_TT_RECORD = HERE / "records/drive-tt-2026-12-28"
DRIVE_NOMINAL_ATTEMPT = HERE / "records/drive-2026-12-28/attempt1"
SEQ_RECORDS = sorted((HERE / "records").glob("seq-*"))
SCAN_RECORDS = sorted((HERE / "records").glob("scan-*"))
DECISION12 = HERE.parent.parent / "spec" / "decisions" / "0012-sequential-corner-sweep-and-setup-hold-budget.md"
DECISION = HERE.parent.parent / "spec" / "decisions" / "0011-pvt-corner-set-and-margin-budget.md"


class LibertyTableTest(unittest.TestCase):
    timing = r"""
    timing () {
        cell_rise (delay_template) {
            index_1 ("10, 20");
            index_2 ("0.5, 1, 2");
            values ("-1.5, 2e-3, 3", \
                    "4, -5E+1, 6.25");
        }
    }
    """

    def test_decode_non_square_table(self):
        slew, load, rows = decode_table(self.timing, "cell_rise")
        self.assertEqual(slew, [10, 20])
        self.assertEqual(load, [0.5, 1, 2])
        self.assertEqual(rows, [[-1.5, 0.002, 3], [4, -50, 6.25]])

    def test_lookup_within_tolerance(self):
        self.assertEqual(
            table_value(self.timing, "cell_rise", 20 + 1e-7, 2 - 1e-7), 6.25
        )

    def test_off_grid_lookup(self):
        for slew, load in [(15, 2), (20, 1.5)]:
            with self.subTest(slew=slew, load=load), self.assertRaises(ValueError):
                table_value(self.timing, "cell_rise", slew, load)

    def test_absent_table(self):
        self.assertIsNone(decode_table(self.timing, "cell_fall"))
        self.assertIsNone(table_value(self.timing, "cell_fall", 20, 2))


class LibertyConstraintsTest(unittest.TestCase):
    def test_cell_and_clk_related_pin_maxima(self):
        liberty = """
        cell (Example_ASAP7_75t_R) {
            pin (D) {
                timing () {
                    related_pin : "CLK";
                    timing_type : setup_rising;
                    rise_constraint (constraint_template) {
                        index_1 ("10"); index_2 ("10"); values ("-2");
                    }
                }
                timing () {
                    related_pin : "CLK";
                    timing_type : hold_rising;
                    fall_constraint (constraint_template) {
                        index_1 ("10"); index_2 ("10"); values ("3");
                    }
                }
                timing () {
                    related_pin : "SE";
                    timing_type : hold_falling;
                    rise_constraint (constraint_template) {
                        index_1 ("10"); index_2 ("10"); values ("15");
                    }
                }
            }
            pin (SI) {}
            pin (SE) {}
        }
        """
        self.assertEqual(reference_seq_budget.constraints_ps(liberty, "Example"),
                         {"setup": 0, "hold": 15})
        self.assertEqual(reference_scan_budget.constraints_ps(liberty, "Example"), {
            "D": {"setup": 0, "hold": 3},
            "SI": {"setup": 0, "hold": 0},
            "SE": {"setup": 0, "hold": 0},
        })


class GeneratorTest(unittest.TestCase):
    def test_euler_walk_uses_every_directed_edge_once(self):
        for n in range(1, 5):
            walk = mr.euler_walk(n)
            self.assertEqual(walk[0], 0)
            self.assertEqual(walk[-1], 0)
            edges = list(zip(walk, walk[1:]))
            self.assertEqual(len(edges), n * (1 << n))
            self.assertEqual(len(set(edges)), len(edges))
            for a, b in edges:
                self.assertEqual(bin(a ^ b).count("1"), 1)

    def test_truth_tables_are_the_named_functions(self):
        f = {k: v[2] for k, v in mr.CELLS.items()}
        self.assertTrue(f["NAND2x1"]({"A": 1, "B": 0}))
        self.assertFalse(f["NAND2x1"]({"A": 1, "B": 1}))
        self.assertTrue(f["XOR2x1"]({"A": 1, "B": 0}))
        self.assertTrue(f["XNOR2x1"]({"A": 1, "B": 1}))
        self.assertFalse(f["AOI21x1"]({"A1": 1, "A2": 1, "B": 0}))
        self.assertFalse(f["OAI22x1"]({"A1": 1, "A2": 0, "B1": 0, "B2": 1}))
        self.assertTrue(f["OAI22x1"]({"A1": 0, "A2": 0, "B1": 0, "B2": 1}))

    def test_build_cards_and_limits(self):
        inputs, out, func = mr.CELLS["NAND2x1"]
        tb, stim, meas, tstop, arcs, exp = mr.build(
            "NAND2x1", inputs, out, func, "NAND2x1_A7S_75t_R",
            ["A", "B", "VDD", "VSS", "Y", "vsubs"])
        self.assertEqual(len(arcs), 8)  # 2 inputs x 4 vectors
        lvl = [m for m in meas if m["name"].startswith("lvl_")]
        tpd = [m for m in meas if m["name"].startswith("tpd_")]
        self.assertEqual(len(lvl), 9)  # initial vector + one per step
        self.assertEqual(len(tpd), 4)  # the steps where Y toggles
        for m in lvl:
            self.assertIn(m["limits"], ({"min": mr.HIGH_FRAC}, {"max": mr.LOW_FRAC}))
        for m in tpd:
            self.assertEqual(m["limits"], {"max": mr.BUDGET_S})
        self.assertNotIn("par(", "".join(m["spice"] for m in meas))
        self.assertIn("Xdut in_a in_b vdd 0 y 0 NAND2x1_A7S_75t_R", tb)

    def test_tie_cell_has_levels_only(self):
        inputs, out, func = mr.CELLS["TIEHIx1"]
        _, stim, meas, _, arcs, _ = mr.build(
            "TIEHIx1", inputs, out, func, "TIEHIx1_A7S_75t_R", ["H", "VDD", "VSS"])
        self.assertEqual([m["name"] for m in meas], ["lvl_000"])
        self.assertEqual(stim, [])
        self.assertEqual(arcs, [])

    def test_chain_subckt_is_an_odd_series_of_the_cell(self):
        ports = ["A", "VDD", "VSS", "Y", "vsubs"]
        text = mr.chain_subckt("CH", "INV", ports, "A", "Y", 5)
        self.assertTrue(text.startswith(".SUBCKT CH A VDD VSS Y vsubs\n"))
        self.assertTrue(text.rstrip().endswith(".ENDS"))
        stages = [l.split() for l in text.splitlines() if l.startswith("Xs")]
        self.assertEqual(len(stages), 5)
        self.assertEqual(stages[0][1], "A")  # first stage takes the chain input
        self.assertEqual(stages[-1][4], "Y")  # last stage drives the chain output
        for prev, nxt in zip(stages, stages[1:]):  # each output feeds the next input
            self.assertEqual(prev[4], nxt[1])
        for st in stages:  # supplies shared, cell name last
            self.assertEqual((st[2], st[3], st[5], st[6]), ("VDD", "VSS", "vsubs", "INV"))
        with self.assertRaises(AssertionError):
            mr.chain_subckt("CH", "INV", ports, "A", "Y", 4)  # even would not invert

    def test_slow_control_is_odd_and_keeps_the_ratified_limits(self):
        self.assertEqual(mr.SLOW_STAGES % 2, 1)
        inputs, out, func = mr.CELLS["INVx1"]
        tb, _, meas, _, _, _ = mr.build(
            "INVx1", inputs, out, func, "INVx1_slow_A7S_75t_R",
            ["A", "VDD", "VSS", "Y", "vsubs"], "_slow")
        self.assertIn(".include INVx1_slow.osdi.spice", tb)
        self.assertIn("INVx1_slow_A7S_75t_R", tb)
        self.assertEqual({json.dumps(m["limits"]) for m in meas if m["name"].startswith("tpd_")},
                         {json.dumps({"max": mr.BUDGET_S})})

    def test_exclude_leaves_exactly_the_named_points(self):
        self.assertEqual(len(mr.exclude_rules()), 27 - len(mr.CORNERS))

    def test_budget_matches_decision(self):
        self.assertIn(f"budget is {mr.BUDGET_S * 1e12:.0f} ps", DECISION.read_text())


def fake_report(lvl1_status, tpd=(10e-12, 20e-12), tpd_status="pass"):
    ms = [{"name": "lvl_000", "status": "pass", "value": 1.0},
          {"name": "lvl_001", "status": lvl1_status, "value": 0.0},
          {"name": "tpd_001", "status": tpd_status, "value": tpd[0]},
          {"name": "tpd_002", "status": tpd_status, "value": tpd[1]}]
    corners = [{"corner_id": c,
                "status": "pass" if lvl1_status == tpd_status == "pass" else "fail",
                "measurements": ms} for c in ("tt", "ff", "ss")]
    return {"status": "pass", "environment": {"remote": {"job_id": "klt-sim-x"}},
            "measurements": [{"name": "tpd_001", "limits": {"max": 90e-12}}],
            "corners": corners}


class SummariseTest(unittest.TestCase):
    def test_margin_is_budget_minus_worst_delay(self):
        v = sm.reduce_report(fake_report("pass"))
        self.assertEqual(v["job_id"], "klt-sim-x")
        for row in v["corners"]:
            self.assertAlmostEqual(row["margin_s"], 70e-12)

    def run_summary(self, negctl_status, tmp, slow=None):
        """`slow` is a fake report for INVx1_slow, or None to leave it out."""
        reports = {"INVx1": fake_report("pass"), sm.NEGCTL: fake_report(negctl_status)}
        if slow is not None:
            reports[sm.SLOW] = slow
        for cell, rep in reports.items():
            d = Path(tmp) / "out" / f"{cell}.request"
            d.mkdir(parents=True)
            (d / "report.json").write_text(json.dumps(rep))
        sm.main([str(Path(tmp) / "out"), str(Path(tmp) / "rec")])
        return json.loads((Path(tmp) / "rec" / "summary.json").read_text())

    def test_negative_control_flagged(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            s = self.run_summary("fail", tmp)
        self.assertTrue(s["negative_control"]["flagged_at_all_corners"])
        self.assertIsNone(s["finding"])

    def test_unflagged_negative_control_is_a_finding(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            s = self.run_summary("pass", tmp)
        self.assertFalse(s["negative_control"]["flagged_at_all_corners"])
        self.assertIn("proves nothing", s["finding"])


    def timing(self, slow):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            return self.run_summary("fail", tmp, slow)

    def test_timing_control_flagged_on_tpd_failure_with_levels_intact(self):
        s = self.timing(fake_report("pass", (95e-12, 120e-12), tpd_status="fail"))
        self.assertTrue(s["timing_control"]["flagged"])
        self.assertTrue(s["timing_control"]["levels_intact"])
        self.assertEqual(len(s["timing_control"]["corners_over_budget"]), 3)
        self.assertIsNone(s["timing_finding"])
        self.assertTrue(s["all_cells_pass"])  # controls do not count as real cells

    def test_timing_control_within_budget_is_a_finding(self):
        s = self.timing(fake_report("pass"))  # chain too short: no tpd_* fails
        self.assertFalse(s["timing_control"]["flagged"])
        self.assertIn("never fired", s["timing_finding"])

    def test_timing_control_with_a_failed_level_is_a_finding(self):
        s = self.timing(fake_report("fail", (95e-12, 120e-12), tpd_status="fail"))
        self.assertFalse(s["timing_control"]["flagged"])
        self.assertIn("fails a level", s["timing_finding"])

    def test_missing_timing_control_is_a_finding(self):
        s = self.timing(None)
        self.assertFalse(s["timing_control"]["present"])
        self.assertIn("missing", s["timing_finding"])

    def test_level_control_report_is_unchanged_by_the_timing_control(self):
        a = self.timing(None)["negative_control"]
        b = self.timing(fake_report("pass", (95e-12, 120e-12), tpd_status="fail"))["negative_control"]
        self.assertEqual(a, b)


CORNER_IDS = ["tt/0.700V/25C", "ff/0.770V/0C", "ss/0.630V/100C"]
# The six x2/x4 drive cells of issue #409 and the x1 cells they are compared with.
X2X4 = {"INVx2", "INVx4", "BUFx2", "BUFx4", "NAND2x2", "NOR2x2"}
X1_COUNTERPARTS = {"INVx1", "BUFx1", "NAND2x1", "NOR2x1"}


def check_record(test, rec, s, cells, budget_key, worst_key, margin_key, measured_key):
    """The invariants every committed record shares, comb and seq alike: no finding,
    a batch job id and the three decision-0011 corners in order for each of `cells`,
    margin = budget - worst delay wherever a delay was measured, and no host path in
    any json file. The keys are the summary's own (`budget_s` / `worst_arc_delay_s` /
    `margin_s` / `arcs_measured`, or the seq `delay_*` ones)."""
    test.assertIsNone(s["finding"])
    for name, v in cells.items():
        test.assertTrue(re.fullmatch(r"klt-sim-[0-9a-f]{12}", v["job_id"] or ""), name)
        test.assertEqual([r["corner"] for r in v["corners"]], CORNER_IDS)
        for r in v["corners"]:
            if r[measured_key]:
                test.assertAlmostEqual(r[margin_key], v[budget_key] - r[worst_key], delta=1e-18)
    for p in rec.glob("*.json"):
        test.assertNotRegex(p.read_text(), r'"/(home|tmp)/', p.name)


class RecordsTest(unittest.TestCase):
    def test_there_is_a_record(self):
        self.assertTrue(RECORDS, "no verification/corners/records/*/run directory")

    def test_each_record(self):
        for run in RECORDS:
            with self.subTest(run=str(run)):
                s = json.loads((run / "summary.json").read_text())
                self.assertEqual(s["schema"], sm.SCHEMA)
                # 2026-11-07 ran the 16 cells and the level control; the timing
                # control's record (#90) re-ran the INVx1 family only. The x2/x4
                # drive sweep (#409) ran the six new cells with the INVx1 family,
                # and the matched-load comparison the four x1 counterparts too.
                full = set(mr.CELLS) | {sm.NEGCTL}
                inv_family = {"INVx1", sm.NEGCTL, sm.SLOW}
                legacy = full - X2X4   # the cell set before the x2/x4 drive cells existed
                self.assertIn(set(s["cells"]), (full, full | {sm.SLOW}, inv_family, legacy, legacy | {sm.SLOW},
                                                X2X4 | inv_family, X2X4 | X1_COUNTERPARTS | inv_family))
                check_record(self, run, s, s["cells"], budget_key="budget_s",
                             worst_key="worst_arc_delay_s", margin_key="margin_s",
                             measured_key="arcs_measured")
                for name, v in s["cells"].items():
                    for r in v["corners"]:
                        if name not in (sm.NEGCTL, sm.SLOW):
                            self.assertEqual(r["status"], "pass", f"{name} {r['corner']}")
                self.assertTrue(s["negative_control"]["flagged_at_all_corners"])
                nc = s["cells"][sm.NEGCTL]["corners"]
                self.assertTrue(all(sm.NEGCTL_EXPECTED_FAIL in r["levels_failed"] for r in nc))
                if sm.SLOW in s["cells"]:  # the timing screen must have been shown to fire
                    self.assertTrue(s["timing_control"]["flagged"])
                    self.assertIsNone(s["timing_finding"])
                    sc = s["cells"][sm.SLOW]["corners"]
                    self.assertTrue(all(not r["levels_failed"] for r in sc))
                    self.assertTrue(any(r["arcs_over_budget"] for r in sc))


class SeqGeneratorTest(unittest.TestCase):
    PORTS = {"DFFHQNx1": ["CLK", "D", "QN", "VDD", "VSS", "vsubs"],
             "DHLx1": ["CLK", "D", "Q", "VDD", "VSS", "vsubs"]}

    def make(self, base):
        out, inv, act, rd = msq.CELLS[base]
        return msq.build(base, out, inv, act, rd, f"{base}_A7S_75t_R", self.PORTS[base], False)

    def test_budgets_match_decision(self):
        text = DECISION12.read_text()
        self.assertIn(f"Setup budget {msq.SETUP_BUDGET_PS} ps and hold budget {msq.HOLD_BUDGET_PS} ps", text)
        self.assertIn("90 ps", text)

    def test_sweep_grid_contains_the_budget_points(self):
        self.assertEqual(len(msq.OFFSETS_PS), 41)
        self.assertIn(-msq.SETUP_BUDGET_PS, msq.OFFSETS_PS)
        self.assertIn(msq.HOLD_BUDGET_PS, msq.OFFSETS_PS)

    def test_only_budget_trials_and_prologue_carry_limits(self):
        for base in msq.CELLS:
            _, stim, meas, tstop, trials = self.make(base)
            limited = [m["name"] for m in meas if m["name"].startswith("sw") and "limits" in m]
            self.assertEqual(sorted(limited), sorted(
                f"sw{p}_{msq.tag(o)}" for p in "rf" for o in (-msq.SETUP_BUDGET_PS, msq.HOLD_BUDGET_PS)))
            self.assertEqual(len(trials), 2 * len(msq.OFFSETS_PS))
            for m in meas:
                if m["name"].startswith("cap_"):
                    self.assertIn(m["limits"], ({"min": mr.HIGH_FRAC}, {"max": mr.LOW_FRAC}))
                if m["name"].startswith("tpd_"):
                    self.assertEqual(m["limits"], {"max": mr.BUDGET_S})
            self.assertIn("clk", [s["node"] for s in stim])
            self.assertGreater(tstop, 0)

    def test_budget_trial_polarity(self):
        # flop is inverting: capturing a new 1 means QN low; keeping an old 0 means QN high
        _, _, meas, _, _ = self.make("DFFHQNx1")
        m = {x["name"]: x for x in meas}
        self.assertEqual(m["swr_m450"]["limits"], {"max": mr.LOW_FRAC})
        self.assertEqual(m["swr_p350"]["limits"], {"min": mr.HIGH_FRAC})
        self.assertEqual(m["swf_m450"]["limits"], {"min": mr.HIGH_FRAC})
        _, _, meas, _, _ = self.make("DHLx1")
        m = {x["name"]: x for x in meas}
        self.assertEqual(m["swr_m450"]["limits"], {"min": mr.HIGH_FRAC})
        self.assertEqual(m["swf_p350"]["limits"], {"min": mr.HIGH_FRAC})

    def test_tie_off_negative_control(self):
        net = ("N_1 VSS CLK _6 vsubs nmos_rvt L=0.02U NFIN=3\nN_5 D CLK _5 vsubs nmos_rvt L=0.02U NFIN=3\n"
               "N_9 _5 _6 D VDD pmos_rvt L=0.02U NFIN=3\n")
        out = msq.tie_off_input_tg(net).splitlines()
        self.assertEqual(out[0], net.splitlines()[0])
        self.assertEqual(out[1].split()[2], "VSS")
        self.assertEqual(out[2].split()[2], "VDD")
        with self.assertRaises(AssertionError):
            msq.tie_off_input_tg(net.splitlines()[0])


def write_legacy_inventory(directory):
    # The November library predates the six drive variants.
    inventory = json.loads((HERE.parent / "cells.json").read_text())
    inventory["cells"] = [cell for cell in inventory["cells"]
                          if cell["name"].removesuffix("_A7S_75t_R") not in {*X2X4, "SDFHQNx1"}]
    path = Path(directory) / "cells.json"
    path.write_text(json.dumps(inventory))
    return path


class SeqReduceTest(unittest.TestCase):
    def test_outcome_inverting_and_not(self):
        self.assertEqual(ss.outcome(0.0, True, 1), "NEW")
        self.assertEqual(ss.outcome(1.0, True, 1), "OLD")
        self.assertEqual(ss.outcome(1.0, False, 1), "NEW")
        self.assertEqual(ss.outcome(0.5, False, 1), "META")

    def rows(self, cut_new, cut_old):
        offs = msq.OFFSETS_PS
        return [(o, "NEW" if o <= cut_new else "OLD" if o >= cut_old else "META") for o in offs]

    def test_setup_hold_from_the_sweep(self):
        setup, hold, meta, notes = ss.boundaries(self.rows(-10.0, -5.0))
        self.assertEqual((setup, hold), (10.0, -5.0))
        self.assertEqual(meta, [-7.5])
        self.assertEqual(notes, [])

    def test_boundary_outside_range_is_reported_not_clipped(self):
        setup, hold, _, notes = ss.boundaries([(o, "OLD") for o in msq.OFFSETS_PS])
        self.assertIsNone(setup)
        self.assertTrue(any("setup outside range" in n for n in notes))
        setup, hold, _, notes = ss.boundaries([(o, "NEW") for o in msq.OFFSETS_PS])
        self.assertIsNone(hold)
        self.assertTrue(any("hold outside range" in n for n in notes))

    def test_item5_envelope_fails_when_a_control_is_not_flagged(self):
        comb = json.loads(next(iter(RECORDS)).joinpath("summary.json").read_text())
        seq = json.loads(SEQ_RECORDS[0].joinpath("summary.json").read_text())
        statuses = []
        for broken in (False, True):
            if broken:
                seq["negative_controls"]["DHLx1_negctl"]["flagged_at_all_corners"] = False
            with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
                paths = [str(Path(tmp) / n) for n in ("c.json", "s.json", "e.json", "src.json")]
                Path(paths[0]).write_text(json.dumps(comb))
                Path(paths[1]).write_text(json.dumps(seq))
                env5.main(["--inventory", write_legacy_inventory(tmp), *paths])
                statuses.append(json.loads(Path(paths[2]).read_text())["status"])
        self.assertEqual(statuses, ["pass", "fail"])


    def test_missing_production_cell_fails_even_when_all_recorded_cells_pass(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            d = Path(tmp)
            old = json.loads((HERE / "records/2026-11-07/run/summary.json").read_text())
            del old["cells"]["BUFx1"]
            (d / "comb.json").write_text(json.dumps(old))
            env5.main(["--inventory", write_legacy_inventory(d), d / "comb.json",
                       SEQ_RECORDS[0] / "summary.json", d / "env.json", d / "src.json"])
            envelope = json.loads((d / "env.json").read_text())
            self.assertEqual(envelope["status"], "fail")
            self.assertEqual(envelope["coverage"]["missing_cells"], ["BUFx1"])

    def test_timing_control_grades_as_a_control_across_summaries(self):
        old = HERE / "records/2026-11-07/run/summary.json"
        timing = json.loads((HERE / "records/2026-11-08/run/summary.json").read_text())
        seq = SEQ_RECORDS[0] / "summary.json"
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            d = Path(tmp)
            for flagged in (True, False):
                timing["timing_control"]["flagged"] = flagged
                if not flagged:
                    for corner in timing["cells"][sm.SLOW]["corners"]:
                        corner.update(status="pass", arcs_over_budget=[], margin_s=1e-12)
                (d / "timing.json").write_text(json.dumps(timing))
                env5.main(["--inventory", write_legacy_inventory(d), old, d / "timing.json", seq,
                           d / "env.json", d / "src.json"])
                envelope = json.loads((d / "env.json").read_text())
                self.assertEqual(envelope["status"], "pass" if flagged else "fail")
                self.assertEqual(envelope["negative_controls"]["timing"], [timing["timing_control"]])
                self.assertFalse(any(m["name"].startswith(sm.SLOW + ".") for m in envelope["measurements"]))


class SeqRecordsTest(unittest.TestCase):
    def test_there_is_a_record(self):
        self.assertTrue(SEQ_RECORDS)

    def test_each_record(self):
        for rec in SEQ_RECORDS:
            with self.subTest(rec=str(rec)):
                s = json.loads((rec / "summary.json").read_text())
                self.assertEqual(s["schema"], ss.SCHEMA)
                self.assertEqual(set(s["cells"]), set(ss.CELLS) | set(ss.NEGCTLS))
                self.assertIsNone(s["finding"])
                for n in ss.NEGCTLS:
                    self.assertTrue(s["negative_controls"][n]["flagged_at_all_corners"], n)
                    for r in s["cells"][n]["corners"]:
                        self.assertTrue(r["captures_failed"], (n, r["corner"]))
                check_record(self, rec, s, s["cells"], budget_key="delay_budget_s",
                             worst_key="worst_delay_s", margin_key="delay_margin_s",
                             measured_key="delays_measured")
                for n in ss.CELLS:
                    v = s["cells"][n]
                    self.assertEqual(v["setup_budget_ps"], msq.SETUP_BUDGET_PS)
                    self.assertEqual(v["hold_budget_ps"], msq.HOLD_BUDGET_PS)
                    for r in v["corners"]:
                        self.assertEqual(r["status"], "pass", f"{n} {r['corner']}")
                        self.assertTrue(r["delays_measured"], f"{n} {r['corner']} measured no delay")
                        for pol in "rf":
                            sw = r["sweep"][pol]
                            self.assertAlmostEqual(sw["setup_margin_ps"], msq.SETUP_BUDGET_PS - sw["setup_ps"])
                            self.assertAlmostEqual(sw["hold_margin_ps"], msq.HOLD_BUDGET_PS - sw["hold_ps"])

    def test_scan_requires_every_pin_and_both_controls(self):
        scan = json.loads((HERE / "records/scan-2026-12-28/summary.json").read_text())
        self.assertEqual(len(list(ss.timing_rows(scan, "scan"))), 9)
        se = scan["cells"]["SDFHQNx1_se"]["corners"][0]
        se["sweep"]["f"]["hold_margin_ps"] = -1
        rows = {(name, corner): row for name, corner, row in ss.timing_rows(scan, "scan")}
        self.assertEqual(rows["SDFHQNx1_se", se["corner"]]["status"], "fail")
        del scan["negative_controls"]["SDFHQNx1_si_negctl"]
        self.assertFalse(ss.controls_flagged(scan, "scan"))
        del scan["cells"]["SDFHQNx1_si"]
        with self.assertRaisesRegex(ValueError, "missing scan corner request SDFHQNx1_si"):
            list(ss.timing_rows(scan, "scan"))

    def test_item5_envelope_matches_records(self):
        root = HERE.parent.parent
        e = json.loads((root / "manifests" / "t1-item5.envelope.json").read_text())
        self.assertEqual(e["kind"], "model-run")
        rows = {m["spec_row"] for m in e["measurements"]}
        self.assertEqual(rows, {"cell-set", "pvt-corners", "timing-margin"})
        for m in e["measurements"]:
            self.assertIn("limits", m)
        for c in e["corners"]:
            self.assertEqual(len(c["measurements"]), len(e["measurements"]))
        names = {m["name"].split(".")[0] for m in e["measurements"]}
        inventory = json.loads((HERE.parent / "cells.json").read_text())
        expected = {c["name"].removesuffix("_A7S_75t_R") for c in inventory["cells"]
                    if c["source"] == "drawn" and c["cdl"] and c["name"].endswith("_A7S_75t_R")}
        expected.update(("SDFHQNx1_si", "SDFHQNx1_se"))
        self.assertEqual(e["coverage"]["missing_cells"], sorted(expected - names))
        self.assertEqual(names, expected)
        self.assertEqual(e["status"], "pass")
        self.assertTrue(env5.sha(root / "verification/corners/item5-sources.json")
                        == e["provenance"]["input"]["content_hash"])


def write_model_cards(tmp):
    """The three hspice model-card files main() reads, one per corner."""
    cards = Path(tmp) / "cards"
    cards.mkdir()
    for proc, _, _ in mr.CORNERS:
        (cards / f"7nm_{proc.upper()}_160803.pm").write_text(f"* {proc} cards\n")
    return cards


def comb_netlist(base, top):
    """One nmos and one pmos between the first input and the output.

    `tie_pmos_well` must find a floating pmos body (`_3`) to tie to VDD, and
    the INVx1 level control's `disconnect_nmos_gate` must find an nmos gate to
    cut; the tie cells have no inputs, so their devices are gated by VDD.
    """
    inputs, out, _func = mr.CELLS[base]
    gate = inputs[0] if inputs else "VDD"
    ports = list(inputs) + ["VDD", "VSS", out, "vsubs"]
    return (f".SUBCKT {top} {' '.join(ports)}\n"
            f"N_1 {out} {gate} VSS vsubs nmos_rvt L=0.02U NFIN=3\n"
            f"N_2 {out} {gate} VDD _3 pmos_rvt L=0.02U NFIN=3\n"
            ".ENDS\n")


def seq_netlist(base, top):
    """An input transmission gate on D, which `tie_off_input_tg` must find."""
    ports = ["CLK", "D", msq.CELLS[base][0], "VDD", "VSS", "vsubs"]
    return (f".SUBCKT {top} {' '.join(ports)}\n"
            "N_1 D CLK _5 vsubs nmos_rvt L=0.02U NFIN=3\n"
            "N_2 _5 CLK D VDD pmos_rvt L=0.02U NFIN=3\n"
            ".ENDS\n")


def scan_netlist(base, top):
    """Two devices gated by each data input, which `tie_off_gate` must find."""
    ports = ["CLK", "D", "SE", "SI", "VDD", "VSS", "QN", "vsubs"]
    return (f".SUBCKT {top} {' '.join(ports)}\n"
            "N_1 _5 D VSS vsubs nmos_rvt L=0.02U NFIN=3\n"
            "P_2 _5 D VDD VDD pmos_rvt L=0.02U NFIN=3\n"
            "N_3 _6 SI VSS vsubs nmos_rvt L=0.02U NFIN=3\n"
            "P_4 _6 SI VDD VDD pmos_rvt L=0.02U NFIN=3\n"
            ".ENDS\n")


class RequestEnvelopeTest(unittest.TestCase):
    """The one `klt sim` request envelope both halves of item 5 build.

    `mr.sim_request` is shared by make_requests (combinational, decision 0011,
    `timeout_s=600`) and make_seq_requests (sequential, decision 0012,
    `timeout_s=1800`). The committed `*.request.json` files are append-only
    evidence, so the check that matters is byte-level: run each generator's own
    `main()` and compare every request it writes against the committed one. A
    diff here means a generator change has made the recorded sweeps
    irreproducible — a finding, not a test to relax.

    Running `main()` rather than re-deriving the envelope in the test is the
    point: a wrong argument at either call site (this half's timeout, the key
    order its records were written with) has to show up. `osdi_preload` in the
    records is the scratch-relative path common.sh leaves behind
    (verification/normalize_paths.py), so the
    comparison does not depend on the host that ran the sweep.
    """
    OSDI = "scratch/sim/osdi/bsimcmg.osdi"

    def generate(self, half, netlist_for, *extra, load=None):
        """Run `half.main()` under the klt stand-ins and return the request bytes by tag.
        The trial files (sequential half only) are left in `self.trials`, also by tag.

        `load` sets A7S_LOAD_F, the output-load override a matched-load comparison
        record was generated with (#409); None is decision 0011's 1.44 fF."""

        def extract_netlist(gds, top):
            base = Path(gds).stem.removesuffix("_A7S_75t_R")
            return netlist_for(base, top)

        StubKlt(extract_netlist).install(self)
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        work = Path(tmp) / "run"
        argv = [str(Path(tmp) / "layout"), str(write_model_cards(tmp)), self.OSDI, str(work),
                *extra]
        expected_load = float(load) if load else mr.LOAD_F
        with mock.patch.dict(os.environ), contextlib.redirect_stdout(io.StringIO()):
            os.environ.pop("A7S_LOAD_F", None)
            if load is not None:
                os.environ["A7S_LOAD_F"] = str(load)
            half.main(argv)
        requests = {}
        for path in work.glob("*.request.json"):
            tag = path.name.removesuffix(".request.json")
            self.assert_deck_load(work / f"{tag}.tb.spice", expected_load)
            requests[tag] = path.read_bytes()
        self.trials = {p.name.removesuffix(".trials.json"): p.read_bytes()
                       for p in work.glob("*.trials.json")}
        return requests

    def assert_deck_load(self, path, expected):
        loads = re.findall(r"^Cload [yo] 0 (\S+)$", path.read_text(), re.M)
        self.assertEqual([float(value) for value in loads], [expected], path.name)

    def test_matched_load_changes_the_generated_deck(self):
        self.generate(mr, comb_netlist, "INVx2")
        self.generate(mr, comb_netlist, "INVx2", load="2.88e-15")

    def test_regenerates_every_committed_request_byte_for_byte(self):
        for half, netlist, recs, args in ((mr, comb_netlist, RECORDS, ()),
                                          (msq, seq_netlist, SEQ_RECORDS, ()),
                                          (msq, scan_netlist, SCAN_RECORDS, (msq.SCAN,))):
            self.assertTrue(recs)
            got = self.generate(half, netlist, *args)
            for rec in recs:
                requests = sorted(rec.glob("*.request.json"))
                names = {p.name.removesuffix(".request.json") for p in requests}
                self.assertEqual(names, json.loads((rec / "summary.json").read_text())["cells"].keys())
                for path in requests:
                    tag = path.name.removesuffix(".request.json")
                    with self.subTest(request=str(path)):
                        self.assertEqual(got[tag], path.read_bytes())
                        if half == msq:
                            self.assertEqual(self.trials[tag],
                                             (rec / f"{tag}.trials.json").read_bytes())
                        if half == mr:
                            self.assert_deck_load(rec / f"{tag}.tb.spice", mr.LOAD_F)

    def test_replay_drive_requests_and_check_each_recorded_load(self):
        for rec, cells, load, flags in (
            (DRIVE_NOMINAL_ATTEMPT, X2X4 | {"INVx1"}, mr.LOAD_F, []),
            (DRIVE_TT_RECORD, X2X4 | X1_COUNTERPARTS, 2.88e-15, ["--single-corner", "tt"]),
        ):
            generated = self.generate(mr, comb_netlist, *flags, *sorted(cells), load=load)
            paths = {p.name.removesuffix(".request.json"): p for p in rec.glob("*.request.json")}
            self.assertEqual(paths.keys(), generated.keys(), rec)
            for cell, path in paths.items():
                with self.subTest(record=rec.name, cell=cell):
                    self.assertEqual(generated[cell], path.read_bytes())
                    self.assert_deck_load(rec / f"{cell}.tb.spice", load)

    def test_each_half_keeps_its_own_timeout_and_key_order(self):
        comb = {k: json.loads(v) for k, v in self.generate(mr, comb_netlist, "INVx1").items()}
        seq = {k: json.loads(v) for k, v in self.generate(msq, seq_netlist, "DHLx1").items()}
        for req in comb.values():  # decision 0011's key order
            self.assertEqual(req["options"]["timeout_s"], 600)
            self.assertEqual(list(req), ["netlist", "engine", "models", "corners", "exclude",
                                         "analysis", "stimulus", "measurements", "options"])
        for req in seq.values():  # decision 0012's: exclude after options
            self.assertEqual(req["options"]["timeout_s"], 1800)
            self.assertEqual(list(req), ["netlist", "engine", "models", "corners", "analysis",
                                         "stimulus", "measurements", "options", "exclude"])
        for req in list(comb.values()) + list(seq.values()):
            self.assertEqual(req["engine"], "ngspice")
            self.assertEqual(req["models"], {"lib": "asap7_bsimcmg.lib"})
            self.assertEqual(req["corners"]["process"], [p for p, _, _ in mr.CORNERS])
            self.assertEqual(len(req["exclude"]), 27 - len(mr.CORNERS))
            self.assertEqual(req["options"]["osdi_preload"], [self.OSDI])
            self.assertIs(req["options"]["stage_model_inputs"], True)
            self.assertEqual(req["options"]["ngspice_init"], ["set measureprec=9"])

    def test_envelope_is_one_document_for_both_halves(self):
        args = ("X", [{"name": "m"}], [{"source": "v"}], 1e-9, self.OSDI)
        comb = mr.sim_request(*args, mr.TIMEOUT_S)
        seq = mr.sim_request(*args, msq.TIMEOUT_S, exclude_last=True)
        self.assertEqual(set(comb), set(seq))  # same nine keys
        self.assertEqual({k: v for k, v in comb.items() if k != "options"},
                         {k: v for k, v in seq.items() if k != "options"})
        self.assertEqual(comb["options"].pop("timeout_s"), 600)
        self.assertEqual(seq["options"].pop("timeout_s"), 1800)
        self.assertEqual(comb["options"], seq["options"])  # only the timeout differs

    def test_tie_cell_request_has_no_stimulus(self):
        comb = self.generate(mr, comb_netlist, "TIEHIx1", "INVx1")
        self.assertNotIn("stimulus", json.loads(comb["TIEHIx1"]))  # no inputs to drive
        self.assertIn("stimulus", json.loads(comb["INVx1"]))

    def test_single_corner_narrows_both_halves_and_drops_exclude(self):
        one = {"process": ["ss"], "supply_v": {mr.SUPPLY_KEY: [0.63]}, "temperature_c": [100]}
        for half, netlist_for, cell in ((mr, comb_netlist, "INVx1"), (msq, seq_netlist, "DHLx1")):
            for text in self.generate(half, netlist_for, "--single-corner", "ss", cell).values():
                req = json.loads(text)
                self.assertEqual(req["corners"], one)
                # a one-point matrix has no crossed axes, so nothing to exclude
                self.assertNotIn("exclude", req)

    def test_single_corner_flag_is_parsed_the_same_way_by_both_halves(self):
        argv = ["lay", "cards", "osdi", "work", "--single-corner", "ff", "INVx1"]
        self.assertEqual(mr.pop_single_corner(argv), "ff")
        self.assertEqual(argv, ["lay", "cards", "osdi", "work", "INVx1"])  # flag consumed
        self.assertIsNone(mr.pop_single_corner(["lay", "cards", "osdi", "work"]))
        with self.assertRaises(SystemExit):  # not a process section of decision 0011
            mr.pop_single_corner(["lay", "cards", "osdi", "work", "--single-corner", "xx"])
        with self.assertRaises(SystemExit):
            mr.pop_single_corner(["lay", "cards", "osdi", "work", "--single-corner"])
        self.assertIn("--single-corner", mr.__doc__)
        self.assertIn("--single-corner", msq.__doc__)


class SummarizeRecordsTest(unittest.TestCase):
    """Both summarisers regenerate the committed records byte for byte.

    `<cell>.report.json` is the raw `klt` report a summariser read (common.sh
    normalises its host paths afterwards, by plain text substitution) and
    `*.trials.json` is what make_seq_requests.py handed the sequential one. So
    laying the committed reports out again as the `<cell>.request/report.json`
    the sweep reduced, and running each summariser's own `main()` on that, has to
    write the committed `summary.json`, `summary.md` and `<cell>.report.json`
    again, byte for byte — the check RequestEnvelopeTest makes of the generators.
    A diff here means a summariser change has altered a recorded verdict, or the
    format the record is kept in; the records are append-only evidence, so that
    is a finding, not a test to relax.

    The 2026-11-07 comb record predates the timing control (#90) and carries
    neither `timing_control` nor `timing_finding`: every key it does carry must
    come back unchanged.
    """

    def replay(self, rec, half, seq=False):
        """Rebuild `rec`'s reports (and trials) in a scratch dir, run `half.main()` on
        them, and return the records dir it wrote."""
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        for p in sorted(rec.glob("*.report.json")):
            cell = p.name[: -len(".report.json")]
            (tmp / "out" / f"{cell}.request").mkdir(parents=True)
            shutil.copy(p, tmp / "out" / f"{cell}.request" / "report.json")
            if seq:
                (tmp / "work").mkdir(exist_ok=True)
                shutil.copy(rec / f"{cell}.trials.json", tmp / "work" / f"{cell}.trials.json")
        dirs = [tmp / "out"] + ([tmp / "work"] if seq else []) + [tmp / "rec"]
        with contextlib.redirect_stdout(io.StringIO()):
            half.main([str(d) for d in dirs])
        return tmp / "rec"

    def check_regenerated(self, rec, fresh):
        """Everything the committed record `rec` says, the regenerated `fresh` says identically."""
        self.assertEqual((fresh / "summary.md").read_bytes(), (rec / "summary.md").read_bytes())
        committed = (rec / "summary.json").read_bytes()
        regenerated = (fresh / "summary.json").read_bytes()
        if rec == HERE / "records" / "2026-11-07" / "run":
            legacy_fields = json.loads(regenerated)
            for key in ("timing_control", "timing_finding"):
                self.assertIn(key, legacy_fields)
                del legacy_fields[key]
            self.assertEqual(legacy_fields, json.loads(committed))
        else:
            self.assertEqual(regenerated, committed)
        for p in sorted(rec.glob("*.report.json")):
            self.assertEqual((fresh / p.name).read_bytes(), p.read_bytes(), p.name)

    def test_batch_manifest_requires_every_requested_member_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / "INVx1").mkdir()
            (out / "set-manifest.json").write_text(json.dumps({"requests": [
                {"request": "INVx1.request.json", "dir": str(out / "INVx1")}]}))
            with self.assertRaises(FileNotFoundError):
                list(sm.load_reports(out, out))
            (out / "INVx1/report.json").write_text('{"status": "pass"}')
            self.assertEqual(list(sm.load_reports(out, out)), [("INVx1", {"status": "pass"})])

    def test_regenerates_every_comb_summary_byte_for_byte(self):
        n = 0
        for run in RECORDS:
            with self.subTest(run=str(run)):
                self.check_regenerated(run, self.replay(run, sm))
                n += 1
        self.assertGreater(n, 0, "no committed comb record to regenerate")

    def test_drive_tt_replays_and_improves_over_matched_x1(self):
        self.check_regenerated(DRIVE_TT_RECORD, self.replay(DRIVE_TT_RECORD, sm))
        summary = json.loads((DRIVE_TT_RECORD / "summary.json").read_text())
        self.assertTrue(summary["all_cells_pass"])
        self.assertTrue(summary["negative_control"]["flagged_at_all_corners"])
        self.assertTrue(summary["timing_control"]["flagged"])
        delays = {}
        for name in X2X4 | X1_COUNTERPARTS:
            report = json.loads((DRIVE_TT_RECORD / f"{name}.report.json").read_text())
            self.assertEqual(report["environment"]["backend"]["resolved"], "local")
            self.assertEqual(report["provenance"]["input"]["content_hash"],
                             env5.sha(DRIVE_TT_RECORD / f"{name}.tb.spice"))
            closure = {entry["sha256"] for entry in report["environment"]["netlist_closure"]}
            self.assertIn(env5.sha(DRIVE_TT_RECORD / f"{name}.osdi.spice").removeprefix("sha256:"), closure)
            corner, = summary["cells"][name]["corners"]
            self.assertEqual((corner["corner"], corner["status"]), (CORNER_IDS[0], "pass"))
            self.assertGreater(corner["levels_checked"], 0)
            self.assertEqual(corner["levels_failed"], [])
            self.assertGreater(corner["arcs_measured"], 0)
            delays[name] = corner["worst_arc_delay_s"]
        self.assertTrue(any(delays[v] < delays[v.rsplit("x", 1)[0] + "x1"] for v in X2X4))

    def test_regenerates_every_seq_summary_byte_for_byte(self):
        n = 0
        for rec in SEQ_RECORDS:
            with self.subTest(rec=str(rec)):
                self.check_regenerated(rec, self.replay(rec, ss, seq=True))
                n += 1
        self.assertGreater(n, 0, "no committed seq record to regenerate")


if __name__ == "__main__":
    unittest.main()
