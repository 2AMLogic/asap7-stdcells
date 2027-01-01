"""Self-test for the characterization generator: runs without klt, ngspice or the PDK.

    python3 verification/characterization/test_characterization.py

All self-tests at once: python3 verification/run_selftests.py
(pnpm run check:ci).

Covers the envelope pass/fail logic, including the negative controls: a removed
record, an edited record (hash drift), a record present with failing rows, and a
disabled pin check, each of which must turn the envelope to `fail`.
"""
import itertools
import json
import shutil
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(REPO / "design"))
sys.path.insert(0, str(HERE))
import gds_bbox  # noqa: E402
import generate as g  # noqa: E402
import liberty_common as lc  # noqa: E402
import power  # noqa: E402
import run_power  # noqa: E402

INPUTS = json.loads((HERE / "inputs.json").read_text())


def scratch(test):
    tmp = tempfile.TemporaryDirectory()
    test.addCleanup(tmp.cleanup)
    d = Path(tmp.name)
    for p in g.input_paths(INPUTS):
        (d / p).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(REPO / p, d / p)
    return d


def status(root, inputs=INPUTS):
    r = g.build(root, inputs)
    return g.envelope(r, g.report(r), g.sha(HERE / 'inputs.json'))["status"], r["problems"]


class EnvelopeLogic(unittest.TestCase):
    def test_committed_records_pass(self):
        inventory = json.loads((REPO / "verification/cells.json").read_text())
        self.assertEqual(set(g.CELLS), {c["name"].removesuffix("_A7S_75t_R")
                                      for c in inventory["cells"] if c["cdl"] and c["source"] == "drawn" and c["name"].endswith("_A7S_75t_R")})
        st, problems = status(REPO)
        self.assertEqual((st, problems), ("pass", []))

    def test_substituted_filler_boundary_fails_on_hash_drift(self):
        d = scratch(self)
        _, original = status(d)

        filler1 = "layout/FILLER1_A7S_75t_R.gds"
        filler2 = (d / "layout/FILLER2_A7S_75t_R.gds").read_bytes()
        (d / filler1).write_bytes(
            filler2.replace(b"FILLER2_A7S_75t_R", b"FILLER1_A7S_75t_R")
        )
        st, problems = status(d)
        self.assertEqual(st, "fail")
        added = [p for p in problems if p not in original]
        self.assertEqual(len(added), 1)
        self.assertTrue(added[0].startswith(f"{filler1}: hash drift"), added)

    def test_removed_record_fails(self):
        d = scratch(self)
        (d / g.SEQ_SUM).unlink()
        st, problems = status(d)
        self.assertEqual(st, "fail")
        self.assertTrue(any("record missing" in p for p in problems))

    def test_repinning_a_mapping_preserves_corner_provenance(self):
        d = scratch(self)
        inputs = d / "inputs.json"
        shutil.copy(HERE / "inputs.json", inputs)
        (d / g.HIST).write_text((d / g.HIST).read_text() + "\n")
        g.pin(d, inputs)
        repinned = json.loads(inputs.read_text())
        self.assertEqual(repinned["corner_record_commits"], INPUTS["corner_record_commits"])
        self.assertNotEqual(repinned["pins"][g.HIST], INPUTS["pins"][g.HIST])

    def test_edited_record_fails_on_hash_drift(self):
        d = scratch(self)
        p = d / "verification/pex/records/2026-12-25/INVx1/tied.json"
        p.write_text(p.read_text() + "\n")
        st, problems = status(d)
        self.assertEqual(st, "fail")
        self.assertTrue(any("hash drift" in x for x in problems))

    def test_failing_rows_fail_even_when_repinned(self):
        d = scratch(self)
        p = d / g.COMB_SUM
        j = json.loads(p.read_text())
        j["cells"]["NAND2x1"]["status"] = "fail"
        j["cells"]["NAND2x1"]["corners"][0]["status"] = "fail"
        j["all_cells_pass"] = False
        p.write_text(json.dumps(j))
        inputs = json.loads(json.dumps(INPUTS))
        inputs["pins"][g.COMB_SUM] = g.sha(p)  # re-pinned: only the content check can catch it
        r = g.build(d, inputs)
        self.assertTrue(any("NAND2x1 status fail" in problem for problem in r["problems"]))
        self.assertEqual(g.envelope(r, g.report(r), g.sha(HERE / 'inputs.json'))["status"], "fail")

    def test_unflagged_negative_control_fails(self):
        d = scratch(self)
        p = d / g.SEQ_SUM
        j = json.loads(p.read_text())
        j["negative_controls"]["DHLx1_negctl"]["flagged_at_all_corners"] = False
        p.write_text(json.dumps(j))
        inputs = json.loads(json.dumps(INPUTS))
        inputs["pins"][g.SEQ_SUM] = g.sha(p)
        r = g.build(d, inputs)
        self.assertTrue(any("negative control" in x for x in r["problems"]))

    def test_rebuild_is_deterministic_and_matches_committed(self):
        r = g.build(REPO, INPUTS)
        text = g.report(r)
        self.assertEqual(text, (HERE / "REPORT.md").read_text())
        self.assertEqual(json.dumps(g.envelope(r, text, g.sha(HERE / 'inputs.json')), indent=1) + "\n",
                         (REPO / "manifests/t1-item8.envelope.json").read_text())

    def test_report_has_power_results_and_model_caveats(self):
        text = (HERE / "REPORT.md").read_text()
        self.assertNotIn("not measured", text)
        for must in ("predictive", "no silicon", "timing closure", "adapted", "BSIM-CMG",
                     "Leakage by state (pW)", "Dynamic energy by transition (fJ)", "no input transition"):
            self.assertIn(must, text)
        self.assertEqual(text.count("| caught |"), 3)
        for c in ("TIEHIx1", "TIELOx1"):
            self.assertRegex(text, rf"\| {c} \| `[0-9a-f]+` .*\| n/a \| n/a \| n/a \|")


class PowerEvidence(unittest.TestCase):
    def test_states_and_arcs_match_logic_and_nominal_requests(self):
        self.assertEqual(set(g.CELLS), set(power.CELLS))
        count = states = arcs = 0
        for cell in g.CELLS:
            vectors, transitions = power.cases(cell)
            if cell in power.mr.CELLS:
                pins, _, fn = power.mr.CELLS[cell]
                if not pins:
                    self.assertEqual((len(vectors), len(transitions)), (1, 0))
                    continue
                count += 1
                states += len(vectors)
                arcs += len(transitions)
                inputs = list(itertools.product((0, 1), repeat=len(pins)))
                truth = {bits: fn(dict(zip(pins, bits))) for bits in inputs}
                self.assertEqual({tuple(s.inputs.values()): s.level for s in vectors}, truth)
                edges = {(a, b) for a in inputs for b in inputs
                         if sum(x != y for x, y in zip(a, b)) == 1 and truth[a] != truth[b]}
                self.assertEqual({(tuple(a.inputs.values()), tuple(b.inputs.values()))
                                  for a, b in transitions.values()}, edges)
            else:
                self.assertEqual(len(vectors), {"DHLx1": 6, "DFFHQNx1": 8, "SDFHQNx1": 32}[cell])
                for s in vectors:
                    self.assertIn("CLK", s.inputs)
                    self.assertEqual(s.level, s.stored if cell == "DHLx1" else 1 - s.stored)
            reports = {"": cell} if cell != g.SCAN else {
                "D/": cell, "SI/": cell + "_si", "SE/": cell + "_se"}
            expected = {}
            for prefix, tag in reports.items():
                path = (REPO / power.timing_report(cell)).with_name(f"{tag}.request.json")
                for m in json.loads(path.read_text())["measurements"]:
                    if m["name"].startswith("tpd_"):
                        expected[prefix + m["name"]] = int("RISE=1" in m["spice"].split("TARG")[1])
            self.assertEqual({k: b.level for k, (a, b) in transitions.items() if a.level != b.level},
                             expected, cell)
        self.assertEqual((count, states, arcs), (20, 108, 132))

    def test_scan_pin_preparation_and_capture_are_separate(self):
        for arc, (start, end) in power.cases(g.SCAN)[1].items():
            pin = arc.split("/")[0]
            steps, edge = run_power.vectors(start, end, arc)
            initial = steps[0][1]
            prepared = steps[-2][1]
            self.assertEqual(steps[-1], (edge, dict(prepared, CLK=1)))
            self.assertEqual(prepared["CLK"], 0)
            self.assertNotEqual(initial[pin], prepared[pin])
            for pins, bit in ((initial, start.stored), (prepared, end.stored)):
                self.assertEqual(pins["SI"] if pins["SE"] else pins["D"], bit)
                if pin == "SE":
                    self.assertEqual((pins["D"], pins["SI"]), (1, 0))
                else:
                    self.assertEqual(pins["SE"], int(pin == "SI"))
                    self.assertNotEqual(pins["D"], pins["SI"])

    def test_signed_supply_charge_and_leakage_subtraction(self):
        # 1 fC delivered at 0.7 V, less 5 ps at 1 nW and 245 ps at 2 nW.
        self.assertAlmostEqual(power.energy_fj(0.7, -1, 1000, 2000), 0.699505)
        self.assertAlmostEqual(power.energy_fj(0.7, 1, 1000, 2000), -0.700495)

    def test_switching_crosscheck_changes_only_the_maximum_step(self):
        for cell, key, edge in (("XNOR2x1", "tpd_003", 500), (g.SCAN, "SE/tpd_cq_2", 1250)):
            with self.subTest(cell=cell):
                start, end = power.cases(cell)[1][key]
                ports = [*start.inputs, "VDD", "VSS", start.output, "vsubs"]
                leakage = {start.label(): {"leakage_pw": 1000}, end.label(): {"leakage_pw": 2000}}
                readings = [{"vstart": 0.7 * start.level, "vend": 0.7 * end.level, "charge": q}
                            for q in (1e-15, 1.001e-15)]
                with unittest.mock.patch.object(run_power, "simulate", side_effect=readings) as sim:
                    arc = run_power.measure_switching(None, cell, ports, "tt", key, (start, end), leakage)
                first, second = sim.call_args_list
                self.assertNotEqual(first.args[1], second.args[1])
                primary, check = first.args[2], second.args[2]
                stop = edge + 250
                self.assertIn(f".tran 0.5p {stop}p 0 0.03125p\n", primary)
                self.assertIn(f"charge integ i(vsup) from={edge}p to={stop}p", primary)
                self.assertEqual(check, primary.replace("0.03125p", "0.0625p"))
                self.assertEqual((arc["max_step_ps"], arc["crosscheck"]["max_step_ps"]), (0.03125, 0.0625))
                self.assertAlmostEqual(arc["energy_fj"], -0.700495)
                self.assertAlmostEqual(arc["crosscheck"]["energy_fj"], -0.701195)

    def test_repinning_coarse_xnor_charge_and_matching_energy_fails(self):
        # A=0, B rising. Drawn and returned charge nearly cancel. Compare
        # to a third solve at 0.0125 ps, then restore the 0.5 ps charge.
        d = scratch(self)
        for process, fine_fj, coarse_fc in (
            ("tt", -0.016559288377, 0.02692097049717),
            ("ff", -0.030894923653, 0.03863758770993),
            ("ss", -0.008435983834, 0.01312364512861),
        ):
            with self.subTest(process=process):
                path = power.RECORDS[process]
                record = json.loads((REPO / path).read_text())
                cell = record["cells"]["XNOR2x1"]
                arc = cell["arcs"]["tpd_003"]
                self.assertAlmostEqual(arc["energy_fj"], fine_fj, delta=0.01 * abs(fine_fj))
                before = cell["states"][arc["from"]]["leakage_pw"]
                after = cell["states"][arc["to"]]["leakage_pw"]
                arc.update(charge_fc=coarse_fc,
                           energy_fj=power.energy_fj(record["vdd_v"], coarse_fc, before, after))
                (d / path).write_text(json.dumps(record))
                inputs = json.loads((HERE / "inputs.json").read_text())
                inputs["pins"][path] = g.sha(d / path)
                st, errors = status(d, inputs)
                self.assertEqual(st, "fail")
                self.assertTrue(any("energy disagrees across timesteps for tpd_003" in e
                                    for e in errors), errors)
                shutil.copy(REPO / path, d / path)

    def test_fault_only_adds_the_supply_shunt(self):
        state = power.cases("INVx1")[0][0]
        args = ("INVx1", ["A", "VDD", "VSS", "Y", "vsubs"], "tt", state)
        nominal = run_power.deck(*args)
        fault = run_power.deck(*args, fault=True)
        self.assertEqual(fault.replace("Rfault vdd vss 1000000\n", ""), nominal)
        self.assertNotEqual(fault, nominal)

    def test_only_leakage_moves_the_voltage_reference_to_vdd(self):
        start, end = power.cases("INVx1")[0]
        ports = ["A", "VDD", "VSS", "Y", "vsubs"]
        idle = run_power.deck("INVx1", ports, "tt", start)
        for line in ("Vsup vdd 0 0", "Vref 0 vss 0.7", "VA in_A vss 0.0",
                     "Xdut in_A vdd vss out vss INVx1_A7S_75t_R", "Cload out vss 1.44e-15",
                     ".tran 0.5p 2u 0 1n", ".meas tran idle avg i(vsup) from=1.5u to=2u"):
            self.assertIn(line, idle.splitlines())
        self.assertIn("gmin=1e-15", idle)
        switching = run_power.deck("INVx1", ports, "tt", start, end)
        self.assertIn("Vsup vdd 0 0.7", switching)
        self.assertIn("Xdut in_A vdd 0 out 0 INVx1_A7S_75t_R", switching)
        self.assertIn("Cload out 0 1.44e-15", switching)
        self.assertIn(".meas tran charge integ i(vsup)", switching)
        self.assertNotIn("Vref", switching)

    def test_operating_point_fallback_invalidates_complete_measurements(self):
        deck = ".meas tran idle avg i(vsup) from=1.5u to=2u\n"
        result = "Initial Transient Solution\nidle = -4.817780312210e-12\n"
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "case.log"
            log.write_text("Warning: singular matrix\nNote: Dynamic gmin stepping completed\n" + result)
            self.assertEqual(run_power.read_measurements(log, deck), {"idle": -4.817780312210e-12})
            for message in ("Note: Starting source stepping", "Note: Source stepping completed",
                            "Note: Transient op started", "Note: Transient op finished successfully"):
                with self.subTest(message=message):
                    log.write_text(message + "\n" + result)
                    with self.assertRaisesRegex(ValueError, "operating point fallback"):
                        run_power.read_measurements(log, deck)

    def test_off_stack_uses_late_windows_at_two_timesteps_and_tolerances(self):
        state = power.cases("NOR3x1")[0][-1]
        ports = ["A", "B", "C", "VDD", "VSS", "Y", "vsubs"]
        readings = {"prior": -2.4e-12, "idle": -2.4e-12, "vstart": -0.77}
        with unittest.mock.patch.object(run_power, "simulate", return_value=readings) as simulate:
            sample = run_power.measure_leakage(None, "stack", "NOR3x1", ports, "ff", state)
        first, second = simulate.call_args_list
        self.assertIn("abstol=1e-13", first.args[2])
        self.assertIn("abstol=8e-14", second.args[2])
        for call, step, result in ((first, 1, sample), (second, 0.25, sample["crosscheck"])):
            text = call.args[2]
            self.assertIn("Vref 0 vss PWL(0 0 10p 0.77)", text)
            for pin in state.inputs:
                self.assertIn(f"V{pin} in_{pin} vss PWL(0 0 10p 0.77)", text)
            self.assertIn(f".tran 0.5p 6u 0 {step}n", text)
            self.assertIn("prior avg i(vsup) from=5u to=5.5u", text)
            self.assertIn("idle avg i(vsup) from=5.5u to=6u", text)
            self.assertIn("vstart find v(out) at=5999n", text)
            self.assertEqual((result["max_step_ns"], result["stop_us"]), (step, 6))
            self.assertEqual(result["output_v"], 0)
            self.assertAlmostEqual(result["leakage_pw"], 0.77 * 2.4)

    def test_sub_picowatt_leakage_requires_relative_agreement_and_resolved_current(self):
        state = power.cases("TIEHIx1")[0][0]
        # The old FF averages passed the 0.1 pW allowance despite a 2.7% drift.
        settings = power.leakage_settings("TIEHIx1", state)
        sample = {**settings, "output_v": 0.77, "prior_pw": 0.406643, "leakage_pw": 0.418005}
        with self.assertRaisesRegex(ValueError, "unsettled"):
            power.check_sample(sample, state, 0.77, settings)
        # Matching averages alone cannot resolve a current below 10 times abstol.
        sample.update(prior_pw=0.06, leakage_pw=0.06)
        with self.assertRaisesRegex(ValueError, "current tolerance"):
            power.check_sample(sample, state, 0.77, settings)

    def test_isolated_node_cannot_pass_on_two_identical_nonphysical_solves(self):
        cell = "NOR3x1"
        state = power.cases(cell)[0][3]  # A=B=1, C=0 isolates the first shared node.
        ports = ["A", "B", "C", "VDD", "VSS", "Y", "vsubs"]
        text = run_power.deck(cell, ports, "ff", state)
        self.assertIn("Vref 0 vss PWL(0 0 10p 0.77)", text)
        self.assertIn("VC in_C vss 0.0", text)
        self.assertIn("idle avg i(vsup) from=5.5u to=6u", text)
        d = scratch(self)
        path = power.RECORDS["ff"]
        record = json.loads((d / path).read_text())
        sample = record["cells"][cell]["states"][state.label()]
        # Both static starts gave -7440 A at Vsup, with a valid low output.
        for solve in (sample, sample["crosscheck"]):
            solve.update(leakage_pw=5.72897908805145e15, prior_pw=5.72897908805145e15)
        (d / path).write_text(json.dumps(record))
        inputs = json.loads((HERE / "inputs.json").read_text())
        inputs["pins"][path] = g.sha(d / path)
        st, errors = status(d, inputs)
        self.assertEqual(st, "fail")
        self.assertTrue(any("exceeds power screen" in e for e in errors), errors)

    def test_repinning_old_leakage_fails_despite_adjacent_window_agreement(self):
        d = scratch(self)
        old_readings = [
            ("ff", "NOR3x1", "A=1 B=1 C=1 Y=0", 3.67745792211028, 3.7096908404017),
            ("tt", "NOR3x1", "A=1 B=1 C=1 Y=0", 8.599496723223, 8.599918129159),
            ("ff", "NAND3x1", "A=0 B=0 C=0 Y=1", 34.8478878379863, 34.86735958762981),
            # At 1484da3b both tolerances shared the same timestep error.
            ("tt", "TIEHIx1", "H=1", 0.55961719337797, 0.56002301979848),
            ("ff", "TIEHIx1", "H=1", 0.40059117902149505, 0.400216249552812),
            ("ss", "TIEHIx1", "H=1", 0.86234314278546, 0.86159059620165),
            ("ff", "NOR3x1", "A=1 B=1 C=1 Y=0", 1.83926223660256, 1.85411049127227),
        ]
        for process, cell, state, prior, leakage in old_readings:
            with self.subTest(process=process, cell=cell):
                self.assertTrue(power.settled(leakage, prior))
                path = power.RECORDS[process]
                record = json.loads((REPO / path).read_text())
                sample = record["cells"][cell]["states"][state]
                sample.update(prior_pw=prior, leakage_pw=leakage)
                (d / path).write_text(json.dumps(record))
                inputs = json.loads((HERE / "inputs.json").read_text())
                inputs["pins"][path] = g.sha(d / path)
                st, errors = status(d, inputs)
                self.assertEqual(st, "fail")
                self.assertTrue(any("leakage disagrees across timesteps" in e for e in errors), errors)
                shutil.copy(REPO / path, d / path)

    def test_missing_drifted_or_unpinned_power_record_fails(self):
        d = scratch(self)
        path = power.RECORDS["tt"]
        inputs = json.loads((HERE / "inputs.json").read_text())
        del inputs["pins"][path]
        self.assertEqual(status(d, inputs)[0], "fail")
        (d / path).write_text((d / path).read_text() + "\n")
        self.assertEqual(status(d)[0], "fail")
        (d / path).unlink()
        self.assertEqual(status(d)[0], "fail")

    def test_repinning_cannot_hide_invalid_power_evidence(self):
        d = scratch(self)

        def tie(r):
            return r["cells"]["TIELOx1"]["states"]["L=0"]

        def arc(r):
            return r["cells"]["INVx1"]["arcs"]["tpd_001"]

        mutations = {
            "missing cell": lambda r: r["cells"].pop("INVx4"),
            "tie leakage": lambda r: r["cells"]["TIEHIx1"]["states"].clear(),
            "missing arc": lambda r: r["cells"]["XOR2x1"]["arcs"].popitem(),
            "scan direction": lambda r: r["cells"][g.SCAN]["arcs"].pop("SE/tpd_cq_2"),
            "latch arc": lambda r: r["cells"]["DHLx1"]["arcs"]["tpd_dq_1"].update(to="wrong"),
            "invalid number": lambda r: r["cells"]["INVx1"]["states"]["A=1 Y=0"].update(leakage_pw=False),
            "nonfinite leakage": lambda r: tie(r).update(leakage_pw=float("nan")),
            "unsettled": lambda r: tie(r).update(prior_pw=400),
            "missing crosscheck": lambda r: tie(r).pop("crosscheck"),
            "high current unchecked": lambda r: r["cells"]["INVx4"]["states"]["A=0 Y=1"].pop("crosscheck"),
            "old voltage reference": lambda r: r.update(leakage_reference="VSS"),
            "wrong gmin": lambda r: r.update(leakage_gmin_s=1e-12),
            "same timestep": lambda r: tie(r)["crosscheck"].update(max_step_ns=tie(r)["max_step_ns"]),
            "early stack": lambda r: r["cells"]["NOR3x1"]["states"]["A=1 B=1 C=1 Y=0"].update(stop_us=2),
            "early stack check": lambda r: r["cells"]["NAND3x1"]["states"]["A=0 B=0 C=0 Y=1"][
                "crosscheck"].update(stop_us=2),
            "loose tolerance": lambda r: tie(r).update(abstol_a=1e-12),
            "same tolerance": lambda r: tie(r)["crosscheck"].update(abstol_a=tie(r)["abstol_a"]),
            "unsettled crosscheck": lambda r: tie(r)["crosscheck"].update(prior_pw=1e3),
            "wrong crosscheck level": lambda r: tie(r)["crosscheck"].update(output_v=0.7),
            "wrong switching tolerance": lambda r: r.update(switch_abstol_a=1e-12),
            "nonfinite energy": lambda r: arc(r).update(energy_fj=float("inf")),
            "wrong charge": lambda r: r["cells"]["INVx1"]["arcs"]["tpd_002"].update(charge_fc=0),
            "coarse switching step": lambda r: arc(r).update(max_step_ps=0.5),
            "missing switching check": lambda r: arc(r).pop("crosscheck"),
            "same switching step": lambda r: arc(r)["crosscheck"].update(max_step_ps=arc(r)["max_step_ps"]),
            "wrong check charge": lambda r: arc(r)["crosscheck"].update(charge_fc=0),
            "nonfinite check energy": lambda r: arc(r)["crosscheck"].update(energy_fj=float("nan")),
            "wrong check output": lambda r: arc(r)["crosscheck"].update(end_v=0.7),
            "model": lambda r: r["models"].update(lib_sha256="a" * 64),
            "netlist": lambda r: r["cells"]["NOR2x2"].update(netlist_sha256="b" * 64),
            "wrong corner": lambda r: r.update(vdd_v=1.0),
        }
        for process, path in power.RECORDS.items():
            checks = {
                "not caught": lambda r: r["control"].update(flagged=False),
                "false flag": lambda r: r["control"].update(fault_pw=1, fault_prior_pw=1),
                "nominal fails": lambda r: r["control"].update(nominal_pw=1e6),
                "logic failure": lambda r: r["control"].update(fault_output_v=0),
                "no control": lambda r: r.pop("control"),
            }
            if process == "tt":
                checks.update(mutations)
            for name, mutate in checks.items():
                with self.subTest(process=process, mutation=name):
                    record = json.loads((REPO / path).read_text())
                    mutate(record)
                    (d / path).write_text(json.dumps(record))
                    pins = d / "inputs.json"
                    shutil.copy(HERE / "inputs.json", pins)
                    g.pin(d, pins)
                    st, errors = status(d, json.loads(pins.read_text()))
                    self.assertEqual(st, "fail")
                    self.assertTrue(any(e.startswith("power:") for e in errors), errors)
                    self.assertFalse(any("hash drift" in e for e in errors))
            shutil.copy(REPO / path, d / path)


def _gds(boundaries):
    """Tiny GDS stream: UNITS, one structure, one 100/0 BOUNDARY per xy list."""
    import struct
    rec = lambda t, d, b: struct.pack(">HBB", 4 + len(b), t, d) + b
    out = rec(0x03, 5, bytes([0x3E, 0x41, 0x89, 0x37, 0x4B, 0xC6, 0xA7, 0xF0]) + bytes([0x39, 0x44, 0xB8, 0x2F, 0xA0, 0x9B, 0x5A, 0x54]))
    out += rec(0x06, 6, b"C_A7S_75t_R\0")
    for xy in boundaries:
        out += rec(0x08, 0, b"") + rec(0x0D, 2, struct.pack(">h", 100)) + rec(0x0E, 2, struct.pack(">h", 0))
        out += rec(0x10, 3, struct.pack(">%di" % len(xy), *xy)) + rec(0x11, 0, b"")
    return out


class BoundaryGuardTest(unittest.TestCase):
    """design/liberty_common.boundary_area_um2 shares this reader; its guards must hold."""

    def area(self, boundaries):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "layout").mkdir()
            (d / "layout" / ("C" + lc.SUFFIX + ".gds")).write_bytes(_gds(boundaries))
            with unittest.mock.patch.multiple(
                lc, ROOT=d, _gds_reader=lambda: gds_bbox
            ):
                return lc.boundary_area_um2("C")

    RECT = (0, 0, 10, 0, 10, 5, 0, 5, 0, 0)

    def test_single_rectangle_accepted(self):
        self.assertGreater(self.area([self.RECT]), 0)

    def test_two_boundaries_rejected(self):
        with self.assertRaisesRegex(ValueError, "expected one BOUNDARY"):
            self.area([self.RECT, self.RECT])

    def test_non_rectangle_rejected(self):
        with self.assertRaisesRegex(ValueError, "not a rectangle"):
            self.area([(0, 0, 10, 0, 10, 5, 5, 8, 0, 5, 0, 0)])

    def test_zero_length_record_rejected(self):
        import struct
        data = _gds([self.RECT]) + struct.pack(">HBB", 0, 0, 0)
        with self.assertRaisesRegex(ValueError, "corrupt"):
            gds_bbox.boundary_elements(data, 100, 0)


if __name__ == "__main__":
    unittest.main()
