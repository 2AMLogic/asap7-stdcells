"""Shared BSIM-CMG netlist and model-card preparation for the SPICE generators.

One module for the five Python generators that prepare a `klt sim` deck from
a GDS and the pinned hspice cards -- verification/corners/make_requests.py
and make_seq_requests.py, verification/probes/characterize-tt/make_requests.py,
verification/pex/pex_measure.py and verification/bringup/bsimcmg_smoke.py --
the way verification/sim_env.sh is the one home of the shell drivers' shared
scaffolding (#240, #245). Each generator used to carry its own copy of the
same steps, and the copies had drifted: two `tie_pmos_well` patterns, one of
which (`N_\\S+`) saw extracted `N_<n>` cards only and silently skipped the
`NM<n>` cards of an adapted CDL; five `.SUBCKT` pin-list parsers with three
behaviours (case-sensitive or not, one space or any whitespace, an
`AttributeError` or a clean exit when the card was absent); the model-card
adaptation loop, five times.

What a generator does with the pieces is unchanged, only where it lives: the
committed `*.request.json` records are append-only evidence and still
regenerate byte for byte (verification/corners/test_corners.py and
verification/test_bsimcmg_env.py re-run the generators against them).

The module imports with the stdlib alone. `klayout_tools` is imported inside
the functions that call it, so a generator's pure parts and its self-test
need neither the klt tool's Python nor a layout, the same lazy-import shape
as verification/klt_helper.py. A generator run with `-I` puts this directory
on sys.path first (-I does not add the script dir).

Self-test: verification/test_bsimcmg_env.py (offline, no klt).
"""
import re
from pathlib import Path

DECK = "asap7"  # klt's packaged ASAP7 deck, the one every generator extracts with


class SubcktNotFound(LookupError):
    """The `.SUBCKT` card looked for is not in the netlist."""


def _bsimcmg():
    from klayout_tools import asap7_bsimcmg
    return asap7_bsimcmg


def tie_pmos_well(text):
    """Tie each pmos body that is an internal (floating) net to VDD.

    The drawn cells carry no in-cell tap, so `klt extract` leaves the n-well
    as an unnamed net. Left floating it makes the NAND2 transient singular
    (see verification/probes/characterize-tt/records/2026-11-06/attempt1-floating-well);
    the cell-library convention is that the separate TAP cell ties the well
    to VDD, which this edit stands in for. Applied to the adapted netlist,
    where the anonymous nets are already sanitized to ``_<n>``.

    The card name may be anything -- ``N_<n>`` from an extraction, ``NM<n>``
    from an adapted CDL -- so only the body decides: a pmos card whose body
    is ``_<n>`` is rewritten and a body already on VDD is left alone.
    """
    return re.sub(r"^(N\S+ \S+ \S+ \S+ )_\d+( pmos_rvt)", r"\1VDD\2", text, flags=re.M)


def subckt_pins(text, name=None):
    """(name, pins) of a ``.SUBCKT`` card in `text`, as written.

    The card keyword is matched case-insensitively and its tokens may be
    separated by any whitespace. With `name`, the card must be that
    subcircuit's, matched as written (the name `klt extract` gives the cell);
    without, the first card wins. The pins are the tokens after the name,
    verbatim, so a pinless subcircuit gives ``[]``. Raises SubcktNotFound,
    naming what was looked for, when there is no such card.
    """
    for line in text.splitlines():
        t = line.split()
        if len(t) >= 2 and t[0].upper() == ".SUBCKT" and (name is None or t[1] == name):
            return t[1], t[2:]
    raise SubcktNotFound("no .SUBCKT in the netlist" if name is None
                         else f"no .SUBCKT {name} in the netlist")


def adapt_netlist(text):
    """An extracted netlist with its FinFET `M` cards rewritten as OSDI `N` cards.

    This is klayout_tools.asap7_bsimcmg.adapt_extracted_netlist (ngspice runs
    BSIM-CMG only as an OSDI module, which needs `N` cards), the one
    adaptation for every netlist that reaches a deck.
    """
    return _bsimcmg().adapt_extracted_netlist(text)


def extract_adapted(gds, top, raw_out, tie_well=True, pre_adapt=None):
    """Extract `top` from `gds` and return the adapted netlist text.

    `klt extract --deck asap7` writes the raw netlist to `raw_out` (the file
    the records keep), then adapt_netlist rewrites it. `pre_adapt` edits the
    raw text first, before the adaptation: the shipped GDS's VDD/VDD$1 well
    merge. The well tie (tie_pmos_well) follows the adaptation and is skipped
    with `tie_well=False`, for a cell whose bodies are tied in its netlist.
    """
    from klayout_tools.extract import run_extract
    run_extract(str(gds), DECK, output=str(raw_out), top=top)
    text = Path(raw_out).read_text()
    if pre_adapt is not None:
        text = pre_adapt(text)
    text = adapt_netlist(text)
    return tie_pmos_well(text) if tie_well else text


def write_corner_lib(pm_by_process, out_path):
    """Adapt each process's hspice card file and write the `klt sim` corner library.

    `pm_by_process` maps a process section (``tt``, ``ff``, ``ss``) to that
    corner's ``7nm_<PROC>_160803.pm``. Each file is read and adapted
    (klayout_tools.asap7_bsimcmg.adapt_model_cards) and the sections are
    wrapped by corner_library, so a request selects the corner through
    `models.lib` plus `corners.process`. A card file that is missing or is
    not a BSIM-CMG level = 72 card fails loudly before anything is written,
    never a library that silently lacks the corner.
    """
    mod = _bsimcmg()
    sections = {p: mod.adapt_model_cards(Path(pm).read_text()) for p, pm in pm_by_process.items()}
    Path(out_path).write_text(mod.corner_library(sections))
