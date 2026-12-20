# Findings of record 20261220T000644Z-klt0.10.0

What `klt drc` and `klt lvs` report on the merged routed counter8, and why. Written
2026-12-20 for `spec/stdcells.md` "Integration design" items 3 and 4, in the form
decision 0004 asks for: the case, the rule id, the deck content hash, the DRM table,
and a reading.

ASAP7 is a predictive PDK. Everything here is a tool result against a model: no
silicon, no measurement, no timing number.

## The run

| | |
|---|---|
| Driver | `integration/run_drc_lvs.py`, transcript `integration/counter8_drc_lvs.txt` |
| klt | 0.10.0 (CI pin), git `9152898a`, klayout Python module 0.30.14, KLayout binary 0.30.12 |
| DRC deck | packaged `asap7.drc`, `sha256:82a03bffe81e6335038cf687333983dde090d4c262f72bc64d4dde7345dddd9f`, 272 rule categories expected and observed |
| Layout | `integration/.work/counter8_routed.gds`, `sha256:c0bb7b6a27d9f66c6ebc70c2690c65c57bf3b6c11bf6fae85cb73cc6606e003b`, dbu 0.00025 um |
| Input DEF | `integration/counter8_routed.def`, `sha256:8f7b116989466a0bb576e772529cf3dd3a2a94ba08fad87e7f124dc92d011f58` |
| Verdict | `SIGNOFF_DRC violations`, `SIGNOFF_LVS mismatch`, `SIGNOFF_LVS_RAILVDD match`, `SIGNOFF_VERDICT findings` |

No waiver applies to anything in this record (`waivers: []` in `signoff.json`).

All 15 M1 power rails run from x = 270 to 4104 nm. KLayout's independent
LEF/DEF reader agrees on the complete M1 geometry (zero XOR area). This run
supersedes `20261219T233931Z-klt0.10.0` and reproduces its GDS and CDL digests.
It adds strict rejection of unsupported DEF geometry, checks external port
connectivity in the CDL, and binds the control record to both deck hashes and
the complete input inventory, including the three tool-selection files.

## 1. DRC: two violations, one via landing (item 3)

`counter8_routed.drc.json`: `status: violations`, 2 violations, both in
`OAI21x1_A7S_75t_R`.

| Rule | Marker (nm) | DRM |
|---|---|---|
| `V1.M1.EN.1` | (2304, 576; 2322, 594) | Table 3.13.1: minimum enclosure of V1 by M1 on two opposite sides >= 5&2 nm |
| `M1.S.2` | (2286, 594; 2304, 596) | Table 3.12.1: minimum tip-to-side M1 spacing, one edge <= 36 nm and the other > 36 nm, 25 nm |

**The case.** Instance `_57_` (`OAI21x1_A7S_75t_R`, `+ PLACED ( 2160 540 ) FS`), output
pin `Y`. Net `_28_` lands on it with `NEW M1 ( 2313 585 ) VIA12`. In the stream, all in nm:

- the pin's M1 port is two rectangles, LEF `RECT 0.108 0.216 0.162 0.234` drawn at
  [2268, 2322] x [576, 594] and `RECT 0.108 0.103 0.126 0.216` at
  [2268, 2286] x [576, 707];
- the `VIA12` cut (`V1`) is [2304, 2322] x [576, 594]: flush with the first rectangle's
  right and top edges;
- the via's M1 landing pad, the tech LEF's `RECT -0.009 -0.011 0.009 0.011`, is
  [2304, 2322] x [574, 596].

**Reading of `V1.M1.EN.1`.** M1 encloses the cut by 36 nm on the left, 0 nm on the
right, and 2 nm at the top and bottom, and all of that 2 nm is the pad. No pair of
opposite sides has 5 nm and 2 nm, which the DRM text requires. The deck and the DRM
agree, so this is not a deck finding: the DRM forbids the landing and the route draws
it. OpenROAD's own detailed-route checker passes the same route
(`integration/counter8_route_drc.rpt` is empty) because the pinned tech LEF gives
`VIA12`'s M1 rectangle no end-cap beyond the cut in x; the router's rule model has
nothing to enforce here.

**Reading of `M1.S.2`.** The pad overhangs the pin rectangle by 2 nm at the top. That
2 nm edge at x = 2304 faces the second pin rectangle's right edge at x = 2286 across
an 18 nm gap, and the facing edge is 113 nm long. The deck applies `M1.S.2` to facing
edges whether or not they belong to one merged polygon; the DRM words the rule as
spacing "between two M1 layer polygons' edges", and after the pad overlaps the pin
these two edges are corners of one polygon. That wording is the only respect in which
the deck could be said to disagree with the DRM here, and it does not change the
verdict: the same landing is forbidden by `V1.M1.EN.1`.

**Recorded counterfactual.** `controls/diag-via-inboard.counter8_routed.drc.json` is
the same DEF with that one via moved 9 nm inboard (`NEW M1 ( 2304 585 ) VIA12`):
`V1.M1.EN.1` is gone and `M1.S.2` remains, now on the 9 nm between the pad's overhang
and the strip. Both findings belong to the one landing.

**Upstream.** This is the class klayout-tools#9122 records for the v0.10.0 deck, same
deck hash: `V1.M1.EN.1` and M1 tip markers that survive place-and-route with no
covering repair, for consumers to record as a deck-versus-flow disagreement.
klayout-tools#7562 pins the deck's flush-0 nm and notch-fragment behaviour with
fixtures. Nothing was filed upstream for this record; #368 tracks the flow change.

## 2. LVS: the VDD grid is open (item 4)

`counter8_routed.lvs.json`, against the post-route netlist: `status: mismatch`, 174
errors — 142 `device.unmatched` (119 `pmos_rvt`, 23 `nmos_rvt`, all on the reference
side), 13 `net.merged`, 19 `net.split`. Devices 302 on each side, 160 matched; nets 146
in the layout against 140 in the reference; pins 12 against 11, all 12 matched (the
layout's extra pin is the deck's synthesized `vsubs`).

`counter8_routed.lvs-railvdd.json`, against the same netlist with each instance's VDD
pin on the rail island it touches: `status: match`, 0 errors, 302/302 devices, 146/146
nets, 12/12 pins. Its 16 warnings are the three families every `match` on this deck
carries: 12 `device.finfet_bulk_tied` (six masters, two polarities), 2
`device.body_unverified`, 2 `topology.flattened`.

**Reading.** The PDN stage of `par_counter8.tcl` lays M1 followpin rails only. The
metal holds 7 VDD islands, the rails at y = 540, 1080, 1620, 2160, 2700, 3240 and
3780 nm, and 8 VSS islands; nothing straps any of them (`supply_rail_islands` in
`signoff.json`). The post-route netlist has one `VDD`. Splitting the reference's VDD
exactly as the metal draws it is the whole difference between `mismatch` and `match`,
so the open VDD grid is the whole of the item-4 mismatch.

**VSS needs its own sentence.** The reference keeps one `VSS` net and it matches, but
that is not evidence of a strapped VSS grid: the deck has 8 VSS islands in metal too.
Under `options.finfet_bulk: {nmos: VSS}` every nMOS body is joined, per cell, to the
deck's single synthesized substrate net, which makes the VSS rails one net in the
comparison. klt's own report says so: each `device.finfet_bulk_tied` entry carries
"the bulk connectivity is a caller assertion, not geometry read from the layout".

## 3. What the controls establish

`integration/negctl_drc_lvs.txt`, envelopes under `controls/`. Both controls CAUGHT,
the diagnosis CONFIRMED, all three guards HELD.

- `drc-m3-spacing`: a second M3 wire 27 nm from an existing one (`NEW M3 ( 1296 657 )
  ( 1296 810 )` on net `_00_`) reports `M3.S.1` x1, which the unmodified DEF does not.
  The stub is on the same net, so the copy's LVS still matches: geometry only.
- `lvs-swapped-connections`: `_66_/D` and `_67_/D` exchanged between their nets. The
  copy streams to the same GDS bytes and reports the same DRC, and the VDD-per-rail
  reference flips from `match` to `mismatch` with 140 errors: connectivity only.
- The same swap against the post-route netlist is refused as `NOT-ESTABLISHED`, because
  the unmodified DEF already mismatches there: an existing finding establishes nothing.
- An unmodified copy reports nothing new: `MISSED` on both checks.
- A DEF naming `VIA99` is refused by the stream-out, and the control reads `NOT-RUN`:
  a setup error is not a control.

## 4. Coverage of the pinned deck

`coverage` in `counter8_routed.drc.json`: 272 of 272 rule categories checked, none
skipped, unchecked or unknown; the coverage assertion is satisfied. Two limits stay:

- **62 rule ids are unmodeled.** 31 of them touch layers this block draws:
  `ACTIVE.AUX.3`, `ACTIVE.LUP.1`, `GATE.AUX.2`, `V0.LIG.AUX.2`, `V0.LIG.EN.4`,
  `V0.LISD.EN.2`, `V0.LISD.EN.3`, `V0.M1.AUX.3`, `V0.S.1`-`V0.S.4`,
  `V1.M2.AUX.2`, `V1.S.1`-`V1.S.4`, `V2.M3.AUX.2`, `V2.S.1`-`V2.S.4`,
  `V3.S.1`-`V3.S.4`, `M4.AUX.4`, `M4.S.3`-`M4.S.5`, `M4.W.4`. The rest are on
  M5-M9 and V4-V9, which the block does not draw. The unmodeled BEOL rules are the
  via spacing and enclosure rules that depend on track assignment: no `V0.S`,
  `V1.S`, `V2.S` or `V3.S` spacing rule is checked, nor `V0.LIG.EN.4`.
- **5 FEOL rules run in isolation only**: `FIN.W.2`, `GATE.S.3`, `NSELECT.W.1`,
  `PSELECT.W.1`, `WELL.W.1`.

A `violations` result on two rules says nothing about the 31 unmodeled ones, and
neither would a `clean` result.

## What this record does not say

- That the deck is right. A clean result on independently drawn geometry is evidence,
  not proof.
- That VDD or VSS is delivered anywhere. `M1.S.2` and `V1.M1.EN.1` aside, no claim is
  made about power connectivity beyond the two LVS envelopes above.
- Anything about timing.
