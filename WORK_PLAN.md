# Work Plan

Roadmap generated from GitHub label state by the Guide triage role. Only the
region between the markers is machine-generated.

<!-- guide:plan-body:start -->
_Generated: 2026-12-05T10:45:26Z (snapshot; compare against live labels)_
## Operator Attention: Merge-Risk-Hold Pileup

Judge-approved PRs under a hold (`loom:blocked` or `loom:operator`) — a human merge decision, or the prerequisite shown, is missing.

- **#253**: docs: record NAND2x1 three-fin series-stack convention (decision 0014) *(held: champion ratification hold)*
- **#324**: refactor: report negative-control cases through one shared reporter *(held)*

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
- **#323**: Share case reporting across the GDS, CDL and tier-floor negative controls — open PR #324 (held)

## In Progress

Issues currently being built (`loom:building`).

- **#333**: Five drawn cells fail V1.M1.EN.1 under the klt 0.10.0 deck: 17 V1 cuts land flush with the end of an 18 nm M1 stripe

## PRs Awaiting Review

PRs waiting on Judge (`loom:review-requested`).

- **#334**: fix(layout): end-cap the 17 M1 stripe ends that carry a V1 flush (V1.M1.EN.1)

## Approved (Awaiting Merge)

PRs that passed review (`loom:pr`); unmarked PRs are queued for Champion auto-merge, PRs marked `*(held …)*` are not (the hold decides).

- **#161**: fix(lef): emit a pin's own net M2 as port geometry, not obstruction — closes #122
- **#253**: docs: record NAND2x1 three-fin series-stack convention (decision 0014) — closes #234 *(held: champion ratification hold)*
- **#324**: refactor: report negative-control cases through one shared reporter — closes #323 *(held)*

## Proposed

Issues carrying `loom:curated`.

- **#110**: Re-take the full DRC/LVS regression record under the CI-pinned klt 0.9.0 *(curated)* *(held)*
- **#122**: Library: several signal pins have no routable access point, so OpenROAD detailed routing cannot complete (DRT-0073) *(curated)*
- **#234**: Widen the NAND2x1 series nMOS stack to the shipped x1 fall drive, or record the divergence *(curated)*
- **#333**: Five drawn cells fail V1.M1.EN.1 under the klt 0.10.0 deck: 17 V1 cuts land flush with the end of an 18 nm M1 stripe *(curated)*

## Proposed (Architect / Hermit)

_None._

## Epics

_None._

## Backlog Balance

| Bucket | Count |
|------|-------|
| Operator merge-risk holds | 2 |
| Very important | 1 |
| Important | 1 |
| Ready (`loom:issue`, net of holds/building/open-linked-PRs) | 0 |
| In Progress (`loom:building`) | 1 |
| Held, no other bucket | 8 |
| PRs awaiting review | 1 |
| Approved PRs awaiting merge | 3 |
| Curated | 4 |
| Architect / Hermit proposals | 0 |
| Active epics | 0 |
<!-- guide:plan-body:end -->
