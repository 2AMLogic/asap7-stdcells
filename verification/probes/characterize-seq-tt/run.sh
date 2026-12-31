#!/usr/bin/env bash
# Probe (issues #412, #442): can `klt characterize` produce the
# clock-to-output, setup and hold arcs of the drawn DFFHQNx1 and DHLx1 at one
# corner (TT, 0.70 V, 25 C)? Three requests per cell through the same flow:
# the full sequential declaration on a 4-slew grid, the same on the two
# shortest slews (a quarter of the constraint probes per deck), and the
# clock-to-output arcs alone.
#
# usage: run.sh <scratch-dir>      (must be new or empty; nothing is written
#                                   outside it)
# Needs: the klt under test on PATH (see README.md "Reproduce"; the
# 2026-12-28 record used 0.10.0, the 2026-12-31 record 0.10.15),
# ngspice >= 44 with OSDI, curl, sha256sum, and the klt tool's Python.
# KLT_SRC must point at a klayout-tools checkout (for
# scripts/fetch-asap7-sim-toolchain.sh), or OSDI_PREBUILT at a prebuilt
# bsimcmg.osdi whose sha256 is checked. One corner per request, local
# backend; nothing is submitted to a batch fleet. The PDK pin and the
# shared setup steps live in verification/sim_env.sh.
set -euo pipefail

SCRATCH="${1:?usage: run.sh <scratch-dir>}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
KLT_SRC="${KLT_SRC:-}"
source "$HERE/../../sim_env.sh"

sim_env_klt_py
sim_env_require_osdi_source
sim_env_init_scratch "$SCRATCH"
# The library checkout the run starts from, for versions.txt.
{ git -C "$REPO" rev-parse HEAD
  [ -z "$(git -C "$REPO" status --porcelain)" ] && echo clean || echo modified
} | paste -sd' ' > "$SCRATCH/run/checkout.sha"
# ngspice's spinit may ask for several OpenMP threads; on a CPU-capped host
# they spin against each other. A thread cap changes no deck and no model.
export OMP_THREAD_LIMIT="${OMP_THREAD_LIMIT:-1}"

# 1. Fetch and verify the pinned PDK archive; take the shipped sequential
#    cells' TT Liberty from it (comparison only).
sim_env_fetch_pdk
RVT="$PDKROOT/asap7/libs/asap7sc7p5t_rvt"
mkdir "$SCRATCH/ref"
gunzip -c "$RVT/nldm/asap7sc7p5t_SEQ_RVT_TT_nldm.lib.gz" > "$SCRATCH/ref/SEQ_TT.lib"

# 2. The OSDI module (BSIM-CMG): prebuilt (sha256 checked) or built under the
#    scratch dir from the pinned source.
sim_env_osdi

# 3. Build the six requests (one directory per variant, so the identically
#    named cell outputs survive).
mkdir "$SCRATCH/records"
(cd "$REPO" && sha256sum layout/DFFHQNx1_A7S_75t_R.gds layout/DHLx1_A7S_75t_R.gds) \
  > "$SCRATCH/records/drawn-gds.sha256"
"$KLT_PY" -I "$HERE/make_requests.py" "$REPO/layout" \
  "$PDKROOT/asap7/base/spice/hspice/7nm_TT_160803.pm" "$OSDI" "$SCRATCH/run"

# 4. One klt characterize per variant (single corner, local backend). A
#    request that fails is part of the record: its error document is the
#    report, and the constraint deck that failed is kept beside it.
VARIANTS="DFFHQNx1 DFFHQNx1-2slew DFFHQNx1-clock DHLx1 DHLx1-2slew DHLx1-clock"
for V in $VARIANTS; do
  CELL="${V%%-*}"
  LIB="${CELL}_ASAP7_75t_R"
  rc=0
  klt characterize "$SCRATCH/run/$V/$V.request.json" -o "$SCRATCH/run/$V/out" \
    --lib "$SCRATCH/run/$V/out/$LIB.lib" --backend local --keep-artifacts \
    --format json > "$SCRATCH/run/$V/$V.report.json" 2> "$SCRATCH/run/$V/$V.stderr.txt" \
    || rc=$?
  echo "$V: klt characterize exit $rc" | tee "$SCRATCH/run/$V/$V.rc"
done
# klt writes an error document to stderr and nothing to stdout: make it the
# failed request's report (the JSON object is taken verbatim).
for V in $VARIANTS; do
  if [ ! -s "$SCRATCH/run/$V/$V.report.json" ] && [ -s "$SCRATCH/run/$V/$V.stderr.txt" ]; then
    python3 -I - "$SCRATCH/run/$V/$V.stderr.txt" "$SCRATCH/run/$V/$V.report.json" <<'PY'
import json, sys
text = open(sys.argv[1]).read()
doc = json.loads(text[text.index("{"):])
open(sys.argv[2], "w").write(json.dumps(doc, indent=2) + "\n")
PY
  fi
done

# 4b. Where a two-slew setup/hold request failed (klt 0.10.0 does), the
#     tool's own bisection driven by hand past that grading
#     (bisect_by_hand.py, which imports 0.10.0 internals). Not the tool's
#     verdict.
for C in DFFHQNx1 DHLx1; do
  grep -q "exit 0$" "$SCRATCH/run/$C-2slew/$C-2slew.rc" && continue
  "$KLT_PY" -I "$HERE/bisect_by_hand.py" "$SCRATCH/run/$C-2slew/$C-2slew.request.json" \
    "$SCRATCH/run/$C-2slew/bisect" "$SCRATCH/run/$C-2slew/$C.bisect.json" \
    > "$SCRATCH/run/$C-2slew/$C.bisect.log" 2>&1 \
    || echo "$C: bisect_by_hand exit $?" | tee -a "$SCRATCH/run/$C-2slew/$C.rc"
done

# 5-7. Comparison tables, evidence copies, tool versions.
KLT_PY="$KLT_PY" OSDI="$OSDI" bash "$HERE/collect.sh" "$SCRATCH"
