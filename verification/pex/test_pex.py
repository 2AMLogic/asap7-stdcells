"""Self-test: harness plans, record checker and its negative controls (offline).

    python3 -I verification/pex/test_pex.py

All self-tests at once: python3 verification/run_selftests.py
(pnpm run check:ci).

pex_testbench reaches klayout_tools only through bsimcmg_env, which imports it
inside the functions that call it, so no klt interpreter is needed. A mutated
record that the checker accepts fails this test.
"""
import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_pex_records as chk  # noqa: E402
import pex_testbench as pm  # noqa: E402
import run_pex  # noqa: E402

REC = HERE / "records" / "2026-12-25"
# The x2/x4 drive cells (issue #409) were extracted in their own dated record;
# their unchanged neighbours keep the 2026-12-25 one.
X2X4 = {"INVx2", "INVx4", "BUFx2", "BUFx4", "NAND2x2", "NOR2x2"}
X2X4_REC = HERE / "records" / "2026-12-28"
STALE_REC = HERE / "records" / "2026-11-07"


def rec_for(cell):
    return X2X4_REC if cell in X2X4 else REC


class Plans(unittest.TestCase):
    def test_every_cell_has_a_plan_and_checks(self):
        for cell in pm.CELLS:
            plan = pm.make_plan(cell)
            self.assertTrue(plan.checks, cell)
            cards = pm.meas_cards(plan)
            self.assertEqual(len({c["name"] for c in cards}), len(cards), cell)

    def test_unknown_cell_stops_before_model_or_record_writes(self):
        for selection in (["INVx22"], ["INVx2", "INVx22"]):
            with self.subTest(selection=selection), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                err = io.StringIO()
                with contextlib.redirect_stderr(err):
                    rc = run_pex.main([tmp, d / "cards", d / "osdi", d / "records", *selection])
                self.assertNotEqual(rc, 0)
                self.assertIn("INVx22", err.getvalue())
                self.assertEqual(list(d.iterdir()), [])

    def test_comb_vectors_and_arcs(self):
        for cell, (ins, _o, fn) in pm.COMB.items():
            plan = pm.make_plan(cell)
            self.assertEqual(len(plan.delays), 2 * len(ins), cell)
            self.assertGreaterEqual(len(plan.checks), 2**len(ins), cell)
        # NAND2: A->Y is measured with B high, so Y falls on A rising
        names = [d[0] for d in pm.make_plan("NAND2x1").delays]
        self.assertEqual(names[:2], ["tpd_A_r2f", "tpd_A_f2r"])

    def test_ties_have_no_arc(self):
        for cell in pm.TIES:
            self.assertEqual(pm.make_plan(cell).delays, [])

    def test_deck_binds_pins_by_name(self):
        plan = pm.make_plan("NAND2x1")
        deck = pm.build_deck("NAND2x1", plan, "d.spice", ["A", "B", "VDD", "VSS", "Y", "vsubs"])
        self.assertIn("Xdut in_A in_B vdd 0 out 0 NAND2x1_A7S_75t_R", deck)

    def test_level_checks_are_limited(self):
        plan = pm.make_plan("INVx1")
        limits = [c["limits"] for c in pm.meas_cards(plan) if c["name"].startswith("chk_")]
        self.assertEqual(limits[:2], [{"min": pm.HIGH_MIN}, {"max": pm.LOW_MAX}])


@unittest.skipUnless(REC.is_dir(), "no committed records")
class Records(unittest.TestCase):
    def test_committed_records_pass(self):
        self.assertEqual(chk.check(REC), [])

    @unittest.skipUnless(X2X4_REC.is_dir(), "no x2/x4 record")
    def test_committed_x2x4_record_passes(self):
        self.assertEqual(chk.check(X2X4_REC), [])

    def test_records_use_testbench_mode(self):
        for cell in pm.CELLS:
            doc = json.loads((rec_for(cell) / cell / "tied.json").read_text())
            self.assertEqual(doc["measurement"]["mode"], "testbench", cell)

    def test_checker_names_stale_cells(self):
        errs = chk.check(STALE_REC)
        self.assertTrue(all("stale record" in e for e in errs), errs)
        self.assertEqual(sorted(e.split(":")[0] for e in errs),
                         ["AOI21x1", "DFFHQNx1", "DHLx1", "NOR2x1", "OAI21x1"])

    def test_checker_rejects_stale_input_hash(self):
        for report in ("extract-only", "untied", "tied"):
            def fn(r, report=report):
                path = r / "INVx1" / f"{report}.json"
                doc = json.loads(path.read_text())
                doc["provenance"]["input"]["content_hash"] = "sha256:" + "0" * 64
                path.write_text(json.dumps(doc))

            errs = self._mutated(fn)
            self.assertEqual(len(errs), 1, errs)
            self.assertIn("INVx1: stale record", errs[0])

    def _mutated(self, fn):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        rec = tmp / "r"
        shutil.copytree(REC, rec)
        fn(rec)
        return chk.check(rec)

    def test_checker_rejects_mutations(self):
        def edit(path, f):
            doc = json.loads(path.read_text())
            f(doc)
            path.write_text(json.dumps(doc))

        cases = {
            "controls only": lambda r: edit(r / "summary.json", lambda d: d.update(cells=[])),
            "failed row": lambda r: edit(r / "INVx1" / "tied.json",
                                         lambda d: d.update(status="fail")),
            "null delta": lambda r: edit(r / "INVx1" / "tied.json",
                                         lambda d: next(
                                             x for x in d["delta"]
                                             if x["spec_row"].startswith("tpd_")
                                         ).update(delta_pct=None)),
            "control not simulated": lambda r: edit(
                r / "negative-controls" / "nand2-open-input-A" / "NAND2x1" / "tied.json",
                lambda d: d.update(pin_order_mismatch={"detail": "x"})),
            "edited dut": lambda r: (r / "INVx1" / "dut.spice").write_text("*\n"),
            "edited testbench": lambda r: (r / "INVx1" / "tb.spice").write_text("*\n"),
            "edited request": lambda r: (r / "INVx1" / "req.json").write_text("{}\n"),
            "unbiased": lambda r: edit(r / "NAND2x1" / "tied.json",
                                       lambda d: d["body_bias"].update(status="unbiased")),
            "missing report": lambda r: (r / "NOR2x1" / "untied.json").unlink(),
            "control not flagged": lambda r: edit(
                r / "summary.json",
                lambda d: d["negative_controls"][0].update(flagged=False)),
            "control passes": lambda r: edit(
                r / "summary.json",
                lambda d: d["negative_controls"][0].update(tied_status="pass")),
        }
        for name, fn in cases.items():
            self.assertTrue(self._mutated(fn), name)


if __name__ == "__main__":
    unittest.main()
