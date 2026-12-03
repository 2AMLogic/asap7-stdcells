"""Self-test for verification/bsimcmg_env.py and the generators that use it (offline).

    python3 -I verification/test_bsimcmg_env.py
    All self-tests at once: python3 verification/run_selftests.py
    (pnpm run check:ci).

Covers, under plain python3 with a stubbed klayout_tools (the real module
needs klt's interpreter and a layout), the shared BSIM-CMG preparation the
five SPICE generators delegate to and their dispatch through it:

- tie_pmos_well on an extracted ``N_<n>`` card and on the ``NM<n>`` card of an
  adapted CDL, with the narrow pre-consolidation pattern (``N_\\S+``, which
  silently skipped the CDL card) as the negative control, and the committed
  shipped-CDL netlist (bodies already on VDD) left byte-identical;
- subckt_pins: the named and the first-card forms, case-insensitive keywords
  and names, arbitrary whitespace, and a missing card raising the named
  error (the pre-consolidation parsers raised a bare AttributeError);
- extract_adapted's order (extract, pre_adapt on the raw text, adapt, tie)
  and write_corner_lib's one section per corner, with a missing card file as
  the negative control;
- the characterize-tt generator importing with no klt (it used to unpack
  sys.argv at import), its pure helpers against the committed 2026-11-21
  records, and its main() regenerating every committed ``*.request.json``
  byte for byte (the corner sweeps' main()s are re-run the same way by
  verification/corners/test_corners.py);
- pex_measure's named lookup, its clean exit on a missing subcircuit, its
  adaptation of the netlist klt pex hands it, and --make-lib; the bring-up
  smoke leaving the shipped cell's well untied;
- no generator but bsimcmg_env.py calling klayout_tools or keeping a copy of
  the well tie, so the drift cannot creep back.

The stubs stand in for klt: what is checked is the generators' glue around
them, never klt's own adaptation.
"""
import contextlib
import functools
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "pex"))  # -I does not add the script dir
sys.path.insert(0, str(HERE / "corners"))
sys.path.insert(0, str(HERE))
import bsimcmg_env as env  # noqa: E402
import make_requests as mr  # noqa: E402
import pex_measure as pm  # noqa: E402

CHAR_TT = HERE / "probes" / "characterize-tt"
REC = CHAR_TT / "records" / "2026-11-21"
VARIANTS = ("drawn", "nfin6", "shipped-gds", "shipped-cdl", "slew1090")
OSDI = "scratch/sim/osdi/bsimcmg.osdi"  # the records' normalized osdi_preload
GENERATORS = (
    "verification/corners/make_requests.py",
    "verification/corners/make_seq_requests.py",
    "verification/probes/characterize-tt/make_requests.py",
    "verification/pex/pex_measure.py",
    "verification/bringup/bsimcmg_smoke.py",
)

# An adapted extraction: `N_<n>` cards, one pmos body on an anonymous net.
EXTRACTED = (
    ".SUBCKT NAND2x1_A7S_75t_R A B VDD VSS Y vsubs\n"
    "N_1 _11 A VSS vsubs nmos_rvt L=0.02U NFIN=3\n"
    "N_2 Y B _11 vsubs nmos_rvt L=0.02U NFIN=3\n"
    "N_3 Y A VDD _6 pmos_rvt L=0.02U NFIN=3\n"
    "N_4 VDD B Y VDD pmos_rvt L=0.02U NFIN=3\n"
    ".ENDS NAND2x1_A7S_75t_R\n"
)
# The same floating well in an adapted CDL (synthetic: the pinned CDL ties
# its bodies), whose cards are named NM<n>, which the narrow pattern skips.
CDL_ADAPTED = (
    "* from an adapted CDL\n"
    ".SUBCKT NAND2x1_ASAP7_75t_R A B VDD VSS Y\n"
    "NM3 net16 A VSS VSS nmos_rvt L=20n NFIN=6\n"
    "NM1 Y B VDD _7 pmos_rvt L=20n NFIN=3\n"
    "NM0 Y A VDD _7 pmos_rvt L=20n NFIN=3\n"
    ".ENDS\n"
)
NARROW = r"^(N_\S+ \S+ \S+ \S+ )_\d+( pmos_rvt)"  # the pre-consolidation corners copy
# What `klt extract --deck asap7` writes for a drawn cell (M cards).
RAW = (
    "* extracted by klt extract --deck asap7\n"
    ".SUBCKT {top} A B VDD VSS Y vsubs\n"
    "M$1 \\$11 A VSS vsubs nmos_rvt L=0.02U W=0.081U NFIN=3\n"
    "M$3 Y A VDD \\$6 pmos_rvt L=0.02U W=0.081U NFIN=3\n"
    ".ENDS {top}\n"
)
# The same cell once adapted: `N_<n>` cards, the well still floating.
ADAPTED = (
    ".SUBCKT {top} A B VDD VSS Y vsubs\n"
    "N_1 _11 A VSS vsubs nmos_rvt L=0.02U NFIN=3\n"
    "N_3 Y A VDD _6 pmos_rvt L=0.02U NFIN=3\n"
    ".ENDS {top}\n"
)
TT_LIB = ".lib tt\n* TT CARDS\n.endl tt\n"
ALL_LIB = ".lib tt\n* TT CARDS\n.endl tt\n.lib ff\n* FF CARDS\n.endl ff\n.lib ss\n* SS CARDS\n.endl ss\n"


def narrow_tie(text):
    return re.sub(NARROW, r"\1VDD\2", text, flags=re.M)


@functools.cache
def char_tt():
    """The characterize-tt generator, imported by path under a name of its own
    (verification/corners/make_requests.py already holds the bare name)."""
    spec = importlib.util.spec_from_file_location("char_tt_make_requests",
                                                  CHAR_TT / "make_requests.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class StubKlt:
    """Stand-ins for the klayout_tools entry points bsimcmg_env imports.

    `install(test)` swaps the three modules into sys.modules for one test and
    puts the saved ones back in the cleanup; every call lands in `calls`.
    run_extract writes `netlist_for(top)` to its output path;
    adapt_extracted_netlist is `adapt` (identity unless a test wants the step
    visible in the text); adapt_model_cards and corner_library are fixed
    transparent stand-ins, so a written library shows exactly which card
    files were read and adapted, in what order.
    """

    def __init__(self, netlist_for, adapt=lambda text: text):
        self.netlist_for, self.adapt, self.calls = netlist_for, adapt, []

    def install(self, test):
        pkg = types.ModuleType("klayout_tools")
        pkg.asap7_bsimcmg = types.ModuleType("klayout_tools.asap7_bsimcmg")
        pkg.asap7_bsimcmg.adapt_model_cards = self.adapt_model_cards
        pkg.asap7_bsimcmg.corner_library = self.corner_library
        pkg.asap7_bsimcmg.adapt_extracted_netlist = self.adapt_extracted_netlist
        pkg.extract = types.ModuleType("klayout_tools.extract")
        pkg.extract.run_extract = self.run_extract
        for name, mod in (("klayout_tools", pkg),
                          ("klayout_tools.extract", pkg.extract),
                          ("klayout_tools.asap7_bsimcmg", pkg.asap7_bsimcmg)):
            saved = sys.modules.get(name)
            sys.modules[name] = mod
            test.addCleanup(lambda n=name, s=saved: sys.modules.__setitem__(n, s)
                            if s is not None else sys.modules.pop(n, None))
        return self

    def run_extract(self, gds, deck, output=None, top=None):
        self.calls.append(("run_extract", gds, deck, top, output))
        Path(output).write_text(self.netlist_for(top))

    def adapt_extracted_netlist(self, text):
        self.calls.append(("adapt_extracted_netlist", text))
        return self.adapt(text)

    def adapt_model_cards(self, text):
        self.calls.append(("adapt_model_cards", text))
        return text.strip().upper()

    def corner_library(self, sections):
        self.calls.append(("corner_library", dict(sections)))
        return "".join(f".lib {p}\n{t}\n.endl {p}\n" for p, t in sections.items())


class TmpDir(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def card_dir(self, *procs):
        """A hspice card directory holding `7nm_<PROC>_160803.pm` for each name."""
        d = self.tmp / "cards"
        d.mkdir(exist_ok=True)
        for p in procs:
            (d / f"7nm_{p}_160803.pm").write_text(f"* {p} cards\n")
        return d


class TiePmosWell(unittest.TestCase):
    def test_ties_the_floating_body_of_an_extracted_card(self):
        tied = env.tie_pmos_well(EXTRACTED)
        self.assertEqual(tied, EXTRACTED.replace("N_3 Y A VDD _6 pmos_rvt", "N_3 Y A VDD VDD pmos_rvt"))

    def test_ties_the_floating_body_of_an_adapted_cdl_card(self):
        tied = env.tie_pmos_well(CDL_ADAPTED)
        self.assertEqual(tied, CDL_ADAPTED.replace(" VDD _7 pmos_rvt", " VDD VDD pmos_rvt"))
        self.assertEqual(tied.count(" VDD VDD pmos_rvt"), 2)
        self.assertIn("NM3 net16 A VSS VSS nmos_rvt L=20n NFIN=6\n", tied)  # the nmos card is not touched

    def test_negative_control_the_narrow_pattern_skipped_the_cdl_card(self):
        # The corners generator's own copy saw `N_<n>` names only: on the CDL
        # card it left the well floating and said nothing, which is the drift
        # the shared module removes. On an extraction both patterns agree
        # byte for byte, so no recorded netlist changes.
        self.assertEqual(narrow_tie(CDL_ADAPTED), CDL_ADAPTED)
        self.assertEqual(narrow_tie(EXTRACTED), env.tie_pmos_well(EXTRACTED))

    def test_a_tied_body_and_a_second_pass_change_nothing(self):
        once = env.tie_pmos_well(EXTRACTED)
        self.assertEqual(env.tie_pmos_well(once), once)

    @unittest.skipUnless(REC.is_dir(), "no committed records")
    def test_committed_shipped_cdl_netlist_is_already_tied(self):
        text = (REC / "NAND2x1-shipped-cdl.osdi.spice").read_text()
        self.assertEqual(env.tie_pmos_well(text), text)


class SubcktPins(unittest.TestCase):
    CELL, CHAIN = "NAND2x1_A7S_75t_R", "NAND2x1_slow_A7S_75t_R"
    PINS = ["A", "B", "VDD", "VSS", "Y", "vsubs"]

    def test_first_card_name_and_pins(self):
        self.assertEqual(env.subckt_pins(EXTRACTED), (self.CELL, self.PINS))

    def test_named_card_among_several(self):
        # make_requests' timing control appends a chain subcircuit after the cell.
        text = EXTRACTED + f".SUBCKT {self.CHAIN} A B VDD VSS Y vsubs\nXs0 A B VDD VSS Y vsubs {self.CELL}\n.ENDS\n"
        self.assertEqual(env.subckt_pins(text, self.CHAIN.swapcase()), (self.CHAIN, self.PINS))
        self.assertEqual(env.subckt_pins(text, self.CELL), (self.CELL, self.PINS))
        self.assertEqual(env.subckt_pins(text)[0], self.CELL)  # unnamed: the first card

    def test_keyword_case_and_whitespace_do_not_matter(self):
        self.assertEqual(env.subckt_pins("  .subckt\tFoo\t A   B\n.ENDS\n"), ("Foo", ["A", "B"]))
        self.assertEqual(env.subckt_pins(".Subckt Foo A\n"), ("Foo", ["A"]))

    def test_pinless_card_gives_no_pins(self):
        # the pre-consolidation `(.*)$` parsers raised AttributeError here
        self.assertEqual(env.subckt_pins(".SUBCKT FOO\n.ENDS\n"), ("FOO", []))

    def test_missing_named_card_is_a_named_error(self):
        with self.assertRaises(env.SubcktNotFound) as caught:
            env.subckt_pins(EXTRACTED, "INVx1_A7S_75t_R")
        self.assertIn("INVx1_A7S_75t_R", str(caught.exception))
        self.assertIsInstance(caught.exception, LookupError)
        self.assertNotIsInstance(caught.exception, AttributeError)  # what the regex parsers raised

    def test_no_card_at_all_is_an_error(self):
        with self.assertRaisesRegex(env.SubcktNotFound, "no .SUBCKT in the netlist"):
            env.subckt_pins("* nothing here\n")

    @unittest.skipUnless(REC.is_dir(), "no committed records")
    def test_every_committed_probe_netlist_binds_its_recorded_subcircuit(self):
        for v in VARIANTS:
            name, pins = env.subckt_pins((REC / f"NAND2x1-{v}.osdi.spice").read_text())
            cell = json.loads((REC / f"NAND2x1-{v}.request.json").read_text())["cell"]
            self.assertEqual((name, "vsubs" in pins),
                             (cell["subckt"], "bulk_gnd" in cell["power_pins"]), v)


class ExtractAdapted(TmpDir):
    TOP = "INVx1_A7S_75t_R"

    def test_extract_pre_adapt_adapt_tie_in_that_order(self):
        raw = RAW.format(top=self.TOP)
        klt = StubKlt(lambda top: raw, adapt=lambda text: "[adapted]\n" + text).install(self)
        seen = []

        def merge(text):  # stands in for the probe's merge_vdd_terminals
            seen.append(text)
            return text.replace("VDD$1", "VDD")

        gds, raw_out = self.tmp / f"{self.TOP}.gds", self.tmp / "INVx1.spice"
        got = env.extract_adapted(gds, self.TOP, raw_out, pre_adapt=merge)
        self.assertEqual(klt.calls[0], ("run_extract", str(gds), "asap7", self.TOP, str(raw_out)))
        self.assertEqual(raw_out.read_text(), raw)  # the raw extract is kept, as the records do
        self.assertEqual(seen, [raw])  # pre_adapt saw the raw text
        self.assertEqual(klt.calls[1], ("adapt_extracted_netlist", merge(raw)))  # the adapter, its result
        self.assertEqual(got, env.tie_pmos_well("[adapted]\n" + merge(raw)))

    def test_no_pre_adapt_and_the_well_tied_by_default(self):
        klt = StubKlt(lambda top: ADAPTED.format(top=top)).install(self)
        got = env.extract_adapted("x.gds", "X", self.tmp / "x.spice")
        self.assertEqual(got, ADAPTED.format(top="X").replace("VDD _6 pmos_rvt", "VDD VDD pmos_rvt"))
        self.assertEqual([c[0] for c in klt.calls], ["run_extract", "adapt_extracted_netlist"])

    def test_tie_well_false_leaves_the_body_floating(self):
        StubKlt(lambda top: ADAPTED.format(top=top)).install(self)
        got = env.extract_adapted("x.gds", "X", self.tmp / "x.spice", tie_well=False)
        self.assertEqual(got, ADAPTED.format(top="X"))


class WriteCornerLib(TmpDir):
    def setUp(self):
        super().setUp()
        self.cards = self.card_dir("TT", "FF", "SS")
        self.out = self.tmp / "asap7_bsimcmg.lib"

    def cards_of(self, *procs):
        return {p.lower(): self.cards / f"7nm_{p}_160803.pm" for p in procs}

    def test_one_section_per_corner_in_map_order(self):
        klt = StubKlt(None).install(self)
        env.write_corner_lib(self.cards_of("TT", "FF", "SS"), self.out)
        self.assertEqual(self.out.read_text(), ALL_LIB)
        self.assertEqual([c[0] for c in klt.calls], ["adapt_model_cards"] * 3 + ["corner_library"])
        self.assertEqual(klt.calls[-1][1], {p: f"* {p.upper()} CARDS" for p in ("tt", "ff", "ss")})

    def test_single_corner(self):
        StubKlt(None).install(self)
        env.write_corner_lib(self.cards_of("TT"), self.out)
        self.assertEqual(self.out.read_text(), TT_LIB)

    def test_negative_control_a_missing_card_file_writes_no_library(self):
        klt = StubKlt(None).install(self)
        cards = self.cards_of("TT", "SS")
        cards["ss"].unlink()
        with self.assertRaises(FileNotFoundError):
            env.write_corner_lib(cards, self.out)
        self.assertFalse(self.out.exists())
        self.assertNotIn("corner_library", [c[0] for c in klt.calls])


class SharedModuleIsTheOnlyHome(unittest.TestCase):
    def test_no_generator_keeps_a_copy_of_the_shared_steps(self):
        # test_sim_env's guard for the shell drivers, for the Python ones: a
        # copy that creeps back into a generator can drift again, so the klt
        # calls and the well tie live in bsimcmg_env.py alone.
        for rel in GENERATORS:
            text = (HERE.parent / rel).read_text()
            for token in ("import klayout_tools", "from klayout_tools", "adapt_model_cards",
                          "adapt_extracted_netlist", "corner_library", "run_extract",
                          "def tie_pmos_well"):
                self.assertNotIn(token, text, rel)


class CornerSweeps(TmpDir):
    def test_both_halves_get_the_three_corner_library(self):
        work = self.tmp / "run"
        work.mkdir()
        StubKlt(None).install(self)
        mr.write_model_lib(self.card_dir(*(p.upper() for p, _, _ in mr.CORNERS)), work)
        self.assertEqual((work / "asap7_bsimcmg.lib").read_text(), ALL_LIB)


class CharTt(unittest.TestCase):
    def test_module_imports_with_no_klt_and_does_not_dispatch(self):
        # Start without the helper imported above, PYTHONPATH or site packages.
        result = subprocess.run(
            [sys.executable, "-I", "-S", "-c",
             "import runpy, sys\n"
             "module = runpy.run_path(sys.argv[1])\n"
             "assert callable(module['main'])\n"
             "assert 'klayout_tools' not in sys.modules\n",
             str(CHAR_TT / "make_requests.py")],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_merge_vdd_terminals_keeps_every_distinct_pin(self):
        merged = char_tt().merge_vdd_terminals(
            ".SUBCKT X A VDD VDD$1 VSS Y\nM$1 A B VDD$1 VSS pmos_rvt\n")
        self.assertEqual(merged, ".SUBCKT X A VDD VSS Y\nM$1 A B VDD VSS pmos_rvt\n")

    @unittest.skipUnless(REC.is_dir(), "no committed records")
    def test_merge_vdd_terminals_on_the_committed_shipped_extract(self):
        raw = (REC / "NAND2x1-shipped-gds.extract.spice").read_text()
        merged = char_tt().merge_vdd_terminals(raw)
        self.assertIn(".SUBCKT NAND2x1_ASAP7_75t_R A B VDD VSS Y vsubs\n", merged)
        self.assertIn("M$3 VDD A Y VDD pmos_rvt", merged)
        self.assertNotIn("VDD$", merged)
        self.assertEqual(char_tt().merge_vdd_terminals(merged), merged)  # idempotent

    @unittest.skipUnless(REC.is_dir(), "no committed records")
    def test_widen_nmos_reproduces_the_committed_nfin6_netlist(self):
        self.assertEqual(char_tt().widen_nmos((REC / "NAND2x1-drawn.osdi.spice").read_text()),
                         (REC / "NAND2x1-nfin6.osdi.spice").read_text())

    @unittest.skipUnless(REC.is_dir(), "no committed records")
    def test_cdl_block_finds_the_pinned_subcircuit_only(self):
        block = (REC / "NAND2x1-shipped-cdl.cdl.txt").read_text()
        other = ".SUBCKT OTHER A VDD VSS Y\nMM0 A VDD VSS VSS nmos_rvt\n.ENDS\n"
        self.assertEqual(char_tt().cdl_block(other + block + "\n" + other), block)
        with self.assertRaises(SystemExit):
            char_tt().cdl_block(other)  # negative control: not in the CDL


class CharTtMain(TmpDir):
    def netlist_for(self, top):
        # The shipped layout's two VDD terminals reach the raw extract as VDD and VDD$1.
        vdd = "VDD VDD$1" if top == char_tt().SUBCKT else "VDD"
        return (f".SUBCKT {top} A B {vdd} VSS Y vsubs\n"
                "N_1 _11 A VSS vsubs nmos_rvt L=0.02U NFIN=3\n"
                "N_3 Y A VDD _6 pmos_rvt L=0.02U NFIN=3\n"
                f".ENDS {top}\n")

    def run_main(self, cdl_text):
        """Run the generator under the stub; return the work dir."""
        StubKlt(self.netlist_for).install(self)
        cdl = self.tmp / "pdk/asap7/libs/asap7sc7p5t_rvt/netlist/asap7sc7p5t_28_R.cdl"
        cdl.parent.mkdir(parents=True)
        cdl.write_text(cdl_text)
        pm_card = self.tmp / "7nm_TT_160803.pm"
        pm_card.write_text("* tt cards\n")
        work = self.tmp / "run"
        argv = [str(self.tmp / "layout"), str(self.tmp / "pdk"), str(self.tmp / "shipped.gds"),
                str(pm_card), OSDI, str(work)]
        with contextlib.redirect_stdout(io.StringIO()):
            char_tt().main(argv)
        return work

    @unittest.skipUnless(REC.is_dir(), "no committed records")
    def test_main_regenerates_every_committed_request_byte_for_byte(self):
        block = (REC / "NAND2x1-shipped-cdl.cdl.txt").read_text()
        work = self.run_main(".SUBCKT OTHER A VDD VSS Y\n.ENDS\n" + block)
        for v in VARIANTS:
            with self.subTest(variant=v):
                self.assertEqual((work / v / "NAND2x1.request.json").read_text(),
                                 (REC / f"NAND2x1-{v}.request.json").read_text())
                self.assertEqual((work / v / "asap7_bsimcmg.lib").read_text(), TT_LIB)
        self.assertEqual((work / "NAND2x1-shipped-cdl.cdl.txt").read_text(), block)

    def test_main_ties_the_extracted_wells_and_merges_the_shipped_vdd(self):
        work = self.run_main(".SUBCKT NAND2x1_ASAP7_75t_R A B VDD VSS Y\n"
                             "NM3 net16 A VSS VSS nmos_rvt L=20n NFIN=6\n.ENDS\n")
        osdi = {v: (work / v / "NAND2x1.osdi.spice").read_text() for v in VARIANTS}
        for v in ("drawn", "shipped-gds"):
            self.assertIn("N_3 Y A VDD VDD pmos_rvt", osdi[v], v)
            self.assertNotIn("_6", osdi[v], v)
        self.assertNotIn("VDD$1", osdi["shipped-gds"])
        self.assertEqual(osdi["nfin6"], osdi["drawn"].replace("nmos_rvt L=0.02U NFIN=3",
                                                               "nmos_rvt L=0.02U NFIN=6"))
        self.assertEqual(osdi["slew1090"], osdi["drawn"])
        self.assertNotIn("VDD VDD pmos_rvt", osdi["shipped-cdl"])  # adapted only: no tie to do
        # the raw extracts stay where the records keep them
        self.assertEqual((work / "NAND2x1-drawn.extract.spice").read_text(),
                         self.netlist_for(char_tt().OUR))
        self.assertEqual((work / "NAND2x1-shipped-gds.extract.spice").read_text(),
                         self.netlist_for(char_tt().SUBCKT))


class Pex(unittest.TestCase):
    def test_subckt_pins_finds_the_cell_by_name(self):
        self.assertEqual(pm.subckt_pins(EXTRACTED, "NAND2x1"),
                         ["A", "B", "VDD", "VSS", "Y", "vsubs"])
        self.assertEqual(pm.subckt_pins(".SUBCKT OTHER A\n" + EXTRACTED, "NAND2x1"),
                         ["A", "B", "VDD", "VSS", "Y", "vsubs"])

    def test_subckt_pins_missing_cell_exits_cleanly(self):
        with self.assertRaises(SystemExit) as caught:
            pm.subckt_pins(EXTRACTED, "INVx1")
        self.assertEqual(str(caught.exception),
                         "pex_measure: no .SUBCKT INVx1_A7S_75t_R in the netlist")

    def test_measure_adapts_the_netlist_klt_pex_hands_it(self):
        # measure() used to reach klayout_tools through a name main() injected
        # into globals(): undefined unless main() had run (ruff F821).
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        StubKlt(None, adapt=lambda text: "[adapted]\n" + text).install(self)
        netlist = tmp / "tied.spice"
        netlist.write_text(EXTRACTED)
        seen = {}

        def fake_sim(workdir, cell, plan, dut_file, pins, lib, osdi, backend):
            seen["dut"] = Path(dut_file).read_text()
            shutil.rmtree(workdir)  # measure()'s own mkdtemp
            return None, "stubbed klt sim"

        saved = pm.run_sim
        pm.run_sim = fake_sim
        self.addCleanup(setattr, pm, "run_sim", saved)
        doc = pm.measure("NAND2x1", str(netlist), "lib", "osdi", "local")
        self.assertEqual(seen["dut"], "[adapted]\n" + EXTRACTED)
        self.assertEqual(doc["corners"][0]["corner_id"], pm.CORNER_ID)

    def test_make_lib_writes_the_tt_library(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        card = tmp / "7nm_TT_160803.pm"
        card.write_text("* tt cards\n")
        out = tmp / "asap7_bsimcmg.lib"
        StubKlt(None).install(self)
        self.assertEqual(pm.main(["--make-lib", str(card), str(out)]), 0)
        self.assertEqual(out.read_text(), TT_LIB)

    def test_list_still_works(self):
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            self.assertEqual(pm.main(["--list"]), 0)
        self.assertEqual(buf.getvalue().split(), pm.CELLS)


class Smoke(unittest.TestCase):
    def test_bringup_smoke_leaves_the_shipped_well_untied(self):
        # bsimcmg_smoke.py is a flat script, so it runs as a subprocess with a
        # stand-in klayout_tools first on PYTHONPATH. The recorded bring-up run
        # (spec/bringup.md) simulated the shipped INVx1 as extracted: the
        # adaptation happens, the well tie must not.
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        pkg = tmp / "stub" / "klayout_tools"
        pkg.mkdir(parents=True)
        (pkg / "__init__.py").write_text("from . import asap7_bsimcmg, extract\n")
        top = "INVx1_ASAP7_75t_R"
        raw = RAW.format(top=top)
        adapted = ADAPTED.format(top=top)
        (pkg / "asap7_bsimcmg.py").write_text(
            "def adapt_model_cards(text):\n    return text.strip().upper()\n"
            "def corner_library(sections):\n"
            "    return ''.join(f'.lib {p}\\n{t}\\n.endl {p}\\n' for p, t in sections.items())\n"
            f"def adapt_extracted_netlist(text):\n    return {adapted!r}\n")
        (pkg / "extract.py").write_text(
            "from pathlib import Path\n"
            f"RAW = {raw!r}\n"
            "def run_extract(path, deck, output=None, top=None):\n"
            "    Path(output).write_text(RAW)\n")
        card, work = tmp / "7nm_TT_160803.pm", tmp / "simrun"
        card.write_text("* tt cards\n")
        e = dict(os.environ, PYTHONPATH=str(tmp / "stub"))
        p = subprocess.run([sys.executable, str(HERE / "bringup" / "bsimcmg_smoke.py"),
                            str(tmp / "inv.gds"), str(card), "module.osdi", str(work)],
                           capture_output=True, text=True, env=e)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual((work / "inv.spice").read_text(), raw)
        self.assertEqual((work / "inv.osdi.spice").read_text(), adapted)
        self.assertEqual((work / "asap7_bsimcmg.lib").read_text(), TT_LIB)
        req = json.loads((work / "req.json").read_text())
        self.assertEqual((req["netlist"], req["models"]["lib"], req["corners"]["process"]),
                         ("body.spice", "asap7_bsimcmg.lib", ["tt"]))
        self.assertIn(str(work / "inv.osdi.spice"), (work / "body.spice").read_text())


if __name__ == "__main__":
    unittest.main()
