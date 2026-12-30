"""Offline checks of the 12-cell TT probe and its pointwise comparison.

    python3 -I verification/test_characterize_cells.py
"""
import csv
import io
import json
import math
import re
import sys
import unittest
from itertools import product
from pathlib import Path

PROBE = Path(__file__).resolve().parent / "probes/characterize-tt"
sys.path.insert(0, str(PROBE))
import compare_cells as compare

RECORD = PROBE / "records/2026-12-29"


class Comparison(unittest.TestCase):
    def test_condition_and_measured_sense_choose_the_group(self):
        base = 'related_pin : "A1"; timing_type : combinational; timing_sense : negative_unate;'
        missed = base + ' when : "(A2 * B1)";'
        matched = base + ' when : "(A2 * !B1)";'
        wrong_sense = matched.replace("negative_unate", "positive_unate")
        arc = {"related_pin": "A1", "measured_sense": "negative_unate",
               "side_inputs": {"A2": True, "B1": False}}
        self.assertEqual(compare.select_group([base, missed, wrong_sense, matched], arc), matched)
        self.assertEqual(compare.select_group([missed, base], arc), base)
        self.assertFalse(compare.select_group([missed, wrong_sense], arc))

    def test_missing_or_nonfinite_probe_points_are_identified_by_coordinate(self):
        arc = {"cell_rise": {"index_1": [0.005], "index_2": [0.00072, 0.00144],
                             "values": [[float("nan"), 0.012]]}}
        out = io.StringIO()
        self.assertEqual(compare.compare_pair(csv.writer(out), "X", "A", "Y", arc, "", ""),
                         (1, 0))
        rows = list(csv.reader(io.StringIO(out.getvalue())))
        self.assertEqual(len(rows), 64)
        self.assertEqual(rows[0][4:7], ["5", "0.72", ""])
        self.assertEqual(rows[0][-1], "missing/nonfinite probe measurement")
        self.assertEqual(rows[1][4:7], ["5", "1.44", "12"])
        self.assertEqual(rows[1][-1], "no compatible reference group")


class ProbeRecord(unittest.TestCase):
    def test_points_agree_with_emitted_liberty_and_the_reports_measured_state(self):
        with (RECORD / "points.csv").open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        by_key = {(r["cell"], r["related_pin"], r["output_pin"], r["table"],
                   float(r["slew_ps"]), float(r["load_fF"])): r for r in rows}
        self.assertEqual(len(rows), 31 * 4 * 16)
        self.assertEqual(len(by_key), len(rows))
        # First cell_rise entry in the pinned SIMPLE timing groups for !B / !A.
        # The other XOR/XNOR polarity has a finite, different value here.
        for cell, a_value, b_value in (("XOR2x1", 17.1895, 18.1094),
                                       ("XNOR2x1", 10.0009, 10.1242)):
            for pin, expected in (("A", a_value), ("B", b_value)):
                row = by_key[cell, pin, "Y", "cell_rise", 5, 0.72]
                self.assertEqual(float(row["shipped_ps"]), expected)
        for cell, (_, shipped_cell) in compare.REFERENCES.items():
            inputs, output, truth = compare.CELLS[cell]
            report = json.loads((RECORD / f"{cell}.report.json").read_text())
            self.assertEqual(report["simulation"]["status"], "pass")
            self.assertCountEqual([a["related_pin"] for a in report["arcs"]], inputs)
            lib = (RECORD / f"{cell}.lib").read_text()
            groups = [compare.block(lib, m.start()) for m in re.finditer(r"\btiming \(\)", lib)]
            self.assertCountEqual([compare.attribute(g, "related_pin") for g in groups], inputs)
            for arc in report["arcs"]:
                pin, side = arc["related_pin"], arc["side_inputs"]
                self.assertEqual(arc["output_pin"], output)
                self.assertEqual(set(side), set(inputs) - {pin})
                edge = truth({**side, pin: 1}) - truth({**side, pin: 0})
                self.assertEqual(edge, {"positive_unate": 1, "negative_unate": -1}[arc["measured_sense"]])
                group = next(g for g in groups if compare.attribute(g, "related_pin") == pin)
                self.assertEqual(compare.attribute(group, "timing_sense"), arc["timing_sense"])
                for table in compare.TABLES:
                    slews, loads, values = compare.decode_table(group, table)
                    self.assertEqual(slews, [0.005, 0.01, 0.02, 0.04])
                    self.assertEqual(loads, [0.00072, 0.00144, 0.00288, 0.00576])
                    for i, j in product(range(4), repeat=2):
                        slew, load = round(slews[i] * 1000, 6), round(loads[j] * 1000, 6)
                        row = by_key[cell, pin, output, table, slew, load]
                        value = float(row["probe_ps"])
                        self.assertTrue(math.isfinite(value))
                        # The .lib writer rounds values to six significant digits.
                        self.assertTrue(math.isclose(values[i][j] * 1000, value, rel_tol=5e-6))
                        self.assertAlmostEqual(arc[table]["values"][i][j] * 1000, value)
                        if shipped_cell != cell and load == 0.72:
                            self.assertEqual(row["status"], "unavailable reference point")
                            self.assertEqual(row["shipped_ps"], "")
                        else:
                            self.assertEqual(row["status"], "compared")
                            ref = float(row["shipped_ps"])
                            self.assertAlmostEqual(value / ref, float(row["probe_over_shipped"]), places=6)


if __name__ == "__main__":
    unittest.main()
