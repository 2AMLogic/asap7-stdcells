"""Bring-up smoke: one shipped cell, extracted by klt, simulated with BSIM-CMG.

Builds a single-corner (TT) `klt sim` request for INVx1 from a cell-only GDS
(`klt clip`), the pinned `7nm_TT_160803.pm` card file and a compiled
bsimcmg.osdi, and writes it to <workdir>/req.json. Then run:
    klt sim <workdir>/req.json --backend local -o <workdir>/report.json
Run with the klt tool's Python (it carries klayout_tools).

usage: bsimcmg_smoke.py <cell.gds> <7nm_TT_160803.pm> <bsimcmg.osdi> <workdir>
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bsimcmg_env as env  # noqa: E402

gds, pm, osdi, work = sys.argv[1:5]
work = Path(work)
work.mkdir(parents=True, exist_ok=True)
cell = "INVx1_ASAP7_75t_R"
# No well tie (tie_well=False): the recorded bring-up run (spec/bringup.md)
# simulated the shipped INVx1 as extracted, so its deck must not change.
(work / "inv.osdi.spice").write_text(
    env.extract_adapted(gds, cell, work / "inv.spice", tie_well=False)
)
env.write_corner_lib({"tt": pm}, work / "asap7_bsimcmg.lib")
ramp = "PWL(0 0 100p 0 120p 0.7 300p 0.7 320p 0 500p 0)"
(work / "body.spice").write_text(
    f".include {work / 'inv.osdi.spice'}\nVdd vdd 0 0.7\nVin a 0 {ramp}\n"
    f"Xinv a vdd vdd 0 y 0 {cell}\nCl y 0 1f\n"
)
req = {
    "netlist": "body.spice",
    "models": {"lib": "asap7_bsimcmg.lib"},
    "analysis": {"kind": "tran", "args": "1p 500p"},
    "corners": {"process": ["tt"], "supply_v": {"vdd": [0.7]}, "temperature_c": [25]},
    "measurements": [
        {"name": "vout_low", "spice": ".meas tran vout_low FIND v(y) AT=290p"},
        {"name": "vout_high", "spice": ".meas tran vout_high FIND v(y) AT=490p"},
        {
            "name": "tpd_fall",
            "spice": ".meas tran tpd_fall TRIG v(a) VAL=0.35 RISE=1 "
            "TARG v(y) VAL=0.35 FALL=1",
        },
    ],
    "options": {"osdi_preload": [str(osdi)]},
}
(work / "req.json").write_text(json.dumps(req, indent=1))
print(f"wrote {work / 'req.json'}")
