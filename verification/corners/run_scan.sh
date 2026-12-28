#!/usr/bin/env bash
# T1 item 5 (scan half, issue #411): TT/FF/SS corner-matrix sim of the drawn
# SDFHQNx1 scan flip-flop, one request per pin (D, SI, SE) and one negative
# control per data input (decision 0018), submitted to the batch fleet.
#
# usage: run_scan.sh <scratch-dir>      (must be new or empty; nothing is written
#                                   outside it)
# Needs what run_seq.sh needs (common.sh, verification/sim_env.sh). The grid is
# NOT run locally: the requests go through
# `klt sim --batch-set --wait-for-capacity 600`; a failed submit is reported,
# never re-run here. `--dry-run` as a second argument stops after validation.
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
corners_init run_scan.sh "${1:-}" "${2:-}"
sim_env_fetch_pdk
sim_env_osdi

# 3. The budgets of decision 0018, re-derived from the shipped SDFHx1 SS Liberty.
python3 -I "$HERE/reference_scan_budget.py" \
  "$PDKROOT/asap7/libs/asap7sc7p5t_rvt/nldm" | tee "$SCRATCH/run/reference_scan_budget.txt"

# 4. Extract the drawn cell and write the three requests and two controls.
"$KLT_PY" -I "$HERE/make_seq_requests.py" "$REPO/layout" \
  "$PDKROOT/asap7/base/spice/hspice" "$OSDI" "$SCRATCH/run" SDFHQNx1

corners_versions_and_dry_run
corners_submit

# 6. Per-request, per-corner records (pass/fail, margin, job ids).
python3 -I "$HERE/summarize_seq.py" "$SCRATCH/run/out" "$SCRATCH/run" "$SCRATCH/run/records" scan

corners_evidence reference_scan_budget.txt "*.trials.json"
