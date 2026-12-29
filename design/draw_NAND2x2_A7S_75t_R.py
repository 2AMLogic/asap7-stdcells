#!/usr/bin/env python3
"""Draw NAND2x2_A7S_75t_R into layout/NAND2x2_A7S_75t_R.gds (decisions 0003, 0006, 0008, 0015).

Run under klt's interpreter (it is the one that has `klayout.db`):

    "$(head -1 "$(command -v klt)" | cut -c3-)" -I design/draw_NAND2x2_A7S_75t_R.py [out.gds]

Every device has two parallel three-fin fingers (NFIN=6, 2 x the three-fin NAND2x1
convention of decision 0015, which the x1 cell keeps). Gates at sites 1 (B), 3 (A),
5 (A) and 7 (B) on four one-gate diffusion spans separated by cut dummy gates at sites
2, 4 and 6. NMOS in series, folded about the shared VSS: Y-B-n1 | n1-A-VSS |
VSS-A-n1 | n1-B-Y. PMOS in parallel: Y-B-VDD | VDD-A-Y | Y-A-VDD | VDD-B-Y. Nets either
side of each break are equal (ACTIVE.S.2A): n1 by M1 bars and an M2 link at y 72, Y by
M1 bars and an M2 link at y 180, the supplies by stubs. Y is both end regions (full-
height stripes) and the PMOS middle pair. The two A gates are tied at y 108, the two
B gates at y 144.
Shared helpers: design/a7s_common.py. Topology as drawn: design/NAND2x2_A7S_75t_R.cdl.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I does not add the script dir
from a7s_common import *  # noqa: F401,F403

CELL = "NAND2x2_A7S_75t_R"
W = 486


def build(name=CELL):
    d = CellDraw(name, W)
    frame(d, live=[1, 3, 5, 7], dummies=[0, 2, 4, 6, 8], spans=[(46 + 108 * k, 116 + 108 * k) for k in range(4)])
    # NMOS: Y B n1 | n1 A VSS | VSS A n1 | n1 B Y
    m1(d, 36, 36, 54, 234)                   # Y, left end, full height
    for row in "NP":
        span_contact(d, row, 0, "L")
        span_contact(d, row, 3, "R")
    for k in (0, 2):                         # n1 pairs over the breaks at sites 2 and 6
        span_contact(d, "N", k, "R")
        span_contact(d, "N", k + 1, "L")
        sd_bar(d, "N", 108 + 108 * k, 162 + 108 * k)
        m1(d, 144 + 108 * k, 36, 162 + 108 * k, 95)
    for x0 in (216, 252):                    # VSS either side of the site-4 break
        span_contact(d, "N", 2 if x0 == 252 else 1, "L" if x0 == 252 else "R")
        stub(d, "N", x0)
    m1(d, 432, 36, 450, 234)                 # Y, right end, full height
    # PMOS: Y B VDD | VDD A Y | Y A VDD | VDD B Y
    for x0, k, side in ((108, 0, "R"), (144, 1, "L"), (324, 2, "R"), (360, 3, "L")):
        span_contact(d, "P", k, side)        # VDD either side of the site-2 and site-6 breaks
        stub(d, "P", x0)
    for k, side in ((1, "R"), (2, "L")):     # Y either side of the site-4 break
        span_contact(d, "P", k, side)
    sd_bar(d, "P", 216, 270)
    m1(d, 216, 175, 234, 234)
    gate_row(d, [1, 7], 144)                 # B
    gate_row(d, [3, 5], 108)                 # A
    link(d, 72, [144, 360])                  # n1
    link(d, 180, [36, 216, 432])             # Y
    for text, x, y in (("A", 189, 135), ("B", 81, 135), ("Y", 45, 135)):
        d.label(text, x, y)
    return d


if __name__ == "__main__":
    main(CELL, build)
