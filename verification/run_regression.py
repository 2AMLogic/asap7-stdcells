#!/usr/bin/env python3
"""Per-cell DRC/LVS regression harness for asap7-stdcells (stdlib only).

For each cell in cells.json this runs `klt drc` (ASAP7 deck) and `klt lvs`
(inline FinFET extraction against the reference CDL), stores the klt JSON
envelopes under verification/records/<record-id>/ and prints a summary table.
A record names a host location by reference, never by path: the directory klt
is installed in and the klayout binary's directory are `<klt-install>` /
`<klayout-bin>` tags (klt's own scrub_payload), and a path under the checkout
is repo-relative.
Cells with `source: drawn` live in this repo (`layout/`, `design/`); they are
also checked in abutment cases (in a row, flipped row stacks, grid and boundary
checks) and re-drawn from their script to prove the GDS reproduces byte for
byte. A drawn cell with a `threshold` (issue #410) is an LVT or SLVT twin of
another cell: it takes every per-cell check and the abutment cases beside the
RVT inverter, its extracted device classes must be its threshold's, and it
stays out of the library's pair cases, merged stream and library streams. The
`threshold_rows` entries are rows mixing RVT, LVT and SLVT cells that must be
clean; a `drc_row_cut_box` control places a copy of one cell with its marker
cut in the same row and must fire its rule there and only there. It also runs the negative controls: seeded DRC violations (standalone and in an abutted row), a wrong-fin-
count CDL and a grid offset, each of which must be reported as a failure. A DRC box control
that carries `known_drc_gap` is recorded KNOWN-GAP, not MISSED, on a klt older than the
release whose deck declares its rule (regression_cases.control_known_gap).

Everything here is a tool result against the predictive ASAP7 PDK. Nothing is
fabricated or measured.

    python3 verification/run_regression.py --fetch-pdk     # first run
    python3 verification/run_regression.py                 # later runs

Exit codes: 0 every cell passed and every control was caught or is a documented
deck gap (KNOWN-GAP); 1 a cell failed, errored, or a control was missed; 2 setup
problem (no klt, PDK missing or failing its pin, record dir already exists, bad
cells.json).
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent

sys.path.insert(0, str(HERE))  # -I does not add the script dir
from klt_interp import klt_python  # noqa: E402  (shared with design/)
import regression_cases as _rc  # noqa: E402
import regression_verify as _rv  # noqa: E402
from regression_summary import q, summary  # noqa: E402,F401


class SetupError(Exception):
    """Problem with the environment or inputs, not a cell verdict (exit 2)."""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rel(path: Path) -> str:
    return os.path.relpath(path, REPO)


class Klt:
    """Thin wrapper over the klt CLI. Replaced by a fake in the tests."""

    def __init__(self, klt="klt", python=None):
        exe = shutil.which(klt)
        if exe is None:
            raise SetupError(f"`{klt}` not found on PATH (install klayout-tools, or pass --klt)")
        self.exe = exe
        self.python = python or klt_python(exe)
        if self.python is None:
            raise SetupError(f"cannot find klt's interpreter from {exe}; set KLT_PYTHON")

    def _helper(self, *args, stdin=None):
        # klt_helper.py runs under klt's own interpreter (the only place klayout
        # + the packaged deck are importable); the harness itself stays stdlib-only.
        r = subprocess.run([self.python, "-I", str(HERE / "klt_helper.py"), *args], input=stdin,
                           capture_output=True, text=True, cwd=REPO)
        if r.returncode != 0:
            raise SetupError(f"klt helper {args[0]} failed: {r.stderr.strip()}")
        return r.stdout

    def version(self):
        r = subprocess.run([self.exe, "--version"], capture_output=True, text=True)
        return r.stdout.strip().split()[-1] if r.returncode == 0 else "unknown"

    def info(self):
        return json.loads(self._helper("info"))

    def scrub(self, obj):
        """A copy of the JSON payload `obj` through klt's own `env_provenance.scrub_payload`, run under
        klt's interpreter (klt_helper.py `scrub`): the host roots it names replaced by tags."""
        return json.loads(self._helper("scrub", stdin=json.dumps(obj)))

    def extract(self, src, cell, out, inject=None):
        args = ["extract", str(src), cell, str(out)]
        if inject:
            args.append(json.dumps(inject))
        self._helper(*args)

    def place(self, libs, rows, out, top="CASE_TOP", rail_labels=False):
        """Abut rows of (cell, orientation) pairs into one top cell `top`."""
        spec = {"top": top, "libs": {k: str(v) for k, v in libs.items()}, "rows": rows}
        if rail_labels:
            spec["rail_labels"] = True
        self._helper("place", json.dumps(spec), str(out))

    def grid(self, src, cell):
        return json.loads(self._helper("grid", str(src), cell))

    def layers(self, src):
        return json.loads(self._helper("layers", str(src)))

    def vt_markers(self, src):
        """`klt_helper.py vt` summary of a placed stream: merged threshold markers and their pairwise overlaps."""
        return json.loads(self._helper("vt", str(src)))

    def extract_report(self, gds, cell, netlist=None):
        """`klt extract --deck asap7` summary of one cell; the netlist is kept at `netlist` if given."""
        out = ["-o", rel(netlist)] if netlist else ["--no-netlist"]
        r = subprocess.run([self.exe, "extract", rel(gds), "--deck", "asap7", "--top", cell, *out,
                            "--format", "json"], capture_output=True, text=True, cwd=REPO)
        try:
            return json.loads(r.stdout), r.stderr.strip()
        except ValueError:
            return None, (r.stderr.strip() or r.stdout.strip() or f"exit {r.returncode}")

    def redraw(self, script, out):
        """Run a drawing script under klt's interpreter, writing the GDS to `out`."""
        r = subprocess.run([self.python, "-I", str(script), str(out)], capture_output=True, text=True)
        if r.returncode != 0:
            raise SetupError(f"drawing script {rel(Path(script))} failed: {r.stderr.strip()}")

    def lef_check(self, work):
        """Regenerate the LEF from the committed GDS into `work` (it must match the committed file byte
        for byte) and run check_lef.py on the committed LEF. Both run under klt's interpreter."""
        lef = REPO / "layout" / "A7S_75t_R.lef"
        res = {"lef": rel(lef), "reproducible": "ERROR", "check": None, "result": "FAIL"}
        if not lef.is_file():
            res["error"] = f"{rel(lef)} is missing; run design/write_lef.py"
            return res
        res["lef_sha256"] = sha256_file(lef)
        again = work / "A7S_75t_R.regen.lef"
        w = subprocess.run([self.python, "-I", str(REPO / "design" / "write_lef.py"), str(again)],
                           capture_output=True, text=True)
        if w.returncode != 0:
            res["error"] = f"write_lef.py failed: {w.stderr.strip()}"
            return res
        res["reproducible"] = "PASS" if sha256_file(again) == res["lef_sha256"] else "FAIL"
        c = subprocess.run([self.python, "-I", str(HERE / "check_lef.py"), "--format", "json"],
                           capture_output=True, text=True)
        try:
            res["check"] = json.loads(c.stdout)
        except ValueError:
            res["error"] = f"check_lef.py gave no result: {(c.stderr or c.stdout).strip()}"
            return res
        res["result"] = "PASS" if res["reproducible"] == "PASS" and res["check"]["result"] == "PASS" else "FAIL"
        return res

    def run(self, cmd, request):
        """Run `klt <cmd> - --format json` with the request on stdin.

        Returns (envelope or None, error text). The envelope is parsed from
        stdout whatever the exit code, because klt exits nonzero on a verdict.
        """
        r = subprocess.run([self.exe, cmd, "-", "--format", "json"], input=json.dumps(request),
                           capture_output=True, text=True, cwd=REPO)
        try:
            return json.loads(r.stdout), r.stderr.strip()
        except ValueError:
            return None, (r.stderr.strip() or r.stdout.strip() or f"exit {r.returncode}")

    def check(self, cmd, envelope):
        """`klt <cmd> --check <envelope>`: 0 when the envelope's recorded hashes
        match the files it names now, 3 (or nonzero) on drift."""
        r = subprocess.run([self.exe, cmd, "--check", str(envelope)], capture_output=True, text=True, cwd=REPO)
        return r.returncode


def load_cells(path: Path):
    try:
        cfg = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        raise SetupError(f"cannot read {path}: {e}")
    for key in ("pdk", "cells", "controls"):
        if key not in cfg:
            raise SetupError(f"{path}: missing `{key}`")
    return cfg


def pdk_paths(cfg, pdk_dir: Path):
    return {k: pdk_dir / f"lambdapdk-{cfg['pdk']['version']}" / Path(v["member"]).name
            for k, v in cfg["pdk"]["files"].items()}


def fetch_pdk(cfg, pdk_dir: Path):
    """Download the pinned tarball, verify it, copy out only the pinned members."""
    pin = cfg["pdk"]
    print(f"fetching {pin['tarball_url']}")
    with urllib.request.urlopen(pin["tarball_url"], timeout=120) as resp:
        blob = resp.read()
    if hashlib.sha256(blob).hexdigest() != pin["tarball_sha256"]:
        raise SetupError("tarball sha256 does not match the pin; refusing to unpack")
    paths = pdk_paths(cfg, pdk_dir)
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tf:
        for key, spec in pin["files"].items():
            data = tf.extractfile(spec["member"]).read()  # read bytes; never extractall
            paths[key].parent.mkdir(parents=True, exist_ok=True)
            paths[key].write_bytes(data)


def check_pdk(cfg, paths):
    for key, spec in cfg["pdk"]["files"].items():
        p = paths[key]
        if not p.is_file():
            raise SetupError(f"missing {rel(p)}; run with --fetch-pdk")
        if sha256_file(p) != spec["sha256"]:
            raise SetupError(f"{rel(p)} does not match the pinned sha256")


def cdl_subckt(text, cell):
    m = re.search(rf"^\.SUBCKT\s+{re.escape(cell)}\s.*?^\.ENDS", text, re.M | re.S | re.I)
    if not m:
        raise SetupError(f"no .SUBCKT {cell} in the reference CDL")
    return m.group(0)


def wrong_nfin_cdl(src: Path, cell, delta):
    block = cdl_subckt(src.read_text(), cell)
    m = re.search(r"(nmos\w*\s.*?nfin=)(\d+)", block, re.I)
    if not m:
        raise SetupError(f"no NMOS nfin= card in {cell}")
    return block.replace(m.group(0), f"{m.group(1)}{int(m.group(2)) + delta}", 1) + "\n"


def cdl_ports(block):
    """Port names in declaration order, with CDL's case-insensitive spelling."""
    lines = iter(block.upper().splitlines())
    ports = next(lines).split()[2:]
    for line in lines:
        line = line.lstrip()
        if not line or line.startswith("*"):
            continue
        if not line.startswith("+"):
            break
        ports.extend(line[1:].split())
    return ports


def signal_pins(ports):
    return [pin for pin in ports if pin not in ("VDD", "VSS")]


def pinswap_cdl(block, cell):
    """Return the rewritten CDL and the two pins exchanged on its MOS terminals."""
    lines = block.splitlines()
    pins = cdl_ports(block)
    cards = {}
    for index, line in enumerate(lines):
        fields = line.split()
        if len(fields) >= 6 and fields[0].upper().startswith("M"):
            cards[index] = fields

    pair = signal_pins(pins)[:2]
    if len(cards) == 1:  # On a tie cell both drain and gate are ports.
        pair = [net.upper() for net in next(iter(cards.values()))[1:3]]
    if not cards or len(set(pair)) != 2 or not set(pair).issubset(pins):
        raise SetupError(f"no distinct top-level pin pair for pinswap in {cell}")

    first, second = pair
    swap = {first: second, second: first}
    for index, fields in cards.items():
        fields[1:5] = [swap.get(net.upper(), net) for net in fields[1:5]]
        lines[index] = " ".join(fields)
    return "\n".join(lines) + "\n", (first, second)


def fault_cdl(src: Path, cell, variant):
    """A CDL copy with a single seeded fault, and the swapped pins for `pinswap`.

    `nfin+1` / `nfin-1` change the fin count of the first NMOS card (first PMOS
    card in a cell with no NMOS). `netswap` swaps the gate and source nets of the
    first MOS card whose two differ. `pinswap` renames a pair of ports on every
    MOS card while preserving their names and order on the .SUBCKT line.
    """
    if variant in ("nfin+1", "nfin-1"):
        delta = 1 if variant == "nfin+1" else -1
        try:
            return wrong_nfin_cdl(src, cell, delta), ()
        except SetupError:  # no NMOS (a tie-high cell): change the first PMOS card instead
            block = cdl_subckt(src.read_text(), cell)
            m = re.search(r"(pmos\w*\s.*?nfin=)(\d+)", block, re.I)
            if not m:
                raise
            return block.replace(m.group(0), f"{m.group(1)}{int(m.group(2)) + delta}", 1) + "\n", ()
    if variant == "pinswap":
        return pinswap_cdl(cdl_subckt(src.read_text(), cell), cell)
    if variant != "netswap":
        raise SetupError(f"unknown LVS control variant {variant}")
    block = cdl_subckt(src.read_text(), cell)
    for line in block.splitlines():
        f = line.split()
        if len(f) > 5 and f[0].upper().startswith("M") and f[2] != f[3]:
            f[2], f[3] = f[3], f[2]  # card: name drain gate source bulk model ...
            return block.replace(line, " ".join(f), 1) + "\n", ()
    raise SetupError(f"no MOS card with distinct gate and source in {cell}")


def lvs_control_caught(env, variant, swapped_pins=()):
    """(caught, observed) for an LVS control: it must mismatch in the expected category."""
    if env is None or env.get("status") != "mismatch":
        return False, {"status": (env or {}).get("status")}
    errs = [m for m in env.get("mismatches", []) if m.get("severity") == "error"]
    seen = sorted({m["category"] for m in errs})
    if variant == "pinswap":
        rejected = sorted(
            {
                m["details"]["anchored_top_level_pin"]
                for m in errs
                if m["category"] == "hints.rejected" and (m.get("details") or {}).get("anchored_top_level_pin")
            }
        )
        return bool(set(swapped_pins).intersection(rejected)), {
            "status": env["status"],
            "error_categories": seen,
            "rejected_pins": rejected,
            "category_counts": env.get("category_counts"),
        }
    if variant.startswith("nfin"):
        props = [m["property"] for m in errs if m["category"] == "device.property" and (m.get("property") or {}).get("name") == "nfin"]
        hit = bool(props)
    else:
        props = []
        hit = bool(errs)  # a wiring fault: any error-severity category, listed in the record
    return hit, {"status": env["status"], "error_categories": seen, "nfin": [[p["layout"], p["reference"]] for p in props],
                 "category_counts": env.get("category_counts")}


def threshold_control_caught(env):
    """(caught, observed) for an `lvs_threshold` control: a variant's layout against the same cell's
    CDL at another threshold must mismatch with an error-severity `device.class` entry -- the
    extractor's class is the threshold, not a parameter (klayout-tools FinFETFlavour)."""
    if env is None or env.get("status") != "mismatch":
        return False, {"status": (env or {}).get("status")}
    errs = [m for m in env.get("mismatches", []) if m.get("severity") == "error"]
    classes = []
    for m in errs:
        if m["category"] == "device.class":
            got = re.search(r"layout: (\S+?), reference: (\S+?)\)", m.get("description") or "")
            classes.append({"layout": (m.get("device") or {}).get("layout"), "reference": (m.get("device") or {}).get("reference"),
                            "layout_class": got[1] if got else None, "reference_class": got[2] if got else None})
    observed = {"status": env["status"], "error_categories": sorted({m["category"] for m in errs}),
                "device_class": classes, "category_counts": env.get("category_counts")}
    return bool(classes), observed


def cdl_nfins(cdl: Path, cell):
    """{'nmos': [nfin, ...], 'pmos': [...]} (sorted) over the MOS cards of one CDL cell."""
    out = {"nmos": [], "pmos": []}
    for line in cdl_subckt(cdl.read_text(), cell).splitlines():
        f = line.split()
        m = re.search(r"\bnfin=(\d+)", line, re.I)
        if len(f) > 5 and f[0].upper().startswith("M") and m:
            out["nmos" if f[5].lower().startswith("nmos") else "pmos"].append(int(m.group(1)))
    return {k: sorted(v) for k, v in out.items()}


def reconcile_nfin(klt, gds, cdl, cell, outdir, expect_classes=None):
    """Keep the `klt extract` netlist of a cell and compare its per-device NFIN with the CDL, exactly.

    The device classes the extractor reports are recorded; a threshold variant
    (`expect_classes`) must extract under exactly its threshold's NMOS and PMOS
    classes and no other."""
    netlist = outdir / "extract.spice"
    outdir.mkdir(parents=True, exist_ok=True)
    env, err = klt.extract_report(gds, cell, netlist)
    res = {"id": "nfin-reconcile", "kind": "extract_nfin", "result": "ERROR"}
    if env is None:
        res["error"] = f"klt extract: {err}"
        return res
    save(outdir / "extract.json", record_paths(klt, env))
    got = {"nmos": [], "pmos": []}
    for d in env.get("devices", []):
        got["nmos" if d["class"].lower().startswith("nmos") else "pmos"].append(int(d["params"]["nfin"]))
    got = {k: sorted(v) for k, v in got.items()}
    want = cdl_nfins(cdl, cell)
    classes = sorted({d["class"] for d in env.get("devices", [])})
    res["observed"] = {"extract": got, "cdl": want, "classes": classes}
    res["expected_classes"] = sorted(expect_classes) if expect_classes else None
    res["result"] = "PASS" if got == want and (got["nmos"] or got["pmos"]) and classes_ok(classes, expect_classes) else "FAIL"
    return res


def classes_ok(classes, expect_classes):
    """The extracted classes are exactly the expected ones (any classes when none are expected)."""
    return expect_classes is None or classes == sorted(expect_classes)


def structural_check(klt, gds, cell, expect_layers, outdir):
    """Fill/tap cells: klt extract reports zero devices, and the layer set is the expected one."""
    env, err = klt.extract_report(gds, cell)
    res = {"id": "structure", "kind": "structural", "result": "ERROR"}
    if env is None:
        res["error"] = f"klt extract: {err}"
        return res
    save(outdir / "extract.json", record_paths(klt, env))
    layers = klt.layers(gds)
    res["observed"] = {"device_count": env.get("device_count"), "net_count": env.get("net_count"), "layers": layers}
    res["expected_layers"] = expect_layers
    res["result"] = "PASS" if env.get("status") == "extracted" and env.get("device_count") == 0 and layers == expect_layers else "FAIL"
    return res


def inject_spec(ctl):
    """The `klt_helper.py` `extract` inject argument of a box-injecting or box-cutting control.

    `box_dbu` is one box; `boxes_dbu` is several on the same layer, for a defect
    no single convex box can make (ACTIVE.A.1B's enclosed hole needs a frame).
    `shapes_dbu` is several `{"layer", "boxes"}` groups, for a rule that needs
    two layers at once (a via and the metal that encloses it); the control's
    own `layer` is then not read. `cut_box_dbu` removes one box from the layer
    instead of adding any: a threshold rule's clean case is a marker that must
    enclose ACTIVE or pass a gate, and the broken case is that marker trimmed,
    which no added shape makes without tripping the rules of other layers.
    """
    forms = [k for k in ("box_dbu", "boxes_dbu", "shapes_dbu", "cut_box_dbu") if k in ctl]
    if len(forms) != 1:
        raise SetupError(f"control {ctl['id']}: needs exactly one of `box_dbu`, `boxes_dbu`, `shapes_dbu`, `cut_box_dbu`")
    if "shapes_dbu" in ctl:
        try:
            return {"groups": [{"layer": g["layer"], "boxes": g["boxes"]} for g in ctl["shapes_dbu"]]}
        except (KeyError, TypeError) as e:
            raise SetupError(f"control {ctl['id']}: each `shapes_dbu` entry needs `layer` and `boxes`") from e
    if "boxes_dbu" in ctl:
        return {"layer": ctl["layer"], "boxes": ctl["boxes_dbu"]}
    if "cut_box_dbu" in ctl:
        return {"layer": ctl["layer"], "cut_box": ctl["cut_box_dbu"]}
    return {"layer": ctl["layer"], "box": ctl["box_dbu"]}


def drc_request(gds, info):
    return {"file": rel(gds), "engine": "klayout", "deck_file": info["deck_path"],
            "expect_rule_categories": info["rule_count"]}


GRID_RULES = {"FIN.Y": "FIN.GRID.1", "GATE.X": "GATE.GRID.1"}


def run_grid_checks(klt, info, gds, cell, out):
    """Record the scripted checks and origin-enabled deck run on the same GDS."""
    chk = klt.grid(gds, cell)
    save(out / "checks.json", chk)
    request = drc_request(gds, info)
    request["deck_vars"] = {"fin_y_origin_nm": "10", "gate_x_origin_nm": "17"}
    request["expect_rule_categories"] += len(GRID_RULES)
    env, err = run_one(klt, "drc", request, out, "drc")
    if verdict_drc(env) == "ERROR":
        raise SetupError(f"grid DRC: {err or (env or {}).get('status')}")
    if (env.get("coverage_assertion") or {}).get("satisfied") is not True:
        raise SetupError(f"grid DRC did not confirm {request['expect_rule_categories']} rule categories")
    return {"status": chk["status"], "failed": chk["failed"],
            "drc_status": env["status"], "rule_counts": env["rule_counts"]}


def lvs_request(gds, cdl, cell, options, reference_top=None):
    """`klt lvs` request of one cell against a CDL; `reference_top` names another subcircuit
    when the reference is not this cell's own (an `lvs_threshold` control's CDL)."""
    return {"layout": {"file": rel(gds), "deck": "asap7", "top": cell},
            "reference": {"netlist": rel(cdl), "top": reference_top or cell}, "options": options}


def verdict_drc(env):
    if env is None:
        return "ERROR"
    return {"clean": "PASS", "violations": "FAIL"}.get(env.get("status"), "ERROR")


def verdict_lvs(env):
    if env is None:
        return "ERROR"
    return {"match": "PASS", "mismatch": "FAIL"}.get(env.get("status"), "ERROR")


def pin_anchor_error(env, cell, cdl):
    """Explain why a per-cell match lacks the pin-name evidence of decision 0017."""
    anchoring = env.get("top_level_pin_anchoring") or {}
    if anchoring.get("enabled") is not True or anchoring.get("anchored_pin_count", 0) < 1:
        return "klt lvs matched without anchoring any top-level pins"
    if cell["source"] == "drawn":
        declared = cdl_ports(cdl_subckt(cdl.read_text(), cell["name"]))
        anchored = set()
        for entry in env.get("mismatches", []):
            if entry.get("category") == "topology.top_level_pins_anchored":
                anchored.update((entry.get("details") or {}).get("pins") or [])
        missing = sorted(set(signal_pins(declared)) - anchored)
        if missing:
            return f"klt lvs matched without anchoring declared signal pins: {', '.join(missing)}"
    return None


def save(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n")


def repo_relative(obj):
    """Rewrite strings under this checkout to repo-relative paths.

    klt echoes the layout it was given as an absolute path (the checkout that
    ran it), which fails `klt env-provenance lint-envelope` on any other
    checkout. Hashes and every other field pass through unchanged.
    """
    prefix = str(REPO) + os.sep
    if isinstance(obj, str):
        return os.path.relpath(obj, REPO) if obj.startswith(prefix) else obj
    if isinstance(obj, list):
        return [repo_relative(v) for v in obj]
    if isinstance(obj, dict):
        return {k: repo_relative(v) for k, v in obj.items()}
    return obj


def record_paths(klt, obj):
    """Rewrite the host paths a klt payload carries, for a committed record.

    klt's own `scrub_payload` first (Klt.scrub): the running klt's install directory and a
    recorded `environment.klayout_binary`'s directory become `<klt-install>` / `<klayout-bin>`
    tags, so a record taken under one install lints clean against any other without widening
    the signoff lint's allow-prefix (operator ruling on issue #110, 2026-12-06), and still
    re-verifies: `klt drc --check` resolves the deck by its recorded name and content hash
    when the recorded path does not exist. Then the checkout prefix, through repo_relative:
    the scrub runs first so a klt installed under the checkout is tagged, not written as a
    repo-relative path that exists in no other checkout.
    """
    return repo_relative(klt.scrub(obj))


def run_one(klt, cmd, request, outdir: Path, stem):
    save(outdir / f"{stem}.request.json", record_paths(klt, request))
    env, err = klt.run(cmd, request)
    if env is not None:
        env = record_paths(klt, env)
        save(outdir / f"{stem}.json", env)
    else:
        (outdir / f"{stem}.error.txt").write_text(err + "\n")
    return env, err


def _host():
    """This module, as the sibling modules' `h`: HERE, REPO, SetupError and the
    helpers are looked up on it at call time, so rebinding them here is honoured."""
    return sys.modules[__name__]


# Case runners live in regression_cases.py; these wrappers bind _host().


def run_drc_case(klt, info, cgds, outdir, res, labels=None, observed=None):
    return _rc.run_drc_case(_host(), klt, info, cgds, outdir, res, labels=labels, observed=observed)


def run_library_cases(klt, info, work, out, name, libs, names, neighbour, tap):
    return _rc.run_library_cases(_host(), klt, info, work, out, name, libs, names, neighbour, tap)


def cell_files(cell, paths):
    return _rc.cell_files(_host(), cell, paths)


def control_inputs(klt, ctl, base_gds, base_cdl, reference_cdl=None, row=None):
    return _rc.control_inputs(_host(), klt, ctl, base_gds, base_cdl, reference_cdl=reference_cdl, row=row)


def run_abutment_cases(klt, info, work, out, name, libs, neighbour, with_self_row=False):
    return _rc.run_abutment_cases(_host(), klt, info, work, out, name, libs, neighbour, with_self_row)


def run_merged(klt, info, work, record, libs, names, neighbour, tap):
    return _rc.run_merged(_host(), klt, info, work, record, libs, names, neighbour, tap)


def library_cdl(cells):
    return _rc.library_cdl(_host(), cells)


def write_library_streams(klt, cfg):
    return _rc.write_library_streams(_host(), klt, cfg)


def run_library(klt, cfg, out):
    return _rc.run_library(_host(), klt, cfg, out)


# `--verify` lives in regression_verify.py.
def derived_plan(klt, cfg, paths, needed=()):
    return _rv.derived_plan(_host(), klt, cfg, paths, needed)


def verify(args, klt=None):
    return _rv.verify(_host(), args, klt)


def _default_jobs() -> int:
    return min(4, os.cpu_count() or 1)


def run(args, klt=None):
    jobs = getattr(args, "jobs", None)
    if jobs is None:
        jobs = _default_jobs()
    if jobs < 1:
        raise SetupError(f"--jobs must be >= 1 (got {jobs})")
    cfg = load_cells(Path(args.cells))
    pdk_dir = HERE / ".pdk"
    if args.fetch_pdk:
        fetch_pdk(cfg, pdk_dir)
    paths = pdk_paths(cfg, pdk_dir)
    check_pdk(cfg, paths)
    klt = klt or Klt(args.klt)
    info = klt.info()
    klt_version = klt.version()
    cell_lvs_options = {**cfg["lvs_options"], **cfg.get("cell_lvs_options", {})}
    by_name = {c["name"]: c for c in cfg["cells"]}
    # The library roster is the RVT drawn cells; a threshold variant (issue #410) is drawn
    # and checked like any of them, but is not a library cell: no pair case, merged stream,
    # library stream or library LVS row carries one.
    drawn_names = [c["name"] for c in _rc.library_cells(cfg)]
    drawn_libs = {n: REPO / by_name[n]["gds"] for n in drawn_names}
    inv, tap = cfg.get("library_neighbour"), cfg.get("library_tap")
    for c in cfg["cells"]:
        if c["source"] == "drawn":
            for key in ("gds", "cdl", "script"):
                if key == "cdl" and c.get("cdl") is None and c.get("lvs_na"):
                    continue  # a device-free drawn cell (fill, tap) has no CDL, with the reason recorded
                if not c.get(key) or not (REPO / c[key]).is_file():
                    raise SetupError(f"drawn cell {c['name']}: `{key}` is missing or not a file in the repo")

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    record_id = args.record_id or f"{stamp}-klt{re.sub(r'[^0-9A-Za-z.]', '_', klt_version)}"
    record = HERE / "records" / record_id
    try:
        record.mkdir(parents=True, exist_ok=False)  # records are append-only
    except FileExistsError:
        raise SetupError(f"record {rel(record)} already exists; records are never overwritten")
    work = HERE / ".work"
    work.mkdir(exist_ok=True)

    def _run_cell(cell):
        name, out = cell["name"], record / cell["name"]
        row = {"cell": name, "source": cell["source"], "drc": "ERROR", "lvs": "ERROR"}
        cell_ok = True
        gds, src_cdl = cell_files(cell, paths)
        request = drc_request(gds, info)
        if cell["source"] == "drawn":
            row["files_sha256"] = {k: sha256_file(REPO / cell[k]) for k in ("gds", "cdl", "script") if cell.get(k)}
            try:
                again = work / f"{name}.redrawn.gds"
                klt.redraw(REPO / cell["script"], again)
                row["reproducible"] = "PASS" if sha256_file(again) == row["files_sha256"]["gds"] else "FAIL"
            except SetupError as e:
                row["reproducible"] = "ERROR"
                row["error"] = str(e)
            cell_ok &= row["reproducible"] == "PASS"
        else:
            request["top"] = name
        env, err = run_one(klt, "drc", request, out, "drc")
        row["drc"] = verdict_drc(env)
        row["drc_envelope"] = env
        if env is None:
            row["error"] = f"klt drc: {err}"
        if cell.get("known_drc_gap"):
            # A documented tool gap: an error is expected, a verdict is news.
            row["known_drc_gap"] = cell["known_drc_gap"]
            row["drc"] = "KNOWN-GAP" if row["drc"] == "ERROR" else f"UNEXPECTED-{row['drc']}"
            if row["drc"] == "KNOWN-GAP":
                row.pop("error", None)
        if cell["cdl"] is None:
            row["lvs"] = "n/a"
            row["lvs_na"] = cell["lvs_na"]
            if cell.get("structure"):
                st = structural_check(klt, gds, name, sorted(cell["structure"]["layers"]), out)
                row["structure"] = st
                cell_ok &= st["result"] == "PASS"
        else:
            env, err = run_one(klt, "lvs", lvs_request(gds, src_cdl, name, cell_lvs_options), out, "lvs")
            row["lvs"] = verdict_lvs(env)
            if row["lvs"] == "PASS":
                anchor_error = pin_anchor_error(env, cell, src_cdl)
                if anchor_error:
                    row["lvs"] = "FAIL"
                    row["error"] = anchor_error
            row["lvs_envelope"] = env
            if env is None:
                row["error"] = f"klt lvs: {err}"
            if cell["source"] == "drawn":
                vt = cell.get("threshold")
                nf = reconcile_nfin(klt, gds, src_cdl, name, out,
                                    expect_classes=[f"nmos_{_rc.VT_CLASS[vt]}", f"pmos_{_rc.VT_CLASS[vt]}"] if vt else None)
                row["nfin_reconcile"] = nf
                cell_ok &= nf["result"] == "PASS"
        verdict = cell.get("abutment_verdict")
        if verdict:
            # Decision 0007: the standalone result stays recorded (row["drc"]); the cell's
            # DRC verdict is its abutment cases, because a one-pitch cell cannot meet the
            # width rules alone. Nothing is skipped or waived.
            row["abutment_verdict"] = verdict["decision"]
            neighbour = verdict["neighbour"]
            libs = {name: gds, neighbour: cell_files(by_name[neighbour], paths)[0]}
            row["cases"] = run_abutment_cases(klt, info, work, out, name, libs, neighbour, with_self_row=True)
            passed = all(c["result"] == "PASS" for c in row["cases"])
            row["drc_standalone"] = row["drc"]
            row["drc"] = f"{row['drc_standalone']} standalone / {'PASS' if passed else 'FAIL'} abutted"
            cell_ok &= passed and row["drc_standalone"] in ("PASS", "FAIL")
            cell_ok &= row["lvs"] in ("PASS", "n/a")
        else:
            cell_ok &= row["drc"] in ("PASS", "KNOWN-GAP") and row["lvs"] in ("PASS", "n/a")

        if cell["source"] == "drawn":
            if not verdict:  # a cell with an abutment verdict (decision 0007) has just run its cases
                row["cases"] = []
                neighbour = cell.get("neighbour", name)
                libs = {name: gds, neighbour: cell_files(by_name[neighbour], paths)[0]}
                row["cases"] += run_abutment_cases(klt, info, work, out, name, libs, neighbour)
                cell_ok &= all(c["result"] == "PASS" for c in row["cases"])
            if not _rc.is_variant(cell) and inv in drawn_libs and tap in drawn_libs:
                lib_cases = run_library_cases(klt, info, work, out, name, drawn_libs, drawn_names, inv, tap)
                row["cases"] += lib_cases
                cell_ok &= all(c["result"] == "PASS" for c in lib_cases)
            res = {"id": "case5-grid", "kind": "grid_check", "result": "ERROR"}
            row["cases"].append(res)
            try:
                obs = run_grid_checks(klt, info, gds, name, out / "cases" / "case5-grid")
                res["observed"] = obs
                on_grid = not any(obs["rule_counts"].get(rule, 0) for rule in GRID_RULES.values())
                res["result"] = "PASS" if obs["status"] == "pass" and on_grid else "FAIL"
            except SetupError as e:
                res["error"] = str(e)
            cell_ok &= res["result"] == "PASS"
        return row, cell_ok

    selected_cells = [c for c in cfg["cells"] if not args.only or c["name"] in args.only]
    if jobs > 1 and len(selected_cells) > 1:
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(jobs, len(selected_cells))) as pool:
            cell_results = list(pool.map(_run_cell, selected_cells))
    else:
        cell_results = [_run_cell(c) for c in selected_cells]
    rows = [row for row, _ in cell_results]
    ok = all(cell_ok for _, cell_ok in cell_results)
    rows_by_name = {r["cell"]: r for r in rows}
    # The threshold rows (issue #410) run before the controls: a row control's clean
    # counterpart is the recorded clean row.
    rows_by_id = {r["id"]: r for r in _rc.run_threshold_rows(
        _host(), klt, info, work, record, cfg, paths, selected=set(args.only) if args.only else None)}
    threshold_rows = list(rows_by_id.values())
    ok &= all(r["result"] == "PASS" for r in threshold_rows)
    row_defs = {r["id"]: r for r in cfg.get("threshold_rows", [])}  # the cells.json entries the results were run from

    def control_files(ctl, base_gds, base_cdl):
        """`control_inputs` with the context a threshold control reads from cells.json:
        the reference cell's CDL (`lvs_threshold`) or the row a cut copy is placed in."""
        reference = _rc.reference_cdl(_host(), cfg, paths, ctl) if ctl["kind"] == "lvs_threshold" else None
        if ctl["kind"] == "drc_row_cut_box" and ctl["row"] not in rows_by_id:
            raise SetupError(f"control {ctl['id']}: threshold row {ctl['row']!r} is not a `threshold_rows` entry "
                             f"of cells.json, or was not run")
        row = _rc.threshold_row_libs(_host(), cfg, paths, row_defs[ctl["row"]]) if ctl["kind"] == "drc_row_cut_box" else None
        return control_inputs(klt, ctl, base_gds, base_cdl, reference_cdl=reference, row=row)

    def _run_control(ctl):
        out = record / "controls" / ctl["id"]
        res = {"id": ctl["id"], "kind": ctl["kind"], "base_cell": ctl["base_cell"], "result": "ERROR"}
        try:
            if ctl["base_cell"] not in by_name:
                raise SetupError(f"control {ctl['id']}: base_cell {ctl['base_cell']!r} is not a cell of cells.json")
            base_gds, base_cdl = cell_files(by_name[ctl["base_cell"]], paths)
            if ctl["kind"] in ("drc_inject_box", "drc_cut_box", "drc_abutted", "drc_row_cut_box"):
                name = ctl["base_cell"]
                expect_rule = ctl["expect_rule"]
                gap = _rc.control_known_gap(ctl, info.get("rules"), klt_version)
                drc_gds, _, _ = control_files(ctl, base_gds, base_cdl).build()
                clean_row = rows_by_name.get(name, {})
                if ctl["kind"] == "drc_abutted":
                    clean_case = next((c for c in clean_row.get("cases", []) if c["id"] == "case1-self-row"), {})
                    fires_on_clean_cell = clean_case.get("result") != "PASS"
                elif ctl["kind"] == "drc_row_cut_box":
                    # The same placement, intact: the rule must be absent from the clean row's counts.
                    clean = (rows_by_id[ctl["row"]].get("observed") or {}).get("rule_counts") or {}
                    fires_on_clean_cell = expect_rule in clean
                else:
                    clean = clean_row.get("drc_envelope") or {}
                    fires_on_clean_cell = expect_rule in clean.get("rule_counts", {})

                env, err = run_one(klt, "drc", drc_request(drc_gds, info), out, "drc")
                rules = (env or {}).get("rule_counts", {})
                res["observed"] = {"status": (env or {}).get("status"), "rule_counts": rules}
                res["expect_rule"] = expect_rule
                res["fires_on_clean_cell"] = fires_on_clean_cell
                if ctl["kind"] == "drc_row_cut_box":
                    res["row"] = ctl["row"]
                res["result"] = ("CAUGHT" if verdict_drc(env) == "FAIL" and expect_rule in rules
                                  and not fires_on_clean_cell else "MISSED")
                if gap and env is not None and expect_rule not in rules and not fires_on_clean_cell:
                    # A documented deck gap, not a catch: the control ran, and this deck does not
                    # implement its rule. It stays in the set for a deck that does.
                    res["result"], res["known_drc_gap"] = "KNOWN-GAP", gap
            elif ctl["kind"] == "grid_offset":
                check = ctl["expect_check"]
                if check not in GRID_RULES:
                    raise SetupError(f"no grid-origin deck rule for {check}")
                rule = GRID_RULES[check]
                gds, _, _ = control_inputs(klt, ctl, base_gds, base_cdl).build()
                obs = run_grid_checks(klt, info, gds, ctl["base_cell"], out)
                res.update(observed=obs, expect_check=check, expect_rule=rule)
                caught = (check in obs["failed"] and obs["drc_status"] == "violations"
                          and obs["rule_counts"].get(rule, 0) > 0)
                res["result"] = "CAUGHT" if caught else "MISSED"
            elif ctl["kind"] == "lvs_fault":
                layout, cdl, swapped_pins = control_inputs(klt, ctl, base_gds, base_cdl).build()
                env, _ = run_one(klt, "lvs", lvs_request(layout, cdl, ctl["base_cell"], cell_lvs_options), out, "lvs")
                caught, res["observed"] = lvs_control_caught(env, ctl["variant"], swapped_pins)
                res["variant"] = ctl["variant"]
                res["result"] = "CAUGHT" if caught else "MISSED"
            elif ctl["kind"] == "lvs_threshold":
                layout, cdl, _ = control_files(ctl, base_gds, base_cdl).build()
                env, err = run_one(klt, "lvs", lvs_request(layout, cdl, ctl["base_cell"], cell_lvs_options, ctl["reference_cell"]), out, "lvs")
                if env is None:
                    res["error"] = f"klt lvs: {err}"
                else:
                    caught, res["observed"] = threshold_control_caught(env)
                    res["reference_cell"] = ctl["reference_cell"]
                    res["result"] = "CAUGHT" if caught else "MISSED"
            else:
                gds, cdl, _ = control_inputs(klt, ctl, base_gds, base_cdl).build()
                env, _ = run_one(klt, "lvs", lvs_request(gds, cdl, ctl["base_cell"], cell_lvs_options), out, "lvs")
                res["observed"] = {"status": (env or {}).get("status"), "category_counts": (env or {}).get("category_counts")}
                res["result"] = "CAUGHT" if verdict_lvs(env) == "FAIL" else "MISSED"
        except SetupError as e:
            res["error"] = str(e)
        return res, res["result"] in ("CAUGHT", "KNOWN-GAP")

    selected_controls = [ctl for ctl in _rc.expand_controls(cfg) if not args.only or ctl["base_cell"] in args.only]
    if jobs > 1 and len(selected_controls) > 1:
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(jobs, len(selected_controls))) as pool:
            ctl_results = list(pool.map(_run_control, selected_controls))
    else:
        ctl_results = [_run_control(ctl) for ctl in selected_controls]
    controls = [res for res, _ in ctl_results]
    ok &= all(ctl_ok for _, ctl_ok in ctl_results)

    merged = None
    if not args.only and inv in drawn_libs and tap in drawn_libs:
        merged = run_merged(klt, info, work, record, drawn_libs, drawn_names, inv, tap)
        ok &= merged["result"] == "PASS"

    library = None
    if not args.only and any(c["source"] == "drawn" for c in cfg["cells"]):
        library = run_library(klt, cfg, record / "library")
        ok &= library["result"] == "PASS"

    lef = None
    if any(c["source"] == "drawn" for c in cfg["cells"]):
        lef = klt.lef_check(work)  # a boundary redraw fails here until the LEF is regenerated
        ok &= lef["result"] == "PASS"

    drawn = {c["name"] for c in cfg["cells"] if c["source"] == "drawn"}
    fired = sorted({r for c in controls if c["base_cell"] in drawn and c["result"] == "CAUGHT"
                    for r in (c.get("observed") or {}).get("rule_counts", {})})
    pinned = sorted({c["expect_rule"] for c in controls if c["result"] == "CAUGHT" and c.get("expect_rule")})
    incidental = sorted(set(fired) - set(pinned))
    families = _rc.family_coverage(cfg, fired) if drawn and not args.only else None
    if families is not None:
        ok &= not families["families_without_control"]
    manifest = {
        "record_id": record_id,
        "utc": stamp,
        "statement": "Predictive-PDK layout/DRC/LVS tool results only. Not fabricated, not measured.",
        "klt_version": klt_version,
        "klayout_version": info["klayout"],
        "pdk": {k: cfg["pdk"][k] for k in ("name", "version", "asap7_release", "tarball_sha256")},
        "pdk_files_sha256": {k: v["sha256"] for k, v in cfg["pdk"]["files"].items()},
        "deck": {"path": record_paths(klt, info["deck_path"]), "rule_categories": info["rule_count"]},
        "overall": "PASS" if ok else "FAIL",
        "cells": [{k: v for k, v in r.items() if not k.endswith("_envelope")} for r in rows],
        "controls": controls,
        "threshold_rows": threshold_rows,
        "merged_stream": merged,
        "family_coverage": families,
        "library": library,
        "lef": lef,
        "drawn_rules_fired_by_controls": fired,
        "drawn_rules_exercised_incidentally": incidental,
        "drawn_rules_unexercised": sorted(set(info.get("rules", [])) - set(fired)) if drawn else [],
    }
    if merged:
        merged.pop("envelope", None)
    save(record / "manifest.json", manifest)
    (record / "summary.md").write_text(summary(manifest, rows))
    print((record / "summary.md").read_text())
    return 0 if ok else 1



def main(argv=None, klt=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--cells", default=str(HERE / "cells.json"))
    ap.add_argument("--fetch-pdk", action="store_true", help="download and verify the pinned PDK files first")
    ap.add_argument("--klt", default="klt", help="klt executable (default: klt on PATH)")
    ap.add_argument("--record-id", help="record directory name (default: UTC time + klt version)")
    ap.add_argument("--only", action="append", help="run just this cell (repeatable)")
    ap.add_argument("--jobs", "-j", type=int, default=_default_jobs(),
                    help="parallel worker threads for per-cell and per-control runs (default: min(4, cpu_count); 1 = serial)")
    ap.add_argument("--verify", metavar="RECORD_DIR", help="re-check a committed record with klt --check")
    args = ap.parse_args(argv)
    try:
        return verify(args, klt) if args.verify else run(args, klt)
    except SetupError as e:
        print(f"setup error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
