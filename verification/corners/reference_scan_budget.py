"""Derive the scan flip-flop's corner budgets from the shipped asap7sc7p5t RVT SS Liberty.

Decision 0018 fixes the budgets of SDFHQNx1 from the shipped library, not from
this repo's own simulation, by the rules of decisions 0011 and 0012 applied to
the shipped analogue SDFHx1: the CLK-to-QN delay budget is twice the worst
`cell_rise`/`cell_fall` at slew 10 ps and load 1.44 fF (0011 item 5); the setup
and hold budgets are per data pin (D, SI and SE): for each pin the worst
positive `rise_constraint`/`fall_constraint` of its setup and of its hold
groups at data and clock transition both 10 ps, doubled and rounded up to 5 ps
(0012 item 3). Nothing is taken from a simulation of the drawn cell.

usage: reference_scan_budget.py <SS-nldm-dir>   (holds asap7sc7p5t_SEQ_RVT_SS_nldm.lib.gz)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from liberty_budget import (  # noqa: E402
    block, budget_ps, cell_body, read_lib, table_value,
)

SLEW_PS, LOAD_FF = 10.0, 1.44
ANALOGUE = {"SDFHQNx1": "SDFHx1"}  # ours -> shipped
PINS = ("D", "SI", "SE")


def pin_group(body, pin):
    m = re.search(rf"\n\s*pin\s*\(\s*{pin}\s*\)", body)
    return block(body, m.start())


def constraints_ps(text, cell):
    """{pin: {'setup': worst, 'hold': worst}} (ps, positive values only) at 10 ps / 10 ps."""
    body = cell_body(text, cell)
    out = {}
    for pin in PINS:
        pg = pin_group(body, pin)
        c = out.setdefault(pin, {"setup": 0.0, "hold": 0.0})
        for t in re.finditer(r"\btiming\s*\(\s*\)", pg):
            tg = block(pg, t.start())
            kind = re.search(r"timing_type\s*:\s*\"?(setup|hold)_(?:rising|falling)", tg)
            if not kind or re.search(r'related_pin\s*:\s*"?\s*CLK', tg) is None:
                continue
            for name in ("rise_constraint", "fall_constraint"):
                v = table_value(tg, name, SLEW_PS, SLEW_PS)
                if v is not None:
                    c[kind.group(1)] = max(c[kind.group(1)], v)
    return out


def delay_ps(text, cell):
    """Worst CLK-to-QN `cell_rise`/`cell_fall` at slew 10 ps and load 1.44 fF."""
    pg = pin_group(cell_body(text, cell), "QN")
    worst = 0.0
    for t in re.finditer(r"\btiming\s*\(\s*\)", pg):
        tg = block(pg, t.start())
        if re.search(r'related_pin\s*:\s*"?\s*CLK', tg) is None:
            continue
        for name in ("cell_rise", "cell_fall"):
            v = table_value(tg, name, SLEW_PS, LOAD_FF)
            if v is not None:
                worst = max(worst, v)
    return worst


def main(d):
    text = read_lib(Path(d) / "asap7sc7p5t_SEQ_RVT_SS_nldm.lib.gz")
    for ours, ref in ANALOGUE.items():
        print(f"{ours:9s} shipped {ref:9s} worst SS CLK-to-QN delay {delay_ps(text, ref):6.2f} ps; "
              f"2x rounded up to 5 ps = {budget_ps(delay_ps(text, ref))} ps")
        for pin, c in constraints_ps(text, ref).items():
            print(f"{ours:9s} shipped {ref:9s} pin {pin:2s} worst SS setup {c['setup']:6.2f} ps  "
                  f"hold {c['hold']:6.2f} ps; 2x rounded up to 5 ps = "
                  f"{budget_ps(c['setup'])} ps / {budget_ps(c['hold'])} ps")


if __name__ == "__main__":
    main(sys.argv[1])
