#!/usr/bin/env python3
"""Turn the Yosys-mapped counter8 netlist into the scan counter's netlist (issue #411).

Every `DFFHQNx1_A7S_75t_R` instance of the mapped netlist is replaced, one for
one, by `SDFHQNx1_A7S_75t_R` with the same CLK, D and QN nets, so with SE = 0
the design is the plain counter (the scan cell's functional path is the plain
flop's). The eight registers are then wired into one chain in bit order: the
Q of stage k is QN, so stage k's SI is stage k - 1's QN net (the chain inverts
at every stage), stage 0's SI is the new top-level input `si`, every stage's SE
is the new input `se`, and the new output `so` is stage 7's QN net. The bit
index of a register is read from the netlist itself: the one inverter whose A is
the register's QN net and whose Y is `q[i]`.

usage: scan_replace.py <mapped.v> <out.v> <top> [--break-stage K]
  --break-stage K  negative control: stage K's SI tied to 0 instead of the chain,
                   so the chain is broken there and a shift must lose the pattern
Exit 1 if the netlist does not have exactly eight registers, each traced to one
distinct q bit, or if any instance is of a type other than cells 1-18.
Predictive-PDK netlist only; nothing here is a measured part.
"""
import re
import sys

PLAIN, SCAN = "DFFHQNx1_A7S_75t_R", "SDFHQNx1_A7S_75t_R"
LIB = ("INVx1 BUFx1 NAND2x1 NAND3x1 NOR2x1 NOR3x1 AND2x1 OR2x1 AOI21x1 OAI21x1 AOI22x1 OAI22x1 "
       "XOR2x1 XNOR2x1 DHLx1 DFFHQNx1 TIEHIx1 TIELOx1").split()  # cells 1-18 of spec/stdcells.md


def instances(text):
    """[(indent, type, name, {port: net}, span)] for every cell instance."""
    out = []
    for m in re.finditer(r"^(\s*)(\w+) (\w+) \(\n((?:\s*\.\w+\([^)]*\),?\n)+)\s*\);\n", text, re.M):
        ports = dict(re.findall(r"\.(\w+)\(([^)]*)\)", m.group(4)))
        out.append((m.group(1), m.group(2), m.group(3), ports, m.span()))
    return out


def main(argv):
    src, dst, top = argv[:3]
    brk = int(argv[argv.index("--break-stage") + 1]) if "--break-stage" in argv else None
    text = open(src).read()
    insts = instances(text)
    for _, typ, _, _, _ in insts:
        if typ[:-len("_A7S_75t_R")] not in LIB and typ != SCAN:
            sys.exit(f"instance of non-library cell {typ}")
    # bit index of each plain register: the inverter A = its QN net, Y = q[i]
    inv = {p["A"]: p["Y"] for _, typ, _, p, _ in insts if typ == "INVx1_A7S_75t_R"}
    flops = [(int(re.fullmatch(r"q\[(\d)\]", inv[p["QN"]]).group(1)), n, p)
             for _, typ, n, p, _ in insts if typ == PLAIN]
    if len(flops) != 8 or sorted(b for b, _, _ in flops) != list(range(8)):
        sys.exit(f"expected eight registers traced to q[0..7], found {flops}")
    flops.sort()
    edits = []
    for k, (bit, name, p) in enumerate(flops):
        si = "si" if k == 0 else flops[k - 1][2]["QN"]
        if brk is not None and k == brk:
            si = "1'b0"
        new = (f"{SCAN} {name} (\n    .CLK({p['CLK']}),\n    .D({p['D']}),\n    .SE(se),\n"
               f"    .SI({si}),\n    .QN({p['QN']})\n  )")
        edits.append((name, new))
    for name, new in edits:
        text, n = re.subn(rf"{PLAIN} {name} \(\n(?:\s*\.\w+\([^)]*\),?\n)+\s*\)", new, text)
        assert n == 1, name
    so = flops[-1][2]["QN"]
    text, n = re.subn(r"^module (\w+)\(([^)]*)\);", lambda m: f"module {top}({m.group(2)}, si, se, so);", text,
                      count=1, flags=re.M)
    assert n == 1, "no module header"
    text = re.sub(r"^(  output \[7:0\] q;)", rf"\1\n  input si;\n  input se;\n  output so;", text, count=1, flags=re.M)
    text = text.replace("endmodule", f"  assign so = {so};\nendmodule")
    open(dst, "w").write(text)
    chain = " -> ".join(f"q[{b}]" for b, _, _ in flops)
    print(f"replaced {len(edits)} registers with {SCAN}; chain {chain}; si -> q[0], so = q[7] QN"
          + (f"; chain BROKEN at stage {brk}" if brk is not None else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
