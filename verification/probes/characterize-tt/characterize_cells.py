"""Extract the drawn cells, run one pinned klt characterize request per cell,
and collect the requests, netlists, reports and emitted libraries in records/.
Invoked by run_cells.sh with the klt interpreter.
"""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "verification"), str(ROOT / "design")]
import bsimcmg_env as env
from a7s_logic import CELLS
from write_liberty import FUNC

# Drawn cell -> (shipped RVT TT library family, reference cell).
REFERENCES = {
    "BUFx1": ("INVBUF", "BUFx2"),
    "AND2x1": ("SIMPLE", "AND2x2"),
    "OR2x1": ("SIMPLE", "OR2x2"),
    "NOR2x1": ("SIMPLE", "NOR2x1"),
    "XOR2x1": ("SIMPLE", "XOR2x1"),
    "XNOR2x1": ("SIMPLE", "XNOR2x1"),
    "NAND3x1": ("SIMPLE", "NAND3x1"),
    "NOR3x1": ("SIMPLE", "NOR3x1"),
    "AOI21x1": ("AO", "AOI21x1"),
    "OAI21x1": ("OA", "OAI21x1"),
    "AOI22x1": ("AO", "AOI22x1"),
    "OAI22x1": ("OA", "OAI22x1"),
}
SLEWS_PS = (5, 10, 20, 40)
LOADS_FF = (0.72, 1.44, 2.88, 5.76)


def prepare(cell, work, records):
    name = f"{cell}_A7S_75t_R"
    gds = ROOT / "layout" / f"{name}.gds"
    adapted = env.extract_adapted(gds, name, records / f"{cell}.extract.spice")
    subckt, terminals = env.subckt_pins(adapted, name)
    inputs, output, _ = CELLS[cell]
    power = {"vdd": "VDD", "gnd": "VSS", "bulk_gnd": "vsubs"}
    if set(terminals) != {*inputs, output, *power.values()}:
        raise ValueError(f"{cell}: unexpected extracted terminals {terminals}")
    spice = work / f"{cell}.osdi.spice"
    spice.write_text(adapted)
    shutil.copy(spice, records)
    pins = [{"name": pin, "direction": "input"} for pin in inputs]
    pins.append({"name": output, "direction": "output", "function": FUNC[cell]})
    request = {
        "cell": {"name": name, "subckt": subckt, "netlist": spice.name,
                 "pins": pins, "power_pins": power},
        "corner": {"name": "TT_0p70V_25C", "process": "tt", "supply_v": 0.7,
                   "temperature_c": 25},
        "grid": {"input_transition_ns": [s / 1000 for s in SLEWS_PS],
                 "output_load_pf": [c / 1000 for c in LOADS_FF]},
        "models": {"lib": "asap7_bsimcmg.lib"},
        "options": {"osdi_preload": [str(work / "bsimcmg.osdi")]},
        "output": {"lib": f"{cell}/{cell}.lib"},
    }
    path = work / f"{cell}.request.json"
    path.write_text(json.dumps(request, indent=2) + "\n")
    shutil.copy(path, records)
    return f"{hashlib.sha256(gds.read_bytes()).hexdigest()}  layout/{gds.name}\n"


def characterize(cell, work, records):
    out = work / cell
    lib = out / f"{cell}.lib"
    result = subprocess.run(
        ["klt", "characterize", work / f"{cell}.request.json", "-o", out,
         "--lib", lib, "--backend", "local", "--keep-artifacts", "--format", "json"],
        capture_output=True, text=True,
    )
    (work / f"{cell}.stderr.txt").write_text(result.stderr)
    report = result.stdout
    if result.returncode:
        # On a failed sweep klt writes its JSON error to stderr, sometimes
        # after simulator messages. Keep the error and continue with other cells.
        if not report.strip():
            report = result.stderr[result.stderr.find("{"):]
        if not report.strip() or "error" not in json.loads(report):
            raise RuntimeError(f"{cell}: missing klt error document; see {work}/{cell}.stderr.txt")
    else:
        json.loads(report)
        shutil.copy(lib, records)
    (records / f"{cell}.report.json").write_text(report)
    print(f"{cell}: klt characterize exit {result.returncode}", flush=True)


def main(scratch, pdk):
    work, records = scratch / "run", scratch / "records"
    env.write_corner_lib({"tt": pdk / "asap7/base/spice/hspice/7nm_TT_160803.pm"},
                         work / "asap7_bsimcmg.lib")
    hashes = []
    for cell in REFERENCES:
        hashes.append(prepare(cell, work, records))
        characterize(cell, work, records)
    (records / "drawn-gds.sha256").write_text("".join(hashes))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
