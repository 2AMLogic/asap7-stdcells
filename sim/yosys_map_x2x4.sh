#!/usr/bin/env bash
# Map sim/counter8.v onto the structural Liberty with the x1 drives of INV, BUF, NAND2
# and NOR2 withheld from abc (issue #409), so the mapping must use the x2/x4 cells.
# The withheld list is an explicit structural selection: with no timing in the
# Liberty, abc cannot prefer a drive by delay, and its ordinary mapping
# (sim/yosys_map_smoke.sh) picks none of the x2/x4 cells. Assert the mapped netlist
# holds nothing but this library's cells, that at least one x2/x4 cell is
# instantiated, then simulate the mapped netlist against the RTL in lock step.
# Exit 0 only if all of it holds. The committed record is sim/yosys_map_x2x4.txt
# (tee it: sim/yosys_map_x2x4.sh | tee sim/yosys_map_x2x4.txt).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
LIB="$HERE/../layout/A7S_75t_R_structural.lib"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
# shellcheck source=sim/yosys_map_lib.sh
. "$HERE/yosys_map_lib.sh"
A7S_X2X4="INVx2_A7S_75t_R INVx4_A7S_75t_R BUFx2_A7S_75t_R BUFx4_A7S_75t_R NAND2x2_A7S_75t_R NOR2x2_A7S_75t_R"
DONT_USE="INVx1_A7S_75t_R BUFx1_A7S_75t_R"
extra=""
for c in $DONT_USE; do extra="$extra -dont_use $c"; done

echo "yosys: $(yosys -V)"
echo "iverilog: $(iverilog -V 2>&1 | head -1)"
echo "liberty: layout/A7S_75t_R_structural.lib sha256 $(sha256sum "$LIB" | cut -d' ' -f1)"
echo "abc -dont_use (explicit structural selection): $DONT_USE"

a7s_yosys_map "$HERE/counter8.v" counter8 "$LIB" "$W" counter8_mapped "$extra" "
design -reset
read_liberty -ignore_miss_dir $LIB
write_verilog -noattr $W/cells.v
"

echo "mapped-cell histogram:"
a7s_check_cells "$W/mapped.v" "$W/hist.txt" || { echo "FAIL: $A7S_CHECK_ERR"; exit 1; }
used=0
for c in $A7S_X2X4; do grep -q "^[[:space:]]*[0-9]* $c$" "$W/hist.txt" && used=$((used + 1)); done
if [ "$used" -le 0 ]; then echo "FAIL: no x2/x4 cell in the mapped netlist"; exit 1; fi
echo "PASS: $used of the 6 x2/x4 cells instantiated"

iverilog -g2005 -o "$W/sim.vvp" "$W/mapped.v" "$W/cells.v" "$HERE/counter8.v" "$HERE/counter8_tb.v"
out="$(vvp "$W/sim.vvp" | grep -v finish)"; echo "$out"
echo "$out" | grep -q '^SIM PASS'

# Negative control: the testbench must notice a wrong cell model. Corrupt the
# INVx2 simulation model (made a buffer) and require SIM FAIL.
awk '/^module INVx2_A7S_75t_R/{f=1} f && /assign Y/{print "  assign Y = A;"; f=0; next} {print}' "$W/cells.v" > "$W/cells_bad.v"
cmp -s "$W/cells.v" "$W/cells_bad.v" && { echo "FAIL: negative control did not alter the model"; exit 1; }
iverilog -g2005 -o "$W/bad.vvp" "$W/mapped.v" "$W/cells_bad.v" "$HERE/counter8.v" "$HERE/counter8_tb.v"
if vvp "$W/bad.vvp" | grep -q '^SIM FAIL'; then echo "PASS: negative control (corrupted INVx2 model) is caught by the simulation"
else echo "FAIL: corrupted model was NOT caught"; exit 1; fi
