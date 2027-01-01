#!/usr/bin/env bash
# Local only. Usage: OSDI_PREBUILT=/path/to/bsimcmg.osdi run_power.sh <empty-dir>
set -euo pipefail
export OMP_THREAD_LIMIT=1
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HERE/../sim_env.sh"
sim_env_klt_py
sim_env_require_osdi_source
sim_env_init_scratch "${1:?usage: run_power.sh <empty-scratch-dir>}"
sim_env_fetch_pdk
sim_env_osdi
cp "$OSDI" "$SCRATCH/run/bsimcmg.osdi"
"$KLT_PY" -I "$HERE/run_power.py" "$PDKROOT/asap7/base/spice/hspice" "$SCRATCH/run"
