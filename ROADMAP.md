# Roadmap

A FinFET standard-cell library on the predictive ASAP7 PDK, drawn by script and
checked with klayout-tools (`klt`), kept as an independent DRC/LVS regression
for the ASAP7 decks. The deliverable is the 22-cell 7.5-track set of
[`spec/stdcells.md`](spec/stdcells.md), clean per cell and per abutment case
with a negative control behind every claim, plus an integration design routed
through Yosys and OpenROAD and clean under `klt drc` and `klt lvs`. Nothing here
is fabricated or measured; every result is a tool result against a predictive
model.

Status as of 2026-12-21, `main` @ `ff5d3de7`. This file orders the work.
`WORK_PLAN.md` (generated from labels) and `WORK_LOG.md` (merge history) are
not repeated here; [`manifests/asap7-stdcells.signoff.json`](manifests/asap7-stdcells.signoff.json)
stays the authority on evidence items, and the records under
`verification/records/` and `integration/records/` are the evidence.

## Where it stands

**T1 checklist: 10 of 11 items met, 1 not applicable** (signoff record, graded
by `klt signoff` 0.10.0, the pin in
[`verification/requirements-klt.txt`](verification/requirements-klt.txt)). The
same record grades T2 "signoff-validated" unmet; T3 and T4 are silicon tiers.

| Item | Status | Evidence |
|---|---|---|
| 1 Design sources | met | 18 CDL netlists in `design/`, `manifests/t1-item1.envelope.json` |
| 2 Layout | met | 22 scripted GDS in `layout/`, `manifests/t1-item2.envelope.json` |
| 3 DRC clean | met | [Merged DRC record](verification/records/20261207T125736Z-klt0.10.0/merged/drc.json) reports zero violations under deck `82a03bff…dd9f`, with 272 rule categories expected and observed (#110). |
| 4 LVS clean | met | [Library LVS record](verification/records/20261207T125736Z-klt0.10.0/library/lvs.json) matches all 120 devices, 98 nets and 2 pins. |
| 5 Corner verification, 8 Report | met | `manifests/t1-item5.envelope.json`, `manifests/t1-item8.envelope.json` (decisions 0011, 0012) |
| 7 Post-layout | met | `verification/pex/records/2026-12-25/` (`klt pex` testbench mode) |
| 9 Testbenches, 10 Hygiene | met | attestation envelopes in `manifests/` |
| 11 Power delivery | met | `verification/erc/erc.json` |
| 6 Statistical claims | not applicable | `manifests/item6-na-statement.json` |

The [regression manifest](verification/records/20261207T125736Z-klt0.10.0/manifest.json)
records 924 merged DRC cases and all 98 negative controls caught across
LVS (56), DRC (41) and grid (1).

The [per-cell LVS record](verification/records/20261221T193506Z-klt0.10.0/summary.md)
adds pin-name checks under decision 0017. All 18 drawn CDLs match with
top-level pin anchoring enabled, and all 18 pin-swap controls are caught.
These include gate/drain swaps on the one-device tie-high and tie-low cells
(klayout-tools#4513).

**Maturity ladder (README): every rung is done.** The last one, integration
design routed, closed on 2026-12-20. All five "clean" conditions of the spec's
"Integration design" hold for the 8-bit counter: mapped onto this library only
and simulated against its RTL (`sim/`), placed and routed by OpenROAD with zero
unrouted nets and zero routing-DRC violations (#109, #122, decision 0016), and
the routed block streamed to GDS, `klt drc` clean and `klt lvs` matching 302
devices, 140 nets and 12 pins with nothing waived (#367, #368;
[`integration/README.md`](integration/README.md), record
`integration/records/20261220T035722Z-klt0.10.0/`).

Since the 2026-11-13 edition of this file its four "Now" items all closed:
the routed counter (#109), the regression record re-taken under the released,
CI-pinned `klt` (#110), controls for eleven front-end rule ids (#111) and the
prose corrections (#112). The spec gives 263 rule categories for deck
`08dba3ee…aa6a` and requires a fresh count when the hash changes.
[`spec/bringup.md`](spec/bringup.md) records the operator rulings for #110 and
the count for the 0.10.0 deck used in item 3. Decisions 0013 to 0016 were added.

**Known limits of the evidence, stated in the records themselves:**

- 73 of the deck's 272 rule ids are fired by a control on a drawn cell, 33 of
  those only incidentally; **199 are unexercised** (the 2026-12-07 record's
  `summary.md`). A clean result says nothing about them.
- The deck reports 62 rule ids unmodeled, 31 of them on layers this block
  draws, among them every `V0` to `V3` spacing rule; 5 FEOL rules run in
  isolation only (`integration/README.md`, "What the pinned deck does not
  check").
- Timing, leakage and dynamic energy carry the model-adaptation caveat of
  decision 0002. The [characterization report](verification/characterization/REPORT.md)
  covers the 25 drawn RVT device cells at TT, FF and SS. No timing Liberty exists.
- Harness workarounds for tool gaps remain in the tree (see Next).
- `README.md` links the tiers checklist at klayout-tools `v0.9.0` while the pin
  is `0.10.0`.

## Now

Nothing is filed. The tracker holds no open work item: the only open issues are
#138 and #107, both under "Blocked and waiting". What comes first from the
sections below is the first of the open direction questions.

## Next

None of these has a local issue yet. Before retiring a harness workaround,
check that the pinned `klt` includes the corresponding upstream fix.

- **Tool-side grid-origin check** beside the scripted one (klayout-tools#4082).
  Done when both agree on every drawn cell and on the `grid_offset` controls.
- **Drop the per-cell copy step** (klayout-tools#3788) and the probe's own unit
  conversion (klayout-tools#5063). Done when a regression record and a probe
  record exist without either workaround.
- **More of the 199 unexercised rule ids.** Start by running a new control
  against the current pin. Done per rule when a `cells.json`
  control is CAUGHT in a new record, or a written finding (decision 0004
  procedure) says why a drawn violation does not fire it. #111 is the pattern.

## Later

All but the last are spec stretch, whose precondition, cells 1 to 22
DRC/LVS-clean, is met.

- **Timing Liberty** (decision 0002). The TT probe covers all 14 drawn RVT x1
  combinational cells. The [12-cell extension](verification/probes/characterize-tt/records/2026-12-29/coverage.md)
  adds 31 pin pairs with one sensitizing vector per pair, leaving the opposite
  XOR/XNOR polarities unmeasured. Decision 0015 keeps the drawn NAND2x1 at
  three fins and records the divergence from the shipped cell (#232, #234).
  Still open: the light-load residual, the transition tables that reconcile
  under no single slew convention. For decision 0002 point 4, the TT probe
  (`verification/probes/characterize-seq-tt/`) found the pinned klt 0.10.0
  emits the sequential cells' clock-to-output arcs but no setup or hold
  (klayout-tools#11627). Rerun on klt 0.10.15, scoped to that probe, it emits
  setup and hold for `DFFHQNx1` and `DHLx1` on both grid sizes; at the
  decision-0012 point all agree with that sweep within 2.5 ps except the
  flop's D-fall hold on the four-slew grid (+2.99 ps). The probe's setup/hold
  now come from `klt characterize` 0.10.15; the decision-0012 evidence still
  comes from its `klt sim` sweep.
- **Stretch cells** (`x2`/`x4` drives, LVT and SLVT variants, scan flip-flop).
  First answer: which set exercises the most currently unexercised rules? The
  LVT and SLVT variants are drawn (#410: `INVx1`, `NAND2x1`, `NOR2x1`,
  `DFFHQNx1` and `TAP` as `_A7S_75t_LVT`/`_A7S_75t_SLVT`, the RVT cell under
  the PDK's threshold marker): they exercise the deck's ten `LVT.*`, `SLVT.*`
  and `VT.AUX.2` rules, each with a control, and extract under their marker's
  device classes. The scan flip-flop is drawn (#411: `SDFHQNx1_A7S_75t_R`, 41
  sites, DRC/LVS clean with its controls, decision-0018 corner record, and a
  routed scan counter clean under `klt drc` / `klt lvs`;
  `integration/README.md`). Six RVT drive cells are drawn (#409, decision 0019).
  Their multifinger geometry fired no additional rule in the drive regression.
  With the x1 inverter and buffer withheld, synthesis selected INVx2.
  Drives of other functions and a second height remain open.
- **A second track height.** First answer: which rules does a cell at another
  height reach that the 7.5-track set does not, weighed against the spec's
  reason for one height (sharing the `asap7sc7p5t` grid).
- **Move drawing to a `klt` ASAP7 generator** (klayout-tools#2762). First
  answer: do the upstream helpers reproduce the conventions of decisions 0006,
  0008, 0009 and 0014, and does the library stay an independent drawing if it
  shares code with the deck's gate?
- **A larger integration design** (the stretch of the spec's "Integration
  design" row).
- **Leakage and dynamic energy.** The [local ngspice sweep](verification/characterization/README.md)
  (#447) records settled state leakage and signed supply energy per
  output-changing transition, with a shunt control at every corner.

## Blocked and waiting

- **#138** is held for the operator: confirm a worker host's interpreter and
  re-dispatch a sweep. Nothing in this repository depends on it.
- **#107** is a Champion merge-hold digest with no work in it.
- **Unmodeled BEOL via rules.** klayout-tools#3147 is closed upstream, and at
  this pin the deck still does not model the `V0` to `V3` spacing rules
  (`integration/README.md`). A later `klt` pin is the only route.

## Not planned

Fabrication or any measured result, so no T3 or T4 evidence; SRAM macros, I/O
or pad cells (out of scope in the spec); replacing the shipped `asap7sc7p5t`
library; a timing-closure claim while no timing Liberty exists.

## Open direction questions

1. The maturity ladder's last rung is reached and nothing is filed. Which comes
   first: retiring the harness workarounds under "Next", controls for more of
   the 199 unexercised rule ids, or one of the stretch items under "Later"?
2. Is the block now in maintenance, re-taking the regression and routed records
   at each `klt` pin bump and nothing else, or does the README's ladder get a
   rung after "integration design routed"? If a rung, what is it?
3. The signoff record grades T2 "signoff-validated" unmet. Is T2 a goal for
   this block, given that it is layout, DRC and LVS against a predictive model?
4. After the six RVT drive cells (#409), the LVT/SLVT variants (#410) and the
   scan flip-flop (#411), which comes first: drives of other functions, a
   second track height, or timing Liberty?
