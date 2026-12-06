"""Markdown record formatter for run_regression.py (pure: no I/O, no tool calls)."""
from __future__ import annotations

import json


def q(v):
    return json.dumps(v, separators=(",", ":"))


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
