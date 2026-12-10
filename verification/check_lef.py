#!/usr/bin/env python3
"""Check layout/A7S_75t_R.lef against the cell GDS files.

The checker parses the LEF text itself and compares it with the GDS; it does not
use the writer's intermediate data. Per cell it asserts (check ids in brackets):

  [macro_set]    the LEF has exactly one MACRO per layout/*.gds
  [size]         SIZE equals the boundary shape on GDS 100/0
  [site_width]   width is a multiple of the 54 nm site
  [height]       height is 270 nm
  [pin_set]      the LEF pins are exactly the net labels on GDS 19/251
  [pin_geometry] every pin rectangle is M1 (or M2) drawn in the GDS, and the
                 M1 pin covers its net label point
  [track_grid]   every signal-pin M1 stripe is 18 nm wide, vertical, centred on
                 the 36 nm M1 track grid (centre = 9 + 36 k nm); a signal pin has one
  [access_point] every signal pin has an M1-track x M2-row-track point where an
                 18 nm V1 cut fits clear of the cell's M2 obstruction and of every
                 other pin's port M2. The router checks enclosure and spacing.
  [rails]        VDD is POWER and VSS is GROUND, each with an M1 rail across the
                 full width, 18 nm tall, centred on the top / bottom cell edge

Reading the GDS needs `klayout.db`, so run it under klt's interpreter:

    "$(head -1 "$(command -v klt)" | cut -c3-)" -I verification/check_lef.py

Exit 0: every cell passed; 1: a check failed; 2: setup problem. Everything here
is a tool result against the predictive ASAP7 PDK; nothing is fabricated or measured.
The comparison logic is stdlib only (see test_check_lef.py).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SITE_NM, HEIGHT_NM, TRACK_PITCH, TRACK_OFFSET, M1_WIDTH, RAIL_HALF = 54, 270, 36, 9, 18, 9
# Interior M2 row tracks from the pinned tracks.tcl (spec/stdcells.md).
ROW_TRACKS_NM = (45, 81, 117, 153, 189, 225)
POWER = {"VDD": "POWER", "VSS": "GROUND"}
CHECKS = ("macro_set", "size", "site_width", "height", "pin_set", "pin_geometry", "track_grid", "access_point", "rails", "port_net")


def nm(text):
    return round(float(text) * 1000)


def parse_lef(text):
    """{macro: {"size": (w, h) nm, "pins": {name: {"use", "m1": [...], "m2": [...]}},
    "obs_m2": [...]}, all rects (l, b, r, t) nm}."""
    macros, cur, pin, layer, in_obs = {}, None, None, None, False
    for raw in text.splitlines():
        t = raw.split("#")[0].strip().rstrip(";").strip()
        tok = t.split()
        if not tok:
            continue
        if tok[0] == "MACRO":
            cur = macros[tok[1]] = {"size": None, "pins": {}, "obs_m2": []}
        elif cur is None:
            continue
        elif tok[0] == "SIZE":
            cur["size"] = (nm(tok[1]), nm(tok[3]))
        elif tok[0] == "PIN":
            pin = cur["pins"][tok[1]] = {"use": None, "m1": [], "m2": []}
        elif tok[0] == "OBS":
            in_obs, pin = True, None
        elif tok[0] == "USE" and pin is not None:
            pin["use"] = tok[1]
        elif tok[0] == "LAYER":
            layer = tok[1]
        elif tok[0] == "RECT" and pin is not None and not in_obs and layer in ("M1", "M2"):
            pin[layer.lower()].append(tuple(nm(v) for v in tok[1:5]))
        elif tok[0] == "RECT" and in_obs and layer == "M2":
            cur["obs_m2"].append(tuple(nm(v) for v in tok[1:5]))
        elif tok[0] == "END" and len(tok) > 1:
            if pin is not None and tok[1] in cur["pins"]:
                pin = None
            elif tok[1] in macros:
                cur, in_obs = None, False
        elif tok[0] == "END" and in_obs:
            in_obs = False
    return macros


def covered(rect, rects):
    """True if `rect` lies inside the union of `rects` (coordinate-compressed cell test)."""
    l, b, r, t = rect
    xs = sorted({l, r} | {x for q in rects for x in (q[0], q[2]) if l < x < r})
    ys = sorted({b, t} | {y for q in rects for y in (q[1], q[3]) if b < y < t})
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            if not any(q[0] <= x0 and x1 <= q[2] and q[1] <= y0 and y1 <= q[3] for q in rects):
                return False
    return True


def via_crossings(pin_m1_rects, blockers):
    """Track crossings where the full V1 cut fits in M1 and clears foreign M2."""
    half_cut = 9  # 18 nm V1 WIDTH in the pinned tech LEF
    out = []
    for l, b, r, t in pin_m1_rects:
        for x in range(TRACK_OFFSET, r, TRACK_PITCH):
            if not (l + half_cut <= x <= r - half_cut):
                continue
            for y in ROW_TRACKS_NM:
                if b + half_cut <= y <= t - half_cut and not any(
                        left <= x + half_cut and right >= x - half_cut and
                        bottom <= y + half_cut and top >= y - half_cut
                        for left, bottom, right, top in blockers):
                    out.append((x, y))
    return out


def check_cell(name, mac, gds):
    """Failed check ids for one cell. `gds` = {"size": (w, h) nm, "labels": {net: [(x, y)]},
    "m1": [rects], "m2": [rects] nm, optionally "net_of_label": {pin: net id | None},
    "m2_by_net": {net id: [rects]}} -- the last two are extracted M1-V1-M2 connectivity
    and enable the `port_net` check."""
    fails = {}

    def fail(cid, why):
        fails.setdefault(cid, []).append(why)

    w, h = mac["size"] if mac["size"] else (None, None)
    if mac["size"] != tuple(gds["size"]):
        fail("size", f"LEF SIZE {mac['size']} nm != GDS boundary {tuple(gds['size'])} nm")
    if w is None or w <= 0 or w % SITE_NM:
        fail("site_width", f"width {w} nm is not a multiple of {SITE_NM} nm")
    if h != HEIGHT_NM:
        fail("height", f"height {h} nm != {HEIGHT_NM} nm")

    pins = mac["pins"]
    if set(pins) != set(gds["labels"]):
        fail("pin_set", f"LEF pins {sorted(pins)} != GDS labels {sorted(gds['labels'])}")
    for pn, pin in sorted(pins.items()):
        for rc in pin["m1"]:
            if not covered(rc, gds["m1"]):
                fail("pin_geometry", f"{pn}: rect {rc} is not drawn M1 in the GDS")
        for rc in pin["m2"]:
            if not covered(rc, gds.get("m2", [])):
                fail("pin_geometry", f"{pn}: rect {rc} is not drawn M2 in the GDS")
        if "net_of_label" in gds and pin["m2"]:
            net = gds["net_of_label"].get(pn)
            own = gds["m2_by_net"].get(net, []) if net is not None else []
            for rc in pin["m2"]:
                if net is None:
                    fail("port_net", f"{pn}: M2 port rect {rc} but the pin label lands on no extracted net")
                elif not covered(rc, own):
                    on = sorted(n for n, rs in gds["m2_by_net"].items() if n != net and any(
                        rc[0] < q[2] and q[0] < rc[2] and rc[1] < q[3] and q[1] < rc[3] for q in rs))
                    fail("port_net", f"{pn}: M2 port rect {rc} is not wholly on the pin's extracted net {net}"
                                     f" (overlaps other nets {on})")
        for x, y in gds["labels"].get(pn, []):
            if not any(a <= x <= c and b <= y <= d for a, b, c, d in pin["m1"]):
                fail("pin_geometry", f"{pn}: pin does not cover its GDS label at ({x}, {y})")
        if pn in POWER:
            continue
        stripes = [rc for rc in pin["m1"] if rc[3] - rc[1] > rc[2] - rc[0]]
        if not stripes:
            fail("track_grid", f"{pn}: no vertical M1 stripe")
        for l, b, r, t in stripes:
            if r - l != M1_WIDTH or (l + r - 2 * TRACK_OFFSET) % (2 * TRACK_PITCH):
                fail("track_grid", f"{pn}: stripe x {l}..{r} is not an 18 nm stripe on the 36 nm track grid")
        # Blockers: the cell's OBS M2 plus every *other* pin's PORT M2. A
        # neighbour's port M2 over the crossing is as unusable as obstruction.
        blockers = list(mac.get("obs_m2", ())) + [
            rc for on, op in pins.items() if on != pn for rc in op["m2"]]
        if not via_crossings(pin["m1"], blockers):
            fail("access_point", f"{pn}: every M1-track x M2-row-track V1 crossing is covered by M2 obstruction or another pin's M2")

    for pn, use in POWER.items():
        pin = pins.get(pn)
        edge = 0 if pn == "VSS" else HEIGHT_NM
        if pin is None:
            fail("rails", f"{pn} is missing")
            continue
        if pin["use"] != use:
            fail("rails", f"{pn} USE {pin['use']} != {use}")
        if not any(l <= 0 and r >= (w or 1) and b == edge - RAIL_HALF and t == edge + RAIL_HALF
                   for l, b, r, t in pin["m1"]):
            fail("rails", f"{pn} has no full-width 18 nm M1 rail centred on y = {edge} nm")
    return fails


def read_gds(path):
    """{"name", "size", "labels", "m1", "m2", "net_of_label", "m2_by_net"} for one GDS
    (needs klayout.db). Net identity comes from a LayoutToNetlist extraction of
    M1-V1-M2, independent of design/write_lef.py."""
    import klayout.db as db
    lay = db.Layout()
    lay.read(str(path))
    cell = lay.top_cell()
    li = lay.find_layer(100, 0)
    bb = cell.bbox_per_layer(li) if li is not None else db.Box()
    labels, label_pts = {}, {}
    li = lay.find_layer(19, 251)
    if li is not None:
        for s in cell.shapes(li).each():
            if s.is_text():
                labels.setdefault(s.text.string, []).append((s.text.x // 4, s.text.y // 4))
                label_pts.setdefault(s.text.string, []).append(db.Point(s.text.x, s.text.y))

    l2n = db.LayoutToNetlist(db.RecursiveShapeIterator(lay, cell, []))
    ext = {}
    for key, ly in (("m1", (19, 0)), ("v1", (21, 0)), ("m2", (20, 0))):
        i = lay.find_layer(*ly)
        ext[key] = l2n.make_layer(i, key) if i is not None else l2n.make_layer(key)
        l2n.connect(ext[key])
    l2n.connect(ext["m1"], ext["v1"])
    l2n.connect(ext["v1"], ext["m2"])
    l2n.extract_netlist()
    net_of_label = {}
    for pn, pts in label_pts.items():
        nets = {n.cluster_id for n in (l2n.probe_net(ext["m1"], pt) for pt in pts) if n is not None}
        net_of_label[pn] = nets.pop() if len(nets) == 1 else None
    m2_by_net = {}
    for net in l2n.netlist().top_circuit().each_net():
        reg = l2n.shapes_of_net(net, ext["m2"], True)
        rs = []
        for poly in reg.merged().each():
            for trap in poly.decompose_trapezoids():
                b = trap.bbox()
                rs.append((b.left // 4, b.bottom // 4, b.right // 4, b.top // 4))
        if rs:
            m2_by_net[net.cluster_id] = rs

    def rects_of(layer):
        out = []
        li = lay.find_layer(*layer)
        if li is not None:
            reg = db.Region(cell.begin_shapes_rec(li)).merged()
            for poly in reg.each():
                for trap in poly.decompose_trapezoids():
                    b = trap.bbox()
                    out.append((b.left // 4, b.bottom // 4, b.right // 4, b.top // 4))
        return out

    return {"name": cell.name, "size": (bb.width() // 4, bb.height() // 4),
            "labels": labels, "m1": rects_of((19, 0)), "m2": rects_of((20, 0)),
            "net_of_label": net_of_label, "m2_by_net": m2_by_net}


def check_library(lef_text, gds_dir):
    """{"result", "cells": {name: {"result", "failed": {id: [why]}}}} over every GDS in `gds_dir`."""
    macros = parse_lef(lef_text)
    gds = {}
    for p in sorted(Path(gds_dir).glob("*.gds")):
        g = read_gds(p)
        gds[g["name"]] = g
    out = {}
    if set(macros) != set(gds):
        out["_library"] = {"result": "FAIL", "failed": {"macro_set": [
            f"LEF macros != GDS cells: only in LEF {sorted(set(macros) - set(gds))}, only in GDS {sorted(set(gds) - set(macros))}"]}}
    for name in sorted(set(macros) & set(gds)):
        f = check_cell(name, macros[name], gds[name])
        out[name] = {"result": "FAIL" if f else "PASS", "failed": f}
    return {"result": "PASS" if all(c["result"] == "PASS" for c in out.values()) else "FAIL", "cells": out}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--lef", default=str(REPO / "layout" / "A7S_75t_R.lef"))
    ap.add_argument("--gds-dir", default=str(REPO / "layout"))
    ap.add_argument("--format", choices=("text", "json"), default="text")
    a = ap.parse_args(argv)
    try:
        res = check_library(Path(a.lef).read_text(), a.gds_dir)
    except (OSError, ImportError) as e:
        print(f"check_lef: setup problem: {e}", file=sys.stderr)
        return 2
    if a.format == "json":
        print(json.dumps(res, indent=1, sort_keys=True))
    else:
        for n, c in res["cells"].items():
            print(f"{c['result']}  {n}")
            for cid, whys in c["failed"].items():
                for why in whys:
                    print(f"      [{cid}] {why}")
        print(f"overall: {res['result']} ({len(res['cells'])} cells)")
    return 0 if res["result"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
