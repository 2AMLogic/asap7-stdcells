# 0017 — Anchor top-level pin names in per-cell LVS

Issue #376, 2026-12-21.

## Context

The LEF writer takes its signal pin names from the drawn labels. With a CDL
reference, klt 0.10.0 can pair nets by topology and report a match even after
two port names are exchanged throughout the device connections. On the
one-PMOS tie-high cell this permits `H` and `VSS` to trade drain and gate.
The original gate/source wiring control exercises a different fault.

## Decision

Enable `options.anchor_top_level_pins` on per-cell comparisons and their
controls. Retain the declared FinFET bulk connections. A clean match must
report anchoring enabled and at least one pin anchored. For each drawn cell,
every signal pin in its CDL declaration must appear in the `details.pins` list
of `topology.top_level_pins_anchored`. The supply pins `VDD` and `VSS` are
exempt from this name check. For example, the inverter anchors `A`, `Y` and
`VDD`, and its extracted substrate label is `VSS,VSUBS`.

For each drawn CDL, exchange two pins on every MOS card while keeping the
declared interface fixed. Require a mismatch with a `hints.rejected` error
whose `details.anchored_top_level_pin` names either exchanged pin. The
one-device cells exercise gate/drain exchange directly. The four shipped
references also match with anchoring enabled, so they use the same per-cell
request.

The per-cell envelopes and the `lvs-pinswap-*` controls are in the
[regression record](../../verification/records/20261221T193506Z-klt0.10.0/summary.md).
