"""Reconcile the expected arcs and compare the report tables at common indices.
Usage: compare_cells.py <records-dir> <pinned RVT nldm-dir>
"""
import csv
import json
import math
import re
import sys
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "corners")]
from characterize_cells import CELLS, LOADS_FF, REFERENCES, SLEWS_PS
from liberty_budget import block, cell_body, decode_table, read_lib
from liberty_common import evaluate

TABLES = ("cell_rise", "cell_fall", "rise_transition", "fall_transition")
GRID = tuple(product(SLEWS_PS, LOADS_FF))


def attribute(group, key):
    match = re.search(rf'\b{key}\s*:\s*([^;]+);', group)
    return match[1].strip().strip('"') if match else ""


def reference_groups(lib, cell, output):
    body = cell_body(lib, cell)
    pin = re.search(rf'\bpin\s*\(\s*"?{output}"?\s*\)', body)
    if not pin:
        return []
    body = block(body, pin.start())
    return [block(body, m.start()) for m in re.finditer(r"\btiming\s*\(\s*\)", body)]


def select_group(groups, arc):
    """Prefer a group for the measured state, then a compatible default."""
    conditioned, defaults = [], []
    for group in groups:
        if (attribute(group, "related_pin") != arc["related_pin"]
                or attribute(group, "timing_type") != "combinational"
                or attribute(group, "timing_sense") != arc["measured_sense"]):
            continue
        when = attribute(group, "when")
        if when and evaluate(when.replace("*", "&").replace("+", "|"), arc["side_inputs"]):
            conditioned.append(group)
        elif not when and not attribute(group, "sdf_cond"):
            defaults.append(group)
    candidates = conditioned or defaults
    if len(candidates) > 1:
        raise ValueError(f"ambiguous shipped timing groups for {arc['related_pin']}")
    return candidates[0] if candidates else ""


def grid_values(slews, loads, rows, scale):
    # Report tables are ns/pF (scale 1000); shipped tables are ps/fF (scale 1).
    return {(round(s * scale, 6), round(c * scale, 6)): value * scale
            for s, row in zip(slews, rows) for c, value in zip(loads, row)
            if value is not None and math.isfinite(value)}


def compare_pair(writer, cell, pin, output, arc, group, probe_error):
    measured = compared = 0
    for name in TABLES:
        table = arc.get(name, {})
        ours = grid_values(table.get("index_1", []), table.get("index_2", []),
                           table.get("values", []), 1000)
        ref = decode_table(group, name)
        shipped = grid_values(*ref, 1) if ref else {}
        for slew, load in GRID:
            p = ours.get((slew, load))
            s = shipped.get((slew, load))
            measured += p is not None
            diff = ratio = ""
            if p is None:
                status = probe_error or "missing/nonfinite probe measurement"
            elif not group:
                status = "no compatible reference group"
            elif not ref:
                status = "missing reference table"
            elif s is None:
                status = "unavailable reference point"
            else:
                compared += 1
                diff = f"{p - s:.9g}"
                ratio = f"{p / s:.9g}" if s else ""
                status = "compared" if s else "compared (zero reference)"
            writer.writerow([cell, pin, output, name, slew, load,
                             "" if p is None else f"{p:.9g}", "" if s is None else s,
                             diff, ratio, status])
    return measured, compared


def main(records, nldm):
    lines = [
        "# Predictive-model TT probe coverage", "",
        "TT, 0.70 V, 25 °C. Both libraries measure delay at the 50% input and output crossings.",
        "The drawn probe uses 20/80 slew thresholds and the shipped reference uses 10/90.",
        "The comparison converts ns/pF to ps/fF and uses common indices without interpolation.",
        "Ratios are diagnostic. Absolute timing carries the unquantified uncertainty of the",
        "version-107 model cards adapted for BSIM-CMG 111.0.0 (`coremod`, `capmod` and",
        "`nseg` are ignored). [Decision 0002](../../../../../spec/decisions/0002-characterization-bsimcmg.md)",
        "",
        "Each pair has 64 expected values across four timing tables and 16 slew/load points.",
        "Drawn cells carry the suffix `_A7S_75t_R`. The shipped cells carry `_ASAP7_75t_R`",
        "in `asap7sc7p5t_<family>_RVT_TT_nldm.lib.gz`. Each selected `combinational` timing",
        "group has the listed related pin, output and measured sense.",
        "A matching `when` group takes precedence over an unconditioned group.", "",
        "| Drawn pair | Measured side inputs | Measured sense | Unmeasured sense | "
        "Shipped cell (family) | Shipped when | Finite / 64 | Compared / 64 |",
        "|---|---|---|---|---|---|---:|---:|",
    ]
    total_measured = total_compared = 0
    errors = []
    with (records / "points.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["cell", "related_pin", "output_pin", "table", "slew_ps", "load_fF",
                         "probe_ps", "shipped_ps", "probe_minus_shipped_ps", "probe_over_shipped",
                         "status"])
        for cell, (family, ref_cell) in REFERENCES.items():
            report = json.loads((records / f"{cell}.report.json").read_text())
            error = report.get("error", {}).get("message")
            if error:
                errors.append(f"- {cell} (all pairs and points): {error}")
            inputs, output, _ = CELLS[cell]
            lib = read_lib(nldm / f"asap7sc7p5t_{family}_RVT_TT_nldm.lib.gz")
            groups = reference_groups(lib, ref_cell, output)
            arcs = {a["related_pin"]: a for a in report.get("arcs", [])
                    if a["output_pin"] == output and a["timing_type"] == "combinational"}
            for pin in inputs:
                arc = arcs.get(pin, {})
                group = select_group(groups, arc) if arc else ""
                state = ", ".join(f"{k}={int(v)}" for k, v in arc.get("side_inputs", {}).items())
                sense = arc.get("measured_sense", "unavailable")
                other = "none" if arc else "unavailable"
                if arc.get("timing_sense") == "non_unate":
                    other = "negative_unate" if sense == "positive_unate" else "positive_unate"
                reason = ""
                if not arc:
                    reason = "cell error (see report)" if error else "missing probe arc"
                measured, compared = compare_pair(writer, cell, pin, output, arc, group, reason)
                total_measured += measured
                total_compared += compared
                condition = "unavailable"
                if group:
                    when = attribute(group, "when")
                    condition = f"`{when}`" if when else "unconditioned"
                lines.append(f"| {cell} {pin}→{output} | {state or ('none' if arc else 'unavailable')} "
                             f"| {sense} | {other} | {ref_cell} ({family}) | {condition} "
                             f"| {measured} | {compared} |")
    lines += ["", f"{total_measured} finite probe values. {total_compared} common points compared.",
              "", "See [pointwise values and differences](points.csv) for each coordinate and any gaps."]
    if errors:
        lines += ["", "## Characterization errors", "", *errors]
    (records / "coverage.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
