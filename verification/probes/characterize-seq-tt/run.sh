#!/usr/bin/env bash
# Probe (issue #412): can the pinned `klt characterize` (0.10.0) produce the
# clock-to-output, setup and hold arcs of the drawn DFFHQNx1 and DHLx1 at one
# corner (TT, 0.70 V, 25 C)? Three requests per cell through the same flow:
# the full sequential declaration on a 4-slew grid, the same on the two
# shortest slews (a quarter of the constraint probes per deck), and the
# clock-to-output arcs alone.
#
# usage: run.sh <scratch-dir>      (must be new or empty; nothing is written
#                                   outside it)
# Needs: the pinned klt on PATH (klt 0.10.0, see README.md "Reproduce"),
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

# 4b. The tool's own bisection, driven by hand past that grading
#     (bisect_by_hand.py): what setup/hold klt's algorithm gives for the two
#     cells on the two-slew requests. Not the tool's verdict.
for C in DFFHQNx1 DHLx1; do
  "$KLT_PY" -I "$HERE/bisect_by_hand.py" "$SCRATCH/run/$C-2slew/$C-2slew.request.json" \
    "$SCRATCH/run/$C-2slew/bisect" "$SCRATCH/run/$C-2slew/$C.bisect.json" \
    > "$SCRATCH/run/$C-2slew/$C.bisect.log" 2>&1 \
    || echo "$C: bisect_by_hand exit $?" | tee -a "$SCRATCH/run/$C-2slew/$C.rc"
done

# 5. Side-by-side tables: the emitted arcs against the shipped TT Liberty and
#    against the decision-0012 `klt sim` sweep at its comparison point, and
#    the by-hand bisection against the same sweep's measured setup/hold.
for C in DFFHQNx1 DHLx1; do
  python3 -I -B "$HERE/compare_seq.py" "$C" \
    "$SCRATCH/run/$C-clock/out/${C}_ASAP7_75t_R.lib" "$SCRATCH/ref/SEQ_TT.lib" \
    "$REPO/verification/corners/records/seq-2026-11-08/$C.report.json" \
    "$SCRATCH/run/$C-2slew/$C.bisect.json" \
    "$REPO/verification/corners/records/seq-2026-11-08/summary.json" \
    "$SCRATCH/run/$C-clock/compare-$C.md"
done

# 6. Evidence copies (host paths stripped by normalize_paths.py; raw output
#    stays in the per-variant scratch dirs). For a variant that asked for
#    setup/hold and failed, the constraint bracket deck's own sim report,
#    testbench and ngspice stepping narration are kept as the reference.
for V in $VARIANTS; do
  cp "$SCRATCH/run/$V/$V.request.json" "$SCRATCH/run/$V/$V.report.json" \
     "$SCRATCH/run/$V/$V.rc" "$SCRATCH/records/"
  cp "$SCRATCH/run/$V/${V%%-*}_ASAP7_75t_R.osdi.spice" "$SCRATCH/records/$V.osdi.spice"
  if [ -f "$SCRATCH/run/$V/out/${V%%-*}_ASAP7_75t_R.lib" ]; then
    cp "$SCRATCH/run/$V/out/sim-report.json" "$SCRATCH/records/$V.grid.sim-report.json"
  fi
  if [ -f "$SCRATCH/run/$V/${V%%-*}.bisect.json" ]; then
    cp "$SCRATCH/run/$V/${V%%-*}.bisect.json" "$SCRATCH/records/$V.bisect.json"
    cp "$SCRATCH/run/$V/${V%%-*}.bisect.log" "$SCRATCH/records/$V.bisect.txt"
  fi
  if [ -f "$SCRATCH/run/$V/out/constraints/bracket/sim-report.json" ]; then
    cp "$SCRATCH/run/$V/out/constraints/bracket/sim-report.json" \
       "$SCRATCH/records/$V.bracket.sim-report.json"
    cp "$SCRATCH/run/$V/out/constraints/bracket/testbench.spice" \
       "$SCRATCH/records/$V.bracket.testbench.spice"
    {
      echo "# $V: ngspice stepping narration of the constraint bracket deck"
      echo
      echo "Lines between the solver banner and the initial transient solution"
      echo "of the bracket deck's ngspice log (klt characterize --keep-artifacts)."
      echo
      echo '```'
      sed -n '/as Direct Linear Solver/,/Initial Transient Solution/p' \
        "$SCRATCH/run/$V/out/constraints/bracket/sim/"*/ngspice.log | grep -v "^$"
      echo '```'
    } > "$SCRATCH/records/$V.bracket.stepping.txt"
  fi
  if [ -f "$SCRATCH/run/$V/out/${V%%-*}_ASAP7_75t_R.lib" ]; then
    cp "$SCRATCH/run/$V/out/${V%%-*}_ASAP7_75t_R.lib" "$SCRATCH/records/$V.lib"
    cp "$SCRATCH/run/$V/out/testbench.spice" "$SCRATCH/records/$V.grid.testbench.spice"
    cp "$SCRATCH/run/$V/compare-${V%%-*}.md" "$SCRATCH/records/"
  fi
done
for C in DFFHQNx1 DHLx1; do
  cp "$SCRATCH/run/$C.extract.spice" "$SCRATCH/records/"
done
python3 -I "$HERE/../../normalize_paths.py" "$SCRATCH" "$SCRATCH"/records/*.json
# The testbench copies name the cell netlist by absolute path; the same
# plain-text substitution the JSON records get.
sed -i "s|$SCRATCH/|scratch/|g" "$SCRATCH"/records/*.testbench.spice

# 7. Tool versions.
sim_env_write_versions "$SCRATCH/records/versions.txt"
echo "done: records under $SCRATCH/records"
