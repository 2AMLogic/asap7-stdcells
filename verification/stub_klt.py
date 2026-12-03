"""In-process klayout_tools test double for the BSIM-CMG generators."""

import sys
import types
from pathlib import Path


class StubKlt:
    """Stand-ins for the klayout_tools entry points bsimcmg_env imports.

    `install(test)` installs the modules until test cleanup. Each tool call
    records its arguments in `calls`. Extraction writes `netlist_for(gds, top)`
    to the output path. Tests can supply `adapt` to transform the raw netlist.
    The generated model library shows which cards were adapted and in what order.
    """

    def __init__(self, netlist_for, adapt=lambda text: text):
        self.netlist_for = netlist_for
        self.adapt = adapt
        self.calls = []

    def install(self, test):
        pkg = types.ModuleType("klayout_tools")
        pkg.asap7_bsimcmg = types.ModuleType("klayout_tools.asap7_bsimcmg")
        pkg.asap7_bsimcmg.adapt_model_cards = self.adapt_model_cards
        pkg.asap7_bsimcmg.corner_library = self.corner_library
        pkg.asap7_bsimcmg.adapt_extracted_netlist = self.adapt_extracted_netlist
        pkg.extract = types.ModuleType("klayout_tools.extract")
        pkg.extract.run_extract = self.run_extract
        for module in (pkg, pkg.extract, pkg.asap7_bsimcmg):
            name = module.__name__
            if name in sys.modules:
                test.addCleanup(sys.modules.__setitem__, name, sys.modules[name])
            else:
                test.addCleanup(sys.modules.pop, name, None)
            sys.modules[name] = module
        return self

    def run_extract(self, gds, deck, output=None, top=None):
        self.calls.append(("run_extract", gds, deck, top, output))
        Path(output).write_text(self.netlist_for(gds, top))

    def adapt_extracted_netlist(self, text):
        self.calls.append(("adapt_extracted_netlist", text))
        return self.adapt(text)

    def adapt_model_cards(self, text):
        self.calls.append(("adapt_model_cards", text))
        return text.strip().upper()

    def corner_library(self, sections):
        self.calls.append(("corner_library", dict(sections)))
        return "".join(f".lib {p}\n{t}\n.endl {p}\n" for p, t in sections.items())
