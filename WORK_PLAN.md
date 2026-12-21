# Work Plan

Roadmap generated from GitHub label state by the Guide triage role. Only the
region between the markers is machine-generated.

<!-- guide:plan-body:start -->
_Generated: 2026-12-21T21:29:49Z (snapshot; compare against live labels)_
## Operator Attention: Merge-Risk-Hold Pileup

Judge-approved PRs under a hold (`loom:blocked` or `loom:operator`) — a human merge decision, or the prerequisite shown, is missing.

_None._

## Very Important

`loom:very-important` (one counts per workspace); every stage takes these first.

_None._

## Important

`loom:important`; taken before unlabelled work.

- **#378**: Negative controls for the 33 unexercised routing-layer rule ids the routed counter draws (M1 to M4, V1 to V3)

## Ready

Human-approved issues (`loom:issue`) ready for implementation — excluding held (`loom:blocked`/`loom:operator`/`loom:frozen`), `loom:building`, and issues with an open linked PR (native admission `OPEN_PR`; listed under Issues with Open PRs).

- **#378**: Negative controls for the 33 unexercised routing-layer rule ids the routed counter draws (M1 to M4, V1 to V3)

## Issues with Open PRs (Not Dispatchable)

`loom:issue` issues an open linked PR already holds — native admission would refuse them (`OPEN_PR`); listed with the PR and its stage, not counted above.

_None._

## In Progress

Issues currently being built (`loom:building`).

- **#376**: LVS: a per-cell match does not check pin names; anchor top-level pins and add a pin-swap control
- **#377**: DRC case 5: run the deck opt-in FIN.GRID.1 and GATE.GRID.1 beside the scripted grid check, and add a fin control

## PRs Awaiting Review

PRs waiting on Judge (`loom:review-requested`).

- **#379**: fix(lvs): anchor per-cell pin names and check pin swaps
- **#380**: feat: cross-check fin and gate origins in DRC case 5

## Approved (Awaiting Merge)

PRs that passed review (`loom:pr`); unmarked PRs are queued for Champion auto-merge, PRs marked `*(held …)*` are not (the hold decides).

_None._

## Proposed

Issues carrying `loom:curated`.

_None._

## Proposed (Architect / Hermit)

- **#381**: Retire shipped per-cell scratch copies using klt 0.10.0 top selection *(hermit)*

## Epics

_None._

## Backlog Balance

| Bucket | Count |
|------|-------|
| Operator merge-risk holds | 0 |
| Very important | 0 |
| Important | 1 |
| Ready (`loom:issue`, net of holds/building/open-linked-PRs) | 1 |
| In Progress (`loom:building`) | 2 |
| Held, no other bucket | 2 |
| PRs awaiting review | 2 |
| Approved PRs awaiting merge | 0 |
| Curated | 0 |
| Architect / Hermit proposals | 1 |
| Active epics | 0 |
<!-- guide:plan-body:end -->
