#!/usr/bin/env bash
# Build the scan counter's netlist and simulate it (issue #411): map sim/counter8.v
# onto the structural Liberty with the shared recipe (sim/yosys_map_lib.sh, cells
# 1-18 only, and no SDFHQNx1 in that plain mapping), replace the eight registers
# by SDFHQNx1 in one chain (integration/scan_replace.py), then simulate with
# Icarus Verilog using models Yosys reads from the same Liberty
# (sim/counter8_scan_tb.v). Negative control: the same netlist with the chain cut
# at stage 4 must FAIL the shift. Exit 0 only if all of it holds.
# Scratch output goes to a mktemp dir; the committed record is sim/scan_shift.txt
# (tee it: sim/scan_shift.sh | tee sim/scan_shift.txt).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
LIB="$HERE/../layout/A7S_75t_R_structural.lib"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
# shellcheck source=sim/yosys_map_lib.sh
. "$HERE/yosys_map_lib.sh"

echo "yosys: $(yosys -V)"
echo "iverilog: $(iverilog -V 2>&1 | head -1)"
echo "liberty: layout/A7S_75t_R_structural.lib sha256 $(sha256sum "$LIB" | cut -d' ' -f1)"

echo "== plain mapping (cells 1-18; the assertion must hold and SDFHQNx1 must be absent) =="
a7s_yosys_map "$HERE/counter8.v" counter8 "$LIB" "$W" counter8_mapped
a7s_check_cells "$W/mapped.v" "$W/hist.txt"
if grep -q SDFHQNx1 "$W/mapped.v"; then echo "FAIL: the plain mapping picked up the scan cell"; exit 1; fi
echo "PASS: plain mapped netlist has no SDFHQNx1 ($(grep -c DFFHQNx1 "$W/mapped.v") DFFHQNx1)"

echo "== scan replacement =="
python3 -I "$HERE/../integration/scan_replace.py" "$W/mapped.v" "$W/scan.v" counter8_scan_mapped
python3 -I "$HERE/../integration/scan_replace.py" "$W/mapped.v" "$W/scan_broken.v" counter8_scan_mapped --break-stage 4

echo "== simulation models from the Liberty =="
COLUMNS=1000 yosys -q -l "$W/models.log" -p "read_liberty -ignore_miss_dir $LIB; write_verilog -noattr $W/cells.v"

run() {  # run <netlist> <label>: prints the testbench output, returns vvp's status
  iverilog -g2005 -o "$W/sim.vvp" "$1" "$W/cells.v" "$HERE/counter8.v" "$HERE/counter8_scan_tb.v"
  vvp "$W/sim.vvp" | grep -v finish
}
out="$(run "$W/scan.v")"; echo "$out"
echo "$out" | grep -q '^SIM PASS' || { echo "FAIL: scan netlist"; exit 1; }

echo "== negative control: chain cut at stage 4 =="
out="$(run "$W/scan_broken.v")"; echo "$out"
if echo "$out" | grep -q '^SIM FAIL'; then echo "PASS: negative control (broken chain) is caught by the shift";
else echo "FAIL: broken chain was NOT caught"; exit 1; fi
echo "SCAN_SHIFT_PASS"
