# TT timing probes with `klt characterize`

A one-corner probe, not a characterization of record. It asks whether
`klt characterize` can run on this repo's own drawn cells with the open
BSIM-CMG flow (`spec/decisions/0002-characterization-bsimcmg.md`, which records
that this had not been tried). It informs whether timing Liberty is reachable
with the current tool. It makes no claim for T1 items 5 or 8, and nothing here
is a measured result: every number is a tool result against a predictive model.

## 2026-11-06 — Drawn INVx1 and NAND2x1

`klt characterize` ran on both cells at TT, 0.70 V, 25 C (local backend, single
corner, 4x4 grid of slew 5/10/20/40 ps by load 0.72/1.44/2.88/5.76 fF) and
emitted NLDM tables (delay, transition, power, leakage, pin capacitance) for
INVx1 `A->Y` and NAND2x1 `A->Y`, `B->Y`. Both sweeps report status `pass`.
Two cold starts of the two-cell probe produced byte-identical `.lib` files
for both cells. Commit `12884a5` contains the original two-cell probe.

Ratio of probe to shipped asap7sc7p5t RVT TT value at the same grid points
(full tables in `records/2026-11-06/run/compare-*.md`):

| cell | table | probe/shipped range |
|---|---|---|
| INVx1 A->Y | cell_rise / cell_fall | 0.86 to 1.05 / 0.90 to 1.09 |
| INVx1 A->Y | rise_transition / fall_transition | 0.55 to 0.66 / 0.57 to 0.68 |
| NAND2x1 A->Y | cell_rise / cell_fall | 0.65 to 0.97 / 1.11 to 1.76 |
| NAND2x1 B->Y | cell_rise / cell_fall | 0.74 to 1.00 / 1.20 to 1.82 |

The shipped values are the comparison only, never presented as this library's
timing. The comparison uses the shipped unconditioned `combinational` timing
group per related pin.

## 2026-11-21: the cell_fall gap is the drawn n-stack sizing (issue #232)

**Cause, by measurement: the drawn series nMOS devices carry half the shipped
cell's fins, and the drawn falling delay is longer by 1.36–1.87×.**
The drawn netlist has three fins per series nMOS and the six-fin netlist has
six. Dividing their recorded 20/80 `cell_fall` values at each matching pin,
slew and load gives 1.36–1.87× across 32 points (A->Y 1.36–1.86×, B->Y
1.39–1.87×). Neither the fin count nor this propagation-delay ratio is a
measurement of drive current. The pinned CDL and the pinned GDS both give
the shipped `NAND2x1_ASAP7_75t_R` `nfin=6` on each series nMOS device (12 fins of
pull-down) with the pMOS at 3 fins; this repo's drawn cell carries the
unit-drive `NFIN=3` on all four devices (decision 0008). Raising only the two
nMOS fin counts in the drawn adapted netlist to six moves A->Y `cell_fall`
from 1.11 to 1.76 times shipped to **0.76 to 1.03** (B->Y: 1.20 to 1.82 ->
0.81 to 1.05) across the same 16 grid points. The discriminating control:
the shipped GDS through this flow (clip, extract, adapt, well tie) and the
shipped CDL subcircuit both characterise to the same tables as the widened
drawn netlist to within 0.0001 ps across 128 delay and transition entries.
All three are device-only probes at 20/80. Their falling delays span
0.76–1.05× the published 10/90 x1 Liberty across both inputs.

Candidates from the issue, ruled out by what:

- **Bulk bias of the n-stack** — ruled out. Every cell instance in every
  generated testbench ties the extracted nMOS bulk terminal `vsubs` to
  ngspice node `0` (0 V); deck lines quoted in
  `records/2026-11-21/vsubs-bias.md`. The earlier floating-well failure was
  the pMOS well, not this.
- **Extracted devices versus the references** — ruled out for the gap. The
  drawn extract, the drawn CDL and the shipped CDL agree on topology and
  order (A device at VSS, B device at Y, one shared internal node); only the
  nMOS fin count differs, and the shipped GDS through the same flow reproduces
  the shipped CDL's tables.
- **Slew convention.** Both runs measure delay at the 50% input and output
  crossings. Across both inputs on the 4×4 TT grid, the drawn cell's falling
  delay at 10/90 slew thresholds is 0.88–0.99× its delay at 20/80 for the
  same slew index and load. For example, at 5 ps and 0.72 fF, the A->Y
  falling delay drops from 8.29362 ps at 20/80 to 7.91612 ps at 10/90.
  Relative to the published x1 Liberty, the A->Y `cell_fall` range shifts
  from 1.11–1.76× at 20/80 to 1.02–1.74× at 10/90. Drawn
  `rise_transition` ratio to the published x1 moves from 0.43-0.62 to
  0.63-0.92 under 10/90 on A->Y (B->Y: 0.49-0.65 to 0.72-0.96). This
  conclusion is limited to NAND2x1: the committed 2026-11-06 INVx1 report
  uses 20/80 thresholds, and no 10/90 INVx1 run exists, so the INVx1
  0.55-0.68 transition ratio of 2026-11-06 stays unexplained.

What remains unexplained (recorded, not chased further here):

- With sizing matched, this flow still reads the cell faster than the shipped
  Liberty at light load (A->Y `cell_fall` 0.76 at 5 ps / 0.72 fF, rising to
  0.95-1.03 at 5.76 fF; `cell_rise` 0.75-0.99). The linear-ramp stimulus
  against the publisher's (unknown) driving-cell edges, plus decision 0002's
  model-adaptation uncertainty, are the candidates this probe cannot
  separate.
- The transition tables reconcile under no single convention. At 10/90,
  `fall_transition` overshoots (A->Y 1.25-1.91, B->Y 1.13-1.91) while
  `rise_transition` lands at A->Y 0.63-0.92 and B->Y 0.72-0.96. At the
  default 20/80, `fall_transition` is A->Y 0.89-1.28 and B->Y 0.81-1.28,
  against `rise_transition` A->Y 0.43-0.62 and B->Y 0.49-0.65.
  Asymmetric edge shaping by the publisher's driver is plausible; unmeasured.

Disposition: the drawn sizing is a deliberate spec choice, so the layout
change (or the recorded decision to keep it) is filed as its own issue,
#234. The shipped GDS and CDL through this flow reproduce each other. These
five runs exposed no new klayout-tools gap.

Reproducibility: `run.sh` from a cold start twice produced byte-identical
`.lib` files for all five variants, and the drawn variant reproduces the
2026-11-06 tables exactly (all 64 delay points) on klt
0.9.3.dev2575+g6bd18bbc8637 / ngspice-47 with a rebuilt OSDI module (sha256
`5d7425d5...`, different bytes from 2026-11-06's `4e755d14...`, same
behaviour). Tool versions: `records/2026-11-21/versions.txt`.

## 2026-12-29 — Drawn RVT x1 combinational cells

The released klt 0.10.0 probe extends the two-cell November record with twelve
drawn cells at TT, 0.70 V and 25 °C. All 31 input-to-Y pairs have 16 finite
values in each of the four delay and transition tables (1,984 values). Each
pair uses one sensitizing side-input vector. Both inputs of XOR2x1 were
simulated with the other input low, giving positive unate responses. Under the
same vectors both XNOR2x1 responses were negative unate. With the other input high all four responses
have the opposite sense, which this run leaves unmeasured. The emitted
`non_unate` label describes the function across states. The [coverage
table](records/2026-12-29/coverage.md) identifies the simulated state and sense
and the selected shipped timing group for every pair.

The [pointwise comparison](records/2026-12-29/points.csv) pairs the drawn
report tables (ns/pF) with the pinned shipped RVT TT tables (ps/fF) at common
numeric slew and load indices. The CSV gives both times in ps, their signed
difference and the probe/shipped ratio. Both libraries use 50% input and
output delay crossings. The probe uses a linear input ramp with 20/80 input
and output transition thresholds. The shipped Liberty uses 10/90. Both
declare slew derating of 1. Ratios are diagnostic and have no pass threshold.

Nine references have the same drive suffix. The other three use functional
references from a different drive bin. BUFx1 uses shipped BUFx2 (INVBUF),
and AND2x1 and OR2x1 use AND2x2 and OR2x2 (SIMPLE). Their shipped Y
functions agree with the drawn cells for every input vector. All three x2
load grids start at 1.44 fF. Their 0.72 fF probe values are retained with a blank
reference and a reason. Shipped `when` groups are selected against the
reported side-input vector and measured sense. An unconditioned group supplies
the reference when there is no matching conditioned group.

Across the 1,904 common entries, probe/shipped ratios span 0.52–2.52 for
`cell_rise`, 0.49–2.56 for `cell_fall`, 0.34–1.77 for `rise_transition` and
0.34–1.90 for `fall_transition`. For example, at 5 ps and 5.76 fF the
NAND3x1 A→Y falling delay is 54.3893 ps in the probe and 21.2321 ps in the
shipped library. The remaining 80 entries are the five cross-bin pin pairs
at 0.72 fF, across four slews and four tables.

These are device-only simulations against a predictive PDK. The TT cards
declare version 107 and the OSDI module implements BSIM-CMG 111.0.0.
The adaptation ignores `coremod`, `capmod` and `nseg`, leaving absolute
timing uncertainty unquantified. [Decision 0002](../../../spec/decisions/0002-characterization-bsimcmg.md)

## Caveats for the November runs

- **Model adaptation** (decision 0002): the TT card file declares
  `version = 107` while the compiled module is BSIM-CMG 111.0.0, and `coremod`,
  `capmod` and `nseg` are ignored. The absolute figures carry uncertainty this
  repo has not quantified.
- **Well tie**: the drawn cells have no in-cell tap, so `klt extract` leaves the
  n-well as an unnamed net. `make_requests.py` ties each such pmos body to VDD
  (standing in for the separate TAP cell). With the well floating, INVx1 simulates but
  the NAND2x1 transient is singular and `klt characterize` fails; that first
  attempt is kept in `records/2026-11-06/attempt1-floating-well/` (request,
  netlist, error report). This is a netlist edit made by the probe, not by klt.
- **Units** — On 2026-11-06, `klt characterize --compare-to` in klt
  0.9.2.dev103 compared ns/pF values against the shipped ps/fF library
  without conversion. Use the unit-normalised `compare.py` tables for those
  runs. The 2026-11-21 probe omits `--compare-to` and uses the same unit
  conversion in `compare.py`. [Upstream issue #5063](https://github.com/2AMLogic/klayout-tools/issues/5063)
- Combinational arcs only; the Liberty round-trip check was `skipped` by klt
  (native reader not installed), so the emitted files were not parse-checked.
- **Path normalisation**: the committed request, report and sim-report JSON
  are klt's output with one change, made by `verification/normalize_paths.py`
  during evidence collection: the scratch-dir prefix is replaced by
  `scratch` and the absolute `ngspice` binary path by `ngspice`, as plain
  text substitution, so
  the records carry no host paths (the evidence lint rejects them). No key or
  value is otherwise altered. The records under
  `records/2026-11-06/attempt1-floating-well/` got the same substitution. The
  `.lib`, `.spice` and `.md` files are unmodified.

## Reproduce

Run the commands from the repository root. For the November runs, put the recorded
versions of `klt` and `ngspice` on `PATH` and export `KLT_SRC` as the absolute
path of the matching klayout-tools checkout. Both scripts fetch the
checksum-pinned lambdapdk 0.2.17 archive and build the OSDI module in scratch.
The current tree's `run.sh` takes the PDK pin and the shared setup steps from
`verification/sim_env.sh`; the checked-out 2026-11-06 copy predates it.

### Re-run the 2026-11-06 two-cell probe

Use klt `0.9.2.dev103+g9f4cec35997a` and ngspice-46. Check out the two-cell
probe in a separate worktree so `run.sh` uses the matching request generator,
comparison script and layouts. [Recorded tool versions](records/2026-11-06/run/versions.txt)

```sh
git worktree add --detach ../asap7-probe-2026-11-06 12884a5
scratch=$(mktemp -d)
../asap7-probe-2026-11-06/verification/probes/characterize-tt/run.sh "$scratch"
```

The script writes the two Liberty files to `$scratch/run/out/` and the
tables behind the published ratios to `$scratch/run/compare-INVx1.md` and
`$scratch/run/compare-NAND2x1.md`.

### Re-run the 2026-11-21 NAND2x1 variants

Use klt `0.9.3.dev2575+g6bd18bbc8637` and ngspice-47. Set `KLT_SRC` to the
matching checkout and leave `OSDI_PREBUILT` unset to build the module from
source. The prebuilt route accepts the November 7 binary (`4e755d14…`).
The November 21 run recorded a source-built binary (`5d7425d5…`).
[Recorded tool versions](records/2026-11-21/versions.txt)

```sh
scratch=$(mktemp -d)
verification/probes/characterize-tt/run.sh "$scratch"
```

Item 9 checks the drawn layout against its [recorded SHA-256](records/2026-11-21/drawn-gds.sha256).
The digest was recovered from the layout in commit `64913395`, which added
the November 21 probe records. Subsequent runs record the digest before
extraction. Item 9's top-level cold start exercises the shipped INVx1 DRC/LVS
regression. Regenerating the full TT probe with released klt 0.9.0 remains
unverified.

The script clips the shipped NAND2x1 from the pinned GDS and characterizes
the drawn GDS, the drawn netlist with six fins on each series nMOS, the
shipped GDS, the shipped CDL and the drawn cell with 10/90 slew thresholds.
It collects each variant's request, netlist, report, simulation report,
`.lib` and comparison table under `$scratch/records/` with host paths stripped.

It also writes two cross-bin tables, `compare-NAND2x1-drawn-vs-NAND2xp5.md`
and `compare-NAND2x1-slew1090-vs-NAND2xp5.md`, which compare the drawn
three-fin NAND2x1 against the shipped NAND2xp5 (the nearer-sized bin;
decision 0015) at the same slew/load points, at 20/80 and 10/90 slew
thresholds. `compare.py` takes the reference cell as an optional sixth
argument (default: the probe's own cell name), so the seven tables are all
regenerated by `run.sh`.

### Re-run the 12-cell RVT x1 sweep (2026-12-29)

Run from the repository root on Linux x86-64 with OSDI-enabled ngspice-47 on
`PATH`. The scratch filesystem needs room for the pinned PDK archive, its ASAP7
slice and the simulator artifacts. These commands use the released klt and its
matching toolchain build script.

```sh
work=$(mktemp -d)
uv venv "$work/venv" --python 3.12
uv pip install --python "$work/venv/bin/python" -r verification/requirements-klt.txt "klayout==0.30.13"
export PATH="$work/venv/bin:$PATH" KLT_PY="$work/venv/bin/python"
git clone --quiet --depth 1 --branch v0.10.0 https://github.com/2AMLogic/klayout-tools.git "$work/klayout-tools"
export KLT_SRC="$work/klayout-tools"
verification/probes/characterize-tt/run_cells.sh "$work/sweep"
```

The driver verifies the lambdapdk archive against `verification/cells.json`,
adapts its TT cards and runs `klt characterize` locally. An existing
`OSDI_PREBUILT` matching the digest in [versions.txt](records/2026-12-29/versions.txt)
can supply the module in place of building it. Each request uses its drawn
subcircuit's extracted terminal order. The adapted device netlist ties the
otherwise floating pMOS wells to VDD (0.70 V), representing the separate TAP.
The deck connects VSS to ground through a zero-volt sense source and ties
the extracted nMOS bulk terminal `vsubs` directly to node 0.

The driver writes the new record to `$work/sweep/records/`. It includes each
raw extract, adapted netlist, request and characterization report, plus each
emitted Liberty file. The JSON evidence uses the repository's scratch-path
normalization. The Liberty files retain the tool's bytes. The full decks,
ngspice logs and simulator reports stay in `$work/sweep/run/<cell>/`.

A second cold run using the checksum-verified prebuilt OSDI produced all
twelve Liberty files and the pointwise comparison byte for byte.
Run `python3 -I verification/test_characterize_cells.py` to check the committed
tables and comparison offline. klt recorded its native Liberty reader as
`skipped`. A separate read with liberty-parser 0.0.29 verified the emitted
table values against the CSV and the selected shipped timing groups.
