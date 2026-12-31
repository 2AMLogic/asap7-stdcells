#!/usr/bin/env bash
# Steps 5-7 of run.sh: comparison tables, evidence copies and tool versions
# from a finished run's scratch dir. run.sh calls it; it runs no simulation.
#
# usage: KLT_PY=... OSDI=... collect.sh <scratch-dir>
set -euo pipefail

SCRATCH="$(cd "${1:?usage: collect.sh <scratch-dir>}" && pwd)"
: "${KLT_PY:?}" "${OSDI:?}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
source "$HERE/../../sim_env.sh"

mkdir -p "$SCRATCH/records"
VARIANTS="DFFHQNx1 DFFHQNx1-2slew DFFHQNx1-clock DHLx1 DHLx1-2slew DHLx1-clock"

# 5. Side-by-side tables: the emitted arcs against the shipped TT Liberty and
#    against the decision-0012 `klt sim` sweep at its comparison point, and
#    the by-hand bisection against the same sweep's measured setup/hold.
KLT_VERSION="$(klt --version | awk '{print $2}')"
SUMMARY="$REPO/verification/corners/records/seq-2026-11-08/summary.json"
for C in DFFHQNx1 DHLx1; do
  BISECT="$SCRATCH/run/$C-2slew/$C.bisect.json"
  [ -f "$BISECT" ] || BISECT=-
  python3 -I -B "$HERE/compare_seq.py" "$C" \
    "$SCRATCH/run/$C-clock/out/${C}_ASAP7_75t_R.lib" "$SCRATCH/ref/SEQ_TT.lib" \
    "$REPO/verification/corners/records/seq-2026-11-08/$C.report.json" \
    "$BISECT" "$SUMMARY" \
    "$SCRATCH/run/$C-clock/compare-$C.md" "$KLT_VERSION"
done
# Setup/hold the tool itself emitted, one table per request that emitted it.
for V in DFFHQNx1 DFFHQNx1-2slew DHLx1 DHLx1-2slew; do
  C="${V%%-*}"
  LIB="$SCRATCH/run/$V/out/${C}_ASAP7_75t_R.lib"
  [ -f "$LIB" ] || continue
  python3 -I -B "$HERE/compare_seq.py" --constraints "$C" "$V" \
    "$SCRATCH/run/$V/$V.report.json" "$LIB" "$SCRATCH/ref/SEQ_TT.lib" "$SUMMARY" \
    "$SCRATCH/run/$V/compare-$V-setup-hold.md"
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
    for M in "$SCRATCH/run/$V"/compare-*.md; do
      [ -f "$M" ] && cp "$M" "$SCRATCH/records/"
    done
  fi
done
for C in DFFHQNx1 DHLx1; do
  cp "$SCRATCH/run/$C.extract.spice" "$SCRATCH/records/"
done
# A prebuilt OSDI module lives outside the scratch dir; name it as a built one.
sed -i "s|$OSDI|$SCRATCH/sim/osdi/bsimcmg.osdi|g" "$SCRATCH"/records/*.json
python3 -I "$HERE/../../normalize_paths.py" "$SCRATCH" "$SCRATCH"/records/*.json
# The testbench copies name the cell netlist by absolute path; the same
# plain-text substitution the JSON records get.
sed -i "s|$SCRATCH/|scratch/|g" "$SCRATCH"/records/*.testbench.spice

# 7. Tool versions.
sim_env_write_versions "$SCRATCH/records/versions.txt"
{
  echo "klt build git sha: $("$KLT_PY" -I -c 'from klayout_tools._build_info import GIT_COMMIT, GIT_TAG, GIT_DIRTY; print(GIT_COMMIT, GIT_TAG, "dirty" if GIT_DIRTY else "clean")')"
  echo "klayout: $("$KLT_PY" -I -c 'import importlib.metadata as m; print(m.version("klayout"))')"
  echo "library checkout: $(cat "$SCRATCH/run/checkout.sha")"
  echo "OMP_THREAD_LIMIT: ${OMP_THREAD_LIMIT:-unset}"
} >> "$SCRATCH/records/versions.txt"
echo "done: records under $SCRATCH/records"
