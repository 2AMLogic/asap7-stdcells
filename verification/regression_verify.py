"""The `--verify` subcommand of run_regression.py: re-check a committed record.

Each function takes `h`, the run_regression module, first, and reads HERE, REPO,
fetch_pdk and the other shared helpers off it at call time, so a caller (or a
test) that rebinds `run_regression.HERE` or `.REPO` is honoured. Nothing here
imports run_regression: it would be a second copy when run_regression is the
script.
"""
from __future__ import annotations

import json
from pathlib import Path

import regression_cases as _rc


def env_input_paths(env):
    """The repo-relative input paths an envelope names: its layout stream and, for LVS, its reference netlist.

    klt echoes these as `{path, scope}` objects (schema 4+); older envelopes
    carry a plain string. This is the same set `klt --check` re-hashes, read
    from the envelope so the re-check never depends on the request files.
    """
    out = []
    for field in ("file", "layout", "reference"):
        f = env.get(field)
        if isinstance(f, dict) and f.get("path"):
            out.append(f["path"])
        elif isinstance(f, str) and f:
            out.append(f)
    return out


def is_derived_input(path):
    """True for a harness-written stream: never committed, always regenerable."""
    return path.startswith(("verification/.work/", "verification/library/"))


def derived_plan(h, klt, cfg, paths):
    """Every derived stream the harness can write, keyed by repo-relative path.

    Each value is a zero-arg callable that (re)writes that path from the
    committed sources `cells.json` names, with the same row/case/control
    constructors `run()` uses, so a regenerated stream is byte-for-byte the
    stream that produced the record. `verify()` builds only the paths a
    record's envelopes actually name; a path with no builder means the record
    names something this harness cannot re-derive, which is a setup error,
    never a silent skip.
    """
    plan = {}
    by_name = {c["name"]: c for c in cfg["cells"]}
    drawn_names = [c["name"] for c in cfg["cells"] if c["source"] == "drawn"]
    drawn_libs = {n: h.REPO / by_name[n]["gds"] for n in drawn_names}
    inv, tap = cfg.get("library_neighbour"), cfg.get("library_tap")
    work = "verification/.work"

    def place_into(out, libs, rows, top="CASE_TOP"):
        return lambda: klt.place(libs, rows, h.REPO / out, top=top)

    for cell in cfg["cells"]:
        name = cell["name"]
        extract = None
        if cell["source"] != "drawn":
            src, out = paths[cell["gds"]], f"{work}/{name}.gds"
            extract = (lambda src=src, name=name, out=out: klt.extract(src, name, h.REPO / out))
            plan[out] = extract
        verdict = cell.get("abutment_verdict")
        if verdict:  # decision 0007: the verdict path runs the cases once, with the 3x self row
            nb = verdict["neighbour"]
            gds = h.REPO / cell["gds"] if cell["source"] == "drawn" else f"{work}/{name}.gds"
            libs = {name: gds, nb: h.cell_files(by_name[nb], paths)[0]}
            cases = _rc.abutment_cases(name, nb)
            cases = cases[:1] + [("case1-self-row", [[(name, "R0")] * 3])] + cases[1:]
            for cid, rows in cases:
                out = f"{work}/{name}.{cid}.gds"
                if extract is None:
                    plan[out] = place_into(out, libs, rows)
                else:  # the placed stream abuts the cell's extracted stream: build that first
                    plan[out] = (lambda out=out, rows=rows, libs=libs, extract=extract:
                                 (extract(), klt.place(libs, rows, h.REPO / out)))
        elif cell["source"] == "drawn":
            nb = cell.get("neighbour", name)
            libs = {name: h.REPO / cell["gds"], nb: h.cell_files(by_name[nb], paths)[0]}
            for cid, rows in _rc.abutment_cases(name, nb):
                out = f"{work}/{name}.{cid}.gds"
                plan[out] = place_into(out, libs, rows)
    if inv in drawn_libs and tap in drawn_libs:
        for name in drawn_names:
            for cid, (rows, _ids) in (("case2-pairs", _rc.pair_rows(name, drawn_names, inv)),
                                      ("case4-ends", _rc.end_rows(name, tap))):
                out = f"{work}/{name}.{cid}.gds"
                plan[out] = place_into(out, drawn_libs, rows)
        rows, _labels = _rc.merged_rows(drawn_names, inv, tap)
        plan[f"{work}/LIBRARY_CASES.gds"] = place_into(f"{work}/LIBRARY_CASES.gds", drawn_libs, rows, top="LIBRARY_CASES")
        for member in (f"verification/library/{_rc.LIBRARY_TOP}.gds", f"verification/library/{_rc.LIBRARY_TOP}.cdl"):
            plan[member] = (lambda: h.write_library_streams(klt, cfg))
    for ctl in _rc.expand_controls(cfg):
        base = by_name[ctl["base_cell"]]
        base_gds, base_cdl = h.cell_files(base, paths)
        kind, cid, cell = ctl["kind"], ctl["id"], ctl["base_cell"]
        if kind == "drc_inject_box":
            out = f"{work}/{cell}.{cid}.gds"
            plan[out] = (lambda out=out, base_gds=base_gds, cell=cell, ctl=ctl:
                         klt.extract(base_gds, cell, h.REPO / out, h.inject_spec(ctl)))
        elif kind == "drc_abutted":
            out, placed = f"{work}/{cell}.{cid}.gds", f"{work}/{cell}.{cid}.placed.gds"

            def build_abutted(out=out, placed=placed, base_gds=base_gds, cell=cell, ctl=ctl):
                klt.extract(base_gds, cell, h.REPO / out, h.inject_spec(ctl))
                klt.place({cell: h.REPO / out}, [[(cell, "R0")] * 3], h.REPO / placed)

            plan[placed] = plan[out] = build_abutted
        elif kind == "grid_offset":
            pass  # writes checks.json only: no drc/lvs envelope names a stream of it
        elif kind == "lvs_fault":
            out = f"{work}/{cid}.cdl"
            plan[out] = (lambda out=out, base_cdl=base_cdl, cell=cell, ctl=ctl:
                         (h.REPO / out).write_text(h.fault_cdl(base_cdl, cell, ctl["variant"])))
        else:  # lvs_nfin and any other extract + wrong-nfin CDL control (run()'s else branch)
            out, cdl = f"{work}/{cell}.{cid}.gds", f"{work}/{cid}.cdl"

            def build_nfin(out=out, cdl=cdl, base_gds=base_gds, base_cdl=base_cdl, cell=cell, ctl=ctl):
                klt.extract(base_gds, cell, h.REPO / out)
                (h.REPO / cdl).write_text(h.wrong_nfin_cdl(base_cdl, cell, ctl["nfin_delta"]))

            plan[out] = plan[cdl] = build_nfin
    return plan


def verify(h, args, klt=None):
    """Re-check a committed record with `klt drc|lvs --check` (hash drift only).

    Every derived input an envelope names -- a stream under verification/.work/
    or the library GDS/CDL -- is first regenerated from the committed sources
    the record cites, with the same constructors that produced it (they write
    deterministic bytes; see klt_helper.py's `save_opts`), and the pinned
    .pdk/ members are re-fetched when missing or off their sha256 pin. A
    committed input is never rewritten: its drift is the signal this re-check
    exists to catch (issue #156). Regeneration roughly doubles the runtime of
    the check loop itself; each envelope names what was regenerated for it.
    """
    klt = klt or h.Klt(args.klt)
    record = Path(args.verify)
    envs = []  # (cmd, envelope, input paths): the decoded JSON is dropped here
    needed = {}  # input path -> first referring envelope, in read order
    for env in sorted(record.rglob("*.json")):
        cmd = env.name.split(".")[0]
        if cmd not in ("drc", "lvs") or env.name.endswith(".request.json"):
            continue
        try:
            obj = json.loads(env.read_text())
        except (OSError, ValueError) as e:
            raise h.SetupError(f"cannot read envelope {h.rel(env)}: {e}")
        paths = env_input_paths(obj)
        del obj  # release the decoded envelope before the next decode
        envs.append((cmd, env, paths))
        for p in paths:
            needed.setdefault(p, env)
    if not envs:
        print(f"no drc/lvs envelopes under {h.rel(record)}; nothing re-checked")
        return 0
    regen = {}
    if any(p.startswith("verification/.pdk/") for p in needed):
        cfg = h.load_cells(Path(args.cells))
        pdk = h.HERE / ".pdk"
        pin = h.pdk_paths(cfg, pdk)
        if any(not pin[k].is_file() or h.sha256_file(pin[k]) != spec["sha256"]
               for k, spec in cfg["pdk"]["files"].items()):
            h.fetch_pdk(cfg, pdk)
    derived = sorted(p for p in needed if is_derived_input(p))
    if derived:
        cfg = h.load_cells(Path(args.cells))
        plan = h.derived_plan(klt, cfg, h.pdk_paths(cfg, h.HERE / ".pdk"))
        (h.HERE / ".work").mkdir(exist_ok=True)
        for p in derived:
            build = plan.get(p)
            if build is None:
                raise h.SetupError(f"{p} is derived but this harness cannot regenerate it "
                                 f"(named by {h.rel(needed[p])}); refusing to check against a stale copy")
            build()
            regen[p] = True
            print(f"regen {p}")
    bad = 0
    for cmd, env, paths in envs:
        rc = klt.check(cmd, env)
        hit = sorted(p for p in paths if p in regen)
        note = f" [regen {', '.join(hit)}]" if hit else ""
        print(f"{'ok   ' if rc == 0 else 'DRIFT'} {h.rel(env)}{note}")
        bad += rc != 0
    return 1 if bad else 0
