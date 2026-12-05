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
using BSIM-CMG OSDI (issue #232). Each ratio in the table divides the probe
`cell_fall` by the published **NAND2x1** RVT TT Liberty delay at the same
input pin, slew in ps and load in fF.

| NAND2x1 probe | A→Y falling-delay ratio | B→Y falling-delay ratio |
|---|---:|---:|
| [Drawn, three fins per device, default 20/80 slew thresholds](../../verification/probes/characterize-tt/records/2026-11-21/compare-NAND2x1-drawn.md) | 1.11–1.76 | 1.20–1.82 |
| [Same drawn netlist, the shipped library's 10/90 slew thresholds](../../verification/probes/characterize-tt/records/2026-11-21/compare-NAND2x1-slew1090.md) | 1.02–1.74 | 1.09–1.80 |
| [Same netlist, only the two series nMOS widened to six fins, 20/80](../../verification/probes/characterize-tt/records/2026-11-21/compare-NAND2x1-nfin6.md) | 0.76–1.03 | 0.81–1.05 |

Two effects influence the comparison with the published Liberty.

- **Slew-threshold mismatch.** The published Liberty uses 10/90 input-slew
  thresholds and the probe defaults to 20/80, so at a given slew index the two
  mean different input ramps. The 10/90 row runs the identical netlist under
  the Liberty's thresholds. Point by point, its falling delay is 0.88–0.99×
  the default 20/80 result on the same drawn netlist.
- **Flow offset.** The probe netlists are device-only `klt extract` output with
  no extracted interconnect R or C. The shipped six-fin cell in the 20/80
  probe gives 0.76–1.05× its published 10/90 Liberty falling delay. This
  comparison includes both the slew convention and the probe flow. Using
  20/80 for both device-only netlists isolates the sizing change on the
  tested grid. The three-fin variant takes 1.36–1.87× the six-fin delay
  on a fall and 0.87–0.99× on a rise. The smaller nMOS drain capacitance on
  Y favors the three-fin variant on a rise.

The six-fin netlist experiment and the probes of the
[shipped GDS](../../verification/probes/characterize-tt/records/2026-11-21/compare-NAND2x1-shipped-gds.md)
and [shipped CDL](../../verification/probes/characterize-tt/records/2026-11-21/compare-NAND2x1-shipped-cdl.md)
represent the same 6/6/3/3 device-only circuit and agree to within
0.0001 ps across all 128 delay and transition entries. For example, at
5 ps input slew and 0.72 fF load, all three 20/80 probes give 5.66 ps for
A→Y falling delay. The published 10/90 x1 Liberty gives 7.48 ps. Folding
changes the physical diffusion and wiring on Y. The device-only ranges
above exclude that layout-dependent loading.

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
   columns cross that band at x = 81 and 189 nm. In the shipped x1 layout
   four columns cross it at x = 81, 135, 189 and 243 nm, giving each series
   device two parallel three-fin fingers (`nfin=6` in the CDL). Folding
   fits the same row height. [Drawn GDS](../../layout/NAND2x1_A7S_75t_R.gds)
   and [pinned shipped GDS](https://github.com/siliconcompiler/lambdapdk/blob/v0.2.17/lambdapdk/asap7/libs/asap7sc7p5t_rvt/gds/asap7sc7p5t_28_R.gds.gz).

   The drawn cell uses five 54 nm sites (270 nm). The shipped x1 uses six
   (324 nm) and the shipped xp5 uses four (216 nm), all at 270 nm height.
   The drawn cell saves one site against x1 and is 25% wider than xp5.
   Its five-site width follows the two-input layout convention in decision
   0008, with the gate pins at odd sites 1 and 3 on the M1 track grid.
   [Shipped LEF, NAND2x1 and NAND2xp5](https://github.com/siliconcompiler/lambdapdk/blob/v0.2.17/lambdapdk/asap7/libs/asap7sc7p5t_rvt/lef/asap7sc7p5t_28_R.lef#L10560-L10809)
   and [decision 0008](0008-tap-well-geometry-and-logic-cell-conventions.md#decision-conventions-of-the-other-fallback-cells).
2. The three-fin rule applies to both pull-down and pull-up stacks. The
   [drawn CDLs](../../design/) use three fins per device for `NAND3x1`,
   `NOR2x1`, `NOR3x1`, `AOI21x1`, `AOI22x1`, `OAI21x1`, `OAI22x1`,
   `XOR2x1` and `XNOR2x1`.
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

   Decision 0011 sets the 90 ps budget by doubling the worst shipped
   low-drive analogue (44.14 ps for `NOR3xp33` at SS, 10 ps slew and
   1.44 fF load) and rounding up. Even for that slowest reference, a delay
   of twice the shipped value would pass. Passing this absolute budget
   leaves the relative timing of these nine cells open.

### Nearer shipped bins

The item-5 analogue map (`verification/corners/reference_budget.py`)
pairs `NAND2x1` with `NAND2xp5`, `NAND3x1` with `NAND3xp33` and `NOR3x1` and
`NOR2x1` with `NOR3xp33` and `NOR2xp33`. In the same pinned
`asap7sc7p5t_28_R.cdl` (lambdapdk 0.2.17), the `nfin` counts are:

| Shipped cell | Series stack | Other network | Drawn cell (all devices) |
|---|---|---|---|
| `NAND2xp5` | nMOS 3 | pMOS 2 | `NAND2x1`: 3 |
| `NAND3xp33` | nMOS 3 | pMOS 2 | `NAND3x1`: 3 |
| `NOR3xp33` | pMOS 3 | nMOS 2 | `NOR3x1`: 3 |

The drawn NAND2 matches the xp5 **pull-down sizing**. Each drawn pMOS has
three fins to the xp5's two. Likewise, the drawn NAND3 nMOS stack and NOR3
pMOS stack match the xp33 series devices. [Pinned shipped CDL](https://github.com/siliconcompiler/lambdapdk/blob/v0.2.17/lambdapdk/asap7/libs/asap7sc7p5t_rvt/netlist/asap7sc7p5t_28_R.cdl).

The following ratios divide the drawn TT probe delay by the shipped
`NAND2xp5` unconditional Liberty arc delay. Both shipped bins contain
all 16 probe points per pin at slews of 5, 10, 20 and 40 ps and loads of
0.72, 1.44, 2.88 and 5.76 fF. The first load column is 0.36 fF for xp5
and 0.72 fF for x1. Looking up the physical slew and load gives, for
example, drawn 10/90 A→Y and B→Y falls of 7.92 and 7.50 ps at 5 ps and
0.72 fF, against 9.08 and 8.95 ps for xp5. [Drawn probe tables](../../verification/probes/characterize-tt/records/2026-11-21/)
and [pinned SIMPLE RVT TT Liberty](https://github.com/siliconcompiler/lambdapdk/blob/v0.2.17/lambdapdk/asap7/libs/asap7sc7p5t_rvt/nldm/asap7sc7p5t_SIMPLE_RVT_TT_nldm.lib.gz).

| Drawn probe / published xp5 (10/90 Liberty) | A→Y | B→Y |
|---|---:|---:|
| Falling delay, matched 10/90 | 0.87–1.02 | 0.84–1.01 |
| Falling delay, default 20/80 probe | 0.91–1.07 | 0.89–1.06 |
| Rising delay, matched 10/90 | 0.62–0.73 | 0.60–0.73 |

Each row is a min–max over the 16 probe points of one committed table:
[matched 10/90](../../verification/probes/characterize-tt/records/2026-11-21/compare-NAND2x1-slew1090-vs-NAND2xp5.md)
(rows 1 and 3) and [default 20/80](../../verification/probes/characterize-tt/records/2026-11-21/compare-NAND2x1-drawn-vs-NAND2xp5.md)
(row 2). `compare.py` takes the reference cell as an optional sixth
argument (`NAND2xp5`) and `run.sh` writes both tables, so the ranges are
regenerated by the probe driver rather than derived by hand. The same tables
hold the rise side at default 20/80 (0.67–0.84 A→Y, 0.66–0.84 B→Y).

These ratios describe individual arcs on the TT grid. Whole-cell drive
equivalence to xp5 and the relative delays at SS remain unverified. All of
them, here and in `spec/stdcells.md`, come from device-only `klt extract`
netlists with no interconnect R or C, so they exclude the layout-dependent
loading of either library's cells.

**Path-level parity is out of scope for this record.** The only timing gate
this repository ratifies for the drawn cells is decision 0011's absolute
90 ps per-arc budget. This record names no path-level parity benchmark and
adopts no per-arc ratio limit against the shipped library. A path-level gate
would need its own decision record, and its benchmark would need to be
reproduced by this repo before it could publish a number (decision 0002).

The SG13G2 decision 0003 was **proposed** at `8d3db53`. Its proposed
mismatch limit uses each arc's own nominal delay. Separately, its 10 fF
pilot found a drawn-to-stock `inv_1` delay ratio of 1.22–1.28×. The authors
identified their drawn `inv_2` as a closer sizing match to stock `inv_1`.
Timing for that closer pair was unreported and the path-level parity
benchmark was still unrun. [SG13G2 pilot finding](https://github.com/2AMLogic/sg13g2-stdcells/blob/8d3db538eb89dc2c9dfdd7cb0f173144deabd7e9/spec/0003-cell-delay-mismatch-spread.md#L150-L159).

## Consequences

- No layout, CDL or `design/` change; the existing DRC, LVS and abutment
  records for `NAND2x1_A7S_75t_R` stand untouched.
- At matched 10/90 thresholds, the five-site drawn NAND2 takes
  1.02–1.74× (A→Y) and 1.09–1.80× (B→Y) the six-site x1 Liberty falling
  delay. Against four-site xp5 the respective ranges are 0.87–1.02× and
  0.84–1.01×. This tradeoff is established only at TT, 0.70 V and 25 °C.
- In the common 20/80 device-only probe, the three-fin NAND2 takes
  1.36–1.87× the six-fin delay on a fall and 0.87–0.99× on a rise.
  The six-fin 20/80 probe gives 0.76–1.05× the published 10/90 x1 falling
  delay. A six-fin probe at matched 10/90 thresholds remains unmeasured.
- A future folded NAND2x1 would require a cell redraw, an updated CDL and
  decision record, and fresh DRC, LVS and abutment checks for the affected
  cell. Changing the shared frame in `design/a7s_common.py` would extend
  that verification to every cell using the changed frame.
