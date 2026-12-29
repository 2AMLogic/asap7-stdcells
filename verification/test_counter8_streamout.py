#!/usr/bin/env python3
"""Unit tests for the integration/ DEF stream-out engine, its driver helpers and its negative controls.

python3 -I verification/test_counter8_streamout.py

The suite lives under verification/ because that is where verification/run_selftests.py
discovers suites; the code under test is integration/streamout.py,
integration/run_drc_lvs.py and integration/negctl_drc_lvs.py, imported by path.

The committed integration/counter8_routed.def is read with an inline tech LEF and
layer map carrying the pinned archive's values for the layers and vias that DEF uses,
so nothing here needs the PDK archive. The last class builds the real stream under
klt's interpreter and is skipped when klt is not installed; every other check is plain
Python. No rule, deck or timing figure is asserted, only what the DEF says and what the
engine draws from it.
"""

import collections
import hashlib
import importlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import venv
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "integration"))
sys.path.insert(0, str(REPO / "verification"))
import streamout  # noqa: E402
from klt_interp import klt_python  # noqa: E402

run_drc_lvs = importlib.import_module("run_drc_lvs")
negctl = importlib.import_module("negctl_drc_lvs")

DEF = (REPO / "integration" / "counter8_routed.def").read_text(encoding="utf-8")
CDL = (REPO / "verification" / "library" / "A7S_75t_R_LIBRARY.cdl").read_text(encoding="utf-8")
KLT_PY = klt_python()

TECH_LEF = """
VERSION 5.8 ;
BUSBITCHARS "[]" ;
DIVIDERCHAR "/" ;
UNITS
  DATABASE MICRONS 1000 ;
END UNITS
MANUFACTURINGGRID 0.001 ;
CLEARANCEMEASURE EUCLIDEAN ;
LAYER M1
  TYPE ROUTING ;
  DIRECTION VERTICAL ;
 PITCH 0.036 ;
 WIDTH 0.018 ;
  PROPERTY LEF58_CORNERSPACING "CORNERSPACING CONVEXCORNER CORNERONLY 0.01 WIDTH 0.018
   SPACING 0.018 ; " ;
END M1
LAYER V1
  TYPE CUT ;
END V1
LAYER M2
  TYPE ROUTING ;
  DIRECTION HORIZONTAL ;
 WIDTH 0.018 ; # Min Width
 PITCH 0.045 0.036 ;
END M2
LAYER V2
  TYPE CUT ;
END V2
LAYER M3
  TYPE ROUTING ;
  DIRECTION VERTICAL ;
 WIDTH 0.018 ;
END M3
LAYER V3
  TYPE CUT ;
END V3
LAYER M4
  TYPE ROUTING ;
  DIRECTION HORIZONTAL ;
 WIDTH 0.024 ;
END M4
LAYER M5
  TYPE ROUTING ;
  DIRECTION VERTICAL ;
 WIDTH 0.024 ;
END M5
LAYER Pad
  TYPE ROUTING ;
  DIRECTION HORIZONTAL ;
 WIDTH 0.9 ;
END Pad
VIA VIA9Pad Default
  LAYER Pad ;
   RECT -0.200 -0.200 0.200 0.200 ;
  LAYER V9 ;
   RECT -0.080 -0.080 0.080 0.080 ;
  LAYER M9 ;
   RECT -0.100 -0.100 0.100 0.100 ;
END VIA9Pad
VIA VIA34 Default
  LAYER M3 ;
 RECT -0.009 -0.017 0.009 0.017 ;
  LAYER M4 ;
 RECT -0.02 -0.012 0.02 0.012 ;
  LAYER V3 ;
 RECT -0.009 -0.012 0.009 0.012 ;
END VIA34

VIA VIA23 Default
  LAYER M2 ;
 RECT -0.014 -0.009 0.014 0.009 ;
  LAYER M3 ;
 RECT -0.009 -0.014 0.009 0.014 ;
  LAYER V2 ;
 RECT -0.009 -0.009 0.009 0.009 ;
END VIA23

VIA VIA12 Default
  LAYER M1 ;
 RECT -0.009 -0.011 0.009 0.011 ;
  LAYER M2 ;
 RECT -0.014 -0.009 0.014 0.009 ;
  LAYER V1 ;
 RECT -0.009 -0.009 0.009 0.009 ;
END VIA12
VIARULE M2_M1 GENERATE DEFAULT
  LAYER M1 ;
    ENCLOSURE 0.005 0.005 ;
  LAYER M2 ;
    ENCLOSURE 0.005 0.005 ;
END M2_M1
SITE asap7sc7p5t
  SIZE 0.054 BY 0.270 ;
  CLASS CORE ;
  SYMMETRY Y ;
END asap7sc7p5t
END LIBRARY
"""

LAYERMAP = """
# a comment
V0		VIA		18		0
M1		NET		19		0
M1		SPNET		19		0
M1		PIN		19		251
V1		VIA		21		0
M2		NET		20		0
M2		SPNET		20		0
M2		PIN		20		251
#NAME		M2/NET		20		1
NAME		M2/SPNET	20		251
NAME		M2/PIN		20		251
V2		VIA		25		0
M3		NET		30		0
M3		SPNET		30		0
V3		VIA		35		0
M4		NET	        40		0
M5		NET		50		0
M5		SPNET		50		0
NAME		COMP		101		0
DIEAREA		ALL		235		5
"""

MINI_DEF = """
VERSION 5.8 ;
DESIGN mini ;
UNITS DISTANCE MICRONS 1000 ;
DIEAREA ( 0 0 ) ( 1000 1000 ) ;
ROW ROW_0 asap7sc7p5t 0 0 N DO 18 BY 1 STEP 54 0 ;
TRACKS X 9 DO 27 STEP 36 LAYER M3 ;
BLOCKAGES 1 ;
   - PLACERECT ( 100 100 ) ( 200 200 ) LAYER M3 ;
END BLOCKAGES
COMPONENTS 4 ;
   - u1 INV + SOURCE TIMING + WEIGHT 2 + PLACED ( 54 0 ) N ;
   - u2 INV + PLACED ( 108 270 ) FS ;
   - u3 TAP_A7S_75t_R + FIXED ( 216 0 ) FN ;
   - u4 TAP_A7S_75t_R + COVER ( 270 0 ) S ;
END COMPONENTS
PINS 1 ;
   - in + NET n1 + DIRECTION INPUT + USE SIGNAL
     + PORT
       + LAYER M2 ( -18 -9 ) ( 19 9 ) + PLACED ( 18 500 ) N ;
END PINS
VIAS 2 ;
   - myvia + RECT ( M1 -9 -9 9 9 ) + RECT ( V1 -9 -9 9 9 ) + RECT ( M2 -14 -9 14 9 ) ;
   - padvia + ROUTED M1 18 + RECT ( -9 -9 9 9 ) ;
END VIAS
SPECIALNETS 2 ;
   - VDD ( u1 VDD ) ( u2 VDD ) + USE POWER
     + ROUTED M1 18 + SHAPE FOLLOWPIN ( 0 270 ) ( 300 270 ) ;
   - VSS ( u1 VSS ) ( u2 VSS ) + USE GROUND
     + ROUTED M1 18 + SHAPE FOLLOWPIN ( 0 0 ) ( 300 0 ) ;
END SPECIALNETS
NETS 3 ;
   - n1 ( PIN in ) ( u1 A )
     + USE SIGNAL
     + ROUTED M2 ( 18 500 0 ) ( 72 * )
     NEW M1 ( 72 500 ) VIA myvia
     NEW M3 ( 72 500 ) ( * 270 ) ;
   - n3 ( u2 Y ) + USE SIGNAL ;
   - n2 ( u1 Y ) ( u2 A ) + USE SIGNAL + ROUTED M3 ( 72 270 ) ( * 100 ) VIA12
     NEW M2 ( 72 100 ) ( 200 * ) RECT ( -23 -9 0 9 ) ;
END NETS
END DESIGN
"""

MINI_CDL = """.SUBCKT INV A VDD VSS Y
MM0 Y A VSS VSS nmos_rvt w=81.0n l=20n nfin=3
MM1 Y A VDD VDD pmos_rvt w=81.0n l=20n nfin=3
.ENDS
* a comment line .SUBCKT not_a_subckt
.SUBCKT INVx2 A VDD VSS Y
MM0 Y A VSS VSS nmos_rvt w=162.0n l=20n nfin=6
.ENDS
"""


def mini_def(*replacements):
    text = MINI_DEF
    for old, new in replacements:
        assert old in text, old
        text = text.replace(old, new)
    return text


def mini_lef():
    return streamout.parse_tech_lef(TECH_LEF)


def mini_shapes(text=None):
    data = streamout.parse_def(text or MINI_DEF)
    return data, streamout.expected_shapes(data, mini_lef(), streamout.dbu_per_unit(data["units"]))[0]


def counts(shapes):
    out = collections.Counter()
    for tag, layer, *_ in shapes:
        out[(tag, layer)] += 1
    return out


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class Tokens(unittest.TestCase):
    def test_parens_and_semicolons_stand_alone_and_quotes_and_comments_drop(self):
        self.assertEqual(streamout.tokens('A ( -1 2 ) B; # gone\n  "two words" C#tail\n'),
                         ["A", "(", "-1", "2", ")", "B", ";", "two words", "C"])


class ParseDef(unittest.TestCase):
    def setUp(self):
        self.data = streamout.parse_def(MINI_DEF)

    def test_header(self):
        self.assertEqual((self.data["design"], self.data["units"], self.data["diearea"], self.data["rows"]),
                         ("mini", 1000, (0, 0, 1000, 1000), 1))
        self.assertEqual(self.data["header_statements"], {"VERSION": 1, "DESIGN": 1, "UNITS": 1, "DIEAREA": 1, "ROW": 1, "TRACKS": 1})
        self.assertEqual(self.data["ignored_sections"], {"BLOCKAGES": 1})

    def test_components_keep_placement_and_orientation_and_skip_other_options(self):
        comps = {c["name"]: c for c in self.data["components"]}
        self.assertEqual(comps["u1"], {"name": "u1", "master": "INV", "status": "PLACED", "x": 54, "y": 0, "orient": "N"})
        self.assertEqual([comps["u2"][k] for k in ("master", "x", "y", "orient")], ["INV", 108, 270, "FS"])
        self.assertEqual([comps["u3"][k] for k in ("status", "x", "y", "orient")], ["FIXED", 216, 0, "FN"])
        self.assertEqual(comps["u4"]["orient"], "S")

    def test_pins(self):
        pin = self.data["pins"][0]
        self.assertEqual((pin["name"], pin["net"]), ("in", "n1"))
        self.assertEqual(pin["ports"], [{"rects": [("M2", -18, -9, 19, 9)], "place": (18, 500, "N")}])

    def test_wires(self):
        nets = {n["name"]: n for n in self.data["nets"]}
        self.assertEqual(list(nets), ["VDD", "VSS", "n1", "n3", "n2"])
        vdd, vss, n1, n2 = nets["VDD"], nets["VSS"], nets["n1"], nets["n2"]
        self.assertEqual([n["special"] for n in (vdd, vss, n1, n2)], [True, True, False, False])
        self.assertEqual([n["use"] for n in (vdd, vss, n1)], ["POWER", "GROUND", "SIGNAL"])
        self.assertEqual((vdd["wires"][0]["width"], vdd["wires"][0]["shape"], vdd["wires"][0]["kind"]), (18, "FOLLOWPIN", "ROUTED"))
        self.assertEqual(vdd["connections"], [("u1", "VDD"), ("u2", "VDD")])
        self.assertEqual([w["kind"] for w in n1["wires"]], ["ROUTED", "NEW", "NEW"])
        self.assertEqual(n1["wires"][0]["items"], [("point", 18, 500, 0), ("point", 72, None, None)])
        self.assertEqual(n1["wires"][1]["items"], [("point", 72, 500, None), ("via", "myvia", None)])
        self.assertEqual(n1["wires"][2]["items"], [("point", 72, 500, None), ("point", None, 270, None)])
        self.assertEqual(n2["wires"][0]["items"], [("point", 72, 270, None), ("point", None, 100, None), ("via", "VIA12", None)])
        self.assertEqual(n2["wires"][1]["items"], [("point", 72, 100, None), ("point", 200, None, None), ("rect", -23, -9, 0, 9)])
        self.assertEqual(n1["connections"], [("PIN", "in"), ("u1", "A")])

    def test_def_vias(self):
        self.assertEqual(self.data["vias"]["myvia"], {"rects": [("M1", -9, -9, 9, 9), ("V1", -9, -9, 9, 9), ("M2", -14, -9, 14, 9)], "fixed": True})
        self.assertEqual(self.data["vias"]["padvia"], {"rects": [], "fixed": False})

    VIA_RULE = "   - myvia + VIARULE M2_M1 + CUTSIZE 18 18 + LAYERS M1 V1 M2 + CUTSPACING 18 18 + ENCLOSURE 0 0 2 0 ;"
    RECT_VIA = "   - myvia + RECT ( M1 -9 -9 9 9 ) + RECT ( V1 -9 -9 9 9 ) + RECT ( M2 -14 -9 14 9 ) ;"

    def test_a_via_laid_out_by_its_via_rule_parameters_is_fixed(self):
        text = mini_def((self.RECT_VIA, self.VIA_RULE))
        self.assertEqual(streamout.parse_def(text)["vias"]["myvia"], {
            "rects": [("M1", -9, -9, 9, 9), ("V1", -9, -9, 9, 9), ("M2", -11, -9, 11, 9)], "fixed": True})
        # One cut of CUTSIZE centred on the wire point, each metal enclosing it by its ENCLOSURE.
        self.assertEqual([s for s in mini_shapes(text)[1] if s[0] == "via" and s[4] <= 2000 <= s[6]],
                         [("via", "M1", "NET", 252, 1964, 324, 2036), ("via", "V1", "VIA", 252, 1964, 324, 2036),
                          ("via", "M2", "NET", 244, 1964, 332, 2036)])

    def test_via_rule_forms_that_do_not_fix_the_geometry_are_refused(self):
        for what, (old, new) in {
            "generated": ("+ VIARULE M2_M1 + CUTSIZE", "+ VIARULE M2_M1 GENERATE + CUTSIZE"),
            "cut array": ("+ CUTSPACING 18 18", "+ ROWCOL 2 2 + CUTSPACING 18 18"),
            "origin": ("+ CUTSIZE 18 18", "+ ORIGIN 9 0 + CUTSIZE 18 18"),
            "offset": ("+ ENCLOSURE 0 0 2 0", "+ OFFSET 0 0 0 2 + ENCLOSURE 0 0 2 0"),
            "pattern": ("+ CUTSPACING 18 18", "+ PATTERN stagger3 + CUTSPACING 18 18"),
            "no enclosure": ("+ CUTSPACING 18 18 + ENCLOSURE 0 0 2 0", "+ CUTSPACING 18 18"),
            "two layers": ("+ LAYERS M1 V1 M2", "+ LAYERS M1 M2"),
            "half-unit cut": ("+ CUTSIZE 18 18", "+ CUTSIZE 18 21"),
        }.items():
            with self.subTest(what=what), self.assertRaises(streamout.StreamoutError, msg=what):
                mini_shapes(mini_def((self.RECT_VIA, self.VIA_RULE.replace(old, new))))

    def test_unused_via_rule_array_leaves_all_drawn_shapes_unchanged(self):
        spare = self.VIA_RULE.replace("myvia", "spare").replace(" ;", " + ROWCOL 2 2 ;")
        text = mini_def(("VIAS 2 ;", "VIAS 3 ;"), ("END VIAS", spare + "\nEND VIAS"))
        self.assertEqual(mini_shapes(text)[1], mini_shapes()[1])
        with self.assertRaisesRegex(streamout.StreamoutError, "via spare"):
            mini_shapes(text.replace("VIA myvia", "VIA spare"))

    def test_spaced_via_and_orientation_are_read(self):
        wire = streamout.parse_def(mini_def(("VIA myvia", "VIA myvia N")))["nets"][2]["wires"][1]
        self.assertEqual(wire["items"], [("point", 72, 500, None), ("via", "myvia", "N")])

    def test_declared_via_names_in_bare_and_explicit_placements(self):
        expected = mini_shapes()[1]
        for prefix in ("", "VIA "):
            with self.subTest(prefix=prefix):
                text = mini_def(("VIA myvia", prefix + "myvia N"), ("VIA12", prefix + "pg_tech"))
                data = streamout.parse_def(text)
                self.assertEqual(data["nets"][2]["wires"][1]["items"][-1], ("via", "myvia", "N"))
                self.assertEqual(data["nets"][4]["wires"][0]["items"][-1], ("via", "pg_tech", None))
                lef = streamout.parse_tech_lef(TECH_LEF.replace("VIA12", "pg_tech"))
                self.assertEqual(streamout.expected_shapes(data, lef, 4)[0], expected)

    def test_undefined_via_names_are_not_aliases(self):
        for prefix in ("", "VIA "):
            for old, name in (("VIA myvia", "VIAmyvia"), ("VIA12", "VIAVIA12"), ("VIA12", "pg_missing")):
                with self.subTest(prefix=prefix, name=name):
                    text = mini_def((old, prefix + name))
                    with self.assertRaisesRegex(streamout.StreamoutError, "via %s is defined in neither" % name):
                        mini_shapes(text)

    def test_refused_forms(self):
        cases = [
            ("unplaced component", ("+ PLACED ( 108 270 ) FS", "+ SOURCE NETLIST")),
            ("'*' in a pin rectangle", ("( 19 9 )", "( * 9 )")),
            ("masked wire", ("VIA myvia", "MASK 1 VIA myvia")),
            ("tapered connection", ("( u1 A )", "( u1 TAPER A )")),
            ("taper rule", ("+ ROUTED M2 ( 18 500 0 )", "+ ROUTED TAPERRULE ndr M2 ( 18 500 0 )")),
            ("non-default rule", ("( u2 A ) + USE SIGNAL", "( u2 A ) + USE SIGNAL + NONDEFAULTRULE ndr")),
            ("shielded net", ("+ USE SIGNAL\n     + ROUTED M2", "+ USE SIGNAL + SHIELDNET gnd\n     + ROUTED M2")),
            ("special net rectangle", ("( 300 270 ) ;", "( 300 270 ) + RECT M5 ( 100 100 ) ( 400 200 ) ;")),
            ("special net polygon", ("( 300 270 ) ;", "( 300 270 ) + POLYGON M5 ( 100 100 ) ( 400 100 ) ( 400 200 ) ( 100 200 ) ;")),
            ("pin polygon", ("+ PLACED ( 18 500 ) N", "+ POLYGON M5 ( 100 100 ) ( 400 100 ) ( 400 200 ) ( 100 200 ) + PLACED ( 18 500 ) N")),
            ("pin via", ("+ PLACED ( 18 500 ) N", "+ VIA VIA12 ( 18 500 ) + PLACED ( 18 500 ) N")),
            ("fills", ("END BLOCKAGES", "END BLOCKAGES\nFILLS 1 ;\n- LAYER M5 RECT ( 100 100 ) ( 400 200 ) ;\nEND FILLS")),
            ("virtual point", ("( * 270 ) ;", "( * 270 ) VIRTUAL ( 0 0 ) ;")),
            ("polygon die", ("DIEAREA ( 0 0 ) ( 1000 1000 )", "DIEAREA ( 0 0 ) ( 1000 0 ) ( 1000 1000 ) ( 0 1000 )")),
            ("no units", ("UNITS DISTANCE MICRONS 1000 ;", "")),
            ("unknown via", ("VIA12", "VIA99")),
            ("via rotated", ("( * 100 ) VIA12", "( * 100 ) VIA12 S")),
            ("via defined with routed pads", ("VIA myvia", "VIA padvia")),
        ]
        for what, (old, new) in cases:
            with self.assertRaises(streamout.StreamoutError, msg=what):
                mini_shapes(mini_def((old, new)))


class ParseTechLef(unittest.TestCase):
    def setUp(self):
        self.lef = mini_lef()

    def test_units_and_layers(self):
        self.assertEqual(self.lef["units"], 1000)
        self.assertEqual(self.lef["layers"]["M1"], {"type": "ROUTING", "width": 72})
        self.assertEqual(self.lef["layers"]["M4"], {"type": "ROUTING", "width": 96})
        self.assertEqual(self.lef["layers"]["V1"], {"type": "CUT", "width": None})
        self.assertEqual(self.lef["layers"]["Pad"]["width"], 3600)

    def test_fixed_vias_and_skipped_blocks(self):
        self.assertEqual(self.lef["vias"]["VIA12"]["rects"], [("M1", -36, -44, 36, 44), ("M2", -56, -36, 56, 36), ("V1", -36, -36, 36, 36)])
        self.assertEqual(self.lef["vias"]["VIA34"]["rects"], [("M3", -36, -68, 36, 68), ("M4", -80, -48, 80, 48), ("V3", -36, -48, 36, 48)])
        self.assertTrue(all(v["fixed"] for v in self.lef["vias"].values()))
        self.assertEqual(sorted(self.lef["vias"]), ["VIA12", "VIA23", "VIA34", "VIA9Pad"])

    def test_via_built_from_enclosures_is_not_fixed(self):
        lef = streamout.parse_tech_lef(TECH_LEF.replace("END LIBRARY", "VIA gen\n  LAYER M1 ;\n   ENCLOSURE 0.005 0.005 ;\nEND gen\nEND LIBRARY"))
        self.assertEqual(lef["vias"]["gen"], {"rects": [], "fixed": False})

    def test_refused_forms(self):
        with self.assertRaises(streamout.StreamoutError):
            streamout.parse_tech_lef(TECH_LEF.replace("WIDTH 0.018 ; # Min Width", "WIDTH 0.0183 ;"))
        with self.assertRaises(streamout.StreamoutError):
            streamout.parse_tech_lef(TECH_LEF.replace("  DATABASE MICRONS 1000 ;\n", ""))


class ParseLayermap(unittest.TestCase):
    def test_rows_and_name_rows(self):
        lmap = streamout.parse_layermap(LAYERMAP)
        self.assertEqual(streamout.gds_layer(lmap, "M2", "SPNET"), (20, 0))
        self.assertEqual(streamout.gds_layer(lmap, "V2", "VIA"), (25, 0))
        self.assertEqual(streamout.gds_layer(lmap, "NAME", "M2/PIN"), (20, 251))
        self.assertEqual(streamout.gds_layer(lmap, "NAME", "COMP"), (101, 0))
        self.assertEqual(streamout.gds_layer(lmap, "DIEAREA", "ALL"), (235, 5))
        self.assertEqual(len(lmap), 19)

    def test_refused_forms(self):
        lmap = streamout.parse_layermap(LAYERMAP)
        with self.assertRaises(streamout.StreamoutError):
            streamout.gds_layer(lmap, "M9", "NET")
        with self.assertRaises(streamout.StreamoutError):
            streamout.parse_layermap(LAYERMAP + "M2\t\tNET\t\t20\t\t3\n")
        with self.assertRaises(streamout.StreamoutError):
            streamout.parse_layermap("M2 NET twenty zero\n")
        with self.assertRaises(streamout.StreamoutError):
            streamout.parse_layermap("NAME x\n")


class Geometry(unittest.TestCase):
    def test_every_orientation_puts_the_oriented_box_lower_left_at_the_placement_point(self):
        for orient in streamout.ORIENTS:
            for w, h in ((1512, 1080), (1080, 1512)):
                dx, dy = streamout.placed_disp(orient, 1944, 11880, w, h)
                corners = [streamout.orient_point(orient, u, v) for u, v in ((0, 0), (w, 0), (0, h), (w, h))]
                xs = [p[0] + dx for p in corners]
                ys = [p[1] + dy for p in corners]
                self.assertEqual((min(xs), min(ys)), (1944, 11880), orient)
                self.assertEqual((max(xs) - min(xs), max(ys) - min(ys)), (w, h) if orient in ("N", "S", "FN", "FS") else (h, w))

    def test_orientation_table(self):
        point = (37, 118)
        table = {"N": (37, 118), "W": (-118, 37), "S": (-37, -118), "E": (118, -37),
                 "FN": (-37, 118), "FW": (-118, -37), "FS": (37, -118), "FE": (118, 37)}
        for orient, image in table.items():
            self.assertEqual(streamout.orient_point(orient, *point), image, orient)
        turned = point
        for _ in range(4):
            turned = streamout.orient_point("W", *turned)
        self.assertEqual(turned, point)
        self.assertEqual(streamout.orient_point("FS", *streamout.orient_point("FN", *point)), (-37, -118))
        self.assertEqual(streamout.orient_point("S", *streamout.orient_point("S", *point)), point)
        self.assertEqual(streamout.orient_box("FS", 108, 216, 162, 234), (108, -234, 162, -216))
        self.assertEqual(streamout.orient_box("S", 108, 216, 162, 234), (-162, -234, -108, -216))

    def test_the_flip_orientations_are_the_klayout_mirror_codes(self):
        self.assertEqual({o: streamout.KLT_TRANS[o][0] for o in streamout.ORIENTS},
                         {"N": "R", "W": "R", "S": "R", "E": "R", "FN": "M", "FW": "M", "FS": "M", "FE": "M"})

    def test_unknown_orientation_is_refused(self):
        for bad in ("X", "n", ""):
            with self.assertRaises(streamout.StreamoutError):
                streamout.orient_point(bad, 1, 2)

    def test_dbu_per_unit(self):
        self.assertEqual([streamout.dbu_per_unit(u) for u in (1000, 2000, 4000)], [4, 2, 1])
        for units in (3000, 10000):
            with self.assertRaises(streamout.StreamoutError):
                streamout.dbu_per_unit(units)

    def test_segment_rect(self):
        self.assertEqual(streamout.segment_rect((0, 100, 9), (200, 100, 9), 18), (-9, 91, 209, 109))
        self.assertEqual(streamout.segment_rect((200, 100, 0), (0, 100, 5), 18), (-5, 91, 200, 109))
        self.assertEqual(streamout.segment_rect((100, 300, 12), (100, 100, 12), 24), (88, 88, 112, 312))

    def test_segment_rect_refuses_diagonal_odd_and_non_positive_widths(self):
        with self.assertRaises(streamout.StreamoutError):
            streamout.segment_rect((0, 0, 9), (100, 100, 9), 18)
        for width in (19, 0, -18):
            with self.assertRaises(streamout.StreamoutError):
                streamout.segment_rect((0, 0, 9), (100, 0, 9), width)


class MiniShapes(unittest.TestCase):
    def test_every_rectangle_of_the_mini_def(self):
        data, shapes = mini_shapes()
        self.assertEqual(shapes, [
            ("wire", "M1", "SPNET", 0, 1044, 1200, 1116),
            ("wire", "M1", "SPNET", 0, -36, 1200, 36),
            ("wire", "M2", "NET", 72, 1964, 324, 2036),
            ("via", "M1", "NET", 252, 1964, 324, 2036),
            ("via", "V1", "VIA", 252, 1964, 324, 2036),
            ("via", "M2", "NET", 232, 1964, 344, 2036),
            ("wire", "M3", "NET", 252, 1044, 324, 2036),
            ("wire", "M3", "NET", 252, 364, 324, 1116),
            ("via", "M1", "NET", 252, 356, 324, 444),
            ("via", "M2", "NET", 232, 364, 344, 436),
            ("via", "V1", "VIA", 252, 364, 324, 436),
            ("wire", "M2", "NET", 252, 364, 836, 436),
            ("patch", "M2", "NET", 708, 364, 800, 436),
            ("pin", "M2", "NET", 0, 1964, 148, 2036),
            ("diearea", "DIEAREA", "ALL", 0, 0, 4000, 4000),
        ])
        self.assertEqual(streamout.expected_shapes(data, mini_lef(), 4)[1], [("in", "M2", 74, 2000)])

    def test_explicit_special_wire_extension(self):
        data = streamout.parse_def(mini_def(("( 0 270 ) ( 300 270 )", "( 0 270 7 ) ( 300 270 )")))
        shapes, _ = streamout.expected_shapes(data, mini_lef(), 4)
        self.assertIn(("wire", "M1", "SPNET", -28, 1044, 1200, 1116), shapes)

    def test_an_explicit_wire_width_and_a_mirrored_pin(self):
        """A width on the wire statement replaces the LEF default; a mirrored pin orients its
        rectangle's offsets about the placement point, which itself is not transformed."""
        data = streamout.parse_def(mini_def(("NEW M3 ( 72 500 ) ( * 270 )", "NEW M3 40 ( 72 500 ) ( * 270 )"),
                                            ("( -18 -9 ) ( 19 9 )", "( -18 -9 ) ( 19 27 )"),
                                            ("+ PLACED ( 18 500 ) N", "+ PLACED ( 18 500 ) FS")))
        shapes, labels = streamout.expected_shapes(data, mini_lef(), 4)
        self.assertIn(("wire", "M3", "NET", 208, 1000, 368, 2080), shapes)
        self.assertIn(("pin", "M2", "NET", 0, 1892, 148, 2036), shapes)
        self.assertEqual(labels, [("in", "M2", 74, 1964)])


class CommittedDef(unittest.TestCase):
    """The committed routed DEF read with the pinned archive's layer widths and vias."""

    def setUp(self):
        self.data = streamout.parse_def(DEF)
        self.shapes, self.labels = streamout.expected_shapes(self.data, mini_lef(), 4)

    def test_what_the_def_declares(self):
        data = self.data
        self.assertEqual((data["design"], data["units"], data["diearea"], data["rows"]), ("counter8_mapped", 1000, (0, 0, 4391, 4391), 14))
        self.assertEqual(len(data["components"]), 226)
        self.assertEqual(collections.Counter(c["master"] for c in data["components"])["TAP_A7S_75t_R"], 28)
        self.assertEqual(sum(c["master"].startswith("FILLER") for c in data["components"]), 157)
        self.assertEqual(collections.Counter(c["orient"] for c in data["components"]), {"FS": 113, "N": 99, "FN": 7, "S": 7})
        self.assertEqual(collections.Counter(c["status"] for c in data["components"]), {"PLACED": 198, "FIXED": 28})
        self.assertEqual([pin["name"] for pin in data["pins"]], ["clk", "clr", "en"] + ["q[%d]" % i for i in range(8)])
        self.assertEqual(len(data["nets"]), 46)
        self.assertEqual([n["name"] for n in data["nets"] if n["special"]], ["VDD", "VSS"])
        self.assertEqual(data["vias"], {"via1_2_18_18_1_1_36_36": {
            "rects": [("M1", -27, -9, 27, 9), ("V1", -9, -9, 9, 9), ("M2", -11, -9, 11, 9)], "fixed": True}})
        self.assertEqual(data["ignored_sections"], {"BLOCKAGES": 1650})

    def test_shape_counts(self):
        got = counts(self.shapes)
        for key, n in {("via", "V1"): 109, ("via", "V2"): 242, ("via", "V3"): 17, ("wire", "M1"): 15, ("wire", "M2"): 148,
                       ("wire", "M3"): 130, ("wire", "M4"): 9, ("patch", "M2"): 34, ("patch", "M3"): 23, ("patch", "M4"): 1,
                       ("pin", "M2"): 11, ("diearea", "DIEAREA"): 1, ("via", "M1"): 109, ("via", "M2"): 351, ("via", "M3"): 259,
                       ("via", "M4"): 17}.items():
            self.assertEqual(got[key], n, key)
        self.assertEqual(sum(got.values()), 1476)
        self.assertEqual(len(self.labels), 11)

    def test_special_nets_preserve_the_def_box_endpoints(self):
        """15 followpin rails 18 nm wide, each from x 270 to 4104 nm."""
        special = {net["name"]: net for net in self.data["nets"] if net["special"]}
        rails = {name: sorted(w["items"][0][1:3] for w in net["wires"] if w["shape"] == "FOLLOWPIN") for name, net in special.items()}
        straps = {name: [w for w in net["wires"] if w["shape"] == "STRIPE" and w["layer"] == "M3"] for name, net in special.items()}
        self.assertEqual(rails, {
            "VDD": [(270, c) for c in (540, 1080, 1620, 2160, 2700, 3240, 3780)],
            "VSS": [(270, c) for c in (270, 810, 1350, 1890, 2430, 2970, 3510, 4050)]})
        drawn = [s for s in self.shapes if s[0] == "wire" and s[1] == "M1"]
        self.assertEqual({(s[2], s[3], s[5], s[6] - s[4]) for s in drawn}, {("SPNET", 1080, 16416, 72)})
        centers = sorted(y for points in rails.values() for _, y in points)
        self.assertEqual(sorted(s[4] for s in drawn), [(c - 9) * 4 for c in centers])
        self.assertIn(("wire", "M1", "SPNET", 1080, 1044, 16416, 1116), self.shapes)
        self.assertIn(("wire", "M1", "SPNET", 1080, 15084, 16416, 15156), self.shapes)
        self.assertIn(("wire", "M1", "SPNET", 1080, 16164, 16416, 16236), self.shapes)
        # One M3 strap per supply, and at each of the 15 rails a stack through M2.
        self.assertEqual([(w["layer"], w["width"], [(i[1], i[2]) for i in w["items"]]) for w in straps["VDD"]],
                         [("M3", 18, [(2781, 526), (2781, 3794)])])
        self.assertEqual([(w["layer"], w["width"], [(i[1], i[2]) for i in w["items"]]) for w in straps["VSS"]],
                         [("M3", 18, [(873, 256), (873, 4064)])])
        stacks = [(name, w["layer"], w["items"][0][1:3]) for name, net in special.items()
                  for w in net["wires"] if any(i[0] == "via" and i[1] == "via1_2_18_18_1_1_36_36" for i in w["items"])]
        self.assertEqual(sorted(stacks), sorted((name, "M1", (x, y)) for name, rails_ in (("VDD", (2781,)), ("VSS", (873,)))
                                                for ys in [rails[name]] for y in [v[1] for v in ys] for x in
                                                [v + 16 for v in rails_]))

    def test_the_supply_stacks_are_drawn_as_the_def_lays_them_out(self):
        """The stack on the VDD rail at y 3780 nm: a 54 x 18 nm M1 landing inside the rail, an 18 x 18 nm V1,
        and the M2 landing of both vias, from the DEF via's rule parameters and the tech LEF's VIA23."""
        self.assertIn(("via", "M1", "SPNET", 11080, 15084, 11296, 15156), self.shapes)
        self.assertIn(("via", "V1", "VIA", 11152, 15084, 11224, 15156), self.shapes)
        self.assertIn(("via", "M2", "SPNET", 11144, 15084, 11232, 15156), self.shapes)
        self.assertIn(("wire", "M2", "SPNET", 11048, 15084, 11200, 15156), self.shapes)
        self.assertIn(("via", "V2", "VIA", 11088, 15084, 11160, 15156), self.shapes)
        self.assertIn(("via", "M3", "SPNET", 11088, 15064, 11160, 15176), self.shapes)
        self.assertIn(("wire", "M3", "SPNET", 11088, 2104, 11160, 15176), self.shapes)

    def test_zero_extensions_and_wildcards(self):
        self.assertIn(("wire", "M2", "NET", 4608, 14328, 5220, 14400), self.shapes)
        self.assertIn(("wire", "M3", "NET", 4464, 4752, 4536, 5904), self.shapes)

    def test_no_via_lands_on_the_bar_the_deck_flagged(self):
        """The V1.M1.EN.1 and M1.S.2 finding was the VIA12 at (2313, 585) of net _28_, flush with the free end
        of _57_/Y's 54 x 18 nm bar. No V1 is drawn there now; _28_ reaches that pin on its other strips."""
        net = [n for n in self.data["nets"] if n["name"] == "_28_"][0]
        self.assertEqual(sorted(net["connections"]), [("_57_", "Y"), ("_58_", "B")])
        landings = [w["items"][0][1:3] for w in net["wires"] if w["layer"] == "M1"]
        self.assertEqual(sorted(landings), [(2205, 765), (2295, 1197)])
        self.assertFalse([s for s in self.shapes if s[0] == "via" and s[1] == "V1" and s[3] <= 9252 <= s[5] and s[4] <= 2340 <= s[6]])
        self.assertIn(("via", "V1", "VIA", 8784, 3024, 8856, 3096), self.shapes)

    def test_labels(self):
        self.assertEqual([l[0] for l in self.labels], ["clk", "clr", "en"] + ["q[%d]" % i for i in range(8)])
        self.assertIn(("clk", "M2", 74, 7092), self.labels)
        self.assertIn(("q[5]", "M2", 74, 9720), self.labels)

    def test_mapped_through_the_layer_map(self):
        lmap = streamout.parse_layermap(LAYERMAP)
        mapped = streamout.mapped_shapes(self.shapes, lmap)
        self.assertEqual(sorted({g for _, g, *_ in mapped}), [(19, 0), (20, 0), (21, 0), (25, 0), (30, 0), (35, 0), (40, 0), (235, 5)])
        self.assertEqual(sum(1 for t, g, *_ in mapped if t == "pin" and g == (20, 0)), 11)
        self.assertEqual(sum(1 for t, g, *_ in mapped if t == "via" and g == (21, 0)), 109)
        self.assertEqual(sum(1 for t, g, *_ in mapped if t == "wire" and g == (30, 0) and t), 130)
        self.assertIn(("diearea", (235, 5), 0, 0, 17564, 17564), mapped)
        self.assertEqual(streamout.mapped_labels(self.labels[:1], lmap), [("clk", (20, 251), 74, 7092)])

    def test_refused_forms(self):
        for old, new in (("VIA12", "VIA99"), ("LAYER M2 ( -18 -9 )", "LAYER X2 ( -18 -9 )"), ("VIA34", "VIA34 E")):
            with self.assertRaises(streamout.StreamoutError, msg=new):
                streamout.expected_shapes(streamout.parse_def(DEF.replace(old, new)), mini_lef(), 4)


class References(unittest.TestCase):
    SIZES = {"OAI21x1_A7S_75t_R": [1512, 1080], "DFFHQNx1_A7S_75t_R": [5832, 1080], "INVx1_A7S_75t_R": [216, 1080],
             "NAND3x1_A7S_75t_R": [1512, 1080], "NOR3x1_A7S_75t_R": [1512, 1080], "AOI21x1_A7S_75t_R": [1512, 1080]}

    def setUp(self):
        self.data = streamout.parse_def(DEF)

    def test_cdl_subckts(self):
        got = streamout.parse_cdl_subckts(CDL)
        cells = json.loads((REPO / "verification/cells.json").read_text())["cells"]
        expected = {c["name"] for c in cells if c["source"] == "drawn" and c["cdl"] and not c.get("variant_of")}
        self.assertEqual(set(got), expected | {"A7S_75t_R_LIBRARY"})
        self.assertEqual(got["INVx1_A7S_75t_R"]["pins"], ["A", "VDD", "VSS", "Y"])
        self.assertEqual(got["DFFHQNx1_A7S_75t_R"]["pins"], ["CLK", "D", "VDD", "VSS", "QN"])
        self.assertEqual(len(got["DFFHQNx1_A7S_75t_R"]["lines"]), 18)
        self.assertEqual(got["SDFHQNx1_A7S_75t_R"]["pins"], ["CLK", "D", "SE", "SI", "VDD", "VSS", "QN"])
        self.assertEqual(len(got["SDFHQNx1_A7S_75t_R"]["lines"]), 28)
        self.assertEqual(streamout.parse_cdl_subckts(MINI_CDL), {
            "INV": {"pins": ["A", "VDD", "VSS", "Y"], "lines": ["MM0 Y A VSS VSS nmos_rvt w=81.0n l=20n nfin=3",
                                                               "MM1 Y A VDD VDD pmos_rvt w=81.0n l=20n nfin=3"]},
            "INVx2": {"pins": ["A", "VDD", "VSS", "Y"], "lines": ["MM0 Y A VSS VSS nmos_rvt w=162.0n l=20n nfin=6"]}})

    def test_unclosed_nested_or_duplicated_subckt_is_refused(self):
        for bad in (".SUBCKT a x\n", ".ENDS\n", ".SUBCKT a x x\n.ENDS\n", ".SUBCKT a\n.SUBCKT b\n.ENDS\n.ENDS\n"):
            with self.assertRaises(streamout.StreamoutError, msg=bad):
                streamout.parse_cdl_subckts(bad)

    def test_post_route_reference(self):
        text = streamout.compose_reference(self.data, CDL)
        lines = text.splitlines()
        self.assertEqual(lines[0], ".SUBCKT counter8_mapped clk clr en q[0] q[1] q[2] q[3] q[4] q[5] q[6] q[7]")
        self.assertEqual(lines[1], "X_33_ _07_ VDD VSS q[6] INVx1_A7S_75t_R")
        cards = [l for l in lines if l.startswith("X")]
        self.assertEqual(len(cards), 41)
        self.assertFalse(any("FILLER" in l or "TAP" in l for l in cards))
        self.assertEqual(len([l for l in lines if l.startswith(".SUBCKT")]), 7)
        self.assertEqual(lines[-1], ".ENDS OAI21x1_A7S_75t_R")
        self.assertEqual(digest(text), "06fca0d049302f6b007626cc05fec750912cc67e73912f1135e8354bdc4d6854")

    def test_missing_functional_subcircuit_is_refused(self):
        missing = CDL.replace(".SUBCKT DFFHQNx1_A7S_75t_R ", ".SUBCKT removed ")
        with self.assertRaisesRegex(streamout.StreamoutError, "no CDL subcircuit for master DFFHQNx1_A7S_75t_R"):
            streamout.compose_reference(self.data, missing)

    def test_pin_order_follows_the_cdl_and_an_unconnected_pin_is_refused(self):
        mini = streamout.parse_def(MINI_DEF)
        self.assertEqual(streamout.compose_reference(mini, MINI_CDL).splitlines()[:3],
                         [".SUBCKT mini in", "Xu1 in VDD VSS n2 INV", "Xu2 n2 VDD VSS n3 INV"])
        with self.assertRaises(streamout.StreamoutError):
            streamout.compose_reference(streamout.parse_def(mini_def(("( u1 VSS )", ""))), MINI_CDL)
        with self.assertRaises(streamout.StreamoutError):
            streamout.compose_reference(streamout.parse_def(mini_def(("( u2 A )", "( u2 A ) ( u2 A )"))), MINI_CDL)

    def test_renaming_the_clock_net_preserves_the_reference(self):
        renamed = DEF.replace("- clk + NET clk", "- clk + NET clk_route").replace(
            "- clk ( PIN clk )", "- clk_route ( PIN clk )")
        self.assertEqual(streamout.compose_reference(streamout.parse_def(renamed), CDL),
                         streamout.compose_reference(self.data, CDL))

    def test_inconsistent_or_ambiguous_port_connections_are_refused(self):
        for changes in (
            (("+ NET n1", "+ NET n2"),),
            (("( PIN in )", ""),),
            (("( PIN in )", "( PIN in ) ( PIN in )"),),
        ):
            with self.subTest(changes=changes), self.assertRaises(streamout.StreamoutError):
                streamout.compose_reference(streamout.parse_def(mini_def(*changes)), MINI_CDL)

    def test_public_pin_names_must_be_distinct_in_cdl(self):
        data = streamout.parse_def(DEF.replace("clr", "CLK"))
        with self.assertRaisesRegex(streamout.StreamoutError, "collide in case-insensitive CDL"):
            streamout.compose_reference(data, CDL)

    def test_internal_aliases_preserve_each_connection(self):
        # n2 joins u1/Y to u2/A, independently of the public pin on u1/A.
        # The preferred first alias also names the output of u2.
        renamed = mini_def(("- n2 ", "- IN "), ("- n3 ", "- in_1 "))
        top = streamout.compose_reference(streamout.parse_def(renamed), MINI_CDL).splitlines()
        self.assertEqual(top[0], ".SUBCKT mini in")
        first, second = (line.upper().split() for line in top[1:3])
        self.assertEqual(first[1], "IN")
        self.assertEqual(first[4], second[1])
        self.assertEqual(len({first[1], first[4], second[4], "VDD", "VSS"}), 5)

    def test_internal_signal_distinct_from_clock_and_split_rails(self):
        for name in ("CLK", "VDD_rail_540", "vdd_RAIL_540"):
            with self.subTest(name=name):
                data = streamout.parse_def(DEF.replace("- _00_ ", "- %s " % name))
                split = streamout.rail_supplies(data, mini_lef(), 4, self.SIZES)
                for supplies in (None, split):
                    text = streamout.compose_reference(data, CDL, supplies)
                    cards = {}
                    for line in text.split(".ENDS", 1)[0].splitlines()[1:]:
                        instance, *nets, master = line.upper().split()
                        cards[instance] = nets
                    # The renamed signal joins _66_/QN and _35_/A. Its DFF clock,
                    # its VDD and all seven diagnostic rails must remain separate.
                    clk, _, vdd, _, signal = cards["X_66_"]
                    self.assertEqual(clk, "CLK")
                    self.assertEqual(signal, cards["X_35_"][0])
                    self.assertNotIn(signal, {clk, vdd, "VSS"})
                    if supplies:
                        rails = {row["VDD"].upper() for row in supplies.values()}
                        self.assertEqual(len(rails), 7)
                        self.assertIn(vdd, rails)
                        self.assertNotIn(signal, rails)

    def test_rail_supplies_name_the_island_each_instance_touches(self):
        both = streamout.rail_supplies(self.data, mini_lef(), 4, self.SIZES, ("VDD", "VSS"))
        self.assertEqual(len(both), 41)
        self.assertEqual(both["_57_"], {"VDD": "VDD_rail_540", "VSS": "VSS_rail_810"})
        self.assertEqual(both["_33_"], {"VDD": "VDD_rail_2700", "VSS": "VSS_rail_2970"})
        self.assertEqual({r["VDD"] for r in both.values()}, {"VDD_rail_%d" % y for y in (540, 1080, 1620, 2160, 2700, 3240, 3780)})
        self.assertEqual(len({r["VSS"] for r in both.values()}), 8)
        self.assertEqual(streamout.rail_supplies(self.data, mini_lef(), 4, self.SIZES, ("VDD",))["_57_"], {"VDD": "VDD_rail_540"})

    def test_reference_with_vdd_split_per_rail(self):
        split = streamout.rail_supplies(self.data, mini_lef(), 4, self.SIZES, ("VDD",))
        lines = streamout.compose_reference(self.data, CDL, split).splitlines()
        self.assertEqual(lines[1], "X_33_ _07_ VDD_rail_2700 VSS q[6] INVx1_A7S_75t_R")
        self.assertFalse(any(l.startswith("X") and " VDD " in l for l in lines))
        self.assertEqual(digest("\n".join(lines) + "\n"), "96f93b52c4a0d83441a23443152b388865310b306355fd89a92bb92006aef0b6")

    def test_a_supply_point_off_every_rail_is_refused(self):
        with self.assertRaises(streamout.StreamoutError):
            streamout.rail_supplies(self.data, mini_lef(), 4, dict(self.SIZES, OAI21x1_A7S_75t_R=[1512, 2160]), ("VDD",))


class SupplyMetal(unittest.TestCase):
    def committed(self):
        return streamout.supply_islands(streamout.parse_def(DEF), mini_lef(), 4)

    def test_the_committed_straps_tie_each_supply_into_one_island(self):
        self.assertEqual(self.committed(), {"shorts": 0, "nets": {
            "VDD": {"islands": 1, "pieces": 29, "layers": ["M1", "M2", "M3", "V1", "V2"],
                    "rails": [[540, 1080, 1620, 2160, 2700, 3240, 3780]]},
            "VSS": {"islands": 1, "pieces": 33, "layers": ["M1", "M2", "M3", "V1", "V2"],
                    "rails": [[270, 810, 1350, 1890, 2430, 2970, 3510, 4050]]}}})

    def test_island_counts_alone_cannot_certify_instance_coverage(self):
        self.assertFalse(run_drc_lvs.grid_ok(self.committed()))

    def test_rails_without_stacks_are_one_island_each_and_a_dropped_stack_opens_the_grid(self):
        rails = "+ ROUTED M1 18 + SHAPE FOLLOWPIN ( 0 270 ) ( 300 270 ) ;"
        strap = "NEW M1 18 + SHAPE FOLLOWPIN ( 0 810 ) ( 300 810 ) NEW M3 18 + SHAPE STRIPE ( 72 270 ) ( 72 810 ) VIA23"
        stack = "NEW M1 0 ( 72 270 ) VIA myvia NEW M2 0 ( 72 270 ) VIA23 NEW M1 0 ( 72 810 ) VIA myvia NEW M2 0 ( 72 810 ) VIA23"
        def grid(text):
            return streamout.supply_islands(streamout.parse_def(mini_def((rails, text))), mini_lef(), 4)
        self.assertEqual([n["islands"] for n in grid(rails)["nets"].values()], [1, 1])
        open_ = grid("+ ROUTED M1 18 + SHAPE FOLLOWPIN ( 0 270 ) ( 300 270 ) NEW M1 18 + SHAPE FOLLOWPIN ( 0 810 ) ( 300 810 ) ;")
        self.assertEqual((open_["nets"]["VDD"]["islands"], open_["nets"]["VDD"]["rails"]), (2, [[270], [810]]))
        tied = grid(rails[:-1] + " " + strap + " " + stack + " ;")
        self.assertEqual((tied["nets"]["VDD"]["islands"], tied["nets"]["VDD"]["rails"], tied["nets"]["VDD"]["pieces"]), (1, [[270, 810]], 8))
        # The strap alone, or the stacks without the strap, leave the upper rail an island.
        self.assertEqual(grid(rails[:-1] + " " + strap + " ;")["nets"]["VDD"]["rails"], [[], [270], [810]])
        self.assertEqual(grid(rails[:-1] + " " + stack + " ;")["nets"]["VDD"]["islands"], 2)

    def test_pads_require_a_cut_on_the_intervening_layer_that_overlaps_both(self):
        text = mini_def(("( 300 270 ) ;", "( 300 270 ) NEW M1 0 ( 72 270 ) VIA myvia ;"))
        cut = "+ RECT ( V1 -9 -9 9 9 )"
        for bad_cut in ("", "+ RECT ( V2 -9 -9 9 9 )", "+ RECT ( V1 9 -9 27 9 )"):
            with self.subTest(cut=bad_cut), self.assertRaisesRegex(streamout.StreamoutError, "disconnected"):
                streamout.supply_islands(streamout.parse_def(text.replace(cut, bad_cut)), mini_lef(), 4)

    def test_shared_edges_join_rail_segments_and_short_different_supplies(self):
        split = mini_def(("( 0 270 ) ( 300 270 )", "( 0 270 ) ( 150 270 ) ( 300 270 )"))
        grid = streamout.supply_islands(streamout.parse_def(split), mini_lef(), 4)
        self.assertEqual(grid["nets"]["VDD"]["islands"], 1)
        edge = mini_def(("( 300 0 ) ;", "( 300 0 ) NEW M1 18 + SHAPE STRIPE ( 100 0 ) ( 100 261 ) ;"))
        grid = streamout.supply_islands(streamout.parse_def(edge), mini_lef(), 4)
        self.assertEqual(grid["shorts"], 1)

    def test_supply_metal_meeting_and_corner_only_touching(self):
        short = mini_def(("( 300 270 ) ;", "( 300 270 ) NEW M1 18 + SHAPE STRIPE ( 100 270 ) ( 200 270 ) ;"))
        # The stripe is on VDD, over its own rail: no short. Moved onto VSS it meets VDD's rail.
        self.assertEqual(streamout.supply_islands(streamout.parse_def(short), mini_lef(), 4)["shorts"], 0)
        crossing = mini_def(("( 300 0 ) ;", "( 300 0 ) NEW M1 18 + SHAPE STRIPE ( 100 270 ) ( 200 270 ) ;"))
        grid = streamout.supply_islands(streamout.parse_def(crossing), mini_lef(), 4)
        self.assertEqual(grid["shorts"], 1)
        corner = mini_def(("( 300 270 ) ;", "( 300 270 ) NEW M1 18 + SHAPE STRIPE ( 300 288 ) ( 400 288 ) ;"))
        self.assertEqual(streamout.supply_islands(streamout.parse_def(corner), mini_lef(), 4)["nets"]["VDD"]["islands"], 2)

    def test_only_the_named_nets_are_read_and_a_supply_may_absent(self):
        self.assertEqual(list(self.committed()["nets"]), ["VDD", "VSS"])
        self.assertEqual(streamout.supply_islands(streamout.parse_def(DEF), mini_lef(), 4, ("VSS",))["nets"].keys(), {"VSS"})


class DriverHelpers(unittest.TestCase):
    def test_only_owner_can_remove_an_incomplete_record(self):
        with tempfile.TemporaryDirectory() as directory:
            record = Path(directory) / "record"
            with self.assertRaisesRegex(RuntimeError, "incomplete"):
                with run_drc_lvs.reserve_record(record):
                    evidence = record / "report"
                    evidence.write_text("original")
                    with self.assertRaisesRegex(run_drc_lvs.SetupError, "append-only"):
                        with run_drc_lvs.reserve_record(record):
                            self.fail("a second writer acquired the same record")
                    self.assertEqual(evidence.read_text(), "original")
                    raise RuntimeError("incomplete")
            self.assertFalse(record.exists())
            with run_drc_lvs.reserve_record(record):
                (record / "report").write_text("complete")
            self.assertEqual((record / "report").read_text(), "complete")

    def test_both_commands_refuse_a_busy_workspace(self):
        with tempfile.TemporaryDirectory() as directory:
            # A temporary checkout lets both real CLI entry points contend for
            # the same lock without touching any workspace used by another run.
            repo = Path(directory)
            scripts = repo / "integration"
            scripts.mkdir()
            (repo / "verification").symlink_to(REPO / "verification", target_is_directory=True)
            for name in ("run_drc_lvs.py", "negctl_drc_lvs.py", "streamout.py"):
                (scripts / name).write_bytes((REPO / "integration" / name).read_bytes())
            with mock.patch.object(run_drc_lvs, "REPO", repo), run_drc_lvs.workspace_lock():
                for command in ("run_drc_lvs.py", "negctl_drc_lvs.py"):
                    result = subprocess.run([sys.executable, "-I", str(scripts / command), "unused.lef"],
                                            capture_output=True, text=True, timeout=10)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("another DRC/LVS or control run", result.stderr)
            with mock.patch.object(run_drc_lvs, "REPO", repo), run_drc_lvs.workspace_lock():
                self.assertFalse((scripts / "records").exists())
                self.assertFalse((scripts / ".work" / "negctl").exists())

    def test_override_must_match_cli_klayout_module(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            # Use a separate Python environment so the -I probe imports the
            # override's modules even when klt is installed in the test runner.
            venv.EnvBuilder(with_pip=False).create(root / "helper")
            python = root / "helper/bin/python"
            site = Path(subprocess.check_output(
                [python, "-I", "-c", "import sysconfig; print(sysconfig.get_path('purelib'))"], text=True).strip())
            (site / "klayout").mkdir()
            (site / "klayout/db.py").write_text('__version__ = "0.30.12"')
            (site / "klayout_tools.py").write_text('__version__ = "0.10.0"')
            cli = root / "klt"
            cli.write_text(f"#!{sys.executable}\nfrom pathlib import Path\nprint(Path(__file__).with_suffix('.json').read_text())")
            cli.chmod(0o755)
            with mock.patch.dict(os.environ, {"KLT_PYTHON": str(python), "PATH": str(root) + os.pathsep + os.environ["PATH"]}):
                cli.with_suffix(".json").write_text(json.dumps({"version": "0.10.0", "klayout_version": "0.30.12"}))
                self.assertEqual(run_drc_lvs.Klt().klayout_module_version, "0.30.12")
                cli.with_suffix(".json").write_text(json.dumps({"version": "0.10.0", "klayout_version": "0.30.14"}))
                with self.assertRaisesRegex(run_drc_lvs.SetupError, r"interpreter has .*0\.30\.12; CLI has .*0\.30\.14"):
                    run_drc_lvs.Klt()

    def ci_installs(self, workflow):
        """Every `pip install` command in a workflow text, comments removed, in file order."""
        return [line.strip() for line in (line.partition("#")[0] for line in workflow.splitlines())
                if "pip install" in line]

    def test_both_ci_jobs_install_klt_from_the_one_pin_file(self):
        workflow = (REPO / run_drc_lvs.WORKFLOW).read_text(encoding="utf-8")
        install = "run: pip install -r verification/requirements-klt.txt"
        for text in (workflow, workflow.replace("Install pinned klt", "Install klt for signoff")):
            self.assertEqual(self.ci_installs(text), [install, install])
            for name in ("signoff", "full-regression"):
                with self.subTest(job=name):
                    job = re.search(rf"(?ms)^  {name}:\n(.*?)(?=^  [^#\s]|\Z)", text)
                    self.assertIsNotNone(job, f"missing {name} job")
                    self.assertEqual(self.ci_installs(job.group(1)), [install])
        self.assertEqual(run_drc_lvs.PIN_FILE, "verification/requirements-klt.txt")
        self.assertTrue(run_drc_lvs.ci_pin())

    def test_ci_pin_follows_the_pin_file_whatever_the_workflow_says(self):
        workflow = (REPO / run_drc_lvs.WORKFLOW).read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            conflict = workflow.replace("Install pinned klt", "Install klt for signoff", 1).replace(
                "pip install -r verification/requirements-klt.txt", "pip install klayout-tools==0.10.1", 1)
            self.assertEqual(conflict.count("pip install klayout-tools==0.10.1"), 1)
            (root / "signoff.yml").write_text(conflict, encoding="utf-8")
            pin_file = root / "requirements-klt.txt"
            with mock.patch.object(run_drc_lvs, "WORKFLOW", root / "signoff.yml"), \
                    mock.patch.object(run_drc_lvs, "PIN_FILE", pin_file):
                for text, version in (("klayout-tools==0.10.1\n", "0.10.1"),
                                      ("# klayout-tools==0.9.0\n\n  klayout-tools==1.2.3.dev5+gabc  # repinned\n", "1.2.3.dev5+gabc"),
                                      ("klayout-tools==1!2.0rc1.post2.dev3+build.0\n", "1!2.0rc1.post2.dev3+build.0")):
                    with self.subTest(text=text):
                        pin_file.write_text(text, encoding="utf-8")
                        self.assertEqual(run_drc_lvs.ci_pin(), version)

    def test_ci_pin_refuses_anything_but_one_exact_requirement(self):
        with tempfile.TemporaryDirectory() as directory:
            pin_file = Path(directory) / "requirements-klt.txt"
            with mock.patch.object(run_drc_lvs, "PIN_FILE", pin_file):
                for text in ("", "# klayout-tools==0.10.1\n"):
                    with self.subTest(text=text):
                        pin_file.write_text(text, encoding="utf-8")
                        with self.assertRaisesRegex(run_drc_lvs.SetupError, "exactly one.*found none"):
                            run_drc_lvs.ci_pin()
                for extra in ("klayout-tools==0.10.0\n", "klayout-tools==0.10.1\n", "klayout==0.30.14\n", "-r other.txt\n"):
                    with self.subTest(extra=extra):
                        pin_file.write_text("klayout-tools==0.10.0\n" + extra, encoding="utf-8")
                        with self.assertRaisesRegex(run_drc_lvs.SetupError, "exactly one.*found 2"):
                            run_drc_lvs.ci_pin()
                for line in ("klayout-tools", "klayout-tools>=0.10.0", "klayout-tools ~= 0.10.0", "klayout-tools === 0.10.0",
                             "klayout-tools[cli]==0.10.0", "klayout-tools==0.10.0 ; python_version >= '3'",
                             "klayout-tools @ git+https://example.invalid/x", "-r other.txt"):
                    with self.subTest(line=line):
                        pin_file.write_text(line + "\n", encoding="utf-8")
                        with self.assertRaises(run_drc_lvs.SetupError) as refused:
                            run_drc_lvs.ci_pin()
                        self.assertRegex(str(refused.exception), "exactly one klayout-tools==<version>")
                        self.assertIn("found %r" % line, str(refused.exception))
                for version in ("0.10..0", "release", "1.0+foo..bar", "1.0+",
                                "0.10.00", "0!1.0", "1.0RC1", "1.0rc", "1.0-1", "1.0.dev01",
                                "1.0+ABC", "1.0+00", "1.0+abc_def", "1.0.*"):
                    with self.subTest(version=version):
                        pin_file.write_text("klayout-tools==" + version + "\n", encoding="utf-8")
                        with self.assertRaisesRegex(run_drc_lvs.SetupError, "canonical PEP 440"):
                            run_drc_lvs.ci_pin()
                pin_file.write_bytes(b"klayout-tools==0.10.0  # \xff\n")
                with self.assertRaisesRegex(run_drc_lvs.SetupError, "cannot read"):
                    run_drc_lvs.ci_pin()
                with mock.patch.object(run_drc_lvs, "PIN_FILE", Path(directory) / "absent.txt"):
                    with self.assertRaisesRegex(run_drc_lvs.SetupError, "cannot read"):
                        run_drc_lvs.ci_pin()

    def test_record_id_and_paths(self):
        self.assertRegex(run_drc_lvs.record_id("0.10.0"), r"^[0-9]{8}T[0-9]{6}Z-klt0\.10\.0$")
        self.assertTrue(run_drc_lvs.record_id("1.2.3.dev5+gabc").endswith("-klt1.2.3.dev5_gabc"))
        inside = str(REPO / "integration" / ".work" / "x.gds")
        self.assertEqual(run_drc_lvs.klt_path(Path(inside)), "integration/.work/x.gds")
        self.assertEqual(run_drc_lvs.klt_path(Path("/tmp/x.gds")), "/tmp/x.gds")
        self.assertEqual(run_drc_lvs.repo_relative({"a": [inside, "/tmp/y"], "b": 1}), {"a": ["integration/.work/x.gds", "/tmp/y"], "b": 1})

    def test_both_external_files_must_match_their_pins(self):
        with tempfile.TemporaryDirectory() as root:
            tech, layer_map = Path(root) / "tech.lef", Path(root) / "test.layermap"
            tech.write_text(TECH_LEF, encoding="utf-8")
            layer_map.write_text(LAYERMAP, encoding="utf-8")
            inputs = run_drc_lvs.Inputs(tech, layer_map)
            with self.assertRaisesRegex(run_drc_lvs.SetupError, "tech.lef has sha256"):
                inputs.require()
            with mock.patch.object(run_drc_lvs, "TECH_LEF_SHA256", digest(TECH_LEF)):
                with self.assertRaisesRegex(run_drc_lvs.SetupError, "test.layermap has sha256"):
                    inputs.require()

    def test_input_inventory_includes_pin_and_deck_selection_files(self):
        inputs = run_drc_lvs.Inputs("tech.lef", "asap7.layermap")
        table = {label: path for label, path, _ in inputs.table()}
        for name in (".github/workflows/signoff.yml", "verification/requirements-klt.txt", "verification/klt_interp.py",
                     "verification/klt_helper.py"):
            self.assertEqual(table[name], REPO / name)

    def test_both_references_and_the_grid_come_from_a_strapped_def(self):
        sizes = dict(References.SIZES, FILLER1_A7S_75t_R=[216, 1080], FILLER2_A7S_75t_R=[432, 1080],
                     FILLER4_A7S_75t_R=[864, 1080], TAP_A7S_75t_R=[432, 1080], INVx1_A7S_75t_R=[648, 1080])
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            inputs = run_drc_lvs.Inputs(root / "tech.lef", root / "test.layermap")

            def check(text):
                data = streamout.parse_def(text)
                grid, supplies = run_drc_lvs.supply_grid(data, mini_lef(), 4, sizes)
                posts, islands = run_drc_lvs.references(inputs, data, root, supplies)
                return grid, list(posts), islands

            grid, posts, islands = check(DEF)
            self.assertTrue(run_drc_lvs.grid_ok(grid))
            self.assertEqual(posts, ["counter8_routed.cdl", "counter8_routed.railvdd.cdl"])
            self.assertEqual({pin: len(names) for pin, names in islands.items()}, {"VDD": 7, "VSS": 8})

            # A strap that reaches no rail preserves coverage but adds an island.
            stripe = DEF.replace("( 4104 540 ) ;", "( 4104 540 ) NEW M2 18 + SHAPE STRIPE ( 300 540 ) ( * 3780 ) ;")
            grid, stripe_posts, stripe_islands = check(stripe)
            self.assertEqual((stripe_posts, stripe_islands), (posts, islands))
            self.assertEqual((grid["nets"]["VDD"]["islands"], run_drc_lvs.grid_ok(grid)), (2, False))

            # Remove a rail AND its stack. Each surviving grid still has one island.
            for pin, y in (("VSS", 810), ("VDD", 1080)):
                with self.subTest(pin=pin):
                    lines = [line for line in DEF.splitlines(keepends=True)
                             if not ("+ SHAPE " in line and " %d )" % y in line)]
                    self.assertEqual(len(DEF.splitlines()) - len(lines), 4)
                    grid, posts, islands = check("".join(lines))
                    self.assertEqual([net["islands"] for net in grid["nets"].values()], [1, 1])
                    self.assertIn("%s rail point lies on 0" % pin, grid["coverage_error"])
                    self.assertFalse(run_drc_lvs.grid_ok(grid))
                    self.assertEqual((posts, islands), (["counter8_routed.cdl"], {}))

    def test_usable_and_rule_counts(self):
        self.assertTrue(run_drc_lvs.usable({"status": "violations"}))
        self.assertTrue(run_drc_lvs.usable({"status": "violations", "coverage_assertion": {"satisfied": True}}))
        for envelope in (None, {"status": "error"}, {"status": "clean", "coverage_assertion": {"satisfied": False}}):
            self.assertFalse(run_drc_lvs.usable(envelope))
        self.assertEqual(run_drc_lvs.rule_counts({"violations": [{"rule": "M1.S.2"}, {"rule": "M3.S.1"}, {"rule": "M1.S.2"}]}),
                         {"M1.S.2": 2, "M3.S.1": 1})

    def test_requests_carry_the_spec_options_and_repo_relative_paths(self):
        gds = REPO / "integration" / ".work" / "counter8_routed.gds"
        cdl = REPO / "integration" / ".work" / "counter8_routed.cdl"
        self.assertEqual(run_drc_lvs.drc_request({"deck_path": "<klt-install>/asap7.drc", "rule_count": 272}, gds),
                         {"file": "integration/.work/counter8_routed.gds", "engine": "klayout",
                          "deck_file": "<klt-install>/asap7.drc", "expect_rule_categories": 272})
        self.assertEqual(run_drc_lvs.lvs_request(gds, cdl, "counter8_mapped"), {
            "layout": {"file": "integration/.work/counter8_routed.gds", "deck": "asap7", "top": "counter8_mapped"},
            "reference": {"netlist": "integration/.work/counter8_routed.cdl", "top": "counter8_mapped"},
            "options": {"finfet_bulk": {"nmos": "VSS", "pmos": "VDD"}, "flatten_layout": True, "flatten_reference": True}})


class ControlVerdicts(unittest.TestCase):
    drc = {"status": "violations", "coverage_assertion": {"satisfied": True}, "violations": [{"rule": "V1.M1.EN.1"}]}
    match = {"status": "match", "mismatches": [{"severity": "warning"}]}
    mismatch = {"status": "mismatch", "mismatches": [{"severity": "error"}, {"severity": "warning"}]}

    def test_controls_require_all_baseline_identity_fields(self):
        identity = {"inputs": {"tech": "lef"}, "tools": {"klt_version": "0.10.0"},
                    "outputs": {"gds": "layout", "cdl": "reference"},
                    "drc": {"deck_content_hash": "drc-original"}, "lvs": {"deck_content_hash": "lvs-original"},
                    "lvs_railvdd": {"deck_content_hash": "lvs-original"}}
        with tempfile.TemporaryDirectory() as directory:
            record = Path(directory)
            path = record / "signoff.json"
            manifest = dict(identity, kind="counter8-routed-drc-lvs")
            path.write_text(json.dumps(manifest))
            negctl.check_record(record, identity)
            for field in identity:
                with self.subTest(field=field):
                    data = json.dumps(dict(manifest, **{field: {}}))
                    path.write_text(data)
                    with self.assertRaisesRegex(run_drc_lvs.SetupError, field):
                        negctl.check_record(record, identity)
                    self.assertEqual(path.read_text(), data)
                    self.assertEqual(list(record.iterdir()), [path])

    def test_baseline_identity_binds_all_three_deck_hashes(self):
        provenance = {"klt_version": "0.10.0", "klt_git_commit": "commit", "klayout_module_version": "0.30.14",
                      "klayout_version": "0.30.12", "deck": {"content_hash": "original"}}
        drc = dict(self.drc, provenance=provenance)
        lvs = dict(self.match, provenance=provenance, error_count=0, mismatch_count=0,
                   category_error_counts={}, category_counts={}, counts={}, pin_set_difference={})
        base = {"stream": {"sha256": "layout"}, "references": {}, "drc": drc, "lvs": lvs, "lvs_railvdd": lvs}
        identity = run_drc_lvs.baseline_identity({}, base)
        for field in ("drc", "lvs", "lvs_railvdd"):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as directory:
                record = Path(directory)
                path = record / "signoff.json"
                manifest = json.dumps(dict(identity, kind="counter8-routed-drc-lvs"))
                path.write_text(manifest)
                changed = dict(base[field], provenance=dict(provenance, deck={"content_hash": "changed"}))
                regenerated = run_drc_lvs.baseline_identity({}, dict(base, **{field: changed}))
                with self.assertRaisesRegex(run_drc_lvs.SetupError, field):
                    negctl.check_record(record, regenerated)
                self.assertEqual(path.read_text(), manifest)
                self.assertEqual(list(record.iterdir()), [path])

    def test_drc_control(self):
        fired = dict(self.drc, violations=self.drc["violations"] + [{"rule": "M3.S.1"}])
        self.assertEqual(negctl.drc_control(self.drc, fired, "M3.S.1")[0], negctl.CAUGHT)
        self.assertEqual(negctl.drc_control(self.drc, self.drc, "M3.S.1")[0], negctl.MISSED)
        self.assertEqual(negctl.drc_control(fired, fired, "M3.S.1")[0], negctl.NOT_ESTABLISHED)
        self.assertEqual(negctl.drc_control(None, fired, "M3.S.1")[0], negctl.NOT_ESTABLISHED)
        for no_result in (None, {"status": "error"}, {"status": "violations", "coverage_assertion": {"satisfied": False}}):
            self.assertEqual(negctl.drc_control(self.drc, no_result, "M3.S.1")[0], negctl.NOT_RUN)

    def test_lvs_control(self):
        self.assertEqual(negctl.lvs_control(self.match, self.mismatch)[0], negctl.CAUGHT)
        self.assertEqual(negctl.lvs_control(self.match, self.match)[0], negctl.MISSED)
        self.assertEqual(negctl.lvs_control(self.match, {"status": "mismatch", "mismatches": []})[0], negctl.MISSED)
        self.assertEqual(negctl.lvs_control(self.match, None)[0], negctl.NOT_RUN)
        self.assertEqual(negctl.lvs_control(self.mismatch, self.mismatch)[0], negctl.NOT_ESTABLISHED)
        self.assertEqual(negctl.lvs_control({"status": "error"}, self.mismatch)[0], negctl.NOT_ESTABLISHED)

    def test_via_diagnosis(self):
        base = {"V1.M1.EN.1": 1, "M1.S.2": 1}
        self.assertEqual(negctl.via_diagnosis(base, {"M1.S.2": 1})[0], negctl.CONFIRMED)
        for moved in (base, {"M1.S.2": 1, "V1.M1.EN.1": 2}, {}, {"M1.S.2": 2}, {"V1.M2.EN.2": 1}):
            self.assertEqual(negctl.via_diagnosis(base, moved)[0], negctl.CONTRADICTED, moved)

    def test_swap_connections(self):
        first, second = negctl.SWAP
        swapped = negctl.swap_connections(DEF, first, second)
        self.assertEqual(len(swapped), len(DEF))
        self.assertEqual(digest(swapped), "76088c0023f70adbf7e8b2ecbefa82df1d7e9550da6297148eb4db968445e46d")

        def nets_of(text):
            return {conn: net["name"] for net in streamout.parse_def(text)["nets"] for conn in net["connections"]}

        before, after = nets_of(DEF), nets_of(swapped)
        self.assertEqual((before[first], before[second]), (after[second], after[first]))
        self.assertEqual({k: v for k, v in before.items() if k not in (first, second)},
                         {k: v for k, v in after.items() if k not in (first, second)})
        self.assertEqual(digest(negctl.swap_connections(DEF, ("_66_", "D"), ("_66_", "CLK"))), digest(
            DEF.replace("( _66_ D )", "\x00").replace("( _66_ CLK )", "( _66_ D )").replace("\x00", "( _66_ CLK )")))
        with self.assertRaises(negctl.ControlError):
            negctl.swap_connections(DEF, ("_66_", "D"), ("_66_", "NOPE"))
        with self.assertRaises(negctl.ControlError):
            negctl.swap_connections(DEF, ("VDD", "VDD"), ("_67_", "D"))
        with self.assertRaises(negctl.ControlError):
            negctl.swap_connections(DEF, ("nobody", "D"), ("_67_", "D"))
        with self.assertRaises(negctl.ControlError):
            negctl.swap_connections(DEF, ("VDD", "VDD"), ("_67_", "D"))

    def test_add_wire_and_rename_first(self):
        added = negctl.add_wire(DEF, "_00_", "NEW M3 ( 1296 657 ) ( 1296 810 )")
        self.assertEqual(len(added.splitlines()), len(DEF.splitlines()) + 1)
        self.assertIn("      NEW M3 ( 1296 657 ) ( 1296 810 ) ;\n    - _01_ ( ", added)
        net = [n for n in streamout.parse_def(added)["nets"] if n["name"] == "_00_"][0]
        self.assertEqual(net["wires"][-1]["items"], [("point", 1296, 657, None), ("point", 1296, 810, None)])
        self.assertEqual(digest(added), "3c95fe3e7bea01d9ce9c2a7c90ac9ab288f0b76618c4d4a0799e7241768c6437")
        with self.assertRaises(negctl.ControlError):
            negctl.add_wire(DEF, "no-such-net", "NEW M3 ( 0 0 ) ( 0 1 )")
        self.assertEqual(negctl.rename_first("a b a", "a", "c"), "c b a")
        with self.assertRaises(negctl.ControlError):
            negctl.rename_first("a b", "z", "c")

    def test_m3_stub_is_the_recorded_one(self):
        self.assertEqual(negctl.m3_stub(streamout.parse_def(DEF), mini_lef(), 4), ("_00_", "NEW M3 ( 1296 657 ) ( 1296 810 )"))


@unittest.skipUnless(KLT_PY, "needs klt's interpreter for klayout.db")
class EngineUnderKlt(unittest.TestCase):
    """The real engine on the committed DEF: build twice, read back, and hold to klayout.db's own reader."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = cls.root = Path(cls.tmp.name)
        (root / "asap7_tech.lef").write_text(TECH_LEF, encoding="utf-8")
        (root / "asap7.layermap").write_text(LAYERMAP, encoding="utf-8")
        cls.spec = {"def": str(REPO / "integration" / "counter8_routed.def"), "tech_lef": str(root / "asap7_tech.lef"),
                    "layermap": str(root / "asap7.layermap"), "lib_lef": str(REPO / "layout" / "A7S_75t_R.lef"),
                    "cdl": str(REPO / "verification" / "library" / "A7S_75t_R_LIBRARY.cdl"),
                    "cells": {p.stem: str(p) for p in sorted((REPO / "layout").glob("*.gds"))}}
        (root / "spec.json").write_text(json.dumps(cls.spec), encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def engine(self, command, spec, out):
        proc = subprocess.run([KLT_PY, "-I", str(REPO / "integration" / "streamout.py"), command, str(spec), str(out)],
                              capture_output=True, text=True)
        lines = [line for line in proc.stdout.splitlines() if line.startswith("STREAMOUT_RESULT ")]
        self.assertEqual(len(lines), 1, proc.stdout + proc.stderr)
        return proc.returncode, json.loads(lines[0][len("STREAMOUT_RESULT "):])

    def spec_for(self, name, text):
        spec = dict(self.spec)
        spec["def"] = str(self.root / name)
        (self.root / name).write_text(text, encoding="utf-8")
        (self.root / (name + ".json")).write_text(json.dumps(spec), encoding="utf-8")
        return self.root / (name + ".json")

    def test_builds_byte_identically_reads_back_and_matches_the_reader(self):
        root = self.root
        first, a = self.engine("gds", root / "spec.json", root / "a.gds")
        second, b = self.engine("gds", root / "spec.json", root / "b.gds")
        self.assertEqual((first, second), (0, 0))
        self.assertEqual((root / "a.gds").read_bytes(), (root / "b.gds").read_bytes())
        self.assertEqual((a["instances"], len(a["masters"]), a["labels"], a["dbu_um"]), (226, 10, 11, 0.00025))
        self.assertEqual(sorted(a["routing_shapes"]), ["19/0", "20/0", "21/0", "235/5", "25/0", "30/0", "35/0", "40/0"])
        code, checked = self.engine("check", root / "spec.json", root / "a.gds")
        self.assertEqual((code, checked["ok"]), (0, True))
        self.assertEqual([c["id"] for c in checked["checks"]], ["DBU", "TOP", "INSTANCES", "SHAPES", "EXACT", "LABELS", "MASTERS"])
        code, oracle = self.engine("oracle", root / "spec.json", root / "a.gds")
        self.assertEqual((code, oracle["ok"]), (0, True))
        self.assertEqual(oracle["instances"], {"reader": 226, "stream": 226, "equal": True})
        self.assertEqual({l: v["xor_pieces"] for l, v in oracle["layers"].items()},
                         {"M1": 0, "M2": 11, "M3": 0, "M4": 0, "V1": 0, "V2": 0, "V3": 0})
        self.assertEqual({v["unexplained_pieces"] for v in oracle["layers"].values()}, {0})

    def test_undefined_duplicate_supply_via_stops_streamout(self):
        via = "via1_2_18_18_1_1_36_36"
        placement = "NEW M1 0 + SHAPE STRIPE ( 2797 3780 ) " + via
        self.assertEqual(DEF.count(placement), 1)
        unknown = "via" + via
        altered = DEF.replace(placement, placement + "\n      " + placement.replace(via, unknown))
        spec = self.spec_for("unknown-supply-via.def", altered)
        out = self.root / "unknown-supply-via.gds"
        proc = subprocess.run([KLT_PY, "-I", str(REPO / "integration" / "streamout.py"), "gds", str(spec), str(out)],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("via %s is defined in neither" % unknown, proc.stderr)
        self.assertFalse(out.exists())

    def test_renamed_supply_via_matches_the_reader(self):
        baseline = self.root / "original-supply-via.gds"
        self.assertEqual(self.engine("gds", self.root / "spec.json", baseline)[0], 0)
        renamed = DEF.replace("via1_2_18_18_1_1_36_36", "pg_v1")
        spec = self.spec_for("renamed-supply-via.def", renamed)
        out = self.root / "renamed-supply-via.gds"
        self.assertEqual(self.engine("gds", spec, out)[0], 0)
        self.assertEqual(out.read_bytes(), baseline.read_bytes())
        code, oracle = self.engine("oracle", spec, out)
        self.assertEqual((code, oracle["ok"]), (0, True))

    def test_reader_rejects_shortened_and_extended_power_rails(self):
        for lo, hi in ((279, 4095), (261, 4113)):
            with self.subTest(lo=lo, hi=hi):
                altered = DEF.replace("( 270 540 ) ( 4104 540 )", f"( {lo} 540 ) ( {hi} 540 )")
                path = self.root / "rail.gds"
                self.assertEqual(self.engine("gds", self.spec_for("rail.def", altered), path)[0], 0)
                code, oracle = self.engine("oracle", self.root / "spec.json", path)
                self.assertNotEqual(code, 0)
                self.assertEqual(oracle["layers"]["M1"]["unexplained_pieces"], 2)

    def test_reader_detects_metal_on_a_layer_missing_from_custom_inventory(self):
        root = self.root
        gds = root / "reader-only.gds"
        self.assertEqual(self.engine("gds", root / "spec.json", gds)[0], 0)
        altered = DEF.replace("( 4104 540 ) ;", "( 4104 540 ) + RECT M5 ( 100 100 ) ( 400 200 ) ;")
        spec = self.spec_for("reader-only.def", altered)
        # Simulate the custom parser overlooking the rectangle. The real
        # independent reader still receives the altered DEF.
        proc = subprocess.run([KLT_PY, "-I", "-c", """
import json
import sys
from unittest import mock
sys.path.insert(0, sys.argv[1])
import streamout
with open(sys.argv[2]) as f:
    parsed = streamout.load_spec(json.load(f))
with open(sys.argv[3]) as f, mock.patch.object(streamout, "load_spec", return_value=parsed):
    print("STREAMOUT_RESULT " + json.dumps(streamout.oracle_gds(json.load(f), sys.argv[4])))
""", str(REPO / "integration"), str(root / "spec.json"), str(spec), str(gds)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        lines = [line for line in proc.stdout.splitlines() if line.startswith("STREAMOUT_RESULT ")]
        self.assertEqual(len(lines), 1, proc.stdout + proc.stderr)
        oracle = json.loads(lines[0][len("STREAMOUT_RESULT "):])
        self.assertFalse(oracle["ok"])
        self.assertEqual(oracle["layers"]["M5"]["unexplained_pieces"], 1)
        self.assertEqual(oracle["layers"]["M5"]["unexplained_area"], 300 * 100 * 4 ** 2)

    def test_the_reader_comparison_rejects_a_moved_via(self):
        root = self.root
        old = "NEW M1 ( 1269 657 ) VIA12"
        self.assertEqual(DEF.count(old), 1)
        self.assertEqual(self.engine("gds", self.spec_for("moved.def", DEF.replace(old, "NEW M1 ( 1260 657 ) VIA12")), root / "moved.gds")[0], 0)
        code, oracle = self.engine("oracle", root / "spec.json", root / "moved.gds")
        self.assertEqual(code, 1)
        self.assertFalse(oracle["ok"])
        self.assertTrue(oracle["instances"]["equal"])
        self.assertEqual({l: v["unexplained_pieces"] for l, v in oracle["layers"].items() if v["unexplained_pieces"]}, {"M1": 2, "V1": 2})

    def test_the_read_back_rejects_a_dropped_wire_and_a_missing_master(self):
        root = self.root
        old = "NEW M3 ( 1125 1197 ) ( * 1467 )\n"
        self.assertEqual(DEF.count(old), 1)
        self.engine("gds", self.spec_for("dropped.def", DEF.replace(old, "")), root / "dropped.gds")
        code, checked = self.engine("check", root / "spec.json", root / "dropped.gds")
        self.assertEqual(code, 1)
        self.assertEqual([c["id"] for c in checked["checks"] if c["status"] != "pass"], ["SHAPES", "EXACT"])
        nomaster = dict(self.spec, cells={k: v for k, v in self.spec["cells"].items() if k != "OAI21x1_A7S_75t_R"})
        (root / "nomaster.json").write_text(json.dumps(nomaster), encoding="utf-8")
        proc = subprocess.run([KLT_PY, "-I", str(REPO / "integration" / "streamout.py"), "gds", str(root / "nomaster.json"), str(root / "x.gds")],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("no GDS master for component master OAI21x1_A7S_75t_R", proc.stderr)


if __name__ == "__main__":
    unittest.main()
