# Routed counter8 and scan counter: LVS without flattening (2026-12-29, issue #424)

klt 0.10.0 (the CI pin). The fix this needed, klayout-tools#4516 for
klayout-tools#4514, is an ancestor of the `v0.10.0` tag. Predictive-PDK tool
results only.

Neither `flatten_layout` nor `flatten_reference` is set. Plain counter: this
directory (with `controls/`). Scan counter:
`../20261229T183205Z-klt0.10.0/`.

| Block | `klt drc` | LVS, post-route netlist | LVS, VDD split per rail |
|---|---|---|---|
| counter8 | clean | match, 0 errors | mismatch, 43 errors |
| scan counter8 | clean | match, 0 errors | mismatch, 39 errors |

- Negative controls (plain counter, `controls/summary.json`):
  `drc-m3-spacing` and `lvs-swapped-connections` CAUGHT, all guards held.
- `counts.devices` and `counts.nets` in a hierarchical report are per circuit
  compared (each master once, plus the top), so they do not compare with the
  flattened totals of earlier records.

## What the hierarchical compare does not check

Each LVS envelope here reads `body_verification.status: "unchecked"`: klt
inspects only the top circuit's own devices, and the routed tops draw none. The
flattened records read `unverified` and carry two `device.body_unverified`
warnings. The bodies are no better tied than before; the report no longer says
so. The `device.finfet_bulk_tied` warnings, which the spec requires, are still
present (12, per master and polarity). Filed as klayout-tools#12083, with its
reproducer.

## Defect fixed on the way

Since #411 the driver writes `kind: "counter8_routed-drc-lvs"`, while
`negctl_drc_lvs.py --record` required `counter8-routed-drc-lvs` and refused the
record. The control script now derives the name as the driver does.
