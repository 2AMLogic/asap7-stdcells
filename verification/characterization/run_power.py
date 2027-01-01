"""Run the local ngspice sweep. See run_power.sh for PDK and OSDI setup."""
import hashlib
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import power as pw  # noqa: E402
import bsimcmg_env as env  # noqa: E402
import make_requests as mr  # noqa: E402

EXTRACTION = ROOT / "verification/records/20261229T231219Z-klt0.10.0"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(cell, work, hashes):
    """Replay the adaptation on the archived drawn extraction, down to net names."""
    top = f"{cell}_A7S_75t_R"
    raw = (EXTRACTION / top / "extract.spice").read_text()
    text = env.tie_pmos_well(env.adapt_netlist(raw))
    # Anonymous node numbers differ between the December extraction and
    # three timing decks. Restore only those names, then require byte identity.
    rename = {"NAND2x2": {3: 2}, "DHLx1": {1: 2},
              "DFFHQNx1": {2: 8, 3: 2, 4: 3, 5: 4, 6: 5}}.get(cell, {})

    def timing_name(match):
        n = int(match[1])
        return f"_{rename.get(n, n)}"

    text = re.sub(r"\b_(\d+)\b", timing_name, text)
    path = work / f"{cell}.osdi.spice"
    path.write_text(text)
    if (digest(path), digest(work / "asap7_bsimcmg.lib"), digest(work / "bsimcmg.osdi")) != hashes:
        raise ValueError(f"{cell}: device netlist or model differs from timing run")
    return env.subckt_pins(text, top)[1]


def vectors(start, end, arc):
    """Drive the starting state explicitly, including a real capture for storage."""
    if start.stored is None:
        steps = [(0, start.inputs)]
    else:
        # Load the old bit, close if needed, then establish the requested inputs.
        initial = dict(start.inputs, CLK=0, D=start.stored)
        if "SI" in initial:
            if arc.startswith("SE/"):
                initial.update(D=1, SI=0, SE=1 - start.stored)
            elif initial["SE"]:
                initial.update(SI=start.stored, D=1 - start.stored)
            else:
                initial.update(SI=1 - start.stored)
        steps = [(0, initial), (250, dict(initial, CLK=1)),
                 (500, dict(initial, CLK=start.inputs["CLK"])), (750, start.inputs)]
    edge = steps[-1][0] + pw.SETTLE_PS
    if end:
        steps.append((edge, end.inputs))
    return steps, edge


def deck(cell, ports, process, start, end=None, arc="", *, fault=False, leakage=None,
         switch_step_ps=pw.SWITCH_STEP_PS):
    vdd, temp = pw.PVT[process]
    ramp = not end and (not start.inputs or pw.isolated_stack(cell, start))
    supply = f"PWL(0 0 {pw.SLEW_PS}p {vdd})" if ramp else str(vdd)
    if end:
        vss = "0"
        sources = [f"Vsup vdd 0 {supply}"]
        options = f"abstol={pw.SWITCH_ABSTOL_A}"
    else:
        # At a nonzero rail, rounding across the model's milliohm terminal
        # resistances can swamp sub-pA leakage. Put the VDD ammeter at 0 V.
        vss = "vss"
        leakage = leakage or pw.leakage_settings(cell, start)
        sources = ["Vsup vdd 0 0", f"Vref 0 vss {supply}"]
        options = f"abstol={leakage['abstol_a']} gmin={pw.LEAKAGE_GMIN_S}"
    steps, edge = vectors(start, end, arc)
    nodes = {"VDD": "vdd", "VSS": vss, "vsubs": vss, start.output: "out"}
    nodes.update({p: f"in_{p}" for p in start.inputs})
    inst = " ".join(nodes[p] for p in ports)
    lines = [
        f"* {cell} {process} {start.label()} {arc}",
        f".lib asap7_bsimcmg.lib {process}", f".include {cell}.osdi.spice",
        f".temp {temp}", *sources,
        f"Xdut {inst} {cell}_A7S_75t_R", f"Cload out {vss} {mr.LOAD_F}",
        f".options method=gear reltol=1e-4 {options}",
        ".control", "pre_osdi ./bsimcmg.osdi", "set measureprec=12", ".endc",
    ]
    for pin in start.inputs:
        prev = steps[0][1][pin] * vdd
        points = [f"0 {prev}"]
        for t, pins in steps[1:]:
            value = pins[pin] * vdd
            if value != prev:
                points.append(f"{t}p {prev} {t + pw.SLEW_PS}p {value}")
                prev = value
        source = f"PWL({' '.join(points)})" if len(points) > 1 else str(prev)
        if ramp and prev:  # High inputs track VDD during power-up.
            source = supply
        lines.append(f"V{pin} {nodes[pin]} {vss} {source}")
    if fault:
        lines.append(f"Rfault vdd {vss} {pw.SHUNT_OHM}")
    if end:
        stop = edge + pw.WINDOW_PS
        lines += [f".tran 0.5p {stop}p 0 {switch_step_ps}p",
                  f".meas tran vstart find v(out) at={edge - 10}p",
                  f".meas tran charge integ i(vsup) from={edge}p to={stop}p",
                  f".meas tran vend find v(out) at={stop - 10}p"]
    else:
        # An internally floating stack can still be charging long after the
        # output looks stable. Check the preceding half-us as well. Breakpoints
        # on an isolated source resolve the short storage initialization.
        if start.stored is not None:
            knots = " ".join(f"{t}p 0" for t in range(0, 1001, 5))
            lines.append(f"Vstep guard 0 PWL({knots})")
        stop = leakage["stop_us"]
        lines += [f".tran 0.5p {stop}u 0 {leakage['max_step_ns']}n",
                  f".meas tran prior avg i(vsup) from={stop - 1}u to={stop - 0.5}u",
                  f".meas tran idle avg i(vsup) from={stop - 0.5}u to={stop}u",
                  f".meas tran vstart find v(out) at={1000 * stop - 1}n"]
    return "\n".join(lines + [".end", ""])


def simulate(work, name, text):
    path = work / f"{name}.cir"
    path.write_text(text)
    log = path.with_suffix(".log")
    with log.open("w") as f:
        subprocess.run(["ngspice", "-n", "-b", path.name], cwd=work, stdout=f,
                       stderr=subprocess.STDOUT, check=True, timeout=60)
    return read_measurements(log, text)


def read_measurements(log, text):
    output = log.read_text()
    # A fallback operating point can look settled in both measurement windows.
    if re.search(r"source\s+stepping|transient\s+op(?:erating point)?\b", output, re.IGNORECASE):
        raise ValueError(f"ngspice operating point fallback in {log}")
    values = dict(re.findall(r"^(idle|prior|charge|vstart|vend)\s+=\s+(\S+)", output, re.MULTILINE))
    if set(values) != set(re.findall(r"^\.meas tran (\w+)", text, re.MULTILINE)):
        raise ValueError(f"missing ngspice measurement in {log}")
    return {k: float(v) for k, v in values.items()}


def leakage_sample(work, name, cell, ports, process, start, *, crosscheck=False, fault=False):
    vdd, _ = pw.PVT[process]
    settings = pw.leakage_settings(cell, start, crosscheck=crosscheck)
    m = simulate(work, name, deck(cell, ports, process, start, leakage=settings, fault=fault))
    # V(out) is relative to VDD. Report the logic level above VSS.
    return {**settings, "leakage_pw": -vdd * m["idle"] * 1e12,
            "prior_pw": -vdd * m["prior"] * 1e12, "output_v": m["vstart"] + vdd}


def measure_leakage(work, name, cell, ports, process, start):
    result = leakage_sample(work, name, cell, ports, process, start)
    result["crosscheck"] = leakage_sample(work, name + "-check", cell, ports, process, start,
                                          crosscheck=True)
    return result


def measure_switching(work, cell, ports, process, arc, transition, leakage):
    """Use the same leakage baseline for both integrations of a transition."""
    vdd, _ = pw.PVT[process]
    start, end = transition
    name = f"{cell}-{process}-{arc.replace('/', '-')}"
    a, b = start.label(), end.label()

    def sample(step, suffix=""):
        text = deck(cell, ports, process, start, end, arc, switch_step_ps=step)
        m = simulate(work, name + suffix, text)
        charge = m["charge"] * 1e15
        energy = pw.energy_fj(vdd, charge, leakage[a]["leakage_pw"], leakage[b]["leakage_pw"])
        return {"max_step_ps": step, "start_v": m["vstart"], "end_v": m["vend"],
                "charge_fc": charge, "energy_fj": energy}

    return {"from": a, "to": b, **sample(pw.SWITCH_STEP_PS),
            "crosscheck": sample(pw.SWITCH_CHECK_STEP_PS, "-check")}


def measure_cell(work, cell, ports, process):
    states, arcs = pw.cases(cell)

    def measure_state(i):
        start = states[i]
        name = f"{cell}-{process}-state{i}"
        return start.label(), measure_leakage(work, name, cell, ports, process, start)

    def measure_arc(arc):
        return arc, measure_switching(work, cell, ports, process, arc, arcs[arc], leakage)

    with ThreadPoolExecutor(int(os.environ.get("POWER_JOBS", 1))) as pool:
        leakage = dict(pool.map(measure_state, range(len(states))))
        energies = dict(pool.map(measure_arc, arcs))
    return {"netlist_sha256": digest(work / f"{cell}.osdi.spice"),
            "states": leakage, "arcs": energies}


def control(work, ports, process, nominal):
    start = pw.cases("INVx1")[0][0]
    m = leakage_sample(work, f"INVx1-{process}-shunt", "INVx1", ports, process, start, fault=True)
    fault = m["leakage_pw"]
    normal = nominal["states"][start.label()]["leakage_pw"]
    return {"cell": "INVx1", "state": start.label(), "shunt_ohm": pw.SHUNT_OHM,
            "limit_pw": pw.LIMIT_PW, "nominal_pw": normal, "fault_pw": fault,
            "fault_prior_pw": m["prior_pw"], "fault_output_v": m["output_v"],
            "flagged": normal <= pw.LIMIT_PW < fault}


def main(cards, work):
    mr.write_model_lib(cards, work)
    hashes = {c: pw.timing_hashes(json.loads((ROOT / pw.timing_report(c)).read_text())["environment"])
              for c in pw.CELLS}
    ports = {cell: prepare(cell, work, hashes[cell]) for cell in pw.CELLS}
    banner = subprocess.check_output(["ngspice", "--version"], text=True)
    pdk = json.loads((ROOT / "verification/cells.json").read_text())["pdk"]
    tools = {"ngspice": re.search(r"ngspice-(\S+)", banner)[1],
             "klayout-tools": version("klayout-tools"), "klayout": version("klayout")}
    models = {"lambdapdk": pdk["version"], "tarball_sha256": pdk["tarball_sha256"],
              "lib_sha256": digest(work / "asap7_bsimcmg.lib"),
              "osdi_sha256": digest(work / "bsimcmg.osdi")}
    out = work / "records"
    out.mkdir()
    for process, (vdd, temp) in pw.PVT.items():
        cells = {}
        for cell in pw.CELLS:
            print(process, cell, flush=True)
            cells[cell] = measure_cell(work, cell, ports[cell], process)
        record = {"process": process, "vdd_v": vdd, "temperature_c": temp,
                  "slew_ps": pw.SLEW_PS, "load_f": mr.LOAD_F,
                  "switch_abstol_a": pw.SWITCH_ABSTOL_A,
                  "leakage_reference": "VDD", "leakage_gmin_s": pw.LEAKAGE_GMIN_S,
                  "tools": tools, "models": models, "cells": cells,
                  "control": control(work, ports["INVx1"], process, cells["INVx1"])}
        pw.validate(record, process, hashes, pdk)
        (out / f"{process}.json").write_text(json.dumps(record, indent=1, allow_nan=False) + "\n")
    print(f"Power records in {out}")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
