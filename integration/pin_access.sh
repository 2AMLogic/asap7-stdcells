#!/usr/bin/env bash
# Route every signal-bearing master through the counter flow, then check the
# routed DEF against the signal terminals declared in the same library LEF.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
if [[ $# -lt 1 || $# -gt 2 ]]; then
    echo "usage: pin_access.sh <asap7_tech.lef> [tracks.tcl]" >&2
    exit 2
fi
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
# The LVT/SLVT variant masters have no Liberty entry, so no mapping can place
# them. Each is exempt from the inventory walk below only while its LEF MACRO
# equals its routed RVT sibling's in everything but the name.
python3 -I - "$here/../layout/A7S_75t_R.lef" >"$work/variants.log" <<'PY'
import re, sys
text = open(sys.argv[1]).read()
macros = dict(re.findall(r"^MACRO (\S+)\n(.*?)^END \1$", text, re.M | re.S))
for name, body in sorted(macros.items()):
    m = re.fullmatch(r"(.+)_S?LVT", name)
    if not m:
        continue
    base = m.group(1) + "_R"
    if body.replace(name, base) != macros.get(base):
        sys.exit(f"LEF MACRO {name} differs from {base}: route it in the fixture")
    print(f"PIN_VARIANT {name} same LEF as {base}")
PY
if ! A7S_EXTRA_CELLS=SDFHQNx1 A7S_RTL="$here/pin_access.v" A7S_RTL_TOP=pin_access A7S_DONT_USE= \
     A7S_UTIL=25 A7S_OUT_DIR="$work" "$here/run_par.sh" "$@" >"$work/route.log" 2>&1; then
    tail -40 "$work/route.log" >&2
    exit 1
fi
sed -n 's/[[:blank:]]*$//; 1,/^== openroad place and route/p; /^A7S_STAGE_OK detailed_route$/p;
        /^A7S_RESULT unrouted_nets /p; /^A7S_RESULT routing_drc_violations /p;
        /^PAR_VERDICT /p; /^PAR_EXIT /p' "$work/route.log"

# Re-open the delivered route. Compare master/pin pairs to the LEF inventory,
# including masters absent from the DEF. Skip the supply rails on every master.
{
    printf 'read_lef {%s}\n' "$1" "$here/../layout/A7S_75t_R.lef"
    printf 'read_def {%s}\n' "$work/pin_access_routed.def"
    cat <<'TCL'
if {![design_is_routed -verbose]} { error "DEF contains an incomplete route" }
set block [ord::get_db_block]
set routed [dict create]
set bound [dict create]
foreach instance [$block getInsts] {
    foreach terminal [$instance getITerms] {
        set mterm [$terminal getMTerm]
        if {[$mterm getSigType] in {POWER GROUND}} { continue }
        set net [$terminal getNet]
        if {$net eq "NULL" || [$net getWire] eq "NULL"} {
            error "Unrouted terminal [$instance getName]/[$mterm getName]"
        }
        dict set routed [[$instance getMaster] getName] [$mterm getName] 1
        dict set bound [[$instance getMaster] getName] [$mterm getName] [$instance getName] [$net getName]
    }
}
set count 0
foreach lib [[ord::get_db] getLibs] {
    foreach master [$lib getMasters] {
        # Checked above to share the RVT sibling's LEF.
        if {[regexp {_S?LVT$} [$master getName]]} { continue }
        set pins {}
        foreach mterm [$master getMTerms] {
            if {[$mterm getSigType] in {POWER GROUND}} { continue }
            set name [$master getName]
            set pin [$mterm getName]
            if {![dict exists $routed $name $pin]} { error "No routed instance of $name/$pin" }
            lappend pins $pin
            incr count
        }
        if {[llength $pins]} { puts "PIN_ACCESS [$master getName] [lsort $pins]" }
    }
}
if {!$count} { error "Empty signal-pin inventory" }
# Publish the DEF instance and routed net for the five terminals #122 repaired
# that counter8 does not exercise (DFFHQNx1/D is covered by counter8 itself).
foreach {name pin} {DHLx1_A7S_75t_R CLK NOR2x1_A7S_75t_R Y XNOR2x1_A7S_75t_R A
                    XOR2x1_A7S_75t_R A XOR2x1_A7S_75t_R Y} {
    if {![dict exists $bound $name $pin]} { error "No routed net for $name/$pin" }
    dict for {inst net} [dict get $bound $name $pin] {
        puts "PIN_NET $name $inst $pin $net"
    }
}
puts "PIN_ACCESS PASS $count pins across [dict size $routed] masters"
TCL
} > "$work/check.tcl"
if ! openroad -no_splash -exit "$work/check.tcl" >"$work/check.log" 2>&1; then
    cat "$work/check.log" >&2
    exit 1
fi
cat "$work/variants.log"
grep -E '^PIN_(ACCESS|NET) ' "$work/check.log"
grep -q '^PIN_ACCESS PASS ' "$work/check.log"
