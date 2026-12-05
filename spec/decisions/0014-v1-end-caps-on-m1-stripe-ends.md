# 0014 — A stripe that carries a V1 at its end runs past the via (V1.M1.EN.1)

Status: accepted (issue #333). Date: 2026-12-05.

## Context

Decision 0009 item 6 let a stripe "meant for a V1 end flush with it or 5 nm past
it". Every klt deck before 0.10.0 declared `V1.M1.EN.1` (DRM Table 3.13.1, M1
enclosure of V1) a gap, so a flush end was never checked. The deck shipped in klt
0.10.0 (content hash `sha256:82a03bff...`, 272 rule categories) implements it: on
each axis a via needs 2 nm of M1 on both sides and 5 nm on one, and it violates
when both axes fall short. An 18 nm V1 on an 18 nm stripe has 0 nm left and right,
so a stripe that ends flush with the via fails on the second axis as well.
Measured on the committed GDS at `39b3311d`: 17 vias in five cells (`AOI21x1` 1,
`OAI21x1` 1, `NOR2x1` 2, `DHLx1` 6, `DFFHQNx1` 7), and through them every DRC
abutment case of those cells and the merged stream.

## Decision

1. An M1 stripe that carries a V1 at its end runs at least 2 nm past the via, and
   5 nm where no neighbour rule forbids it. This amends decision 0009 item 6:
   "flush with it" is withdrawn. Decision 0008 ("5 nm past a V1 where the
   neighbours allow it") stands.
2. The 17 ends take a 2 nm end-cap. Where the stripe runs to a rail it now stops
   at y 34 or y 236, 25 nm from the rail (`M1.S.2`), the ends decision 0009 item 6
   already gives a full-height stripe. A gate stripe with a link via on row 108 or
   144 takes `gate_link`, which already drew that end. No via, gate, diffusion or
   cell size changes, and no CDL changes.
3. One end needs more than 2 nm: the `m1` feedback stripe of `DFFHQNx1`
   (x 720..738). Ending 2 nm past its via (y 70) would sit 19.3 nm from the corner
   of the VSS stub at its left (`M1.S.6` needs 20 nm), and every end from y 63 to
   y 71 is under 20 nm. The stripe runs to y 61, below the stub's top edge (y 63),
   where the two face each other side to side at 18 nm (`M1.S.1`).
4. `verification/cells.json` gains the control `drawn-v1-m1-enclosure`: an
   18 x 18 nm V1 on the top end of the Y stripe of `INVx1_A7S_75t_R`, as wide as
   the stripe and flush with it. It must fire `V1.M1.EN.1` and must not fire on
   the clean cell. On a deck that does not declare the rule (every klt before
   0.10.0, the CI pin `0.9.0` included) the control is recorded `KNOWN-GAP`, which
   is not a catch and exercises nothing.
5. `spec/stdcells.md` is not changed and no row is relaxed.

## Result, as recorded

The full regression under klt `0.10.0` (deck `sha256:82a03bff...`, 272 rule
categories), exit 0: the five cells are DRC clean standalone and in all 19 DRC
abutment cases with LVS `match`; `case2-pairs` is clean for all 22 drawn cells;
the merged library stream (924 cases on 2200 rows) is `status: clean`; library LVS
is `match`; `drawn-v1-m1-enclosure` is `CAUGHT`, and the unexercised rule ids
fall from 200 to 199. Under the CI pin `0.9.0` (267 rule categories) the same
cells pass and the control is `KNOWN-GAP`. That run is not committed: a record
taken under klt `0.10.0` does not yet pass CI's evidence lint (issue #110), so the
records cited for items 3 and 4 predate this change for these five cells.

## Limits

- A clean result is evidence on these 17 ends, not proof the deck is right.
- Until the CI pin moves to a deck that declares `V1.M1.EN.1` (issue #110), CI's
  own DRC cannot see this defect; the control is `KNOWN-GAP` there.
- Predictive PDK; every result is a `klt` tool result, not a measurement.
