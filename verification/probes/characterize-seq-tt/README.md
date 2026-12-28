# Sequential-cell timing probe with the pinned `klt characterize`

A one-corner probe (issue #412), not a characterization of record. It asks
whether the pinned `klt` (0.10.0, `verification/requirements-klt.txt`) can
characterize the drawn `DFFHQNx1` and `DHLx1`: their clock-to-output arcs and
their setup and hold, at TT, 0.70 V, 25 C, with the open BSIM-CMG flow
(`spec/decisions/0002-characterization-bsimcmg.md`, whose description said
sequential arcs were not in the tool). It makes no claim for T1 items 5 or 8,
and nothing here is a measured result: every number is a tool result against
a predictive model.

## 2026-12-28: the answer

Tool versions in [`records/2026-12-28/versions.txt`](records/2026-12-28/versions.txt):
klt 0.10.0 (git `9152898a2cde`, klayout 0.30.13), ngspice-47, lambdapdk
0.2.17, BSIM-CMG OSDI `5d7425d5…` built from the pinned source.

| cell | arc | pinned klt | where it shows |
|---|---|---|---|
| `DFFHQNx1` | CLK-rise to QN (`rising_edge`, both output edges) | **yes** | `DFFHQNx1-clock.lib`, 4x4 NLDM table |
| `DFFHQNx1` | setup, hold (D against the CLK rising edge) | **no** | `DFFHQNx1.report.json`, `DFFHQNx1-2slew.report.json` |
| `DHLx1` | CLK-rise (opening) to Q (`rising_edge`) | **yes** | `DHLx1-clock.lib` |
| `DHLx1` | transparent D to Q (`combinational`) | **yes** | `DHLx1-clock.lib` |
| `DHLx1` | setup, hold (D against the CLK falling edge) | **no** | `DHLx1.report.json`, `DHLx1-2slew.report.json` |

"Yes" means the request that asked for the arc emitted a `.lib` carrying
it with numeric values (`*-clock.request.json`: `clock_pin` / `enable_pin`
without `constrained_pins`). "No" means the request that asked for it
(`*.request.json`, `*-2slew.request.json`) failed and no `.lib` was written.

### Why setup and hold fail: the constraint bracket deck

`klt characterize` measures setup and hold by bisecting data-vs-clock
separation over probe decks. Its first deck, the bracket, puts every probe at
both ends of the search window, and the window's narrow end is *meant* to
miss: `out of interval` on a probe there is the answer "does not capture",
and `klt characterize` accepts a corner graded `error` for that reason alone
(`characterize._extract_measurements(allow_missing=True)`) only when **every**
diagnostic on the corner is a `measurement` code.

Both drawn cells' decks need a DC homotopy at t=0 (the closed latch or flop
holds floating storage nodes), and `klt sim` appends an `info`
`dc_homotopy_recovery` diagnostic for it. That one info note beside the
expected `measurement` errors fails the all-`measurement` test, and the run
stops before a single bisection step. The error document quotes the first
three `measurement` diagnostics and hides the real blocker; the blocker is
in the bracket deck's own sim report, kept here.

- `*-2slew` (two slews, 32 probes per half-deck): the bracket deck's log is
  only `Note: Starting dynamic gmin stepping` / `Note: Dynamic gmin stepping
  completed`; diagnostics are `measurement` plus that `dc_homotopy_recovery`.
- `*` (four slews, 128 probes per half-deck): the larger deck's operating
  point also trips ngspice's `Warning: singular matrix` narration (the flop's
  also `Dynamic gmin stepping failed`, recovered by source stepping), which
  `klt sim` keeps at `error` beside value-less measurements; so it fails on
  both counts. An operating-point-only check of the latch deck (not kept as
  a record) found the warning depending on the deck's size and composition:
  absent for its first 48 probes and for any single probe, present for 56
  and for a different set of 32.

Every deck of these cells carries the homotopy note, the clock-to-output
deck included (`*-clock.grid.sim-report.json`: `pass`, with the same info
note), so no grid choice avoids the failure. The gap is filed at
klayout-tools as [issue #11627](https://github.com/2AMLogic/klayout-tools/issues/11627).
A host development build (0.10.14.dev1254) failed the same way on the
latch's two-slew request (one run, not a record).

### The comparisons

Full tables in [`records/2026-12-28/compare-DFFHQNx1.md`](records/2026-12-28/compare-DFFHQNx1.md)
and [`compare-DHLx1.md`](records/2026-12-28/compare-DHLx1.md).

**Clock-to-output, two methods, tolerance 0.5 ps (stated in the record;
the bracket-deck numbers of the first attempt were seen before it was
written).** The grid's `0.006 ns` at klt's default 20/80 slew thresholds is a
10 ps 0-to-100 % ramp, decision 0012's edge, and the smallest load, 1.44 fF,
is 0012's load: so the probe's `(0.006 ns, 1.44 fF)` point is the 0012
stimulus, delay 50 % to 50 % in both. The 0012 sweep is
`verification/corners/records/seq-2026-11-08` (TT, ngspice-46, OSDI
`4e755d14…`, on the batch fleet).

| cell | arc | characterize | 0012 `klt sim` | diff |
|---|---|---|---|---|
| `DFFHQNx1` | CLK to QN fall | 15.903 ps | 15.906 ps | -0.004 ps |
| `DFFHQNx1` | CLK to QN rise | 20.283 ps | 20.279 ps | +0.004 ps |
| `DHLx1` | CLK rise to Q rise | 17.299 ps | 17.304 ps | -0.005 ps |
| `DHLx1` | CLK rise to Q fall | 14.362 ps | 14.360 ps | +0.002 ps |
| `DHLx1` | D to Q rise (transparent) | 14.458 ps | 14.466 ps | -0.008 ps |
| `DHLx1` | D to Q fall (transparent) | 13.404 ps | 13.400 ps | +0.004 ps |

All six agree within 0.01 ps, as they should: same extracted netlist, cards,
load and edges, different deck, simulator build and OSDI build.

**Setup and hold.** The pinned tool emits none, so there is no characterize
value to compare. `bisect_by_hand.py` runs the pinned package's own probe
decks and lockstep bisection (`characterize_bisect_deck.build_deck`,
`characterize_bisect.run_bisection`, klt 0.10.0) with one difference: the
deck runner reads each probe's value, or its absence, out of the sim report
whatever diagnostics the corner carries, provided the log shows the analysis
completed. Its result (`*-2slew.bisect.json`) is **not the tool's verdict**;
the decision-0012 sweep stays the figure of record. Tolerance 2.5 ps, one
step of the sweep's offset grid (the bisection's own step is 3 ns / 2^11 =
1.46 ps). The definitions differ: the bisection passes a probe whose
clock-to-output delay is within 10 % of its reference, the sweep reads the
captured level within 0.10/0.90 of VDD. At 10 ps clock and data, 1.44 fF, TT:

| cell | kind | data edge | klt bisection by hand | 0012 sweep | diff |
|---|---|---|---|---|---|
| `DFFHQNx1` | setup | rise / fall | 7.812 / 4.883 ps | 7.5 / 5.0 ps | +0.312 / -0.117 ps |
| `DFFHQNx1` | hold | rise / fall | -3.906 / -0.977 ps | -5.0 / -2.5 ps | +1.094 / +1.523 ps |
| `DHLx1` | setup | rise / fall | 4.883 / 7.812 ps | 5.0 / 7.5 ps | -0.117 / +0.312 ps |
| `DHLx1` | hold | rise / fall | -3.906 / -5.371 ps | -2.5 / -5.0 ps | -1.406 / -0.371 ps |

Every difference is within one sweep step; the hold values differ most
because the degradation criterion accepts a data edge that leaves earlier
than the level criterion does, at both grids' resolution.

**Against the shipped asap7sc7p5t RVT TT Liberty (comparison only, never
presented as this library's timing).** Index values coincide at 10/20/40 ps
and the four loads; the shipped library is at 10/90 thresholds and was driven
by the publisher's own edges, the probe at 20/80 by a linear ramp. Probe over
shipped: `DFFHQNx1` CLK to QN `cell_fall` 0.33 to 0.56, `cell_rise` 0.41 to
0.65, transitions 0.31 to 0.64; `DHLx1` CLK to Q `cell_fall` 0.41 to 0.69,
`cell_rise` 0.46 to 0.73, D to Q `cell_fall` 0.50 to 0.79, `cell_rise` 0.60
to 0.86, transitions 0.47 to 0.68. The drawn cells read two to three times
faster than the shipped ones at the same index. The pinned CDL shows the
shipped cells on the same topology with one-fin internal inverters and a
two-fin clock inverter where the drawn cells carry three fins on every
device (decision 0008), which goes the same way but is not shown to account
for the size of the gap. Recorded, not chased: the same light-load residual
and the transition conventions the 2026-11-21 NAND2x1 probe left open apply.

## Caveats

- **Model adaptation** (decision 0002): the TT card file declares
  `version = 107` against the compiled BSIM-CMG 111.0.0 module, and
  `coremod`, `capmod` and `nseg` are ignored. The absolute figures carry an
  unquantified uncertainty.
- **Well tie**: the drawn cells have no in-cell tap; `make_requests.py` ties
  each floating pmos body to VDD through `verification/bsimcmg_env.py`, as
  every SPICE generator here does.
- **Liberty round trip** `skipped` by klt (native reader not installed): the
  emitted files were not parse-checked by klt. `compare_seq.py` reads them
  with the repo's own Liberty helpers.
- **Path normalisation**: the committed JSON is klt's output with
  `verification/normalize_paths.py`'s substitution (scratch prefix to
  `scratch`, absolute ngspice path to `ngspice`), the testbench copies got
  the same prefix substitution as plain text, and a failed request's report
  is the error document klt wrote to stderr, re-indented. The `.lib`,
  `.osdi.spice`, `.extract.spice` and `.md` files are otherwise unmodified.
- **Not emitted by klt** for these cells, and not asked for: the `ff`/`latch`
  state groups, `min_pulse_width`, time borrowing.

## Files

`make_requests.py` builds the six requests (three per cell, see its
docstring); `run.sh` runs them, the by-hand bisection and the comparison
tables and collects the records; `compare_seq.py` tabulates the emitted arcs
against the shipped Liberty and the 0012 sweep; `bisect_by_hand.py` is the
by-hand bisection. `verification/test_characterize_seq.py` regenerates the
committed requests byte for byte and checks that the record carries the
answer stated above.

## Reproduce

The pinned klt in a throwaway environment, never the host's tool:

```sh
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python "klayout-tools==0.10.0" "klayout==0.30.13"
export PATH="$PWD/.venv/bin:$PATH" KLT_PY="$PWD/.venv/bin/python"
export KLT_SRC=/path/to/klayout-tools   # scripts/fetch-asap7-sim-toolchain.sh
scratch=$(mktemp -d)
verification/probes/characterize-seq-tt/run.sh "$scratch"
```

The script fetches the checksum-pinned lambdapdk 0.2.17 archive, builds the
OSDI module from the pinned source (or takes `OSDI_PREBUILT`, checked
against the 2026-11-07 sha), runs the six `klt characterize` requests on the
local backend (about 7 minutes), the two by-hand bisections (about 5
minutes) and the tables, and writes the evidence to `$scratch/records/`.
Two cold starts on 2026-12-28 produced byte-identical `.lib` files for both
cells and identical bisection values; the report JSON differs only in
`runtime_s` and the artifact digests that include it.
