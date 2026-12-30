# Routed counter8 and scan counter: LVS without flattening, merged tree (2026-12-29, issue #424)

klt 0.10.0 (the CI pin). Predictive-PDK tool results only.

Re-take of `../20261229T183121Z-klt0.10.0/` after merging `main`, which changed
the library CDL and LEF (#409). The routed DEFs are unchanged. Plain counter:
this directory (with `controls/`). Scan counter:
`../20261229T203455Z-klt0.10.0/`.

| Block | `klt drc` | LVS, post-route netlist | LVS, VDD split per rail |
|---|---|---|---|
| counter8 | clean | match, 0 errors | mismatch, 43 errors |
| scan counter8 | clean | match, 0 errors | mismatch, 39 errors |

Negative controls (plain counter, `controls/summary.json`): `drc-m3-spacing`
and `lvs-swapped-connections` CAUGHT, all guards held.

The [first record](../20261229T183121Z-klt0.10.0/findings.md) states what the
hierarchical compare does not check (`body_verification.status: "unchecked"`,
klayout-tools#12083); that applies here unchanged.
