# pex: `klt pex` per drawn cell at TT, bound to T1 item 7

Cell behaviour re-measured on the parasitic-extracted layout netlist and diffed
against the CDL schematic, one corner (TT, 0.70 V, 25 C, local backend), for the
18 device-bearing core cells in `records/2026-12-25` and six RVT drive cells
in `records/2026-12-28`. The scan flop and LVT/SLVT variants have no PEX record. Everything here is a tool result against the
predictive ASAP7 BSIM-CMG model; nothing is a measured part. TAP and FILLER
cells draw no devices and are not run.

## Result (records/2026-12-25)

Every cell's tied run is `status: pass`; `klt signoff` (klayout-tools 0.10.0, the
CI pin) grades item 7 `met` citing the 18 reports. That grade says only that
`klt pex` produced a schematic-vs-extracted comparison with every row inside the
limits the harness declared. It is not an SDF-annotated gate-level result, and
**it is not a claim that the layout is post-layout verified beyond what the
rows below show.**

| cell | `body_bias` drawn layout | unbiased devices | `body_bias` of the run of record | worst tpd delta | untied run |
|---|---|---|---|---|---|
| INVx1 | unbiased | 1 | tied | 0.344% | pass |
| BUFx1 | unbiased | 2 | tied | 0.757% | error |
| NAND2x1 | unbiased | 2 | tied | 0.491% | pass |
| NOR2x1 | unbiased | 2 | tied | 0.506% | error |
| AND2x1 | unbiased | 3 | tied | 1.082% | error |
| OR2x1 | unbiased | 3 | tied | 1.156% | error |
| XOR2x1 | unbiased | 6 | tied | 1.241% | error |
| XNOR2x1 | unbiased | 6 | tied | 0.747% | error |
| NAND3x1 | unbiased | 3 | tied | 0.770% | error |
| NOR3x1 | unbiased | 3 | tied | 0.750% | error |
| AOI21x1 | unbiased | 3 | tied | 0.909% | error |
| OAI21x1 | unbiased | 3 | tied | 0.773% | error |
| AOI22x1 | unbiased | 4 | tied | 1.191% | pass |
| OAI22x1 | unbiased | 4 | tied | 1.245% | error |
| TIEHIx1 | unbiased | 1 | tied | no arc | fail |
| TIELOx1 | biased | 0 | biased | no arc | pass |
| DHLx1 | unbiased | 5 | tied | 1.707% | error |
| DFFHQNx1 | unbiased | 9 | tied | 1.727% | error |

### What moved since records/2026-11-07

`AOI21x1`, `OAI21x1`, `NOR2x1`, `DHLx1` and `DFFHQNx1` changed on 2026-12-05
(#333, decision 0014: a 2 nm M1 end-cap on 17 stripe ends; no device, via or net
moved) and the 2026-11-07 records describe the earlier bytes. Those records are
kept as they were; the checker reports exactly these five as stale.

| cell | worst tpd delta, 2026-11-07 | 2026-12-25 |
|---|---|---|
| NOR2x1 | 0.502% | 0.506% |
| AOI21x1 | 0.907% | 0.909% |
| OAI21x1 | 0.771% | 0.773% |
| DHLx1 | 1.702% | 1.707% |
| DFFHQNx1 | 1.724% | 1.727% |

In these five the schematic delays are identical and the extracted delays that
changed did so by less than 0.1 fs. The other 13 cells reproduce every
propagation-delay value of 2026-11-07 exactly, although the method (testbench
mode instead of a measure command) and ngspice (46 to 47) both changed. The one
status change: the **untied** run of `AOI21x1` was `pass` and is now `error`.

- **Body bias, stated per cell.** The drawn cells carry no in-cell tap, so
  `klt extract` leaves each pmos body on an anonymous net: `body_bias.status` is
  `unbiased` for 17 cells (verbatim in `<cell>/extract-only.json`). TIELOx1 has no
  pmos and reports `biased` with zero devices. For the run of record the well is
  tied to VDD with `klt pex --tie-net '<net>=VDD'`, which klt reports as
  `body_bias.status: "tied"` with `tied[].source: "declared"`. That is a
  declared tie standing in for the separate TAP cell, **not** a drawn tap, and
  it is a klt option, not an edit to the testbench or the netlist by this repo.
  `klt signoff` surfaces `body_bias` on the citation without grading on it.
- **Untied runs** (`<cell>/untied.json`) are kept because the floating well is
  the case the item asks about. They end in `error` on 13 cells (klt's per-row
  result is in the report);
  INVx1, NAND2x1, AOI22x1 and TIELOx1 return `pass` and TIEHIx1 returns
  `fail`. A `pass` on a floating well is not evidence the numbers are right.
- **Delta.** The extracted leg is `klt extract --parasitics` (lumped RC per net,
  vertical coupling only). Worst per-cell propagation-delay delta is 0.34% to
  1.72%; the delta is small partly because that model is coarse. A small delta
  here says the parasitic model moves little, not that real parasitics would.
- **Coverage.** One sensitised arc per input and direction (the first
  assignment of the other inputs that toggles the output), plus every input
  vector in Gray order as a functional check (`checks_ok`, a logic-level sample
  per vector). DHLx1 and DFFHQNx1 run a clocked sequence; the ties have no arc
  and are checked for the constant level only. Not every arc, no slew or load
  sweep, no other corner.
- **Rows.** `chk_<i>` is a sampled output voltage with a `.meas` limit (high:
  at least 0.7 VDD; low: at most 0.3 VDD); its `delta_pct` compares two settled
  levels (or `null` where the schematic level is exactly 0) and is not a timing
  figure. `tpd_<pin>_<e>_<t>` rows are the delays quoted above.
- **Non-converging cells.** In the runs of record every cell converges and
  passes. The only non-convergence is the untied runs above.

## Negative controls

`records/2026-12-25/negative-controls/`: copies of NAND2x1 with one V0 via
deleted (`run_pex.py` asserts the extracted netlist changes), compared against
the intact CDL. Both must not come back `pass`:

| control | what is broken | tied status | rows |
|---|---|---|---|
| nand2-open-input-A | input A disconnected from both gates | fail | two level checks fail (the output floats near 42 mV); A-arc delays move by thousands of percent |
| nand2-open-output-Y | one pull-up drain split off Y | error | five level checks fail; every delay row errors |

The broken layout may emit its pins in another order (with input A open, `A`
moves to the end), and testbench mode binds by position: keeping the intact
order gives `pin_order_mismatch`, an `error` with nothing simulated. So the DUT
of each run is written in that layout's own extracted order, and
`check_pex_records.py` requires a failed level check on a simulated leg.
`test_pex.py` mutates the records to confirm the checker rejects a set where
this does not hold.

## How it runs

`klt pex` **testbench mode**, which since klayout-tools#5128 adapts the
extracted netlist to BSIM-CMG `N` cards itself (klt 0.10.0 `pex.md`). The
schematic leg is not adapted, so `pex_testbench.py` writes, per cell, into
`records/<date>/<cell>/`:

- `dut.spice`: `design/<cell>.cdl` adapted with `klayout_tools.asap7_bsimcmg`,
  with the `.SUBCKT` pins in the extracted netlist's order, including the
  substrate pin `vsubs` (grounded in the testbench, unused by the devices);
- `tb.spice`: the stimulus, one `.include "dut.spice"` which klt re-points;
- `req.json`: the `klt sim` request (corner, models, `.meas` cards and limits).
  It names the model library and OSDI module by bare file name; `run_pex.py`
  copies them beside it for the run and removes them, so the three committed
  files are byte for byte the ones that ran (`klt signoff` re-hashes them).

All 18 cells, clocked ones included, run this way (`measurement.mode:
"testbench"`); no cell needs a measure command. The 2026-11-07 records used one
(`pex_measure.py`, in git history).

## Reproduce

```
KLT_SRC=<klayout-tools checkout> verification/pex/run.sh <empty-scratch> <records-dir>
python3 -I verification/pex/check_pex_records.py <records-dir>
python3 -I verification/pex/test_pex.py
```

All self-tests at once (no klt or PDK needed for the offline suites):
`python3 verification/run_selftests.py` (`pnpm run check:ci`).

The checker also compares every report's input hash with the current file in
`layout/`, so a layout edit without a re-run fails CI (`test_pex.py`).

`run.sh` calls the `klt` on `PATH` (use the pinned one), fetches the pinned
lambdapdk 0.2.17 (sha256 checked) and builds the OSDI module into the scratch
dir. Tool versions: `records/2026-12-25/versions.txt` (klt 0.10.0, ngspice-47,
bsimcmg.osdi sha256 `4e755d14...`; klayout engine 0.30.13). Path normalisation
as in `verification/probes/characterize-tt`: scratch prefix, repo root,
interpreter and ngspice paths are replaced by text substitution in
`run_pex.py`, nothing else.

Model caveat (decision 0002): the TT cards declare `version = 107` while the
compiled module is BSIM-CMG 111.0.0; absolute figures carry uncertainty this repo
has not quantified.

## Manifest

`manifests/asap7-stdcells.json` item 7 lists the 18 `tied.json` reports, each
pinned by its `provenance.input.content_hash` (the layout stream hash, as klt
requires). The earlier signoff record is superseded by regenerating
`manifests/asap7-stdcells.signoff.json`; items other than 7 are unchanged.

## x2/x4 drive cells (records/2026-12-28, issue #409)

The six drive variants of decision 0019, same method and corner as above, run with
`PEX_CELLS="INVx2 INVx4 BUFx2 BUFx4 NAND2x2 NOR2x2" verification/pex/run.sh <scratch> <records>`
on a loaded host (`PEX_TIMEOUT_S=900`, `PEX_JOBS=6`: the per-corner simulation
timeout raised from 120 s because the first attempt's ngspice runs were killed at
120 s under a host load of about 70; the limits and the comparison are unchanged,
and six cells ran at once). The two `NAND2x1` negative controls ran in the same
sweep and are flagged (`nand2-open-input-A` `fail`, `nand2-open-output-Y`
`error`, both with the extracted netlist changed). `INVx4`, `BUFx2` and `BUFx4`
were re-run after their Y tie moved from M1 bars to an M2 link (the case-5 pin
check needs every labelled pin to be one 18 nm stripe); the re-run's three cells
replace the first attempt's in this record. `check_pex_records.py` passes and the
self-test checks this record beside 2026-12-25.

| cell | `body_bias` drawn layout | unbiased devices | `body_bias` of the run of record | worst tpd delta | untied run |
|---|---|---|---|---|---|
| INVx2 | unbiased | 1 | tied | 0.560% | error |
| INVx4 | unbiased | 1 | tied | 2.455% | pass |
| BUFx2 | unbiased | 1 | tied | 1.071% | error |
| BUFx4 | unbiased | 1 | tied | 1.805% | error |
| NAND2x2 | unbiased | 1 | tied | 1.750% | error |
| NOR2x2 | unbiased | 1 | tied | 1.749% | error |

The multifinger cells carry longer internal nets (the gate links over two or four
fingers, the Y ties), so their extracted-versus-schematic deltas (0.56% to 2.46%)
sit above the 0.34%-1.73% band of the `x1` cells; every tied run is `pass`. The
caveats above (declared tie standing in for `TAP`, coarse lumped RC, predictive
model) apply unchanged.
