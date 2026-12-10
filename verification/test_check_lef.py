"""Negative controls for check_lef.py: each assertion must reject a mutated LEF.

Reads the committed layout/ GDS and LEF, so it needs klt's interpreter:

    "$(head -1 "$(command -v klt)" | cut -c3-)" -I verification/test_check_lef.py

All self-tests at once: python3 verification/run_selftests.py
(pnpm run check:ci) -- it runs this suite under klt's interpreter and the
gate stays red if klt is absent; a suite that cannot run is not a pass.

A control that does not fail the check it targets fails this test.
"""
import copy
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_lef as cl  # noqa: E402

LAYOUT = cl.REPO / "layout"
LEF = (LAYOUT / "A7S_75t_R.lef").read_text()
CELL = "INVx1_A7S_75t_R"


def macro_text(cell):
    m = re.search(rf"^MACRO {cell}\n.*?^END {cell}\n", LEF, re.S | re.M)
    return m.group(0)


class Controls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gds = cl.read_gds(LAYOUT / f"{CELL}.gds")

    def fails(self, lef_macro_text, gds=None):
        mac = cl.parse_lef(lef_macro_text)[CELL]
        return set(cl.check_cell(CELL, mac, gds or self.gds))

    def test_clean_baseline(self):
        self.assertEqual(self.fails(macro_text(CELL)), set())

    def test_whole_library_passes(self):
        self.assertEqual(cl.check_library(LEF, LAYOUT)["result"], "PASS")

    def test_wrong_size_rejected(self):
        self.assertIn("size", self.fails(macro_text(CELL).replace("SIZE 0.162 BY", "SIZE 0.216 BY")))

    def test_width_not_site_multiple_rejected(self):
        gds = copy.deepcopy(self.gds)
        gds["size"] = (160, 270)  # keep SIZE == boundary so only the site check can fire
        self.assertIn("site_width", self.fails(macro_text(CELL).replace("SIZE 0.162 BY", "SIZE 0.160 BY"), gds))

    def test_wrong_height_rejected(self):
        gds = copy.deepcopy(self.gds)
        gds["size"] = (162, 324)
        self.assertIn("height", self.fails(macro_text(CELL).replace("BY 0.270", "BY 0.324"), gds))

    def test_pin_off_track_rejected(self):
        t = macro_text(CELL).replace("RECT 0.072 0.108 0.090 0.162", "RECT 0.077 0.108 0.095 0.162")
        self.assertIn("track_grid", self.fails(t))
        self.assertIn("pin_geometry", self.fails(t))  # and it is no longer the drawn M1

    def test_blocked_v1_crossing_rejected(self):
        # A: 0.072..0.090 x 0.108..0.162 has its V1 crossings at (81, 117) and
        # (81, 153); an M2 obstruction over both must fire access_point on A
        # (and only A -- Y's crossing column starts at x 108).
        t = macro_text(CELL).replace(
            f"END {CELL}",
            "  OBS\n      LAYER M2 ;\n        RECT 0.067 0.108 0.095 0.162 ;\n  END\n"
            f"END {CELL}")
        fails = self.fails(t)
        self.assertIn("access_point", fails)
        self.assertNotIn("track_grid", fails)
        self.assertNotIn("pin_geometry", fails)

    def test_cut_clearance_at_its_edge(self):
        # The cut at (81, 117) spans x=72..90, y=108..126.
        pin = [(72, 108, 90, 126)]
        for left in (89, 90):
            self.assertEqual(cl.via_crossings(pin, [(left, 121, 100, 130)]), [])
        self.assertEqual(cl.via_crossings(pin, [(91, 121, 100, 130)]), [(81, 117)])

    def test_only_interior_m2_row_tracks_are_candidates(self):
        self.assertEqual(cl.via_crossings([(72, 216, 90, 234)], []), [(81, 225)])
        # A stripe spanning the edge would fit a cut at 261 or 270 nm.
        self.assertEqual(cl.via_crossings([(72, 252, 90, 279)], []), [])

    def test_neighbour_port_m2_blocks_crossing(self):
        # The drawn M2 covers both of A's crossings. Only Y's port blocks A.
        rect = (67, 108, 95, 162)
        for owner, expected in (("Y", {"access_point"}), ("A", set())):
            with self.subTest(owner=owner):
                gds = copy.deepcopy(self.gds)
                gds["m2"].append(rect)
                net = gds["net_of_label"][owner]
                gds["m2_by_net"].setdefault(net, []).append(rect)
                mac = cl.parse_lef(macro_text(CELL))[CELL]
                mac["pins"][owner]["m2"].append(rect)
                self.assertEqual(set(cl.check_cell(CELL, mac, gds)), expected)

    def test_swapped_m2_ports_fire_port_net(self):
        # Swapping XNOR2x1's A/B M2 PORT rects is a LEF-declared short between two
        # signal nets. Every drawn-geometry check stays green; only the extracted
        # net identity (port_net) can see it.
        cell = "XNOR2x1_A7S_75t_R"
        mac = cl.parse_lef(macro_text(cell))[cell]
        gds = cl.read_gds(LAYOUT / f"{cell}.gds")
        self.assertEqual(cl.check_cell(cell, mac, gds), {})
        pa, pb = mac["pins"]["A"], mac["pins"]["B"]
        pa["m2"], pb["m2"] = pb["m2"], pa["m2"]
        fails = cl.check_cell(cell, mac, gds)
        self.assertEqual(set(fails), {"port_net"})
        self.assertEqual(len(fails["port_net"]), len(pa["m2"]) + len(pb["m2"]))
        self.assertTrue(any(w.startswith("A:") for w in fails["port_net"]))
        self.assertTrue(any(w.startswith("B:") for w in fails["port_net"]))

    def test_port_net_unresolved_label_fails_not_raises(self):
        cell = "NAND2x1_A7S_75t_R"  # only one pin has M2: still checked
        mac = cl.parse_lef(macro_text(cell))[cell]
        gds = copy.deepcopy(cl.read_gds(LAYOUT / f"{cell}.gds"))
        pn = next(n for n, p in mac["pins"].items() if p["m2"])
        gds["net_of_label"][pn] = None
        self.assertIn("port_net", cl.check_cell(cell, mac, gds))

    def test_port_net_needs_no_extraction_data(self):
        # check_cell stays callable on a plain dict without the extraction keys.
        gds = {k: v for k, v in self.gds.items() if k not in ("net_of_label", "m2_by_net")}
        self.assertEqual(self.fails(macro_text(CELL), gds), set())

    def test_missing_rail_rejected(self):
        t = re.sub(r"  PIN VDD\n.*?  END VDD\n", "", macro_text(CELL), flags=re.S)
        self.assertIn("rails", self.fails(t))
        self.assertIn("pin_set", self.fails(t))

    def test_rail_use_rejected(self):
        self.assertIn("rails", self.fails(macro_text(CELL).replace("USE GROUND", "USE SIGNAL")))

    def test_narrow_rail_rejected(self):
        t = macro_text(CELL).replace("RECT 0.000 0.261 0.162 0.279", "RECT 0.000 0.261 0.100 0.279")
        self.assertIn("rails", self.fails(t))

    def test_missing_signal_pin_rejected(self):
        t = re.sub(r"  PIN A\n.*?  END A\n", "", macro_text(CELL), flags=re.S)
        self.assertIn("pin_set", self.fails(t))

    def test_boundary_change_without_regenerating_rejected(self):
        gds = copy.deepcopy(self.gds)
        gds["size"] = (216, 270)  # a redraw widened the boundary; the LEF is stale
        self.assertIn("size", self.fails(macro_text(CELL), gds))

    def test_macro_set_mismatch_rejected(self):
        res = cl.check_library(LEF.replace(f"MACRO {CELL}", "MACRO RENAMED", 1).replace(f"END {CELL}", "END RENAMED", 1), LAYOUT)
        self.assertEqual(res["result"], "FAIL")
        self.assertIn("macro_set", res["cells"]["_library"]["failed"])

    def test_every_check_has_a_control(self):
        src = Path(__file__).read_text()
        for cid in cl.CHECKS:
            self.assertIn(f'"{cid}"', src, f"no negative control for check {cid}")


if __name__ == "__main__":
    unittest.main()
