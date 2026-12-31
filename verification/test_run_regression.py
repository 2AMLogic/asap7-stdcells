"""Self-check for run_regression.py: runs without klt or the PDK.

    python3 -m unittest verification.test_run_regression   (from the repo root)
    python3 verification/test_run_regression.py

All self-tests at once: python3 verification/run_selftests.py
(pnpm run check:ci).
"""
import contextlib
import copy
import hashlib
import io
import json
import os
import shutil
import sys
import tarfile
import tempfile
import threading
import types
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_family_gate_negctl as negctl  # noqa: E402
import regression_cases as rc  # noqa: E402
import regression_summary as rs  # noqa: E402
import regression_verify as rv  # noqa: E402
import run_regression as rr  # noqa: E402
import klt_helper  # noqa: E402  # AC: imports with no klayout installed and no stub

CDL = ".SUBCKT INVx1_X A VDD VSS Y\nMM0 Y A VSS VSS nmos_rvt w=81.0n l=20n nfin=3\nMM1 Y A VDD VDD pmos_rvt w=81.0n l=20n nfin=3\n.ENDS\n"


class FakeKlt:
    """Stands in for the klt CLI. `drc`/`lvs` map a stem to an envelope status."""

    exe = "klt"
    install_dir = "/deck"  # the directory the fake klt is "installed" in: scrub tags it

    def __init__(self, drc="clean", lvs="match", control_drc="violations", control_lvs="mismatch", error=False,
                 bad_case=None, grid="pass", control_grid="fail", redrawn=b"drawn-gds", lef="PASS",
                 anchored_pins=("A", "Y", "VDD")):
        self.anchored_pins = anchored_pins
        self.lef = lef
        self.s = {"drc": drc, "lvs": lvs, "cdrc": control_drc, "clvs": control_lvs}
        self.error = error
        self.bad_case = bad_case
        self.grid_status = {"clean": grid, "control": control_grid}
        self.redrawn = redrawn
        self.placed = []
        self.injects = []
        self.requests = []

    def info(self):
        return {"deck_path": self.install_dir + "/asap7.drc", "rule_count": 263, "klayout": "0.0",
                "rules": ["M1.S.1", "M1.S.2", "FIN.W.1"]}

    def scrub(self, obj):
        return json.loads(json.dumps(obj).replace(self.install_dir + "/", "<klt-install>/"))

    def place(self, libs, rows, out, top="CASE_TOP", rail_labels=False):
        self.placed.append((libs, rows, Path(out).name))
        Path(out).write_bytes(b"placed")

    def grid(self, src, cell):
        status = self.grid_status["control" if "ctl" in Path(src).name else "clean"]
        return {"status": status, "failed": [] if status == "pass" else ["GATE.X"], "checks": []}

    def redraw(self, script, out):
        Path(out).write_bytes(self.redrawn)

    def lef_check(self, work):
        return {"lef": "layout/A7S_75t_R.lef", "reproducible": self.lef, "result": "PASS" if self.lef == "PASS" else "FAIL",
                "check": {"result": "PASS", "cells": {}}}

    def version(self):
        return "0.0.test"

    def extract(self, src, cell, out, inject=None):
        self.injects.append(inject)
        Path(out).write_bytes(b"gds")

    def extract_report(self, gds, cell, netlist=None):
        return {"status": "extracted", "device_count": 2,
                "devices": [{"class": "nmos_rvt", "params": {"nfin": 3}}, {"class": "pmos_rvt", "params": {"nfin": 3}}]}, ""

    def layers(self, src):
        return []

    def vt_markers(self, src):
        return {"markers": {}, "overlaps": []}

    def run(self, cmd, request):
        self.requests.append((cmd, copy.deepcopy(request)))
        if self.error:
            return None, "boom"
        is_control = "ctl" in json.dumps(request)
        if cmd == "drc":
            status = self.s["cdrc" if is_control else "drc"]
            if self.bad_case and self.bad_case in json.dumps(request):
                status = "violations"
            counts = {"M1.S.2": 1} if status == "violations" else {}
            if "deck_vars" in request and status == "violations":
                counts = {"GATE.GRID.1": 4}
            return {"status": status, "rule_counts": counts,
                    "coverage_assertion": {"satisfied": True},
                    "coverage": {"layers_in_stream_without_rules": [], "rules_skipped": [], "deck_scope": []},
                    "provenance": {"deck": {"content_hash": "sha256:d"}}}, ""
        status = self.s["clvs" if is_control else "lvs"]
        env = {"status": status, "category_counts": {}, "power_connectivity": {"status": "unchecked"}}
        if status == "match" and request["options"].get("anchor_top_level_pins"):
            env["top_level_pin_anchoring"] = {"enabled": True, "anchored_pin_count": len(self.anchored_pins)}
            env["mismatches"] = [{"category": "topology.top_level_pins_anchored", "severity": "warning",
                                  "details": {"pins": list(self.anchored_pins)}}]
        return env, ""


DRAWN = {"name": "INVx1_D", "source": "drawn", "gds": "layout/D.gds", "cdl": "design/D.cdl", "script": "design/draw_D.py"}
DRAWN_CONTROLS = [
    {"id": "ctl-d-drc", "kind": "drc_inject_box", "base_cell": "INVx1_D", "layer": [1, 0], "box_dbu": [0, 0, 1, 1],
     "expect_rule": "M1.S.2"},
    {"id": "ctl-d-lvs", "kind": "lvs_nfin", "base_cell": "INVx1_D", "nfin_delta": 1},
    {"id": "ctl-d-grid", "kind": "grid_offset", "base_cell": "INVx1_D", "layer": [7, 0], "dx_nm": 1, "dy_nm": 0,
     "expect_check": "GATE.X"},
]


def scratch_dir(test):
    directory = tempfile.TemporaryDirectory()
    test.addCleanup(directory.cleanup)
    return Path(directory.name)


class RegressionCheckout(unittest.TestCase):
    """A private checkout containing the pinned GDS and CDL used by the harness."""

    def setUp(self):
        self.tmp = scratch_dir(self).resolve()
        paths = unittest.mock.patch.multiple(rr, HERE=self.tmp / "verification", REPO=self.tmp)
        paths.start()
        self.addCleanup(paths.stop)
        self.pdk_dir = rr.HERE / ".pdk" / "lambdapdk-1"
        self.pdk_dir.mkdir(parents=True)
        files = {}
        for key, name, data in (("gds", "l.gds.gz", b"gds"), ("cdl", "l.cdl", CDL.encode())):
            (self.pdk_dir / name).write_bytes(data)
            files[key] = {"member": f"top/{name}", "sha256": hashlib.sha256(data).hexdigest()}
        self.pdk = {"name": "t", "version": "1", "asap7_release": "r",
                    "tarball_sha256": "x", "files": files}


class SymlinkedTempdirTest(RegressionCheckout):
    def setUp(self):
        parent = scratch_dir(self)
        self.real_tmpdir = parent / "real"
        self.real_tmpdir.mkdir()
        linked = parent / "linked"
        linked.symlink_to(self.real_tmpdir, target_is_directory=True)
        with unittest.mock.patch.object(tempfile, "tempdir", str(linked)):
            super().setUp()

    def test_checkout_uses_resolved_paths(self):
        self.assertEqual(rr.REPO.parent, self.real_tmpdir.resolve())
        self.assertEqual(rr.HERE, rr.REPO / "verification")


class RunRegressionTest(RegressionCheckout):
    def setUp(self):
        super().setUp()
        for sub, name, data in (("layout", "D.gds", b"drawn-gds"), ("design", "D.cdl", CDL.replace("INVx1_X", "INVx1_D").encode()),
                                ("design", "draw_D.py", b"# script")):
            (self.tmp / sub).mkdir(exist_ok=True)
            (self.tmp / sub / name).write_bytes(data)
        self.cfg = {
            "pdk": self.pdk,
            "lvs_options": {},
            "cell_lvs_options": {"anchor_top_level_pins": True},
            "cells": [
                {"name": "INVx1_X", "source": "shipped", "gds": "gds", "cdl": "cdl"},
                {"name": "TAP_X", "source": "shipped", "gds": "gds", "cdl": None, "lvs_na": "no devices"},
            ],
            "controls": [
                {"id": "ctl-drc", "kind": "drc_inject_box", "base_cell": "INVx1_X", "layer": [1, 0],
                 "box_dbu": [0, 0, 1, 1], "expect_rule": "M1.S.2"},
                {"id": "ctl-lvs", "kind": "lvs_nfin", "base_cell": "INVx1_X", "nfin_delta": 1},
            ],
        }

    def go(self, klt, cfg=None, record_id="r1", extra=()):
        cells = self.tmp / "cells.json"
        cells.write_text(json.dumps(cfg or self.cfg))
        return rr.main(["--cells", str(cells), "--record-id", record_id, *extra], klt=klt)

    def test_all_pass_writes_record(self):
        self.assertEqual(self.go(FakeKlt()), 0)
        rec = rr.HERE / "records" / "r1"
        manifest = json.loads((rec / "manifest.json").read_text())
        self.assertEqual(manifest["overall"], "PASS")
        self.assertEqual(manifest["klt_version"], "0.0.test")
        self.assertEqual([c["result"] for c in manifest["controls"]], ["CAUGHT", "CAUGHT"])
        self.assertTrue((rec / "INVx1_X" / "drc.json").is_file())
        self.assertTrue((rec / "INVx1_X" / "lvs.json").is_file())
        self.assertTrue((rec / "summary.md").is_file())

    def test_envelope_paths_under_checkout_are_repo_relative(self):
        class Abs(FakeKlt):
            def run(self, cmd, request):
                env, err = super().run(cmd, request)
                env["file"] = str(rr.REPO / "verification" / ".work" / "x.gds")
                env["deck"] = "/deck/asap7.drc"
                return env, err

        self.assertEqual(self.go(Abs()), 0)
        env = json.loads((rr.HERE / "records" / "r1" / "INVx1_X" / "drc.json").read_text())
        self.assertEqual(env["file"], "verification/.work/x.gds")
        self.assertEqual(env["deck"], "<klt-install>/asap7.drc")

    def test_record_names_the_klt_install_by_tag_and_klt_ran_the_real_path(self):
        """The request and envelope on disk tag the deck; the request klt ran carried the path."""
        klt = FakeKlt()
        self.assertEqual(self.go(klt), 0)
        rec = rr.HERE / "records" / "r1"
        drc = [r for c, r in klt.requests if c == "drc"]
        self.assertTrue(drc and all(r["deck_file"] == "/deck/asap7.drc" for r in drc))
        for saved in (rec / "INVx1_X" / "drc.request.json", rec / "controls" / "ctl-drc" / "drc.request.json"):
            self.assertEqual(json.loads(saved.read_text())["deck_file"], "<klt-install>/asap7.drc")
        manifest = json.loads((rec / "manifest.json").read_text())
        self.assertEqual(manifest["deck"], {"path": "<klt-install>/asap7.drc", "rule_categories": 263})
        self.assertIn("`<klt-install>/asap7.drc`", (rec / "summary.md").read_text())

    def test_klt_installed_under_the_checkout_is_tagged_not_made_repo_relative(self):
        """The scrub runs before repo_relative: a venv inside the checkout is a tag, never a path that exists nowhere else."""
        under = rr.REPO / ".venv" / "lib" / "site-packages"

        class VenvKlt(FakeKlt):
            install_dir = str(under)

        self.assertEqual(self.go(VenvKlt()), 0)
        manifest = json.loads((rr.HERE / "records" / "r1" / "manifest.json").read_text())
        self.assertEqual(manifest["deck"]["path"], "<klt-install>/asap7.drc")

    def test_failing_scrub_is_a_setup_error(self):
        class Broken(FakeKlt):
            def scrub(self, obj):
                raise rr.SetupError("klt helper scrub failed: no scrub_payload in this klt")

        self.assertEqual(self.go(Broken()), 2)

    def test_missed_drc_control_fails_run(self):
        self.assertEqual(self.go(FakeKlt(control_drc="clean")), 1)

    def multi_box_cfg(self):
        """The base config with its one DRC control replaced by a `boxes_dbu` one."""
        cfg = copy.deepcopy(self.cfg)
        cfg["controls"] = [c for c in cfg["controls"] if c["kind"] != "drc_inject_box"] + [
            {"id": "ctl-drc-multi", "kind": "drc_inject_box", "base_cell": "INVx1_X", "layer": [11, 0],
             "boxes_dbu": [[0, 0, 1, 1], [2, 2, 3, 3]], "expect_rule": "M1.S.2"},
        ]
        return cfg

    def test_multi_box_control_is_caught_and_passes_every_box(self):
        klt = FakeKlt()
        self.assertEqual(self.go(klt, self.multi_box_cfg()), 0)
        ctl = next(c for c in self.manifest()["controls"] if c["id"] == "ctl-drc-multi")
        self.assertEqual(ctl["result"], "CAUGHT")
        self.assertFalse(ctl["fires_on_clean_cell"])
        self.assertIn({"layer": [11, 0], "boxes": [[0, 0, 1, 1], [2, 2, 3, 3]]}, klt.injects)

    def test_single_box_control_still_passes_one_box(self):
        klt = FakeKlt()
        self.assertEqual(self.go(klt), 0)
        self.assertIn({"layer": [1, 0], "box": [0, 0, 1, 1]}, klt.injects)

    def test_control_with_both_box_keys_fails_the_run(self):
        cfg = self.multi_box_cfg()
        cfg["controls"][-1]["box_dbu"] = [0, 0, 1, 1]
        self.assertEqual(self.go(FakeKlt(), cfg), 1)

    def shape_group_cfg(self):
        """The base config with its one DRC control replaced by a `shapes_dbu` one: boxes on two layers."""
        shapes = [{"layer": [21, 0], "boxes": [[1, 1, 2, 2]]}, {"layer": [20, 0], "boxes": [[0, 0, 1, 1], [2, 2, 3, 3]]}]
        cfg = copy.deepcopy(self.cfg)
        cfg["controls"] = [c for c in cfg["controls"] if c["kind"] != "drc_inject_box"] + [
            {"id": "ctl-drc-shapes", "kind": "drc_inject_box", "base_cell": "INVx1_X", "shapes_dbu": shapes, "expect_rule": "M1.S.2"},
        ]
        return cfg

    def test_shape_group_control_is_caught_and_passes_every_group(self):
        klt = FakeKlt()
        self.assertEqual(self.go(klt, self.shape_group_cfg()), 0)
        ctl = next(c for c in self.manifest()["controls"] if c["id"] == "ctl-drc-shapes")
        self.assertEqual(ctl["result"], "CAUGHT")
        self.assertFalse(ctl["fires_on_clean_cell"])
        self.assertIn({"groups": [{"layer": [21, 0], "boxes": [[1, 1, 2, 2]]},
                                  {"layer": [20, 0], "boxes": [[0, 0, 1, 1], [2, 2, 3, 3]]}]}, klt.injects)

    def test_control_with_shapes_and_a_box_key_fails_the_run(self):
        cfg = self.shape_group_cfg()
        cfg["controls"][-1]["box_dbu"] = [0, 0, 1, 1]
        self.assertEqual(self.go(FakeKlt(), cfg), 1)

    def test_shape_group_without_boxes_fails_the_run(self):
        cfg = self.shape_group_cfg()
        cfg["controls"][-1]["shapes_dbu"] = [{"layer": [21, 0]}]
        self.assertEqual(self.go(FakeKlt(), cfg), 1)

    def test_missed_lvs_control_fails_run(self):
        self.assertEqual(self.go(FakeKlt(control_lvs="match")), 1)

    def test_drc_violation_fails_run(self):
        self.assertEqual(self.go(FakeKlt(drc="violations")), 1)

    def test_lvs_mismatch_with_clean_drc_fails_run(self):
        self.assertEqual(self.go(FakeKlt(lvs="mismatch")), 1)

    def test_klt_error_fails_run(self):
        self.assertEqual(self.go(FakeKlt(error=True)), 1)

    def test_refuses_to_overwrite_record(self):
        self.assertEqual(self.go(FakeKlt()), 0)
        marker = rr.HERE / "records" / "r1" / "manifest.json"
        before = marker.read_text()
        self.assertEqual(self.go(FakeKlt(drc="violations")), 2)
        self.assertEqual(marker.read_text(), before)

    def test_parallel_jobs_matches_serial_manifest_and_order(self):
        self.assertEqual(self.go(FakeKlt(), record_id="r-serial", extra=["--jobs", "1"]), 0)
        self.assertEqual(self.go(FakeKlt(), record_id="r-par", extra=["--jobs", "4"]), 0)
        m_serial = json.loads((rr.HERE / "records" / "r-serial" / "manifest.json").read_text())
        m_par = json.loads((rr.HERE / "records" / "r-par" / "manifest.json").read_text())
        for m in (m_serial, m_par):
            m.pop("record_id", None)
            m.pop("utc", None)
        self.assertEqual(m_par, m_serial)
        self.assertEqual([c["cell"] for c in m_par["cells"]], ["INVx1_X", "TAP_X"])
        self.assertEqual([c["id"] for c in m_par["controls"]], ["ctl-drc", "ctl-lvs"])

    def test_parallel_jobs_runs_cells_concurrently(self):
        barrier = threading.Barrier(2, timeout=5.0)

        class ConcurrentKlt(FakeKlt):
            def run(self, cmd, request):
                if cmd == "drc" and "ctl" not in json.dumps(request):
                    barrier.wait()
                return super().run(cmd, request)

        self.assertEqual(self.go(ConcurrentKlt(), record_id="r-concurrent", extra=["--jobs", "2"]), 0)

    def test_invalid_jobs_is_setup_error(self):
        self.assertEqual(self.go(FakeKlt(), extra=["--jobs", "0"]), 2)

    def test_missing_cdl_is_setup_error(self):
        (rr.HERE / ".pdk" / "lambdapdk-1" / "l.cdl").unlink()
        self.assertEqual(self.go(FakeKlt()), 2)

    def test_pdk_hash_mismatch_is_setup_error(self):
        (rr.HERE / ".pdk" / "lambdapdk-1" / "l.cdl").write_text("tampered")
        self.assertEqual(self.go(FakeKlt()), 2)

    def test_klt_not_on_path_is_setup_error(self):
        self.assertEqual(self.go(None, extra=["--klt", "klt-does-not-exist-xyz"]), 2)

    def test_shebangless_klt_is_setup_error(self):
        # the shebang resolver's SetupError failure mode stays at this call site
        saved = os.environ.pop("KLT_PYTHON", None)
        klt = self.tmp / "klt-no-shebang"
        klt.write_text("print('not a script')\n")
        klt.chmod(0o755)
        try:
            self.assertEqual(self.go(None, extra=["--klt", str(klt)]), 2)
        finally:
            if saved is not None:
                os.environ["KLT_PYTHON"] = saved

    def test_known_gap_does_not_fail_but_unexpected_pass_does(self):
        cfg = copy.deepcopy(self.cfg)
        cfg["cells"][1]["known_drc_gap"] = "tool aborts"
        self.assertEqual(self.go(FakeKlt(error=False), cfg, "r1"), 1)  # TAP got a verdict: news
        self.assertEqual(json.loads((rr.HERE / "records" / "r1" / "manifest.json").read_text())["cells"][1]["drc"],
                         "UNEXPECTED-PASS")

    def gap_cfg(self, **gap):
        """The base config with its DRC control expecting a rule the fake deck does not declare."""
        cfg = copy.deepcopy(self.cfg)
        cfg["controls"] = [c for c in cfg["controls"] if c["kind"] != "drc_inject_box"] + [
            {"id": "ctl-gap", "kind": "drc_inject_box", "base_cell": "INVx1_X", "layer": [21, 0],
             "box_dbu": [432, 864, 504, 936], "expect_rule": "V1.M1.EN.1",
             "known_drc_gap": {"rule": "V1.M1.EN.1", "since_klt": "1.2.0",
                               "issue": "example/klayout-tools#1", **gap}}]
        return cfg

    def gap_control(self, record_id="r1"):
        return next(c for c in self.manifest(record_id)["controls"] if c["id"] == "ctl-gap")

    def old_klt(self, cls=FakeKlt, version="0.9.3.dev27+gabc", **kw):
        """A fake klt older than the gap's `since_klt` (1.2.0)."""
        klt = cls(**kw)
        klt.version = lambda: version
        return klt

    def test_control_for_a_rule_this_deck_does_not_declare_is_a_known_gap(self):
        cfg = self.gap_cfg()
        self.assertEqual(self.go(self.old_klt(), cfg), 0)
        ctl = self.gap_control()
        self.assertEqual(ctl["result"], "KNOWN-GAP")
        self.assertEqual(ctl["known_drc_gap"], cfg["controls"][-1]["known_drc_gap"])
        self.assertEqual(ctl["observed"]["rule_counts"], {"M1.S.2": 1})  # the control ran; its rule is absent
        self.assertTrue((rr.HERE / "records" / "r1" / "controls" / "ctl-gap" / "drc.json").is_file())
        self.assertIn("KNOWN-GAP control ctl-gap: this deck does not declare its rule `V1.M1.EN.1`",
                      (rr.HERE / "records" / "r1" / "summary.md").read_text())

    def test_known_gap_note_follows_the_controls_table(self):
        cfg = self.gap_cfg()
        cfg["controls"] = cfg["controls"][-1:] + cfg["controls"][:-1]  # the gap control first
        self.assertEqual(self.go(self.old_klt(), cfg), 0)
        lines = (rr.HERE / "records" / "r1" / "summary.md").read_text().splitlines()
        gap_row = next(i for i, x in enumerate(lines) if x.startswith("| ctl-gap | INVx1_X | KNOWN-GAP |"))
        row = next(i for i, x in enumerate(lines) if x.startswith("| ctl-lvs |"))
        note = next(i for i, x in enumerate(lines) if x.startswith("KNOWN-GAP control ctl-gap"))
        self.assertEqual(row, gap_row + 1)  # a note between rows would end the table
        self.assertLess(row, note)

    def test_control_without_the_gap_entry_stays_missed(self):
        cfg = self.gap_cfg()
        del cfg["controls"][-1]["known_drc_gap"]
        self.assertEqual(self.go(self.old_klt(), cfg), 1)
        self.assertEqual(self.gap_control()["result"], "MISSED")

    def test_gap_entry_naming_another_rule_does_not_apply(self):
        self.assertEqual(self.go(self.old_klt(), self.gap_cfg(rule="M1.S.9")), 1)
        self.assertEqual(self.gap_control()["result"], "MISSED")

    def test_gap_entry_without_its_issue_does_not_apply(self):
        for i, gap in enumerate(({"issue": ""}, {"issue": None}, {"issue": " "})):
            with self.subTest(gap=gap):
                self.assertEqual(self.go(self.old_klt(), self.gap_cfg(**gap), f"r{i}"), 1)
                self.assertEqual(self.gap_control(f"r{i}")["result"], "MISSED")
        cfg = self.gap_cfg()
        del cfg["controls"][-1]["known_drc_gap"]["issue"]
        self.assertEqual(self.go(self.old_klt(), cfg, "r9"), 1)
        self.assertEqual(self.gap_control("r9")["result"], "MISSED")

    def test_known_gap_needs_a_klt_older_than_the_release_that_declares_the_rule(self):
        older, not_older = ("1.2.0.dev3+gabc", "1.1.9", "0.10.1.dev344+g6ad57488f318"), ("1.2.0", "1.2.0+gabc", "1.9.0", "unknown", "")
        for i, version in enumerate(older):
            with self.subTest(version=version):
                self.assertEqual(self.go(self.old_klt(version=version), self.gap_cfg(), f"o{i}"), 0)
                self.assertEqual(self.gap_control(f"o{i}")["result"], "KNOWN-GAP")
        for i, version in enumerate(not_older):
            with self.subTest(version=version):
                self.assertEqual(self.go(self.old_klt(version=version), self.gap_cfg(), f"n{i}"), 1)
                self.assertEqual(self.gap_control(f"n{i}")["result"], "MISSED")

    def test_known_gap_needs_the_deck_to_lack_the_rule(self):
        class Declares(FakeKlt):
            def info(self):
                return {**super().info(), "rules": ["M1.S.1", "M1.S.2", "FIN.W.1", "V1.M1.EN.1"]}

        self.assertEqual(self.go(self.old_klt(Declares), self.gap_cfg()), 1)  # declared, and the control still did not fire it
        self.assertEqual(self.gap_control()["result"], "MISSED")

    def test_deck_without_a_rule_list_gets_no_known_gap(self):
        class NoRules(FakeKlt):
            def info(self):
                return {"deck_path": "/deck/asap7.drc", "rule_count": 263, "klayout": "0.0"}

        self.assertEqual(self.go(self.old_klt(NoRules), self.gap_cfg()), 1)
        self.assertEqual(self.gap_control()["result"], "MISSED")

    def test_known_gap_control_is_caught_when_the_deck_flags_it(self):
        class Flags(FakeKlt):
            def run(self, cmd, request):
                env, err = super().run(cmd, request)
                if cmd == "drc" and env and env["status"] == "violations":
                    env["rule_counts"] = {"V1.M1.EN.1": 2}
                return env, err

        self.assertEqual(self.go(self.old_klt(Flags), self.gap_cfg()), 0)
        self.assertEqual((self.gap_control()["result"], "known_drc_gap" in self.gap_control()), ("CAUGHT", False))

    def test_known_gap_control_that_errors_is_not_a_known_gap(self):
        class ControlError(FakeKlt):
            def run(self, cmd, request):
                if "ctl" in json.dumps(request):
                    return None, "boom"
                return super().run(cmd, request)

        self.assertEqual(self.go(self.old_klt(ControlError), self.gap_cfg()), 1)
        self.assertEqual((self.gap_control()["result"], "known_drc_gap" in self.gap_control()), ("MISSED", False))
        self.assertEqual((self.gap_control()["observed"]["status"], self.gap_control()["fires_on_clean_cell"]), (None, False))

    def test_rule_firing_on_the_clean_cell_is_not_a_known_gap(self):
        class OnClean(FakeKlt):
            def run(self, cmd, request):
                env, err = super().run(cmd, request)
                if cmd == "drc" and env and "ctl" not in json.dumps(request):
                    env["rule_counts"] = {"V1.M1.EN.1": 1}
                return env, err

        self.assertEqual(self.go(self.old_klt(OnClean), self.gap_cfg()), 1)
        ctl = self.gap_control()
        self.assertEqual((ctl["result"], ctl["fires_on_clean_cell"], "known_drc_gap" in ctl), ("MISSED", True, False))

    def test_known_gap_control_exercises_nothing(self):
        cfg = self.drawn_cfg()
        cfg["controls"].append({"id": "ctl-d-gap", "kind": "drc_inject_box", "base_cell": "INVx1_D", "layer": [21, 0],
                                "box_dbu": [432, 864, 504, 936], "expect_rule": "V1.M1.EN.1",
                                "known_drc_gap": {"rule": "V1.M1.EN.1", "since_klt": "1.2.0",
                                                  "issue": "example/klayout-tools#1"}})
        self.assertEqual(self.go(self.old_klt(), cfg), 0)
        m = self.manifest()
        self.assertEqual(next(c["result"] for c in m["controls"] if c["id"] == "ctl-d-gap"), "KNOWN-GAP")
        self.assertEqual(m["drawn_rules_fired_by_controls"], ["GATE.GRID.1", "M1.S.2"])
        self.assertEqual(m["drawn_rules_exercised_incidentally"], [])

    def test_version_tuple_reads_the_release_triple(self):
        self.assertEqual(rc.version_tuple("0.10.0"), (0, 10, 0, 1))
        self.assertEqual(rc.version_tuple("0.10.1.dev344+g6ad57488f318"), (0, 10, 1, 0))
        self.assertEqual(rc.version_tuple("0.9.3.dev27+g37fcbce0e52c"), (0, 9, 3, 0))
        self.assertLess(rc.version_tuple("0.10.0.dev27"), rc.version_tuple("0.10.0"))  # a pre-release sorts below its release
        self.assertLess(rc.version_tuple("0.9.3.dev27"), rc.version_tuple("0.10.0.dev27"))
        self.assertGreater(rc.version_tuple("0.10.1.dev344"), rc.version_tuple("0.10.0"))
        for text in ("", None, "dev", "unknown", "v0.10.0", "0.10"):
            self.assertIsNone(rc.version_tuple(text), text)

    def test_wrong_nfin_cdl_changes_only_nmos(self):
        p = self.tmp / "x.cdl"
        p.write_text(CDL)
        out = rr.wrong_nfin_cdl(p, "INVx1_X", 1)
        self.assertIn("nmos_rvt w=81.0n l=20n nfin=4", out)
        self.assertIn("pmos_rvt w=81.0n l=20n nfin=3", out)

    def test_fault_cdl_variants(self):
        p = self.tmp / "x.cdl"
        p.write_text(CDL)
        cdl, _ = rr.fault_cdl(p, "INVx1_X", "nfin-1")
        self.assertIn("nfin=2", cdl.splitlines()[1])
        cdl, _ = rr.fault_cdl(p, "INVx1_X", "netswap")
        self.assertIn("MM0 Y VSS A VSS", cdl)
        with self.assertRaises(rr.SetupError):
            rr.fault_cdl(p, "INVx1_X", "bogus")

    def test_lvs_control_caught_requires_expected_category(self):
        mm = lambda cat, prop=None: {"category": cat, "severity": "error", "property": {"name": prop, "layout": 3, "reference": 4} if prop else None}
        self.assertTrue(rr.lvs_control_caught({"status": "mismatch", "mismatches": [mm("device.property", "nfin")]}, "nfin+1")[0])
        self.assertFalse(rr.lvs_control_caught({"status": "mismatch", "mismatches": [mm("net.mismatch")]}, "nfin+1")[0])
        self.assertTrue(rr.lvs_control_caught({"status": "mismatch", "mismatches": [mm("net.mismatch")]}, "netswap")[0])
        self.assertFalse(rr.lvs_control_caught({"status": "match", "mismatches": []}, "netswap")[0])

    def test_pinswap_relabels_only_mos_terminals_on_every_card(self):
        path = self.tmp / "inv.cdl"
        path.write_text(CDL.replace("MM1 Y", "MY Y").replace("w=81.0n", "w=81.0n tag=A"))
        expected = path.read_text().replace("MM0 Y A VSS", "MM0 A Y VSS").replace("MY Y A VDD", "MY A Y VDD")
        self.assertEqual(rr.fault_cdl(path, "INVx1_X", "pinswap"), (expected, ("A", "Y")))

    def test_pinswap_tie_exchanges_gate_and_drain(self):
        path = self.tmp / "tie.cdl"
        tie = ".SUBCKT TIE H VDD VSS\nMM0 H VSS VDD VDD pmos_rvt nfin=3\n.ENDS\n"
        path.write_text(tie)
        self.assertEqual(rr.fault_cdl(path, "TIE", "pinswap"), (tie.replace("MM0 H VSS", "MM0 VSS H"), ("H", "VSS")))

    def test_pinswap_requires_an_error_rejecting_a_named_anchor(self):
        anchor = {"anchored_top_level_pin": "A"}
        for category, severity, details, caught in (
            ("hints.rejected", "error", anchor, True),
            ("hints.rejected", "warning", anchor, False),
            ("hints.rejected", "error", None, False),
            ("device.unmatched", "error", anchor, False),
        ):
            with self.subTest(category=category, severity=severity, details=details):
                entry = {"category": category, "severity": severity, "details": details}
                self.assertEqual(
                    rr.lvs_control_caught({"status": "mismatch", "mismatches": [entry]}, "pinswap", ("A", "Y"))[0], caught
                )
        self.assertFalse(rr.lvs_control_caught({"status": "match", "mismatches": []}, "pinswap")[0])

    def test_unanchored_match_and_unrelated_pinswap_mismatch_fail_the_run(self):
        cfg = self.drawn_cfg()
        cfg["controls"] = [{"id": "lvs", "kind": "lvs_each_drawn", "variants": ["pinswap"]}]
        klt = WiringFaultKlt(anchored_pins=())
        self.assertEqual(self.go(klt, cfg), 1)
        self.assertEqual(self.drawn_row()["lvs"], "FAIL")
        (control,) = self.manifest()["controls"]
        self.assertEqual(control["observed"]["error_categories"], ["net.mismatch"])
        self.assertEqual(control["result"], "MISSED")
        for cmd, request in klt.requests:
            if cmd != "lvs":
                continue
            if request["layout"]["top"] == rc.LIBRARY_TOP:
                self.assertNotIn("anchor_top_level_pins", request["options"])
            else:
                self.assertIs(request["options"]["anchor_top_level_pins"], True)

    def test_drawn_lvs_checks_each_signal_and_attributes_the_swap(self):
        cell = "DFFHQNx1_D"
        cfg = self.drawn_cfg()
        cfg["cells"][-1]["name"] = cell
        (self.tmp / DRAWN["cdl"]).write_text(
            f".SUBCKT {cell} CLK D VDD VSS\n+ QN\n"
            "MM0 QN CLK D VSS nmos_rvt nfin=3\nMM1 QN CLK D VDD pmos_rvt nfin=3\n.ENDS\n"
        )
        cfg["controls"] = [{"id": "lvs", "kind": "lvs_each_drawn", "variants": ["pinswap"]}]

        class DffKlt(FakeKlt):
            def run(self, cmd, request):
                env, err = super().run(cmd, request)
                if cmd == "lvs" and "pinswap" in request["reference"]["netlist"]:
                    env.update(status="mismatch", mismatches=[{
                        "category": "hints.rejected", "severity": "error",
                        "details": {"anchored_top_level_pin": self.rejected},
                    }])
                return env, err

        signals = ("CLK", "D", "QN")
        for label, enabled, anchors, rejected, lvs, control in (
            ("pass", True, signals, "D", "PASS", "CAUGHT"),
            ("missing-qn", True, ("CLK", "D", "VDD"), "CLK", "FAIL", "CAUGHT"),
            ("unrelated", True, signals, "QN", "PASS", "MISSED"),
            ("disabled", False, (), "CLK", "FAIL", "CAUGHT"),
        ):
            with self.subTest(label=label):
                cfg["cell_lvs_options"]["anchor_top_level_pins"] = enabled
                klt = DffKlt(anchored_pins=anchors)
                klt.rejected = rejected
                rc = self.go(klt, cfg, record_id=label, extra=("--only", cell))
                manifest = self.manifest(label)
                self.assertEqual(manifest["cells"][0]["lvs"], lvs)
                if label == "missing-qn":
                    self.assertIn("QN", manifest["cells"][0]["error"])
                self.assertEqual(manifest["controls"][0]["result"], control)
                self.assertEqual(rc, 0 if label == "pass" else 1)

    def test_lvs_each_drawn_expands_per_cell_and_variant(self):
        cfg = {"cells": [{"name": "INVx1_D", "source": "drawn", "cdl": "c"}, {"name": "TAP_D", "source": "drawn", "cdl": None},
                         {"name": "INVx1_X", "source": "shipped", "cdl": "cdl"}],
               "controls": [{"id": "lvs", "kind": "lvs_each_drawn", "variants": ["nfin+1", "netswap"]}]}
        ids = [c["id"] for c in rc.expand_controls(cfg)]
        self.assertEqual(ids, ["lvs-nfin+1-INVx1", "lvs-netswap-INVx1"])

    def test_library_cdl_instantiates_each_cell_with_private_signal_nets(self):
        cells = [{"name": "INVx1_X", "cdl": "design/D.cdl"}]
        (self.tmp / "design" / "D.cdl").write_text(CDL)
        text = rr.library_cdl(cells)
        self.assertIn(".SUBCKT A7S_75t_R_LIBRARY VDD VSS", text)
        self.assertIn("XINVx1 INVx1_A VDD VSS INVx1_Y INVx1_X", text)

    def test_cdl_nfins_and_reconcile(self):
        p = self.tmp / "x.cdl"
        p.write_text(CDL)
        self.assertEqual(rr.cdl_nfins(p, "INVx1_X"), {"nmos": [3], "pmos": [3]})

        class K(FakeKlt):
            def extract_report(self, gds, cell, netlist=None):
                return {"devices": [{"class": "nmos_rvt", "params": {"nfin": self.n}}, {"class": "pmos_rvt", "params": {"nfin": 3}}]}, ""

        k = K()
        k.n = 3
        self.assertEqual(rr.reconcile_nfin(k, self.tmp / "g.gds", p, "INVx1_X", self.tmp / "o")["result"], "PASS")
        k.n = 4
        self.assertEqual(rr.reconcile_nfin(k, self.tmp / "g.gds", p, "INVx1_X", self.tmp / "o")["result"], "FAIL")

    def test_structural_check(self):
        class K(FakeKlt):
            def extract_report(self, gds, cell, netlist=None):
                return {"status": "extracted", "device_count": self.n}, ""

            def layers(self, src):
                return ["1/0", "100/0"]

        k = K()
        k.n = 0
        out = self.tmp / "o"
        self.assertEqual(rr.structural_check(k, self.tmp / "g.gds", "F", ["1/0", "100/0"], out)["result"], "PASS")
        self.assertEqual(rr.structural_check(k, self.tmp / "g.gds", "F", ["1/0"], out)["result"], "FAIL")
        k.n = 2
        self.assertEqual(rr.structural_check(k, self.tmp / "g.gds", "F", ["1/0", "100/0"], out)["result"], "FAIL")

    def test_wrong_nfin_cdl_unknown_cell(self):
        p = self.tmp / "x.cdl"
        p.write_text(CDL)
        with self.assertRaises(rr.SetupError):
            rr.wrong_nfin_cdl(p, "NOPE", 1)

    def drawn_cfg(self):
        cfg = copy.deepcopy(self.cfg)
        cfg["cells"].append(dict(DRAWN))
        cfg["controls"] += copy.deepcopy(DRAWN_CONTROLS)
        return cfg

    def manifest(self, record_id="r1"):
        return json.loads((rr.HERE / "records" / record_id / "manifest.json").read_text())

    def drawn_row(self, record_id="r1"):
        return next(c for c in self.manifest(record_id)["cells"] if c["cell"] == "INVx1_D")

    def test_abutment_cases_cover_spec_case_1_and_3(self):
        cases = dict(rc.abutment_cases("C", "N"))
        self.assertEqual(len(cases), 1 + 4 * 2 * 2)
        self.assertEqual(cases["case1-row"], [[("N", "R0"), ("C", "R0"), ("N", "R0")]])
        for o in rc.ORIENTS:
            for var in ("inv", "self"):
                self.assertIn(f"case3-{o}-{var}-above", cases)
                self.assertIn(f"case3-{o}-{var}-below", cases)

    def test_self_row_is_three_r0_copies(self):
        self.assertEqual(rc.self_row("C"), [[("C", "R0"), ("C", "R0"), ("C", "R0")]])

    def test_abutment_cases_self_row_follows_case1_row_only_on_request(self):
        default = rc.abutment_cases("C", "N")
        self.assertEqual(len(default), 1 + 4 * 2 * 2)  # the list the merged stream holds: no self row
        self.assertNotIn("case1-self-row", dict(default))
        with_self = rc.abutment_cases("C", "N", with_self_row=True)
        self.assertEqual(with_self[0][0], "case1-row")
        self.assertEqual(with_self[1], ("case1-self-row", [[("C", "R0"), ("C", "R0"), ("C", "R0")]]))
        self.assertEqual(with_self[2:], default[1:])

    def test_abutment_rows_stack_in_opposite_families(self):
        cases = dict(rc.abutment_cases("C", "N"))
        flipped = {"MX", "R180"}
        for cid, rows in cases.items():
            if not cid.startswith("case3"):
                continue
            lower, upper = rows
            # the flank at the left of each row carries the row's family: the two must differ
            self.assertNotEqual(lower[0][1] in flipped, upper[0][1] in flipped, cid)
        # a cell under test in MX is flanked by MX INVx1 in its own row; the other row is R0 family
        self.assertEqual(cases["case3-MX-inv-above"], [[("N", "MX"), ("C", "MX"), ("N", "MX")], [("N", "R0")] * 3])
        # the same cell mirrored goes in the other row
        self.assertEqual(cases["case3-MY-self-below"][0], [("N", "MX"), ("C", "R180"), ("N", "MX")])
        self.assertEqual(cases["case3-MY-self-below"][1], [("N", "R0"), ("C", "MY"), ("N", "R0")])

    def test_pair_and_end_rows_cover_spec_case_2_and_4(self):
        rows, ids = rc.pair_rows("A", ["A", "B", "T"], "N")
        self.assertEqual([r for r in rows if r], [[("N", "R0"), ("A", "R0"), (b, "R0"), ("N", "R0")] for b in ("A", "B", "T")])
        self.assertEqual([i for i in ids if i], ["A", "B", "T"])
        self.assertTrue(all(not r for r, i in zip(rows, ids) if i is None))  # rows are set off by an empty row
        rows, ids = rc.end_rows("C", "T")
        self.assertEqual([r for r in rows if r], [[("T", "R0"), ("C", "R0"), ("T", "R0")], [("T", "R0"), ("C", "R0")], [("C", "R0"), ("T", "R0")]])
        self.assertEqual([i for i in ids if i], ["tap-both", "tap-left", "tap-right"])

    def test_merged_rows_hold_every_ordered_pair_once(self):
        names = ["A", "B", "T"]
        rows, labels = rc.merged_rows(names, "N", "T")
        pairs = {l for l in labels if l and "/case2-pair/" in l}
        self.assertEqual(pairs, {f"{a}/case2-pair/{b}" for a in names for b in names})
        self.assertEqual(len(rows), len(labels))
        self.assertTrue(all(not r for r, l in zip(rows, labels) if l is None))
        self.assertEqual(sum(1 for l in labels if l == "A/case3-R0-inv-above"), 2)  # a stacked case is two rows

    def test_violating_rows_maps_marker_boxes_to_cases(self):
        labels = ["A/case1-row", None, "A/case4-tap-left"]
        env = {"violations": [{"bbox": {"left": 0, "bottom": 2200, "right": 10, "top": 2300}}]}
        self.assertEqual(rc.violating_rows(env, labels), ["A/case4-tap-left"])
        self.assertEqual(rc.violating_rows({"violations": []}, labels), [])

    def test_family_gate_reduced_inventory_keeps_controls_for_retained_cells(self):
        cfg = json.loads((negctl.HERE / "cells.json").read_text())
        reduced = negctl.broken_config(cfg)
        retained = {cell["name"] for cell in reduced["cells"]}
        expected = [c for c in rc.expand_controls(cfg)
                    if c["base_cell"] in retained and not c.get("expect_rule", "").startswith("V3.")]
        self.assertEqual(rc.expand_controls(reduced), expected)
        families = {c["expect_rule"].split(".")[0] for c in expected if "expect_rule" in c}
        self.assertEqual(set(cfg["spec_rule_families"]) - families, {"V3"})

    def test_unknown_control_base_is_recorded_as_an_error(self):
        self.cfg["controls"][0]["base_cell"] = "absent"
        self.assertEqual(self.go(FakeKlt()), 1)
        manifest = json.loads((rr.HERE / "records" / "r1" / "manifest.json").read_text())
        self.assertEqual(manifest["overall"], "FAIL")
        invalid, valid = manifest["controls"]
        self.assertEqual(invalid["result"], "ERROR")
        self.assertEqual(invalid["error"], "control ctl-drc: base_cell 'absent' is not a cell of cells.json")
        self.assertEqual(valid["result"], "CAUGHT")

    def test_family_coverage_lists_a_family_no_control_fires(self):
        cov = rc.family_coverage({"spec_rule_families": ["FIN", "M1", "V1"]}, ["FIN.W.1", "M1.S.1", "M1.W.1"])
        self.assertEqual(cov["families"]["M1"], ["M1.S.1", "M1.W.1"])
        self.assertEqual(cov["families_without_control"], ["V1"])

    def library_cfg(self):
        cfg = self.drawn_cfg()
        cfg["library_neighbour"] = cfg["library_tap"] = "INVx1_D"
        cfg["spec_rule_families"] = ["M1", "FIN"]
        return cfg

    def test_library_cases_merged_stream_and_family_coverage_are_recorded(self):
        klt = FakeKlt()
        self.assertEqual(self.go(klt, self.library_cfg()), 1)  # FIN has no control that fires it
        m = self.manifest()
        cases = {c["id"]: c["result"] for c in self.drawn_row()["cases"]}
        self.assertEqual((cases["case2-pairs"], cases["case4-ends"]), ("PASS", "PASS"))
        self.assertEqual(m["merged_stream"]["result"], "PASS")
        self.assertTrue((rr.HERE / "records" / "r1" / "merged" / "drc.json").is_file())
        self.assertEqual(m["family_coverage"]["families_without_control"], ["FIN"])
        self.assertIn("NO CONTROL FIRES", (rr.HERE / "records" / "r1" / "summary.md").read_text())

    def test_library_summary_does_not_claim_a_compare_mode_for_a_flattened_run(self):
        # The options come from cells.json, so the summary cannot know the compare was hierarchical.
        cfg = self.library_cfg()
        cfg["lvs_options"] = {"flatten_layout": True, "flatten_reference": True}
        klt = FakeKlt()
        self.go(klt, cfg)
        self.assertTrue(any(cmd == "lvs" and r["options"].get("flatten_layout") and r["options"].get("flatten_reference")
                            for cmd, r in klt.requests))
        text = (rr.HERE / "records" / "r1" / "summary.md").read_text()
        self.assertIn("## Library LVS", text)
        self.assertNotIn("hierarch", text)

    def test_family_gate_grader_rejects_unrelated_cell_failures(self):
        cfg = self.library_cfg()
        cfg["spec_rule_families"] = ["M1", "V3"]
        for i, (klt, failures) in enumerate((
                (FakeKlt(), []),
                (FakeKlt(bad_case="case1-row"), ["INVx1_D/case1-row: FAIL"]),
                (FakeKlt(redrawn=b"changed"), ["INVx1_D/reproducible: FAIL"]),
                (FakeKlt(grid="fail"), ["INVx1_D/case5-grid: FAIL"]))):
            with self.subTest(failures=failures):
                record = f"family{i}"
                self.assertEqual(self.go(klt, cfg, record), 1)
                manifest = self.manifest(record)
                self.assertEqual(manifest["overall"], "FAIL")
                self.assertEqual(manifest["family_coverage"]["families_without_control"], ["V3"])
                self.assertEqual(negctl.unrelated_failures(manifest), failures)

    def test_family_gate_grader_accepts_filler_with_passing_abutments(self):
        cfg = self.library_cfg()
        cfg["spec_rule_families"] = ["M1", "V3"]
        cfg["cells"][1] = self.filler_cfg()["cells"][1]
        self.assertEqual(self.go(self.StandaloneFail(), cfg), 1)
        manifest = self.manifest()
        self.assertEqual(manifest["family_coverage"]["families_without_control"], ["V3"])
        self.assertEqual(self.filler_row()["drc"], "FAIL standalone / PASS abutted")
        self.assertEqual(negctl.unrelated_failures(manifest), [])

    def test_recorded_observed_key_order_is_pinned_per_case_kind(self):
        """`summary.md` renders `observed` with `q()`, which does not sort keys, so the order is recorded evidence."""
        self.assertEqual(self.go(FakeKlt(), self.library_cfg()), 1)  # FIN has no control that fires it
        summary = (rr.HERE / "records" / "r1" / "summary.md").read_text()
        # one abutment case: status, rule_counts
        self.assertIn('| case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |', summary)
        # a cell's library-wide cases add the rows the stream holds, after rule_counts
        self.assertIn('| case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":', summary)
        # the merged stream carries the violation total between status and rule_counts
        self.assertIn('- observed: `{"status":"clean","violation_count":null,"rule_counts":{},"coverage":', summary)

    def test_only_a_multi_case_stream_attributes_a_fail_to_rows(self):
        """A one-case stream is named by its case id; only the library-wide and merged streams need row labels."""
        self.assertEqual(self.go(FakeKlt(bad_case="case1-row"), self.library_cfg()), 1)
        abut = next(c for c in self.drawn_row()["cases"] if c["id"] == "case1-row")
        self.assertEqual(abut["result"], "FAIL")
        self.assertNotIn("violating_rows", abut["observed"])
        self.assertEqual(self.go(FakeKlt(bad_case="case2-pairs"), self.library_cfg(), "r2"), 1)
        pairs = next(c for c in self.drawn_row("r2")["cases"] if c["id"] == "case2-pairs")
        self.assertEqual(pairs["result"], "FAIL")
        self.assertIn("violating_rows", pairs["observed"])

    def test_failing_pair_case_fails_run_and_merged_stream(self):
        self.assertEqual(self.go(FakeKlt(bad_case="case2-pairs"), self.library_cfg()), 1)
        cases = {c["id"]: c["result"] for c in self.drawn_row()["cases"]}
        self.assertEqual(cases["case2-pairs"], "FAIL")

    def test_drawn_cell_runs_cases_controls_and_reproducibility(self):
        klt = FakeKlt()
        self.assertEqual(self.go(klt, self.drawn_cfg()), 0)
        row = self.drawn_row()
        self.assertEqual(row["reproducible"], "PASS")
        self.assertEqual(len(row["cases"]), 1 + 16 + 1)
        self.assertTrue(all(c["result"] == "PASS" for c in row["cases"]))
        self.assertEqual(set(row["files_sha256"]), {"gds", "cdl", "script"})
        rec = rr.HERE / "records" / "r1" / "INVx1_D"
        self.assertTrue((rec / "cases" / "case1-row" / "drc.json").is_file())
        self.assertTrue((rec / "cases" / "case3-R180-self-below" / "drc.json").is_file())
        case5 = rec / "cases" / "case5-grid"
        self.assertTrue((case5 / "checks.json").is_file() and (case5 / "drc.json").is_file())
        standalone = json.loads((rec / "drc.request.json").read_text())
        self.assertNotIn("deck_vars", standalone)
        self.assertEqual(json.loads((case5 / "drc.request.json").read_text()), {
            **standalone, "deck_vars": {"fin_y_origin_nm": "10", "gate_x_origin_nm": "17"},
            "expect_rule_categories": standalone["expect_rule_categories"] + 2})
        self.assertTrue((rec / "drc.json").is_file() and (rec / "lvs.json").is_file())
        # the drawn cell is checked in place, never copied out of a library
        self.assertEqual(json.loads((rec / "drc.request.json").read_text())["file"], "layout/D.gds")
        self.assertEqual(len(klt.placed), 18)  # 17 abutment cases + the library row
        self.assertEqual(klt.placed[0][0], {"INVx1_D": rr.REPO / "layout/D.gds"})
        m = self.manifest()
        self.assertEqual(m["overall"], "PASS")
        self.assertEqual({c["id"]: c["result"] for c in m["controls"]}["ctl-d-grid"], "CAUGHT")
        # rules no control fires on the drawn cell are listed, not omitted
        self.assertEqual(m["drawn_rules_fired_by_controls"], ["GATE.GRID.1", "M1.S.2"])
        self.assertEqual(m["drawn_rules_unexercised"], ["FIN.W.1", "M1.S.1"])
        self.assertEqual(m["drawn_rules_exercised_incidentally"], [])
        self.assertIn("unexercised", (rr.HERE / "records" / "r1" / "summary.md").read_text())

    class IncidentalFire(FakeKlt):
        """Control DRCs fire an extra id the control's `expect_rule` does not pin."""

        def run(self, cmd, request):
            env, err = super().run(cmd, request)
            if cmd == "drc" and env and env.get("rule_counts"):
                env = dict(env, rule_counts={**env["rule_counts"], "FIN.W.1": 2})
            return env, err

    def test_incidental_rule_counts_are_reported_not_pinned(self):
        self.assertEqual(self.go(self.IncidentalFire(), self.drawn_cfg()), 0)
        m = self.manifest()
        self.assertEqual(m["drawn_rules_fired_by_controls"], ["FIN.W.1", "GATE.GRID.1", "M1.S.2"])
        # FIN.W.1 rode along in ctl-d-drc's rule_counts but pins no control: reported as incidental
        self.assertEqual(m["drawn_rules_exercised_incidentally"], ["FIN.W.1"])
        self.assertNotIn("FIN.W.1", [c.get("expect_rule") for c in m["controls"] if c["result"] == "CAUGHT"])

    def test_shipped_rows_unchanged_by_drawn_support(self):
        self.assertEqual(self.go(FakeKlt(), self.drawn_cfg()), 0)
        shipped = [c for c in self.manifest()["cells"] if c["source"] == "shipped"]
        self.assertEqual([c["drc"] for c in shipped], ["PASS", "PASS"])
        self.assertTrue(all("cases" not in c for c in shipped))

    def test_shipped_requests_select_each_top_in_the_pinned_stream(self):
        self.assertEqual(self.go(FakeKlt(), self.filler_cfg()), 0)
        record = rr.HERE / "records" / "r1"
        source = rr.rel(rr.pdk_paths(self.cfg, rr.HERE / ".pdk")["gds"])
        for name in ("INVx1_X", "FILL_X"):
            request = json.loads((record / name / "drc.request.json").read_text())
            self.assertEqual((request["file"], request.get("top")), (source, name))
            self.assertFalse((rr.HERE / ".work" / f"{name}.gds").exists())
        layout = json.loads((record / "INVx1_X" / "lvs.request.json").read_text())["layout"]
        self.assertEqual((layout["file"], layout["top"]), (source, "INVx1_X"))

    def test_failing_abutment_case_fails_run(self):
        self.assertEqual(self.go(FakeKlt(bad_case="case3-MX-self-above"), self.drawn_cfg()), 1)
        cases = {c["id"]: c["result"] for c in self.drawn_row()["cases"]}
        self.assertEqual(cases["case3-MX-self-above"], "FAIL")
        self.assertEqual(cases["case1-row"], "PASS")

    def filler_cfg(self, control=True):
        cfg = copy.deepcopy(self.cfg)
        cfg["cells"][1]["name"] = "FILL_X"
        cfg["cells"][1]["abutment_verdict"] = {"decision": "0007", "neighbour": "INVx1_X"}
        if control:
            cfg["controls"].append({"id": "ctl-fill", "kind": "drc_abutted", "base_cell": "FILL_X", "layer": [2, 0],
                                    "box_dbu": [0, 0, 1, 1], "expect_rule": "M1.S.2"})
        return cfg

    def filler_row(self):
        return next(c for c in self.manifest()["cells"] if c["cell"] == "FILL_X")

    class StandaloneFail(FakeKlt):
        """Fails `drc` of the standalone filler only; placed cases and others use the base statuses."""

        def run(self, cmd, request):
            if cmd == "drc" and request.get("top") == "FILL_X":
                env, err = super().run(cmd, request)
                return dict(env, status="violations", rule_counts={"FIN.W.2": 10, "GATE.S.3": 2}), err
            return super().run(cmd, request)

    def test_abutment_verdict_overrides_standalone_fail_but_keeps_it(self):
        self.assertEqual(self.go(self.StandaloneFail(), self.filler_cfg()), 0)
        row = self.filler_row()
        self.assertEqual(row["drc_standalone"], "FAIL")
        self.assertEqual(row["drc"], "FAIL standalone / PASS abutted")
        self.assertEqual(row["abutment_verdict"], "0007")
        self.assertEqual(len(row["cases"]), 1 + 1 + 16)
        self.assertEqual(row["cases"][1]["id"], "case1-self-row")
        rec = rr.HERE / "records" / "r1" / "FILL_X"
        standalone = json.loads((rec / "drc.json").read_text())
        self.assertEqual(standalone["rule_counts"], {"FIN.W.2": 10, "GATE.S.3": 2})
        self.assertTrue((rec / "cases" / "case1-self-row" / "drc.json").is_file())
        summary = (rr.HERE / "records" / "r1" / "summary.md").read_text()
        self.assertIn("FAIL standalone / PASS abutted", summary)
        self.assertIn('"FIN.W.2":10', summary)

    def test_failing_filler_abutment_case_fails_run(self):
        klt = self.StandaloneFail(bad_case="case1-self-row")
        self.assertEqual(self.go(klt, self.filler_cfg()), 1)
        self.assertEqual(self.filler_row()["drc"], "FAIL standalone / FAIL abutted")
        control = next(c for c in self.manifest()["controls"] if c["id"] == "ctl-fill")
        self.assertEqual(control["observed"], {"status": "violations", "rule_counts": {"M1.S.2": 1}})
        self.assertTrue(control["fires_on_clean_cell"])
        self.assertEqual(control["result"], "MISSED")

    def test_other_shipped_cells_keep_their_verdicts(self):
        self.assertEqual(self.go(self.StandaloneFail(), self.filler_cfg()), 0)
        inv = next(c for c in self.manifest()["cells"] if c["cell"] == "INVx1_X")
        self.assertEqual(inv["drc"], "PASS")
        self.assertNotIn("cases", inv)

    def test_filler_without_abutment_verdict_still_fails_standalone(self):
        cfg = self.filler_cfg()
        del cfg["cells"][1]["abutment_verdict"]
        self.assertEqual(self.go(self.StandaloneFail(), cfg), 1)

    def test_abutted_control_caught_and_missed(self):
        klt = self.StandaloneFail()
        self.assertEqual(self.go(klt, self.filler_cfg()), 0)
        self.assertEqual({c["id"]: c["result"] for c in self.manifest()["controls"]}["ctl-fill"], "CAUGHT")
        three_r0 = [[("FILL_X", "R0"), ("FILL_X", "R0"), ("FILL_X", "R0")]]
        placed = {n: r for _l, r, n in klt.placed}
        self.assertEqual(placed["FILL_X.case1-self-row.gds"], three_r0)  # the clean case
        self.assertEqual(placed["FILL_X.ctl-fill.placed.gds"], three_r0)  # the injected copy, same row
        self.assertEqual(self.go(self.StandaloneFail(control_drc="clean"), self.filler_cfg(), "r2"), 1)
        self.assertEqual({c["id"]: c["result"] for c in self.manifest("r2")["controls"]}["ctl-fill"], "MISSED")

    def test_grid_check_failure_fails_run(self):
        self.assertEqual(self.go(FakeKlt(grid="fail"), self.drawn_cfg()), 1)
        self.assertEqual({c["id"]: c["result"] for c in self.drawn_row()["cases"]}["case5-grid"], "FAIL")

    def test_case5_checks_grid_rules_and_category_assertion(self):
        class GridDeck(FakeKlt):
            def run(self, cmd, request):
                env, err = super().run(cmd, request)
                if cmd == "drc" and "deck_vars" in request and request["file"] == "layout/D.gds":
                    env = dict(env, status="violations", rule_counts=counts,
                               coverage_assertion={"satisfied": satisfied})
                return env, err

        for i, (counts, satisfied, expected) in enumerate((
                ({"GATE.GRID.1": 1}, True, "FAIL"), ({"FIN.GRID.1": 1}, True, "FAIL"),
                ({"FIN.W.2": 10}, True, "PASS"), ({}, False, "ERROR"))):
            with self.subTest(counts=counts, satisfied=satisfied):
                record = f"deck{i}"
                self.assertEqual(self.go(GridDeck(), self.drawn_cfg(), record), int(expected != "PASS"))
                case = next(c for c in self.drawn_row(record)["cases"] if c["id"] == "case5-grid")
                self.assertEqual(case["result"], expected)

    def test_missed_drawn_drc_control_fails_run(self):
        self.assertEqual(self.go(FakeKlt(control_drc="clean"), self.drawn_cfg()), 1)

    def test_missed_grid_control_fails_run(self):
        self.assertEqual(self.go(FakeKlt(control_grid="pass"), self.drawn_cfg()), 1)
        ctl = next(c for c in self.manifest()["controls"] if c["id"] == "ctl-d-grid")
        self.assertEqual(ctl["result"], "MISSED")

    def test_grid_control_needs_the_matching_deck_rule(self):
        class OtherRule(FakeKlt):
            def run(self, cmd, request):
                env, err = super().run(cmd, request)
                if cmd == "drc" and "deck_vars" in request and "ctl-d-grid" in request["file"]:
                    env = dict(env, status="violations", rule_counts={"FIN.GRID.1": 1})
                return env, err

        self.assertEqual(self.go(OtherRule(), self.drawn_cfg()), 1)
        ctl = next(c for c in self.manifest()["controls"] if c["id"] == "ctl-d-grid")
        self.assertEqual(ctl["result"], "MISSED")

    def test_control_firing_on_the_clean_cell_is_not_a_catch(self):
        class Noisy(FakeKlt):
            def run(self, cmd, request):
                env, err = super().run(cmd, request)
                if cmd == "drc" and env["status"] == "clean" and "INVx1_D" in json.dumps(request):
                    env = dict(env, status="violations", rule_counts={"M1.S.2": 1})
                return env, err

        cfg = self.drawn_cfg()
        cfg["controls"] = [c for c in cfg["controls"] if c["id"] == "ctl-d-drc"]
        self.assertEqual(self.go(Noisy(), cfg), 1)

    def test_gds_that_does_not_reproduce_fails_run(self):
        self.assertEqual(self.go(FakeKlt(redrawn=b"different"), self.drawn_cfg()), 1)
        self.assertEqual(self.drawn_row()["reproducible"], "FAIL")

    def test_stale_lef_fails_run(self):
        self.assertEqual(self.go(FakeKlt(lef="FAIL"), self.drawn_cfg()), 1)
        self.assertEqual(self.manifest()["lef"]["result"], "FAIL")

    def test_lef_section_recorded_on_pass(self):
        self.assertEqual(self.go(FakeKlt(), self.drawn_cfg()), 0)
        self.assertEqual(self.manifest()["lef"]["result"], "PASS")

    def test_lef_gate_runs_under_only(self):
        self.assertEqual(self.go(FakeKlt(lef="FAIL"), self.drawn_cfg(), extra=("--only", "INVx1_D")), 1)
        self.assertEqual(self.manifest()["lef"]["result"], "FAIL")

    def fill_cfg(self, verdict=False):
        """A drawn device-free cell (no CDL, lvs_na) next to a drawn INVx1 neighbour."""
        cfg = self.drawn_cfg()
        (self.tmp / "layout" / "F.gds").write_bytes(b"drawn-gds")
        (self.tmp / "design" / "draw_F.py").write_text("# F\n")
        fill = {"name": "FILL_D", "source": "drawn", "gds": "layout/F.gds", "cdl": None, "lvs_na": "no devices",
                "script": "design/draw_F.py", "neighbour": "INVx1_D"}
        if verdict:
            fill["abutment_verdict"] = {"decision": "0007", "neighbour": "INVx1_D"}
        cfg["cells"].append(fill)
        return cfg

    def test_drawn_cell_without_cdl_runs_cases_and_records_no_cdl_hash(self):
        self.assertEqual(self.go(FakeKlt(), self.fill_cfg()), 0)
        row = next(c for c in self.manifest()["cells"] if c["cell"] == "FILL_D")
        self.assertEqual(row["lvs"], "n/a")
        self.assertEqual(sorted(row["files_sha256"]), ["gds", "script"])
        self.assertEqual(row["reproducible"], "PASS")
        self.assertEqual(len(row["cases"]), 1 + 16 + 1)
        self.assertIn("`n/a`", (rr.HERE / "records" / "r1" / "summary.md").read_text())

    def test_drawn_cell_with_abutment_verdict_runs_its_cases_once(self):
        klt = FakeKlt()
        self.assertEqual(self.go(klt, self.fill_cfg(verdict=True)), 0)
        row = next(c for c in self.manifest()["cells"] if c["cell"] == "FILL_D")
        ids = [c["id"] for c in row["cases"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(ids.count("case5-grid"), 1)
        self.assertEqual(row["drc"], "PASS standalone / PASS abutted")
        self.assertEqual(len(row["cases"]), 1 + 1 + 16 + 1)
        self.assertEqual(ids[:2], ["case1-row", "case1-self-row"])  # the self row follows case1-row
        self.assertEqual({n: r for _l, r, n in klt.placed}["FILL_D.case1-self-row.gds"],
                         [[("FILL_D", "R0"), ("FILL_D", "R0"), ("FILL_D", "R0")]])

    def test_drawn_cell_without_cdl_and_without_reason_is_setup_error(self):
        cfg = self.fill_cfg()
        del cfg["cells"][-1]["lvs_na"]
        self.assertEqual(self.go(FakeKlt(), cfg), 2)

    def test_drawn_cell_with_missing_file_is_setup_error(self):
        (self.tmp / "design" / "draw_D.py").unlink()
        self.assertEqual(self.go(FakeKlt(), self.drawn_cfg()), 2)


class HashCheckingKlt(FakeKlt):
    """`check` re-hashes the inputs an envelope names, the way `klt --check` does.

    The recorded hashes live where klt puts them (`provenance.input.content_hash`
    for the layout stream, `provenance.reference.content_hash` for a reference
    netlist), so a drift here means the file at the named path no longer matches
    what the envelope recorded -- including when the file only exists because
    `verify()` regenerated it. `extract` and `place` write bytes derived from
    their inputs, as the real streams are, so a hash a `run()` recorded is one
    a replay can fail to reproduce.
    """

    def __init__(self, **kw):
        super().__init__(**kw)
        self.checked = []

    def extract(self, src, cell, out, inject=None):
        self.injects.append(inject)
        Path(out).write_bytes(b"gds:%s:%s:%s" % (cell.encode(), json.dumps(inject).encode(), Path(src).read_bytes()))

    def place(self, libs, rows, out, top="CASE_TOP", rail_labels=False):
        # Derived from the sources it abuts and the rows it places them in, as
        # the real stream is, so a changed committed GDS -- or a changed
        # placement -- propagates into every regenerated stream that carries it.
        # Relative lib paths resolve against the checkout, like the harness's
        # own cwd convention.
        self.placed.append((libs, rows, Path(out).name))

        def blob(path):
            p = Path(path)
            return (p if p.is_absolute() else rr.REPO / p).read_bytes()

        data = b"".join(blob(p) for p in sorted(set(map(str, libs.values()))))
        Path(out).write_bytes(b"placed:%s:%s:%s" % (top.encode(), json.dumps(rows).encode(), data))

    def check(self, cmd, envelope):
        env = json.loads(Path(envelope).read_text())
        self.checked.append(Path(envelope).relative_to(rr.REPO).as_posix())
        bad = 0
        f = env.get("file") or env.get("layout")
        if f:
            bad += rr.sha256_file(rr.REPO / f["path"]) != env["provenance"]["input"]["content_hash"].removeprefix("sha256:")
        r = env.get("reference")
        if r:
            bad += rr.sha256_file(rr.REPO / r["path"]) != env["provenance"]["reference"]["content_hash"].removeprefix("sha256:")
        return 3 if bad else 0


class WiringFaultKlt(HashCheckingKlt):
    """Report a generic wiring error on a derived scratch CDL."""

    def run(self, cmd, request):
        env, err = super().run(cmd, request)
        if cmd == "lvs" and "/.work/" in request["reference"]["netlist"]:
            env = dict(env, status="mismatch", mismatches=[{"category": "net.mismatch", "severity": "error", "property": None}])
        return env, err


class VerifyTest(RegressionCheckout):
    """`verify()`: regenerate the derived inputs a record names, then re-check every envelope."""

    def setUp(self):
        super().setUp()
        (self.tmp / "layout").mkdir()
        (self.tmp / "design").mkdir()
        (self.tmp / "layout" / "INV.gds").write_bytes(b"inv-gds")
        (self.tmp / "layout" / "TAPD.gds").write_bytes(b"tap-gds")
        (self.tmp / "design" / "INV.cdl").write_text(CDL.replace("INVx1_X", "INV"))
        for script in ("draw_INV.py", "draw_TAPD.py"):  # run() checks every drawn cell's files, --only or not
            (self.tmp / "design" / script).write_text("# drawn\n")
        self.cfg = {
            "pdk": self.pdk,
            "lvs_options": {},
            "library_neighbour": "INV", "library_tap": "TAPD",
            "cell_lvs_options": {"anchor_top_level_pins": True},
            "cells": [
                {"name": "INV", "source": "drawn", "gds": "layout/INV.gds", "cdl": "design/INV.cdl", "script": "design/draw_INV.py"},
                {"name": "TAPD", "source": "drawn", "gds": "layout/TAPD.gds", "cdl": None, "lvs_na": "no devices",
                 "script": "design/draw_TAPD.py"},
                {"name": "SHIPPED", "source": "shipped", "gds": "gds", "cdl": "cdl"},
                {"name": "SHIPPEDV", "source": "shipped", "gds": "gds", "cdl": "cdl",
                 "abutment_verdict": {"decision": "0007", "neighbour": "INV"}},
            ],
            "controls": [
                {"id": "lvs-each", "kind": "lvs_each_drawn", "variants": ["netswap"]},
                {"id": "ctl-drc", "kind": "drc_inject_box", "base_cell": "INV", "layer": [1, 0],
                 "box_dbu": [0, 0, 1, 1], "expect_rule": "M1.S.2"},
                {"id": "ctl-abut", "kind": "drc_abutted", "base_cell": "SHIPPEDV", "layer": [1, 0],
                 "box_dbu": [0, 0, 1, 1], "expect_rule": "M1.S.2"},
                {"id": "ctl-nfin", "kind": "lvs_nfin", "base_cell": "INV", "nfin_delta": 1},
                {"id": "ctl-grid", "kind": "grid_offset", "base_cell": "INV", "layer": [7, 0],
                 "dx_nm": 1, "dy_nm": 0, "expect_check": "GATE.X"},
                {"id": "ctl-fault", "kind": "lvs_fault", "base_cell": "INV", "variant": "netswap"},
                {"id": "ctl-shapes", "kind": "drc_inject_box", "base_cell": "INV",
                 "shapes_dbu": [{"layer": [21, 0], "boxes": [[1, 1, 2, 2]]}, {"layer": [20, 0], "boxes": [[0, 0, 1, 1], [2, 2, 3, 3]]}],
                 "expect_rule": "M1.S.2"},
            ],
        }
        self.record = rr.HERE / "records" / "r1"
        self.record.mkdir(parents=True)

    def write_cells(self):
        cells = self.tmp / "cells.json"
        cells.write_text(json.dumps(self.cfg))
        return cells

    @staticmethod
    def pin(path):
        """`sha256:` of a file under the checkout, as an envelope records it (a placeholder for one not written yet)."""
        try:
            digest = rr.sha256_file(rr.REPO / path)
        except OSError:
            digest = None
        return "sha256:" + (digest if digest is not None else "absent-at-record-time")

    def build_derived(self, klt):
        """Write the derived streams a fixture envelope will name (what `run()` did)."""
        cells = self.write_cells()
        cfg = rr.load_cells(cells)
        plan = rr.derived_plan(klt, cfg, rr.pdk_paths(cfg, rr.HERE / ".pdk"))
        (rr.HERE / ".work").mkdir(exist_ok=True)
        for p in ("verification/.work/INV.case1-row.gds", "verification/.work/SHIPPED.gds",
                  "verification/.work/lvs-each-netswap-INV.cdl"):
            plan[p]()

    def envelope(self, rel, inputs):
        """A drc-shaped or lvs-shaped envelope pinning its named inputs' live hashes."""
        obj = {"provenance": {"input": {"content_hash": self.pin(inputs[0])}}}
        if len(inputs) == 1:
            obj["file"] = {"path": inputs[0]}
        else:
            obj["layout"] = {"path": inputs[0]}
            obj["reference"] = {"path": inputs[1]}
            obj["provenance"]["reference"] = {"content_hash": self.pin(inputs[1])}
        path = self.record / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(obj))
        return path

    def go(self, klt):
        cells = self.write_cells()
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = rr.main(["--cells", str(cells), "--verify", str(self.record)], klt=klt)
        return rc, out.getvalue(), err.getvalue()

    def archive_report(self, path):
        name = path.relative_to(self.record).as_posix()
        with tarfile.open(self.record / "raw-reports.tar.gz", "w:gz") as reports:
            reports.add(path, arcname=name)
        checksums = self.record / "raw-reports.sha256"
        checksums.write_text(f"{rr.sha256_file(path)}  {name}\n")
        path.unlink()
        return checksums

    def test_verify_replays_loose_and_archived_envelopes(self):
        self.envelope("merged/drc.json", ["layout/TAPD.gds"])
        control = self.envelope("controls/inv/lvs.json", ["layout/INV.gds", "design/INV.cdl"])
        self.archive_report(control)
        rc, out, err = self.go(HashCheckingKlt())
        self.assertEqual(rc, 0, err)
        self.assertIn("ok    verification/records/r1/merged/drc.json", out)
        self.assertIn("ok    verification/records/r1/controls/inv/lvs.json", out)

        (self.tmp / "design/INV.cdl").write_text("changed input\n")
        rc, out, err = self.go(HashCheckingKlt())
        self.assertEqual(rc, 1, err)
        self.assertIn("DRIFT verification/records/r1/controls/inv/lvs.json", out)
        self.assertFalse(control.exists())

    def test_incomplete_or_corrupt_archive_fails_before_replay(self):
        self.envelope("merged/drc.json", ["layout/TAPD.gds"])
        checksums = self.archive_report(self.envelope("INV/drc.json", ["layout/INV.gds"]))
        original = checksums.read_text()
        for inventory in (original + "0" * 64 + "  missing.json\n", "0" * 64 + original[64:]):
            with self.subTest(inventory=inventory):
                checksums.write_text(inventory)
                klt = HashCheckingKlt()
                rc, _, err = self.go(klt)
                self.assertEqual(rc, 2, err)
                self.assertIn("cannot unpack", err)
                self.assertEqual(klt.checked, [])
        checksums.write_text(original)
        (self.record / "raw-reports.tar.gz").unlink()
        rc, _, err = self.go(HashCheckingKlt())
        self.assertEqual(rc, 2, err)

    def live(self, klt, record_id="live", only=("SHIPPEDV",)):
        """`run()` on the cells in `only` and their controls: the live inputs a record's envelopes hash."""
        cells = self.write_cells()
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = rr.main(["--cells", str(cells), "--record-id", record_id,
                          *[a for cell in only for a in ("--only", cell)]], klt=klt)
        return rc

    def test_passes_when_every_hash_matches_and_regen_is_annotated(self):
        klt = HashCheckingKlt()
        self.build_derived(klt)
        self.envelope("INV/cases/case1-row/drc.json", ["verification/.work/INV.case1-row.gds"])
        self.envelope("SHIPPED/drc.json", ["verification/.work/SHIPPED.gds"])
        self.envelope("controls/lvs-each-netswap-INV/lvs.json",
                      ["layout/INV.gds", "verification/.work/lvs-each-netswap-INV.cdl"])
        # noise an envelope-checker must skip: requests, non-envelope json
        (self.record / "INV" / "cases" / "case1-row" / "drc.request.json").write_text("{}")
        (self.record / "INV" / "extract.json").write_text("{}")
        rc, out, _err = self.go(klt)
        self.assertEqual(rc, 0)
        self.assertEqual(len(klt.checked), 3)
        self.assertIn("records/r1/INV/cases/case1-row/drc.json", klt.checked[0])
        self.assertIn("records/r1/SHIPPED/drc.json", klt.checked[1])
        self.assertIn("records/r1/controls/lvs-each-netswap-INV/lvs.json", klt.checked[2])
        self.assertIn("[regen verification/.work/INV.case1-row.gds]", out)
        self.assertIn("[regen verification/.work/SHIPPED.gds]", out)
        self.assertIn("[regen verification/.work/lvs-each-netswap-INV.cdl]", out)

    def test_regenerates_before_checking(self):
        klt = HashCheckingKlt()
        self.build_derived(klt)
        self.envelope("INV/cases/case1-row/drc.json", ["verification/.work/INV.case1-row.gds"])
        shutil.rmtree(rr.HERE / ".work")  # a fresh clone: the derived stream is gone
        order = []
        orig = klt.check

        def check(cmd, envelope):
            order.append(("check", Path(envelope).name))
            self.assertTrue((rr.HERE / ".work" / "INV.case1-row.gds").is_file(),
                            "check ran before the named derived input was regenerated")
            return orig(cmd, envelope)

        klt.check = check
        rc, _out, _err = self.go(klt)
        self.assertEqual(rc, 0)
        self.assertEqual(order, [("check", "drc.json")])

    def test_mutated_committed_gds_drifts_and_names_the_envelope(self):
        klt = HashCheckingKlt()
        self.build_derived(klt)
        self.envelope("INV/drc.json", ["layout/INV.gds"])
        self.envelope("INV/cases/case1-row/drc.json", ["verification/.work/INV.case1-row.gds"])
        (rr.REPO / "layout" / "INV.gds").write_bytes(b"inv-gds-tampered")  # one shape: any byte flip
        rc, out, _err = self.go(klt)
        self.assertEqual(rc, 1)
        self.assertEqual(out.count("DRIFT"), 2)
        self.assertIn("records/r1/INV/drc.json", out)
        self.assertIn("records/r1/INV/cases/case1-row/drc.json", out)  # the regenerated stream changed too
    def test_changed_source_re_derived_reference_drifts(self):
        klt = HashCheckingKlt()
        self.build_derived(klt)
        self.envelope("controls/lvs-each-netswap-INV/lvs.json",
                      ["layout/INV.gds", "verification/.work/lvs-each-netswap-INV.cdl"])
        (rr.REPO / "design" / "INV.cdl").write_text(CDL.replace("INVx1_X", "INV").replace("nfin=3", "nfin=4"))
        rc, out, _err = self.go(klt)
        self.assertEqual(rc, 1)
        self.assertEqual(out.count("DRIFT"), 1)
        self.assertIn("records/r1/controls/lvs-each-netswap-INV/lvs.json", out)

    def test_shipped_cell_with_abutment_verdict_regenerates_its_cases(self):
        """A legacy record placed its self row from the extracted standalone cell."""
        klt = HashCheckingKlt()
        work = rr.HERE / ".work"
        work.mkdir()
        copy = work / "SHIPPEDV.gds"
        klt.extract(rr.pdk_paths(self.cfg, rr.HERE / ".pdk")["gds"], "SHIPPEDV", copy)
        rows = [[("SHIPPEDV", "R0")] * 3]
        klt.place({"SHIPPEDV": copy, "INV": self.tmp / "layout" / "INV.gds"}, rows,
                  work / "SHIPPEDV.case1-self-row.gds")
        self.envelope("SHIPPEDV/drc.json", ["verification/.work/SHIPPEDV.gds"])
        self.envelope("SHIPPEDV/cases/case1-self-row/drc.json", ["verification/.work/SHIPPEDV.case1-self-row.gds"])
        shutil.rmtree(work)
        klt.placed.clear()
        rc, out, _err = self.go(klt)
        self.assertEqual(rc, 0)
        self.assertIn("[regen verification/.work/SHIPPEDV.case1-self-row.gds]", out)
        self.assertEqual({n: r for _l, r, n in klt.placed}["SHIPPEDV.case1-self-row.gds"],
                         [[("SHIPPEDV", "R0"), ("SHIPPEDV", "R0"), ("SHIPPEDV", "R0")]])

    def test_abutted_control_replay_extracts_before_placing_the_same_row(self):
        """The injected copy is extracted first, then placed in the row the clean self row uses."""
        klt = HashCheckingKlt()
        cells = self.write_cells()
        plan = rr.derived_plan(klt, rr.load_cells(cells), rr.pdk_paths(self.cfg, rr.HERE / ".pdk"))
        (rr.HERE / ".work").mkdir(exist_ok=True)
        order = []
        orig = {"extract": klt.extract, "place": klt.place}

        def spy(name):
            def call(*a, **kw):
                order.append(name)
                return orig[name](*a, **kw)
            return call

        klt.extract, klt.place = spy("extract"), spy("place")
        plan["verification/.work/SHIPPEDV.ctl-abut.placed.gds"]()
        self.assertEqual(order, ["extract", "place"])
        self.assertEqual(klt.injects, [{"layer": [1, 0], "box": [0, 0, 1, 1]}])
        self.assertEqual({n: r for _l, r, n in klt.placed}["SHIPPEDV.ctl-abut.placed.gds"],
                         [[("SHIPPEDV", "R0"), ("SHIPPEDV", "R0"), ("SHIPPEDV", "R0")]])

    def test_self_row_streams_replay_to_the_hash_the_run_recorded(self):
        """`--verify` rebuilds the self-row streams a `run()` hashed: the clean case and the control's placed copy."""
        streams = ("SHIPPEDV.case1-self-row.gds", "SHIPPEDV.ctl-abut.placed.gds")
        three_r0 = [[("SHIPPEDV", "R0"), ("SHIPPEDV", "R0"), ("SHIPPEDV", "R0")]]
        klt = HashCheckingKlt()
        self.assertEqual(self.live(klt), 0)
        placed = {n: r for _l, r, n in klt.placed}
        for s in streams:
            self.assertEqual(placed[s], three_r0)
        self.envelope("SHIPPEDV/cases/case1-self-row/drc.json", [f"verification/.work/{streams[0]}"])
        self.envelope("controls/ctl-abut/drc.json", [f"verification/.work/{streams[1]}"])
        shutil.rmtree(rr.HERE / ".work")  # a fresh clone: only the record's hashes remain
        klt.placed.clear()
        code, out, _err = self.go(klt)
        self.assertEqual(code, 0)
        self.assertFalse((rr.HERE / ".work" / "SHIPPEDV.gds").exists())
        replayed = {n: r for _l, r, n in klt.placed}
        for s in streams:
            self.assertEqual(replayed[s], three_r0)
            self.assertIn(f"[regen verification/.work/{s}]", out)
        # negative control: a replay that rebuilds a different row must drift, or the match above is vacuous
        shutil.rmtree(rr.HERE / ".work")
        with unittest.mock.patch.object(rc, "self_row", lambda cell: [[(cell, "R0"), (cell, "R0")]]):
            code, out, _err = self.go(klt)
        self.assertEqual(code, 1)
        self.assertEqual(out.count("DRIFT"), 2)
        self.assertIn("records/r1/SHIPPEDV/cases/case1-self-row/drc.json", out)
        self.assertIn("records/r1/controls/ctl-abut/drc.json", out)

    def test_run_and_replay_take_each_control_inputs_from_one_builder(self):
        """`run()` and `derived_plan` take a control's streams and their build operation from `control_inputs`: the run for every kind that derives one, the replay under every file."""
        klt = WiringFaultKlt(redrawn=(rr.REPO / "layout" / "INV.gds").read_bytes())
        seen = {}
        build = rc.control_inputs

        def spy(h, klt_, ctl, *files, **ctx):
            seen[ctl["id"]] = (h, files, build(h, klt_, ctl, *files, **ctx))
            return seen[ctl["id"]][2]

        with unittest.mock.patch.object(rc, "control_inputs", spy):
            plan = rr.derived_plan(klt, rr.load_cells(self.write_cells()), rr.pdk_paths(self.cfg, rr.HERE / ".pdk"))
            replayed = {cid: inputs for cid, (_h, _files, inputs) in seen.items()}
            seen.clear()
            self.assertEqual(self.live(klt, only=("INV", "SHIPPEDV")), 0)
        deriving = rc.expand_controls(self.cfg)
        self.assertEqual(sorted(seen), sorted(c["id"] for c in deriving))
        self.assertEqual(sorted(replayed), sorted(c["id"] for c in deriving))
        paths = rr.pdk_paths(self.cfg, rr.HERE / ".pdk")
        by_name = {c["name"]: c for c in self.cfg["cells"]}
        for ctl in deriving:
            h, files, ran = seen[ctl["id"]]
            self.assertIs(h, rr)
            self.assertEqual(files, tuple(rr.cell_files(by_name[ctl["base_cell"]], paths)))
            replay = replayed[ctl["id"]]
            self.assertEqual(ran.files, replay.files)
            for path in replay.files:
                self.assertIs(plan[rr.rel(path)], replay.build)

    def test_every_control_form_replays_from_an_empty_scratch_dir_to_the_run_recorded_hashes(self):
        """`drc_inject_box` (one box, boxes on several layers), `drc_abutted`, `lvs_fault` and `lvs_nfin`: from an empty scratch dir `--verify` rebuilds every derived input a `run()` named, to the same bytes; a replay built from a changed recipe drifts instead."""
        requests = {
            "ctl-drc": ("verification/.work/INV.ctl-drc.gds",),
            "ctl-grid": ("verification/.work/INV.ctl-grid.gds",),
            "ctl-abut": ("verification/.work/SHIPPEDV.ctl-abut.placed.gds",),
            "ctl-fault": ("layout/INV.gds", "verification/.work/ctl-fault.cdl"),
            "ctl-nfin": ("verification/.work/INV.ctl-nfin.gds", "verification/.work/ctl-nfin.cdl"),
            "ctl-shapes": ("verification/.work/INV.ctl-shapes.gds",),
        }

        def files_of(request):
            return [request["file"]] if "file" in request else [request["layout"]["file"], request["reference"]["netlist"]]

        klt = WiringFaultKlt(redrawn=(rr.REPO / "layout" / "INV.gds").read_bytes())
        self.assertEqual(self.live(klt, only=("INV", "SHIPPEDV")), 0)
        recorded = {}
        for cid, files in requests.items():
            kind = "lvs" if len(files) == 2 else "drc"
            request = rr.HERE / "records" / "live" / "controls" / cid / f"{kind}.request.json"
            self.assertEqual(files_of(json.loads(request.read_text())), list(files), cid)
            recorded.update((path, self.pin(path)) for path in files if rv.is_derived_input(path))
            self.envelope(f"controls/{cid}/{kind}.json", list(files))
        shutil.rmtree(rr.HERE / ".work")
        code, out, _err = self.go(klt)
        self.assertEqual(code, 0)
        regen = {p for line in out.splitlines() if "[regen " in line for p in line.split("[regen ", 1)[1].rstrip("]").split(", ")}
        self.assertEqual(regen, set(recorded))
        self.assertEqual({path: self.pin(path) for path in recorded}, recorded)
        for changed, envelope in (({"box_dbu": [0, 0, 2, 2]}, "ctl-drc"),
                                  ({"shapes_dbu": [{"layer": [21, 0], "boxes": [[1, 1, 2, 2]]},
                                                   {"layer": [20, 0], "boxes": [[0, 0, 1, 1], [2, 2, 3, 4]]}]}, "ctl-shapes")):
            with self.subTest(envelope=envelope):
                ctl = next(c for c in self.cfg["controls"] if c["id"] == envelope)
                saved = {k: ctl[k] for k in changed}
                ctl.update(changed)
                shutil.rmtree(rr.HERE / ".work")
                code, out, _err = self.go(klt)
                self.assertEqual(code, 1)
                self.assertEqual(out.count("DRIFT"), 1)
                self.assertIn(f"records/r1/controls/{envelope}/drc.json", out)
                ctl.update(saved)

    def test_threshold_row_and_cut_control_replay_from_the_committed_cells(self):
        """A threshold row's stream and a `drc_row_cut_box` control's cut copy and placed row are derived
        inputs `--verify` regenerates before re-checking; an `lvs_threshold` control names committed files only."""
        cfg = copy.deepcopy(self.cfg)
        cfg["threshold_rows"] = [{"id": "mixed", "row": [["INV", "R0"], ["INV", "R0"], ["TAPD", "R0"]]}]
        cfg["controls"] += [
            {"id": "ctl-row", "kind": "drc_row_cut_box", "base_cell": "INV", "row": "mixed", "position": 1,
             "layer": [98, 0], "cut_box_dbu": [1, 1, 2, 2], "expect_rule": "M1.S.2"},
            {"id": "ctl-vt", "kind": "lvs_threshold", "base_cell": "INV", "reference_cell": "SHIPPED"},
            {"id": "ctl-cut", "kind": "drc_cut_box", "base_cell": "INV", "layer": [98, 0], "cut_box_dbu": [1, 1, 2, 2],
             "expect_rule": "M1.S.2"},
        ]
        self.cfg = cfg

        class Klt(WiringFaultKlt, ThresholdKlt):  # the wiring faults and the class mismatch, hash-checked
            pass

        klt = Klt(redrawn=(rr.REPO / "layout" / "INV.gds").read_bytes())
        self.assertEqual(self.live(klt, only=("INV",)), 0)
        rec = rr.HERE / "records" / "live"
        self.assertEqual([r["id"] for r in json.loads((rec / "manifest.json").read_text())["threshold_rows"]], ["mixed"])
        self.envelope("threshold-rows/mixed/drc.json", ["verification/.work/mixed.gds"])
        self.envelope("controls/ctl-row/drc.json", ["verification/.work/INV.ctl-row.placed.gds"])
        self.envelope("controls/ctl-cut/drc.json", ["verification/.work/INV.ctl-cut.gds"])
        self.envelope("controls/ctl-vt/lvs.json", ["layout/INV.gds", "verification/.pdk/lambdapdk-1/l.cdl"])
        plan = rr.derived_plan(klt, rr.load_cells(self.write_cells()), rr.pdk_paths(cfg, rr.HERE / ".pdk"))
        for out in ("verification/.work/mixed.gds", "verification/.work/INV.ctl-row.placed.gds", "verification/.work/INV.ctl-cut.gds"):
            self.assertIn(out, plan, out)
        recorded = {p: self.pin(p) for p in ("verification/.work/mixed.gds", "verification/.work/INV.ctl-row.placed.gds",
                                              "verification/.work/INV.ctl-cut.gds")}
        shutil.rmtree(rr.HERE / ".work")
        rc, out, _err = self.go(klt)
        self.assertEqual(rc, 0, out)
        regen = {p for line in out.splitlines() if "[regen " in line for p in line.split("[regen ", 1)[1].rstrip("]").split(", ")}
        self.assertEqual(regen, set(recorded))
        self.assertEqual({path: self.pin(path) for path in recorded}, recorded)
        # the cut copy is placed at the control's position, under its own name, beside the intact cells
        placed = next(p for p in klt.placed if p[2] == "INV.ctl-row.placed.gds")
        self.assertEqual(placed[1], [[("INV", "R0"), ("INV_CUT", "R0"), ("TAPD", "R0")]])
        self.assertIn({"layer": [98, 0], "cut_box": [1, 1, 2, 2], "as": "INV_CUT"}, klt.injects)
        # a changed cut recipe drifts the replay instead of passing silently
        cfg["controls"][-1]["cut_box_dbu"] = [5, 5, 6, 6]
        shutil.rmtree(rr.HERE / ".work")
        rc, out, _err = self.go(klt)
        self.assertEqual(rc, 1)
        self.assertEqual(out.count("DRIFT"), 1)
        self.assertIn("records/r1/controls/ctl-cut/drc.json", out)

    def test_requesting_either_nfin_input_builds_both_files(self):
        """The plan aliases a `lvs_nfin` control's stream and its CDL to one operation: asking for either writes both."""
        klt = HashCheckingKlt()
        plan = rr.derived_plan(klt, rr.load_cells(self.write_cells()), rr.pdk_paths(self.cfg, rr.HERE / ".pdk"))
        gds, cdl = "verification/.work/INV.ctl-nfin.gds", "verification/.work/ctl-nfin.cdl"
        self.assertIs(plan[gds], plan[cdl])
        (rr.HERE / ".work").mkdir(exist_ok=True)
        for named in (cdl, gds):
            plan[named]()
            self.assertEqual({p for p in (gds, cdl) if (rr.REPO / p).is_file()}, {gds, cdl}, named)
            for p in (gds, cdl):
                (rr.REPO / p).unlink()

    def test_empty_record_reports_and_exits_zero(self):
        rc, out, _err = self.go(HashCheckingKlt())
        self.assertEqual(rc, 0)
        self.assertIn("no drc/lvs envelopes", out)

    def test_unknown_derived_path_is_setup_error(self):
        self.envelope("X/drc.json", ["verification/.work/mystery.gds"])
        rc, out, err = self.go(HashCheckingKlt())
        self.assertEqual(rc, 2)
        self.assertIn("cannot regenerate", err)
        self.assertIn("mystery.gds", err)

    def test_missing_pinned_pdk_member_is_fetched(self):
        calls = []

        def fetch(cfg, pdk_dir):
            calls.append(pdk_dir)
            # the pinned bytes, as the tarball would deliver them
            (pdk_dir / "lambdapdk-1" / "l.gds.gz").write_bytes(b"gds")
            (pdk_dir / "lambdapdk-1" / "l.cdl").write_bytes(CDL.encode())

        klt = HashCheckingKlt()
        self.build_derived(klt)
        self.envelope("SHIPPED/lvs.json", ["verification/.work/SHIPPED.gds",
                                           "verification/.pdk/lambdapdk-1/l.cdl"])
        (self.pdk_dir / "l.cdl").unlink()  # a fresh clone: .pdk is gitignored
        with unittest.mock.patch.object(rr, "fetch_pdk", fetch):
            rc, _out, _err = self.go(klt)
        self.assertEqual(calls, [rr.HERE / ".pdk"])
        self.assertEqual(rc, 0)


class ArchivedDriveRecordTest(unittest.TestCase):
    def test_preserves_reviewed_files_and_replay_inventory(self):
        record = Path(__file__).resolve().parent / "records" / "20261228T004715Z-klt0.10.0"
        # SHA-256 of the per-file checksum list made from the 1,784 loose
        # cell/control files at d51c0c32, before they were packed.
        self.assertEqual(rr.sha256_file(record / "raw-reports.sha256"),
                         "f88c5c4b91b355c111d72850670383d24d6bcb8ba5df54dce29f4f50207c8cba")
        with rv.record_tree(rr, record) as root:
            self.assertEqual(len(list(root.rglob("drc.json"))), 726)
            self.assertEqual(len(list(root.rglob("lvs.json"))), 127)


class LeastEnclosureTest(unittest.TestCase):
    """`klt_helper.least_enclosure` over stub EdgePairs: the enclosed edge's direction
    decides sideways or at-the-ends, and each keeps its minimum."""

    @staticmethod
    def pair(distance, dx, dy):
        class Edge:
            def dx(self):
                return dx

            def dy(self):
                return dy

        class Pair:
            second = Edge()

            def distance(self):
                return distance

        return Pair()

    def test_minimum_per_direction(self):
        pairs = [self.pair(184, 0, 324), self.pair(72, 324, 0), self.pair(184, 0, -324), self.pair(108, -280, 0),
                 self.pair(68, 0, -108)]
        self.assertEqual(klt_helper.least_enclosure(pairs, 4), {"horizontal": 18, "vertical": 17})

    def test_nothing_enclosed(self):
        self.assertEqual(klt_helper.least_enclosure([], 4), {"horizontal": None, "vertical": None})

    def test_a_diagonal_edge_counts_towards_neither(self):
        self.assertEqual(klt_helper.least_enclosure([self.pair(40, 3, 4)], 4), {"horizontal": None, "vertical": None})


class ThresholdRowSummaryTest(unittest.TestCase):
    """`summary()` renders a threshold row's marker geometry (`observed.markers`, the `vt` output):
    one line per VT layer with the least enclosure figures against the deck's rule values."""

    def test_row_lines_name_the_figures_against_the_rules(self):
        vt = {"markers": {"98/0": [{"bbox_nm": [162, 0, 594, 270], "area_nm2": 116640, "is_box": True}]},
              "least_enclosure": {"98/0": {"active_covered": 6, "gate_passed": 14, "active_side_nm": 46, "active_end_nm": 27,
                                            "gate_side_nm": 17, "gate_end_nm": 18}},
              "overlaps": [{"layers": ["97/0", "98/0"], "area_nm2": 0}]}
        bare = {"status": "clean", "rule_counts": {}, "markers": {"markers": {}, "overlaps": []}}
        m = {"record_id": "r", "overall": "PASS", "klt_version": "0.10.0", "klayout_version": "0", "statement": "s",
             "pdk": {"name": "p", "version": "1", "asap7_release": "r"}, "pdk_files_sha256": {},
             "deck": {"path": "d", "rule_categories": 272}, "cells": [], "controls": [],
             "drawn_rules_fired_by_controls": [], "drawn_rules_exercised_incidentally": [], "drawn_rules_unexercised": [],
             "threshold_rows": [{"id": "mixed", "cells": ["D", "D_LVT"], "result": "PASS", "observed": dict(bare, markers=vt)},
                                {"id": "bare", "cells": ["D"], "result": "PASS", "observed": bare}]}
        text = rr.summary(m, [])
        self.assertIn("- `mixed` 98/0 (LVT), x 162..594 nm: 6 ACTIVE covered, 14 gates passed; least enclosure "
                      "46 nm (LVT.ACTIVE.EN.1 needs 46); 27 nm (LVT.ACTIVE.EN.2 needs 27); 17 nm (LVT.GATE.EX.1 needs 7); "
                      "18 nm (LVT.GATE.EX.2 needs 7); shared area 0 nm^2 with 97/0", text)
        self.assertNotIn("- `bare` 98/0", text)


class KltHelperDeterminismTest(unittest.TestCase):
    """The same `place` spec written twice is byte-identical (issue #156).

    Needs the real klayout.db, so it runs where klt's stack is installed (CI
    attests this file as item 10's audit command on a klt runner) and skips
    elsewhere; the rest of this file stays stdlib-only.
    """

    def test_place_twice_is_byte_identical(self):
        try:
            import klayout.db  # noqa: F401
        except ImportError:
            self.skipTest("klayout.db not importable; run under klt's interpreter or CI")
        import klayout.db as db
        tmp = scratch_dir(self)
        src = tmp / "cell.gds"
        lay = db.Layout()
        lay.dbu = 0.00025
        c = lay.create_cell("INV")
        c.shapes(lay.layer(100, 0)).insert(db.Box(0, 0, 1080, 3240))
        opt = db.SaveLayoutOptions()
        opt.format = "GDS2"
        opt.gds2_write_timestamps = False
        lay.write(str(src), opt)
        spec = {"top": "TOP", "libs": {"INV": str(src)}, "rows": [[["INV", "R0"], ["INV", "MX"]]]}
        outs = []
        for i in range(2):
            out = tmp / f"out{i}.gds"
            klt_helper.main(["place", json.dumps(spec), str(out)])
            outs.append(out.read_bytes())
        self.assertTrue(outs[0])
        self.assertEqual(outs[0], outs[1])


class HelperCwdTest(unittest.TestCase):
    """`Klt._helper` pins the subprocess cwd to REPO (issue #192).

    The derived plan's verdict branch hands `_helper` a repo-relative stream
    (`verification/.work/<name>.gds`), so a `--verify` run from any cwd must
    resolve it the way `Klt.run`/`Klt.check` already do; stdlib-only, no klt.
    """

    def test_helper_runs_with_repo_cwd(self):
        klt = rr.Klt.__new__(rr.Klt)
        klt.python = sys.executable
        fake = unittest.mock.Mock(returncode=0, stdout="{}", stderr="")
        with unittest.mock.patch.object(rr.subprocess, "run", return_value=fake) as run:
            self.assertEqual(klt._helper("info"), "{}")
        args, kwargs = run.call_args
        self.assertEqual(args[0], [sys.executable, "-I", str(rr.HERE / "klt_helper.py"), "info"])
        self.assertEqual(kwargs["cwd"], rr.REPO)


class KltScrubTest(unittest.TestCase):
    """`Klt.scrub`: the payload goes to klt_helper.py's `scrub` on stdin under klt's interpreter (stdlib-only, no klt)."""

    def scrub(self, stdout, returncode=0):
        klt = rr.Klt.__new__(rr.Klt)
        klt.python = sys.executable
        fake = unittest.mock.Mock(returncode=returncode, stdout=stdout, stderr="boom")
        with unittest.mock.patch.object(rr.subprocess, "run", return_value=fake) as run:
            result = klt.scrub({"deck": "/opt/klt/klayout_tools/decks/asap7.drc"})
        return result, run.call_args

    def test_payload_travels_on_stdin_and_the_scrubbed_json_comes_back(self):
        result, (args, kwargs) = self.scrub('{"deck": "<klt-install>/klayout_tools/decks/asap7.drc"}')
        self.assertEqual(result, {"deck": "<klt-install>/klayout_tools/decks/asap7.drc"})
        self.assertEqual(args[0], [sys.executable, "-I", str(rr.HERE / "klt_helper.py"), "scrub"])
        self.assertEqual(json.loads(kwargs["input"]), {"deck": "/opt/klt/klayout_tools/decks/asap7.drc"})
        self.assertEqual(kwargs["cwd"], rr.REPO)

    def test_a_failing_helper_is_a_setup_error(self):
        with self.assertRaises(rr.SetupError):
            self.scrub("", returncode=1)


class ScrubSubsTest(unittest.TestCase):
    """klt_helper.scrub_subs: the (root, tag) pairs the `scrub` branch hands klt's scrub_payload, longest root first."""

    PKG = "/opt/hostedtoolcache/site-packages"

    def test_the_install_directory_is_always_a_root(self):
        self.assertEqual(klt_helper.scrub_subs({"deck": "/x/decks/asap7.drc"}, self.PKG),
                         [(self.PKG, "<klt-install>")])

    def test_a_recorded_absolute_binary_adds_its_directory(self):
        subs = klt_helper.scrub_subs({"environment": {"klayout_binary": "/usr/bin/klayout"}}, self.PKG)
        self.assertEqual(subs, [(self.PKG, "<klt-install>"), ("/usr/bin", "<klayout-bin>")])

    def test_only_the_klayout_binary_adds_a_root(self):
        self.assertEqual(klt_helper.scrub_subs({"environment": {"netgen_binary": "/opt/netgen/bin/netgen"}}, self.PKG),
                         [(self.PKG, "<klt-install>")])

    def test_no_environment_or_a_bare_binary_name_adds_no_root(self):
        for payload in ({}, "/a/string", [], {"environment": {}}, {"environment": {"klayout_binary": None}},
                        {"environment": {"klayout_binary": "klayout"}}):
            self.assertEqual(klt_helper.scrub_subs(payload, self.PKG), [(self.PKG, "<klt-install>")], payload)

    def test_the_longest_root_is_applied_first(self):
        subs = klt_helper.scrub_subs({"environment": {"klayout_binary": "/opt/klt/bin/klayout"}}, "/opt/klt")
        self.assertEqual(subs, [("/opt/klt/bin", "<klayout-bin>"), ("/opt/klt", "<klt-install>")])


def run_helper_scrub(stdin_text):
    """Run klt_helper.main(["scrub"]) with `stdin_text` as its stdin; returns its stdout."""
    out = io.StringIO()
    with unittest.mock.patch.object(sys, "stdin", io.StringIO(stdin_text)), contextlib.redirect_stdout(out):
        klt_helper.main(["scrub"])
    return out.getvalue()


class HelperScrubTest(unittest.TestCase):
    """klt_helper's `scrub` branch against a stub klayout_tools: the payload on stdin goes through
    klt's scrub_payload with scrub_subs' roots, and the result is what gets printed."""

    def setUp(self):
        self.tmp = scratch_dir(self)
        self.calls = []
        pkg = types.ModuleType("klayout_tools")
        pkg.__path__ = [str(self.tmp / "site-packages" / "klayout_tools")]

        def scrub_payload(payload, subs):
            self.calls.append((payload, subs))
            return {"scrubbed": subs}
        env = types.ModuleType("klayout_tools.env_provenance")
        env.scrub_payload = scrub_payload
        pkg.env_provenance = env
        kl, db, _res = place_db({})  # main() imports klayout.db before it dispatches; scrub never uses it
        self.stubs = {"klayout": kl, "klayout.db": db, "klayout_tools": pkg, "klayout_tools.env_provenance": env}

    def test_scrub_hands_scrub_payload_the_install_dir_and_the_binary_dir(self):
        payload = {"deck": str(self.tmp / "site-packages" / "klayout_tools" / "decks" / "asap7.drc"),
                   "environment": {"klayout_binary": "/usr/bin/klayout"}}
        saved = sys.modules.copy()
        sys.modules.update(self.stubs)
        try:
            out = run_helper_scrub(json.dumps(payload))
        finally:
            sys.modules.clear()
            sys.modules.update(saved)
        self.assertEqual(json.loads(out), {"scrubbed": [[str(self.tmp / "site-packages"), "<klt-install>"],
                                                        ["/usr/bin", "<klayout-bin>"]]})
        self.assertEqual(self.calls, [(payload, [(str(self.tmp / "site-packages"), "<klt-install>"),
                                                 ("/usr/bin", "<klayout-bin>")])])


class HelperScrubRealKltTest(unittest.TestCase):
    """The `scrub` branch under the real klayout_tools (CI's runner has it; elsewhere this skips).

    The tags are the lint's own template placeholders, so the scrubbed payload carries no absolute
    host path for `env_provenance.find_absolute_path_fields`, the detector behind `lint-envelope`,
    and nothing outside the two path fields changes.
    """

    def test_scrubbed_payload_carries_no_absolute_path_and_nothing_else_changes(self):
        try:
            import klayout_tools
            from klayout_tools.env_provenance import find_absolute_path_fields
        except ImportError:
            self.skipTest("klayout_tools not importable; run under klt's interpreter or CI")
        pkg_dir = os.path.dirname(klayout_tools.__path__[0])
        payload = {"deck": os.path.join(pkg_dir, "klayout_tools", "decks", "asap7.drc"),
                   "environment": {"klayout_binary": "/usr/bin/klayout", "klayout_binary_sha256": "ab"},
                   "provenance": {"deck": {"content_hash": "sha256:x", "name": "asap7.drc"}, "klt_version": "0.10.0"},
                   "rule_counts": {"M1.S.2": 1}}
        self.assertTrue(find_absolute_path_fields(payload))  # the control: unscrubbed, the lint finds the paths
        out = json.loads(run_helper_scrub(json.dumps(payload)))
        self.assertEqual(out["deck"], "<klt-install>/klayout_tools/decks/asap7.drc")
        self.assertEqual(out["environment"], {"klayout_binary": "<klayout-bin>/klayout", "klayout_binary_sha256": "ab"})
        self.assertEqual({k: v for k, v in out.items() if k not in ("deck", "environment")},
                         {k: v for k, v in payload.items() if k not in ("deck", "environment")})
        self.assertEqual(find_absolute_path_fields(out), [])


class InjectBoxTest(unittest.TestCase):
    """`box_dbu` (one box), `boxes_dbu` (several) and `shapes_dbu` (several layers) on a drc_inject_box control."""

    def test_inject_spec_single_box(self):
        spec = rr.inject_spec({"id": "c", "layer": [11, 0], "box_dbu": [1, 2, 3, 4]})
        self.assertEqual(spec, {"layer": [11, 0], "box": [1, 2, 3, 4]})

    def test_inject_spec_multiple_boxes(self):
        boxes = [[1, 2, 3, 4], [5, 6, 7, 8]]
        spec = rr.inject_spec({"id": "c", "layer": [11, 0], "boxes_dbu": boxes})
        self.assertEqual(spec, {"layer": [11, 0], "boxes": boxes})

    def test_inject_spec_rejects_both_keys(self):
        with self.assertRaises(rr.SetupError):
            rr.inject_spec({"id": "c", "layer": [11, 0], "box_dbu": [1, 2, 3, 4], "boxes_dbu": [[1, 2, 3, 4]]})

    def test_inject_spec_rejects_neither_key(self):
        with self.assertRaises(rr.SetupError):
            rr.inject_spec({"id": "c", "layer": [11, 0]})

    def test_inject_spec_shape_groups(self):
        groups = [{"layer": [21, 0], "boxes": [[1, 2, 3, 4]]}, {"layer": [20, 0], "boxes": [[5, 6, 7, 8], [9, 10, 11, 12]]}]
        self.assertEqual(rr.inject_spec({"id": "c", "shapes_dbu": groups}), {"groups": groups})

    def test_inject_spec_rejects_shapes_with_a_box_key(self):
        with self.assertRaises(rr.SetupError):
            rr.inject_spec({"id": "c", "layer": [21, 0], "shapes_dbu": [{"layer": [21, 0], "boxes": [[1, 2, 3, 4]]}],
                            "box_dbu": [1, 2, 3, 4]})

    def test_inject_spec_rejects_a_group_without_layer_or_boxes(self):
        for group in ({"layer": [21, 0]}, {"boxes": [[1, 2, 3, 4]]}, [[21, 0], [[1, 2, 3, 4]]]):
            with self.subTest(group=group), self.assertRaises(rr.SetupError):
                rr.inject_spec({"id": "c", "shapes_dbu": [group]})

    def test_inject_spec_cut_box(self):
        self.assertEqual(rr.inject_spec({"id": "c", "layer": [98, 0], "cut_box_dbu": [1, 2, 3, 4]}),
                         {"layer": [98, 0], "cut_box": [1, 2, 3, 4]})

    def test_inject_spec_rejects_a_cut_with_an_added_box(self):
        with self.assertRaises(rr.SetupError):
            rr.inject_spec({"id": "c", "layer": [98, 0], "cut_box_dbu": [1, 2, 3, 4], "box_dbu": [1, 2, 3, 4]})

    def test_helper_cuts_the_box_from_the_layer_and_renames_the_copy(self):
        """klt_helper's `extract` cut branch against a stub klayout.db: the marker loses the strip, the copy is `as`."""
        argv = ["extract", "D.gds", "D", str(self.out),
                json.dumps({"layer": [98, 0], "cut_box": [608, 0, 648, 1080], "as": "D_CUT"})]
        result = run_klt_helper(cut_db({"D": (0, 0, 648, 1080)}), argv)
        self.assertEqual(result.created, ["D_CUT"])
        self.assertEqual(result.copied, [((98, 0), (0, 0, 648, 1080))])  # copy_tree carried the marker over
        self.assertEqual(result.layers[(98, 0)], [(0, 0, 608, 1080)])   # and the cut trimmed it

    def run_helper_extract(self, inject):
        """Run klt_helper.py's `extract` branch against a stub `klayout.db`.

        The real branch only runs under klt's interpreter, so the module is
        stubbed to record what it was asked to insert. This is the only place
        the box-insertion loop itself is exercised.
        """
        argv = ["extract", "CELL.gds", "CELL", str(self.out)]
        if inject is not None:
            argv.append(json.dumps(inject))
        return run_klt_helper(place_db({"CELL": (100, 200)}), argv).boxes

    def setUp(self):
        self.tmp = scratch_dir(self)
        self.out = self.tmp / "out.gds"

    def test_helper_inserts_the_single_box(self):
        self.assertEqual(self.run_helper_extract({"layer": [11, 0], "box": [1, 2, 3, 4]}),
                         [("Box", 1, 2, 3, 4)])

    def test_helper_inserts_every_box(self):
        boxes = [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]
        self.assertEqual(self.run_helper_extract({"layer": [11, 0], "boxes": boxes}),
                         [("Box", *b) for b in boxes])

    def test_helper_inserts_every_group_on_its_layer(self):
        groups = [{"layer": [21, 0], "boxes": [[1, 2, 3, 4]]}, {"layer": [20, 0], "boxes": [[5, 6, 7, 8], [9, 10, 11, 12]]}]
        result = run_klt_helper(place_db({"CELL": (100, 200)}), ["extract", "CELL.gds", "CELL", str(self.out), json.dumps({"groups": groups})])
        self.assertEqual(result.boxes, [("Box", 1, 2, 3, 4), ("Box", 5, 6, 7, 8), ("Box", 9, 10, 11, 12)])
        self.assertEqual(result.box_layers, [(21, 0), (20, 0), (20, 0)])

    def test_helper_inserts_nothing_without_an_inject(self):
        self.assertEqual(self.run_helper_extract(None), [])
        self.assertTrue(self.out.is_file())


def cut_db(markers):
    """A stdlib-only `klayout.db` stub for klt_helper's `extract` cut branch.

    `markers` maps a cell name -> the one box (dbu) the stream holds for it on
    98/0. `Region` is rectangles only: a Shapes or a Box in, `-` is rectangle
    difference, `each()` yields boxes that are their own bbox. Returns
    (pkg, db, CutResult).
    """
    result = CutResult()

    class Box:
        def __init__(self, left, bottom, right, top):
            self.left, self.bottom, self.right, self.top = left, bottom, right, top

        def width(self):
            return self.right - self.left

        def height(self):
            return self.top - self.bottom

        def __iter__(self):
            return iter((self.left, self.bottom, self.right, self.top))

        def is_box(self):
            return True

        def bbox(self):
            return self

    def subtract(b, c):
        if c.right <= b.left or c.left >= b.right or c.top <= b.bottom or c.bottom >= b.top:
            return [b]
        out = []
        if c.left > b.left:
            out.append(Box(b.left, b.bottom, c.left, b.top))
        if c.right < b.right:
            out.append(Box(c.right, b.bottom, b.right, b.top))
        l, r = max(b.left, c.left), min(b.right, c.right)
        if c.bottom > b.bottom:
            out.append(Box(l, b.bottom, r, c.bottom))
        if c.top < b.top:
            out.append(Box(l, c.top, r, b.top))
        return out

    class Region:
        def __init__(self, src):
            self.boxes = [Box(*b) for b in src] if isinstance(src, Shapes) else [src]

        def __sub__(self, cut):
            new = Region.__new__(Region)
            new.boxes = [piece for b in self.boxes for piece in subtract(b, cut.boxes[0])]
            return new

        def each(self):
            return iter(self.boxes)

    class Shapes:
        def __init__(self, layer):
            self.layer, self.items = layer, []

        def __iter__(self):
            return iter(self.items)

        def insert(self, item):
            self.items.append(Box(*item))

        def clear(self):
            self.items.clear()

    class Cell:
        def __init__(self, name):
            self.name, self.by_layer = name, {}

        def copy_tree(self, other):
            for layer, sh in other.by_layer.items():
                mine = self.shapes(layer)
                mine.items = [Box(*b) for b in sh.items]
                result.copied.extend((layer, tuple(b)) for b in mine.items)

        def shapes(self, layer):
            return self.by_layer.setdefault(layer, Shapes(layer))

    class Layout:
        def __init__(self):
            self.dbu, self.cells = 0.00025, {}

        def read(self, path):
            name = Path(path).stem
            if name not in markers:
                sys.exit("cell not found in stream: " + name)
            c = Cell(name)
            c.shapes((98, 0)).insert(markers[name])
            self.cells[name] = c

        def cell(self, name):
            return self.cells.get(name)

        def create_cell(self, name):
            c = Cell(name)
            self.cells[name] = c
            result.created.append(name)
            return c

        def layer(self, l, dt=0):
            return (l, dt)

        def write(self, out, opts=None):
            assert opts is not None and opts.gds2_write_timestamps is False
            Path(out).write_bytes(b"gds")
            for layer, sh in self.cells[result.created[-1]].by_layer.items():
                result.layers[layer] = [tuple(b) for b in sh.items]

    class SaveLayoutOptions:
        format = None
        gds2_write_timestamps = True

    db = types.ModuleType("klayout.db")
    db.Layout, db.Box = Layout, Box
    db.Region, db.SaveLayoutOptions = Region, SaveLayoutOptions
    pkg = types.ModuleType("klayout")
    pkg.db = db
    return pkg, db, result


class CutResult:
    """What the `cut_db` stub recorded: the cell created, what copy_tree carried in, what was written out."""

    def __init__(self):
        self.created = []  # names passed to create_cell, in order
        self.copied = []   # [(layer, box)] copy_tree moved into the created cell, before any cut
        self.layers = {}   # layer -> [boxes] left in the created cell at write time


class PlaceResult:
    """What the `place` stub recorded: resolved placements, rail texts, create_cell order."""

    def __init__(self):
        self.placements = []  # [(cell name, (code, x, y)), ...] in insert order
        self.texts = []       # [(layer, string, x, y), ...]
        self.created = []     # names passed to create_cell, in order
        self.boxes = []       # non-Text items inserted into a Shapes, in insert order
        self.box_layers = []  # the (layer, datatype) each of those went to, same order


def place_db(cells, *, dbu=0.00025, origin=(0, 0), missing=()):
    """Build a stdlib-only `klayout.db` stub sufficient for klt_helper's `place` branch.

    `cells` maps name -> (w, h) dbu dims of the cell's 100/0 boundary box;
    `origin` is the (left, bottom) of that box (non-(0, 0) trips the
    boundary-at-origin guard); `missing` names sit in spec["libs"] but are
    absent from their stream (`Layout.cell()` -> None, the only way to reach
    the cell-not-found guard); `dbu` is the stream dbu (mismatching 0.00025
    trips the dbu guard). Returns (pkg, db, PlaceResult).
    """
    result = PlaceResult()
    raw_installs = []  # (cell_index, (code, x, y)) until `write` resolves names

    class Box:
        def __init__(self, left, bottom, right, top):
            self.left, self.bottom, self.right, self.top = left, bottom, right, top

        def width(self):
            return self.right - self.left

        def height(self):
            return self.top - self.bottom

    class Point:
        def __init__(self, x, y):
            self.x, self.y = x, y

    class Trans:
        R0, M0, M90, R180 = "R0", "M0", "M90", "R180"

        def __init__(self, *a):
            if len(a) == 1:  # displacement-only form: Trans(Point)
                self.code, self.x, self.y = None, a[0].x, a[0].y
            else:
                self.code, self.x, self.y = a

    class CellInstArray:
        def __init__(self, cell_index, trans):
            self.cell_index, self.trans = cell_index, trans

    class Text:
        def __init__(self, string, trans):
            self.string, self.x, self.y = string, trans.x, trans.y

    class Region:
        def __init__(self, shapes):
            boxes = list(shapes)
            self._bbox = Box(min(b.left for b in boxes), min(b.bottom for b in boxes),
                             max(b.right for b in boxes), max(b.top for b in boxes))

        def bbox(self):
            return self._bbox

    class Shapes:
        def __init__(self, layer):
            self.layer = layer

        def insert(self, item):
            if isinstance(item, Text):
                result.texts.append((self.layer, item.string, item.x, item.y))
            else:
                result.boxes.append(item)
                result.box_layers.append(self.layer)

    class Cell:
        def __init__(self, name, index, boxes):
            self.name, self.index, self.boxes = name, index, boxes

        def cell_index(self):
            return self.index

        def copy_tree(self, other):
            pass

        def begin_shapes_rec(self, layer):
            return [Box(l + origin[0], b + origin[1], r + origin[0], t + origin[1])
                    for l, b, r, t in self.boxes]

        def shapes(self, layer):
            return Shapes(layer)

        def insert(self, inst):
            raw_installs.append((inst.cell_index, (inst.trans.code, inst.trans.x, inst.trans.y)))

    class Layout:
        def __init__(self):
            self.dbu = 0.00025  # per-instance: streams get `dbu` on read, the output stays 0.00025
            self.cells = {}
            self._next = 0

        def read(self, path):
            self.dbu = dbu
            name = Path(path).stem  # one cell per stream, named by its file
            if name in cells and name not in missing:
                w, h = cells[name]
                self._next += 1
                self.cells[name] = Cell(name, ("stream", path, self._next), [(0, 0, w, h)])

        def cell(self, name):
            return self.cells.get(name)

        def create_cell(self, name):
            result.created.append(name)
            self._next += 1
            c = Cell(name, ("out", self._next), [])
            self.cells[name] = c
            return c

        def layer(self, l, dt=0):
            return (l, dt)

        def write(self, out, opts=None):
            assert opts is not None and opts.gds2_write_timestamps is False
            Path(out).write_bytes(b"gds")
            names = {c.index: nm for nm, c in self.cells.items()}
            result.placements = [(names[i], t) for i, t in raw_installs]

    class SaveLayoutOptions:
        format = None
        gds2_write_timestamps = True

    db = types.ModuleType("klayout.db")
    db.Layout, db.Box = Layout, lambda *a: ("Box", *a)
    db.Point, db.Trans = Point, Trans
    db.CellInstArray, db.Text, db.Region = CellInstArray, Text, Region
    db.SaveLayoutOptions = SaveLayoutOptions
    pkg = types.ModuleType("klayout")
    pkg.db = db
    return pkg, db, result


def run_klt_helper(stub, argv):
    """Run klt_helper.main(argv) with `stub` (from place_db) installed as klayout.db.

    sys.modules is restored afterwards. Returns the stub's PlaceResult.
    """
    saved = sys.modules.copy()
    sys.modules["klayout"], sys.modules["klayout.db"] = stub[0], stub[1]
    try:
        klt_helper.main(argv)
    finally:
        sys.modules.clear()
        sys.modules.update(saved)
    return stub[2]


class HelperPlaceTest(unittest.TestCase):
    """klt_helper's `place` branch against a stub klayout.db, via main(argv).

    Expected values are the Curator's measured table (issue #151): cells
    A = 100x200, B = 40x200 dbu. The spec's MX/MY orient codes map to
    KLayout's M0/M90 — assertions use the KLayout codes the stub records.
    """

    def run_place(self, stub, rows, rail_labels=False):
        spec = {"top": "TOP", "libs": {"A": "A.gds", "B": "B.gds"}, "rows": rows}
        if rail_labels:
            spec["rail_labels"] = True
        out = self.tmp / "out.gds"
        return out, run_klt_helper(stub, ["place", json.dumps(spec), str(out)])

    def setUp(self):
        self.tmp = scratch_dir(self)

    def test_row_advances_x_by_cell_width(self):
        _, res = self.run_place(place_db({"A": (100, 200), "B": (40, 200)}),
                                [[["A", "R0"], ["B", "R0"]]])
        self.assertEqual(res.placements, [("A", ("R0", 0, 0)), ("B", ("R0", 100, 0))])

    def test_orientations_map_to_klayout_codes_and_rows_stack(self):
        _, res = self.run_place(place_db({"A": (100, 200)}),
                                [[["A", "MX"]], [["A", "MY"]]])
        self.assertEqual(res.placements, [("A", ("M0", 0, 200)), ("A", ("M90", 100, 200))])

    def test_mixed_orientation_row(self):
        _, res = self.run_place(place_db({"A": (100, 200), "B": (40, 200)}),
                                [[["A", "MX"], ["B", "R180"]]])
        self.assertEqual(res.placements, [("A", ("M0", 0, 200)), ("B", ("R180", 140, 200))])

    def test_r180_applies_both_offsets(self):
        _, res = self.run_place(place_db({"A": (100, 200)}), [[["A", "R180"]]])
        self.assertEqual(res.placements, [("A", ("R180", 100, 200))])

    def test_empty_row_is_a_spacer(self):
        # run_regression.py passes [] rows as spacers: y advances, nothing placed.
        _, res = self.run_place(place_db({"A": (100, 200)}),
                                [[["A", "R0"]], [], [["A", "R0"]]])
        self.assertEqual(res.placements, [("A", ("R0", 0, 0)), ("A", ("R0", 0, 400))])

    def test_rail_labels_center_on_last_row_midpoint(self):
        out, res = self.run_place(place_db({"A": (100, 200), "B": (40, 200)}),
                                  [[["A", "R0"], ["B", "R0"]]], rail_labels=True)
        self.assertEqual(res.texts, [((19, 251), "VSS", 70, 0), ((19, 251), "VDD", 70, 200)])
        self.assertTrue(out.is_file())

    def test_no_rail_labels_without_the_flag(self):
        _, res = self.run_place(place_db({"A": (100, 200)}), [[["A", "R0"]]])
        self.assertEqual(res.texts, [])

    def test_same_cell_twice_in_a_row_shares_one_copy(self):
        _, res = self.run_place(place_db({"A": (100, 200)}), [[["A", "R0"], ["A", "R0"]]])
        self.assertEqual(res.placements, [("A", ("R0", 0, 0)), ("A", ("R0", 100, 0))])
        self.assertEqual(res.created, ["TOP", "A"])  # memoized: one copy serves both placements

    def test_cell_absent_from_its_stream_exits(self):
        # The guard is reachable only with the cell in spec["libs"] but missing
        # from the stream; omitting it from libs would KeyError first.
        stub = place_db({"A": (100, 200)}, missing={"A"})
        with self.assertRaises(SystemExit) as cm:
            self.run_place(stub, [[["A", "R0"]]])
        self.assertIn("cell not found in stream: A", str(cm.exception))

    def test_stream_dbu_mismatch_exits(self):
        stub = place_db({"A": (100, 200)}, dbu=0.001)
        with self.assertRaises(SystemExit) as cm:
            self.run_place(stub, [[["A", "R0"]]])
        self.assertIn("stream dbu is not 0.00025 um: A.gds", str(cm.exception))

    def test_boundary_off_origin_exits(self):
        stub = place_db({"A": (100, 200)}, origin=(50, 10))
        with self.assertRaises(SystemExit) as cm:
            self.run_place(stub, [[["A", "R0"]]])
        self.assertIn("cell boundary (100/0) does not start at the origin: A", str(cm.exception))

    def test_mixed_row_heights_exit(self):
        stub = place_db({"A": (100, 200), "B": (40, 400)})
        with self.assertRaises(SystemExit) as cm:
            self.run_place(stub, [[["A", "R0"]], [["B", "R0"]]])
        self.assertIn("cells in a stack must share one height: B", str(cm.exception))


class ThresholdKlt(FakeKlt):
    """A klt whose extractor classes an LVT variant's devices `nmos_lvt`/`pmos_lvt` and whose
    comparer reports the class difference when the reference is another cell's CDL."""

    rvt_classes = False

    def extract_report(self, gds, cell, netlist=None):
        env, err = super().extract_report(gds, cell, netlist)
        if "LVT" in cell and not self.rvt_classes:
            for d in env["devices"]:
                d["class"] = d["class"].replace("_rvt", "_lvt")
        return env, err

    def run(self, cmd, request):
        env, err = super().run(cmd, request)
        if cmd == "lvs" and request["reference"]["top"] != request["layout"]["top"]:
            env = {"status": "mismatch", "category_counts": {"device.class": 1}, "mismatches": [
                {"category": "device.class", "severity": "error", "property": None,
                 "description": "matched device has a different device class on each side (layout: nmos_lvt, reference: nmos_rvt)",
                 "device": {"layout": "$1", "reference": "MM0", "class": "nmos_lvt"}}]}
        return env, err


class ThresholdVariantTest(RegressionCheckout):
    """The LVT/SLVT twins of a drawn cell (issue #410) and the controls and rows that go with them."""

    def setUp(self):
        super().setUp()
        lvt_cdl = CDL.replace("INVx1_X", "D_LVT").replace("_rvt", "_lvt")
        for sub, name, data in (("layout", "D.gds", b"drawn-gds"), ("layout", "D_LVT.gds", b"drawn-gds"),
                                ("design", "D.cdl", CDL.replace("INVx1_X", "D").encode()),
                                ("design", "D_LVT.cdl", lvt_cdl.encode()),
                                ("design", "draw_D.py", b"# script"), ("design", "draw_D_LVT.py", b"# script")):
            (self.tmp / sub).mkdir(exist_ok=True)
            (self.tmp / sub / name).write_bytes(data)
        self.cfg = {
            "pdk": self.pdk, "lvs_options": {}, "cell_lvs_options": {"anchor_top_level_pins": True},
            "library_neighbour": "D", "library_tap": "D",
            "cells": [
                {"name": "D", "source": "drawn", "gds": "layout/D.gds", "cdl": "design/D.cdl", "script": "design/draw_D.py"},
                {"name": "D_LVT", "source": "drawn", "gds": "layout/D_LVT.gds", "cdl": "design/D_LVT.cdl",
                 "script": "design/draw_D_LVT.py", "threshold": "LVT", "variant_of": "D", "neighbour": "D"},
            ],
            "threshold_rows": [{"id": "mixed", "row": [["D", "R0"], ["D_LVT", "R0"], ["D_LVT", "R0"]]},
                               {"id": "lvt-only", "row": [["D_LVT", "MX"]]}],
            "controls": [
                {"id": "ctl-cut", "kind": "drc_cut_box", "base_cell": "D_LVT", "layer": [98, 0], "cut_box_dbu": [1, 1, 2, 2],
                 "expect_rule": "M1.S.2"},
                {"id": "ctl-vt", "kind": "lvs_threshold", "base_cell": "D_LVT", "reference_cell": "D"},
                {"id": "ctl-row", "kind": "drc_row_cut_box", "base_cell": "D_LVT", "row": "mixed", "position": 2,
                 "layer": [98, 0], "cut_box_dbu": [1, 1, 2, 2], "expect_rule": "M1.S.2"},
            ],
        }

    def row(self, cell, record_id="r1"):
        m = json.loads((rr.HERE / "records" / record_id / "manifest.json").read_text())
        return next(c for c in m["cells"] if c["cell"] == cell), {c["id"]: c for c in m["controls"]}, m

    def test_variant_takes_every_per_cell_check_under_its_threshold_classes(self):
        klt = ThresholdKlt()
        self.assertEqual(self.go(klt)[0], 0)
        rvt, controls, m = self.row("D")
        lvt = self.row("D_LVT")[0]
        self.assertEqual((lvt["reproducible"], lvt["drc"], lvt["lvs"]), ("PASS", "PASS", "PASS"))
        self.assertEqual(lvt["nfin_reconcile"]["observed"]["classes"], ["nmos_lvt", "pmos_lvt"])
        self.assertEqual(lvt["nfin_reconcile"]["expected_classes"], ["nmos_lvt", "pmos_lvt"])
        self.assertEqual(lvt["nfin_reconcile"]["result"], "PASS")
        self.assertIsNone(rvt["nfin_reconcile"]["expected_classes"])
        # abutment cases beside the RVT cell and the grid check, but no library pair or row-end case
        self.assertEqual(len(lvt["cases"]), 1 + 16 + 1)
        self.assertEqual({c["id"] for c in rvt["cases"]} - {c["id"] for c in lvt["cases"]}, {"case2-pairs", "case4-ends"})
        self.assertTrue(all(c["result"] == "PASS" for c in lvt["cases"]))
        # the library roster and the library stream are the RVT cells alone
        self.assertEqual(m["library"]["cells"], ["D"])
        library = next(p for p in klt.placed if p[2] == "A7S_75t_R_LIBRARY.gds")
        self.assertEqual(library[1], [[("D", "R0")]])
        merged = next(p for p in klt.placed if p[2] == "LIBRARY_CASES.gds")
        self.assertNotIn("D_LVT", merged[0])
        # an LVS fault control expands over the variant too, under an id that carries the threshold
        cfg = dict(self.cfg, controls=[{"id": "lvs", "kind": "lvs_each_drawn", "variants": ["nfin+1"]}])
        self.assertEqual([c["id"] for c in rc.expand_controls(cfg)], ["lvs-nfin+1-D", "lvs-nfin+1-D_LVT"])

    def test_variant_extracted_under_another_class_fails_the_run(self):
        class Rvt(ThresholdKlt):
            rvt_classes = True  # the marker was not read: the layout still extracts as RVT

        self.assertEqual(self.go(Rvt())[0], 1)
        lvt, _controls, m = self.row("D_LVT")
        self.assertEqual(lvt["nfin_reconcile"]["result"], "FAIL")
        self.assertEqual(lvt["nfin_reconcile"]["observed"]["classes"], ["nmos_rvt", "pmos_rvt"])
        self.assertEqual(m["overall"], "FAIL")

    def test_cut_box_control_cuts_and_fires_only_where_the_clean_cell_is_silent(self):
        klt = ThresholdKlt()
        self.assertEqual(self.go(klt)[0], 0)
        ctl = self.row("D_LVT")[1]["ctl-cut"]
        self.assertEqual(ctl["result"], "CAUGHT")
        self.assertFalse(ctl["fires_on_clean_cell"])
        self.assertIn({"layer": [98, 0], "cut_box": [1, 1, 2, 2]}, klt.injects)
        request = json.loads((rr.HERE / "records/r1/controls/ctl-cut/drc.request.json").read_text())
        self.assertEqual(request["file"], "verification/.work/D_LVT.ctl-cut.gds")

    def test_threshold_control_needs_a_device_class_error(self):
        class NoClassEntry(ThresholdKlt):
            def run(self, cmd, request):
                env, err = super().run(cmd, request)
                if cmd == "lvs" and env.get("mismatches"):
                    env = dict(env, mismatches=[m for m in env["mismatches"] if m["category"] != "device.class"])
                return env, err

        self.assertEqual(self.go(NoClassEntry())[0], 1)
        ctl = self.row("D_LVT")[1]["ctl-vt"]
        self.assertEqual(ctl["result"], "MISSED")
        self.assertEqual(ctl["observed"], {"status": "mismatch", "error_categories": [], "device_class": [],
                                           "category_counts": {"device.class": 1}})

    def test_threshold_control_compares_against_the_reference_cells_cdl(self):
        klt = ThresholdKlt()
        self.assertEqual(self.go(klt)[0], 0)
        ctl = self.row("D_LVT")[1]["ctl-vt"]
        self.assertEqual((ctl["result"], ctl["reference_cell"]), ("CAUGHT", "D"))
        self.assertEqual(ctl["observed"]["device_class"], [{"layout": "$1", "reference": "MM0",
                                                            "layout_class": "nmos_lvt", "reference_class": "nmos_rvt"}])
        request = json.loads((rr.HERE / "records/r1/controls/ctl-vt/lvs.request.json").read_text())
        self.assertEqual(request["layout"], {"file": "layout/D_LVT.gds", "deck": "asap7", "top": "D_LVT"})
        self.assertEqual(request["reference"], {"netlist": "design/D.cdl", "top": "D"})

    def test_threshold_control_needs_a_reference_cell_with_a_cdl(self):
        cfg = copy.deepcopy(self.cfg)
        cfg["controls"][1]["reference_cell"] = "NOWHERE"
        self.assertEqual(self.go(ThresholdKlt(), cfg)[0], 1)
        ctl = self.row("D_LVT")[1]["ctl-vt"]
        self.assertEqual(ctl["result"], "ERROR")
        self.assertIn("is not a cell of cells.json", ctl["error"])

    def test_threshold_row_is_recorded_with_its_markers_and_a_failing_row_fails_the_run(self):
        klt = ThresholdKlt()
        self.assertEqual(self.go(klt)[0], 0)
        row = self.row("D_LVT")[2]["threshold_rows"]
        self.assertEqual([r["id"] for r in row], ["mixed", "lvt-only"])  # in cells.json order
        mixed = row[0]
        self.assertEqual((mixed["result"], mixed["cells"]), ("PASS", ["D", "D_LVT", "D_LVT"]))
        self.assertEqual(mixed["observed"]["markers"], {"markers": {}, "overlaps": []})
        placed = next(p for p in klt.placed if p[2] == "mixed.gds")
        self.assertEqual(placed[1], [[("D", "R0"), ("D_LVT", "R0"), ("D_LVT", "R0")]])
        self.assertEqual(set(placed[0]), {"D", "D_LVT"})
        self.assertIn("## Mixed-threshold rows", (rr.HERE / "records/r1/summary.md").read_text())

        self.assertEqual(self.go(ThresholdKlt(bad_case="mixed.gds"), record_id="r2")[0], 1)
        row = self.row("D_LVT", "r2")[2]["threshold_rows"]
        self.assertEqual([r["result"] for r in row], ["FAIL", "PASS"])

    def test_row_cut_control_places_one_cut_copy_at_its_position(self):
        klt = ThresholdKlt()
        self.assertEqual(self.go(klt)[0], 0)
        ctl = self.row("D_LVT")[1]["ctl-row"]
        self.assertEqual((ctl["result"], ctl["row"], ctl["fires_on_clean_cell"]), ("CAUGHT", "mixed", False))
        placed = next(p for p in klt.placed if p[2] == "D_LVT.ctl-row.placed.gds")
        self.assertEqual(placed[1], [[("D", "R0"), ("D_LVT", "R0"), ("D_LVT_CUT", "R0")]])
        self.assertEqual(placed[0]["D_LVT_CUT"], rr.HERE / ".work" / "D_LVT.ctl-row.gds")
        self.assertEqual(placed[0]["D_LVT"], rr.REPO / "layout/D_LVT.gds")
        self.assertIn({"layer": [98, 0], "cut_box": [1, 1, 2, 2], "as": "D_LVT_CUT"}, klt.injects)
        request = json.loads((rr.HERE / "records/r1/controls/ctl-row/drc.request.json").read_text())
        self.assertEqual(request["file"], "verification/.work/D_LVT.ctl-row.placed.gds")

    def test_invalid_row_cut_positions_are_setup_errors_in_run_and_replay(self):
        for i, position in enumerate((0, 3, -1, "2", True, None)):
            with self.subTest(position=position):
                cfg = copy.deepcopy(self.cfg)
                cfg["controls"][2]["position"] = position
                klt = ThresholdKlt()
                record = f"invalid{i}"
                self.assertEqual(self.go(klt, cfg, record)[0], 1)
                ctl = self.row("D_LVT", record)[1]["ctl-row"]
                self.assertEqual(ctl["result"], "ERROR")
                self.assertIn("position", ctl["error"])
                self.assertFalse(any(inject and inject.get("as") == "D_LVT_CUT" for inject in klt.injects))
                self.assertFalse(any(p[2] == "D_LVT.ctl-row.placed.gds" for p in klt.placed))
                paths = rr.pdk_paths(cfg, rr.HERE / ".pdk")
                with self.assertRaisesRegex(rr.SetupError, "control ctl-row:.*position"):
                    rr.derived_plan(klt, cfg, paths)

    def test_row_cut_control_is_missed_when_the_intact_row_already_fires_its_rule(self):
        """The same placement intact is the control's clean counterpart: a rule it already fires is no catch."""
        self.assertEqual(self.go(ThresholdKlt(bad_case="mixed.gds"))[0], 1)
        ctl = self.row("D_LVT")[1]["ctl-row"]
        self.assertEqual((ctl["result"], ctl["fires_on_clean_cell"]), ("MISSED", True))

    def test_row_cut_control_naming_an_unknown_row_is_an_error(self):
        cfg = copy.deepcopy(self.cfg)
        cfg["controls"][2]["row"] = "nowhere"
        self.assertEqual(self.go(ThresholdKlt(), cfg)[0], 1)
        ctl = self.row("D_LVT")[1]["ctl-row"]
        self.assertEqual(ctl["result"], "ERROR")
        self.assertIn("not a `threshold_rows` entry", ctl["error"])

    def test_control_naming_an_unknown_base_cell_is_an_error_not_a_crash(self):
        cfg = copy.deepcopy(self.cfg)
        cfg["controls"][0]["base_cell"] = "NOWHERE"
        self.assertEqual(self.go(ThresholdKlt(), cfg)[0], 1)
        controls = self.row("D_LVT")[1]
        self.assertEqual(controls["ctl-cut"]["result"], "ERROR")
        self.assertIn("base_cell 'NOWHERE' is not a cell of cells.json", controls["ctl-cut"]["error"])
        self.assertEqual(controls["ctl-row"]["result"], "CAUGHT")

    def test_only_runs_the_rows_a_selected_cell_is_in(self):
        """`--only D`: the row holding D runs, the row of variants alone is skipped, and so is every
        control, since each names the variant."""
        code, out = self.go(ThresholdKlt(), extra_only=["D"])
        self.assertEqual(code, 0)
        self.assertEqual([r["id"] for r in self.row("D")[2]["threshold_rows"]], ["mixed"])
        self.assertEqual([c["id"] for c in self.row("D")[1]], [])

    def test_row_cut_of_a_row_only_skipped_is_an_error_live_but_planned_by_replay(self):
        """A live run needs the clean row's result; a replay plans against the configured row."""
        cfg = copy.deepcopy(self.cfg)
        cfg["threshold_rows"].append({"id": "lvt", "row": [["D_LVT", "R0"]]})
        cfg["controls"][2].update(base_cell="D", row="lvt", position=0)
        self.assertEqual(self.go(ThresholdKlt(), cfg, extra_only=["D"])[0], 1)
        ctl = self.row("D")[1]["ctl-row"]
        self.assertEqual(ctl["result"], "ERROR")
        self.assertIn("or was not run", ctl["error"])
        paths = rr.pdk_paths(cfg, rr.HERE / ".pdk")
        with self.assertRaisesRegex(rr.SetupError, "position 0 of row 'lvt' names 'D_LVT'"):
            rr.derived_plan(ThresholdKlt(), cfg, paths)

    def go(self, klt, cfg=None, record_id="r1", extra_only=()):
        cells = self.tmp / "cells.json"
        cells.write_text(json.dumps(cfg or self.cfg))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = rr.main(["--cells", str(cells), "--record-id", record_id, "-j", "1",
                            *[a for cell in extra_only for a in ("--only", cell)]], klt=klt)
        return code, out.getvalue()

    def test_expansion_and_row_helpers(self):
        variant = dict(self.cfg["cells"][1])
        self.assertTrue(rc.is_variant(variant))
        self.assertFalse(rc.is_variant({**variant, "source": "shipped"}))
        self.assertFalse(rc.is_variant(self.cfg["cells"][0]))
        self.assertEqual(rc.cut_name("D_LVT"), "D_LVT_CUT")
        self.assertEqual(rc.VT_LAYERS, {"LVT": [98, 0], "SLVT": [97, 0]})
        cells = self.tmp / "cells.json"
        cells.write_text(json.dumps(self.cfg))
        cfg = rr.load_cells(cells)
        paths = rr.pdk_paths(cfg, rr.HERE / ".pdk")
        libs, entries = rc.threshold_row_libs(rr, cfg, paths, self.cfg["threshold_rows"][0])
        self.assertEqual(entries, [("D", "R0"), ("D_LVT", "R0"), ("D_LVT", "R0")])
        self.assertEqual(libs, {"D": rr.REPO / "layout/D.gds", "D_LVT": rr.REPO / "layout/D_LVT.gds"})
        with self.assertRaises(rr.SetupError):
            rc.threshold_row_libs(rr, cfg, paths, {"id": "x", "row": [["NOWHERE", "R0"]]})
        self.assertEqual(rr.classes_ok(["nmos_lvt", "pmos_lvt"], ["pmos_lvt", "nmos_lvt"]), True)
        self.assertEqual(rr.classes_ok(["nmos_rvt", "pmos_rvt"], ["pmos_lvt", "nmos_lvt"]), False)
        self.assertEqual(rr.classes_ok(["nmos_rvt"], None), True)


class ModuleBoundaryTest(unittest.TestCase):
    """Module boundary after the #285/#288/#298 split."""

    PURE_HELPERS = (
        "ORIENTS", "FLIPPED", "LIBRARY_TOP",
        "abutment_cases", "self_row", "pair_rows", "end_rows", "merged_rows",
        "violating_rows", "drc_observed", "family_coverage", "expand_controls",
        "env_input_paths", "is_derived_input", "version_tuple", "control_known_gap",
    )
    HOST_WRAPPERS = (
        "run_drc_case", "run_library_cases", "cell_files", "run_abutment_cases",
        "run_merged", "library_cdl", "write_library_streams", "run_library",
        "control_inputs", "derived_plan", "verify",
    )

    def test_pure_helpers_are_not_re_exported_on_run_regression(self):
        leaked = [name for name in self.PURE_HELPERS if hasattr(rr, name)]
        self.assertEqual(leaked, [])

    def test_host_wrappers_and_q_re_export_remain_on_run_regression(self):
        self.assertIs(rr.q, rs.q)
        for name in self.HOST_WRAPPERS:
            self.assertTrue(callable(getattr(rr, name, None)), name)


if __name__ == "__main__":
    unittest.main()
