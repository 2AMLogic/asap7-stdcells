#!/usr/bin/env python3
"""Tests for check_family_gate_negctl.py: the reduced config and the verdict's clean-pass condition."""
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_family_gate_negctl as negctl  # noqa: E402
import regression_cases as rc  # noqa: E402


class BrokenConfigTest(unittest.TestCase):
    def test_committed_config_reduces_to_a_self_consistent_one(self):
        """Every cell a kept control or threshold row names is a kept cell, and every kept row control has its row."""
        cfg = negctl.broken_config(json.loads((HERE / "cells.json").read_text()))
        cells = {c["name"] for c in cfg["cells"]}
        rows = {r["id"] for r in cfg["threshold_rows"]}
        for row in cfg["threshold_rows"]:
            self.assertLessEqual({name for name, _ in row["row"]}, cells, row["id"])
        for ctl in rc.expand_controls(cfg):
            self.assertIn(ctl["base_cell"], cells, ctl["id"])
            self.assertIn(ctl.get("reference_cell", ctl["base_cell"]), cells, ctl["id"])
            if "row" in ctl:
                self.assertIn(ctl["row"], rows, ctl["id"])
            self.assertFalse((ctl.get("expect_rule") or "").startswith("V3."), ctl["id"])

    def test_dependents_of_a_dropped_cell_are_dropped_and_the_rest_kept(self):
        kept = "INVx1_A7S_75t_R"
        cfg = {"cells": [{"name": kept, "source": "drawn"}, {"name": "X", "source": "drawn"}],
               "threshold_rows": [{"id": "ok", "row": [[kept, "R0"]]}, {"id": "gone", "row": [[kept, "R0"], ["X", "R0"]]}],
               "controls": [{"id": "each", "kind": "lvs_each_drawn"},
                            {"id": "keep", "base_cell": kept, "row": "ok"},
                            {"id": "base", "base_cell": "X"},
                            {"id": "ref", "base_cell": kept, "reference_cell": "X"},
                            {"id": "row", "base_cell": kept, "row": "gone"},
                            {"id": "v3", "base_cell": kept, "expect_rule": "V3.W.1"}]}
        out = negctl.broken_config(cfg)
        self.assertEqual([r["id"] for r in out["threshold_rows"]], ["ok"])
        self.assertEqual([c["id"] for c in out["controls"]], ["each", "keep"])


class UnrelatedFailuresTest(unittest.TestCase):
    def test_a_pass_failing_only_on_the_family_gate_has_none(self):
        manifest = {"overall": "FAIL", "controls": [{"id": "a", "result": "CAUGHT"}, {"id": "b", "result": "KNOWN-GAP"}],
                    "threshold_rows": [], "library": {"id": "library-lvs", "result": "PASS"},
                    "family_coverage": {"families_without_control": ["V3"]}}
        self.assertEqual(negctl.unrelated_failures(manifest), [])

    def test_errors_misses_and_failing_streams_are_named(self):
        manifest = {"cells": [{"cell": "D", "source": "drawn", "drc": "PASS", "lvs": "PASS", "reproducible": "PASS",
                               "cases": [{"id": "case1", "result": "ERROR"}]}],
                    "controls": [{"id": "a", "result": "MISSED"}],
                    "threshold_rows": [{"id": "mixed", "result": "FAIL"}],
                    "lef": {"lef": "x.lef", "result": "FAIL"}}
        self.assertEqual(negctl.unrelated_failures(manifest),
                         ["D/case1: ERROR", "control a: MISSED", "mixed: FAIL", "x.lef: FAIL"])


if __name__ == "__main__":
    unittest.main()
