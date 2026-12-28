"""Markdown record formatter for run_regression.py (pure: no I/O, no tool calls)."""
from __future__ import annotations

import json


def q(v):
    return json.dumps(v, separators=(",", ":"))


VT_NAME = {"97/0": "SLVT", "98/0": "LVT", "110/0": "SRAMVT"}
VT_ENCLOSURE_RULES = (("active_side_nm", "ACTIVE.EN.1", 46), ("active_end_nm", "ACTIVE.EN.2", 27),
                      ("gate_side_nm", "GATE.EX.1", 7), ("gate_end_nm", "GATE.EX.2", 7))


def summary(m, rows):
    def drc_cols(r):
        env = r.get("drc_envelope")
        if not env:
            return "", "", ""
        c = env.get("coverage", {})
        return (q(c.get("layers_in_stream_without_rules")), q(c.get("rules_skipped")), q(c.get("deck_scope")))

    def prov(r):
        env = r.get("drc_envelope") or r.get("lvs_envelope") or {}
        p = env.get("provenance", {})
        return p.get("deck", {}).get("content_hash", "")

    lines = [
        f"# Regression record {m['record_id']}", "",
        f"- overall: **{m['overall']}**",
        f"- klt: `{m['klt_version']}`, klayout: `{m['klayout_version']}`",
        f"- PDK: {m['pdk']['name']} v{m['pdk']['version']} ({m['pdk']['asap7_release']})",
        f"- PDK file sha256: `{q(m['pdk_files_sha256'])}`",
        f"- DRC deck: `{m['deck']['path']}`, {m['deck']['rule_categories']} rule categories",
        f"- DRC deck content hash (from the envelope): `{prov(rows[0]) if rows else ''}`",
        f"- {m['statement']}", "",
        "Coverage columns are quoted verbatim from each klt DRC envelope (`coverage.*`).", "",
        "| cell | DRC | LVS | power_connectivity.status | LVS category_counts | layers_in_stream_without_rules | rules_skipped | deck_scope |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        lvs = r.get("lvs_envelope") or {}
        pc = q((lvs.get("power_connectivity") or {}).get("status")) if lvs else "n/a"
        cc = q(lvs.get("category_counts")) if lvs else "n/a"
        lines.append(f"| {r['cell']} | {r['drc']} | {r['lvs']} | {pc} | {cc} | " + " | ".join(drc_cols(r)) + " |")
    drawn = [r for r in rows if r.get("files_sha256")]
    abutted = [r for r in rows if r.get("cases")]
    if drawn:
        lines += ["", "## Drawn cells", "", "| cell | reproducible (script re-run, sha256 of GDS) | gds sha256 | cdl sha256 | script sha256 |", "|---|---|---|---|---|"]
        for r in drawn:
            h = r["files_sha256"]
            lines.append(f"| {r['cell']} | {r.get('reproducible')} | `{h['gds']}` | `{h.get('cdl', 'n/a')}` | `{h['script']}` |")
    if abutted:
        lines += ["", "### Abutment and grid cases (spec/stdcells.md, DRC acceptance 1, 3, 5)", "",
                  "| cell | case | kind | result | observed |", "|---|---|---|---|---|"]
        for r in abutted:
            for c in r["cases"]:
                lines.append(f"| {r['cell']} | {c['id']} | {c['kind']} | {c['result']} | {q(c.get('observed') or c.get('error'))} |")
    mg = m.get("merged_stream")
    if mg:
        lines += ["", "## Merged test-layout stream (one `klt drc` request, cases 1-4 of every drawn cell)", "",
                  f"- result: **{mg['result']}**; {mg['cases']} cases on {mg['rows']} rows, {mg['cells']} cells; stream sha256 `{mg.get('gds_sha256')}`",
                  f"- observed: `{q(mg.get('observed') or mg.get('error'))}`"]
    fc = m.get("family_coverage")
    if fc:
        lines += ["", "## Negative-control coverage per rule family (spec/stdcells.md)", "", "| family | rules fired by a caught control |", "|---|---|"]
        for f, rl in fc["families"].items():
            lines.append(f"| {f} | {', '.join(f'`{r}`' for r in rl) if rl else '**NO CONTROL FIRES (unexercised)**'} |")
    for r in rows:
        if r.get("abutment_verdict"):
            sa = (r.get("drc_envelope") or {}).get("rule_counts")
            lines.append(f"\nABUTMENT VERDICT {r['cell']} (decision {r['abutment_verdict']}): the DRC verdict is its abutment "
                         f"cases; the standalone result is `{r['drc_standalone']}` with rule counts `{q(sa)}`, recorded in its drc.json.")
    recon = [r for r in rows if r.get("nfin_reconcile")]
    if recon:
        lines += ["", "## NFIN of the kept `klt extract` netlist against the CDL (exact, per device class)", "",
                  "| cell | result | extract nfin | cdl nfin |", "|---|---|---|---|"]
        for r in recon:
            n = r["nfin_reconcile"]
            o = n.get("observed") or {}
            lines.append(f"| {r['cell']} | {n['result']} | {q(o.get('extract', n.get('error')))} | {q(o.get('cdl', ''))} |")
    variants = [r for r in recon if (r["nfin_reconcile"] or {}).get("expected_classes")]
    if variants:
        lines += ["", "Threshold variants (issue #410) extract under exactly their marker's device classes, fin counts unchanged "
                  "from the RVT cell (`nfin-reconcile`, `expected_classes`): "
                  + "; ".join(f"{r['cell']} `{', '.join((r['nfin_reconcile'].get('observed') or {}).get('classes') or [])}`" for r in variants) + "."]
    structural = [r for r in rows if r.get("structure")]
    if structural:
        lines += ["", "## Fill and tap structural check (zero extracted devices, expected layer set)", "",
                  "| cell | result | observed |", "|---|---|---|"]
        for r in structural:
            st = r["structure"]
            lines.append(f"| {r['cell']} | {st['result']} | {q(st.get('observed') or st.get('error'))} |")
    if m.get("library"):
        lib = m["library"]
        lines += ["", "## Library LVS (item 4 form: merged stream vs library CDL)", "",
                  f"- result: **{lib['result']}** over {len(lib['cells'])} drawn cells, flattened on both sides",
                  f"- observed: `{q(lib.get('observed') or lib.get('error'))}`",
                  f"- stream and CDL sha256: `{q(lib['files_sha256'])}`"]
    if m.get("lef"):
        lf = m["lef"]
        cells = (lf.get("check") or {}).get("cells", {})
        lines += ["", "## LEF view (regenerated from the GDS, then checked against it)", "",
                  f"- result: **{lf['result']}**; regenerated byte-identically: `{lf['reproducible']}`; "
                  f"`{lf['lef']}` sha256 `{lf.get('lef_sha256', '')}`",
                  f"- cells checked: {len(cells)}, failing: {', '.join(n for n, c in cells.items() if c['result'] != 'PASS') or 'none'}"]
        if lf.get("error"):
            lines.append(f"- error: {lf['error']}")
    if m.get("threshold_rows"):
        lines += ["", "## Mixed-threshold rows (issue #410; one `klt drc` per row, markers from `klt_helper.py vt`)", "",
                  "Each row mixes RVT cells (no marker) with LVT (98/0) and SLVT (97/0) twins: a same-threshold seam is two "
                  "markers that merge into one polygon, a different-threshold boundary is two that touch with zero shared "
                  "area (VT.AUX.2). `markers` lists the merged polygons per layer, `overlaps` the area each pair shares, and "
                  "`least_enclosure` how the merged marker boundaries meet the deck's enclosure rules, by the deck's own "
                  "enclosing metric (`projection`) on the placed stream: the least enclosure of every ACTIVE the marker "
                  "covers and the least extension past every gate it passes, sideways and at the ends.", "",
                  "| row | cells | result | observed |", "|---|---|---|---|"]
        for r in m["threshold_rows"]:
            lines.append(f"| {r['id']} | {', '.join(r['cells'])} | {r['result']} | {q(r.get('observed') or r.get('error'))} |")
            vt = (r.get("observed") or {}).get("markers") or {}
            for key, least in sorted((vt.get("least_enclosure") or {}).items()):
                name = VT_NAME.get(key, key)
                spans = ", ".join(f"x {p['bbox_nm'][0]}..{p['bbox_nm'][2]} nm" for p in vt.get("markers", {}).get(key, []))
                shared = ", ".join(f"{o['area_nm2']} nm^2 with {o['layers'][1] if o['layers'][0] == key else o['layers'][0]}"
                                   for o in vt.get("overlaps", []) if key in o["layers"]) or "none"
                met = [f"{least[a]} nm ({name}.{rule} needs {d})" for a, rule, d in VT_ENCLOSURE_RULES if least.get(a) is not None]
                lines.append(f"- `{r['id']}` {key} ({name}), {spans}: {least.get('active_covered')} ACTIVE covered, "
                             f"{least.get('gate_passed')} gates passed; least enclosure {'; '.join(met)}; shared area {shared}")
    lines += ["", "## Negative controls (must be CAUGHT)", "", "| control | base cell | result | observed |", "|---|---|---|---|"]
    for c in m["controls"]:
        lines.append(f"| {c['id']} | {c['base_cell']} | {c['result']} | {q(c.get('observed') or c.get('error'))} |")
    for c in m["controls"]:
        if c.get("known_drc_gap"):
            g = c["known_drc_gap"]
            lines.append(f"\nKNOWN-GAP control {c['id']}: this deck does not declare its rule `{c['expect_rule']}` (klt "
                         f"`{m['klt_version']}`, {m['deck']['rule_categories']} rule categories; declared since klt "
                         f"`{g['since_klt']}`, {g['issue']}). The control ran and was not flagged: a documented "
                         f"gap, not a catch.")
    if drawn:
        lines += ["", f"Rules fired by a control on a drawn cell ({len(m['drawn_rules_fired_by_controls'])}): "
                  + ", ".join(f"`{r}`" for r in m["drawn_rules_fired_by_controls"]) + ".", "",
                  f"Rules counted as exercised only as an incidental fire inside another control's rule_counts, "
                  f"pinned by no control's expect_rule (**incidentally exercised**, "
                  f"{len(m['drawn_rules_exercised_incidentally'])}): "
                  + (", ".join(f"`{r}`" for r in m["drawn_rules_exercised_incidentally"]) or "none") + ".", "",
                  f"Rules with no control that fires them on a drawn cell, **unexercised** ({len(m['drawn_rules_unexercised'])} of "
                  f"{m['deck']['rule_categories']}); a clean result says nothing about these until a control makes them fire:", ""]
        fam = {}
        for r in m["drawn_rules_unexercised"]:
            fam.setdefault(r.split(".")[0], []).append(r)
        for f in sorted(fam):
            lines.append(f"- {f} ({len(fam[f])}): " + ", ".join(f"`{r}`" for r in fam[f]))
    for r in rows:
        if r.get("known_drc_gap"):
            lines.append(f"\nKNOWN-GAP {r['cell']}: {r['known_drc_gap']}. The klt error is kept in the cell's drc.error.txt.")
        if r.get("error"):
            lines.append(f"\nERROR {r['cell']}: {r['error']}")
    return "\n".join(lines) + "\n"
