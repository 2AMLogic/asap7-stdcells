"""Threshold variants (issue #410): every LVT/SLVT GDS is its RVT twin plus one marker.

Reads the committed layout/ GDS and verification/cells.json, so it needs klt's
interpreter (the only place klayout.db is importable):

    "$(head -1 "$(command -v klt)" | cut -c3-)" -I verification/test_threshold_variants.py

All self-tests at once: python3 verification/run_selftests.py
(pnpm run check:ci) -- it runs this suite under klt's interpreter and the
gate stays red if klt is absent; a suite that cannot run is not a pass.

`twin_differences` is the check: a variant stream must be its RVT twin's
stream on every layer and label, plus exactly one marker box on the VT layer
its `threshold` names, coincident with the boundary rectangle, under its own
cell name. `RowMarkers` runs `klt_helper.py vt` on the mixed-threshold row of
cells.json: the markers merge per threshold, meet the deck's enclosure rules by
its own metric and share no area. A control that does not trip the check it
targets fails this test.
"""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

import klayout.db as db

sys.path.insert(0, str(Path(__file__).resolve().parent))
import klt_helper  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
CELLS = json.loads((REPO / "verification" / "cells.json").read_text())
VT_LAYER = {"LVT": (98, 0), "SLVT": (97, 0)}
BOUNDARY, LABELS = (100, 0), (19, 251)
NM = 4


def load(path):
    lay = db.Layout()
    lay.read(str(path))
    return lay


def layer_set(lay):
    """The (layer, datatype) pairs the top cell has shapes on."""
    cell = lay.top_cell()
    return {(lay.get_info(i).layer, lay.get_info(i).datatype) for i in lay.layer_indexes()
            if not cell.begin_shapes_rec(i).at_end()}


def texts(lay, cell, li):
    """[(string, x, y), ...] in nm of the cell's texts on layer index `li`, sorted."""
    out = []
    if li is not None:
        for s in cell.shapes(li).each():
            if s.is_text():
                out.append((s.text.string, s.text.x // NM, s.text.y // NM))
    return sorted(out)


def twin_differences(rvt, var, vt, name):
    """What keeps the `var` stream from being the `rvt` stream under threshold `vt`,
    named `name`: [] when nothing does. Both are single-top-cell streams."""
    out = []
    marker = VT_LAYER[vt]
    if var.dbu != rvt.dbu:
        out.append(f"dbu {var.dbu} != {rvt.dbu}")
    rc, vc = rvt.top_cell(), var.top_cell()
    if vc.name != name:
        out.append(f"top cell {vc.name!r}, expected {name!r}")
    if vc.name == rc.name:
        out.append(f"top cell is still the RVT cell's name {rc.name!r}")
    rl, vl = layer_set(rvt), layer_set(var)
    if rl & set(VT_LAYER.values()):
        out.append(f"RVT twin carries a threshold layer {sorted(rl & set(VT_LAYER.values()))}")
    if rl | {marker} != vl:
        out.append(f"layer set differs from the RVT's plus {marker}: only variant {sorted(vl - rl)}, "
                   f"only RVT {sorted(rl - vl)}")
    for key in sorted(rl | vl):
        ri, vi = rvt.find_layer(*key), var.find_layer(*key)
        if key == marker:
            continue
        if ri is None or vi is None:
            continue
        rs = db.Region(rc.begin_shapes_rec(ri)).merged()
        vs = db.Region(vc.begin_shapes_rec(vi)).merged()
        if not (rs ^ vs).is_empty():
            out.append(f"layer {key[0]}/{key[1]}: geometry differs ({(rs ^ vs).count()} polygon(s))")
        if texts(rvt, rc, ri) != texts(var, vc, vi):
            out.append(f"layer {key[0]}/{key[1]}: labels differ")
    bi = var.find_layer(*BOUNDARY)
    boundary = db.Region(vc.begin_shapes_rec(bi)).merged() if bi is not None else db.Region()
    mi = var.find_layer(*marker)
    shapes = list(vc.shapes(mi).each()) if mi is not None else []
    if len(shapes) != 1 or not shapes[0].is_box():
        out.append(f"marker {marker[0]}/{marker[1]}: {len(shapes)} shape(s), expected one box")
    elif not boundary.is_box() or shapes[0].box != boundary.bbox():
        out.append(f"marker {marker[0]}/{marker[1]}: {shapes[0].box}, expected the boundary {boundary.bbox()}")
    return out


def variants():
    """The `threshold` cells of cells.json with their RVT twins, [(variant entry, rvt entry), ...]."""
    by_name = {c["name"]: c for c in CELLS["cells"]}
    return [(c, by_name[c["variant_of"]]) for c in CELLS["cells"] if c.get("threshold")]


class Twins(unittest.TestCase):
    """The committed variant GDS files against their RVT twins."""

    def test_every_variant_is_its_rvt_twin_plus_its_marker(self):
        pairs = variants()
        self.assertEqual(len(pairs), 10, "five cells as LVT and as SLVT")
        self.assertEqual(sorted(c["threshold"] for c, _ in pairs), ["LVT"] * 5 + ["SLVT"] * 5)
        for var, rvt in pairs:
            with self.subTest(cell=var["name"]):
                self.assertEqual(rvt["source"], "drawn")
                self.assertNotIn("threshold", rvt)
                self.assertTrue(var["name"].endswith("_" + var["threshold"]), var["name"])
                diffs = twin_differences(load(REPO / rvt["gds"]), load(REPO / var["gds"]), var["threshold"], var["name"])
                self.assertEqual(diffs, [])

    def test_every_rvt_drawn_cell_is_marker_free(self):
        for c in CELLS["cells"]:
            if c["source"] == "drawn" and not c.get("threshold"):
                with self.subTest(cell=c["name"]):
                    self.assertEqual(layer_set(load(REPO / c["gds"])) & set(VT_LAYER.values()), set())


class Controls(unittest.TestCase):
    """Each mutation of a committed variant must be reported by `twin_differences`."""

    def setUp(self):
        var, rvt = next(p for p in variants() if p[0]["name"] == "INVx1_A7S_75t_LVT")
        self.vt, self.name = var["threshold"], var["name"]
        self.rvt = load(REPO / rvt["gds"])
        self.clean = load(REPO / var["gds"])
        self.assertEqual(twin_differences(self.rvt, self.clean, self.vt, self.name), [])

    def mutated(self, edit):
        lay = load(REPO / f"layout/{self.name}.gds")
        edit(lay, lay.top_cell())
        return lay

    def marker(self, lay, cell, key=None):
        return cell.shapes(lay.find_layer(*(key or VT_LAYER[self.vt])))

    def assertReports(self, lay, *fragments):
        diffs = twin_differences(self.rvt, lay, self.vt, self.name)
        for f in fragments:
            self.assertTrue(any(f in d for d in diffs), f"{f!r} not in {diffs}")
        return diffs

    def test_no_marker(self):
        def edit(lay, cell):
            self.marker(lay, cell).clear()
        self.assertReports(self.mutated(edit), "layer set differs", "marker 98/0: 0 shape(s)")

    def test_marker_trimmed(self):
        def edit(lay, cell):
            sh = self.marker(lay, cell)
            b = next(sh.each()).box
            sh.clear()
            sh.insert(db.Box(b.left, b.bottom, b.right - 32, b.top))
        self.assertReports(self.mutated(edit), "expected the boundary")

    def test_marker_on_the_other_threshold_layer(self):
        def edit(lay, cell):
            sh = self.marker(lay, cell)
            b = next(sh.each()).box
            sh.clear()
            cell.shapes(lay.layer(97, 0)).insert(b)
        self.assertReports(self.mutated(edit), "layer set differs", "marker 98/0: 0 shape(s)")

    def test_extra_marker_shape(self):
        def edit(lay, cell):
            self.marker(lay, cell).insert(db.Box(800, 0, 1280, 160))
        self.assertReports(self.mutated(edit), "2 shape(s), expected one box")

    def test_extra_fin(self):
        def edit(lay, cell):
            cell.shapes(lay.find_layer(2, 0)).insert(db.Box(0, 0, 648, 28))
        self.assertReports(self.mutated(edit), "layer 2/0: geometry differs")

    def test_moved_label(self):
        def edit(lay, cell):
            sh = cell.shapes(lay.find_layer(*LABELS))
            t = next(sh.each()).text
            sh.clear()
            cell.shapes(lay.find_layer(*LABELS)).insert(db.Text(t.string, t.x + NM, t.y))
        self.assertReports(self.mutated(edit), "layer 19/251: labels differ")

    def test_rvt_twin_with_a_marker_is_not_an_rvt_twin(self):
        rvt = load(REPO / "layout/INVx1_A7S_75t_R.gds")
        rvt.top_cell().shapes(rvt.layer(97, 0)).insert(db.Box(0, 0, 648, 1080))
        diffs = twin_differences(rvt, self.clean, self.vt, self.name)
        self.assertTrue(any("RVT twin carries a threshold layer" in d for d in diffs), diffs)

    def test_wrong_name(self):
        lay = load(REPO / f"layout/{self.name}.gds")
        lay.top_cell().name = "INVx1_A7S_75t_SLVT"
        self.assertReports(lay, "top cell 'INVx1_A7S_75t_SLVT', expected 'INVx1_A7S_75t_LVT'")

    def test_rvt_name_kept(self):
        lay = load(REPO / f"layout/{self.name}.gds")
        lay.top_cell().name = "INVx1_A7S_75t_R"
        diffs = self.assertReports(lay, "top cell is still the RVT cell's name")
        self.assertTrue(any("expected 'INVx1_A7S_75t_LVT'" in d for d in diffs), diffs)


def vt_summary(path):
    """`klt_helper.py vt` of a placed stream, as the record's `observed` carries it."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        klt_helper.main(["vt", str(path)])
    return json.loads(out.getvalue())


class RowMarkers(unittest.TestCase):
    """`klt_helper.py vt` on the `threshold_rows` of cells.json, from the committed GDS."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.row = CELLS["threshold_rows"][0]
        self.cells = [name for name, _orient in self.row["row"]]
        by_name = {c["name"]: c for c in CELLS["cells"]}
        self.libs = {name: str(REPO / by_name[name]["gds"]) for name in self.cells}
        self.assertEqual({by_name[n].get("threshold") for n in self.cells}, {None, "LVT", "SLVT"})

    def place(self, libs, entries):
        out = Path(self.tmp.name) / "row.gds"
        spec = {"top": "ROW", "libs": libs, "rows": [[list(e) for e in entries]]}
        klt_helper.main(["place", json.dumps(spec), str(out)])
        return out

    def test_clean_row_markers_merge_meet_the_enclosure_rules_and_do_not_overlap(self):
        s = vt_summary(self.place(self.libs, self.row["row"]))
        self.assertEqual(s["markers"], {
            "97/0": [{"bbox_nm": [594, 0, 864, 270], "area_nm2": 270 * 270, "is_box": True}],
            "98/0": [{"bbox_nm": [162, 0, 594, 270], "area_nm2": 432 * 270, "is_box": True}]})
        self.assertEqual(s["least_enclosure"], {
            "97/0": {"active_covered": 4, "gate_passed": 9, "active_side_nm": 46, "active_end_nm": 27, "gate_side_nm": 17, "gate_end_nm": 18},
            "98/0": {"active_covered": 6, "gate_passed": 14, "active_side_nm": 46, "active_end_nm": 27, "gate_side_nm": 17, "gate_end_nm": 18}})
        self.assertEqual(s["overlaps"], [{"layers": ["97/0", "98/0"], "area_nm2": 0}])

    def test_a_cut_marker_shows_as_a_short_active_enclosure_and_nothing_else(self):
        ctl = next(c for c in CELLS["controls"] if c["id"] == "mixed-row-cut-lvt-marker")
        self.assertEqual((ctl["kind"], ctl["row"]), ("drc_row_cut_box", self.row["id"]))
        cut = ctl["base_cell"] + "_CUT"
        cut_gds = Path(self.tmp.name) / "cut.gds"
        inject = {"layer": ctl["layer"], "cut_box": ctl["cut_box_dbu"], "as": cut}
        klt_helper.main(["extract", self.libs[ctl["base_cell"]], ctl["base_cell"], str(cut_gds), json.dumps(inject)])
        entries = [list(e) for e in self.row["row"]]
        self.assertEqual(entries[ctl["position"]][0], ctl["base_cell"])
        entries[ctl["position"]][0] = cut
        s = vt_summary(self.place({**self.libs, cut: str(cut_gds)}, entries))
        lvt = s["least_enclosure"]["98/0"]
        self.assertEqual((lvt["active_side_nm"], lvt["active_end_nm"], lvt["gate_side_nm"], lvt["gate_end_nm"]), (38, 27, 9, 18))
        self.assertEqual((lvt["active_covered"], lvt["gate_passed"]), (6, 14))
        self.assertEqual(s["least_enclosure"]["97/0"]["active_side_nm"], 46)
        self.assertEqual(s["markers"]["98/0"][0]["bbox_nm"], [162, 0, 594 - 8, 270])

    def test_a_stream_without_markers_reports_nothing(self):
        s = vt_summary(self.place({"INVx1_A7S_75t_R": self.libs["INVx1_A7S_75t_R"]}, [["INVx1_A7S_75t_R", "R0"]]))
        self.assertEqual(s, {"markers": {}, "least_enclosure": {}, "overlaps": []})


if __name__ == "__main__":
    unittest.main()
