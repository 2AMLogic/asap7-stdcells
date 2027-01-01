"""Build and grade the T1 item 11 supply structure and its three controls.

    python3 verification/erc/run_erc.py [--check]

With --check, rebuild each GDS in scratch, byte-compare it with the committed
input and replay its report with klt erc --check --rerun. Both modes enforce
the same coverage and finding requirements.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from klt_interp import klt_python

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
REL = HERE.relative_to(ROOT)
SPEC = REL / "erc_spec.json"
# variant -> (output stem, sole expected finding rule)
CASES = {
    "clean": ("erc", None),
    "no-tap": ("control-no-tap", "erc.missing_tie"),
    "rail-short": ("control-rail-short", "erc.supply_short"),
    "vss-cut": ("control-vss-cut", "erc.unconnected_net"),
}
SUPPLY_CHECKS = {
    'erc.net_connectivity:["VDD"]', 'erc.net_connectivity:["VSS"]',
    'erc.missing_tie:["nwell_tie"]', 'erc.missing_tie:["substrate_tie"]',
    "erc.supply_short", "erc.supply_short.substrate",
}


def run(args):
    return subprocess.run(args, cwd=ROOT, capture_output=True, text=True, check=False)


def build(variant, dst):
    interp = klt_python()
    if interp is None:
        sys.exit("cannot resolve klt's interpreter (klt on PATH?); install klayout-tools or set KLT_PYTHON")
    b = run([interp, "-I", str(REL / "build_erc_structure.py"), str(dst), "--variant", variant])
    if b.returncode:
        sys.exit(f"build {variant} failed: {b.stderr}")


def erc(variant, stem, check):
    gds = REL / f"{stem}.gds"
    report = REL / f"{stem}.json"
    if check:
        with tempfile.TemporaryDirectory() as tmp:
            fresh = Path(tmp) / gds.name
            build(variant, fresh)
            if fresh.read_bytes() != (ROOT / gds).read_bytes():
                sys.exit(f"{gds} differs from the rebuild using current library cells")
        data = json.loads((ROOT / report).read_text())
        # klt replays the paths recorded in the report. Bind it to this case.
        if data["file"]["path"] != str(gds) or data["spec"] != str(SPEC) or data["top"] != "ERC_STRUCTURE":
            sys.exit(f"{report}: wrong layout, spec or top")
        r = run(["klt", "erc", "--check", str(report), "--rerun"])
        print(f"{stem}: --check --rerun exit {r.returncode}")
        if r.returncode:
            sys.exit(r.stdout + r.stderr)
        return data

    build(variant, gds)
    r = run(["klt", "erc", str(gds), str(SPEC), "--top", "ERC_STRUCTURE",
             "--omit-antenna-tables", "--format", "json"])
    # 4 = antenna not checked (no ASAP7 table), 3 = violations on the controls.
    if r.returncode not in (3, 4):
        sys.exit(f"klt erc {variant} exited {r.returncode}: {r.stderr}")
    data = json.loads(r.stdout)
    (ROOT / report).write_text(r.stdout)
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    failures = []
    for variant, (stem, rule) in CASES.items():
        d = erc(variant, stem, args.check)
        fired = sorted({f["rule"] for f in d["erc_findings"]})
        if rule:
            caught = d["erc_status"] == "violations" and fired == [rule]
            print(f"control {variant}: expects {rule}, fired {fired} -> {'CAUGHT' if caught else 'MISSED'}")
            if not caught:
                failures.append(f"control {variant} did not fire exactly {rule}")
            continue
        islands = {n["name"]: n["matched_islands"] for n in d["nets"]}
        coverage = d["erc_coverage"]
        missing = SUPPLY_CHECKS.difference(coverage["checked"])
        print(f"clean: erc_status {d['erc_status']}, islands {islands}, findings {fired}")
        if d["erc_status"] != "clean" or fired or islands != {"VDD": 1, "VSS": 1}:
            failures.append("clean structure is not clean")
        if missing or coverage["skipped"]:
            failures.append(f"incomplete ERC coverage: missing {sorted(missing)}, skipped {coverage['skipped']}")
    for failure in failures:
        print("FAIL:", failure)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
