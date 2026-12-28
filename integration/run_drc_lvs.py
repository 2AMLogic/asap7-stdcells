#!/usr/bin/env python3
"""Check the routed counter8 block with `klt drc` and `klt lvs` and record the envelopes
(spec/stdcells.md "Integration design", items 3 and 4).

usage: run_drc_lvs.py <asap7_tech.lef> [asap7.layermap]
  <asap7_tech.lef>  base/apr/asap7_tech.lef of the pinned lambdapdk v0.2.17 archive
                    (spec/bringup.md; verification/bringup/reproduce.sh fetches it)
  [asap7.layermap]  base/apr/asap7.layermap of the same archive; defaults to the
                    tech LEF's sibling

Record it:
  python3 integration/run_drc_lvs.py <asap7_tech.lef> | tee integration/counter8_drc_lvs.txt

What it does, in one command, from a clean checkout:
  1. prints the klt version and refuses any but the pin in verification/requirements-klt.txt,
  2. prints the sha256 of every input,
  3. streams integration/counter8_routed.def out twice through integration/streamout.py
     and asserts that the two GDS files are byte-identical, that the stream reads back
     to the DEF and that klayout.db's own LEF/DEF reader draws the same routing,
  4. composes the post-route reference from the DEF's connectivity and the library CDL,
     a second reference whose VDD is split per rail whatever the metal does, and reads
     what the supply metal connects from the SPECIALNETS geometry alone,
  5. runs `klt drc` (packaged ASAP7 deck) and `klt lvs` (deck asap7, `finfet_bulk` per the
     spec), writes the envelopes under integration/records/<stamp>-klt<version>/, lints
     them for absolute paths and re-verifies each with `--check`,
  6. ends with one SIGNOFF_VERDICT line and a SIGNOFF_EXIT line.

Exit status is the verdict:
  0  DRC clean, LVS match and one isolated grid per supply reaching every placed instance.
  3  the checks ran and report findings; the envelopes are the record. Nothing is
     waived here: a finding is waived only by a decision 0004 record.
  1  setup failure: a tool or input missing, klt off the pin, a stream that is not
     byte-identical or does not read back, a klt error. Never a result.
  2  usage error.

Nothing is submitted to a batch fleet and nothing outside integration/.work and the
record directory is written. Every figure is a tool result against the predictive
ASAP7 model: no silicon, no measurement, no timing number.
"""

import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
import streamout  # noqa: E402

sys.path.insert(0, str(REPO / "verification"))
from klt_interp import klt_python  # noqa: E402

# The block under check: the plain counter by default; the scan counter (issue #411,
# integration/run_scan_par.sh) through A7S_DEF / A7S_STEM, nothing else changes.
DEF = os.environ.get("A7S_DEF", "integration/counter8_routed.def")
CDL = "verification/library/A7S_75t_R_LIBRARY.cdl"
LIB_LEF = "layout/A7S_75t_R.lef"
WORK = "integration/.work"
STEM = os.environ.get("A7S_STEM", "counter8_routed")
WORKFLOW = ".github/workflows/signoff.yml"
PIN_FILE = "verification/requirements-klt.txt"
RESULT = "STREAMOUT_RESULT "
LVS_OPTIONS = {"finfet_bulk": {"nmos": "VSS", "pmos": "VDD"}, "flatten_layout": True, "flatten_reference": True}
RAIL_PINS = ("VDD",)
SUPPLY_PINS = ("VDD", "VSS")
# Extracted from the lambdapdk v0.2.17 archive pinned in spec/bringup.md.
TECH_LEF_SHA256 = "830a032810b054d0dc24601c3f57c86073469e6c9cfb0314b2c82eb335b021d2"
LAYERMAP_SHA256 = "2ce51d6dae7ed4f7ca3298d7a99a4b0d3d2b956b24cc4e092db8c29dd204a647"


class SetupError(Exception):
    """Environment or input problem: exit 1, never a result."""


@contextmanager
def workspace_lock():
    """Hold the checkout's shared .work paths through the last evidence write."""
    work = REPO / WORK
    work.mkdir(parents=True, exist_ok=True)
    # Keep the file in place so every entrant locks the same inode. Closing
    # the descriptor releases the lock, including when the process exits.
    with (work / ".signoff.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise SetupError("another DRC/LVS or control run is using %s" % WORK) from exc
        yield


@contextmanager
def reserve_record(path):
    """Create an append-only directory exclusively and clean up a failed write."""
    try:
        path.mkdir(parents=True)
    except FileExistsError as exc:
        raise SetupError("record %s already exists; records are append-only" % path.name) from exc
    try:
        yield
    except BaseException:
        shutil.rmtree(path)
        raise


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def rel(path):
    return Path(path).resolve().relative_to(REPO).as_posix()


def klt_path(path):
    """A path as klt is given it: repo-relative inside the checkout (what a committed envelope
    records), absolute for a scratch copy a negative control never commits."""
    try:
        return rel(path)
    except ValueError:
        return str(Path(path).resolve())


def repo_relative(obj):
    """Rewrite strings under this checkout to repo-relative paths; every other value passes through."""
    prefix = str(REPO) + "/"
    if isinstance(obj, str):
        return obj[len(prefix):] if obj.startswith(prefix) else obj
    if isinstance(obj, list):
        return [repo_relative(v) for v in obj]
    if isinstance(obj, dict):
        return {k: repo_relative(v) for k, v in obj.items()}
    return obj


def save_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")


class Klt:
    """The pinned klt on PATH, its interpreter, and the three calls this driver makes."""

    def __init__(self):
        self.exe = shutil.which("klt")
        if self.exe is None:
            raise SetupError("klt is not on PATH; install the pinned klayout-tools or put it first")
        self.python = klt_python(self.exe)
        if self.python is None:
            raise SetupError("cannot resolve klt's interpreter; set KLT_PYTHON")
        try:
            cli = subprocess.run([self.exe, "version", "--format", "json"], capture_output=True, text=True, check=True)
            cli_tools = json.loads(cli.stdout)
            self.version = cli_tools["version"]
            cli_klayout = cli_tools["klayout_version"]  # Python module in the CLI process
        except (OSError, subprocess.CalledProcessError, ValueError, KeyError, TypeError) as exc:
            raise SetupError("cannot identify klt and its KLayout module with klt version") from exc

        # Stream-out, read-back and deck selection all run under this isolated interpreter.
        probe = ("import platform, klayout.db, klayout_tools; "
                 "print(platform.python_version(), klayout_tools.__version__, klayout.db.__version__)")
        try:
            helper = subprocess.run([self.python, "-I", "-c", probe], capture_output=True, text=True, check=True)
            self.python_version, helper_klt, self.klayout_module_version = helper.stdout.split()
        except (OSError, subprocess.CalledProcessError, ValueError) as exc:
            raise SetupError("cannot identify klt's interpreter and modules; set KLT_PYTHON to its Python executable") from exc
        if (helper_klt, self.klayout_module_version) != (self.version, cli_klayout):
            raise SetupError(
                "stream-out interpreter has klt %s and KLayout module %s; CLI has klt %s and KLayout module %s. "
                "Set KLT_PYTHON to the CLI environment's Python executable."
                % (helper_klt, self.klayout_module_version, self.version, cli_klayout)
            )

    def helper(self, *args, stdin=None):
        """verification/klt_helper.py under klt's interpreter, as run_regression.py calls it."""
        proc = subprocess.run([self.python, "-I", str(REPO / "verification" / "klt_helper.py"), *args],
                              input=stdin, capture_output=True, text=True, cwd=REPO)
        if proc.returncode != 0:
            raise SetupError("klt helper %s failed: %s" % (args[0], proc.stderr.strip()[-400:]))
        return proc.stdout

    def info(self):
        return json.loads(self.helper("info"))

    def scrub(self, obj):
        return json.loads(self.helper("scrub", stdin=json.dumps(obj)))

    def run(self, command, request):
        """`klt <command> - --format json` with the request on stdin: (envelope or None, stderr tail)."""
        proc = subprocess.run([self.exe, command, "-", "--format", "json"], input=json.dumps(request),
                              capture_output=True, text=True, cwd=REPO)
        try:
            envelope = json.loads(proc.stdout)
        except ValueError:
            return None, (proc.stderr.strip() or proc.stdout.strip() or "exit %d" % proc.returncode)[-600:]
        if not isinstance(envelope, dict) or envelope.get("status") == "error":
            return None, json.dumps(envelope)[:600]
        return envelope, proc.stderr.strip()

    def check(self, command, report):
        return subprocess.run([self.exe, command, "--check", rel(report)], capture_output=True, text=True, cwd=REPO).returncode

    def lint(self, paths):
        return subprocess.run([self.exe, "env-provenance", "lint-envelope", *paths],
                              capture_output=True, text=True, cwd=REPO)


class Inputs:
    """Every file the result depends on, with its sha256."""

    def __init__(self, tech_lef, layermap):
        self.tech_lef = Path(tech_lef).resolve()
        self.layermap = Path(layermap).resolve()
        self.def_path = REPO / DEF
        self.cdl = REPO / CDL
        self.lib_lef = REPO / LIB_LEF
        self.cells = {p.stem: p for p in sorted((REPO / "layout").glob("*.gds"))}

    def require(self):
        for path in (self.tech_lef, self.layermap, self.def_path, self.cdl, self.lib_lef):
            if not path.is_file():
                raise SetupError("cannot read %s" % path)
        for path, expected in ((self.tech_lef, TECH_LEF_SHA256), (self.layermap, LAYERMAP_SHA256)):
            actual = sha256_file(path)
            if actual != expected:
                raise SetupError("%s has sha256 %s; lambdapdk v0.2.17 requires %s" % (path, actual, expected))
        if not self.cells:
            raise SetupError("no layout/*.gds masters")
        return self

    def table(self):
        """[(label, path, note)] for the transcript, in a stable order."""
        rows = [("lambdapdk/asap7/base/apr/asap7_tech.lef", self.tech_lef, "pinned lambdapdk v0.2.17"),
                ("lambdapdk/asap7/base/apr/asap7.layermap", self.layermap, "pinned lambdapdk v0.2.17"),
                (DEF, self.def_path, None), (CDL, self.cdl, None), (LIB_LEF, self.lib_lef, None)]
        rows += [(rel(p), p, None) for p in self.cells.values()]
        rows += [("integration/streamout.py", HERE / "streamout.py", None),
                 ("integration/run_drc_lvs.py", HERE / "run_drc_lvs.py", None),
                 (WORKFLOW, REPO / WORKFLOW, None),
                 (PIN_FILE, REPO / PIN_FILE, None),
                 ("verification/klt_interp.py", REPO / "verification/klt_interp.py", None),
                 ("verification/klt_helper.py", REPO / "verification/klt_helper.py", None)]
        return rows

    def hashes(self):
        return {label: sha256_file(path) for label, path, _ in self.table()}

    def spec(self, def_path=None):
        return {"def": str(def_path or self.def_path), "tech_lef": str(self.tech_lef), "layermap": str(self.layermap),
                "lib_lef": str(self.lib_lef), "cdl": str(self.cdl),
                "cells": {name: str(path) for name, path in self.cells.items()}}

def engine(klt, command, spec, out):
    """One integration/streamout.py subcommand under klt's interpreter: its JSON result."""
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as handle:
        json.dump(spec, handle)
        spec_path = handle.name
    try:
        proc = subprocess.run([klt.python, "-I", str(HERE / "streamout.py"), command, spec_path, str(out)],
                              capture_output=True, text=True, cwd=REPO)
    finally:
        Path(spec_path).unlink()
    lines = [line for line in proc.stdout.splitlines() if line.startswith(RESULT)]
    if proc.returncode != 0 or len(lines) != 1:
        raise SetupError("streamout %s failed (exit %d): %s" % (command, proc.returncode, (proc.stderr.strip() or proc.stdout.strip())[-600:]))
    result = json.loads(lines[0][len(RESULT):])
    for check in result.get("checks", []):
        if check["status"] != "pass":
            raise SetupError("streamout %s: read-back check %s failed: %s" % (command, check["id"], check["findings"][:3]))
    if not result.get("ok", True):
        raise SetupError("streamout %s: %s" % (command, json.dumps(result)[:600]))
    return result


def stream_out(klt, inputs, work, def_path=None):
    """Stream the DEF to <work>/<STEM>.gds twice; returns what the transcript and signoff.json say about it."""
    work.mkdir(parents=True, exist_ok=True)
    gds = work / (STEM + ".gds")
    with tempfile.TemporaryDirectory(prefix="a7s-streamout-") as scratch:
        first, second = Path(scratch) / "a.gds", Path(scratch) / "b.gds"
        summary = engine(klt, "gds", inputs.spec(def_path), first)
        engine(klt, "gds", inputs.spec(def_path), second)
        hashes = [sha256_file(first), sha256_file(second)]
        if hashes[0] != hashes[1]:
            raise SetupError("two stream-outs of the same inputs differ: %s vs %s" % tuple(hashes))
        shutil.copyfile(first, gds)
    read_back = engine(klt, "check", inputs.spec(def_path), gds)
    oracle = engine(klt, "oracle", inputs.spec(def_path), gds)
    if sha256_file(gds) != hashes[0]:
        raise SetupError("the recorded GDS is not the one that was checked")
    layers = sorted({tuple(map(int, key.split("/"))) for key in summary["routing_shapes"]})
    return {"gds": gds, "sha256": hashes[0], "summary": summary, "read_back": read_back["checks"], "oracle": oracle,
            "routing_layers": layers}


def references(inputs, data, work, supplies):
    """Compose the ordinary reference and, when rail coverage is known, the split-VDD diagnostic."""
    cdl_text = inputs.cdl.read_text(encoding="utf-8")

    def write_reference(name, supplies=None):
        try:
            text = streamout.compose_reference(data, cdl_text, supplies)
        except streamout.StreamoutError as exc:
            raise SetupError(str(exc)) from exc
        path = work / name
        path.write_text(text, encoding="utf-8")
        return path, sha256_text(text)

    posts = {STEM + ".cdl": write_reference(STEM + ".cdl")}
    if supplies is None:
        return posts, {}
    islands = {pin: sorted({row[pin] for row in supplies.values()}) for pin in SUPPLY_PINS}
    split = {inst: {pin: row[pin] for pin in RAIL_PINS} for inst, row in supplies.items()}
    posts[STEM + ".railvdd.cdl"] = write_reference(STEM + ".railvdd.cdl", split)
    return posts, islands


def drc_request(info, gds):
    return {"file": klt_path(gds), "engine": "klayout", "deck_file": info["deck_path"], "expect_rule_categories": info["rule_count"]}


def lvs_request(gds, cdl, top):
    return {"layout": {"file": klt_path(gds), "deck": "asap7", "top": top},
            "reference": {"netlist": klt_path(cdl), "top": top}, "options": dict(LVS_OPTIONS, finfet_bulk=dict(LVS_OPTIONS["finfet_bulk"]))}


def rule_counts(envelope):
    counts = {}
    for violation in envelope.get("violations", []):
        counts[violation["rule"]] = counts.get(violation["rule"], 0) + 1
    return counts


def drc_summary(envelope):
    coverage = envelope.get("coverage", {})
    return {"status": envelope["status"], "violation_count": envelope.get("violation_count"), "rules": rule_counts(envelope),
            "coverage_assertion": envelope.get("coverage_assertion"),
            "unmodeled_rules": coverage.get("unmodeled_rules", []),
            "isolation_only_rules": coverage.get("isolation_only_rules", []),
            "deck_content_hash": envelope["provenance"]["deck"]["content_hash"],
            "klt_version": envelope["provenance"]["klt_version"],
            "klt_git_commit": envelope["provenance"]["klt_git_commit"],
            "klayout_module_version": envelope["provenance"]["klayout_module_version"],
            "klayout_version": envelope["provenance"]["klayout_version"]}


def lvs_summary(envelope):
    return {"status": envelope["status"], "error_count": envelope["error_count"], "mismatch_count": envelope["mismatch_count"],
            "category_error_counts": envelope["category_error_counts"], "category_counts": envelope["category_counts"],
            "counts": envelope["counts"], "pin_set_difference": envelope["pin_set_difference"],
            "deck_content_hash": envelope["provenance"]["deck"]["content_hash"]}


def usable(envelope):
    """True when a klt envelope is a check result: produced at all, no klt error, DRC coverage satisfied."""
    if not isinstance(envelope, dict) or envelope.get("status") in (None, "error"):
        return False
    assertion = envelope.get("coverage_assertion")
    return assertion is None or bool(assertion.get("satisfied"))


def run_check(klt, command, stem, request, record):
    """Run one klt check, write its scrubbed request and envelope under `record`: the envelope."""
    save_json(record / (stem + ".request.json"), repo_relative(klt.scrub(request)))
    envelope, err = klt.run(command, request)
    if not usable(envelope):
        raise SetupError("klt %s gave no result: %s" % (command, err))
    envelope = repo_relative(klt.scrub(envelope))
    save_json(record / (stem + ".json"), envelope)
    return envelope


def ci_pin():
    """The exact klayout-tools version CI installs: the one requirement in the pin file."""
    try:
        text = (REPO / PIN_FILE).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise SetupError("cannot read the klt pin file %s: %s" % (PIN_FILE, exc)) from exc
    requirements = [req for req in (re.sub(r"(^|\s)#.*$", "", line).strip() for line in text.splitlines()) if req]
    if len(requirements) != 1:
        raise SetupError("expected exactly one klayout-tools==<version> requirement in %s, found %s" % (
            PIN_FILE, len(requirements) or "none"))
    # Require the normalized PEP 440 spelling so the literal pin agrees with
    # the version reported by klt. Keep the driver usable with just the stdlib.
    number = r"(?:0|[1-9][0-9]*)"
    local = rf"(?:{number}|[0-9]*[a-z][0-9a-z]*)"
    version = (rf"(?:[1-9][0-9]*!)?{number}(?:\.{number})*"
               rf"(?:(?:a|b|rc){number})?(?:\.post{number})?(?:\.dev{number})?"
               rf"(?:\+{local}(?:\.{local})*)?")
    pin = re.fullmatch(rf"klayout-tools==({version})", requirements[0])
    if pin is None:
        raise SetupError("expected exactly one klayout-tools==<version> requirement with a canonical PEP 440 "
                         "version in %s, found %r" % (PIN_FILE, requirements[0]))
    return pin.group(1)


def record_id(version):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return "%s-klt%s" % (stamp, re.sub(r"[^0-9A-Za-z.]", "_", version))


def supply_grid(data, lef, scale, sizes):
    """Check the SPECIALNETS islands and locate both supply pins of every placed instance."""
    try:
        grid = streamout.supply_islands(data, lef, scale, SUPPLY_PINS)
    except streamout.StreamoutError as exc:
        raise SetupError(str(exc)) from exc

    try:
        supplies = streamout.rail_supplies(data, lef, scale, sizes, SUPPLY_PINS)
    except streamout.StreamoutError as exc:
        grid["coverage_error"] = str(exc)
        return grid, None
    if len(supplies) != len(data["components"]):
        raise SetupError("master sizes did not account for every placed instance in the supply check")
    grid["coverage_error"] = None
    return grid, supplies


def grid_ok(grid):
    """Every instance touches both rails, each supply is one island, and the supplies are isolated."""
    nets = grid["nets"]
    return (grid.get("coverage_error", "unchecked") is None and set(nets) == set(SUPPLY_PINS) and grid["shorts"] == 0
            and all(net["islands"] == 1 for net in nets.values()))


def block(klt, inputs, work, def_path=None, record=None, prefix=""):
    """Stream the DEF, compose its references and run the three checks on it.

    Nothing is written unless `record` is a directory, which then receives each scrubbed
    request and envelope as <prefix><stem>. With `def_path` set, that scratch copy of the
    DEF is used instead of the committed one; a path outside the checkout is given to klt
    absolute, since nothing of it is recorded.
    """
    stream = stream_out(klt, inputs, work, def_path)
    data, lef, _, scale = streamout.load_spec(inputs.spec(def_path))
    grid, supplies = supply_grid(data, lef, scale, stream["summary"]["sizes"])
    posts, islands = references(inputs, data, work, supplies)
    rail_error = grid["coverage_error"]
    top = stream["summary"]["top"]
    info = klt.info()
    gds = klt_path(stream["gds"])
    runs = [("drc", STEM + ".drc", drc_request(info, stream["gds"])),
            ("lvs", STEM + ".lvs", lvs_request(stream["gds"], posts[STEM + ".cdl"][0], top))]
    if rail_error is None:
        runs.append(("lvs", STEM + ".lvs-railvdd", lvs_request(stream["gds"], posts[STEM + ".railvdd.cdl"][0], top)))
    results = []
    for command, stem, request in runs:
        if record is None:
            envelope, err = klt.run(command, request)
            if not usable(envelope):
                raise SetupError("klt %s gave no result: %s" % (command, err))
            results.append(repo_relative(klt.scrub(envelope)))
        else:
            results.append(run_check(klt, command, prefix + stem, request, record))
    return {"stream": stream, "references": posts, "islands": islands, "grid": grid, "top": top, "info": info,
            "drc": results[0], "lvs": results[1], "lvs_railvdd": results[2] if rail_error is None else None,
            "rail_diagnostic_error": rail_error, "gds_rel": gds}


def baseline_identity(inputs_hashes, block_result):
    """Manifest fields shared by a recorded baseline and a scratch reproduction.

    The check summaries include the DRC and LVS deck content hashes as well as
    the result counts. All must agree before controls can be attached.
    """
    provenance = block_result["drc"]["provenance"]
    tools = {k: provenance[k] for k in ("klt_version", "klt_git_commit", "klayout_module_version", "klayout_version")}
    outputs = {f"{WORK}/{name}": digest for name, (_, digest) in block_result["references"].items()}
    outputs[f"{WORK}/{STEM}.gds"] = block_result["stream"]["sha256"]
    rail_lvs = block_result["lvs_railvdd"]
    return {"inputs": inputs_hashes, "tools": tools, "outputs": outputs,
            "drc": drc_summary(block_result["drc"]), "lvs": lvs_summary(block_result["lvs"]),
            "lvs_railvdd": lvs_summary(rail_lvs) if rail_lvs is not None else None}


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) not in (1, 2):
        print(__doc__, file=sys.stderr)
        return 2
    layermap = args[1] if len(args) == 2 else str(Path(args[0]).resolve().parent / "asap7.layermap")
    try:
        with workspace_lock():
            return run(args[0], layermap)
    except SetupError as exc:
        print("run_drc_lvs.py: %s" % exc, file=sys.stderr)
        print("== verdict ==")
        print("SIGNOFF_VERDICT setup-failed")
        print("SIGNOFF_EXIT 1")
        return 1


def run(tech_lef, layermap):
    klt = Klt()
    pin = ci_pin()
    print("== tools ==")
    print("klt:          %s (CI pin %s)" % (klt.version, pin))
    print("stream-out:   Python %s, KLayout module %s" % (klt.python_version, klt.klayout_module_version))
    if klt.version != pin:
        raise SetupError("klt %s is not the CI pin %s; put the pinned install first on PATH" % (klt.version, pin))
    inputs = Inputs(tech_lef, layermap).require()
    print("== inputs (sha256) ==")
    hashes = inputs.hashes()
    for label, _, note in inputs.table():
        print("%-62s %s" % (label + (" [%s]" % note if note else ""), hashes[label]))
    record = REPO / "integration" / "records" / record_id(klt.version)
    with reserve_record(record):
        return finish(klt, inputs, record, hashes)


def finish(klt, inputs, record, hashes):
    work = REPO / WORK
    print("== stream-out ==")
    block_result = block(klt, inputs, work, record=record)
    stream = block_result["stream"]
    summary = stream["summary"]
    print("design:   %s" % summary["top"])
    print("gds:      %s sha256 %s" % (block_result["gds_rel"], stream["sha256"]))
    print("instances %d on %d masters; two builds byte-identical" % (summary["instances"], len(summary["masters"])))
    print("read-back: %s" % ", ".join("%s %s" % (c["id"], c["status"]) for c in stream["read_back"]))
    print("klayout LEF/DEF reader: instances %s; routing XOR %s" % (
        "equal" if stream["oracle"]["instances"]["equal"] else "DIFFER",
        ", ".join("%s %d piece(s), %d unexplained" % (layer, v["xor_pieces"], v["unexplained_pieces"])
                  for layer, v in stream["oracle"]["layers"].items())))
    print("routing layers drawn: %s" % " ".join("%d/%d" % l for l in stream["routing_layers"]))
    print("== references ==")
    for name, (_, digest) in sorted(block_result["references"].items()):
        print("%-44s sha256 %s" % ("%s/%s" % (WORK, name), digest))
    for pin_name, names in block_result["islands"].items():
        print("%s rails: %d (%s)" % (pin_name, len(names), " ".join(names)))
    grid = block_result["grid"]
    print("== supply metal, read from the SPECIALNETS geometry ==")
    for name, net in grid["nets"].items():
        print("%s metal: %d island(s) over %d piece(s) on %s; rails per island: %s" % (
            name, net["islands"], net["pieces"], " ".join(net["layers"]),
            "; ".join(" ".join(str(y) for y in rails) for rails in net["rails"]) or "none"))
    if grid["coverage_error"]:
        print("instance supply coverage failed: %s" % grid["coverage_error"])
    else:
        print("VDD and VSS rails cover all %d placed instances" % summary["instances"])
    print("pieces of different supply nets whose metal touches: %d" % grid["shorts"])
    print("== klt drc: packaged ASAP7 deck ==")
    drc = drc_summary(block_result["drc"])
    assertion = drc["coverage_assertion"] or {}
    print("deck:     %s, %s rule categories expected, %s observed, satisfied %s" % (
        drc["deck_content_hash"], assertion.get("expected"), assertion.get("observed"), assertion.get("satisfied")))
    print("status:   %s, %d violation(s)" % (drc["status"], drc["violation_count"] or 0))
    per_nm = int(round(1.0 / (block_result["drc"]["dbu_um"] * 1000)))
    for violation in block_result["drc"].get("violations", []):
        box = violation["bbox"]
        print("  %-12s %s at nm (%d, %d; %d, %d) in %s" % (
            violation["rule"], violation["description"].split(": ", 1)[1].split(" (")[0],
            box["left"] // per_nm, box["bottom"] // per_nm, box["right"] // per_nm, box["top"] // per_nm,
            violation.get("source_cell")))
    print("unmodeled by the deck: %d rule id(s): %s" % (len(drc["unmodeled_rules"]), " ".join(drc["unmodeled_rules"])))
    for label, key in (("klt lvs: post-route netlist", "lvs"), ("klt lvs: VDD split per rail", "lvs_railvdd")):
        print("== %s ==" % label)
        if block_result[key] is None:
            print("unavailable: %s" % block_result["rail_diagnostic_error"])
            continue
        lvs = lvs_summary(block_result[key])
        print("status:   %s, %d error(s), %d warning(s)" % (
            lvs["status"], lvs["error_count"], lvs["mismatch_count"] - lvs["error_count"]))
        print("devices   layout %d, reference %d, matched %d" % tuple(lvs["counts"]["devices"][k] for k in ("layout", "reference", "matched")))
        print("nets      layout %d, reference %d, matched %d" % tuple(lvs["counts"]["nets"][k] for k in ("layout", "reference", "matched")))
        print("pins      layout %d, reference %d, matched %d" % tuple(lvs["counts"]["pins"][k] for k in ("layout", "reference", "matched")))
        print("errors by category: %s" % json.dumps(lvs["category_error_counts"], sort_keys=True))
    checks = {}
    reports = [("drc", STEM + ".drc"), ("lvs", STEM + ".lvs")]
    rail_lvs = block_result["lvs_railvdd"]
    if rail_lvs is not None:
        reports.append(("lvs", STEM + ".lvs-railvdd"))
    for command, stem in reports:
        checks["%s --check %s" % (command, stem)] = klt.check(command, record / (stem + ".json"))
    lint = klt.lint(sorted(str(rel(p)) for p in record.glob("*.json")))
    print("== record ==")
    print("directory: %s" % rel(record))
    for name, code in checks.items():
        print("%-48s exit %d" % (name, code))
    print("env-provenance lint-envelope: exit %d" % lint.returncode)
    if lint.returncode != 0:
        print(lint.stdout.strip()[-600:])
    if any(checks.values()) or lint.returncode != 0:
        raise SetupError("the record does not re-verify or lint clean (see above); it is not a result")
    straps = grid_ok(grid)
    clean = drc["status"] == "clean" and block_result["lvs"]["status"] == "match" and straps
    verdict = "clean" if clean else "findings"
    signoff = {
        "schema_version": 1, "kind": STEM + "-drc-lvs", "record_id": record.name,
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        **baseline_identity(hashes, block_result),
        "stream": {"byte_identical": True, "instances": summary["instances"], "masters": summary["masters"],
                   "routing_shapes": summary["routing_shapes"], "labels": summary["labels"],
                   "read_back": [c["id"] for c in stream["read_back"] if c["status"] == "pass"],
                   "klayout_lefdef_reader": stream["oracle"]},
        "supply_grid": grid, "supply_rail_islands": block_result["islands"],
        "lvs_options": LVS_OPTIONS, "rail_reference_pins": list(RAIL_PINS), "waivers": [],
        "envelope_checks": checks, "env_provenance_lint_exit": lint.returncode,
        "verdict": verdict,
    }
    if rail_lvs is None:
        signoff["rail_diagnostic_error"] = block_result["rail_diagnostic_error"]
    save_json(record / "signoff.json", signoff)
    print("== verdict ==")
    print("SIGNOFF_DRC %s" % drc["status"])
    print("SIGNOFF_LVS %s" % block_result["lvs"]["status"])
    print("SIGNOFF_LVS_RAILVDD %s" % (rail_lvs["status"] if rail_lvs else "unavailable"))
    print("SIGNOFF_GRID %s" % ("ok" if straps else "short" if grid["shorts"] else "open"))
    print("SIGNOFF_VERDICT %s" % verdict)
    print("SIGNOFF_EXIT %d" % (0 if clean else 3))
    return 0 if clean else 3


if __name__ == "__main__":
    sys.exit(main())
