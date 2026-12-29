"""Shared geometry helpers for the A7S_75t_R cells (decisions 0003, 0006).

Every number comes from the DRM rule values the klt ASAP7 deck transcribes and
from the grid in spec/stdcells.md; no shipped-cell geometry is read or copied.
Coordinates are real nanometres at dbu 0.00025 um (4 dbu per nm). Output
carries no timestamps and is written in a fixed order, so a draw script
reproduces its GDS byte for byte.

A draw script imports this module as `a7s_common` (it sits next to the script,
and the script's own directory is on sys.path when it is run by path).
"""
import sys
from pathlib import Path

import klayout.db as db

DBU = 0.00025
NM = 4  # dbu per nm
H = 270
SITE = 54
FIN_PITCH, GATE_PITCH = 27, 54
LAYOUT_DIR = Path(__file__).resolve().parent.parent / "layout"

# GDS layer numbers (asap7.lyp, DRM Tables 2.1.1-2.4.1; the deck reads the same)
L = {
    "WELL": (1, 0), "FIN": (2, 0), "GATE": (7, 0), "GCUT": (10, 0), "ACTIVE": (11, 0),
    "NSELECT": (12, 0), "PSELECT": (13, 0), "LIG": (16, 0), "LISD": (17, 0),
    "V0": (18, 0), "M1": (19, 0), "SDT": (88, 0), "BOUNDARY": (100, 0),
    "LVT": (98, 0), "SLVT": (97, 0),
}
M1_LABEL = (19, 251)
VT_LAYERS = ("LVT", "SLVT")  # spec/stdcells.md: LVT 98/0, SLVT 97/0; no marker is RVT


class CellDraw:
    """One cell being drawn: box() in nanometres, label() on the M1 label layer."""

    def __init__(self, name, width, layout=None):
        self.name, self.w = name, width
        self.lay = layout or db.Layout()
        self.lay.dbu = DBU
        self.cell = self.lay.create_cell(name)

    def box(self, layer, x0, y0, x1, y1):
        self.cell.shapes(self.lay.layer(*L[layer])).insert(db.Box(x0 * NM, y0 * NM, x1 * NM, y1 * NM))

    def label(self, text, x, y):
        self.cell.shapes(self.lay.layer(*M1_LABEL)).insert(db.Text(text, x * NM, y * NM))

    def boundary(self):
        self.box("BOUNDARY", 0, 0, self.w, H)

    def write(self, path):
        opt = db.SaveLayoutOptions()
        opt.format = "GDS2"
        opt.gds2_write_timestamps = False
        opt.gds2_libname = self.name
        path.parent.mkdir(parents=True, exist_ok=True)
        self.lay.write(str(path), opt)
        return path


def main(cell_name, build):
    """Draw script entry point: optional argv[1] is the output path (the
    regression harness re-draws to scratch)."""
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else LAYOUT_DIR / f"{cell_name}.gds"
    print(build(cell_name).write(out))


# ---- shared building blocks (decision 0006 edge treatment) -----------------

def fins(d):
    """Six fin tracks (k = 1..3 NMOS, 6..8 PMOS), one long fin per track,
    boundary to boundary (FIN.W.2); ACTIVE confines where a channel can form."""
    for k in (1, 2, 3, 6, 7, 8):
        y0 = FIN_PITCH * k + 10
        d.box("FIN", 0, y0, d.w, y0 + 7)


def wells_and_selects(d):
    """NSELECT under the seam, PSELECT and N-well over it, edges on the boundary."""
    d.box("NSELECT", 0, 0, d.w, 135)
    d.box("PSELECT", 0, 135, d.w, H)
    d.box("WELL", 0, 135, d.w, H)


def well_only(d):
    """N-well over the upper half and no NSELECT or PSELECT (decision 0010)."""
    d.box("WELL", 0, 135, d.w, H)


def rails(d, labels_x=18):
    """18 nm M1 rails centred on the bottom (VSS) and top (VDD) cell edges."""
    d.box("M1", 0, -9, d.w, 9)
    d.box("M1", 0, H - 9, d.w, H + 9)
    d.label("VSS", labels_x, 0)
    d.label("VDD", labels_x, H)


def dummy_gate(d, j):
    """Full-height gate at site j (centre x = 27 + 54 j), cut mid-height by a GCUT
    that spans the whole site so neighbouring cuts merge (decision 0006)."""
    gx = 17 + SITE * j
    d.box("GATE", gx, 18, gx + 20, 252)
    d.box("GCUT", gx - 17, 126, gx + 37, 144)


# ---- logic-cell building blocks --------------------------------------------
# Layer numbers beyond the table above: M2 20/0, V1 21/0.
L["M2"] = (20, 0)
L["V1"] = (21, 0)

ACTIVE_Y = {"N": (27, 108), "P": (162, 243)}   # 81 nm = 3 fins of 27 nm
V0_Y = {"N": (36, 54), "P": (216, 234)}        # V0 sits at the rail end of the diffusion
STUB_Y = {"N": (9, 63), "P": (207, 261)}       # M1 stub from V0 to the rail edge


def gx(j):
    """Gate centre of site j."""
    return 27 + SITE * j


def frame(d, live, dummies, spans, *, labels_x=18):
    """Common skeleton of a cell: fins, edge/break dummy gates (decision 0006),
    live gates, ACTIVE spans (x ranges, both rows), implants, well, rails, boundary.
    labels_x goes to rails (18 nm, the logic cells' pin position; fill is centred).

    Dummy gates at the cell edges and at diffusion breaks are cut mid-height and
    sit 9 nm clear of ACTIVE (GATE.ACTIVE.S.4). Every gate has another gate one
    pitch away (GATE.S.3)."""
    fins(d)
    for j in dummies:
        dummy_gate(d, j)
    for j in live:
        d.box("GATE", gx(j) - 10, 18, gx(j) + 10, 252)
    for x0, x1 in spans:
        for row in "NP":
            d.box("ACTIVE", x0, ACTIVE_Y[row][0], x1, ACTIVE_Y[row][1])
    wells_and_selects(d)
    rails(d, labels_x=labels_x)
    d.boundary()


def contact(d, row, x0, sdt, lisd=None):
    """Source/drain contact: SDT over the diffusion (24 nm or more wide, full ACTIVE
    height), LISD wrapping it and the V0 at x0..x0+18. LISD defaults to the hull of
    SDT and V0."""
    y0, y1 = ACTIVE_Y[row]
    lisd = lisd or (min(sdt[0], x0), max(sdt[1], x0 + 18))
    d.box("SDT", sdt[0], y0, sdt[1], y1)
    d.box("LISD", lisd[0], y0, lisd[1], y1)
    d.box("V0", x0, V0_Y[row][0], x0 + 18, V0_Y[row][1])


def contact54(d, row, c, x0):
    """Contact on the 54 nm-pitch diffusion centred at x = c: SDT c +- 12; LISD is the
    hull of SDT and V0 but stops 1 nm short of each neighbouring gate edge (c +- 17)."""
    lisd = (max(c - 16, min(c - 12, x0)), min(c + 16, max(c + 12, x0 + 18)))
    contact(d, row, x0, (c - 12, c + 12), lisd)


def stub(d, row, x0):
    """18 nm M1 stub from the V0 at x0 to the rail edge (the rail is M1 too)."""
    d.box("M1", x0, STUB_Y[row][0], x0 + 18, STUB_Y[row][1])


def gate_contact(d, j, with_v1=False):
    """LIG over the gate in the N/P gap (1 nm past it each side), V0, and the M1 pin
    stripe on the tech-LEF track (x = gx - 9 is a multiple of 36 for odd j). With
    with_v1 the stripe reaches down 5 nm past a V1 at y 108..126."""
    x = gx(j)
    d.box("LIG", x - 11, 126, x + 11, 144)
    d.box("V0", x - 9, 126, x + 9, 144)
    d.box("M1", x - 9, 103 if with_v1 else 108, x + 9, 162)
    if with_v1:
        v1(d, x - 9, 108)


def gate_link(d, j, row, down=False, up=False):
    """Gate contact of gate j with a V1 on M2 row 108 or 144 (the stripe's own height),
    or with the stripe stretched to row 36 (down) or row 216 (up)."""
    x = gx(j)
    gate_contact(d, j)
    if row == 108:
        d.box("M1", x - 9, 106, x + 9, 162)
        v1(d, x - 9, 108)
    elif row == 144:
        d.box("M1", x - 9, 108, x + 9, 164)
        v1(d, x - 9, 144)
    elif down:
        d.box("M1", x - 9, 34, x + 9, 162)
        v1(d, x - 9, 36)
    elif up:
        d.box("M1", x - 9, 108, x + 9, 236)
        v1(d, x - 9, 216)


def m1(d, x0, y0, x1, y1):
    d.box("M1", x0, y0, x1, y1)


def v1(d, x, y0):
    d.box("V1", x, y0, x + 18, y0 + 18)


# ---- threshold variants ------------------------------------------------------

def vt_marker(d, vt):
    """Draw the threshold marker `vt` (VT_LAYERS) over the whole cell boundary.

    A variant script calls the RVT cell's own `build` and then this, so nothing
    but the marker differs from the RVT geometry. The boundary rectangle is the
    marker: it encloses every ACTIVE by 46 nm sideways and 27 nm vertically
    (<VT>.ACTIVE.EN.1/.2), passes every gate by 17 nm sideways and 18 nm
    vertically (<VT>.GATE.EX.1/.2), is 270 nm tall (<VT>.W.2), and abuts a
    neighbour's marker edge to edge, so same-threshold cells merge and
    different ones touch without overlapping (VT.AUX.2)."""
    if vt not in VT_LAYERS:
        raise ValueError(f"unknown threshold {vt!r}; expected one of {VT_LAYERS}")
    d.box(vt, 0, 0, d.w, H)


def link(d, y0, vias):
    """M2 wire at y0..y0+18 over a V1 (18 x 18) at each x in `vias`, running 5 nm
    past the outer vias. The M1 under each via is the caller's and must enclose the
    via by 2 nm at one end and 5 nm at the other (V1.M1.EN.1): a stripe that ends
    flush with the via violates."""
    d.box("M2", min(vias) - 5, y0, max(vias) + 23, y0 + 18)
    for x in vias:
        v1(d, x, y0)


class Shifted:
    """A CellDraw seen through an x offset of `sites` whole sites, so a block drawn in
    its own site numbering (gate j, x = 27 + 54 j) can be placed further along a wider
    cell. An even shift keeps the gates at odd sites and the shapes on the 36 nm M1
    track grid (54 nm x an even number of sites is a multiple of 36 nm)."""

    def __init__(self, d, sites):
        self.d, self.dx = d, SITE * sites

    def box(self, layer, x0, y0, x1, y1):
        self.d.box(layer, x0 + self.dx, y0, x1 + self.dx, y1)

    def label(self, text, x, y):
        self.d.label(text, x + self.dx, y)


# ---- composite blocks shared by two cells each ------------------------------
# One definition of the AOI22/OAI22 source-drain geometry, called by the
# standalone cell and by the XOR/XNOR cell that places the same block through a
# `Shifted` view (decision 0009 item 2). The GDS is compared byte for byte by
# design/check_gds_fresh.py, so shape insertion order is part of the stream:
# both callers insert their four gate contacts *between* the source-drain
# geometry and the two M2 links, and they use a different gate step (plain
# `gate_contact` in the standalone cell, a gate-and-V1 stripe in the XOR cell).
# The step is therefore passed in as `gates`, a callable invoked at that point.


def aoi22_block(t, gates):
    """AOI22 interior: source-drain geometry, the caller's gate contacts, the Y
    and x_p1 M2 links. `t` is a CellDraw or a `Shifted` view of one, in the
    block's own site numbering (gates at local sites 1, 3, 5, 7).

    NMOS: Y-A1-x_n1-A2-VSS | VSS-B2-x_n2-B1-Y. PMOS: x_p1-A1-VDD-A2-x_p1 |
    x_p1-B2-Y-B1-x_p1. Nets either side of the diffusion break are equal
    (ACTIVE.S.2A): VSS by stubs, x_p1 by an M1 bar."""
    contact54(t, "N", 54, 36)           # Y
    m1(t, 36, 36, 54, 95)
    contact54(t, "P", 54, 36)           # x_p1
    m1(t, 36, 175, 54, 234)
    contact(t, "P", 144, (144, 168))    # VDD
    stub(t, "P", 144)
    contact54(t, "N", 216, 216)         # VSS
    stub(t, "N", 216)
    contact54(t, "N", 270, 252)
    stub(t, "N", 252)
    contact54(t, "P", 216, 216)         # x_p1
    contact54(t, "P", 270, 252)
    m1(t, 216, 216, 270, 234)
    m1(t, 216, 175, 234, 234)
    contact(t, "P", 360, (360, 384))    # Y
    m1(t, 360, 67, 378, 234)
    contact54(t, "N", 432, 432)         # Y
    m1(t, 432, 36, 450, 95)
    contact54(t, "P", 432, 432)         # x_p1
    m1(t, 432, 175, 450, 234)
    gates()
    link(t, 72, [36, 360, 432])         # Y
    link(t, 180, [36, 216, 432])        # x_p1


def oai22_block(t, gates):
    """OAI22 interior: source-drain geometry, the caller's gate contacts, the
    x_n1 and Y M2 links. `t` is a CellDraw or a `Shifted` view of one, in the
    block's own site numbering (gates at local sites 1, 3, 5, 7).

    NMOS: x_n1-A1-Y-A2-x_n1 | x_n1-B2-VSS-B1-x_n1. PMOS: Y-A1-x_p1-A2-VDD |
    VDD-B2-x_p2-B1-Y. Nets either side of the diffusion break are equal
    (ACTIVE.S.2A): x_n1 by an M1 bar, VDD by stubs."""
    contact54(t, "N", 54, 36)           # x_n1
    m1(t, 36, 36, 54, 95)
    contact54(t, "P", 54, 36)           # Y
    m1(t, 36, 175, 54, 234)
    contact(t, "N", 144, (144, 168))    # Y
    m1(t, 144, 36, 162, 234)
    contact54(t, "N", 216, 216)         # x_n1
    contact54(t, "N", 270, 252)
    m1(t, 216, 36, 270, 54)
    m1(t, 216, 36, 234, 95)
    contact54(t, "P", 216, 216)         # VDD
    stub(t, "P", 216)
    contact54(t, "P", 270, 252)
    stub(t, "P", 252)
    contact(t, "N", 360, (360, 384))    # VSS
    stub(t, "N", 360)
    contact54(t, "N", 432, 432)         # x_n1
    m1(t, 432, 36, 450, 95)
    contact54(t, "P", 432, 432)         # Y
    m1(t, 432, 175, 450, 234)
    gates()
    link(t, 72, [36, 216, 432])         # x_n1
    link(t, 180, [36, 144, 432])        # Y


# ---- multifinger blocks (the x2/x4 drive cells) -----------------------------
def span_contact(d, row, k, side):
    """Source/drain contact of one-gate diffusion span `k` (live gate at site 2k+1,
    cut dummy gates at 2k and 2k+2, ACTIVE 25 nm past the gate on each side).
    `side` "L" is the 25 nm region left of the gate (SDT centred at 54 + 108 k,
    V0 at x = 36 + 108 k); "R" the region right of it (SDT centred at 108 + 108 k,
    V0 at the same x). Both V0 x origins are multiples of 36 nm, so the M1 above
    each contact stays on the track grid."""
    x0 = 36 + 108 * k if side == "L" else 108 + 108 * k
    contact54(d, row, x0 + 18 if side == "L" else x0, x0)


def sd_bar(d, row, x0, x1):
    """M1 bar over a diffusion break at the source/drain height, tying the equal
    nets either side of it (ACTIVE.S.2A): x0..x1 at y 36..54 (N) or 216..234 (P)."""
    m1(d, x0, V0_Y[row][0], x1, V0_Y[row][1])


def gate_row(d, gates, row, extra=()):
    """Gate contacts on gates `gates` (sites), each with a V1 on M2 row `row`
    (108 or 144), and one M2 link over all of them and over the stripe vias `extra`
    (x origins), so the whole net is one M2 wire."""
    for j in gates:
        gate_link(d, j, row=row)
    link(d, row, sorted([gx(j) - 9 for j in gates] + list(extra)))
