#!/usr/bin/env python3
"""Draw TAP_A7S_75t_SLVT into layout/TAP_A7S_75t_SLVT.gds (issue #410).

The RVT well and substrate tap of design/draw_TAP_A7S_75t_R.py under an SLVT marker
(97/0): that script's own `build` draws every shape, label and the
boundary, and this adds the marker alone over the boundary rectangle
(a7s_common.vt_marker). The grid, track height, pins, rails, device topology
and fin counts are the RVT cell's; the extractor reads the marker, and
no gate crosses ACTIVE, so nothing is classed and the cell still extracts zero devices.

Run under klt's interpreter (it is the one that has `klayout.db`):

    "$(head -1 "$(command -v klt)" | cut -c3-)" -I design/draw_TAP_A7S_75t_SLVT.py [out.gds]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I does not add the script dir
from a7s_common import main, vt_marker
from draw_TAP_A7S_75t_R import build as build_rvt

CELL = "TAP_A7S_75t_SLVT"
VT = "SLVT"


def build(name=CELL):
    d = build_rvt(name)
    vt_marker(d, VT)
    return d


if __name__ == "__main__":
    main(CELL, build)
