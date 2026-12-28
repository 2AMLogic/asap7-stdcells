# 0002 — Characterization: BSIM-CMG runs; Liberty is in scope as stretch

Status: accepted (issue #2). Date: 2026-10-17.

## Context

The open question was whether the ASAP7 BSIM-CMG models can be simulated in the
open flow. If not, no timing number could be produced and the Liberty view
(and the timing items of the T1 checklist, #3 items 5 to 8) would be
unreachable.

## Evidence (run, 2026-10-17; details in `spec/bringup.md`)

- The CMC BSIM-CMG 111.0.0 Verilog-A source built into an OSDI module with
  OpenVAF-Reloaded and loaded in ngspice-46 (`pre_osdi` + `devhelp`).
- A single-corner `klt sim` of an extracted shipped `INVx1` switched rail to
  rail at 0.7 V, 25 C, TT: `tpd_fall` 9.178 ps, status `pass`, run locally.
- Caveats: the cards declare `version = 107` while the module is 111.0.0, and
  `coremod`, `capmod`, `nseg` are ignored. `klt characterize` is documented
  for combinational NLDM arcs at one corner per run; sequential arcs are not in
  its description, and it has not been run on ASAP7 here.

## Decision

1. Simulation of ASAP7 cells **is possible** in the open flow, so #3 items 5
   to 8 are reachable in principle and are not ruled out by this decision.
2. Liberty stays **stretch**, not target. The core set is graded on layout,
   DRC and LVS; Liberty does not gate any core rung.
3. A timing number is published only if it comes from a characterization run
   that this repo can reproduce from a pinned request and the pinned model
   cards, and it is labelled with the model-adaptation caveat above. The
   shipped library's Liberty is cited as the comparison, never presented as
   this library's timing.
4. If a later run shows sequential arcs cannot be characterized with klt, the
   Liberty view is limited to the combinational cells and that limitation is
   recorded here by a new dated section.

## Consequences

- xschem is not required: characterization netlists come from `klt extract`
  of the drawn layout (and the CDL for the schematic reference). Schematic
  netlisting, if ever needed, goes through `klt netlist`.
- Multi-corner grids are `klt sim` requests (TT/FF/SS cards exist), submitted
  through the batch backend, not hand-launched `ngspice` loops.

## Clarification 2026-10-18 (issue #9)

Decision 2 above ("Liberty stays **stretch**, not target") refers to **timing**
Liberty only: the Liberty view that carries NLDM delay and power tables and
therefore depends on the characterization runs this record is about.

**Structural** Liberty (pins, directions, functions and areas; no timing
numbers) is **target**, as `spec/stdcells.md` states in the "Views" row of its scope
table and in its "Views" section, because Yosys needs a library view for the integration
design. Timing Liberty is stretch there too.

This section is a clarification of wording only. It does not relax or tighten
any ratified requirement, and decision 2's text is left as written because
decision records are append-only.

## Sequential arcs: clock-to-output yes, setup and hold no, at the pinned klt (2026-12-28, issue #412)

The answer to point 4 above, from a run of the pinned klt 0.10.0
(`verification/requirements-klt.txt`) on the drawn `DFFHQNx1` and `DHLx1` at
TT, 0.70 V, 25 C (`verification/probes/characterize-seq-tt/`, records of
2026-12-28, tool versions in their `versions.txt`):

- **Yes.** The flop's CLK-rise-to-QN arc (`rising_edge`) and the latch's
  CLK-rise (opening) to-Q arc and transparent D-to-Q arc are each emitted as a
  4x4 NLDM delay and transition table with power, in a `.lib` written by the
  request that asked for them.
- **No.** Setup and hold for either cell. The tool's description quoted in
  the Evidence section above is out of date (it does list the arcs), but its
  constraint bracket deck is graded `error` on the recovered operating-point
  homotopy note these cells' decks carry, and on its larger decks on
  recovered stepping narration, so the run stops before bisecting. The gap is
  [klayout-tools#11627](https://github.com/2AMLogic/klayout-tools/issues/11627).
- At the decision-0012 stimulus point the characterize clock-to-output
  delays agree with the 0012 `klt sim` sweep within 0.01 ps (tolerance stated
  in the record: 0.5 ps). The 0012 sweep stays the figure of record for setup
  and hold; the pinned package's own bisection, driven by hand past the
  grading, lands within 1.52 ps of it (tolerance: one 2.5 ps sweep step).

Consequences for this record:

- Point 4 is answered for this pin: a timing Liberty view from klt 0.10.0
  would carry the combinational arcs and the sequential cells' clock-to-output
  and transparent arcs, and no setup or hold; those would come from the 0012
  sweep until klayout-tools#11627 is fixed and the pin moves. Decision 2 is
  unchanged: timing Liberty stays stretch, and no Liberty is released by this
  section.
- Every figure is a tool result against a predictive model under the caveat
  above, and nothing here is a measured result.
