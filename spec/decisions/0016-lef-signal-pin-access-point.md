# 0016 — LEF: every signal pin keeps an M2-row-track via crossing

Status: accepted (issue #122). Date: 2026-11-15.

## Context

OpenROAD's detailed router refuses the integration design with
`[ERROR DRT-0073] No access point for _66_/D (DFFHQNx1_A7S_75t_R)` (recorded in
`integration/` by issue #109): a router cannot place a V1 on a signal pin whose
every M1-track × M2-row-track crossing is covered by the cell's own M2
obstruction. A scripted check of the committed LEF (`verification/check_lef.py`,
id `access_point`) flags six such pins across five macros — `DFFHQNx1/D`,
`DHLx1/CLK`, `NOR2x1/Y`, `XNOR2x1/A`, `XOR2x1/A`, `XOR2x1/Y`.

The root cause is in the LEF writer, not the drawn cells: `design/write_lef.py`
emitted `obs_m2` as every M2 shape in the cell, including the pin's own net. For
each of the six pins the M2 over the blocked crossing is the pin's own net
(V1-connected to its own M1 — verified from the committed GDS), so the LEF told
the router that the one place the net already reaches M2 is off limits. The fix
moves those shapes into the pin's port and out of the obstruction; the same
"metal the net may land on is port geometry, not obstruction" rule `obs_m1`
already applied to M1.

`spec/stdcells.md` line 57 ("Pin layer / access": signal pins on M1 on the
36 nm vertical track grid; access from M2 through V1) already requires this in
substance; this record only makes it testable text in the "Views" LEF row. It is
a tightening. The M1 pin stripes and drawn GDS stay the same. The writer now
emits each pin's V1-connected M2 as port geometry. In the regenerated LEF this
moves 26 M2 rectangles into 20 signal ports across 12 macros. Six of those
pins had lost every candidate crossing under the old obstruction rule.

## Decision

1. The "Views" LEF acceptance in `spec/stdcells.md` additionally requires: every
   signal pin of every macro has at least one M1-track × M2-row-track point
   where an 18 nm V1 cut fits clear of the cell's M2 obstruction and of every
   other pin's port M2 (a neighbour's port M2 over the crossing blocks it as
   an obstruction would).
2. `verification/check_lef.py` asserts it (check id `access_point`), with a
   negative control in `verification/test_check_lef.py`. The check models the
   full 18 nm cut footprint against the M1 stripe and foreign M2 at the track
   crossing. OpenROAD checks enclosure, spacing and access in a placed design.
   The counter run exercises `DFFHQNx1/D` on eight instances. For library-wide
   evidence, `integration/pin_access.sh` routes a fixture with all 56 signal pins
   on the 18 signal-bearing masters through the same detailed router. It reopens
   the routed DEF and checks coverage against the LEF. The per-pin record is
   `integration/pin_access.txt`. Coverage is for that placement and track grid.
3. A pin's net M2 (the M2 reached from the pin's claimed M1 through V1 cuts,
   grown to closure) is part of that pin's PORT in `layout/A7S_75t_R.lef`, and
   never part of OBS. `design/write_lef.py` derives both from the committed GDS.

## DRC/LVS evidence

The five affected macros pass standalone DRC, abutment checks and LVS on their
current GDS hashes in the [klt 0.10.0 regression record](../../verification/records/20261207T125736Z-klt0.10.0/summary.md).
The November 15 run used pre-end-cap GDS for `NOR2x1`, `DHLx1` and `DFFHQNx1`.
[The supersession index](../../verification/records/SUPERSEDED.txt) points
from that historical run to the December 7 record.

## Limits

The LEF check uses the six interior offsets in the pinned `tracks.tcl`. The
router also defines a row-boundary track at y = 270 nm, where an in-cell
18 nm cut would need M1 extending to y = 279 nm. The pinned grid has no track
at y = 261 nm.

The check models the 18 × 18 nm V1 cut alone. OpenROAD places the
`VIA12` via (`VIA_VIA12` in the streamed layout), which includes an 18 × 22 nm
M1 landing pad and a 28 × 18 nm M2 landing pad that joins the routed M2 wire.
For a cut flush with the end of an 18 nm-wide M1 stripe, the merged pad and
stripe give 0 nm of M1 enclosure on both sides across the stripe. Along the
stripe the pad supplies (22 − 18) / 2 = 2 nm beyond the flush end, and the
stripe supplies at least 5 nm on the other side when it extends that far past
the cut. That 2 nm / 5 nm pair on one axis satisfies `V1.M1.EN.1` in the klt
0.10.0 deck ([decision 0014](0014-v1-end-caps-on-m1-stripe-ends.md)). The
cut-based check does not measure that enclosure or the M2 wire's clearance.

No timing statement anywhere; ASAP7 stays a predictive PDK and nothing here is
fabricated or measured.
