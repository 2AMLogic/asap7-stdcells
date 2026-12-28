#!/usr/bin/env python3
"""Subprocess helper for run_regression.py: runs under klt's own interpreter (the only place klayout + the packaged deck are importable). The stdlib-only harness executes it as a file; the dispatch lives in main(argv=None), so the module itself imports with no klayout installed and its geometry logic is unit-testable with a stubbed klayout.db. Derived streams are written through save_opts() (timestamps suppressed), so identical specs produce identical bytes."""
import json, os, sys

KLT_INSTALL_TAG = "<klt-install>"
KLAYOUT_BIN_TAG = "<klayout-bin>"


def scrub_subs(payload, package_dir):
    """The (host root, tag) pairs the `scrub` branch hands klt's scrub_payload, longest root first.

    `package_dir`, the directory the running klt is installed in (the parent of
    `klayout_tools`), is always one root, tagged KLT_INSTALL_TAG; a recorded absolute
    `environment.klayout_binary` adds the directory it was found in, tagged KLAYOUT_BIN_TAG.
    scrub_payload refuses an empty root, so a bare binary name adds none.
    """
    subs = [(package_dir, KLT_INSTALL_TAG)]
    env = payload.get("environment") if isinstance(payload, dict) else None
    binary = env.get("klayout_binary") if isinstance(env, dict) else None
    if isinstance(binary, str) and os.path.isabs(binary):
        subs.append((os.path.dirname(binary), KLAYOUT_BIN_TAG))
    return sorted(subs, key=lambda s: len(s[0]), reverse=True)


def least_enclosure(pairs, nm):
    """The least enclosure in `pairs` (EdgePairs of the deck's enclosing metric, `projection`),
    the enclosed horizontal and vertical edges apart, in nm: {"horizontal": d|None, "vertical": d|None}.

    With `sel.enclosing_check(other)` pairs, each `second` is an edge of `other`
    and `distance` how far `sel`'s edge stands from it. A vertical ACTIVE edge
    measures the enclosure sideways (<VT>.ACTIVE.EN.1), a horizontal one at the
    ends (EN.2); the same split gives a gate's extension past the marker
    (<VT>.GATE.EX.1 sideways, EX.2 at the ends), which is how the deck's
    `vert(sel).enclosing(...)` and `horz(sel).enclosing(...)` divide them.
    """
    least = {"horizontal": None, "vertical": None}
    for p in pairs:
        edge = p.second
        way = "horizontal" if edge.dy() == 0 else "vertical" if edge.dx() == 0 else None
        d = p.distance() // nm
        if way and (least[way] is None or d < least[way]):
            least[way] = d
    return least


def save_opts():
    """GDS2 write options with timestamps suppressed, mirroring design/a7s_common.py.

    Without this KLayout stamps BGNLIB/BGNSTR with the wall-clock time, so two
    runs of the same spec differ in bytes and a derived stream can never be
    re-hashed against a record (issue #156). Plain module-level function:
    run_regression.py documents it and #151's tests import it; the klayout.db
    import is lazy because the module must stay importable with no klayout
    installed (and `db` is otherwise a local of main()).
    """
    import klayout.db as db
    o = db.SaveLayoutOptions()
    o.format = "GDS2"
    o.gds2_write_timestamps = False
    return o


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    import klayout.db as db
    if a[0] == "info":
        from klayout_tools.decks import asap7_rules as r
        print(json.dumps({"deck_path": str(r.DECK_PATH), "rule_count": len(r.RULES),
                          "rules": sorted(x.id for x in r.RULES), "klayout": db.__version__}))
    elif a[0] == "scrub":
        # klt's own scrub_payload over the JSON payload on stdin, so a record lints clean on
        # any install (run_regression.record_paths).
        import klayout_tools
        from klayout_tools.env_provenance import scrub_payload
        payload = json.load(sys.stdin)
        json.dump(scrub_payload(payload, scrub_subs(payload, os.path.dirname(klayout_tools.__path__[0]))), sys.stdout)
    elif a[0] == "extract":
        src, cell, out = a[1:4]
        inject = json.loads(a[4]) if len(a) > 4 else None
        lay = db.Layout()
        lay.read(src)
        top = lay.cell(cell)
        if top is None:
            sys.exit("cell not found in stream: " + cell)
        o = db.Layout()
        o.dbu = lay.dbu
        # `as` renames the copy, so a stream can hold a broken instance of a cell
        # beside intact ones of the same name (a threshold row with one cut marker).
        n = o.create_cell(inject.get("as") or cell if inject else cell)
        n.copy_tree(top)
        if inject and "offset_nm" in inject:
            # Translate in top-cell coordinates, including shapes in child instances.
            n.flatten(-1, True)
            dx, dy = (round(v * 0.001 / o.dbu) for v in inject["offset_nm"])
            shift = db.Trans(dx, dy)
            for shape in list(n.shapes(o.layer(*inject["layer"])).each()):
                shape.transform(shift)
        elif inject:
            # One box ("box") or several on the same layer ("boxes"): a rule that
            # needs a non-convex defect (an enclosed hole) cannot be reached by one.
            # "cut_box" / "cut_boxes" remove boxes instead: a rule whose clean case
            # is a marker that must enclose or pass something is broken by trimming
            # the marker, which no added shape does without tripping other rules.
            # "groups" is boxes on several layers: a via rule needs the via and
            # the metal that encloses it, which no drawn cell has above M1.
            for g in inject["groups"] if "groups" in inject else [inject]:
                sh = n.shapes(o.layer(*g["layer"]))
                added = g["boxes"] if "boxes" in g else ([g["box"]] if "box" in g else [])
                for b in added:
                    sh.insert(db.Box(*b))
                cuts = g.get("cut_boxes") or ([g["cut_box"]] if "cut_box" in g else [])
                if cuts:
                    reg = db.Region(sh)
                    for b in cuts:
                        reg = reg - db.Region(db.Box(*b))
                    sh.clear()
                    for p in reg.each():  # a box-shaped polygon goes back in as a box
                        sh.insert(p.bbox() if p.is_box() else p)
        o.write(out, save_opts())
    elif a[0] == "place":
        # Build a top cell of abutted rows: spec = {top, libs: {cell: gds}, rows: [[[cell, orient], ...], ...]}
        # The spec is a[1], or stdin when a[1] is "-": the merged-stream spec of the
        # full library (every ordered pair of cells as a row) is larger than the
        # 128 KiB a single argument may hold on Linux (issue #411, 29 cells).
        spec, out = (json.load(sys.stdin) if a[1] == "-" else json.loads(a[1])), a[2]
        o = db.Layout()
        o.dbu = 0.00025
        top = o.create_cell(spec["top"])
        streams, copies, dims = {}, {}, {}

        def get(name):
            if name not in copies:
                path = spec["libs"][name]
                if path not in streams:
                    streams[path] = db.Layout()
                    streams[path].read(path)
                lay = streams[path]
                c = lay.cell(name)
                if c is None:
                    sys.exit("cell not found in stream: " + name)
                if lay.dbu != o.dbu:
                    sys.exit("stream dbu is not 0.00025 um: " + path)
                bb = db.Region(c.begin_shapes_rec(lay.layer(100, 0))).bbox()
                if (bb.left, bb.bottom) != (0, 0):
                    sys.exit("cell boundary (100/0) does not start at the origin: " + name)
                dims[name] = (bb.width(), bb.height())
                copies[name] = o.create_cell(name)
                copies[name].copy_tree(c)
            return copies[name], dims[name]

        codes = {"R0": db.Trans.R0, "MX": db.Trans.M0, "MY": db.Trans.M90, "R180": db.Trans.R180}
        row_h = None
        for r, row in enumerate(spec["rows"]):
            x = 0
            for name, orient in row:
                c, (w, h) = get(name)
                row_h = row_h or h
                if h != row_h:
                    sys.exit("cells in a stack must share one height: " + name)
                y = r * row_h
                dx = w if orient in ("MY", "R180") else 0
                dy = h if orient in ("MX", "R180") else 0
                top.insert(db.CellInstArray(c.cell_index(), db.Trans(codes[orient], x + dx, y + dy)))
                x += w
        if spec.get("rail_labels"):
            # Net labels for the two rails on the top cell: sub-cell labels name nets
            # only inside their own cell, and klt needs VDD/VSS visible at the top.
            lab = o.layer(19, 251)
            top.shapes(lab).insert(db.Text("VSS", db.Trans(db.Point(x // 2, 0))))
            top.shapes(lab).insert(db.Text("VDD", db.Trans(db.Point(x // 2, row_h))))
        o.write(out, save_opts())
    elif a[0] == "layers":
        # Layer/datatype pairs with geometry under the stream's single top cell.
        lay = db.Layout()
        lay.read(a[1])
        top = lay.top_cell()
        print(json.dumps(sorted("%d/%d" % (lay.get_info(i).layer, lay.get_info(i).datatype)
                                for i in lay.layer_indexes() if not top.bbox_per_layer(i).empty())))
    elif a[0] == "vt":
        # Threshold markers in a placed stream (97/0 SLVT, 98/0 LVT, 110/0 SRAMVT),
        # flat: per layer the merged polygons (bbox in nm, area in nm^2, whether a
        # rectangle) and the least enclosure the deck's own metric finds between the
        # marker and the ACTIVE it covers (<VT>.ACTIVE.EN.1/.2) and the gates it passes
        # (<VT>.GATE.EX.1/.2, GATE not cut by GCUT); then the area each pair of layers
        # shares, which is what VT.AUX.2 forbids. Same-threshold neighbours merge into
        # one polygon here, so a seam shows as one polygon spanning both cells.
        lay = db.Layout()
        lay.read(a[1])
        top = lay.top_cell()
        nm = int(round(0.001 / lay.dbu))

        def flat(num):
            idx = lay.find_layer(num, 0)
            return db.Region(top.begin_shapes_rec(idx)).merged() if idx is not None else db.Region()

        def least(sel, other):
            return least_enclosure(sel.enclosing_check(other, 10**9, False, db.Region.Projection).each(), nm)

        # 99/0 is the deck's SRAMDRC marker: ACTIVE touching it is left out.
        active_ns = flat(11).not_interacting(flat(99))
        gate_nc = flat(7) - flat(10)
        regs = {}
        for num in (97, 98, 110):
            reg = flat(num)
            if not reg.is_empty():
                regs["%d/0" % num] = reg
        out = {"markers": {}, "least_enclosure": {}, "overlaps": []}
        for key in sorted(regs):
            polys = []
            for p in regs[key].each():
                b = p.bbox()
                polys.append({"bbox_nm": [b.left // nm, b.bottom // nm, b.right // nm, b.top // nm],
                              "area_nm2": p.area() // (nm * nm), "is_box": p.is_box()})
            out["markers"][key] = polys
            covered, passed = active_ns.inside(regs[key]), gate_nc.inside(regs[key])
            side, end = least(regs[key], covered), least(regs[key], passed)
            out["least_enclosure"][key] = {"active_covered": covered.count(), "gate_passed": passed.count(),
                                           "active_side_nm": side["vertical"], "active_end_nm": side["horizontal"],
                                           "gate_side_nm": end["vertical"], "gate_end_nm": end["horizontal"]}
        keys = sorted(regs)
        for i, a1 in enumerate(keys):
            for a2 in keys[i + 1:]:
                out["overlaps"].append({"layers": [a1, a2], "area_nm2": (regs[a1] & regs[a2]).area() // (nm * nm)})
        print(json.dumps(out))
    elif a[0] == "grid":
        # Scripted grid and boundary checks (spec/stdcells.md DRC acceptance case 5).
        src, cell = a[1:3]
        lay = db.Layout()
        lay.read(src)
        top = lay.cell(cell)
        if top is None:
            sys.exit("cell not found in stream: " + cell)
        nm = int(round(0.001 / lay.dbu))

        def region(layer, dt=0):
            return db.Region(top.begin_shapes_rec(lay.layer(layer, dt))).merged()

        def at(p):
            b = p.bbox()
            return [b.left / nm, b.bottom / nm, b.right / nm, b.top / nm]

        checks = []

        def check(cid, what, findings):
            checks.append({"id": cid, "what": what, "status": "fail" if findings else "pass", "findings": findings})

        bnd = region(100)
        polys = list(bnd.each())
        ok = len(polys) == 1 and polys[0].is_box()
        bb = bnd.bbox()
        f = []
        if not ok:
            f.append("boundary is not a single rectangle")
        else:
            if (bb.left, bb.bottom) != (0, 0):
                f.append("boundary does not start at the origin: " + str(at(polys[0])))
            if bb.height() != 270 * nm:
                f.append("boundary height %s nm, expected 270" % (bb.height() / nm))
            if bb.width() == 0 or bb.width() % (54 * nm):
                f.append("boundary width %s nm is not a multiple of 54" % (bb.width() / nm))
        check("BOUNDARY", "100/0 is one rectangle at the origin, 270 nm tall, width a multiple of 54 nm", f)
        w, h = bb.width(), bb.height()

        check("FIN.Y", "every FIN is 7 nm tall with its centre on y = 13.5 + 27k nm",
              [at(p) for p in region(2).each() if p.bbox().height() != 7 * nm or (p.bbox().bottom - 10 * nm) % (27 * nm)])
        check("GATE.X", "every GATE is 20 nm wide with its centre on x = 27 + 54k nm",
              [at(p) for p in region(7).each() if p.bbox().width() != 20 * nm or (p.bbox().left - 17 * nm) % (54 * nm)])

        m1 = [p for p in region(19).each()]
        f, seen = [], 0
        for sh in top.begin_shapes_rec(lay.layer(19, 251)):
            if not sh.shape().is_text():
                continue
            txt = sh.shape().text
            pos = sh.trans().trans(db.Point(txt.x, txt.y))
            hit = [p for p in m1 if p.bbox().contains(pos)]
            seen += 1
            if len(hit) != 1:
                f.append("label %s at %s,%s sits on %d M1 shapes, expected 1" % (txt.string, pos.x / nm, pos.y / nm, len(hit)))
                continue
            p = hit[0]
            if txt.string in ("VDD", "VSS"):
                rail = [e for e in (0, h) if (db.Region(p) & db.Region(db.Box(0, e - 9 * nm, w, e + 9 * nm))).area() == w * 18 * nm]
                if not rail:
                    f.append("%s is not an 18 nm rail centred on the boundary edge across the full width: %s" % (txt.string, at(p)))
            else:
                b = p.bbox()
                if not p.is_box() or b.width() != 18 * nm or b.left % (36 * nm):
                    f.append("pin %s is not an 18 nm M1 stripe on the 36 nm track grid (x = 9 + 36k centre): %s" % (txt.string, at(p)))
        if seen == 0:
            f.append("no M1 pin labels (19/251) found")
        check("M1.PIN", "labelled M1 pins are 18 nm stripes on the 36 nm track grid; rails are 18 nm centred on the cell edges", f)

        failed = [c["id"] for c in checks if c["status"] == "fail"]
        print(json.dumps({"schema": "asap7-stdcells.grid-check/1", "cell": cell, "status": "fail" if failed else "pass",
                          "failed": failed, "checks": checks}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
