#!/usr/bin/env python3
"""Draw BUFx2_A7S_75t_R into layout/BUFx2_A7S_75t_R.gds (decisions 0003, 0006, 0008).

Run under klt's interpreter (it is the one that has `klayout.db`):

    "$(head -1 "$(command -v klt)" | cut -c3-)" -I design/draw_BUFx2_A7S_75t_R.py [out.gds]

Two inverters in series. The input stage is the BUFx1 inverter (one three-fin finger
per device, NFIN=3); the output stage has two parallel three-fin fingers per device
(NFIN=6, 2 x the BUFx1 output stage). Gates at sites 1 (A), 3 and 5 (n1) on three
one-gate diffusion spans separated by cut dummy gates at sites 2 and 4. NMOS:
n1-A-VSS | VSS-n1-Y | Y-n1-VSS. PMOS: n1-A-VDD | VDD-n1-Y | Y-n1-VDD. Nets either side
of each break are equal (ACTIVE.S.2A): the supplies by stubs, Y by two full-height
stripes (x 216 and x 252) tied on an M2 link at y 72, so every labelled pin is a single
18 nm stripe; n1 (x 36) reaches its two output gates through an M2 link at y 108. Pins A and Y on the 36 nm M1 tracks.
Shared helpers: design/a7s_common.py. Topology as drawn: design/BUFx2_A7S_75t_R.cdl.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I does not add the script dir
from a7s_common import *  # noqa: F401,F403

CELL = "BUFx2_A7S_75t_R"
W = 378


def build(name=CELL):
    d = CellDraw(name, W)
    frame(d, live=[1, 3, 5], dummies=[0, 2, 4, 6], spans=[(46 + 108 * k, 116 + 108 * k) for k in range(3)])
    for row in "NP":                         # n1 | A | VSS | VSS | n1 | Y | Y | n1 | VSS
        supply = "N" if row == "N" else "P"
        span_contact(d, row, 0, "L")
        span_contact(d, supply, 0, "R")
        stub(d, supply, 108)
        span_contact(d, supply, 1, "L")
        stub(d, supply, 144)
        span_contact(d, row, 1, "R")
        span_contact(d, row, 2, "L")
        span_contact(d, supply, 2, "R")
        stub(d, supply, 324)
    m1(d, 36, 36, 54, 234)                   # n1, full height
    m1(d, 216, 36, 234, 234)                  # Y, full height
    m1(d, 252, 36, 270, 234)                  # Y, full height
    gate_contact(d, 1)
    gate_row(d, [3, 5], 108, extra=[36])     # n1 gates and the n1 stripe
    link(d, 72, [216, 252])                  # Y: the two drains tied on M2
    for text, x, y in (("A", 81, 135), ("Y", 261, 135)):
        d.label(text, x, y)
    return d


if __name__ == "__main__":
    main(CELL, build)
