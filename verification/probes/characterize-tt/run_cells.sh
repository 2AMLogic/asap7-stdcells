#!/usr/bin/env bash
# Characterize the 12 remaining drawn RVT x1 combinational cells (issue #426).
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HERE/../../sim_env.sh"
# Use one OpenMP thread per local ngspice process, as in run_drive_tt.sh.
export OMP_THREAD_LIMIT="${OMP_THREAD_LIMIT:-1}"
sim_env_klt_py
pin="$(cat "$HERE/../../requirements-klt.txt")"
py_version="$("$KLT_PY" -I -c 'from importlib.metadata import version; print(version("klayout-tools"))')"
if [[ "$(klt --version)" != "klt ${pin#klayout-tools==}" || "$py_version" != "${pin#klayout-tools==}" ]]; then
  echo "use $pin on PATH and in KLT_PY" >&2
  exit 2
fi
sim_env_require_osdi_source
sim_env_init_scratch "${1:?usage: run_cells.sh <empty-scratch-dir>}"
sim_env_fetch_pdk
sim_env_osdi
# Give even an external, checksum-verified OSDI_PREBUILT a scratch-local name.
cp "$OSDI" "$SCRATCH/run/bsimcmg.osdi"
mkdir "$SCRATCH/records"
sim_env_write_versions "$SCRATCH/records/versions.txt"
"$KLT_PY" -I "$HERE/characterize_cells.py" "$SCRATCH" "$PDKROOT"
python3 -I "$HERE/../../normalize_paths.py" "$SCRATCH" "$SCRATCH"/records/*.json
python3 -I "$HERE/compare_cells.py" "$SCRATCH/records" "$PDKROOT/asap7/libs/asap7sc7p5t_rvt/nldm"
echo "Probe record in $SCRATCH/records"
