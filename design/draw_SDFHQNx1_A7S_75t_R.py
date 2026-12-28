#!/usr/bin/env python3
"""Draw SDFHQNx1_A7S_75t_R into layout/SDFHQNx1_A7S_75t_R.gds (decisions 0003, 0006, 0008, 0009).

Run under klt's interpreter (it is the one that has `klayout.db`):

    "$(head -1 "$(command -v klt)" | cut -c3-)" -I design/draw_SDFHQNx1_A7S_75t_R.py [out.gds]

41 sites, fourteen live gates in eight diffusion spans; neighbouring spans whose end nets differ
are 146 nm apart (cut dummy gates two sites either side of an empty site), so ACTIVE.S.2A needs no
equal nets anywhere. A column's N and P devices share its gate net, so each transmission gate
straddles two columns.

  site  1        SE inverter: nodes SEb | VSS/VDD
  sites 5, 7     D, SEb: AOI22 mux, first span, nodes mxn | x_n1 | VSS (N), x_p1 | VDD | x_p1 (P)
  sites 9, 11    SI, SE: AOI22 mux, second span, the AOI22x1 block shifted four sites (0009 item 2)
  sites 15       CLK inverter: nodes CLKb | VSS/VDD   } the DFFHQNx1 drawing shifted fourteen
  sites 19, 21   CLKb, CLK: master input gate (mxn) and master feedback gate around m1   } sites, with
  sites 25, 27   m2, m1: master inverter pair, nodes m3 | VSS/VDD | m2   } two changes: the
  sites 31, 33   CLKb, CLK: slave pass gate (m3) and slave feedback gate (QN) around s1   } input is the
  sites 37, 39   s1, s2: slave inverter pair, nodes s2 | VSS/VDD | QN   } AOI22 output and the slave
                                                                         } takes m3, not m2
Links on M2 (rows are wire lower edges): 36 SEb (x 31..401) and CLKb (x 787..1724); 72 mxn (the
AOI22 Y link, x 247..671, continued to the master N end at x 1008; jog at x 954) and m1 (x 1111..1503)
and QN (x 1651..2197); 108 m3 (x 1183..1859) and s2; 144 SE (x 67..635), m3 (x 1003..1679) and s1; 180
x_p1 (AOI22), m2 (gate 27 to the pair node x 1512), mxn to the master P end (x 1188) and QN; 216 CLK
(x 778..1827).
A node's N and P ends cannot share a stripe when they carry different nets, so m3 and QN each use
two rows. A stripe that carries a V1 at its end runs at least 2 nm past it (V1.M1.EN.1); the CLK
stripes stop at y 236, 25 nm from the VDD rail (M1.S.2).
Shared helpers: design/a7s_common.py. Topology as drawn: design/SDFHQNx1_A7S_75t_R.cdl.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I does not add the script dir
from a7s_common import *  # noqa: F401,F403

CELL = "SDFHQNx1_A7S_75t_R"
W = 2214
MUX_DX, DFF_DX = 4, 14  # the AOI22 block at site 4, the DFFHQNx1 drawing at site 14 (both even)
M_DX, A_DX, S_DX, B_DX = 216, 540, 864, 1188  # DFF-local first live gate of each pair


def wire(t, y0, x0, x1):
    t.box("M2", x0, y0, x1, y0 + 18)


def dff_part(t):
    """The DFFHQNx1 drawing in its own site numbering, through a `Shifted` view: the input
    transmission gate takes mxn, and the slave pass gate takes m3 (the master's second node)
    so that QN keeps the flop's polarity without an inverter after the AOI22."""
    # --- CLK inverter (site 1): CLKb | VSS/VDD
    contact54(t, "N", 54, 36)
    contact54(t, "P", 54, 36)
    m1(t, 36, 34, 54, 236)                                  # CLKb
    contact54(t, "N", 108, 108)
    stub(t, "N", 108)
    contact54(t, "P", 108, 108)
    stub(t, "P", 108)

    # --- master transmission-gate span (sites 5, 7): N mxn|m1|m3, P m3|m1|mxn
    dx = M_DX
    contact54(t, "N", 54 + dx, 36 + dx)                     # mxn
    m1(t, 36 + dx, 36, 54 + dx, 95)
    contact54(t, "P", 54 + dx, 36 + dx)                     # m3
    m1(t, 36 + dx, 139, 54 + dx, 234)
    contact(t, "N", 144 + dx, (144 + dx, 168 + dx))         # m1
    contact(t, "P", 144 + dx, (144 + dx, 168 + dx))
    m1(t, 144 + dx, 34, 162 + dx, 236)
    contact54(t, "N", 216 + dx, 216 + dx)                   # m3
    m1(t, 216 + dx, 36, 234 + dx, 131)
    contact54(t, "P", 216 + dx, 216 + dx)                   # mxn
    m1(t, 216 + dx, 175, 234 + dx, 234)

    # --- master inverter pair (sites 11, 13): m3 | VSS/VDD | m2
    dx = A_DX
    contact54(t, "N", 54 + dx, 36 + dx)                     # m3
    contact54(t, "P", 54 + dx, 36 + dx)
    m1(t, 36 + dx, 34, 54 + dx, 236)
    contact(t, "N", 144 + dx, (144 + dx, 168 + dx))         # VSS
    stub(t, "N", 144 + dx)
    contact(t, "P", 144 + dx, (144 + dx, 168 + dx))         # VDD
    stub(t, "P", 144 + dx)
    contact54(t, "N", 216 + dx, 216 + dx)                   # m2
    contact54(t, "P", 216 + dx, 216 + dx)
    m1(t, 216 + dx, 34, 234 + dx, 236)

    # --- slave transmission-gate span (sites 17, 19): N QN|s1|m3, P m3|s1|QN
    dx = S_DX
    contact54(t, "N", 54 + dx, 36 + dx)                     # QN
    m1(t, 36 + dx, 36, 54 + dx, 95)
    contact54(t, "P", 54 + dx, 36 + dx)                     # m3
    m1(t, 36 + dx, 139, 54 + dx, 234)
    contact(t, "N", 144 + dx, (144 + dx, 168 + dx))         # s1
    contact(t, "P", 144 + dx, (144 + dx, 168 + dx))
    m1(t, 144 + dx, 34, 162 + dx, 236)
    contact54(t, "N", 216 + dx, 216 + dx)                   # m3
    m1(t, 216 + dx, 36, 234 + dx, 131)
    contact54(t, "P", 216 + dx, 216 + dx)                   # QN
    m1(t, 216 + dx, 175, 234 + dx, 234)

    # --- slave inverter pair (sites 23, 25): s2 | VSS/VDD | QN
    dx = B_DX
    contact54(t, "N", 54 + dx, 36 + dx)                     # s2
    contact54(t, "P", 54 + dx, 36 + dx)
    m1(t, 36 + dx, 34, 54 + dx, 236)
    contact(t, "N", 144 + dx, (144 + dx, 168 + dx))         # VSS
    stub(t, "N", 144 + dx)
    contact(t, "P", 144 + dx, (144 + dx, 168 + dx))         # VDD
    stub(t, "P", 144 + dx)
    contact54(t, "N", 216 + dx, 216 + dx)                   # QN
    contact54(t, "P", 216 + dx, 216 + dx)
    m1(t, 216 + dx, 34, 234 + dx, 236)

    # --- gate pins; gates 23 and 25 take a link V1 at the end of their stripe, on row 144 and 108
    for j in (1, 5, 7, 11, 13, 17, 19):
        gate_contact(t, j)
    gate_link(t, 23, 144)                             # s1
    gate_link(t, 25, 108)                             # s2
    g = lambda j: gx(j) - 9  # x of a gate stripe  # noqa: E731

    # CLKb (row 36): inverter node, gates 5 and 17
    for j in (5, 17):
        m1(t, g(j), 34, g(j) + 18, 108)
    v1(t, 36, 36)
    v1(t, g(5), 36)
    v1(t, g(17), 36)
    wire(t, 36, 31, g(17) + 23)
    # CLK (row 216): gates 1, 7, 19
    for j in (1, 7, 19):
        m1(t, g(j), 162, g(j) + 18, 236)
        v1(t, g(j), 216)
    wire(t, 216, g(1) - 5, g(19) + 18)
    # mxn: N end at x 252 (row 72, reached by the AOI22 Y link drawn by build), P end at x 432
    # (row 180), jog at x 198
    v1(t, 36 + M_DX, 72)
    v1(t, 216 + M_DX, 180)
    t.box("M2", 198, 72, 216, 198)
    wire(t, 180, 198, 216 + M_DX + 23)
    # m1 (row 72): master node, gate 13. Ending 2 nm past the V1 (y 70) would leave 19.3 nm to the
    # corner of the VSS stub at its left (M1.S.6, 20 nm), so the stripe runs to y 61, below the
    # stub's top (y 63), where the two face each other side to side at 18 nm (M1.S.1).
    m1(t, g(13), 61, g(13) + 18, 108)
    v1(t, 144 + M_DX, 72)
    v1(t, g(13), 72)
    wire(t, 72, 144 + M_DX - 5, g(13) + 18)
    # m3: N end x 432, the inverter node x 576 and the slave N end x 1080 (row 108); P end x 252,
    # the node and the slave P end x 900 (row 144)
    v1(t, 216 + M_DX, 108)
    v1(t, 36 + A_DX, 108)
    v1(t, 216 + S_DX, 108)
    wire(t, 108, 216 + M_DX - 5, 216 + S_DX + 23)
    v1(t, 36 + M_DX, 144)
    v1(t, 36 + A_DX, 144)
    v1(t, 36 + S_DX, 144)
    wire(t, 144, 36 + M_DX - 5, 36 + S_DX + 23)
    # m2: the pair node x 756 and gate 11 (row 180) only
    m1(t, g(11), 162, g(11) + 18, 200)
    v1(t, g(11), 180)
    v1(t, 216 + A_DX, 180)
    wire(t, 180, g(11) - 5, 216 + A_DX + 23)
    # QN: slave N end x 900 and the node x 1404 (row 72); slave P end x 1080 and the node (row 180)
    v1(t, 36 + S_DX, 72)
    v1(t, 216 + B_DX, 72)
    wire(t, 72, 36 + S_DX - 5, 216 + B_DX + 23)
    v1(t, 216 + S_DX, 180)
    v1(t, 216 + B_DX, 180)
    wire(t, 180, 216 + S_DX - 5, 216 + B_DX + 23)
    # s1 (row 144): slave node x 1008, gate 23
    v1(t, 144 + S_DX, 144)
    wire(t, 144, 144 + S_DX - 5, g(23) + 23)
    # s2 (row 108): node x 1224, gate 25
    v1(t, 36 + B_DX, 108)
    wire(t, 108, 36 + B_DX - 5, g(25) + 23)
    t.label("CLK", 81, 135)
    t.label("QN", 1413, 135)


def build(name=CELL):
    d = CellDraw(name, W)
    frame(d, live=[1, 5, 7, 9, 11, 15, 19, 21, 25, 27, 31, 33, 37, 39],
          dummies=[0, 2, 4, 8, 12, 14, 16, 18, 22, 24, 28, 30, 34, 36, 40],
          spans=[(46, 116), (262, 440), (478, 656), (802, 872), (1018, 1196), (1342, 1520),
                 (1666, 1844), (1990, 2168)])
    # --- SE inverter (site 1): SEb | VSS/VDD
    contact54(d, "N", 54, 36)
    contact54(d, "P", 54, 36)
    m1(d, 36, 34, 54, 234)                                  # SEb, V1 at the bottom for the row-36 link
    contact54(d, "N", 108, 108)
    stub(d, "N", 108)
    contact54(d, "P", 108, 108)
    stub(d, "P", 108)
    gate_link(d, 1, 144)                                    # SE
    # --- AOI22 mux block (AOI22x1 shifted four sites): mxn = !((D & SEb) | (SE & SI))
    a = Shifted(d, MUX_DX)

    def gates():
        gate_contact(d, 5)                                 # D
        gate_link(d, 7, 0, down=True)                      # SEb
        gate_contact(d, 9)                                 # SI
        gate_link(d, 11, 144)                              # SE

    aoi22_block(a, gates)
    link(d, 36, [36, gx(7) - 9])                            # SEb
    link(d, 144, [gx(1) - 9, gx(11) - 9])                   # SE
    # mxn: the block's Y link (row 72, x 247..671) runs on to the master N end at x 1008
    v1(d, 36 + M_DX + DFF_DX * SITE, 72)
    wire(d, 72, 432 + 23 + MUX_DX * SITE - 5, 36 + M_DX + DFF_DX * SITE + 23)
    dff_part(Shifted(d, DFF_DX))
    for text, x, y in (("SE", 81, 135), ("D", 297, 135), ("SI", 513, 135)):
        d.label(text, x, y)
    return d


if __name__ == "__main__":
    main(CELL, build)
