# Work Plan

Roadmap generated from GitHub label state by the Guide triage role. Only the
region between the markers is machine-generated.

<!-- guide:plan-body:start -->
_Generated: 2026-12-02T21:00:30Z (snapshot; compare against live labels)_
## Operator Attention: Merge-Risk-Hold Pileup

Judge-approved PRs under a hold (`loom:blocked` or `loom:operator`) — a human merge decision, or the prerequisite shown, is missing.

- **#253**: docs: record NAND2x1 three-fin series-stack convention (decision 0014) *(held: champion ratification hold)*
- **#283**: chore(loom): resync installed Loom to v0.20.70 *(held: champion merge-risk hold)*

## Very Important

`loom:very-important` (one counts per workspace); every stage takes these first.

- **#122**: Library: several signal pins have no routable access point, so OpenROAD detailed routing cannot complete (DRT-0073)

## Important

`loom:important`; taken before unlabelled work.

- **#110**: Re-take the full DRC/LVS regression record under the CI-pinned klt 0.9.0 *(held)*

## Ready

Human-approved issues (`loom:issue`) ready for implementation — excluding held (`loom:blocked`/`loom:operator`/`loom:frozen`), `loom:building`, and issues with an open linked PR (native admission `OPEN_PR`; listed under Issues with Open PRs).

_None._

## Issues with Open PRs (Not Dispatchable)

`loom:issue` issues an open linked PR already holds — native admission would refuse them (`OPEN_PR`); listed with the PR and its stage, not counted above.

- **#122**: Library: several signal pins have no routable access point, so OpenROAD detailed routing cannot complete (DRT-0073) — open PR #161 (approved)
- **#234**: Widen the NAND2x1 series nMOS stack to the shipped x1 fall drive, or record the divergence — open PR #253 (held)

## In Progress

Issues currently being built (`loom:building`).

- **#290**: Consolidate duplicated BSIM-CMG netlist/model adaptation and .SUBCKT pin parsing across verification scripts
- **#293**: Consolidate regression test scratch setup and clean up the temporary trees
- **#295**: Reuse the workflow mapping reader so YAML comments cannot hide jobs from the merge-queue self-test
- **#296**: Remove importlib re-loaders and clean up leaked scratch trees in verification/characterization/test_characterization.py

## PRs Awaiting Review

PRs waiting on Judge (`loom:review-requested`).

- **#291**: refactor: share one BSIM-CMG prep module across the SPICE generators
- **#297**: test: reuse mapping_children for jobs in merge-queue self-test
- **#299**: test: clean up regression scratch directories after each test
- **#301**: test: import characterization helpers once and clean up scratch dirs

## Approved (Awaiting Merge)

PRs that passed review (`loom:pr`); unmarked PRs are queued for Champion auto-merge, PRs marked `*(held …)*` are not (the hold decides).

- **#161**: fix(lef): emit a pin's own net M2 as port geometry, not obstruction — closes #122
- **#253**: docs: record NAND2x1 three-fin series-stack convention (decision 0014) — closes #234 *(held: champion ratification hold)*
- **#283**: chore(loom): resync installed Loom to v0.20.70 *(held: champion merge-risk hold)*
- **#300**: chore(loom): resync installed Loom to v0.20.69

## Proposed

Issues carrying `loom:curated`.

- **#122**: Library: several signal pins have no routable access point, so OpenROAD detailed routing cannot complete (DRT-0073) *(curated)*
- **#234**: Widen the NAND2x1 series nMOS stack to the shipped x1 fall drive, or record the divergence *(curated)*

## Proposed (Architect / Hermit)

- **#298**: Remove dead q() and unused re-exports left in run_regression.py by the #285 split *(hermit)*

## Epics

_None._

## Backlog Balance

| Bucket | Count |
|------|-------|
| Operator merge-risk holds | 2 |
| Very important | 1 |
| Important | 1 |
| Ready (`loom:issue`, net of holds/building/open-linked-PRs) | 0 |
| In Progress (`loom:building`) | 4 |
| Held, no other bucket | 8 |
| PRs awaiting review | 4 |
| Approved PRs awaiting merge | 4 |
| Curated | 2 |
| Architect / Hermit proposals | 1 |
| Active epics | 0 |
<!-- guide:plan-body:end -->
