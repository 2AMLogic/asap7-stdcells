#!/usr/bin/env python3
"""Negative controls for integration/run_drc_lvs.py: its DRC and LVS checks must fail on a broken copy.

usage: negctl_drc_lvs.py [--record DIR] <asap7_tech.lef> [asap7.layermap]
  DIR  the record directory of a run_drc_lvs.py run; the controls' envelopes are then
       written under DIR/controls/. Without it nothing is written.

Record it, after the driver:
  python3 integration/negctl_drc_lvs.py --record integration/records/<id> <asap7_tech.lef> \\
      | tee integration/negctl_drc_lvs.txt

Every control streams a scratch copy of integration/counter8_routed.def through the same
engine and runs the same `klt drc` and `klt lvs` on it, next to an unmodified copy:

  drc-m3-spacing          a second M3 wire added 27 nm from an existing one, leaving a
                          9 nm gap where the deck's minimum side-to-side spacing is
                          18 nm. CAUGHT when the copy reports M3.S.1 and the unmodified
                          copy does not. The stub is on the same net, so the copy's LVS
                          still matches and its GDS differs: geometry only.
  lvs-swapped-connections the D connections of two flip-flops swapped between their nets
                          in the DEF's NETS lists. The copy streams to the same GDS bytes
                          and the same DRC, so it changes connectivity only. CAUGHT when
                          the VDD-per-rail reference, which matches the unmodified copy,
                          mismatches it.

Three guards show what must never read as caught:
  the same swap against the post-route netlist, which already mismatches the unmodified
      copy: an existing finding establishes nothing;
  an unmodified copy: it reports nothing the first unmodified copy did not;
  a copy naming a via the tech LEF does not define: the stream-out refuses it, and a
      setup error is not a control.

Exit status:
  0  every control CAUGHT and every guard held.
  A diagnosis records why the baseline reports what it does; it runs only while the
  baseline still reports V1.M1.EN.1 at net _28_'s VIA12, and CONTRADICTED means the
  reading in integration/README.md is wrong.

Exit status:
  0  every control CAUGHT, every guard held and the diagnosis not CONTRADICTED.
  3  a control MISSED, a guard broke or the diagnosis is CONTRADICTED.
  1  setup failure.  2  usage error.

Every figure is a tool result against the predictive ASAP7 model.
"""

import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_drc_lvs as driver  # noqa: E402
import streamout  # noqa: E402

CAUGHT, MISSED, NOT_ESTABLISHED, NOT_RUN = "CAUGHT", "MISSED", "NOT-ESTABLISHED", "NOT-RUN"
STUB_RULE = "M3.S.1"
STUB_OFFSET = 27
STUB_MIN_LENGTH = 54
SWAP = (("_66_", "D"), ("_67_", "D"))
UNKNOWN_VIA = ("VIA12", "VIA99")
FLAGGED_VIA = ("NEW M1 ( 2313 585 ) VIA12", "NEW M1 ( 2304 585 ) VIA12")
FLAGGED_RULE, NOTCH_RULE = "V1.M1.EN.1", "M1.S.2"
CONTROLS = "controls"
CONFIRMED, CONTRADICTED, NOT_APPLICABLE = "CONFIRMED", "CONTRADICTED", "NOT-APPLICABLE"


class ControlError(Exception):
    """A mutation cannot be made as specified: the control did not run."""


def _nets(def_text):
    return def_text[def_text.index("\nNETS "):def_text.index("\nEND NETS")]


def swap_connections(def_text, first, second):
    """Swap the instance named by two `( inst pin )` connections; each must occur exactly once in NETS."""
    a, b = "( %s %s )" % first, "( %s %s )" % second
    nets = _nets(def_text)
    if nets.count(a) != 1 or nets.count(b) != 1:
        raise ControlError("%s occurs %d times and %s %d times in NETS; each must occur once" % (a, nets.count(a), b, nets.count(b)))
    start = def_text.index("\nNETS ")
    head, body = def_text[:start], def_text[start:]
    body = body.replace(a, "\x00").replace(b, a).replace("\x00", b)
    return head + body


def add_wire(def_text, net, statement):
    """Append one `NEW ...` wire statement to the NETS entry of `net`, before its closing `;`."""
    nets = _nets(def_text)
    match = re.search(r"^    - %s (?=\S)" % re.escape(net), nets, re.M)
    if match is None:
        raise ControlError("NETS has no entry for net %s" % net)
    entry = def_text.index("\nNETS ") + match.start()
    end = def_text.index(";", entry)
    return def_text[:end].rstrip() + "\n      " + statement + " ;" + def_text[end + 1:]


def rename_first(def_text, old, new):
    """Rename the first occurrence of `old`, which must exist, to `new`."""
    if old not in def_text:
        raise ControlError("%s does not occur in the DEF" % old)
    return def_text.replace(old, new, 1)


def _points(wire):
    pts = [item[1:] for item in wire["items"] if item[0] == "point"]
    if len(pts) != 2:
        return None
    (x1, y1, e1), (x2, y2, e2) = pts
    if x1 is None:
        x1 = x2
    if x2 is None:
        x2 = x1
    if y1 is None:
        y1 = y2
    if y2 is None:
        y2 = y1
    return (x1, y1, e1), (x2, y2, e2)


def _overlaps(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def m3_stub(data, lef, scale):
    """(net, statement): a `NEW M3` wire to add beside the first vertical M3 signal wire at
    least 54 DEF units long that has a side where a default-width wire 27 units away touches
    no other M3."""
    shapes, _ = streamout.expected_shapes(data, lef, scale)
    metal = [s[3:7] for s in shapes if s[1] == "M3"]
    width = lef["layers"]["M3"]["width"]
    for net in data["nets"]:
        if net["special"]:
            continue
        for wire in net["wires"]:
            pts = _points(wire)
            if wire["layer"] != "M3" or wire["width"] is not None or pts is None:
                continue
            (x1, y1, e1), (x2, y2, e2) = pts
            if x1 != x2 or abs(y2 - y1) < STUB_MIN_LENGTH:
                continue
            rects = []
            streamout.wire_rects(wire, scale, lef, {}, "NET", rects)
            source = [r[3:7] for r in rects if r[0] == "wire"][0]
            for side in (1, -1):
                stub_x = x1 + STUB_OFFSET * side
                stub = (stub_x * scale - width // 2, source[1], stub_x * scale + width // 2, source[3])
                grown = (stub[0] - 1, stub[1] - 1, stub[2] + 1, stub[3] + 1)
                if not any(_overlaps(grown, r) for r in metal if r != source):
                    ends = ["" if e is None else " %d" % e for e in (e1, e2)]
                    return net["name"], "NEW M3 ( %d %d%s ) ( %d %d%s )" % (stub_x, y1, ends[0], stub_x, y2, ends[1])
    raise ControlError("no M3 signal wire has a free side to add the stub beside")


def drc_control(baseline, mutant, rule):
    """(verdict, reason) of a DRC control that must fire `rule` on the copy and not on the baseline."""
    if not driver.usable(mutant):
        return NOT_RUN, "the copy produced no DRC result (a setup error is not a control)"
    if not driver.usable(baseline):
        return NOT_ESTABLISHED, "the unmodified copy produced no DRC result"
    if driver.rule_counts(baseline).get(rule):
        return NOT_ESTABLISHED, "the unmodified copy already reports %s" % rule
    fired = driver.rule_counts(mutant).get(rule, 0)
    if fired:
        return CAUGHT, "%s x%d on the copy, none on the unmodified copy" % (rule, fired)
    return MISSED, "the copy reports %s" % json.dumps(driver.rule_counts(mutant), sort_keys=True)


def lvs_control(baseline, mutant):
    """(verdict, reason) of an LVS control that must mismatch the copy of a matching baseline."""
    if not driver.usable(baseline) or baseline.get("status") != "match":
        return NOT_ESTABLISHED, "the unmodified copy does not match, so a mismatch of the broken copy shows nothing new"
    if not driver.usable(mutant):
        return NOT_RUN, "the copy produced no LVS result (a setup error is not a control)"
    errors = [m for m in mutant.get("mismatches", []) if m.get("severity") == "error"]
    if mutant.get("status") == "mismatch" and errors:
        return CAUGHT, "%d error(s) on the copy where the unmodified copy matched" % len(errors)
    return MISSED, "the copy reports %s" % mutant.get("status")


def _tally(counts):
    return ", ".join("%s x%d" % kv for kv in sorted(counts.items())) or "nothing"


def via_diagnosis(baseline_rules, moved_rules):
    """(verdict, detail) of the reading that one corner landing causes both baseline findings:
    with that via 9 DEF units inboard its enclosure rule is gone and the pad-notch rule stays.
    The baseline is known to report the enclosure rule when this is called."""
    if moved_rules.get(FLAGGED_RULE):
        return CONTRADICTED, "%s survives with the via 9 nm inboard (%s); the reading is wrong" % (FLAGGED_RULE, _tally(moved_rules))
    if moved_rules.get(NOTCH_RULE, 0) != baseline_rules.get(NOTCH_RULE, 0):
        return CONTRADICTED, "with the via inboard %s went from x%d to x%d; the reading is wrong" % (
            NOTCH_RULE, baseline_rules.get(NOTCH_RULE, 0), moved_rules.get(NOTCH_RULE, 0))
    return CONFIRMED, "%s gone with the via 9 nm inboard; %s x%d stays, on the pad's 2 nm overhang" % (
        FLAGGED_RULE, NOTCH_RULE, moved_rules.get(NOTCH_RULE, 0))


def _row(name, verdict, detail, **extra):
    return dict({"name": name, "verdict": verdict, "detail": detail}, **extra)


def _copy_and_via_guards(klt, inputs, scratch, base, def_text):
    rows = []
    copy_def = scratch / "copy.def"
    copy_def.write_text(def_text, encoding="utf-8")
    copy = driver.block(klt, inputs, scratch / "copy.work", def_path=copy_def)
    drc, why_d = drc_control(base["drc"], copy["drc"], STUB_RULE)
    lvs, why_l = lvs_control(base["lvs_railvdd"], copy["lvs_railvdd"])
    rows.append(_row("guard: an unmodified copy", "HELD" if drc != CAUGHT and lvs != CAUGHT else "BROKEN",
                     "DRC %s (%s); LVS %s (%s)" % (drc, why_d, lvs, why_l)))
    broken = scratch / "unknown-via.def"
    broken.write_text(rename_first(def_text, *UNKNOWN_VIA), encoding="utf-8")
    try:
        driver.block(klt, inputs, scratch / "broken.work", def_path=broken)
    except driver.SetupError as exc:
        verdict, reason = drc_control(base["drc"], None, STUB_RULE)
        rows.append(_row("guard: a via the tech LEF lacks", "HELD" if verdict == NOT_RUN else "BROKEN",
                         "the stream-out refused it (%s); the control reads %s (%s)" % (
                             str(exc).split("(")[0].strip()[:90], verdict, reason)))
    else:
        rows.append(_row("guard: a via the tech LEF lacks", "BROKEN", "the stream-out accepted an undefined via"))
    return rows


def _run(klt, inputs, record, scratch, base):
    base_gds = base["stream"]["sha256"]
    data, lef, _, scale = streamout.load_spec(inputs.spec())
    def_text = inputs.def_path.read_text(encoding="utf-8")

    def mutated(name, text):
        """Run the block on a scratch copy of the DEF named `name`: (result, sha256 of the copy)."""
        path = scratch / name
        path.write_text(text, encoding="utf-8")
        result = driver.block(klt, inputs, scratch / (name + ".work"), def_path=path,
                              record=record, prefix=name[:-len(".def")] + ".")
        return result, hashlib.sha256(text.encode("utf-8")).hexdigest()

    net, statement = m3_stub(data, lef, scale)
    stub, stub_sha = mutated("drc-m3-spacing.def", add_wire(def_text, net, statement))
    verdict, reason = drc_control(base["drc"], stub["drc"], STUB_RULE)
    if verdict == CAUGHT and (stub["lvs_railvdd"]["status"] != "match" or stub["stream"]["sha256"] == base_gds):
        verdict, reason = MISSED, "the stub also changed connectivity or left the GDS bytes unchanged"
    controls = [_row("drc-m3-spacing", verdict, "%s: `%s` added to net %s; the copy reports %s and its LVS %s" % (
        reason, statement, net, _tally(driver.rule_counts(stub["drc"])), stub["lvs_railvdd"]["status"]), def_sha256=stub_sha)]

    swapped, swap_sha = mutated("lvs-swapped-connections.def", swap_connections(def_text, *SWAP))
    verdict, reason = lvs_control(base["lvs_railvdd"], swapped["lvs_railvdd"])
    if verdict == CAUGHT and (swapped["stream"]["sha256"] != base_gds
                              or driver.rule_counts(swapped["drc"]) != driver.rule_counts(base["drc"])):
        verdict, reason = MISSED, "the swap also changed the GDS bytes or the DRC"
    controls.append(_row("lvs-swapped-connections", verdict, "%s: %s/%s and %s/%s exchanged between their nets; the "
                         "copy reports %s, and its GDS bytes and DRC are the baseline's" % (
                             (reason,) + SWAP[0] + SWAP[1] + (_tally(swapped["lvs_railvdd"]["category_error_counts"]),)),
                         def_sha256=swap_sha))

    verdict, reason = lvs_control(base["lvs"], swapped["lvs"])
    guards = [_row("guard: the same swap against the post-route netlist", "HELD" if verdict != CAUGHT else "BROKEN",
                   "refused as %s: %s" % (verdict, reason))]
    diagnosis = _row("diagnosis: the flagged via 9 nm inboard", NOT_APPLICABLE,
                     "the unmodified copy does not report %s" % FLAGGED_RULE)
    if driver.rule_counts(base["drc"]).get(FLAGGED_RULE):
        old, new = FLAGGED_VIA
        if old not in def_text:
            raise ControlError("%r does not occur in the DEF, so the landing cannot be moved" % old)
        moved, sha = mutated("diag-via-inboard.def", def_text.replace(old, new))
        verdict, detail = via_diagnosis(driver.rule_counts(base["drc"]), driver.rule_counts(moved["drc"]))
        diagnosis = _row("diagnosis: the flagged via 9 nm inboard", verdict, "%s (`%s` -> `%s`)" % (detail, old, new),
                         def_sha256=sha)
    return {"controls": controls, "guards": guards + _copy_and_via_guards(klt, inputs, scratch, base, def_text),
            "diagnosis": diagnosis}


def check_record(record, identity):
    """Require the selected baseline's full inventories and deck-bound check summaries."""
    try:
        manifest = json.loads((record / "signoff.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise driver.SetupError("cannot read signoff.json in %s: %s" % (record, exc)) from exc
    if not isinstance(manifest, dict) or manifest.get("kind") != "counter8-routed-drc-lvs":
        raise driver.SetupError("%s does not contain a routed counter8 baseline" % record)
    for field, expected in identity.items():
        if manifest.get(field) != expected:
            raise driver.SetupError("selected signoff.json %s differ from the regenerated baseline" % field)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Negative controls for integration/run_drc_lvs.py")
    parser.add_argument("--record", type=Path, help="record directory of a run_drc_lvs.py run")
    parser.add_argument("tech_lef")
    parser.add_argument("layermap", nargs="?")
    args = parser.parse_args(argv)
    layermap = args.layermap or str(Path(args.tech_lef).resolve().parent / "asap7.layermap")
    try:
        return control(args.tech_lef, layermap, args.record)
    except (driver.SetupError, ControlError) as exc:
        print("negctl_drc_lvs.py: %s" % exc, file=sys.stderr)
        print("NEGCTL_VERDICT setup-failed")
        print("NEGCTL_EXIT 1")
        return 1


def _recheck(klt, target):
    """`klt --check` of every control envelope under `target`, and the strict path lint: ({name: exit}, lint)."""
    if target is None:
        return {}, None
    rechecks = {}
    for path in sorted(target.glob("*.json")):
        if path.name.endswith(".request.json") or path.name == "summary.json":
            continue
        rechecks[path.name] = klt.check("drc" if ".drc." in path.name else "lvs", path)
    lint = klt.lint(sorted(p.relative_to(driver.REPO).as_posix() for p in target.glob("*.json")))
    return rechecks, lint


def control(tech_lef, layermap, record):
    klt = driver.Klt()
    pin = driver.ci_pin()
    print("== tools ==")
    print("klt: %s (CI pin %s)" % (klt.version, pin))
    if klt.version != pin:
        raise driver.SetupError("klt %s is not the CI pin %s" % (klt.version, pin))
    inputs = driver.Inputs(tech_lef, layermap).require()
    target = record.resolve() / CONTROLS if record is not None else None
    if target is not None and target.exists():
        raise driver.SetupError("%s already exists; records are append-only" % target)
    print("== controls (scratch copies of %s, sha256 %s) ==" % (driver.DEF, driver.sha256_file(inputs.def_path)))
    with tempfile.TemporaryDirectory(prefix="a7s-baseline-") as directory:
        base = driver.block(klt, inputs, Path(directory))
        if target is not None:
            check_record(record, driver.baseline_identity(inputs.hashes(), base))
    if base["lvs_railvdd"] is None:
        raise driver.SetupError("the split-rail control reference is unavailable: %s" % base["rail_diagnostic_error"])
    scratch = driver.REPO / driver.WORK / "negctl"
    if target is not None:
        try:
            target.mkdir()
        except FileExistsError as exc:
            raise driver.SetupError("%s already exists; records are append-only" % target) from exc
    try:
        shutil.rmtree(scratch, ignore_errors=True)
        scratch.mkdir(parents=True)
        result = _run(klt, inputs, target, scratch, base)
        rechecks, lint = _recheck(klt, target)
        if rechecks and (any(rechecks.values()) or lint.returncode != 0):
            raise driver.SetupError("a control envelope does not re-verify or lint clean; it is not a result")
    except BaseException:
        if target is not None and target.is_dir():
            shutil.rmtree(target, ignore_errors=True)
        raise
    for row in result["controls"] + [result["diagnosis"]] + result["guards"]:
        print("NEGCTL %-48s %-16s %s" % (row["name"], row["verdict"], row["detail"]))
        if "def_sha256" in row:
            print("%-72s DEF copy sha256 %s" % ("", row["def_sha256"]))
    if target is not None:
        print("== controls record ==")
        print("directory: %s" % target.relative_to(driver.REPO).as_posix())
        for name, code in rechecks.items():
            print("%-64s exit %d" % (name, code))
        print("env-provenance lint-envelope: exit %d" % lint.returncode)
        if lint.returncode != 0:
            print(lint.stdout.strip()[-600:])
    failed = ([r for r in result["controls"] if r["verdict"] != CAUGHT]
              + [result["diagnosis"]] * (result["diagnosis"]["verdict"] == CONTRADICTED)
              + [g for g in result["guards"] if g["verdict"] != "HELD"])
    print("== verdict ==")
    print("NEGCTL_VERDICT %s" % ("all-caught" if not failed else "not-established"))
    print("NEGCTL_EXIT %d" % (0 if not failed else 3))
    if target is not None:
        driver.save_json(target / "summary.json", {
            "schema_version": 1, "kind": "counter8-routed-drc-lvs-controls", "record": record.name,
            "controls": result["controls"], "guards": result["guards"], "diagnosis": result["diagnosis"],
            "stub_rule": STUB_RULE, "stub_offset_nm": STUB_OFFSET, "swap": [list(s) for s in SWAP],
            "unknown_via": list(UNKNOWN_VIA), "lvs_options": driver.LVS_OPTIONS,
            "envelope_checks": rechecks, "env_provenance_lint_exit": lint.returncode})
    return 0 if not failed else 3


if __name__ == "__main__":
    sys.exit(main())
