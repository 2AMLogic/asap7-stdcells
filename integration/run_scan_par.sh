#!/usr/bin/env bash
# Place and route the scan counter (issue #411) with integration/run_par.sh and
# record the run. The scan counter is the counter8 integration design with its
# eight DFFHQNx1 registers replaced by SDFHQNx1 in one scan chain
# (integration/scan_replace.py), so the place-and-route flow is the plain
# counter's, unchanged: integration/par_counter8.tcl through integration/run_par.sh
# with a pre-mapped netlist (A7S_NETLIST) and the scan cell named as the one cell
# the design may use beyond the 18-cell set (A7S_EXTRA_CELLS).
#
# usage: run_scan_par.sh <asap7_tech.lef> [tracks.tcl]     (as run_par.sh)
# Record it:  integration/run_scan_par.sh <asap7_tech.lef> | tee integration/counter8_scan_par.txt
#
# Nothing is submitted anywhere. Every figure is a tool result against the
# predictive ASAP7 model: no silicon, no measurement, no timing number.
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
# shellcheck source=sim/yosys_map_lib.sh
. "$ROOT/sim/yosys_map_lib.sh"
LIB="$ROOT/layout/A7S_75t_R_structural.lib"

echo "== scan netlist =="
a7s_yosys_map "$ROOT/sim/counter8.v" counter8 "$LIB" "$W" counter8_mapped >/dev/null 2>&1 || { echo "scan: yosys mapping failed" >&2; exit 1; }
a7s_check_cells "$W/mapped.v" "$W/hist.txt" || exit 1
grep -q SDFHQNx1 "$W/mapped.v" && { echo "scan: the plain mapping picked up the scan cell" >&2; exit 1; }
printf '%-62s %s\n' "plain mapped netlist (scratch)" "$(sha256sum "$W/mapped.v" | cut -d' ' -f1)"
python3 -I "$HERE/scan_replace.py" "$W/mapped.v" "$W/counter8_scan_mapped.v" counter8_scan_mapped || exit 1
printf '%-62s %s\n' "scan netlist (scratch)" "$(sha256sum "$W/counter8_scan_mapped.v" | cut -d' ' -f1)"

echo "== place and route (integration/run_par.sh) =="
A7S_NETLIST="$W/counter8_scan_mapped.v" A7S_RTL_TOP=counter8_scan_mapped \
A7S_EXTRA_CELLS=SDFHQNx1 A7S_OUT_DIR="${A7S_OUT_DIR:-$HERE}" "$HERE/run_par.sh" "$@"
