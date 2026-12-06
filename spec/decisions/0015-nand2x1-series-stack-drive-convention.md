# 0015 — NAND2x1 series-stack drive convention: keep three fins

Status: accepted (issue #234). Date: 2026-11-23.

## Context

Decision 0008 records the drawn fallback logic cells with `NFIN=3` per device
(the `INVx1` unit fin count, stacks not widened). The shipped
`NAND2x1_ASAP7_75t_R` in the pinned lambdapdk 0.2.17 `asap7sc7p5t_28_R.cdl`
instead carries `nfin` 6/6/3/3, that is six fins on both series nMOS devices
and three on the two pMOS devices; the pinned CDL and the pinned GDS agree. The
drawn `NAND2x1_A7S_75t_R` carries `NFIN=3` on all four devices.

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
  comparison includes a slew-threshold mismatch. The publisher's parasitic
  assumptions and the cause of the residual difference are unknown. Using
  20/80 for both device-only netlists isolates the sizing change on the
  tested grid. The three-fin variant takes 1.36–1.87× the six-fin delay
  on a fall and 0.87–0.99× on a rise. The smaller nMOS drain capacitance on
  Y favors the three-fin variant on a rise.

- **Fall/rise skew inversion.** Let `R_n` and `R_p` represent the on-resistances
  of a three-fin nMOS and pMOS, respectively. In a simple resistance model,
  the two series nMOS devices give a pull-down resistance of about `2 × R_n`.
  A rise through one conducting pMOS sees about `R_p`. Widening only the nMOS
  devices lowers the stack resistance.

  The TT timing probe gives `cell_fall / cell_rise` of **0.95–1.45** for the
  drawn three-fin cell at matched 10/90 thresholds (0.95–1.44 for A and
  1.13–1.45 for B). Fall is slower at 31 of the 32 pin, slew and load
  combinations. At default 20/80 thresholds the ratio is **0.93–1.44**
  (0.93–1.42 for A and 1.12–1.44 for B). Widening just the two nMOS devices
  to six fins in the same 20/80 probe brings that ratio to **0.61–0.82**.
  Both published bins also have faster falls than rises throughout this grid.
  The x1 Liberty (6/6 nMOS, 3/3 pMOS) gives **0.62–0.80** and the xp5 Liberty
  (3/3 nMOS, 2/2 pMOS) gives **0.73–0.95**.

The six-fin netlist experiment and the probes of the
[shipped GDS](../../verification/probes/characterize-tt/records/2026-11-21/compare-NAND2x1-shipped-gds.md)
and [shipped CDL](../../verification/probes/characterize-tt/records/2026-11-21/compare-NAND2x1-shipped-cdl.md)
represent the same 6/6/3/3 device-only circuit and agree to within
0.0001 ps across all 128 delay and transition entries. For example, at
5 ps input slew and 0.72 fF load, all three 20/80 probes give 5.66 ps for
A→Y falling delay. The published 10/90 x1 Liberty gives 7.48 ps. The three
device-only probes omit the interconnect loading of the physical layouts.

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

1. **Scope: `NAND2x1_A7S_75t_R` only.** `NAND2x1_A7S_75t_R` keeps `NFIN=3` on
   all four devices. Decision 0008's three-fin sizing is confirmed for
   `NAND2x1`, and `spec/stdcells.md`'s Cell-list unit-drive clause is not
   relaxed across the rest of the library; this record amends decision 0008
   only by confirming three fins for `NAND2x1` and documenting its drive and
   skew divergence from the shipped library.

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
   Under decision 0008, live gate columns occupy odd sites on the M1 track
   grid, with dummy gates at the cell edges. The five-site frame has two
   live columns (sites 1 and 3), each crossing at most three nMOS fins.
   Folding both series nMOS devices to six fins requires four live columns
   (sites 1, 3, 5 and 7) and a right-edge dummy gate at site 8, for at least
   nine sites (486 nm). The shipped six-site layout uses consecutive gate
   columns.
   [Shipped LEF, NAND2x1 and NAND2xp5](https://github.com/siliconcompiler/lambdapdk/blob/v0.2.17/lambdapdk/asap7/libs/asap7sc7p5t_rvt/lef/asap7sc7p5t_28_R.lef#L10560-L10809)
   and [decision 0008](0008-tap-well-geometry-and-logic-cell-conventions.md#decision-conventions-of-the-other-fallback-cells).

2. **Other stacked and multi-input cells are out of scope here and remain
   unratified on relative drive.** This decision does **not** ratify the
   three-fin drive convention for `NAND3x1`, `NOR2x1`, `NOR3x1`, `AOI21x1`,
   `AOI22x1`, `OAI21x1`, `OAI22x1`, `XOR2x1` or `XNOR2x1`. Their current
   [drawn CDLs](../../design/) use three fins per device (from decisions 0008
   and 0009, committed before any timing probe), while the pinned shipped CDL
   scales stack width with stack depth: six fins per series pMOS in `NOR2x1`,
   six fins on the output nMOS and pMOS devices in `XOR2x1` and `XNOR2x1`
   (with three-fin internal devices), and nine fins per series nMOS in
   `NAND3x1` and per series pMOS in `NOR3x1`.

   Drawn-to-shipped delay ratios are **unmeasured** for all nine cells. The
   [item-5 corner sweep](../../verification/corners/records/2026-11-07/run/summary.md)
   checks only one absolute point (10 ps slew, 1.44 fF load) against decision
   0011's 90 ps budget — set by doubling the worst shipped low-drive analogue
   (44.14 ps for `NOR3xp33` at SS) and rounding up. At SS in that sweep, the
   drawn `x1` cells already span 13.59 ps (`INVx1`) to 38.82 ps (`NOR3x1`),
   with `NAND3x1` at 27.86 ps (18.33 ps TT, 13.12 ps FF). Passing that
   absolute budget leaves the relative drive of those nine cells open;
   ratifying or changing the drive convention for any of them requires its own
   timing evidence and decision record.

**Tool pin for the TT comparison.** Use klt `0.9.3.dev2575+g6bd18bbc8637`
to regenerate the five probe Liberty files. This is the build that produced
byte-identical Liberty files in the two recorded cold starts. Item 9 pins
that build for the probe and klt 0.9.0 for signoff. The ratios describe the archived TT results.
Adopting a numeric drive limit would require reproducing the characterization
on the toolchain selected for that limit.
[Probe source revision](https://github.com/2AMLogic/klayout-tools/commit/6bd18bbc8637f6d767b3c24e77bd5db7a39e4bbe)
and [reproduction instructions](../../verification/probes/characterize-tt/README.md#re-run-the-2026-11-21-nand2x1-variants).

### Nearer shipped bins

The item-5 analogue map (`verification/corners/reference_budget.py`)
pairs `NAND2x1` with `NAND2xp5` (and pairs `NAND3x1` with `NAND3xp33` and
`NOR3x1` / `NOR2x1` with `NOR3xp33` / `NOR2xp33`). In the same pinned
`asap7sc7p5t_28_R.cdl` (lambdapdk 0.2.17), the `nfin` counts are:

| Shipped cell | Series stack | Other network | Drawn cell (all devices) |
|---|---|---|---|
| `NAND2xp5` | nMOS 3 | pMOS 2 | `NAND2x1`: 3 |
| `NAND3xp33` | nMOS 3 | pMOS 2 | `NAND3x1`: 3 (unmeasured) |
| `NOR3xp33` | pMOS 3 | nMOS 2 | `NOR3x1`: 3 (unmeasured) |

The drawn `NAND2x1` matches the `NAND2xp5` **pull-down sizing** (3 fins per
series nMOS) while keeping three fins per pMOS to `xp5`'s two. On the
matched TT grid the drawn probe rises faster than published `xp5` on both
pins. The drawn fall/rise skew is `0.95–1.45` at 10/90, compared with
`0.73–0.95` for published `xp5`. [Pinned shipped CDL](https://github.com/siliconcompiler/lambdapdk/blob/v0.2.17/lambdapdk/asap7/libs/asap7sc7p5t_rvt/netlist/asap7sc7p5t_28_R.cdl).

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
equivalence to xp5 and the relative delays at SS remain unverified. The
numerator is a device-only probe without interconnect R or C. The
denominator is published Liberty with unknown parasitic assumptions. For
scale, the six-fin x1 probe at 20/80 gives 0.76–1.05× the published 10/90
x1 falling delay. That control includes a threshold mismatch, and the
residual offset is unresolved. A same-flow xp5 control would be needed
to quantify the offset for xp5.

### Sibling precedent and why no relative timing gate is adopted here

Decision 0011 sets the absolute combinational propagation-delay budget at
90 ps per arc. Decision 0012 sets separate sequential setup and hold budgets
of 45 ps and 35 ps, respectively. This record adopts no relative per-arc
or path-level parity limit against the shipped library, reconciled against
two sibling standard-cell canaries:

- **`sg13g2-stdcells` ratified row 12.** Sibling `sg13g2-stdcells` ratifies a
  path-level benchmark gate in
  [`spec/0001-target-specification.md`](https://github.com/2AMLogic/sg13g2-stdcells/blob/3e5e5fc8285a21eabd63803abda61131df1faa85/spec/0001-target-specification.md#L28-L31)
  **row 12** (`Status: RATIFIED` at `3e5e5fc8`): combinational benchmark clock
  period `<= 1.10x` versus `sg13g2_stdcell` (`<= 1.05x` stretch). Its
  [`spec/0003-cell-delay-mismatch-spread.md`](https://github.com/2AMLogic/sg13g2-stdcells/blob/8d3db538eb89dc2c9dfdd7cb0f173144deabd7e9/spec/0003-cell-delay-mismatch-spread.md#L150-L159)
  (`Status: proposed` at `8d3db538` and `3e5e5fc8`) relies on that ratified
  row 12 to bound drawn-vs-stock bin divergence (in its 10 fF pilot, drawn vs
  stock `inv_1` read 1.22–1.28×, with drawn `inv_2` identified as the closer
  sizing match; `inv_2` timing was unreported and the path-level benchmark was
  still unrun).
  **Why `asap7-stdcells` does not adopt an equivalent row here:**
  `sg13g2-stdcells` targets characterized timing Liberty (spec 0001 row 9) and
  multi-drive combinational families (40 target cells) specifically so
  Yosys/ABC can synthesize and time combinational benchmarks against stock
  (spec 0001 rows 10–12). By contrast, `asap7-stdcells` keeps timing Liberty
  as **stretch** (`spec/stdcells.md` "Views", decision 0002) and targets a
  single `x1` drive per function (`spec/stdcells.md` "Drive strengths"),
  synthesizing its 8-bit counter integration design against a structural
  Liberty (`A7S_75t_R_structural.lib`). A synthesis-time path-level
  clock-period ratio against `asap7sc7p5t` is therefore not measurable in this
  block's target flow.
- **`sg13cmos5l-stdcells` decision 0005.** Sibling `sg13cmos5l-stdcells`
  takes the same absolute-bound approach as decision 0011:
  [`spec/decision-records/0005-timing-margin-spec-row.md`](https://github.com/2AMLogic/sg13cmos5l-stdcells/blob/9086ebcb06e82573df1099d201646e761f41b12c/spec/decision-records/0005-timing-margin-spec-row.md)
  ratifies a single absolute per-arc delay limit (`stage_delay <= 2.5074 ns`)
  for T1 item 5 without a relative ratio against a reference library,
  deferring any performance/timing-closure target to a future decision record.
  Its stacked-NAND sizing probe found five baseline arcs above the limit at
  SS. The proposed wider pMOS passed at SS, TT and FF. Here the existing
  NAND2x1 already satisfies decision 0011's 90 ps limit at 10 ps slew and
  1.44 fF load. The worst arc is 12.89 ps at TT, 9.42 ps at FF and 19.10 ps at SS. The TT
  comparison therefore serves only to quantify the sizing tradeoff at that
  corner. Relative drive at FF and SS would need separate comparisons.
  [Sibling sizing probe](https://github.com/2AMLogic/sg13cmos5l-stdcells/blob/9086ebcb06e82573df1099d201646e761f41b12c/sim/characterize/probe_item5_sizing/results.md)
  and [NAND2x1 corner results](../../verification/corners/records/2026-11-07/run/summary.md).
- **Why a per-arc gate is also declined now.** A per-arc ratio is measurable
  for the drawn NAND2x1 probe against published Liberty at TT. Across both
  pins, the matched 10/90 falling-delay ratios span 0.84–1.02× against
  `xp5` and 1.02–1.80× against `x1`. Any
  limit would encode that choice rather than a measured requirement, and a
  ratified gate needs reproducible evidence for every stacked cell, of which
  only `NAND2x1` is characterized. A gate waits for the trigger below.
- **Trigger for a future relative gate.** If timing Liberty is promoted from
  stretch to target, or when any of the nine unmeasured stacked cells is
  characterized for drive equivalence, a separate decision record must
  establish the relative gate (per-arc or path-level benchmark, analogous to
  `sg13g2-stdcells` row 12) and the reproducible characterization evidence
  behind it (decision 0002).

## Consequences

- No layout, CDL or `design/` change; the existing DRC, LVS and abutment
  records for `NAND2x1_A7S_75t_R` stand untouched.
- At matched 10/90 thresholds, the five-site drawn `NAND2x1` takes
  1.02–1.74× (A→Y) and 1.09–1.80× (B→Y) the six-site `x1` Liberty falling
  delay. Against four-site `xp5` the respective ranges are 0.87–1.02× and
  0.84–1.01×. Drawn fall/rise skew is 0.95–1.45 (0.93–1.44 at 20/80),
  inverted relative to both shipped `x1` (0.62–0.80) and `xp5` (0.73–0.95).
  This tradeoff is established only at TT, 0.70 V and 25 °C.
- In the common 20/80 device-only probe, the three-fin `NAND2x1` takes
  1.36–1.87× the six-fin delay on a fall and 0.87–0.99× on a rise.
  The six-fin 20/80 probe gives 0.76–1.05× the published 10/90 `x1` falling
  delay. A six-fin probe at matched 10/90 thresholds remains unmeasured.
- The drive convention for the nine other stacked/multi-input cells
  (`NAND3x1`, `NOR2x1`, `NOR3x1`, `AOI21x1`, `AOI22x1`, `OAI21x1`, `OAI22x1`,
  `XOR2x1`, `XNOR2x1`) is not ratified by this record and remains open pending
  their own timing evidence.
- A future folded `NAND2x1` would require a cell redraw, an updated CDL and
  decision record, and fresh DRC, LVS and abutment checks for the affected
  cell. Changing the shared frame in `design/a7s_common.py` would extend
  that verification to every cell using the changed frame.
