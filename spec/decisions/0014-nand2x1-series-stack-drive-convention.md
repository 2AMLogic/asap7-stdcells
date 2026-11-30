# 0014 — NAND2x1 series-stack drive convention: keep three fins

Status: accepted (issue #234). Date: 2026-11-23.

## Context

Decision 0008 fixes the `x1` drive of every logic cell as the unit-drive rule:
every device at the `INVx1` fin count (`NFIN=3`), stacks not widened. The
shipped `NAND2x1_ASAP7_75t_R` in the pinned lambdapdk 0.2.17
`asap7sc7p5t_28_R.cdl` instead carries `nfin` 6/6/3/3, that is six fins on
both series nMOS devices and three on the two pMOS devices; the pinned CDL and
the pinned GDS agree. The drawn `NAND2x1_A7S_75t_R` carries `NFIN=3` on all
four devices.

The [2026-11-21 probe records](../../verification/probes/characterize-tt/records/2026-11-21/)
cover both NAND2x1 inputs on a 4×4 slew/load grid at TT, 0.70 V and 25 °C
using BSIM-CMG OSDI (issue #232). Each falling-delay ratio divides the probe
`cell_fall` by the published asap7sc7p5t RVT TT NLDM Liberty value for the
same input, slew and load index.

| NAND2x1 probe | A→Y falling-delay ratio | B→Y falling-delay ratio |
|---|---:|---:|
| [Drawn, three fins per device, default 20/80 slew thresholds](../../verification/probes/characterize-tt/records/2026-11-21/compare-NAND2x1-drawn.md) | 1.11–1.76 | 1.20–1.82 |
| [Same drawn netlist, the shipped library's 10/90 slew thresholds](../../verification/probes/characterize-tt/records/2026-11-21/compare-NAND2x1-slew1090.md) | 1.02–1.74 | 1.09–1.80 |
| [Same netlist, only the two series nMOS widened to six fins, 20/80](../../verification/probes/characterize-tt/records/2026-11-21/compare-NAND2x1-nfin6.md) | 0.76–1.03 | 0.81–1.05 |

Two things in the Liberty-denominator ratios are not drive differences:

- **Slew-threshold mismatch.** The published Liberty uses 10/90 input-slew
  thresholds and the probe defaults to 20/80, so at a given slew index the two
  mean different input ramps. The 10/90 row runs the identical netlist under
  the Liberty's thresholds; it is the matched comparison, and the 20/80 row
  overstates the low end of the band by about 9%.
- **Flow offset.** The probe netlists are device-only `klt extract` output with
  zero parasitic R and C, and the same probe run on the shipped six-fin cell
  reads 0.76–1.05 times the Liberty. A ratio against the Liberty therefore
  mixes the drive difference with the probe's offset from ASU's published
  characterization. The like-for-like drive figure is the drawn-to-six-fin
  ratio from the same probe at the same thresholds: `cell_fall` is 1.36–1.87
  times slower with three fins, rising with load and below 2 because the
  wider stack carries more of its own drain and internal-node capacitance.
  `cell_rise` is 0.87–0.99 times (1–13% faster) with three fins, from the
  smaller nMOS drain capacitance on Y, so the trade is two-sided: three fins
  gives up fall speed and gains a little rise speed.

The six-fin netlist experiment and the probes of the
[shipped GDS](../../verification/probes/characterize-tt/records/2026-11-21/compare-NAND2x1-shipped-gds.md)
and [shipped CDL](../../verification/probes/characterize-tt/records/2026-11-21/compare-NAND2x1-shipped-cdl.md)
agree to within 0.0001 ps across all 128 delay and transition entries.
For example, at 5 ps input slew and 0.72 fF load, all three probes give
5.66 ps for A→Y falling delay. The published Liberty gives 7.48 ps.

The probe is a predictive-model probe, not a characterization of record
(decision 0002). Per decision 0002 §3, every figure above carries the
model-adaptation caveat: the model cards declare `version = 107` while the
OSDI module is BSIM-CMG 111.0.0, and `coremod`, `capmod` and `nseg` are
ignored. These ratios are tool results against a predictive PDK and are not a
statement about any physical part.

## Decision

Operator ruling, 2026-11-23 (attended `/fleet:decide` session, round
20261121-r19, r19-q300, slate r19-s27): option `keep`, **keep three fins and
document the drive difference**. The option to widen the two nMOS devices to
six fins is not adopted.

1. `NAND2x1_A7S_75t_R` keeps `NFIN=3` on all four devices. Decision 0008's
   unit-drive rule is confirmed for this cell, not relaxed; this record
   amends 0008 only by naming the divergence from the shipped library.
   The reason widening is not a sizing tweak is this library's own frame:
   `design/a7s_common.py` draws six fin tracks (`k = 1..3` nMOS, `6..8` pMOS)
   and confines each device to `ACTIVE_Y` of 81 nm, which is three 27 nm fins,
   with the select and well seam at y = 135 nm. A six-fin nMOS cannot be one
   device in that frame; the shipped cell reaches `nfin=6` as a folded pair of
   three-fin fingers, which costs gate columns and cell width. The frame is
   shared by every drawn cell and every recorded abutment case, so changing it
   is an architecture change, not a per-cell choice.
2. `NAND3x1`, AOI and OAI stacks follow the same three-fin unit-drive rule
   by default; they are drawn that way today. The drive penalty against the
   shipped library's cells is **not measured** for these cells, and series
   resistance grows with stack depth, so it is expected to be larger than the
   NAND2x1 figure. What has been measured for them is absolute delay against
   the item-5 budget at the three ratified corners
   ([`verification/corners/records/2026-11-07/run/summary.md`](../../verification/corners/records/2026-11-07/run/summary.md)),
   for example `NAND3x1` at 18.33 ps (TT), 13.12 ps (FF) and 27.86 ps (SS),
   all passing with margin. That is a budget check, not a comparison with the
   shipped cells.

## Consequences

- No layout, CDL or `design/` change; the existing DRC, LVS and abutment
  records for `NAND2x1_A7S_75t_R` stand untouched.
- Against the published Liberty on the tested TT grid, with matched 10/90
  thresholds, the drawn NAND2x1 falling delay was 1.02 to 1.80 times the
  Liberty value; at the probe's default 20/80 thresholds it was 1.11 to 1.82.
  The like-for-like drive difference from the same probe is 1.36 to 1.87 times
  slower falling and 0.87 to 0.99 times (faster) rising than the six-fin
  netlist. The six-fin netlist gave 0.76 to 1.05 times the Liberty value.
- A later issue that widens the series stacks must change the shared fin and
  active frame in `design/a7s_common.py` (or fold devices), update the CDL,
  write a new decision record, and redo DRC, LVS and abutment for every cell
  the frame touches.
