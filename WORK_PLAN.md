# Work Plan

Roadmap generated from GitHub label state by the Guide triage role. Only the
region between the markers is machine-generated.

<!-- guide:plan-body:start -->
_Generated: 2026-12-29T23:57:49Z (snapshot; compare against live labels)_
## Very Important

`loom:very-important` (one counts per workspace); every stage takes these first.

_None._

## Important

`loom:important`; taken before unlabelled work.

- **#425**: Add failing test layouts for the well rules and the V4 to V6 and M5 to M7 rules

## Ready

Human-approved issues (`loom:issue`) ready for implementation — excluding held (`loom:blocked`/`loom:operator`/`loom:frozen`), `loom:building`, and issues with an open linked PR (native admission `OPEN_PR`; listed under Issues with Open PRs).

_None._

## Issues with Open PRs (Not Dispatchable)

`loom:issue` issues an open linked PR already holds — native admission would refuse them (`OPEN_PR`); listed with the PR and its stage, not counted above.

_None._

## In Progress

Issues currently being built (`loom:building`).

- **#425**: Add failing test layouts for the well rules and the V4 to V6 and M5 to M7 rules
- **#426**: Characterize the other combinational cells at the typical corner
- **#428**: verification self-tests fail when TMPDIR is a symlink (10 VerifyTest failures off-CI)

## PRs Awaiting Review

PRs waiting on Judge (`loom:review-requested`).

- **#431**: WELL and upper metal/via controls (#425)
- **#433**: Resolve checkout root in regression tests (#428)
- **#434**: Typical-corner characterization (#426)

## Approved (Awaiting Merge)

PRs that passed review (`loom:pr`); unmarked PRs are queued for Champion auto-merge, PRs marked `*(held …)*` are not (the hold decides), and PRs marked `*(draft: not queued)*` are drafts the Champion queue skips.

_None._

## Proposed

Issues carrying `loom:curated`.

- **#425**: Add failing test layouts for the well rules and the V4 to V6 and M5 to M7 rules
- **#426**: Characterize the other combinational cells at the typical corner
- **#428**: verification self-tests fail when TMPDIR is a symlink (10 VerifyTest failures off-CI)

## Proposed (Architect / Hermit)

- **#417**: Retire integration/flowctl_par.sh and stop the README re-run block overwriting its archived record *(hermit)* *(held)*
- **#430**: Share sequential sweep measurement code between the scan and ordinary generators
- **#432**: Share setup and hold maxima extraction across the two Liberty budget scripts

## Epics

_None._

## Backlog Balance

| Bucket | Count |
|------|-------|
| Operator merge-risk holds | 0 |
| Very important | 0 |
| Important | 1 |
| Ready (`loom:issue`, net of holds/building/open-linked-PRs) | 0 |
| In Progress (`loom:building`) | 3 |
| Held, no other bucket | 1 |
| PRs awaiting review | 3 |
| Approved PRs awaiting merge | 0 |
| Curated | 3 |
| Architect / Hermit proposals | 3 |
| Active epics | 0 |
<!-- guide:plan-body:end -->
