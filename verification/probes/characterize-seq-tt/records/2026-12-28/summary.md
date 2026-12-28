# characterize-seq-tt record, 2026-12-28: can the pinned klt characterize the flip-flop and the latch?

Issue #412. A probe, not a characterization of record; a tool result against
a predictive model, nothing measured. Prose and comparisons:
[`../../README.md`](../../README.md).

Tool versions ([`versions.txt`](versions.txt)): klt 0.10.0 (git
`9152898a2cde84ba0ec2d95b1053ba3274053108`, klayout 0.30.13, the pin in
`verification/requirements-klt.txt`), ngspice-47, lambdapdk 0.2.17, BSIM-CMG
OSDI sha256 `5d7425d5…` (built from the pinned source). Corner TT, 0.70 V,
25 C, local backend. Grid: slews 0.006/0.01/0.02/0.04 ns at 20/80 (0.006 ns
is a 10 ps 0-to-100 % ramp, decision 0012's edge), loads 1.44/2.88/5.76/11.52
fF (the smallest is 0012's load and the constraint probes' load).

## The answer

| cell | arc | answer | the report that shows it |
|---|---|---|---|
| `DFFHQNx1` | clock-to-QN, CLK rising (`rising_edge`) | **yes**: `cell_rise`, `cell_fall`, both transitions, power, 4x4 | [`DFFHQNx1-clock.report.json`](DFFHQNx1-clock.report.json), [`DFFHQNx1-clock.lib`](DFFHQNx1-clock.lib) |
| `DFFHQNx1` | setup (D, `setup_rising`) | **no** | [`DFFHQNx1.report.json`](DFFHQNx1.report.json), [`DFFHQNx1-2slew.report.json`](DFFHQNx1-2slew.report.json) |
| `DFFHQNx1` | hold (D, `hold_rising`) | **no** | same |
| `DHLx1` | enable-to-Q, CLK rising (`rising_edge`) | **yes**, 4x4 | [`DHLx1-clock.report.json`](DHLx1-clock.report.json), [`DHLx1-clock.lib`](DHLx1-clock.lib) |
| `DHLx1` | transparent D-to-Q (`combinational`) | **yes**, 4x4 | same |
| `DHLx1` | setup (D, `setup_falling`) | **no** | [`DHLx1.report.json`](DHLx1.report.json), [`DHLx1-2slew.report.json`](DHLx1-2slew.report.json) |
| `DHLx1` | hold (D, `hold_falling`) | **no** | same |

A "yes" is a `.lib` emitted by the request that asked for the arc, with
numeric values. A "no" is a request that asked for the arc, failed, and wrote
no `.lib` (exit 1, [`*.rc`](DFFHQNx1.rc)).

## Why setup and hold are "no"

Both cells' decks need a DC homotopy at t=0; `klt sim` notes the recovery as
an `info` `dc_homotopy_recovery` diagnostic, and `klt characterize` accepts
the constraint bracket deck's expected `measurement` errors only when every
diagnostic is a `measurement`. The run therefore stops at the bracket deck,
before any bisection. Evidence per request: the bracket deck's sim report
(`*.bracket.sim-report.json`, diagnostics `measurement` +
`dc_homotopy_recovery`, plus `singular_matrix` and, for the flop,
`nonconvergence` on the four-slew decks), its ngspice stepping narration
(`*.bracket.stepping.txt`, the homotopy completes; nothing aborted), and the
deck itself (`*.bracket.testbench.spice`). The clock-to-output deck of the
same cells passes with the same note (`*-clock.grid.sim-report.json`).
Upstream: [klayout-tools#11627](https://github.com/2AMLogic/klayout-tools/issues/11627).

## The comparisons (tolerances stated in `../../README.md`)

- Clock-to-output, `klt characterize` against the decision-0012 `klt sim`
  sweep at 10 ps ramp / 1.44 fF, tolerance 0.5 ps: all six arcs within
  0.01 ps ([`compare-DFFHQNx1.md`](compare-DFFHQNx1.md),
  [`compare-DHLx1.md`](compare-DHLx1.md), last table of each).
- Setup and hold, the pinned package's own bisection driven by hand
  (`*-2slew.bisect.json`, not the tool's verdict) against the same sweep,
  tolerance 2.5 ps (one sweep step): every value within 1.52 ps
  (`compare-*.md`, third table).
- Shipped asap7sc7p5t RVT TT Liberty, same index values, comparison only:
  probe/shipped 0.31 to 0.86 over all delay and transition tables
  (`compare-*.md`, first tables).

## What was done to the files

JSON: `verification/normalize_paths.py` (scratch prefix to `scratch`, ngspice
path to `ngspice`); a failed request's `*.report.json` is klt's stderr error
document re-indented. `*.testbench.spice`: the same prefix substitution as
text. `.lib`, `.osdi.spice`, `.extract.spice`, `.md`, `.txt`: unmodified.
Two cold starts gave byte-identical `.lib` files and bisection values.
