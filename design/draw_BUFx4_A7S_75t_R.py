#!/usr/bin/env python3
"""Draw BUFx4_A7S_75t_R into layout/BUFx4_A7S_75t_R.gds (decisions 0003, 0006, 0008).

Run under klt's interpreter (it is the one that has `klayout.db`):

    "$(head -1 "$(command -v klt)" | cut -c3-)" -I design/draw_BUFx4_A7S_75t_R.py [out.gds]

Two inverters in series. The input stage has two parallel three-fin fingers per device
(NFIN=6, 2 x the BUFx1 input stage); the output stage has four (NFIN=12, 4 x the BUFx1
output stage). Gates at sites 1 and 3 (A), 5, 7, 9 and 11 (n1) on six one-gate diffusion
spans separated by cut dummy gates at the even sites. NMOS: VSS-A-n1 | n1-A-VSS |
VSS-n1-Y | Y-n1-VSS | VSS-n1-Y | Y-n1-VSS. PMOS: VDD-A-n1 | n1-A-VDD | VDD-n1-Y |
Y-n1-VDD | VDD-n1-Y | Y-n1-VDD. Nets either side of each break are equal (ACTIVE.S.2A):
the supplies by stubs, n1 and Y by full-height stripes. n1 (x 144) reaches its four
output gates through an M2 link at y 108, the four Y stripes (x 324, 360, 540, 576)
are tied on one M2 link at y 72 (so every labelled pin is a single 18 nm stripe), and
the two A gates at y 144.
Shared helpers: design/a7s_common.py. Topology as drawn: design/BUFx4_A7S_75t_R.cdl.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I does not add the script dir
from a7s_common import *  # noqa: F401,F403

CELL = "BUFx4_A7S_75t_R"
W = 702


def build(name=CELL):
    d = CellDraw(name, W)
    frame(d, live=[1, 3, 5, 7, 9, 11], dummies=list(range(0, 13, 2)),
          spans=[(46 + 108 * k, 116 + 108 * k) for k in range(6)])
    for row in "NP":
        supply = "N" if row == "N" else "P"
        # span 0: VSS | A | n1     span 1: n1 | A | VSS
        span_contact(d, supply, 0, "L")
        stub(d, supply, 36)
        span_contact(d, row, 0, "R")
        span_contact(d, row, 1, "L")
        sd_bar(d, row, 108, 162)              # n1 over the break
        m1(d, 144, 36, 162, 234)              # n1, full height
        span_contact(d, supply, 1, "R")
        stub(d, supply, 216)
        # spans 2..5: VSS | n1 | Y | Y | n1 | VSS | VSS | n1 | Y | Y | n1 | VSS
        for k in (2, 4):
            span_contact(d, supply, k, "L")
            stub(d, supply, 36 + 108 * k)
            span_contact(d, row, k, "R")
            m1(d, 108 + 108 * k, 36, 126 + 108 * k, 234)       # Y, full height
            span_contact(d, row, k + 1, "L")
            m1(d, 144 + 108 * k, 36, 162 + 108 * k, 234)       # Y, full height
            span_contact(d, supply, k + 1, "R")
            stub(d, supply, 108 + 108 * (k + 1))
    gate_row(d, [1, 3], 144)                 # A
    gate_row(d, [5, 7, 9, 11], 108, extra=[144])   # n1 gates and the n1 stripe
    link(d, 72, [324, 360, 540, 576])      # Y: the four drains tied on one M2 wire
    for text, x, y in (("A", 81, 135), ("Y", 369, 135)):
        d.label(text, x, y)
    return d


if __name__ == "__main__":
    main(CELL, build)
