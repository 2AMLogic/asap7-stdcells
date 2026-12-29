#!/usr/bin/env python3
"""Draw INVx2_A7S_75t_R into layout/INVx2_A7S_75t_R.gds (decisions 0003, 0006, 0008).

Run under klt's interpreter (it is the one that has `klayout.db`):

    "$(head -1 "$(command -v klt)" | cut -c3-)" -I design/draw_INVx2_A7S_75t_R.py [out.gds]

Two parallel three-fin fingers per device on one continuous diffusion (no gate at
site 2), so each path is 2 x 3 = 6 fins against the 3 of INVx1 (NFIN=6 per device).
Gates at sites 1 and 3 (both A). NMOS: VSS-A-Y-A-VSS. PMOS: VDD-A-Y-A-VDD. Y is the
shared middle region; the two gate contacts are tied on an M2 link at y 144.
Shared helpers: design/a7s_common.py. Topology as drawn: design/INVx2_A7S_75t_R.cdl.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I does not add the script dir
from a7s_common import *  # noqa: F401,F403

CELL = "INVx2_A7S_75t_R"
W = 270


def build(name=CELL):
    d = CellDraw(name, W)
    frame(d, live=[1, 3], dummies=[0, 4], spans=[(46, 224)])
    contact54(d, "N", 54, 36)            # VSS
    stub(d, "N", 36)
    contact54(d, "P", 54, 36)            # VDD
    stub(d, "P", 36)
    contact54(d, "N", 144, 144)          # Y
    contact54(d, "P", 144, 144)
    m1(d, 144, 36, 162, 234)
    contact54(d, "N", 216, 216)          # VSS
    stub(d, "N", 216)
    contact54(d, "P", 216, 216)          # VDD
    stub(d, "P", 216)
    gate_link(d, 1, row=144)
    gate_link(d, 3, row=144)
    link(d, 144, [72, 180])
    for text, x, y in (("A", 81, 135), ("Y", 153, 135)):
        d.label(text, x, y)
    return d


if __name__ == "__main__":
    main(CELL, build)
