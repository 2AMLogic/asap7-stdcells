#!/usr/bin/env python3
"""Stream the routed counter8 DEF out to a merged GDS and verify the stream.

Three subcommands, each taking a JSON spec built by integration/run_drc_lvs.py and each
run under klt's interpreter, the only place klayout.db is importable:

    <KLT_PY> -I integration/streamout.py gds    <spec.json> <out.gds>
    <KLT_PY> -I integration/streamout.py check  <spec.json> <out.gds>
    <KLT_PY> -I integration/streamout.py oracle <spec.json> <out.gds>

On success each prints one line, `STREAMOUT_RESULT <json>`. The spec names every
input by path:

    {"def": ..., "tech_lef": ..., "layermap": ..., "lib_lef": ..., "cdl": ..., "cells": {<master>: <gds>}}

The LVS references are composed in plain Python by compose_reference, which the
driver calls directly.

What `gds` draws, and nothing else: every COMPONENT as an instance of its
committed GDS master at its DEF location and orientation; every NETS and
SPECIALNETS wire as the rectangle the DEF defines (default width from the tech
LEF, default end extension of half the width for NETS and zero for SPECIALNETS); every via as the rectangles of its tech LEF or DEF VIAS definition, a DEF via laid out by via-rule parameters included (one cut, each metal enclosing it);
every RECT patch; every top-level PIN port rectangle, as net metal, with the
pin's name as text on the layer map's NAME <layer>/PIN layer; and DIEAREA on the
layer map's DIEAREA row. Each shape reaches GDS through the layer map: a wire or
patch of a NETS net as <layer> NET, of a SPECIALNETS net as <layer> SPNET, a via
cut as <layer> VIA, a via's metal as its net's purpose. GDS timestamps are
suppressed, so identical inputs give identical bytes.

`check` re-reads the written stream and holds it to the DEF: the instances,
every routing rectangle, the labels and the masters' own geometry. It computes
what it expects with the plain arithmetic in this file, so it does not trust the
klayout.db transform table the build used. `oracle` holds it to klayout.db's own
LEF/DEF reader, a second interpreter of the same inputs.

Nothing here interprets a rule, a deck or a netlist's meaning. Anything the
engine does not know how to draw exactly -- a via it cannot resolve, a masked
wire, a tapered rule, a polygon die -- raises StreamoutError instead of being
dropped.
"""

import json
import re
import sys

DBU_UM = 0.00025
PHYSICAL_ONLY_MASTERS = {"FILLER1_A7S_75t_R", "FILLER2_A7S_75t_R", "FILLER4_A7S_75t_R", "TAP_A7S_75t_R"}
BOUNDARY_LAYER = (100, 0)
ORIENTS = ("N", "W", "S", "E", "FN", "FW", "FS", "FE")
BLOCK_SECTIONS = ("COMPONENTS", "PINS", "SPECIALNETS", "NETS", "VIAS")
WIRE_KEYWORDS = ("ROUTED", "FIXED", "COVER", "NOSHIELD")
PLACEMENT_KEYWORDS = ("PLACED", "FIXED", "COVER")
METAL_TYPES = ("ROUTING", "MASTERSLICE")
KLT_TRANS = {"N": "R0", "W": "R90", "S": "R180", "E": "R270",
             "FN": "M90", "FW": "M135", "FS": "M0", "FE": "M45"}


class StreamoutError(Exception):
    """Input the engine refuses to interpret: never a result, never a silent drop."""


_LEX = re.compile(r'\s+|#[^\n]*|"[^"]*"|\(|\)|;|[^\s()";#]+')
_INT = re.compile(r"-?[0-9]+$")
_SECTION_NAME = re.compile(r"[A-Z][A-Z0-9_]*$")


def _is_int(text):
    return _INT.match(text) is not None


def tokens(text):
    """DEF/LEF tokens: ( ) ; stand alone, a # comment runs to end of line, quotes drop."""
    out = []
    for match in _LEX.finditer(text):
        tok = match.group(0)
        if tok.isspace() or tok.startswith("#"):
            continue
        if len(tok) >= 2 and tok.startswith('"') and tok.endswith('"'):
            tok = tok[1:-1]
        out.append(tok)
    return out


def _need(toks, i, what):
    if i >= len(toks):
        raise StreamoutError("file ends inside %s" % what)
    return toks[i]


def _int(toks, i, what):
    tok = _need(toks, i, what)
    if not _is_int(tok):
        raise StreamoutError("expected an integer %s, got %r" % (what, tok))
    return int(tok)


def _point(toks, i):
    """( x y [ext] ) with * for "same as the other end": ((x|None, y|None, ext|None), next index)."""
    if _need(toks, i, "a point") != "(":
        raise StreamoutError("expected '(' at a point, got %r" % toks[i])
    x = _need(toks, i + 1, "a point")
    y = _need(toks, i + 2, "a point")
    i += 3
    ext = None
    if toks[i] != ")":
        ext = _int(toks, i, "as a point extension")
        i += 1
    if _need(toks, i, "a point") != ")":
        raise StreamoutError("expected ')' closing a point, got %r" % toks[i])
    for name, val in (("x", x), ("y", y)):
        if val != "*" and not _is_int(val):
            raise StreamoutError("point %s is %r, not an integer or *" % (name, val))
    return (None if x == "*" else int(x), None if y == "*" else int(y), ext), i + 1


def _skip_option(toks, i):
    """Index just past an unhandled `+ OPTION ...`: stops at the next +, NEW or ;."""
    if toks[i] != "+":
        raise StreamoutError("expected '+', got %r" % toks[i])
    i += 1
    while toks[i] not in ("+", "NEW", ";"):
        i += 1
    return i


def _component(toks, i):
    i += 1
    comp = {"name": _need(toks, i, "a component"), "master": _need(toks, i + 1, "a component"),
            "status": None, "x": None, "y": None, "orient": None}
    i += 2
    while toks[i] != ";":
        if toks[i] != "+":
            raise StreamoutError("unexpected %r in component %s" % (toks[i], comp["name"]))
        if toks[i + 1] in PLACEMENT_KEYWORDS and toks[i + 2] == "(":
            keyword = toks[i + 1]
            (x, y, _), i = _point(toks, i + 2)
            comp.update(status=keyword, x=x, y=y, orient=_need(toks, i, "an orientation"))
            i += 1
        else:
            i = _skip_option(toks, i)
    if comp["status"] is None:
        raise StreamoutError("component %s has no placement" % comp["name"])
    return comp, i + 1


def _pin(toks, i):
    def port():
        if not pin["ports"]:
            pin["ports"].append({"rects": [], "place": None})
        return pin["ports"][-1]

    i += 1
    pin = {"name": _need(toks, i, "a pin"), "net": None, "ports": []}
    i += 1
    while toks[i] != ";":
        if toks[i] != "+":
            raise StreamoutError("unexpected %r in pin %s" % (toks[i], pin["name"]))
        keyword = _need(toks, i + 1, "pin %s" % pin["name"])
        i += 2
        if keyword == "NET":
            pin["net"] = toks[i]
            i += 1
        elif keyword == "PORT":
            pin["ports"].append({"rects": [], "place": None})
        elif keyword == "LAYER":
            layer = toks[i]
            i += 1
            if toks[i] != "(":
                raise StreamoutError("pin %s: unsupported %r before its rectangle" % (pin["name"], toks[i]))
            (x1, y1, _), i = _point(toks, i)
            (x2, y2, _), i = _point(toks, i)
            if None in (x1, y1, x2, y2):
                raise StreamoutError("pin %s has a '*' in its rectangle" % pin["name"])
            port()["rects"].append((layer, x1, y1, x2, y2))
        elif keyword in PLACEMENT_KEYWORDS and toks[i] == "(":
            (x, y, _), i = _point(toks, i)
            orient = _need(toks, i, "an orientation")
            i += 1
            port()["place"] = (x, y, orient)
        elif keyword in ("DIRECTION", "USE", "NETEXPR", "SUPPLYSENSITIVITY", "GROUNDSENSITIVITY"):
            i += 1
        elif keyword == "SPECIAL":
            pass
        else:
            raise StreamoutError("unsupported + %s on pin %s" % (keyword, pin["name"]))
    if pin["net"] is None or not pin["ports"]:
        raise StreamoutError("pin %s has no net or no port" % pin["name"])
    return pin, i + 1


def _wire(toks, i, kind):
    wire = {"kind": kind, "layer": _need(toks, i, "a wire layer"), "width": None, "shape": None, "items": []}
    i += 1
    if _is_int(toks[i]):
        wire["width"] = int(toks[i])
        i += 1
    if toks[i] == "MASK":
        raise StreamoutError("masked wire on %s is not supported" % wire["layer"])
    if toks[i:i + 2] == ["+", "SHAPE"]:
        wire["shape"] = toks[i + 2]
        i += 3
    while True:
        tok = toks[i]
        if tok == "(":
            point, i = _point(toks, i)
            wire["items"].append(("point",) + point)
        elif tok == "RECT":
            if toks[i + 1] != "(" or toks[i + 6] != ")":
                raise StreamoutError("malformed RECT in a %s wire" % wire["layer"])
            rect = tuple(_int(toks, i + 2 + k, "in a RECT") for k in range(4))
            i += 7
            if not wire["items"] or wire["items"][-1][0] != "point":
                raise StreamoutError("RECT on %s does not follow a point" % wire["layer"])
            wire["items"].append(("rect",) + rect)
        elif tok in ("MASK", "VIRTUAL", "TAPER", "TAPERRULE", "STYLE", "DO", "BY", "STEP"):
            raise StreamoutError("%s wiring on %s is not supported" % (tok, wire["layer"]))
        elif tok in ("+", "NEW", ";") or not wire["items"]:
            return wire, i
        else:
            # A via after a route point may have any declared name, either bare
            # or following the explicit VIA keyword. Resolve it when drawing.
            i += 1
            if tok.upper() == "VIA":
                tok = _need(toks, i, "a via name")
                i += 1
            orient = None
            if toks[i] in ORIENTS:
                orient = toks[i]
                i += 1
            wire["items"].append(("via", tok, orient))


def _net(toks, i, special):
    i += 1
    net = {"name": _need(toks, i, "a net"), "special": special, "use": None, "connections": [], "wires": []}
    i += 1
    while toks[i] == "(":
        first = toks[i + 1]
        second = toks[i + 2]
        if first != "PIN" and second in ("TAPER", "TAPERRULE"):
            raise StreamoutError("tapered connection on net %s is not supported" % net["name"])
        if toks[i + 3] != ")":
            raise StreamoutError("unsupported connection on net %s" % net["name"])
        i += 4
        net["connections"].append((first, second))
    while toks[i] != ";":
        if toks[i] == "NEW":
            wire, i = _wire(toks, i + 1, "NEW")
            net["wires"].append(wire)
        elif toks[i] == "+" and toks[i + 1] in WIRE_KEYWORDS:
            wire, i = _wire(toks, i + 2, toks[i + 1])
            net["wires"].append(wire)
        elif toks[i:i + 2] == ["+", "USE"]:
            net["use"] = toks[i + 2]
            i += 3
        elif toks[i] == "+" and toks[i + 1] in ("SOURCE", "WEIGHT", "ESTCAP", "PATTERN", "ORIGINAL", "PROPERTY"):
            i = _skip_option(toks, i)
        else:
            raise StreamoutError("unsupported %s on net %s" % (" ".join(toks[i:i + 2]), net["name"]))
    return net, i + 1


_VIA_RULE_PARAMS = {"LAYERS": 3, "CUTSIZE": 2, "CUTSPACING": 2, "ENCLOSURE": 4}


def _via_rule(toks, i):
    """Rects of a DEF via laid out by via-rule parameters, from the token after `+ VIARULE <rule>`: one cut of
    CUTSIZE on the cut layer of LAYERS, centred on the via, each metal enclosing it by its ENCLOSURE. Any other
    parameter (a generated via, a cut array, an origin, an offset, a pattern) or a half-unit cut is refused."""
    params = {}
    while toks[i] == "+":
        key = _need(toks, i + 1, "a via rule parameter")
        if key not in _VIA_RULE_PARAMS:
            raise StreamoutError("via rule parameter +%s does not fix a single-cut via" % key)
        if key in params:
            raise StreamoutError("via rule parameter +%s is given twice" % key)
        params[key] = []
        for k in range(_VIA_RULE_PARAMS[key]):
            tok = _need(toks, i + 2 + k, "in via rule +%s" % key)
            if tok in ("+", ";"):
                raise StreamoutError("via rule +%s gives %d values, not %d" % (key, k, _VIA_RULE_PARAMS[key]))
            params[key].append(tok if key == "LAYERS" else _int(toks, i + 2 + k, "in via rule +%s" % key))
        i += 2 + _VIA_RULE_PARAMS[key]
    if toks[i] != ";":
        raise StreamoutError("unsupported %r in a via-rule via" % toks[i])
    missing = [key for key in _VIA_RULE_PARAMS if key not in params]
    if missing:
        raise StreamoutError("a via-rule via gives no %s" % ", ".join(missing))
    cut_x, cut_y = params["CUTSIZE"]
    if cut_x <= 0 or cut_y <= 0 or cut_x % 2 or cut_y % 2:
        raise StreamoutError("via rule CUTSIZE %d %d is not a pair of positive even numbers" % (cut_x, cut_y))
    half_x, half_y = cut_x // 2, cut_y // 2
    bottom, cut, top = params["LAYERS"]
    x_bottom, y_bottom, x_top, y_top = params["ENCLOSURE"]
    return [(bottom, -half_x - x_bottom, -half_y - y_bottom, half_x + x_bottom, half_y + y_bottom),
            (cut, -half_x, -half_y, half_x, half_y),
            (top, -half_x - x_top, -half_y - y_top, half_x + x_top, half_y + y_top)], i


def _via(toks, i):
    """A DEF VIAS entry. A fixed via is `+ RECT ( layer x1 y1 x2 y2 )` groups or a single-cut via-rule layout
    (`+ VIARULE <rule>` with CUTSIZE, LAYERS, CUTSPACING and ENCLOSURE); any other form (an origin, a generated
    via, ROUTED pads) leaves it not fixed, and using it is then refused."""
    i += 1
    name = toks[i]
    i += 1
    via = {"rects": [], "fixed": True}
    while toks[i] != ";":
        if toks[i:i + 3] == ["+", "RECT", "("] and toks[i + 8] == ")":
            rect = tuple(_int(toks, i + 4 + k, "in a via RECT") for k in range(4))
            via["rects"].append((toks[i + 3],) + rect)
            i += 9
        elif toks[i:i + 2] == ["+", "VIARULE"]:
            try:
                rects, i = _via_rule(toks, i + 3)
            except StreamoutError as exc:
                # A definition can be present without drawing anything. Keep the
                # reason so a route that actually uses it fails at that point.
                via.update(fixed=False, error=str(exc))
                i = toks.index(";", i)
            else:
                via["rects"] += rects
        else:
            via["fixed"] = False
            i = _skip_option(toks, i) if toks[i] == "+" else i + 1
    return name, via, i + 1


def parse_def(text):
    """The parts of a DEF the stream-out draws, as plain data; every other section is counted, not read."""
    toks = tokens(text) + ["END", "DESIGN"]
    data = {"design": None, "units": None, "diearea": None, "rows": 0, "components": [], "pins": [],
            "nets": [], "vias": {}, "ignored_sections": {}, "header_statements": {}}
    i = 0
    while toks[i:i + 2] != ["END", "DESIGN"]:
        head = toks[i]
        is_block = (len(head) > 1 and _SECTION_NAME.match(head) is not None
                    and _is_int(toks[i + 1]) and toks[i + 2] == ";")
        if is_block and head in BLOCK_SECTIONS:
            i += 3
            while toks[i] != "END":
                if toks[i] != "-":
                    raise StreamoutError("unexpected %r inside %s" % (toks[i], head))
                if head == "COMPONENTS":
                    entry, i = _component(toks, i)
                    data["components"].append(entry)
                elif head == "PINS":
                    entry, i = _pin(toks, i)
                    data["pins"].append(entry)
                elif head == "VIAS":
                    name, entry, i = _via(toks, i)
                    data["vias"][name] = entry
                else:
                    entry, i = _net(toks, i, head == "SPECIALNETS")
                    data["nets"].append(entry)
            i += 2
        elif is_block:
            if head not in ("BLOCKAGES", "REGIONS", "GROUPS", "NONDEFAULTRULES", "SCANCHAINS", "PINPROPERTIES"):
                raise StreamoutError("unsupported DEF section %s" % head)
            data["ignored_sections"][head] = int(toks[i + 1])
            i += 3
            while toks[i:i + 2] != ["END", head]:
                i += 1
            i += 2
        else:
            end = toks.index(";", i)
            stmt = toks[i:end]
            if stmt[:1] == ["DESIGN"]:
                data["design"] = stmt[1]
            elif stmt[:3] == ["UNITS", "DISTANCE", "MICRONS"]:
                data["units"] = _int(stmt, 3, "as DEF units per micron")
            elif stmt[:1] == ["DIEAREA"]:
                corners = [(int(stmt[k]), int(stmt[k + 1])) for k in range(2, len(stmt) - 1, 4)]
                if len(corners) != 2:
                    raise StreamoutError("DIEAREA with %d corners is not supported" % len(corners))
                data["diearea"] = (min(c[0] for c in corners), min(c[1] for c in corners),
                                   max(c[0] for c in corners), max(c[1] for c in corners))
            elif stmt[:1] == ["ROW"]:
                data["rows"] += 1
            data["header_statements"][stmt[0]] = data["header_statements"].get(stmt[0], 0) + 1
            i = end + 1
    for key in ("design", "units"):
        if data[key] is None:
            raise StreamoutError("DEF declares no %s" % key.upper())
    return data


def parse_tech_lef(text, dbu=DBU_UM):
    """Layer types and widths (in dbu) and the fixed-rectangle VIA definitions of a tech LEF."""
    toks = tokens(text) + ["END"]
    lef = {"units": None, "layers": {}, "vias": {}}
    i = 0

    def db(value):
        scaled = float(value) / dbu
        if abs(scaled - round(scaled)) > 1e-6:
            raise StreamoutError("LEF value %s is not a whole database unit" % value)
        return int(round(scaled))

    def statement():
        nonlocal i
        end = toks.index(";", i)
        stmt = toks[i:end]
        i = end + 1
        return stmt

    while toks[i] != "END":
        head = toks[i]
        if head == "UNITS":
            i += 1
            while toks[i:i + 2] != ["END", "UNITS"]:
                stmt = statement()
                if stmt[:2] == ["DATABASE", "MICRONS"]:
                    lef["units"] = _int(stmt, 2, "as LEF units per micron")
            i += 2
        elif head == "LAYER":
            name = toks[i + 1]
            i += 2
            layer = lef["layers"].setdefault(name, {"type": None, "width": None})
            while toks[i:i + 2] != ["END", name]:
                if toks[i] == "END":
                    i += 2
                    continue
                stmt = statement()
                if stmt[:1] == ["TYPE"]:
                    layer["type"] = stmt[1]
                elif stmt[:1] == ["WIDTH"]:
                    layer["width"] = db(stmt[1])
            i += 2
        elif head == "VIA":
            name = toks[i + 1]
            i += 2
            if toks[i].upper() == "DEFAULT":
                i += 1
            via = {"rects": [], "fixed": True}
            current = None
            while toks[i:i + 2] != ["END", name]:
                stmt = statement()
                if stmt[:1] == ["LAYER"] and len(stmt) == 2:
                    current = stmt[1]
                elif stmt[:1] == ["RECT"] and len(stmt) == 5 and current is not None:
                    via["rects"].append((current,) + tuple(db(v) for v in stmt[1:]))
                else:
                    via["fixed"] = False
            i += 2
            lef["vias"][name] = via
        elif head == "END":
            i += 2
        elif head in ("VIARULE", "SITE", "MACRO", "ARRAY", "PROPERTYDEFINITIONS"):
            name = toks[i + 1]
            while not (toks[i:i + 2] == ["END", name] or toks[i:i + 2] == ["END", head]):
                i += 1
            i += 2
        else:
            statement()
    if lef["units"] is None:
        raise StreamoutError("tech LEF declares no UNITS")
    return lef


def parse_layermap(text):
    """{(<layer>, <purpose>): (gds layer, datatype)} from an APR layer map.

    A row is `<layer> <PURPOSE> <gds layer> <datatype>`; a `NAME <name>` row says
    where the text naming a net is drawn, keyed as ("NAME", <name>).
    """
    out = {}
    for raw in text.splitlines():
        fields = raw.split("#", 1)[0].split()
        if not fields:
            continue
        if fields[0] == "NAME":
            if len(fields) != 4 or not fields[2].isdigit() or not fields[3].isdigit():
                raise StreamoutError("cannot read layer map row %r" % raw.strip())
            key = ("NAME", fields[1])
        else:
            if len(fields) != 4 or not fields[2].isdigit() or not fields[3].isdigit():
                raise StreamoutError("cannot read layer map row %r" % raw.strip())
            key = (fields[0], fields[1])
        if key in out and out[key] != (int(fields[2]), int(fields[3])):
            raise StreamoutError("layer map maps %s/%s twice" % key)
        out[key] = (int(fields[2]), int(fields[3]))
    return out


def gds_layer(layermap, layer, purpose):
    if (layer, purpose) not in layermap:
        raise StreamoutError("the layer map has no %s/%s row" % (layer, purpose))
    return layermap[(layer, purpose)]


def orient_point(orient, u, v):
    """Map a macro-local point through a DEF orientation about the macro origin."""
    table = {"N": (u, v), "W": (-v, u), "S": (-u, -v), "E": (v, -u),
             "FN": (-u, v), "FW": (-v, -u), "FS": (u, -v), "FE": (v, u)}
    if orient not in table:
        raise StreamoutError("unknown orientation %r" % (orient,))
    return table[orient]


def orient_box(orient, x1, y1, x2, y2):
    a = orient_point(orient, x1, y1)
    b = orient_point(orient, x2, y2)
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))


def placed_disp(orient, x, y, w, h):
    """Displacement of an instance whose oriented w x h macro has its lower-left corner at (x, y)."""
    corners = [orient_point(orient, u, v) for u, v in ((0, 0), (w, 0), (0, h), (w, h))]
    return x - min(p[0] for p in corners), y - min(p[1] for p in corners)


def dbu_per_unit(units, dbu=DBU_UM):
    """Database units in one DEF unit; the DEF grid must be a whole number of them."""
    scaled = (1.0 / units) / dbu
    if abs(scaled - round(scaled)) > 1e-6 or round(scaled) < 1:
        raise StreamoutError("one DEF unit is %r dbu, not a whole number" % scaled)
    return int(round(scaled))


def segment_rect(p, q, width):
    """The rectangle of a manhattan wire segment between two points (x, y, extension) in dbu."""
    x1, y1, e1 = p
    x2, y2, e2 = q
    half = width // 2
    if width <= 0 or width % 2:
        raise StreamoutError("wire width %d dbu is not a positive even number" % width)
    if y1 == y2:
        (lo, e_lo), (hi, e_hi) = sorted(((x1, e1), (x2, e2)))
        return lo - e_lo, y1 - half, hi + e_hi, y1 + half
    if x1 == x2:
        (lo, e_lo), (hi, e_hi) = sorted(((y1, e1), (y2, e2)))
        return x1 - half, lo - e_lo, x1 + half, hi + e_hi
    raise StreamoutError("wire from (%d, %d) to (%d, %d) is not manhattan" % (x1, y1, x2, y2))


def layer_purpose(lef, layer, net_purpose):
    """The layer-map purpose a shape on `layer` of a net is drawn under."""
    if layer not in lef["layers"]:
        raise StreamoutError("the tech LEF does not declare layer %s" % layer)
    kind = lef["layers"][layer]["type"]
    if kind == "CUT":
        return "VIA"
    if kind in METAL_TYPES:
        return net_purpose
    raise StreamoutError("layer %s is neither a routing nor a cut layer" % layer)


def wire_pieces(wire, scale, lef, vias, net_purpose):
    """The pieces of one wire statement, in order: a segment, a via with all of its rectangles, a patch.
    Each piece is a list of (tag, layer, purpose, x1, y1, x2, y2)."""
    layer = wire["layer"]
    if wire["width"] is None:
        if layer not in lef["layers"] or lef["layers"][layer]["width"] is None:
            raise StreamoutError("wire on %s gives no width and the tech LEF no default" % layer)
        width = lef["layers"][layer]["width"]
    else:
        width = wire["width"] * scale
    # OpenROAD writes the bounds of its special-wire boxes as the DEF endpoints.
    default_extension = 0 if net_purpose == "SPNET" else width // 2
    purpose = layer_purpose(lef, layer, net_purpose)
    pieces = []
    current = None
    for item in wire["items"]:
        if item[0] == "point":
            _, x, y, ext = item
            x = current[0] if x is None else x * scale
            y = current[1] if y is None else y * scale
            if current is None and (x is None or y is None):
                raise StreamoutError("wire on %s starts with a '*' point" % layer)
            point = (x, y, default_extension if ext is None else ext * scale)
            if current is not None and current[:2] != point[:2]:
                pieces.append([("wire", layer, purpose) + segment_rect(current, point, width)])
            current = point
        elif item[0] == "via":
            name, orient = item[1], item[2]
            if current is None:
                raise StreamoutError("via %s on %s has no point before it" % (name, layer))
            if orient not in (None, "N"):
                raise StreamoutError("via %s rotated to %s is not supported" % (name, orient))
            if name not in vias:
                raise StreamoutError("via %s is defined in neither the tech LEF nor the DEF" % name)
            if not vias[name]["fixed"]:
                raise StreamoutError("via %s: %s" % (name, vias[name].get("error", "not a fixed set of rectangles")))
            if not vias[name]["rects"]:
                raise StreamoutError("via %s has no rectangles" % name)
            pieces.append([("via", via_layer, layer_purpose(lef, via_layer, net_purpose),
                            current[0] + a, current[1] + b, current[0] + c, current[1] + d)
                           for via_layer, a, b, c, d in vias[name]["rects"]])
        else:
            _, a, b, c, d = item
            pieces.append([("patch", layer, purpose, current[0] + a * scale, current[1] + b * scale,
                            current[0] + c * scale, current[1] + d * scale)])
    return pieces


def wire_rects(wire, scale, lef, vias, net_purpose, out):
    """Append every rectangle of one wire statement to `out`: segments, via stacks, patches."""
    for piece in wire_pieces(wire, scale, lef, vias, net_purpose):
        out.extend(piece)


def resolved_vias(data, lef, scale):
    """Every via a wire may name: the tech LEF's fixed rectangles, and the DEF VIAS scaled to dbu."""
    vias = dict(lef["vias"])
    for name, via in data["vias"].items():
        vias[name] = {**via, "rects": [(layer,) + tuple(v * scale for v in rect) for layer, *rect in via["rects"]]}
    return vias


def expected_shapes(data, lef, scale):
    """Every rectangle and label the DEF draws outside the masters.

    Shapes are (tag, layer, purpose, x1, y1, x2, y2) in dbu with tag wire | via |
    patch | pin | diearea; labels are (name, layer, x, y) with the DEF layer the
    pin is drawn on.
    """
    shapes, labels = [], []
    vias = resolved_vias(data, lef, scale)
    for net in data["nets"]:
        purpose = "SPNET" if net["special"] else "NET"
        for wire in net["wires"]:
            wire_rects(wire, scale, lef, vias, purpose, shapes)
    for pin in data["pins"]:
        for port in pin["ports"]:
            x, y, orient = port["place"] or (0, 0, "N")
            for n, (layer, x1, y1, x2, y2) in enumerate(port["rects"]):
                purpose = layer_purpose(lef, layer, "NET")
                box = orient_box(orient, x1, y1, x2, y2)
                shapes.append(("pin", layer, purpose, (x + box[0]) * scale, (y + box[1]) * scale,
                               (x + box[2]) * scale, (y + box[3]) * scale))
                if n == 0:
                    labels.append((pin["name"], layer, (2 * x + box[0] + box[2]) * scale // 2,
                                   (2 * y + box[1] + box[3]) * scale // 2))
    if data["diearea"] is not None:
        shapes.append(("diearea", "DIEAREA", "ALL") + tuple(v * scale for v in data["diearea"]))
    return shapes, labels


def mapped_shapes(shapes, layermap):
    """[(tag, (gds layer, datatype), x1, y1, x2, y2)] through the layer map."""
    return [(tag, gds_layer(layermap, layer, purpose), x1, y1, x2, y2)
            for tag, layer, purpose, x1, y1, x2, y2 in shapes]


def mapped_labels(labels, layermap):
    """[(name, (gds layer, datatype), x, y)]: each pin name on its layer map NAME <layer>/PIN row."""
    return [(name, gds_layer(layermap, "NAME", "%s/PIN" % layer), x, y) for name, layer, x, y in labels]


def parse_cdl_subckts(text):
    """{subckt name: {"pins": [...], "lines": [its cards]}} for every .SUBCKT in a CDL."""
    out, name, pins, body = {}, None, [], []
    for raw in text.splitlines():
        line = raw.split("*", 1)[0].strip()
        if not line:
            continue
        fields = line.split()
        head = fields[0].upper()
        if head == ".SUBCKT":
            if name is not None:
                raise StreamoutError(".SUBCKT %s is not closed before %s" % (name, fields[1]))
            name, pins, body = fields[1], fields[2:], []
        elif head == ".ENDS":
            if name is None:
                raise StreamoutError(".ENDS with no open .SUBCKT")
            out[name] = {"pins": pins, "lines": body}
            name = None
        elif name is not None:
            body.append(line)
    if name is not None:
        raise StreamoutError(".SUBCKT %s is never closed" % name)
    for name, subckt in out.items():
        if len(set(subckt["pins"])) != len(subckt["pins"]):
            raise StreamoutError(".SUBCKT %s lists the pin %s twice" % (
                name, sorted({p for p in subckt["pins"] if subckt["pins"].count(p) > 1})[0]))
    return out


def _allocate_node(preferred, taken):
    """Keep a readable CDL node name unique in the reader's case-insensitive namespace."""
    name = preferred
    suffix = 0
    while name.upper() in taken:
        suffix += 1
        name = "%s_%d" % (preferred, suffix)
    taken.add(name.upper())
    return name


def followpin_rails(data, lef, scale, pins=("VDD",)):
    """The FOLLOWPIN rails of the named SPECIALNETS nets: (net, x1, y1, x2, y2) in dbu, each a horizontal M1
    rectangle. A wire of another shape (a strap, a via landing) is not a rail and is passed over."""
    rails = []
    for net in data["nets"]:
        if not net["special"] or net["name"] not in pins:
            continue
        for wire in net["wires"]:
            if wire["shape"] != "FOLLOWPIN":
                continue
            if any(item[0] != "point" for item in wire["items"]):
                raise StreamoutError("followpin rail of special net %s carries more than points" % net["name"])
            rects = []
            wire_rects(wire, scale, lef, {}, "SPNET", rects)
            for _, layer, _, x1, y1, x2, y2 in rects:
                if layer != "M1":
                    raise StreamoutError("special net %s is drawn on %s, not M1" % (net["name"], layer))
                if x2 - x1 <= y2 - y1:
                    raise StreamoutError("special net %s has a non-horizontal rail" % net["name"])
                rails.append((net["name"], x1, y1, x2, y2))
    return rails


def rail_supplies(data, lef, scale, sizes, pins=("VDD",)):
    """{instance: {pin: rail}} for every component whose master `sizes` (dbu) names.

    A rail is named for its SPECIALNETS net and centreline y in DEF units, with a suffix if that
    name is taken. A component's rail is the one its VDD (local top edge) or VSS (local bottom
    edge) rail point lies on. The post-route netlist has one net per supply; this names the rail
    each instance touches, whatever the metal between the rails does (supply_islands reads that).
    """
    taken = {net["name"].upper() for net in data["nets"]}
    taken.update(pin["name"].upper() for pin in data["pins"])
    rails = []
    for net, x1, y1, x2, y2 in followpin_rails(data, lef, scale, pins):
        rails.append((net, x1, y1, x2, y2, "%s_rail_%d" % (net, (y1 + y2) // (2 * scale))))
    island_names = {name: _allocate_node(name, taken) for name in sorted({r[5] for r in rails})}
    out = {}
    for comp in data["components"]:
        if comp["master"] not in sizes:
            continue
        w, h = sizes[comp["master"]]
        dx, dy = placed_disp(comp["orient"], comp["x"] * scale, comp["y"] * scale, w, h)
        row = {}
        for pin in pins:
            px, py = orient_point(comp["orient"], w // 2, h if pin == "VDD" else 0)
            hits = {r[5] for r in rails if r[0] == pin and r[1] <= px + dx <= r[3] and r[2] <= py + dy <= r[4]}
            if len(hits) != 1:
                raise StreamoutError("%s: its %s rail point lies on %d %s rails of the DEF" % (comp["name"], pin, len(hits), pin))
            row[pin] = island_names[hits.pop()]
        out[comp["name"]] = row
    return out


def _touching(a, b, cut_interfaces=()):
    """On one layer, metal connects across area or a shared edge. Within a via,
    a cut must overlap a pad on the adjacent metal layer over positive area."""
    dx = min(a[3], b[3]) - max(a[1], b[1])
    dy = min(a[4], b[4]) - max(a[2], b[2])
    if a[0] == b[0]:
        return dx >= 0 and dy >= 0 and (dx > 0 or dy > 0)
    return dx > 0 and dy > 0 and frozenset((a[0], b[0])) in cut_interfaces


def connected_groups(pieces, cut_interfaces=()):
    """Group (rects, rail) pieces by rectangle contact, in first-piece order."""
    groups = []
    for piece in pieces:
        touching = [group for group in groups
                    if any(_touching(a, b, cut_interfaces) for rects, _ in group for a in rects for b in piece[0])]
        for g in touching[1:]:
            touching[0].extend(g)
            groups.remove(g)
        touching[0].append(piece) if touching else groups.append([piece])
    return groups


def supply_islands(data, lef, scale, pins=("VDD", "VSS")):
    """What the metal of each named SPECIALNETS net connects, read from its geometry alone.

    A piece is a wire segment, a via (all of its rectangles together) or a patch. Two pieces of
    one net are connected when rectangles of theirs on one layer touch (_touching). Per net:
    the number of islands (connected groups), the followpin rails each island holds, by centreline
    y in DEF units, and the layers drawn. `shorts` counts the piece pairs of two different named
    nets whose rectangles touch: VDD metal meeting VSS metal. Nothing here consults a netlist,
    so a supply reads split whenever its metal is, whether or not a substrate ties it.
    """
    vias = resolved_vias(data, lef, scale)
    # LEF declares layers in stack order. Only a cut can bridge two layers.
    layers = list(lef["layers"].items())
    cut_interfaces = {frozenset((a, b)) for (a, lower), (b, upper) in zip(layers, layers[1:])
                      if (lower["type"] == "CUT" and upper["type"] in METAL_TYPES)
                      or (upper["type"] == "CUT" and lower["type"] in METAL_TYPES)}
    nets, pieces_of, shorts = {}, {}, 0
    for net in data["nets"]:
        if not net["special"] or net["name"] not in pins:
            continue
        pieces = []
        for wire in net["wires"]:
            for piece in wire_pieces(wire, scale, lef, vias, "SPNET"):
                rects = [(s[1], s[3], s[4], s[5], s[6]) for s in piece]
                if piece[0][0] == "via" and len(connected_groups([([r], None) for r in rects], cut_interfaces)) != 1:
                    raise StreamoutError("supply %s has a via with disconnected rectangles at %s" % (net["name"], rects))
                rail = (piece[0][4] + piece[0][6]) // (2 * scale) if wire["shape"] == "FOLLOWPIN" else None
                pieces.append((rects, rail))
        pieces_of[net["name"]] = pieces
        groups = connected_groups(pieces)
        islands = [{"rails": set(), "layers": set(), "pieces": len(group)} for group in groups]
        for island, group in zip(islands, groups):
            for rects, rail in group:
                island["layers"].update(r[0] for r in rects)
                if rail is not None:
                    island["rails"].add(rail)
        nets[net["name"]] = {"islands": len(islands), "pieces": len(pieces),
                             "layers": sorted({layer for e in islands for layer in e["layers"]}),
                             "rails": sorted(sorted(e["rails"]) for e in islands)}
    names = sorted(nets)
    for i, first in enumerate(names):
        for second in names[i + 1:]:
            for a, _ in pieces_of[first]:
                for b, _ in pieces_of[second]:
                    shorts += any(_touching(x, y) for x in a for y in b)
    return {"nets": nets, "shorts": shorts}


def compose_reference(data, cdl_text, supplies=None):
    """The post-route SPICE reference: a top subckt that instantiates, in CDL pin order, every
    functional component on its DEF nets, followed by the bodies of those subckts.

    `supplies` (rail_supplies) sends each named instance's supply pins to the rail island
    they touch instead of to the netlist's single supply net.
    """
    if not data["design"]:
        raise StreamoutError("DEF declares no DESIGN")
    subckts = parse_cdl_subckts(cdl_text)
    pin_nets = {pin["name"]: pin["net"] for pin in data["pins"]}
    if len(pin_nets) != len(data["pins"]):
        raise StreamoutError("DEF declares a top-level pin twice")
    port_of = {}
    net_of = {}
    for net in data["nets"]:
        for inst, pin in net["connections"]:
            if inst == "PIN":
                if pin_nets.get(pin) != net["name"]:
                    raise StreamoutError("PIN %s disagrees with its PINS net on %s" % (pin, net["name"]))
                if net["name"] in port_of:
                    raise StreamoutError("net %s has multiple top-level PIN connections" % net["name"])
                port_of[net["name"]] = pin
            else:
                if (inst, pin) in net_of:
                    raise StreamoutError("%s/%s is connected on two nets" % (inst, pin))
                net_of[(inst, pin)] = net["name"]
    if set(pin_nets) != set(port_of.values()):
        raise StreamoutError("PINS without a corresponding net connection: %s" %
                             ", ".join(sorted(set(pin_nets) - set(port_of.values()))))
    # The public interface and named supplies must keep their spellings. All
    # other DEF nets may take a local alias, shared by every connected terminal.
    node_of = dict(port_of)
    for net in data["nets"]:
        if net["special"]:
            node_of.setdefault(net["name"], net["name"])
    taken = {name.upper() for name in node_of.values()}
    if len(taken) != len(node_of):
        raise StreamoutError("top-level pin or special net names collide in case-insensitive CDL")
    taken.update(island.upper() for row in (supplies or {}).values() for island in row.values())
    for net in data["nets"]:
        name = net["name"]
        if name not in node_of:
            node_of[name] = _allocate_node(name, taken)
    top = data["design"]
    instances, used = [], set()
    for comp in data["components"]:
        subckt = subckts.get(comp["master"])
        if subckt is None:
            if comp["master"] in PHYSICAL_ONLY_MASTERS:
                continue
            raise StreamoutError("%s: no CDL subcircuit for master %s" % (comp["name"], comp["master"]))
        nets = []
        for pin in subckt["pins"]:
            if pin in (supplies or {}).get(comp["name"], {}):
                nets.append(supplies[comp["name"]][pin])
                continue
            if (comp["name"], pin) not in net_of:
                raise StreamoutError("%s/%s is connected to no DEF net" % (comp["name"], pin))
            net = net_of[(comp["name"], pin)]
            nets.append(node_of[net])
        instances.append("X%s %s %s" % (comp["name"], " ".join(nets), comp["master"]))
        used.add(comp["master"])
    if not instances:
        raise StreamoutError("no DEF component has a subckt in the CDL")
    out = [".SUBCKT %s %s" % (top, " ".join(pin["name"] for pin in data["pins"]))]
    out += instances + [".ENDS %s" % top, ""]
    for name in sorted(used):
        out.append(".SUBCKT %s %s" % (name, " ".join(subckts[name]["pins"])))
        out += subckts[name]["lines"]
        out.append(".ENDS %s" % name)
    return "\n".join(out) + "\n"


def read(path):
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read()
    except OSError as exc:
        raise StreamoutError("cannot read %s: %s" % (path, exc)) from exc


def load_spec(spec):
    """(DEF data, tech LEF data, layer map, dbu per DEF unit) for a spec."""
    for key in ("def", "tech_lef", "layermap"):
        if key not in spec:
            raise StreamoutError("spec does not name %s" % key)
    data = parse_def(read(spec["def"]))
    return data, parse_tech_lef(read(spec["tech_lef"])), parse_layermap(read(spec["layermap"])), dbu_per_unit(data["units"])


def _save_options():
    """GDS2 write options with timestamps suppressed, as design/a7s_common.py and
    verification/klt_helper.py write them: the merged stream must hash the same on every run."""
    import klayout.db as db
    opts = db.SaveLayoutOptions()
    opts.format = "GDS2"
    opts.gds2_write_timestamps = False
    return opts


def _boundary(layout, cell, label):
    import klayout.db as db
    region = db.Region(cell.begin_shapes_rec(layout.layer(*BOUNDARY_LAYER))).merged()
    box = region.bbox()
    if region.count() != 1 or not region[0].is_box() or (box.left, box.bottom) != (0, 0):
        raise StreamoutError("%s has no single %d/%d boundary rectangle at the origin" % ((label,) + BOUNDARY_LAYER))
    return box


def build_gds(spec, out):
    """Write the merged stream; returns a JSON-able summary of what was drawn."""
    import klayout.db as db
    data, lef, layermap, scale = load_spec(spec)
    shapes, labels = expected_shapes(data, lef, scale)
    mapped = mapped_shapes(shapes, layermap)
    layout = db.Layout()
    layout.dbu = DBU_UM
    top = layout.create_cell(data["design"])
    masters = {}
    for master in sorted({c["master"] for c in data["components"]}):
        if master not in spec.get("cells", {}):
            raise StreamoutError("no GDS master for component master %s" % master)
        source = db.Layout()
        try:
            source.read(spec["cells"][master])
        except Exception as exc:
            raise StreamoutError("cannot read the GDS of %s: %s" % (master, exc)) from exc
        if abs(source.dbu - DBU_UM) > 1e-12:
            raise StreamoutError("the GDS of %s is not drawn at dbu %s" % (master, DBU_UM))
        cell = source.cell(master)
        if cell is None:
            raise StreamoutError("the GDS of %s has no cell named %s" % (master, master))
        box = _boundary(source, cell, master)
        copy = layout.create_cell(master)
        copy.copy_tree(cell)
        masters[master] = (copy.cell_index(), box.width(), box.height())
    for comp in data["components"]:
        index, width, height = masters[comp["master"]]
        dx, dy = placed_disp(comp["orient"], comp["x"] * scale, comp["y"] * scale, width, height)
        top.insert(db.CellInstArray(index, db.Trans(getattr(db.Trans, KLT_TRANS[comp["orient"]]), dx, dy)))
    counts = {}
    for tag, (layer, datatype), x1, y1, x2, y2 in mapped:
        top.shapes(layout.layer(layer, datatype)).insert(db.Box(x1, y1, x2, y2))
        counts.setdefault("%d/%d" % (layer, datatype), {}).setdefault(tag, 0)
        counts["%d/%d" % (layer, datatype)][tag] += 1
    texts = mapped_labels(labels, layermap)
    for name, (layer, datatype), x, y in texts:
        top.shapes(layout.layer(layer, datatype)).insert(db.Text(name, db.Trans(db.Point(x, y))))
    layout.write(out, _save_options())
    return {"top": data["design"], "instances": len(data["components"]), "masters": sorted(masters),
            "sizes": {m: [w, h] for m, (_, w, h) in masters.items()},
            "routing_shapes": counts, "labels": len(texts), "dbu_um": layout.dbu,
            "ignored_sections": data["ignored_sections"]}


def _instance_key(trans, cell, w, h):
    """(cell name, images of (0,0), (w,0), (0,h)) under the transform klayout.db applied."""
    import klayout.db as db
    images = [trans * db.Point(u, v) for u, v in ((0, 0), (w, 0), (0, h))]
    return (cell.name,) + tuple((p.x, p.y) for p in images)


def _expected_instance_key(comp, w, h, scale):
    dx, dy = placed_disp(comp["orient"], comp["x"] * scale, comp["y"] * scale, w, h)
    images = [orient_point(comp["orient"], u, v) for u, v in ((0, 0), (w, 0), (0, h))]
    return (comp["master"],) + tuple((p[0] + dx, p[1] + dy) for p in images)


def _texts(shapes):
    return sorted((s.text.string, s.text.x, s.text.y) for s in shapes.each() if s.is_text())


def check_gds(spec, gds, dbu=DBU_UM):
    """Read the written stream back and hold it to the DEF: {"ok": bool, "checks": [...]}."""
    import klayout.db as db
    data, lef, layermap, scale = load_spec(spec)
    shapes, labels = expected_shapes(data, lef, scale)
    mapped = mapped_shapes(shapes, layermap)
    texts = mapped_labels(labels, layermap)
    layout = db.Layout()
    layout.read(gds)
    checks = []

    def check(cid, what, findings):
        checks.append({"id": cid, "what": what, "status": "fail" if findings else "pass",
                       "findings": [str(f) for f in findings[:20]]})

    tops = sorted(c.name for c in layout.top_cells())
    check("DBU", "the stream is drawn at dbu %s" % dbu,
          [] if abs(layout.dbu - dbu) < 1e-12 else ["dbu %s" % layout.dbu])
    check("TOP", "one top cell named after the DEF design", [] if tops == [data["design"]] else tops)
    top = layout.cell(data["design"])
    if top is None:
        return {"ok": False, "checks": checks}
    expected, sizes = {}, {}
    for master in sorted({c["master"] for c in data["components"]}):
        box = _boundary(layout, layout.cell(master), master)
        sizes[master] = (box.width(), box.height())
        for comp in data["components"]:
            if comp["master"] == master:
                key = _expected_instance_key(comp, box.width(), box.height(), scale)
                expected[key] = expected.get(key, 0) + 1
    actual = {}
    for inst in top.each_inst():
        key = _instance_key(inst.trans, inst.cell, *sizes[inst.cell.name])
        actual[key] = actual.get(key, 0) + 1
    check("INSTANCES", "every component is placed at its DEF location and orientation, and nothing else is instantiated",
          ["missing %s" % (k,) for k in sorted(set(expected) - set(actual))]
          + ["unexpected %s" % (k,) for k in sorted(set(actual) - set(expected))])
    findings = []
    regions = {}
    for tag, (layer, datatype), x1, y1, x2, y2 in mapped:
        key = (layer, datatype)
        if key not in regions:
            index = layout.find_layer(layer, datatype)
            regions[key] = None if index is None else db.Region(top.begin_shapes_rec(index)).merged()
        if regions[key] is None or not (db.Region(db.Box(x1, y1, x2, y2)) - regions[key]).is_empty():
            findings.append("%s %d/%d (%d, %d; %d, %d) is not fully drawn" % (tag, layer, datatype, x1, y1, x2, y2))
    check("SHAPES", "every wire, via, patch, pin and die-area rectangle the DEF defines is drawn on its mapped layer", findings)
    findings = []
    for key in sorted(regions):
        want = db.Region()
        for _, gds, x1, y1, x2, y2 in mapped:
            if gds == key:
                want.insert(db.Box(x1, y1, x2, y2))
        index = layout.find_layer(*key)
        have = db.Region() if index is None else db.Region(top.shapes(index))
        if have.merged().xor(want.merged()).count():
            findings.append("%d/%d at the top level differs from the DEF's rectangles" % key)
    for index in layout.layer_indexes():
        info = layout.get_info(index)
        if (info.layer, info.datatype) not in regions and any(not s.is_text() for s in top.shapes(index).each()):
            findings.append("%d/%d carries top-level shapes the DEF does not define" % (info.layer, info.datatype))
    check("EXACT", "nothing but the DEF's rectangles is drawn at the top level", findings)
    findings = []
    for name, (layer, datatype), x, y in texts:
        index = layout.find_layer(layer, datatype)
        if index is None or (name, x, y) not in _texts(top.shapes(index)):
            findings.append("%s is not written at (%d, %d) on %d/%d" % ((name, x, y) + (layer, datatype)))
    check("LABELS", "every top-level pin name sits at the centre of its port on the layer map's PIN text layer",
          findings + ([] if len(texts) == len(data["pins"]) else ["%d labels for %d pins" % (len(texts), len(data["pins"]))]))
    findings = []
    for master in sorted({c["master"] for c in data["components"]}):
        source = db.Layout()
        source.read(spec["cells"][master])
        for index in source.layer_indexes():
            info = source.get_info(index)
            want = db.Region(source.cell(master).begin_shapes_rec(index)).merged()
            have_index = layout.find_layer(info.layer, info.datatype)
            have = db.Region() if have_index is None else db.Region(layout.cell(master).begin_shapes_rec(have_index)).merged()
            if have_index is None or want.xor(have).count():
                findings.append("%s differs from its GDS master on %d/%d" % (master, info.layer, info.datatype))
            if have_index is not None and _texts(source.cell(master).shapes(index)) != _texts(layout.cell(master).shapes(have_index)):
                findings.append("%s differs from its GDS master in %d/%d labels" % (master, info.layer, info.datatype))
    check("MASTERS", "every master is carried into the stream with the geometry and labels of its GDS", findings)
    return {"ok": all(c["status"] == "pass" for c in checks), "checks": checks}


def oracle_gds(spec, gds, dbu=DBU_UM):
    """Hold the stream to klayout.db's own LEF/DEF reader, a second interpreter of the same DEF.

    The reader draws the DEF at its own dbu; its routing is scaled to the stream's and
    XOR-ed with the stream's top-level metal per DEF layer, and its instance transforms
    are compared with the stream's. The reader draws top-level pin rectangles on a separate pin layer.
    Every difference outside those rectangles is unexplained.
    """
    import klayout.db as db
    data, lef, layermap, scale = load_spec(spec)
    if "lib_lef" not in spec:
        raise StreamoutError("spec does not name lib_lef")
    shapes, labels = expected_shapes(data, lef, scale)
    masters = sorted({c["master"] for c in data["components"]})
    options = db.LoadLayoutOptions()
    config = options.lefdef_config
    config.lef_files = [spec["tech_lef"], spec["lib_lef"]]
    config.macro_layout_files = [spec["cells"][m] for m in masters]
    config.produce_cell_outlines = False
    reader = db.Layout()
    try:
        reader.read(spec["def"], options)
    except Exception as exc:
        raise StreamoutError("klayout.db's LEF/DEF reader cannot read the DEF: %s" % exc) from exc
    ratio = reader.dbu / dbu
    if abs(ratio - round(ratio)) > 1e-9:
        raise StreamoutError("the reader draws at dbu %s, not a whole multiple of %s" % (reader.dbu, dbu))
    to_stream = db.ICplxTrans(ratio)
    reader_top = reader.top_cell()
    names = {reader.get_info(i).name: i for i in reader.layer_indexes()}
    layout = db.Layout()
    layout.read(gds)
    top = layout.cell(data["design"])
    if top is None:
        raise StreamoutError("the stream has no cell %s" % data["design"])
    reader_instances, stream_instances = {}, {}
    for inst in reader_top.each_inst():
        if inst.cell.name not in masters:
            continue
        d = inst.trans.disp.to_p()
        dx, dy = d.x * ratio, d.y * ratio
        if dx != round(dx) or dy != round(dy):
            raise StreamoutError("reader places %s at a non-integer stream coordinate" % inst.cell.name)
        key = (inst.cell.name, inst.trans.is_mirror(), inst.trans.angle, int(round(dx)), int(round(dy)))
        reader_instances[key] = reader_instances.get(key, 0) + 1
    for inst in top.each_inst():
        key = (inst.cell.name, inst.trans.is_mirror(), inst.trans.angle, inst.trans.disp.x, inst.trans.disp.y)
        stream_instances[key] = stream_instances.get(key, 0) + 1
    by_layer = {}
    for tag, layer, purpose, x1, y1, x2, y2 in shapes:
        if tag == "diearea":
            continue
        entry = by_layer.setdefault(layer, {"gds": set(), "pins": []})
        entry["gds"].add(gds_layer(layermap, layer, purpose))
        if tag == "pin":
            entry["pins"].append((x1, y1, x2, y2))
    # The independent reader can draw routing on layers absent from our shape
    # inventory. Include its technology layers even when we reported no shapes.
    for layer in names.keys() & lef["layers"].keys():
        by_layer.setdefault(layer, {"gds": {gds_layer(layermap, layer, purpose)
                                            for purpose in ("NET", "SPNET", "VIA")
                                            if (layer, purpose) in layermap}, "pins": []})
    layers, unexplained = {}, 0
    for layer, entry in sorted(by_layer.items()):
        if layer not in names:
            raise StreamoutError("the reader draws no %s" % layer)
        index = names[layer]
        theirs = db.Region(reader_top.shapes(index))
        for inst in reader_top.each_inst():
            if inst.cell.name not in masters:
                theirs.insert(db.Region(inst.cell.shapes(index)).transformed(inst.trans))
        ours = db.Region()
        for pair in entry["gds"]:
            ours_index = layout.find_layer(*pair)
            if ours_index is not None:
                ours.insert(db.Region(top.shapes(ours_index)))
        if theirs.is_empty() and ours.is_empty() and not entry["pins"]:
            continue
        pins = db.Region()
        for box in entry["pins"]:
            pins.insert(db.Box(*box))
        difference = ours.merged().xor(theirs.merged().transformed(to_stream))
        left = difference - pins
        unexplained += left.count()
        layers[layer] = {"xor_pieces": difference.count(), "xor_area": difference.area(),
                         "pin_area_in_xor": (difference & pins).area(),
                         "unexplained_pieces": left.count(), "unexplained_area": left.area()}
    return {"ok": unexplained == 0 and reader_instances == stream_instances,
            "instances": {"reader": sum(reader_instances.values()), "stream": sum(stream_instances.values()),
                          "equal": reader_instances == stream_instances},
            "layers": layers}


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 3 or args[0] not in ("gds", "check", "oracle"):
        print(__doc__, file=sys.stderr)
        return 2
    command, spec_path, out = args
    try:
        spec = json.loads(read(spec_path))
        if command == "gds":
            result = build_gds(spec, out)
        elif command == "oracle":
            result = oracle_gds(spec, out)
        else:
            result = check_gds(spec, out)
        print("STREAMOUT_RESULT " + json.dumps(result, sort_keys=True))
        return 0 if result.get("ok", True) else 1
    except StreamoutError as exc:
        print("streamout: %s" % exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
