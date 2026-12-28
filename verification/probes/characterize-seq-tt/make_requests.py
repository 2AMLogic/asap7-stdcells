"""Build the `klt characterize` requests for the characterize-seq-tt probe
(issue #412): can the pinned klt characterize the drawn sequential cells?

One corner (TT, 0.70 V, 25 C), the same adapted BSIM-CMG cards as every
other SPICE generator, and three request variants per cell:

- ``<cell>``        the full sequential declaration, on the 4-slew grid:
                    the clock-to-output arc plus setup/hold;
- ``<cell>-2slew``  the same declaration on the two shortest slews, so the
                    constraint decks carry a quarter of the probes;
- ``<cell>-clock``  the clock-to-output arcs alone (no ``constrained_pins``),
                    the 4-slew grid, which is the request that emits a
                    `.lib`.

The cells:

- ``DFFHQNx1``  positive-edge flop, ``QN = !D`` captured on the CLK rising
                edge: ``clock_pin`` asks for the clock-to-QN arc and
                ``constrained_pins`` for D's setup/hold against that edge;
- ``DHLx1``     latch, transparent while CLK is high, ``Q = D``:
                ``enable_pin`` asks for the CLK-rise (opening) enable-to-Q
                arc and the transparent D-to-Q arc, and ``constrained_pins``
                for D's setup/hold against the closing (CLK falling) edge.

The grid carries the comparison point of decision 0012: ``0.006 ns`` at
klt's default 20/80 slew thresholds is a 10 ps 0-to-100 % ramp (ramp =
index / 0.6), and the smallest load, 1.44 fF, is the load 0012 swept with,
which is also the load every setup/hold probe runs at (klt bisects at the
grid's minimum load). The other slews and loads are the shipped library's
own grid points 10/20/40 ps and 2.88/5.76/11.52 fF, so each probe value
has a shipped value to sit next to.

The extract + adapt + well-tie route and the model-library write are the
ones every SPICE generator shares (verification/bsimcmg_env.py). The
dispatch lives in main(argv), so the module imports with no klt installed
and its request shapes are unit-testable
(verification/test_characterize_seq.py).

usage: make_requests.py <layout-dir> <pm-card-file> <bsimcmg.osdi> <workdir>
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import bsimcmg_env as env  # noqa: E402

SLEWS_NS = [0.006, 0.01, 0.02, 0.04]  # 0.006 = a 10 ps ramp at 20/80 (0012)
LOADS_PF = [0.00144, 0.00288, 0.00576, 0.01152]  # min = 0012's 1.44 fF

# variant name suffix: (slews, with constrained_pins)
VARIANTS = {
    "": (SLEWS_NS, True),
    "-2slew": (SLEWS_NS[:2], True),
    "-clock": (SLEWS_NS, False),
}

# name: (shipped-library cell name, signal pins, sequential declaration)
CELLS = {
    "DFFHQNx1": {
        "lib": "DFFHQNx1_ASAP7_75t_R",
        "pins": [
            {"name": "CLK", "direction": "input"},
            {"name": "D", "direction": "input"},
            {"name": "QN", "direction": "output", "function": "!D"},
        ],
        "sequential": {"clock_pin": "CLK", "clock_edge": "rising"},
    },
    "DHLx1": {
        "lib": "DHLx1_ASAP7_75t_R",
        "pins": [
            {"name": "CLK", "direction": "input"},
            {"name": "D", "direction": "input"},
            {"name": "Q", "direction": "output", "function": "D"},
        ],
        "sequential": {"enable_pin": "CLK", "enable_level": "high"},
    },
}


def request(cell, subckt, power, osdi, slews, constraints):
    """The `klt characterize` request document for one cell variant."""
    sequential = dict(cell["sequential"])
    if constraints:
        sequential["constrained_pins"] = ["D"]
    return {
        "cell": {
            "name": cell["lib"],
            "subckt": subckt,
            "netlist": f"{cell['lib']}.osdi.spice",
            "pins": cell["pins"],
            "power_pins": power,
            **sequential,
        },
        "corner": {
            "name": "TT_0p70V_25C",
            "process": "tt",
            "supply_v": 0.7,
            "temperature_c": 25,
        },
        "grid": {
            "input_transition_ns": list(slews),
            "output_load_pf": LOADS_PF,
        },
        "models": {"lib": "asap7_bsimcmg.lib"},
        "options": {"osdi_preload": [str(osdi)]},
        "output": {"lib": f"out/{cell['lib']}.lib"},
    }


def main(argv):
    layout, pm, osdi, work = argv[:4]
    layout, work = Path(layout), Path(work)
    work.mkdir(parents=True, exist_ok=True)
    cards = work / "asap7_bsimcmg.lib"
    env.write_corner_lib({"tt": pm}, cards)
    for base, cell in CELLS.items():
        ours = f"{base}_A7S_75t_R"
        adapted = env.extract_adapted(layout / f"{ours}.gds", ours,
                                      work / f"{base}.extract.spice")
        name, pins = env.subckt_pins(adapted, ours)
        signals = [p["name"] for p in cell["pins"]]
        if not set(signals) <= set(pins):
            raise SystemExit(f"{base}: unexpected pin list {pins}")
        power = {"vdd": "VDD", "gnd": "VSS"}
        if "vsubs" in pins:
            # `vsubs` is the extracted nMOS bulk terminal; its key avoids a "v"
            # so klt binds it to ground (keys containing "v" bind to the supply).
            power["bulk_gnd"] = "vsubs"
        for suffix, (slews, constraints) in VARIANTS.items():
            variant = f"{base}{suffix}"
            vdir = work / variant
            vdir.mkdir(parents=True, exist_ok=True)
            (vdir / "asap7_bsimcmg.lib").write_text(cards.read_text())
            (vdir / f"{cell['lib']}.osdi.spice").write_text(adapted)
            req = request(cell, name, power, osdi, slews, constraints)
            out = vdir / f"{variant}.request.json"
            out.write_text(json.dumps(req, indent=1) + "\n")
            print(f"wrote {out} (subckt {name}, pins {pins})")


if __name__ == "__main__":
    main(sys.argv[1:])
