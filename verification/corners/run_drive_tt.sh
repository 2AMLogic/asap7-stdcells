#!/usr/bin/env bash
# Matched TT-only comparison of the six drive variants and their x1 counterparts.
# Usage: KLT_SRC=<checkout> run_drive_tt.sh <empty-scratch-dir>
set -euo pipefail
# The testbenches are small; use one OpenMP thread per ngspice process.
export OMP_THREAD_LIMIT="${OMP_THREAD_LIMIT:-1}"
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
corners_init run_drive_tt.sh "${1:-}"
sim_env_fetch_pdk
sim_env_osdi

work="$SCRATCH/run"
record="$work/records"
mkdir -p "$work/sim/osdi" "$record"
cp "$OSDI" "$work/sim/osdi/bsimcmg.osdi"
sim_env_write_versions "$record/versions.txt"
cells=(INVx1 INVx2 INVx4 BUFx1 BUFx2 BUFx4 NAND2x1 NAND2x2 NOR2x1 NOR2x2)
A7S_LOAD_F=2.88e-15 "$KLT_PY" -I "$HERE/make_requests.py" "$REPO/layout" \
    "$PDKROOT/asap7/base/spice/hspice" "$work/sim/osdi/bsimcmg.osdi" "$work" \
    --single-corner tt "${cells[@]}"
cd "$work"
for cell in "${cells[@]}" INVx1_negctl INVx1_slow; do
    rc=0
    klt sim "$cell.request.json" --backend local -o "out/$cell" --format json > /dev/null || rc=$?
    case "$cell:$rc" in
        INVx1_negctl:3|INVx1_slow:3) ;;
        INVx1_negctl:*|INVx1_slow:*) echo "$cell: expected a limit failure, got exit $rc" >&2; exit 1 ;;
        *:0) ;;
        *) exit "$rc" ;;
    esac
done
python3 -I "$HERE/summarize.py" out "$record"
cp ./*.request.json ./*.tb.spice ./*.osdi.spice "$record/"
python3 -I "$HERE/../normalize_paths.py" "$work" "$record"/*.json
echo "Matched TT comparison: $record"
