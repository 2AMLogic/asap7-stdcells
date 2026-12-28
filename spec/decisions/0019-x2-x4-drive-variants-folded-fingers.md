# 0019 — x2 and x4 drive variants of INV, BUF, NAND2 and NOR2: folded fingers on the odd-site grid

Status: accepted (issue #409). Date: 2026-12-28.

## Context

`spec/stdcells.md` lists `x2`/`x4` drives per function as stretch, permitted
once cells 1-22 are DRC/LVS-clean (they are: the 2026-12-25 record). The drawn
library had one drive per function, every device `NFIN=3` on the three fin
tracks of each row (decisions 0008, 0009 and 0015). A taller device is not
available at 7.5 tracks, so a larger drive can only come from parallel
fingers: more gate columns on the same three fins, with shared diffusion.

This record fixes how the six cells `INVx2`, `INVx4`, `BUFx2`, `BUFx4`,
`NAND2x2` and `NOR2x2` (suffix `_A7S_75t_R`) are sized and drawn. Nothing in
the ratified spec is relaxed: the odd-site live-gate rule (0008), the
edge treatment (0006), the three-fin `x1` cells and decision 0015 for
`NAND2x1` all stay as they were.

The uninterrupted regression is recorded in
`verification/records/20261228T031754Z-klt0.10.0/` (klt 0.10.0,
KLayout executable 0.30.12, Python module 0.30.14, 272 rule categories). The TT PEX results are in
`verification/pex/records/2026-12-28/`. Every number is a tool result against
the predictive ASAP7 model; nothing is a measured part.

## Decision

### 1. Sizing: the suffix counts parallel three-fin fingers of the output stage

Each device keeps three fins per finger (the `x1` unit). The `x2`/`x4` suffix
is the number of parallel fingers in the output stage, so the fin count a
pull-up or pull-down path sees is that multiple of its `x1` counterpart.

| Cell | NMOS fins per device | PMOS fins per device | Fingers per device | Output stage vs `x1` |
|---|---|---|---|---|
| `INVx2` | 6 (2 x 3) | 6 (2 x 3) | 2 | pull-down 6 vs 3, pull-up 6 vs 3 (2x) |
| `INVx4` | 12 (4 x 3) | 12 (4 x 3) | 4 | pull-down 12 vs 3, pull-up 12 vs 3 (4x) |
| `BUFx2` | input 3, output 6 | input 3, output 6 | input 1, output 2 | output stage 2x; input stage is the `BUFx1` inverter |
| `BUFx4` | input 6, output 12 | input 6, output 12 | input 2, output 4 | output stage 4x; input stage 2x (a `BUFx1`-sized stage would drive four fingers) |
| `NAND2x2` | 6 (2 x 3) on each series device | 6 (2 x 3) on each parallel device | 2 | pull-down: each series nMOS 6 vs 3, so 2x the `NAND2x1` stack (0015); pull-up 6 vs 3 (2x) |
| `NOR2x2` | 6 (2 x 3) on each parallel device | 6 (2 x 3) on each series device | 2 | pull-down 6 vs 3 (2x); pull-up: each series pMOS 6 vs 3 (2x) |

Both networks retain the drawn `x1` ratio of pull-up to pull-down fins.
The shipped library uses a different stack-sizing convention (0015).
The matched TT comparison below records both output edges for all six cells.

`BUFx2` and `BUFx1` each use one three-fin finger per input device. That
sizing suggests similar input capacitance. Pin capacitance has yet to be
characterized for either drawn buffer. `BUFx4` doubles the input stage
to drive four output fingers. The diffusion breaks and supply ties between
stages are shown below.

### 2. Layout: one-gate diffusion spans, cut dummies at the even sites

Decision 0008 puts live gates on odd sites only (so every gate contact is on
the 36 nm M1 track grid) and needs every live gate to have a gate one pitch
away (`GATE.S.3`). Two gates two sites apart are satisfied by the edge dummies
(the five-site `BUFx1`/`NAND2x1` frame); three or more live gates are not, so
every cell with more than two live gates is built from one-gate diffusion
spans separated by cut dummy gates at the even sites (the `NAND3x1`/`AOI22x1`
pattern). Nets either side of a break are made equal by construction
(`ACTIVE.S.2A`) and tied by M1 bars over the break, by the rail, or by an M2
link. The helpers are `span_contact`, `sd_bar` and `gate_row` in
`design/a7s_common.py`; each cell's draw script states its diffusion
sequence.

| Cell | Sites | Width (nm) | Live gates (sites) | Diffusion, NMOS | Diffusion, PMOS |
|---|---|---|---|---|---|
| `INVx2` | 5 | 270 | A, A (1, 3) | VSS-A-Y-A-VSS | VDD-A-Y-A-VDD |
| `INVx4` | 9 | 486 | A x4 (1, 3, 5, 7) | VSS-A-Y / Y-A-VSS / VSS-A-Y / Y-A-VSS | VDD-A-Y / Y-A-VDD / VDD-A-Y / Y-A-VDD |
| `BUFx2` | 7 | 378 | A, n1, n1 (1, 3, 5) | n1-A-VSS / VSS-n1-Y / Y-n1-VSS | n1-A-VDD / VDD-n1-Y / Y-n1-VDD |
| `BUFx4` | 13 | 702 | A, A, n1 x4 (1, 3, 5, 7, 9, 11) | VSS-A-n1 / n1-A-VSS / VSS-n1-Y / Y-n1-VSS / VSS-n1-Y / Y-n1-VSS | VDD-A-n1 / n1-A-VDD / VDD-n1-Y / Y-n1-VDD / VDD-n1-Y / Y-n1-VDD |
| `NAND2x2` | 9 | 486 | B, A, A, B (1, 3, 5, 7) | Y-B-n1 / n1-A-VSS / VSS-A-n1 / n1-B-Y | Y-B-VDD / VDD-A-Y / Y-A-VDD / VDD-B-Y |
| `NOR2x2` | 9 | 486 | B, A, A, B (1, 3, 5, 7) | Y-B-VSS / VSS-A-Y / Y-A-VSS / VSS-B-Y | Y-B-p1 / p1-A-VDD / VDD-A-p1 / p1-B-Y |

A slash marks a diffusion break under a cut dummy gate. `INVx2` is the
exception: its two gates are the five-site two-gate frame of `BUFx1`, with
Y as the shared middle region.

### 3. Width against the shipped library

The pinned lambdapdk v0.2.17 RVT GDS (download sha256 `75a7f40e...77a6`,
identical to the pin in `verification/cells.json`) measures 270 nm high for
every same-name shipped cell. Widths read from its layer 100/0 boundary:

| Cell base | Drawn width (nm / sites) | Shipped width (nm / sites) | Drawn / shipped |
|---|---|---|---|
| `INVx2` | 270 / 5 | 216 / 4 | 1.25 |
| `INVx4` | 486 / 9 | 324 / 6 | 1.50 |
| `BUFx2` | 378 / 7 | 270 / 5 | 1.40 |
| `BUFx4` | 702 / 13 | 378 / 7 | 1.86 |
| `NAND2x2` | 486 / 9 | 540 / 10 | 0.90 |
| `NOR2x2` | 486 / 9 | 540 / 10 | 0.90 |

At equal row height, allow 25% more placement area for `INVx2`, 50% for
`INVx4`, 40% for `BUFx2` and 86% for `BUFx4` compared with their shipped
namesakes. `BUFx4` needs six extra 54 nm sites. The drawn `NAND2x2` and
`NOR2x2` each save one site (10%). Comparing drive with the shipped cells
would require rise and fall delays under the same input slew and output load.

## Result, as recorded

The [drive-cell record](../../verification/records/20261228T031754Z-klt0.10.0/summary.md) was taken with
`python3 verification/run_regression.py --fetch-pdk` and klt `0.10.0`:
overall PASS over 34 cells (6 shipped, 28 drawn), 24 device-bearing LVS
matches, the merged stream of all 28 x 28 ordered neighbour cases with the
row, flipped-row, end, grid and boundary cases, merged DRC, library LVS and
the LEF view. Each new cell: standalone DRC clean, LVS `match` with all
signal pins anchored, `klt extract` fin counts equal to its CDL, the four
`lvs_each_drawn` controls (`nfin+1`, `nfin-1`, `netswap`, `pinswap`)
CAUGHT, and one geometry-breaking control (`drawn-<cell>-m1-width`,
`M1.W.1`) that fires only on the broken copy.
Compared with the 2026-12-25 manifest, the fired set adds
`FIN.GRID.1` and `GATE.GRID.1` from the grid controls introduced in #377.
The six new width controls add no rule IDs. Their deliberate `M1.W.1`
and incidental `M1.S.4` and `M1.S.5` fires were already covered.
The unexercised set still has 135 IDs.

Generated views: `layout/A7S_75t_R_structural.lib` and `layout/A7S_75t_R.lef`
carry 29 RVT cells including the scan flop; the LEF also carries ten threshold variants; `design/check_liberty.py` and `verification/check_lef.py`
pass with their negative controls, including a via-able access point for
every new signal pin. `integration/pin_access.txt`: 75 signal pins over 25
masters routed clean. `sim/yosys_map_x2x4.txt`: with `INVx1` and `BUFx1`
withheld from abc (`-dont_use`, an explicit structural selection, since the
structural Liberty carries no timing), the counter maps to 9 `INVx2` among
44 instances and simulates equal to the RTL; the ordinary mapping
(`sim/yosys_map_smoke.txt`) is unchanged and picks no `x2`/`x4` cell.

**Drive at matched load.** At TT, 0.70 V, 25 °C, 2.88 fF and a 10 ps input
ramp, every added cell passes its level checks and improves both worst
output-edge delays over its drawn x1 counterpart. For example, the worst arc
of INVx1 is 15.25 ps, INVx2 is 9.36 ps and INVx4 is 6.38 ps. The
[rise and fall results](../../verification/corners/README.md#matched-drive-comparison-at-288-ff)
come from pre-layout ngspice runs under decision 0002's model adaptation.

**Nominal corner coverage.** All six variants pass their level checks and the
90 ps delay budget at TT, FF and SS at 1.44 fF
([record](../../verification/corners/records/drive-2026-12-28/run/summary.md),
klt 0.10.0 on the batch fleet). The item-5 envelope and item-8 report include
these results.

Post-layout (`klt pex`, TT, testbench mode): every new cell's tied run is `pass`
with the controls flagged; `verification/pex/records/2026-12-28/` and
`verification/pex/README.md`.

## Open items, recorded and not waived

- Width. The odd-site inverters and buffers carry the area costs in §3.
  A denser multifinger layout needs contacts off the 36 nm track grid or
  gate straps, both outside decision 0008; not attempted here.
- `V0.LISD.EN.2/.3` (0006, 0008) is still not implemented by the deck; the
  multifinger contacts inherit the same 1-6 nm V0 overhang.
- Timing Liberty stays stretch (0002). Nominal corner coverage awaits a complete batch result.
