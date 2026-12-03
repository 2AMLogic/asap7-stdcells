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
  characterization. With both netlists probed at 20/80, the three-fin
  `cell_fall` delay is 1.36–1.87 times the six-fin delay. The ratio generally
  rises with load and stays below 2 because the wider stack carries more
  of its own drain and internal-node capacitance.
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
   The drawn and shipped NAND2x1 layouts both have three fin tracks in an
   81 nm nMOS active band (y = 27–108 nm). In the drawn layout two gate
   columns cross that band, one per series device. In the shipped layout
   four columns cross it, giving each series device two parallel three-fin
   fingers (`nfin=6` in the CDL). Folding thus fits the existing row height.
   The shipped cell is 324 nm wide (six sites) and the drawn cell is 270 nm
   wide (five sites). The ruling keeps the verified five-site layout and
   accepts the NAND2x1 delay tradeoff above. [Drawn layout](../../layout/NAND2x1_A7S_75t_R.gds)
   and [shipped GDS and CDL pins](../../verification/cells.json).
2. The three-fin rule applies to both pull-down and pull-up stacks. The
   [drawn CDLs](../../design/) use three fins per device for `NAND3x1`,
   `NOR2x1`, `NOR3x1`, the AOI and OAI cells, `XOR2x1` and `XNOR2x1`.
   In the pinned shipped CDL, each series nMOS in `NAND3x1` has nine fins.
   The shipped NOR cells widen the series **pMOS** on the rising path to six
   fins per device in `NOR2x1` and nine in `NOR3x1`. Each shipped `XOR2x1`
   and `XNOR2x1` uses six-fin nMOS and pMOS devices in its output network
   and three-fin devices internally.

   Drawn-to-shipped delay ratios are **unmeasured** for all these cells.
   The [item-5 corner sweep](../../verification/corners/records/2026-11-07/run/summary.md)
   checks their absolute delays against the budget. For example, the drawn
   `NAND3x1` passes with worst delays of 18.33 ps (TT), 13.12 ps (FF) and
   27.86 ps (SS).

   **What the item-5 budget does and does not bound.** The 90 ps budget is
   twice the worst shipped low-drive analogue (`NOR3xp33`, 44.14 ps;
   decision 0011 item 5). It is an absolute-delay check: it shows a drawn
   cell is not grossly slow, and it cannot bound a drawn-to-shipped drive
   ratio below roughly 2×. The deficit for the six cells above therefore
   stays unmeasured, not bounded.

### Nearer shipped bins

The "published Liberty" ratios above divide by the shipped `NAND2x1`, a
six-fin series-nMOS cell. The drive bin nearest the drawn sizing is lower.
Item-5's analogue map (`verification/corners/reference_budget.py`) already
pairs `NAND2x1` with `NAND2xp5`, `NAND3x1` with `NAND3xp33` and `NOR3x1` and
`NOR2x1` with `NOR3xp33` and `NOR2xp33`. In the same pinned
`asap7sc7p5t_28_R.cdl` (lambdapdk 0.2.17), the `nfin` counts are:

| Shipped cell | Series stack | Other network | Drawn cell (all devices) |
|---|---|---|---|
| `NAND2xp5` | nMOS 3 | pMOS 2 | `NAND2x1`: 3 |
| `NAND3xp33` | nMOS 3 | pMOS 2 | `NAND3x1`: 3 |
| `NOR3xp33` | pMOS 3 | nMOS 2 | `NOR3x1`: 3 |

So the drawn `NAND2x1` series nMOS equals the shipped `NAND2xp5` (three
fins), and the drawn `NAND3x1` nMOS stack and `NOR3x1` pMOS stack equal the
shipped `xp33` series devices. The drawn cells have equal or more fins on every
device than these bins (the non-stack network has three fins against two). The
1.02–1.80 and 1.36–1.87 figures are therefore across drive bins: they compare
a three-fin cell with the shipped `x1` six-fin cell, and the drawn cell sits
at the `xp5` bin. This repo has **not** run a probe against the `xp5` or `xp33`
Liberty values, so no drawn-to-`xp5` delay ratio is claimed.

This follows the pattern of `sg13g2-stdcells` `spec/0003-cell-delay-mismatch-spread.md`
(at `8d3db53`), which ratified its drawn-versus-stock delay gap by first naming
the nearer stock bin. The one difference here is scope: this record names the
nearer bin from the pinned CDL but does not measure against it, so the
ratio to the `xp5` bin stays open rather than ratified.

## Consequences

- No layout, CDL or `design/` change; the existing DRC, LVS and abutment
  records for `NAND2x1_A7S_75t_R` stand untouched.
- Against the published Liberty on the tested TT grid, with matched 10/90
  thresholds, the drawn NAND2x1 falling delay was 1.02 to 1.80 times the
  Liberty value; at the probe's default 20/80 thresholds it was 1.11 to 1.82.
  With both netlists at 20/80, the three-fin delay was 1.36 to 1.87 times
  the six-fin delay on a fall and 0.87 to 0.99 times on a rise. The six-fin
  netlist gave 0.76 to 1.05 times the Liberty falling delay.
- A future folded NAND2x1 would require a cell redraw, an updated CDL and
  decision record, and fresh DRC, LVS and abutment checks for the affected
  cell. Changing the shared frame in `design/a7s_common.py` would extend
  that verification to every cell using the changed frame.
