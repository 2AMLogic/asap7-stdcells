"""Build the two-row supply check for the RVT library (T1 item 11).

Run with klt's Python.

    python3 -I verification/erc/build_erc_structure.py [--variant NAME] out.gds

The upper row is mirrored over the shared VDD rail. Only the M2 strap at
the left connects the outer VSS rails. The controls replace all taps with
filler, bridge VSS to VDD on M1, or remove the upper V1 of the strap.
"""
import argparse
import json
import sys
from pathlib import Path

from klayout import db

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from klt_helper import save_opts
from regression_cases import library_cells

REPO = Path(__file__).resolve().parents[2]
NM = 4  # dbu per nm
H = 270
M1, M2, V1, BOUNDARY = (19, 0), (20, 0), (21, 0), (100, 0)
VARIANTS = ("clean", "no-tap", "rail-short", "vss-cut")


def build(dst, variant):
    cfg = json.loads((REPO / "verification/cells.json").read_text())
    members = library_cells(cfg)
    tap = cfg["library_tap"]
    end = "FILLER2_A7S_75t_R" if variant == "no-tap" else tap

    out = db.Layout()
    out.dbu = 0.00025
    top = out.create_cell("ERC_STRUCTURE")
    widths = {}
    for member in members:
        name = member["name"]
        src = db.Layout()
        src.read(str(REPO / member["gds"]))
        cell = src.top_cell()
        if cell.name != name or src.dbu != out.dbu:
            sys.exit(f"{member['gds']}: expected {name} at {out.dbu} um/dbu")
        bb = cell.bbox_per_layer(src.layer(*BOUNDARY))
        if (bb.left, bb.bottom, bb.height()) != (0, 0, H * NM) or bb.width() <= 0:
            sys.exit(f"{name}: invalid cell boundary {bb}")
        widths[name] = bb.width()
        # Leaving an unused TAP definition would give the no-tap stream a second top.
        if variant != "no-tap" or name != tap:
            out.create_cell(name).copy_tree(cell)

    if widths[end] != widths[tap]:
        sys.exit(f"{end} must have the same width as {tap}")

    # Widest first, ties in library order. Fill the shorter row each time.
    rows = [[], []]
    lengths = [0, 0]
    for name in sorted(widths, key=widths.get, reverse=True):
        if name != tap:
            r = lengths.index(min(lengths))
            rows[r].append(name)
            lengths[r] += widths[name]

    y_top = 2 * H
    for row, orient, y in [(rows[0], db.Trans.R0, 0), (rows[1], db.Trans.M0, y_top)]:
        x = 0
        for name in [end, *row, end]:
            top.insert(db.CellInstArray(out.cell(name).cell_index(), db.Trans(orient, x, y * NM)))
            x += widths[name]

    expected = {c["name"] for c in members}
    if variant == "no-tap":
        expected.remove(tap)
    placed = {inst.cell.name for inst in top.each_inst()}
    if placed != expected:
        sys.exit(f"ERC_STRUCTURE: missing {sorted(expected - placed)}, extra {sorted(placed - expected)}")

    def box(layer, x0, y0, x1, y1):
        top.shapes(out.layer(*layer)).insert(db.Box(x0 * NM, y0 * NM, x1 * NM, y1 * NM))

    # The strap crosses VDD on M2 only, with a V1 at each VSS rail.
    box(M2, 9, -9, 27, y_top + 9)
    box(V1, 9, -9, 27, 9)
    if variant != "vss-cut":
        box(V1, 9, y_top - 9, 27, y_top + 9)
    if variant == "rail-short":
        box(M1, 0, -9, 18, H + 9)

    opt = save_opts()
    opt.gds2_libname = top.name
    dst.parent.mkdir(parents=True, exist_ok=True)
    out.write(str(dst), opt)
    print(f"wrote {dst}: {variant}, {len(placed)} distinct cells")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("dst", type=Path)
    ap.add_argument("--variant", choices=VARIANTS, default="clean")
    args = ap.parse_args()
    build(args.dst, args.variant)
