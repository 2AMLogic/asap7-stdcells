#!/usr/bin/env python3
"""Draw INVx4_A7S_75t_R into layout/INVx4_A7S_75t_R.gds (decisions 0003, 0006, 0008).

Run under klt's interpreter (it is the one that has `klayout.db`):

    "$(head -1 "$(command -v klt)" | cut -c3-)" -I design/draw_INVx4_A7S_75t_R.py [out.gds]

Four parallel three-fin fingers per device, so each path is 4 x 3 = 12 fins against
the 3 of INVx1 (NFIN=12 per device). Gates at sites 1, 3, 5 and 7 (all A) on four
one-gate diffusion spans separated by cut dummy gates at sites 2, 4 and 6 (GATE.S.3:
a live gate needs a gate one pitch away). NMOS: VSS-A-Y | Y-A-VSS | VSS-A-Y | Y-A-VSS.
PMOS: VDD-A-Y | Y-A-VDD | VDD-A-Y | Y-A-VDD. Nets either side of each break are
equal (ACTIVE.S.2A): VSS by stubs, Y by full-height stripes (x 108, 144, 324, 360)
tied on one M2 link at y 72, so every labelled pin is a single 18 nm stripe; the
four gate contacts are tied on an M2 link at y 144.
Shared helpers: design/a7s_common.py. Topology as drawn: design/INVx4_A7S_75t_R.cdl.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I does not add the script dir
from a7s_common import *  # noqa: F401,F403

CELL = "INVx4_A7S_75t_R"
W = 486


def build(name=CELL):
    d = CellDraw(name, W)
    frame(d, live=[1, 3, 5, 7], dummies=[0, 2, 4, 6, 8], spans=[(46 + 108 * k, 116 + 108 * k) for k in range(4)])
    for k in range(4):                       # VSS | A | Y  or  Y | A | VSS, both rows
        for row in "NP":
            supply = "N" if row == "N" else "P"
            if k % 2 == 0:
                span_contact(d, supply, k, "L")
                stub(d, supply, 36 + 108 * k)
                span_contact(d, row, k, "R")
                m1(d, 108 + 108 * k, 36, 126 + 108 * k, 234)      # Y, full height
            else:
                span_contact(d, row, k, "L")
                m1(d, 36 + 108 * k, 36, 54 + 108 * k, 234)         # Y, full height
                span_contact(d, supply, k, "R")
                stub(d, supply, 108 + 108 * k)
    gate_row(d, [1, 3, 5, 7], 144)           # A
    link(d, 72, [108, 144, 324, 360])        # Y: both fingers' drains tied on one M2 wire
    for text, x, y in (("A", 81, 135), ("Y", 153, 135)):
        d.label(text, x, y)
    return d


if __name__ == "__main__":
    main(CELL, build)
