"""Abutment, merged-row, library-stream and negative-control input builders and the case runners for run_regression.py.

The case builders are pure. The rest take `h`, the run_regression module, first
and read HERE, REPO, SetupError, run_one and the klt request/verdict helpers off
it at call time, so a caller (or a test) that rebinds `run_regression.HERE` or
`.REPO` is honoured. Nothing here imports run_regression: it would be a second
copy when run_regression is the script.
"""
from __future__ import annotations

import re

ORIENTS = ("R0", "MX", "MY", "R180")
FLIPPED = {"R0": "MX", "MX": "R0", "MY": "R180", "R180": "MY"}  # the same orientation mirrored in y


def self_row(cell):
    """The decision-0007 self-abutment row: three R0 copies of `cell` abutted (the 0005 probe).

    The one definition of that placement: the clean `case1-self-row` an abutment
    verdict runs, live and replayed, and the row an abutted negative control
    places its injected copy in, live and replayed.
    """
    return [[(cell, "R0")] * 3]


def abutment_cases(cell, neighbour, with_self_row=False):
    """DRC acceptance cases 1 and 3 of spec/stdcells.md for one cell.

    Each case is (id, rows); a row is a list of (cell, orientation) placed left
    to right, row r at y = r * height. Rows 0 and 1 share the rail at y = height,
    so the upper row is always the vertical mirror family of the lower one.
    With `with_self_row`, `case1-self-row` (`self_row`) follows `case1-row`
    immediately; the default list is what the merged stream holds.
    """
    cases = [("case1-row", [[(neighbour, "R0"), (cell, "R0"), (neighbour, "R0")]])]
    if with_self_row:
        cases.append(("case1-self-row", self_row(cell)))
    for o in ORIENTS:
        mine = "MX" if o in ("MX", "R180") else "R0"  # orientation of the INVx1 flanking the cell
        other = FLIPPED[mine]
        for var, other_row in (("inv", [(neighbour, other)] * 3),
                               ("self", [(neighbour, other), (cell, FLIPPED[o]), (neighbour, other)])):
            row = [(neighbour, mine), (cell, o), (neighbour, mine)]
            cases.append((f"case3-{o}-{var}-above", [row, other_row]))
            cases.append((f"case3-{o}-{var}-below", [other_row, row]))
    return cases


def pair_rows(cell, others, neighbour):
    """DRC acceptance case 2: `cell` as the left cell A of every ordered pair (A, B).

    One row per B in `others`, INVx1 at both ends: neighbour | A | B | neighbour.
    Rows are separated by an empty row so they do not interact. Returns
    (rows, row_ids) where row_ids[i] is the B that rows[i] holds, or None for a gap.
    """
    rows, ids = [], []
    for b in others:
        rows += [[(neighbour, "R0"), (cell, "R0"), (b, "R0"), (neighbour, "R0")], []]
        ids += [b, None]
    return rows, ids


def end_rows(cell, tap):
    """DRC acceptance case 4: TAP | cell | TAP, and a row with TAP at one end only (each end)."""
    rows = [[(tap, "R0"), (cell, "R0"), (tap, "R0")], [], [(tap, "R0"), (cell, "R0")], [], [(cell, "R0"), (tap, "R0")]]
    return rows, ["tap-both", None, "tap-left", None, "tap-right"]


def merged_rows(names, neighbour, tap):
    """Every acceptance case 1-4 of every cell as rows of one top cell, each case set off by an empty row.

    Returns (rows, labels) with labels[i] naming the case row i belongs to (None for a gap row).
    """
    rows, labels = [], []

    def add(case_rows, label):
        rows.extend(case_rows)
        labels.extend([label if r else None for r in case_rows])
        rows.append([])
        labels.append(None)

    for a in names:
        for cid, case_rows in abutment_cases(a, neighbour):
            add(case_rows, f"{a}/{cid}")
        pr, ids = pair_rows(a, names, neighbour)
        for r, i in zip(pr, ids):
            if r:
                add([r], f"{a}/case2-pair/{i}")
        er, ids = end_rows(a, tap)
        for r, i in zip(er, ids):
            if r:
                add([r], f"{a}/case4-{i}")
    return rows, labels


def violating_rows(env, labels, row_h=1080):
    """Labels of the rows a violating envelope points at (marker bbox in dbu; a row is 270 nm = 1080 dbu)."""
    hit = set()
    for v in (env or {}).get("violations", []) or []:
        bb = v.get("bbox")
        if not isinstance(bb, dict):
            continue
        for r in range(bb["bottom"] // row_h, (bb["top"] - 1) // row_h + 1):
            if 0 <= r < len(labels) and labels[r]:
                hit.add(labels[r])
    return sorted(hit)


def drc_observed(env, **extra):
    """The `observed` slice of a DRC case: the envelope's status and rule counts, then `extra`.

    Key order is load-bearing: `summary.md` renders this dict with `q()`, which
    does not sort keys, so reordering it rewrites recorded evidence.
    """
    return {"status": (env or {}).get("status"), "rule_counts": (env or {}).get("rule_counts"), **extra}


def run_drc_case(h, klt, info, cgds, outdir, res, labels=None, observed=None):
    """Run `klt drc` on an already-placed case stream and record the verdict in `res`.

    The shared tail of every place-and-DRC case: `res["result"]` from the
    envelope, `res["observed"]` from `observed(env)` (`drc_observed` by default),
    and the tool error when there is no envelope. `labels` (one per stream row,
    `None` for a gap row) attributes a FAIL's violations to rows; pass it only
    for a stream carrying more than one case. Returns the envelope (`None` on a
    tool error) so a caller can record it whole.
    """
    env, err = h.run_one(klt, "drc", h.drc_request(cgds, info), outdir, "drc")
    res["result"] = h.verdict_drc(env)
    res["observed"] = (observed or drc_observed)(env)
    if env is None:
        res["error"] = f"klt drc: {err}"
    elif res["result"] == "FAIL" and labels is not None:
        res["observed"]["violating_rows"] = violating_rows(env, labels)
    return env


def run_library_cases(h, klt, info, work, out, name, libs, names, neighbour, tap):
    """DRC acceptance cases 2 (ordered pairs) and 4 (row ends with TAP) for one drawn cell."""
    results = []
    for cid, (rows, ids) in (("case2-pairs", pair_rows(name, names, neighbour)), ("case4-ends", end_rows(name, tap))):
        res = {"id": cid, "kind": "drc_abutment", "result": "ERROR"}
        results.append(res)
        cgds = work / f"{name}.{cid}.gds"
        try:
            klt.place(libs, rows, cgds)
            # `ids`: one stream here holds many rows (one per pair, one per row end).
            run_drc_case(h, klt, info, cgds, out / "cases" / cid, res, labels=ids,
                         observed=lambda env: drc_observed(env, rows=[i for i in ids if i]))
        except h.SetupError as e:
            res["error"] = str(e)
    return results


def cell_files(h, cell, paths):
    """(gds, cdl) of a cell: pinned PDK files if shipped, repo files if drawn."""
    if cell["source"] == "drawn":
        return h.REPO / cell["gds"], (h.REPO / cell["cdl"] if cell["cdl"] else None)
    return paths[cell["gds"]], (paths[cell["cdl"]] if cell["cdl"] else None)


class ControlInputs:
    """The scratch streams one negative control derives, and the operation that writes them.

    `files` lists every stream the control writes. `build()` rewrites them all
    and returns `(layout, reference, swapped_pins)`: the layout stream, the
    reference netlist (if any), and the pair exchanged by a pin-swap control.
    """

    def __init__(self, files, build):
        self.files = files
        self.build = build


def control_inputs(h, klt, ctl, base_gds, base_cdl, reference_cdl=None, row=None):
    """The `ControlInputs` of one negative control from its base cell's (gds, cdl) files.

    The one definition of those paths and of their build order for both entry
    points: `run()` calls `build()` for the streams its request names, and
    `derived_plan` indexes the same operation under every file, so a replayed
    stream is byte-for-byte the stream that produced the record. Nothing is
    read or written before `build()` runs, which keeps a replay lazy. An
    injected DRC control is one extraction carrying its box, placed in
    `self_row` only when it is abutted. `drc_cut_box` is the same extraction
    with a box removed from the cell instead. `drc_row_cut_box` cuts a copy
    of the cell under another name and places it at `position` of the threshold
    row `row` (the `(libs, entries)` of `threshold_row_libs`) in place of the
    intact cell. `lvs_threshold` derives nothing: the base cell's own layout
    against another cell's CDL (`reference_cdl`). An LVS control derives a CDL
    beside the base cell's own stream (`lvs_fault`) or beside an extracted copy
    (any other LVS kind). A grid control shifts a layer in the extracted stream.
    """
    work, cell, cid, kind = h.HERE / ".work", ctl["base_cell"], ctl["id"], ctl["kind"]
    if kind in ("drc_inject_box", "drc_cut_box", "drc_abutted", "drc_row_cut_box", "grid_offset"):
        gds, placed = work / f"{cell}.{cid}.gds", work / f"{cell}.{cid}.placed.gds"
        if kind == "drc_row_cut_box":
            libs, intact = row
            position = ctl.get("position")
            if type(position) is not int or not 0 <= position < len(intact):
                raise h.SetupError(f"control {cid}: position {position!r} is not a valid index of row {ctl['row']!r}")
            target, orientation = intact[position]
            if target != cell:
                raise h.SetupError(f"control {cid}: position {position} of row {ctl['row']!r} names {target!r}, "
                                   f"expected base_cell {cell!r}")
            entries = list(intact)
            entries[position] = (cut_name(cell), orientation)
            cut_libs = {**libs, cut_name(cell): gds}

        def build():
            if kind == "grid_offset":
                inject = {"layer": ctl["layer"], "offset_nm": [ctl["dx_nm"], ctl["dy_nm"]]}
            elif kind == "drc_row_cut_box":
                inject = {"layer": ctl["layer"], "cut_box": ctl["cut_box_dbu"], "as": cut_name(cell)}
            else:
                inject = h.inject_spec(ctl)
            klt.extract(base_gds, cell, gds, inject)
            if kind == "drc_abutted":
                klt.place({cell: gds}, self_row(cell), placed)
                return placed, None, ()
            if kind == "drc_row_cut_box":
                klt.place(cut_libs, [entries], placed)
                return placed, None, ()
            return gds, None, ()

        files = (gds, placed) if kind in ("drc_abutted", "drc_row_cut_box") else (gds,)
        return ControlInputs(files, build)
    if kind == "lvs_threshold":
        if reference_cdl is None:
            raise h.SetupError(f"control {cid}: the CDL of reference cell {ctl.get('reference_cell')!r} was not resolved")
        return ControlInputs((), lambda: (base_gds, reference_cdl, ()))
    if kind == "lvs_fault":
        cdl = work / f"{cid}.cdl"

        def build():
            text, swapped_pins = h.fault_cdl(base_cdl, cell, ctl["variant"])
            cdl.write_text(text)
            return base_gds, cdl, swapped_pins

        return ControlInputs((cdl,), build)
    gds, cdl = work / f"{cell}.{cid}.gds", work / f"{cid}.cdl"

    def build():
        klt.extract(base_gds, cell, gds)
        cdl.write_text(h.wrong_nfin_cdl(base_cdl, cell, ctl["nfin_delta"]))
        return gds, cdl, ()

    return ControlInputs((gds, cdl), build)


def run_abutment_cases(h, klt, info, work, out, name, libs, neighbour, with_self_row=False):
    """Run the abutment DRC cases of one cell; returns their result dicts.

    `libs` maps every cell name used in a case to its stream. With
    `with_self_row` the decision-0007 self row (three R0 copies, the 0005
    probe) follows `case1-row`.
    """
    cases = abutment_cases(name, neighbour, with_self_row)
    results = []
    for cid, grid_rows in cases:
        res = {"id": cid, "kind": "drc_abutment", "result": "ERROR"}
        results.append(res)
        cgds = work / f"{name}.{cid}.gds"
        try:
            klt.place(libs, grid_rows, cgds)
            # No `labels`, deliberately: one stream here is one case, already named by
            # `cid`, and its one or two rows are the same cell between the same
            # neighbours -- row attribution would repeat the case id and nothing more.
            run_drc_case(h, klt, info, cgds, out / "cases" / cid, res)
        except h.SetupError as e:
            res["error"] = str(e)
    return results


def run_merged(h, klt, info, work, record, libs, names, neighbour, tap):
    """One `klt drc` request on one stream holding every acceptance case 1-4 of every drawn cell.

    This is the library's citable T1 item 3 envelope; `rows` maps each stream
    row to its case so a violation is attributable.
    """
    def observed(env):
        """The merged stream's `observed`, in its recorded key order (see `drc_observed`)."""
        return {"status": (env or {}).get("status"), "violation_count": (env or {}).get("violation_count"),
                "rule_counts": (env or {}).get("rule_counts"),
                "coverage": {k: ((env or {}).get("coverage") or {}).get(k)
                             for k in ("layers_in_stream_without_rules", "rules_skipped", "deck_scope")}}

    rows, labels = merged_rows(names, neighbour, tap)
    out = record / "merged"
    res = {"id": "merged-stream", "kind": "drc_merged", "result": "ERROR", "cases": len({l for l in labels if l}),
           "rows": len(rows), "cells": len(names)}
    mgds = work / "LIBRARY_CASES.gds"
    try:
        klt.place(libs, rows, mgds, top="LIBRARY_CASES")
        res["gds_sha256"] = h.sha256_file(mgds)
        res["envelope"] = run_drc_case(h, klt, info, mgds, out, res, labels=labels, observed=observed)
    except h.SetupError as e:
        res["error"] = str(e)
    return res


def cell_failures(row):
    """Failed per-cell checks, shared by the live regression and family-gate grader.

    Under decision 0007 a standalone DRC violation is accepted if all abutment
    cases pass. A standalone error is still a failure. Other cells need a
    clean DRC or a documented gap, and all applicable checks must pass.
    """
    checks = [("lvs", row["lvs"], ("PASS", "n/a"))]
    if "abutment_verdict" in row:
        checks.append(("drc_standalone", row["drc_standalone"], ("PASS", "FAIL")))
    else:
        checks.append(("drc", row["drc"], ("PASS", "KNOWN-GAP")))
    if row["source"] == "drawn":
        checks.append(("reproducible", row["reproducible"], ("PASS",)))
    checks.extend((key, row[key]["result"], ("PASS",)) for key in ("structure", "nfin_reconcile") if key in row)
    checks.extend((case["id"], case["result"], ("PASS",)) for case in row.get("cases", []))
    return [f"{row['cell']}/{name}: {status}" for name, status, accepted in checks if status not in accepted]


def family_coverage(cfg, fired):
    """Per rule-id family named in the spec's negative-control list: rules fired by a CAUGHT control."""
    fams = cfg.get("spec_rule_families", [])
    per = {f: sorted(r for r in fired if r.split(".")[0] == f) for f in fams}
    return {"families": per, "families_without_control": [f for f, rules in per.items() if not rules]}


# ---- threshold variants (issue #410) -----------------------------------------

VT_LAYERS = {"LVT": [98, 0], "SLVT": [97, 0]}  # spec/stdcells.md: the PDK's threshold markers
VT_CLASS = {"LVT": "lvt", "SLVT": "slvt"}      # the device class each marker selects


def is_variant(cell):
    """A threshold variant: a drawn cell with a `threshold`, i.e. an LVT or SLVT twin of another cell."""
    return cell["source"] == "drawn" and "threshold" in cell


def cut_name(cell):
    """The cell name a `drc_row_cut_box` copy is extracted under."""
    return cell + "_CUT"


def reference_cdl(h, cfg, paths, ctl):
    """The CDL of an `lvs_threshold` control's `reference_cell`: the same cell at another threshold."""
    by_name = {c["name"]: c for c in cfg["cells"]}
    ref = ctl.get("reference_cell")
    if ref not in by_name:
        raise h.SetupError(f"control {ctl['id']}: reference_cell {ref!r} is not a cell of cells.json")
    cdl = h.cell_files(by_name[ref], paths)[1]
    if cdl is None:
        raise h.SetupError(f"control {ctl['id']}: reference cell {ref} has no CDL")
    return cdl


def threshold_row_libs(h, cfg, paths, row):
    """(libs, entries) of a `threshold_rows` entry: every cell in the row resolved to its stream.

    `entries` is the row as `place` takes it, [(cell, orientation), ...]; `libs`
    maps each cell name in it to that cell's GDS.
    """
    by_name = {c["name"]: c for c in cfg["cells"]}
    libs = {}
    for name, _orient in row["row"]:
        if name not in libs:
            if name not in by_name:
                raise h.SetupError(f"threshold row {row['id']}: {name} is not a cell of cells.json")
            libs[name] = h.cell_files(by_name[name], paths)[0]
    return libs, [(name, orient) for name, orient in row["row"]]


def control_context(h, cfg, paths, ctl, row_defs, rows_run=None):
    """The `reference_cdl` and `row` keyword arguments `control_inputs` takes for one control.

    An `lvs_threshold` control reads its reference cell's CDL; a
    `drc_row_cut_box` control reads the placement of its row in `row_defs`
    (cells.json's `threshold_rows` by id). A live run passes `rows_run`, its
    row results by id, and the cut row must be among them (empty means no row
    ran). A replay omits it: it plans every configured row.
    """
    kind, reference, row = ctl["kind"], None, None
    if kind == "lvs_threshold":
        reference = reference_cdl(h, cfg, paths, ctl)
    elif kind == "drc_row_cut_box":
        if ctl["row"] not in (row_defs if rows_run is None else rows_run):
            not_run = "" if rows_run is None else ", or was not run"
            raise h.SetupError(f"control {ctl['id']}: threshold row {ctl['row']!r} is not a `threshold_rows` entry "
                               f"of cells.json{not_run}")
        row = threshold_row_libs(h, cfg, paths, row_defs[ctl["row"]])
    return {"reference_cdl": reference, "row": row}


def run_threshold_rows(h, klt, info, work, record, cfg, paths, selected=None):
    """One `klt drc` per `threshold_rows` entry: a row mixing thresholds must be clean.

    The marker geometry the verdict rests on is recorded beside it
    (`klt_helper.py vt`): the merged marker polygons of each VT layer and the
    area each pair of VT layers shares, which is what VT.AUX.2 forbids. With
    `selected` (the `--only` names) a row none of whose cells was selected is
    skipped.
    """
    results = []
    for row in cfg.get("threshold_rows", []):
        names = [name for name, _orient in row["row"]]
        if selected is not None and not set(names) & selected:
            continue
        res = {"id": row["id"], "kind": "drc_threshold_row", "result": "ERROR", "cells": names}
        results.append(res)
        try:
            libs, entries = threshold_row_libs(h, cfg, paths, row)
            rgds = work / f"{row['id']}.gds"
            klt.place(libs, [entries], rgds)
            run_drc_case(h, klt, info, rgds, record / "threshold-rows" / row["id"], res,
                         observed=lambda env: drc_observed(env, markers=klt.vt_markers(rgds)))
        except h.SetupError as e:
            res["error"] = str(e)
    return results


def version_tuple(text):
    """The release triple of a `klt --version` string as a sort key, or None when there is none.

    `0.10.1.dev344+g6ad5748` reads as 0.10.1. A `.devN` pre-release of a release (`0.10.0.dev27`)
    sorts just below that release, as it does under PEP 440.
    """
    m = re.match(r"(\d+)\.(\d+)\.(\d+)(\.dev\d+)?", text or "")
    return (int(m[1]), int(m[2]), int(m[3]), 0 if m[4] else 1) if m else None


def control_known_gap(ctl, deck_rules, klt_version):
    """The `known_drc_gap` a DRC box control carries when it applies to this run, else None.

    It applies only when all of these hold: the control opts in with a `known_drc_gap` that
    names its own `expect_rule` and the issue tracking the gap; the running klt is older than
    `since_klt`, the first release whose deck declares the rule; and this deck's declared rule
    list does not carry the rule. A deck that declares the rule, a klt at or past `since_klt`,
    a deck that does not list its rules and a gap without its issue all leave the control to
    its normal verdict.
    """
    gap, rule = ctl.get("known_drc_gap") or {}, ctl.get("expect_rule")
    have, need = version_tuple(klt_version), version_tuple(gap.get("since_klt"))
    if not rule or gap.get("rule") != rule or not str(gap.get("issue") or "").strip():
        return None
    if have is None or need is None or have >= need:
        return None
    if not isinstance(deck_rules, list) or rule in deck_rules:
        return None
    return gap


LIBRARY_TOP = "A7S_75t_R_LIBRARY"


def library_cdl(h, cells):
    """The library CDL: every device-bearing cell's own .SUBCKT plus a top that instantiates each once.

    Signal pins of each instance go to nets private to it; VDD and VSS are shared, as the
    abutted rails are in the stream.
    """
    blocks, insts = [], []
    for c in cells:
        block = h.cdl_subckt((h.REPO / c["cdl"]).read_text(), c["name"])
        blocks.append(block)
        short = c["name"].split("_")[0]
        ports = block.splitlines()[0].split()[2:]
        nets = [p if p in ("VDD", "VSS") else f"{short}_{p}" for p in ports]
        insts.append(f"X{short} {' '.join(nets)} {c['name']}")
    return "\n".join(blocks) + f"\n.SUBCKT {LIBRARY_TOP} VDD VSS\n" + "\n".join(insts) + "\n.ENDS\n"


def library_cells(cfg):
    """The library roster: the RVT drawn cells (`library_cells` is what the library streams and
    the merged stream hold). A threshold variant (issue #410) is drawn but is no library cell."""
    return [c for c in cfg["cells"] if c["source"] == "drawn" and not is_variant(c)]


def write_library_streams(h, klt, cfg):
    """Write the derived library stream and CDL from the committed cells.

    The stream and CDL are written to verification/library/ (derived, regenerated
    each run; a diff there means a cell changed). Both are deterministic:
    klt_helper.py writes the GDS with timestamps suppressed, so the bytes are
    stable across runs and the files can be committed and re-hashed (issue #156).
    """
    cells = library_cells(cfg)
    libdir = h.HERE / "library"
    libdir.mkdir(exist_ok=True)
    gds, cdl = libdir / f"{LIBRARY_TOP}.gds", libdir / f"{LIBRARY_TOP}.cdl"
    klt.place({c["name"]: h.REPO / c["gds"] for c in cells}, [[(c["name"], "R0") for c in cells]], gds,
              top=LIBRARY_TOP, rail_labels=True)
    cdl.write_text(library_cdl(h, [c for c in cells if c.get("cdl")]))
    return gds, cdl


def run_library(h, klt, cfg, out):
    """Item-4 envelope form: one stream with every drawn cell in a row against the library CDL.

    The compare is hierarchical: each cell's `.SUBCKT` against its extracted circuit, with
    `finfet_bulk` applied per circuit (klt 0.10.0, klayout-tools#4514). Neither side is flattened.
    """
    cells = library_cells(cfg)
    gds, cdl = write_library_streams(h, klt, cfg)
    request = h.lvs_request(gds, cdl, LIBRARY_TOP, cfg["lvs_options"])
    env, err = h.run_one(klt, "lvs", request, out, "lvs")
    res = {"id": "library-lvs", "kind": "library_lvs", "result": h.verdict_lvs(env), "cells": [c["name"] for c in cells],
           "files_sha256": {"gds": h.sha256_file(gds), "cdl": h.sha256_file(cdl)}}
    if env is None:
        res["error"] = f"klt lvs: {err}"
    else:
        res["observed"] = {"status": env.get("status"), "counts": env.get("counts"), "category_counts": env.get("category_counts"),
                           "power_connectivity": (env.get("power_connectivity") or {}).get("status")}
    return res


def expand_controls(cfg):
    """`lvs_each_drawn` stands for one `lvs_fault` control per variant per drawn cell with a CDL.

    A threshold variant (issue #410) takes them too; its control ids carry the
    threshold, so `lvs-nfin+1-INVx1_LVT` never collides with the RVT cell's."""
    out = []
    for ctl in cfg["controls"]:
        if ctl["kind"] != "lvs_each_drawn":
            out.append(ctl)
            continue
        for c in cfg["cells"]:
            if c["source"] == "drawn" and c.get("cdl"):
                short = c["name"].split("_")[0] + ("_" + c["threshold"] if is_variant(c) else "")
                for v in ctl["variants"]:
                    out.append({"id": f"{ctl['id']}-{v}-{short}", "kind": "lvs_fault",
                                "base_cell": c["name"], "variant": v})
    return out
