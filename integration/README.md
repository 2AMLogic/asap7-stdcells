# integration

Place and route of the integration design with OpenROAD, the record of that
run, and the DRC and LVS checks on the routed result. `spec/stdcells.md`
"Integration design" items 1 and 2 (issue #109) and items 3 and 4 (issue #367).

ASAP7 is a **predictive** PDK. Everything here is a tool result against a
model: no silicon, no shuttle, no measurement, nothing manufacturable. No
timing number, delay, frequency or timing-closure claim appears anywhere in
this directory, and none is implied — the Liberty this flow reads carries no
timing arcs at all.

Kept separate from `sim/`, which is the synthesis and simulation record, the
same way `verification/lef/` is scoped to one tool question.

| File | What it is |
|---|---|
| `par_counter8.tcl` | The OpenROAD flow: read → floorplan → tracks → pins → taps → PDN → placement → CTS → fillers → routing → read-out. Stage by stage, each stage reporting one `A7S_STAGE_OK` or `A7S_STAGE_REFUSED` sentinel. |
| `run_par.sh` | The recording driver. Re-runs the Yosys mapping into scratch, asserts the mapped netlist holds only cells of this library, prints `openroad -version` and the sha256 of every input, runs the flow, asserts on its sentinels, and exits with the verdict. |
| `counter8_par.txt` | The recorded run on `sim/counter8.v`. |
| `counter8_routed.def`, `counter8_route_drc.rpt` | The clean run's routed DEF and routing-DRC report (written by the `routed-clean` branch of `run_par.sh`; the DRC report is empty because zero violations is the passing state). |
| `negctl_par.sh`, `negctl_par.txt` | Negative control for the driver, and its recorded run. |
| `pin_access.sh`, `pin_access.v`, `pin_access.txt` | Library-wide pin-access fixture and per-pin results from its routed DEF (decision 0016). |
| `comb8.v`, `flowctl_par.txt` | A flop-free control design (also used by `negctl_par.sh`), and the archived record of the positive control for the flow, run at `782f1e11`. Its script, `flowctl_par.sh`, is retired (issue #417) and is available at that commit; `comb8.v` is kept byte-unchanged, so its header still names it. |
| `streamout.py` | The DEF-to-GDS engine. Draws every component, wire, via, patch, pin and the die area of `counter8_routed.def` through the pinned layer map, composes the LVS references, and verifies its own stream two ways. Runs under klt's interpreter. |
| `run_drc_lvs.py`, `counter8_drc_lvs.txt` | The DRC/LVS recording driver, and its recorded run: streams out twice, composes the references, runs `klt drc` and `klt lvs` at the CI pin, writes the envelopes, re-verifies and lints them. |
| `negctl_drc_lvs.py`, `negctl_drc_lvs.txt` | Negative controls for the driver, and their recorded run: a DRC mutation, an LVS mutation, a recorded diagnosis, three guards. |
| `records/<stamp>-klt<version>/` | Append-only evidence: the DRC and LVS envelopes with their requests, `signoff.json` (inputs, hashes, verdicts), `findings.md`, and `controls/` for the controls. |

## Environment facts a reproducer needs

Two properties of the tool install this record was produced on — a Loom
worker's `~/.local/bin` — change how a re-run must be invoked. Both measured
**2026-11-16**, against OpenROAD **26Q3-1510-g6cb3f2b704** and Yosys
**0.67+post (git b8e7da6f)** as provisioned there.

- **`openroad` is a docker wrapper, and the container sees only three host
  paths.** The generated `~/.local/bin/openroad` mounts exactly the working
  directory, `$PDK_ROOT` (falling back to `klt pdk find`'s resolved root when
  `$PDK_ROOT` is unset) and `${TMPDIR:-/tmp}`. An input outside all three
  fails as `[ERROR STA-0340] cannot open '<path>'` — for a file the caller
  can `cat` — because the mount is missing, not the file. Note that setting
  `TMPDIR` to anything other than `/tmp` stops `/tmp` being mounted wholesale,
  so a scratch directory that worked under `TMPDIR=/tmp` stops working. For
  `verification/bringup/reproduce.sh`, whose scratch directory is an
  argument: point it under one of the three paths (any directory, while
  `TMPDIR` is unset), or `export PDK_ROOT` at the extracted PDK tree.
  `run_par.sh` and `verification/lef/read_lef.sh` now check the inputs they
  hand OpenROAD against this same three-mount rule before invoking the tool,
  and name the path and the reason instead of letting STA-0340 surface.
  That check is deliberately duplicated in the two drivers, not factored
  into a sourced helper: the only sourced-helper precedent
  (`verification/corners/common.sh`) is within one directory, no neutral
  home spans `integration/` and `verification/lef/`, and `negctl_par.sh`'s
  scratch harness copies `run_par.sh` as one self-contained file (issue
  #187). The two blocks are byte-identical in their `OR_MOUNTS`
  construction — fix both or neither. `negctl_par.sh` and `pin_access.sh`
  inherit the check by running `run_par.sh`; a future script that hands
  `openroad` file inputs directly gets its own copy of the block.
- **The `yosys` callers here set `COLUMNS` themselves.** With `TERM=dumb`
  (a worker's default), abc's readline echo of its `source <abc.script>`
  command wraps once the line reaches 79 printable columns (readline reserves
  the last column of a nominal 80; the echoed width is 43 + `$TMPDIR`'s
  length), and yosys's abc handshake then waits forever for a prompt line
  that never arrives — a silent, unbounded hang, since the script path sits
  under `$TMPDIR`. Both `sim/yosys_map_smoke.sh` and `run_par.sh` now run
  yosys with `COLUMNS=1000`, which keeps the echo on one line at any
  `$TMPDIR` length. `COLUMNS` changes only the terminal echo width, not the
  optimizer work (verified: byte-identical liberty input passes both with and
  without), so no committed record is affected.

Re-run, from a clean checkout, with the pinned tech LEF (`spec/bringup.md`;
`verification/bringup/reproduce.sh` fetches the archive):

```
integration/run_par.sh <extract>/lambdapdk/asap7/base/apr/asap7_tech.lef \
  | tee integration/counter8_par.txt
integration/pin_access.sh  <same tech LEF>  | tee integration/pin_access.txt
integration/negctl_par.sh  <same tech LEF>  | tee integration/negctl_par.txt
```

DRC and LVS on the routed block, with the pinned klt first on PATH (the one
exact requirement in `verification/requirements-klt.txt`). The driver
refuses any other klt version, names the record directory in its transcript, and
exits 0 only when DRC is clean, LVS matches the post-route reference and the metal
of each supply forms a separate island reaching every instance. A finding gives exit 3.

```
python3 integration/run_drc_lvs.py <same tech LEF> | tee integration/counter8_drc_lvs.txt
python3 integration/negctl_drc_lvs.py --record integration/records/<id> <same tech LEF> \
    | tee integration/negctl_drc_lvs.txt
```

It needs no OpenROAD and no tracks file; `verification/bringup/reproduce.sh`
fetches the archive the tech LEF and `asap7.layermap` come from. Both commands
verify each file against its lambdapdk v0.2.17 digest before streaming. If klt
uses a shell launcher, set `KLT_PYTHON` to the Python executable in its environment.
Both commands compare the helper’s klt and KLayout module versions with the
CLI’s versions before reserving a record. A mismatch exits 1 and reports both
environments.
The baseline and controls share `integration/.work/`. If either command is already
running in this checkout, a second invocation exits 1. Retry when the first exits.
Each command reserves its record directory before writing evidence.

Tools: OpenROAD 26Q3-1510-g6cb3f2b704, Yosys 0.67+post (git b8e7da6f),
klt 0.9.2.dev1022+g2a9c52b27ce7. Recorded 2026-11-14; `negctl_par.txt`
re-recorded 2026-11-15 after the setup-failure / refusal split (#149), and
2026-11-16 after the PASS lines began quoting the matched output line,
capped at 200 chars (#188);
`counter8_par.txt` and its DEF re-recorded 2026-11-17 onto #149's split
verdict driver (issue #122; the routed DEF is byte-identical). Single
local runs. On 2026-12-03 the counter reproduced the committed DEF byte for
byte. The counter and LEF-read transcripts use relative labels for the checkout,
PDK and scratch paths. `negctl_par.txt` records the 2026-12-20 control run.
`pin_access.txt` was re-recorded by a single 2026-12-28 local run (#411) with
the scan flip-flop in the fixture, pinned lambdapdk v0.2.17, OpenROAD
26Q3-1510-g6cb3f2b704 and Yosys 0.67+post (git b8e7da6f). The driver widens the
18-cell assertion by `SDFHQNx1` alone.

**`flowctl_par.txt` is archived evidence of commit `782f1e11` and is not
re-recorded.** Recorded 2026-11-14 and added by that commit, it is kept as
written. Its `== inputs (sha256) ==` block names that commit's inputs, and three
of them differ from the current tree: `layout/A7S_75t_R.lef` (`0652f7a4…`)
predates the #122 pin-access fix, `integration/par_counter8.tcl`
(`a6720032…`) predates #149's refusal split and
`layout/A7S_75t_R_structural.lib` (`e50e150e…`) predates the scan flip-flop
(#411). `integration/comb8.v` (`3ccae839…`) is unchanged (all four
checked with `git show 782f1e11:<path> | sha256sum`). The record's closing
verdict — the counter8 refusal is about the cells it instantiates — therefore
describes that earlier library: a run on the repaired one would answer a
different question.

**The plain counter's records cite the LEF before the threshold variants.** Their
`signoff.json` inputs name `layout/A7S_75t_R.lef` as
`a2ecfddb17d161880f531471467538c62644f46cbebc6117cbc72c1af82d2148`. Issue #410
regenerated the LEF with one MACRO per LVT/SLVT variant; the 22 MACROs the
counter instantiates are byte-identical in it (the variants sit in name order
among them), and the SITE header and the closing `END LIBRARY` are unchanged.
The counter was not re-routed: it maps to no variant, so its record stands on
the cells it names.

To reproduce it, check out `782f1e11` and run
`integration/flowctl_par.sh <same tech LEF>` (the script is no longer in the
current tree), writing any transcript outside the checkout, with the tools and PDK the record names: OpenROAD
26Q3-1510-g6cb3f2b704, Yosys 0.67+post (git b8e7da6f), and the pinned
lambdapdk v0.2.17 PDK (its `asap7_tech.lef` and `tracks.tcl`). For evidence of
the flow on the current tree read `pin_access.txt`: every in-tree input hash it
cites matches the current tree (measured 2026-12-28). `counter8_par.txt` cites
the LEF and structural Liberty from before the variants and the scan flip-flop
(see "Changed inputs" below). Both record `PAR_VERDICT routed-clean`. On
2026-12-20 both were re-recorded onto the strapped PDN of issue #368 (`par_counter8.tcl` `50f71564…`),
and `counter8_routed.def` and `counter8_par.txt` with them.

## Result: routing completed clean (2026-11-15, issue #122)

`run_par.sh` exits **0** with `PAR_VERDICT routed-clean` (recorded in
`counter8_par.txt`): zero unrouted nets, zero routing-DRC violations of
OpenROAD's own checker, DEF written (`counter8_routed.def`,
`counter8_route_drc.rpt`). Spec item 2 is met. The counter exercises one of the six
repaired pins, `DFFHQNx1/D`, on eight instances. CTS records the expected
refusal described below.

The separate `pin_access.v` fixture instantiates each signal-bearing RVT master
once and connects every signal pin. `pin_access.sh` maps it with the structural
Liberty and routes it with the same tech LEF, tracks and flow. The driver
reopens the routed DEF, checks connectivity with OpenROAD's
`design_is_routed` and verifies that each non-supply terminal in the library
LEF appears on a routed net. The LVT and SLVT masters have no Liberty entry and
cannot be mapped; the driver exempts each only after checking that its LEF MACRO
equals its RVT sibling's in everything but the name (a `PIN_VARIANT` row), and
exits 1 otherwise. `pin_access.txt` lists all 75 signal pins on
25 masters, including the six from #122. It also records a `PIN_NET` row (master, DEF instance, pin, routed net) for
the five #122 terminals counter8 does not exercise. The route has zero unrouted nets and
zero routing-DRC violations. The tap and three fillers have only supply pins.

The exit contract: a stage that ran and refused — any stage after
`read_inputs`, this run's `detailed_route` included — is terminal
`PAR_VERDICT refused:<stage>`, exit **3**: the refusal is the result. Only
`read_inputs` itself, or a flow input that is missing or cannot be linked, is
`PAR_VERDICT setup-failed:...`, exit **1** — `run_par.sh`'s "never a result"
status. `routed-dirty` also exits **3**: routing completed, but no
clean-routing claim is made. Every branch ends with exactly one `PAR_VERDICT`
line, and `negctl_par.sh` asserts that on every control's captured output.

## DRC and LVS on the routed block (2026-12-20, items 3 and 4)

`run_drc_lvs.py` merges `counter8_routed.def` into GDS and grades it with the
pinned klt. The current run verifies both supply rails at all 226 placed instances.
It reproduces the GDS from the first strapped route. The earlier rail-only route
had two DRC violations and 174 LVS errors. Every figure below is a tool result
against the predictive ASAP7 model. [Current record](records/20261220T035722Z-klt0.10.0/findings.md),
[supply coverage repair](records/20261220T031848Z-klt0.10.0/findings.md),
[first strapped route](records/20261220T024435Z-klt0.10.0/findings.md).

| Check | Result |
|---|---|
| `klt drc`, packaged `asap7.drc` `sha256:82a03bff…dd9f`, 272 rule categories | `clean`, 0 violations |
| `klt lvs` against the post-route netlist | `match`: 302/302 devices, 140/140 nets, 12/12 pins |
| `klt lvs` against the same netlist with VDD split per rail | `mismatch`, 174 errors |
| supply metal, read from the `SPECIALNETS` geometry | VDD one island over 29 pieces, VSS one island over 33; no two pieces of different supplies touch |

Spec items 3 and 4 are met on the routed geometry, and nothing is waived. The
tools are klt 0.10.0 with its klayout Python module 0.30.14 and the system
KLayout 0.30.12, the same pair as `verification/records/20261207T125736Z-klt0.10.0`.
Single local runs; nothing went to a batch fleet.

**Hierarchical LVS (2026-12-29, #424).** The LVS rows above were taken with
both sides flattened. The driver now sets neither flatten option. On the same
routed DEF and pin, [the 2026-12-29 record](records/20261229T203440Z-klt0.10.0/findings.md)
reports `match` against the post-route netlist and `mismatch` (43 errors)
against the VDD-per-rail one. Its device and net counts are per circuit, so
they are not comparable with the flattened figures. The body check is not made
in this form (2AMLogic/klayout-tools#12083).

### What is merged, and how it is known to be the DEF

`streamout.py` draws exactly what the DEF says and nothing else. Every
`COMPONENT` becomes an instance of its committed `layout/*.gds` master at its DEF
location and orientation. Every wire becomes the rectangle the DEF defines: width
from the wire statement or the tech LEF, with any explicit point extension in DEF
units. The default extension is half the width on signal wires and zero on special
wires. All 15 M1 power rails span x = 270 to 4104 nm. A `*` repeats the previous
coordinate. Every via is the rectangles of its tech LEF definition (`VIA12`,
`VIA23`, `VIA34`) or of its DEF `VIAS` entry. A bare via identifier or an
explicit `VIA <name>` placement resolves by its complete declared name.
A `+ RECT` entry is read as drawn,
and an entry laid out by via-rule parameters (`+ VIARULE`, `CUTSIZE`, `LAYERS`,
`CUTSPACING`, `ENCLOSURE`, one cut) is laid out the same way: one cut of `CUTSIZE`
centred on the via, each metal enclosing it. A cut array, an origin, an offset, a
generated via or any other parameter is refused. Every `RECT` patch is placed from
its point. The top-level pins go down as net metal with the pin's name as text;
`DIEAREA` goes down on the layer map's `DIEAREA` row. Each shape reaches GDS
through the pinned `asap7.layermap`: a `NETS` wire as `<layer> NET`, a
`SPECIALNETS` wire as `<layer> SPNET`, a cut as `<layer> VIA`. Anything the engine
cannot draw exactly — a via it cannot resolve, a masked wire, a tapered rule, a
standalone net rectangle or polygon, a pin polygon or via, or a fill section — is
refused before signoff. `BLOCKAGES` are counted and not read: they route nothing
and draw nothing.

The result has M1–M4 and V1–V3 in use, 226 instances on 10 masters, 1476 routing
rectangles and 11 labels. The merged GDS is not committed; `integration/.work/` is
regenerated on every run, and the driver proves three things about it before any
check runs:

- **byte-identical**: two independent builds of the same inputs hash the same
  (`a9add237…`, timestamps suppressed);
- **reads back to the DEF**: instances, every rectangle, the labels and the masters'
  own geometry are re-read from the written stream and held to what the DEF says,
  computed with plain arithmetic rather than the transform table the build used;
- **agrees with a second DEF interpreter**: klayout.db's own LEF/DEF reader draws
  the same DEF into the same masters, and the two are XOR-ed per layer, including
  routing layers seen only by the independent reader. All 226
  instance transforms agree. The XOR is empty on M1, M3, M4 and all three via
  layers. The 11 M2 differences are the top-level pins that KLayout draws on a
  separate pin layer. That agreement covers the PDN's via-rule via: both readers
  lay it out from the same parameters.

### The two references

The post-route reference is composed from the DEF itself: the `NETS` connectivity
gives each instance's pins their nets, and `verification/library/A7S_75t_R_LIBRARY.cdl`
gives the subckts, in CDL pin order. The net connected to each top-level `PIN`
uses the port name in the CDL, so renaming an internal DEF net preserves the
external connection. The composer preserves public pin names and gives internal
nets and generated rails distinct names under the LVS reader's case-insensitive
comparison. It rejects inconsistent pin declarations, multiple ports on one net
and public pin names that collide in CDL. 41 instances; `FILLER*` and `TAP` have no
devices and are not instantiated. Every functional master requires a CDL
subcircuit. This is the item-4 reference, and it matches.

The second reference is the same netlist with each instance's VDD pin on the rail
it physically touches, whatever the metal between the rails does. It is a
diagnostic, not the item-4 reference: it matches only when every VDD rail is an
island of its own, so before the straps it matched where the post-route reference
mismatched (the 174 errors of the superseded record), and it mismatches now that
the rails are one grid (174 errors again: 19 nets merged, 13 split). The driver
records both, and the negative controls use the second as a comparison the
unmodified block already fails.

### The supply metal, read from geometry

`streamout.supply_islands` cuts each supply's `SPECIALNETS` wiring into pieces (a
wire segment, a via, or a patch). Same-layer rectangles connect over an area or
a shared edge of positive length. A corner alone leaves two islands. Within a
via, a cut must overlap each adjoining metal pad over positive area before the
pads can form one piece. This check uses geometry alone for both supplies. That
matters because LVS cannot see a split VSS: under `options.finfet_bulk: {nmos:
VSS, pmos: VDD}` — mandatory for this tapless library, per the spec — every nMOS
body is joined to the deck's single synthesized substrate net, a caller assertion
and not drawn metal, reported as a `device.finfet_bulk_tied` warning (12 of them
ride on every comparison in these records). The spec's disclosure rule for that
warning applies to these records as well. For `SIGNOFF_GRID ok`, each supply
must form one island, the two islands must be separate, and the placed VDD
and VSS rail points of every instance, including taps and fillers, must each
land on their own M1 followpin rail.

### History: the two findings of the rail-only route

The route of `20261220T011200Z-klt0.10.0` had M1 rails and nothing above them.
Its record, and the one before it, are kept unchanged.

**Finding 1: one router via landing the DRM forbids (item 3).** Net `_28_`'s
`VIA12` at (2313, 585) nm landed on output `Y` of `_57_` (`OAI21x1_A7S_75t_R`),
flush with the free end of a 54 x 18 nm horizontal bar of that pin. M1 enclosed
the cut by 0 nm at that end and by the via's own 2 nm landing pad above and
below, where DRM Table 3.13.1 `V1.M1.EN.1` asks for 5 and 2 nm on two opposite
sides; the pad's overhang then sat 18 nm from the pin's other M1 strip, under
`M1.S.2`'s 25 nm. A recorded counterfactual moved that via 9 nm inboard: the
enclosure finding went, the notch finding stayed. OpenROAD's own checker passed
the route because the pinned tech LEF's `M2_M1` rule gives a pin via no M1
enclosure. This is the class klayout-tools#9122 records for this deck, as a
deck-versus-flow disagreement; it was fixed in the flow, not waived.

**Finding 2: the VDD grid was open (item 4).** With M1 followpin rails and
nothing above them, the metal held 7 VDD islands and 8 VSS islands against a
post-route netlist with one `VDD` and one `VSS`. Splitting the reference's VDD
exactly as the metal drew it turned `mismatch` into `match`, which isolated the
open grid as the whole of the item-4 mismatch.

### What changed in the flow (issue #368)

- **Straps and via stacks.** After the last placement check, pdngen lays one
  18 nm M3 strap per supply (VDD at x = 2781 nm, VSS at x = 873 nm) and ties
  every rail of its net to it with a stack through M2: V1, an M2 landing, V2,
  15 stacks in all. They come after `check_placement` because that checker
  reports "Blocked layers check failed" for every instance whose extent covers a
  stack, although no cell of this library draws M2 within 27 nm of a rail
  (measured 2026-12-20: 8 flip-flops with the straps before placement, 14
  instances after). pdngen is given `-obstructions M1` because with M2 among the
  obstruction layers it judges every rail position blocked once cells fill the
  rows and reports PDN-0179.
- **The stack's M1 landing is 54 x 18 nm.** pdngen lays each stack's V1 out by
  the `M2_M1` rule, as an 18 x 18 nm M1 rectangle flush with the cut. The
  detailed router then used that via for its own pin landings, flush with pin
  ends, and 80 of 80 landings reported `V1.M1.EN.1` (measured 2026-12-20). The
  flow lengthens the landing along the rail to 54 nm (`ENCLOSURE 18 0 2 0` in
  the DEF via): still inside the 18 nm rail, so it adds no M1 edge, and wider
  than any signal pin of this library is across.
- **Pin access.** Three pins of the library end in a 54 x 18 nm horizontal bar
  crossed by one M2 track (the `Y` of `NAND3x1`, `NOR3x1` and `OAI21x1`), where a
  cut has at most 2 nm of M1 on three sides. The flow blocks a 2 nm M1 sliver at
  each end of every such bar (30 blockages in counter8). The router reaches
  those pins on their other strips. A placement with zero matching bars records
  zero blockages and proceeds to routing. Vertical pin
  strips are never blocked: 38 nm or more tall, they give any cut on them 5 and
  2 nm along their length. `_28_` now reaches `_57_/Y` at (2205, 765) and
  (2295, 1197) nm.
- **Router blockages.** With via stacks on the rails the detailed router writes
  1620 routing blockages of its own into the DEF, 18 x 18 nm on M1 at every M1
  track crossing of every rail: the places a via could land on a rail. They
  first appear with the stacks, carry no geometry, and are outside the stream-out's
  inventory. Their purpose was not pursued here.

### The controls

`negctl_drc_lvs.txt`: both controls CAUGHT, three guards HELD, the diagnosis of
finding 1 NOT-APPLICABLE, each on a scratch copy of the DEF under
`integration/.work/negctl/`.

- **DRC**: a second M3 wire 27 nm from an existing one reports `M3.S.1`, which
  the unmodified DEF does not. The stub is on the same net, so the copy's LVS
  still matches the post-route reference: the control changes geometry only.
- **LVS**: the `D` connections of two flip-flops exchanged between their nets. The
  copy streams to the same GDS bytes and the same DRC, and the post-route
  reference flips from `match` to `mismatch` (9 errors): connectivity only.
- **Guards**: the same swap against the VDD-per-rail reference is refused, because
  the unmodified block already mismatches there — an existing finding establishes
  nothing; an unmodified copy reports nothing the first unmodified copy did not
  (DRC clean, LVS match); a DEF naming an undefined via is refused by the
  stream-out, and a setup error is not a control.

Before writing controls, `--record` reproduces the baseline and compares all
input digests, tool versions, GDS and CDL digests, and the check summaries
including the DRC and LVS deck content hashes with the selected `signoff.json`.
The input inventory includes the signoff workflow and the interpreter and deck
selection helpers. A difference produces a setup failure and leaves the record intact.

The controls' verdicts are decided by `drc_control` and `lvs_control`, the supply
metal by `supply_islands`, and all three are under unit test in
`verification/test_counter8_streamout.py`.

### What the pinned deck does not check

`coverage` in the DRC envelope reports 272 of 272 rule categories checked, none
skipped, and the coverage assertion satisfied. Two limits stay, and a `clean` result
would be subject to both:

- **62 rule ids are unmodeled**, by the deck's own report. 31 of them are on layers
  this block draws: `ACTIVE.AUX.3`, `ACTIVE.LUP.1`, `GATE.AUX.2`, `V0.LIG.AUX.2`,
  `V0.LIG.EN.4`, `V0.LISD.EN.2`, `V0.LISD.EN.3`, `V0.M1.AUX.3`, `V0.S.1`–`V0.S.4`,
  `V1.M2.AUX.2`, `V1.S.1`–`V1.S.4`, `V2.M3.AUX.2`, `V2.S.1`–`V2.S.4`,
  `V3.S.1`–`V3.S.4`, `M4.AUX.4`, `M4.S.3`–`M4.S.5`, `M4.W.4`. The rest are on
  M5–M9 and V4–V9, which it does not draw. The unmodeled BEOL rules are the via
  spacing and enclosure rules that depend on routing-track assignment: no spacing
  rule for `V0` to `V3` is checked, nor `V0.LIG.EN.4`.
- **5 FEOL rules run in isolation only**: `FIN.W.2`, `GATE.S.3`, `NSELECT.W.1`,
  `PSELECT.W.1`, `WELL.W.1`.

klayout-tools#3147, which tracked the via rules, is closed upstream; at this pin
the deck still does not model them. So these two violations say nothing about the
31 unmodeled rules, and a clean result on this block would say nothing about them
either. The deck is the thing under test: a violation here is evidence, and the
absence of one is not proof.

### Scope of the claim

Predictive ASAP7 tool results. No timing-closure claim: no constraint was read and
the Liberty has no arcs. No claim that power is delivered: the LVS envelopes say
what they say about supply connectivity and nothing more. The merged GDS, the
references and the control copies are derived artifacts, regenerated byte for byte
by the driver and the controls and never committed; `integration/records/` is the
committed evidence, append-only, and `klt drc --check` / `klt lvs --check` re-verify
the current record after the driver and controls regenerate the artifacts. To
reproduce the earlier records, use commit `90d5dfde` for the original stream and
`e76b016f` for the corrected rail endpoints.

## The 2026-11-14 refusal recorded by #109 (superseded by the result above)

`run_par.sh` exited **3**: the flow ran and a stage refused. At the time,
`spec/stdcells.md` item 2 — "placement and detailed routing with zero unrouted
nets and zero routing-DRC violations" — was **not** met, no routed DEF and no
merged GDS were committed, because there was no clean route to commit.

What did complete, from the 2026-11-14 `counter8_par.txt` (since replaced by the
clean run above):

| Stage | Result |
|---|---|
| `read_lef` ×2, `read_liberty`, `read_verilog`, `link_design` | 41 instances, 44 nets |
| `initialize_floorplan` | 14 rows × 71 sites, die 4.391 × 4.391 um, core 14.493 um², instances 5.934 um², utilisation 0.409 |
| shipped `tracks.tcl`, `place_pins` | 11 I/O on M2/M3, 148 slots |
| `tapcell` | 28 `TAP_A7S_75t_R` endcaps; **0 interior taps** |
| `pdngen` | M1 `followpins` rails, 0.018 um wide, 0.54 um pitch |
| `global_placement`, `detailed_placement` | legal; `check_placement` clean |
| `clock_tree_synthesis` | **refused** (see below) |
| `filler_placement` | 157 `FILLER4/2/1_A7S_75t_R`; `check_placement` clean after fill |
| `global_route` | completed |
| `detailed_route` | **refused** (see below) |

Two separate refusals. They have nothing to do with each other, and only the
first is the one the issue anticipated.

### 1. `clock_tree_synthesis` refuses, as expected, for want of timing arcs

```
[WARNING CTS-0104] Clock wire resistance/capacitance values are zero.
[ERROR CTS-0111] No max capacitance found for cell BUFx1_A7S_75t_R.
```

This is correct tool behaviour, not a defect. `layout/A7S_75t_R_structural.lib`
is pins, directions, functions and areas; its own header says "No timing, power
or capacitance", and the only timing-adjacent attributes in the file are
`clock : true` on the CLK pins and `clocked_on : "CLK"`. TritonCTS
characterises its buffer through OpenSTA, which needs arcs.

**The flow records the refusal and continues, routing the clock as an ordinary
signal net** (`A7S_CLOCK_AS_SIGNAL yes`). That is a complete answer for this
issue rather than a workaround: spec item 2 asks for placement and detailed
routing with zero unrouted nets and zero routing-DRC violations, and says
nothing about a clock tree. It is **not** the "cells placed in abutted rows"
fallback — nothing in this directory invokes that.

This resolves what `sim/README.md` previously recorded as unverified. OpenROAD's
placement flow *does* accept a library with no timing arcs: `initialize_floorplan`,
`place_pins`, `tapcell`, `pdngen`, `global_placement`, `detailed_placement`,
`check_placement`, `global_route` and `filler_placement` all run on it. CTS is
the one stage that cannot, and `repair_design` / `repair_timing` / any resizer
step is never called — this flow deliberately contains none, both because they
need arcs and because calling one would risk a timing-shaped claim this repo
may not make.

### 2. `detailed_route` refuses because pins of this library are unreachable

```
[ERROR DRT-0073] No access point for _66_/D (DFFHQNx1_A7S_75t_R).
[ERROR DRT-0073] No access point for _67_/D (DFFHQNx1_A7S_75t_R).
[ERROR DRT-0073] No access point for _68_/D (DFFHQNx1_A7S_75t_R).
[ERROR DRT-0073] No access point for _69_/D (DFFHQNx1_A7S_75t_R).
```

**This is a finding about the library, not about timing arcs, and it is the
reason item 2 is unmet.** The `D` pin of `DFFHQNx1_A7S_75t_R` offers the router
no point at which a V1 via can land. Arithmetic on the committed LEF:

- the pin is `RECT 0.252 0.036 0.270 0.095` on M1 — on the M1 vertical track at
  x = 0.261 (tracks at 0.009 + 0.036k), spanning y 0.036–0.095;
- the only M2 row tracks in that span are y = 0.045 and y = 0.081 (interior
  row tracks at 45, 81, 117, 153, 189, 225 nm in `spec/stdcells.md`, "Architecture");
- the cell's own M2 obstruction covers both: `RECT 0.031 0.036 0.959 0.054`
  covers y = 0.045 at that x, and `RECT 0.198 0.072 0.275 0.090` covers
  y = 0.081.

Mirroring does not help: under `MX` the pin maps to y 0.175–0.234 and the
mirrored obstructions cover 0.189 and 0.225 as well, which is why the router
names both `R0` and `MX` instances. The obstruction is honest — these cells
really do route on M2 internally, and `design/write_lef.py:88` emits every M2
shape as `OBS`.

By comparison the shipped `DFFHQNx1_ASAP7_75t_R` gives `D` a full-height M1
stripe (`RECT 0.234 0.027 0.252 0.243` plus nubs) crossing six M2 row tracks.
The shipped library has M2 obstructions too (33 of its 212 macros), but leaves
no pin with every crossing blocked. The difference is pin reach, not internal M2.

Fixing it means changing drawn geometry and regenerating `layout/`, which is
outside this issue. **Tracked in #122**, with the pins a geometric check flags
and the caveat that the check is a lower bound rather than an oracle.
*(Resolved 2026-11-15: the obstruction was not honest after all for these six
pins — the M2 over each blocked crossing was the pin's own net, which
`design/write_lef.py:88` had emitted as `OBS`. Decision 0016 records the
pin-port rule; the clean run above is the evidence.)*

## Why these refusals are evidence: the two controls

A refusal only says something about the library if the thing that produced it
is known to work. Both halves are checked, and both records are committed.

**`negctl_par.sh` checks the driver’s verdicts.** Each of the nine controls
requires exactly one `PAR_VERDICT` line. The unmodified counter must produce
`routed-clean` and exit 0. A Liberty cell renamed
off this library's naming is caught by the cell-name assertion (so spec item
1's check is live, not decorative); a library LEF with `DFFHQNx1` deleted
stops the flow in `read_inputs` — a setup failure, exit 1, one verdict line
naming the stage; a missing tech LEF never reaches the tool; a flow that ends
before its verdict sentinel is a failure, not a pass; a garbage `tracks.tcl`
makes the real flow refuse at `floorplan`, which is terminal
`refused:floorplan`, exit 3 — a stage that ran and refused is a recorded
refusal, not invalid input; a stub flow refusing at `read_inputs` pins
the setup branch to exit 1 with a single verdict line; and the unrouted-net
readout returns a non-empty list on a linked, unrouted design — its proc
spliced in verbatim from the committed flow, the clock input marked CLOCK so
both sigType branches of its filter are exercised — so spec item 2's "zero
unrouted nets" is a measured zero, not a predicate that never fires on this
build. The ninth control maps `comb8` without the three pin-bar masters and
checks that it routes with zero bar-end blockages. All nine pass.

**`flowctl_par.txt` (archived) — the flow can route.** The same committed Tcl,
through the same driver, on `comb8.v` (an 8-bit ripple-carry adder, no flop) synthesised
with `abc` kept off the cells whose pins the router cannot reach. Result:
`PAR_VERDICT routed-clean`, **0 unrouted nets, 0 routing-DRC violations of
OpenROAD's own checker**, 154 fillers placed with `check_placement` clean after
fill, DEF written, exit 0. `comb8.v` is a control, not a deliverable — the
integration design is `sim/counter8.v`, and the control's DEF is written to
scratch and not committed. That result was produced by `flowctl_par.sh` (retired;
available at `782f1e11`) on the library as it stood before the #122 pin-access fix; see
the provenance note above.

So the flow reaches a clean detailed route on this library's cells, with this
tech LEF, on these tracks, with this PDN, and with CTS skipped. The counter's
refusal is about the cells it instantiates.

Independently: a `klt place-and-route` run over the same library also fails at
its route stage with `DRT-0073` (on `OAI21x1_A7S_75t_R/B`, a different pin — its
track approximation differs, see below), from an entirely separate driver and
generated Tcl. Two independent drivers, same class of refusal.

Two things the controls do **not** establish, stated rather than glossed:

- `check_placement` was asked about CORE-class tap and filler macros and did
  not object — every macro in `layout/A7S_75t_R.lef` is plain `CLASS CORE`,
  including `TAP_A7S_75t_R` and `FILLER1/2/4`, and the pre-route and
  post-fill `check_placement` calls pass in `counter8_par.txt` and
  `flowctl_par.txt` alike. That answers the question for this OpenROAD build
  only.
- No `klt drc` or `klt lvs` verdict was claimed for anything here when #109
  closed: the routed DEF had not been merged to GDS. Items 3 and 4 are recorded
  below, "DRC and LVS on the routed block".

## Flow decisions worth knowing

- **The mapped netlist is not committed.** `run_par.sh` re-runs the same Yosys
  mapping `sim/yosys_map_smoke.sh` does (both source `sim/yosys_map_lib.sh`; `negctl_par.sh` copies it into its scratch trees), into its own scratch directory, and
  hashes the result into the log. One command reproduces the chain from
  `sim/counter8.v`, and no derived netlist can drift from the Liberty that
  produced it.
- **Taps: 28 endcaps, 0 interior taps.** `spec/stdcells.md`'s tap rule is the
  shipped flow's 25 um pitch, and this core is 3.83 um wide, so no interior tap
  is due. The shipped `tapcells.tcl` passes one master as both tapcell and
  endcap; this library has one such macro, so the row ends carry
  `TAP_A7S_75t_R`. `TAP` cells are placed, as item 1 of the issue's criteria
  asks, but not because the 25 um rule fired.
- **The PDN is M1 rails, M3 straps and via stacks through M2.** The shipped
  `pdngen.tcl` lays `followpins` on M1 *and* M2, but this library's `VDD`/`VSS`
  pins are drawn on M1 alone — 44 M1 VDD/VSS ports (112 rects) across the library
  and no M2 power geometry — so an M2 stripe would have nothing to follow. Rail
  width 0.018 um and pitch 0.54 um are the shipped values, and they match
  `spec/stdcells.md`'s "Power rails" row. Until issue #368 the rails stood alone,
  which met item 2 and left item 4's grid open; the straps and stacks that close
  it are described under "What changed in the flow".
- **Signal routing is M2–M4.** M1 carries the row rails. Consistent with item
  3's "M1–M4 expected to be in use".
- **Fillers go in before routing.** Nothing is inserted after placement in
  this flow — CTS is skipped and no resizer step is ever called — so there are
  no sites to keep free, and placing them before routing means the row fill is
  part of the record on the refusal branch too. The power straps and the pin-access
  blockages follow the fillers' placement check and precede routing. The control confirms the order
  is harmless: the archived `flowctl_par.txt` (`782f1e11`) routes clean with
  its 154 fillers already placed.
- **`repair_antennas` is never called.** This library ships no antenna-diode
  cell; all 22 macros are plain `CLASS CORE` and none is `ANTENNACELL`.
- **Inputs arrive through a generated prelude, not the environment.** This
  OpenROAD build clears its environment before Tcl starts — `::env` carries
  `HOME` and `PATH` but nothing the caller exports — so `run_par.sh` writes a
  short scratch prelude that sets `::A7S(...)` and sources the committed flow.
- **The record is `.txt`, not `.log`.** `.gitignore` ignores `*.log`; the
  committed records in `sim/` are `.txt` and these follow that.
- **`layout/` holds 22 cell GDS files**, one per LEF macro — glob
  `layout/*.gds` rather than relying on a count.

## Why the flow is hand-written, and what `klt place-and-route` actually does

`klt place-and-route` **can** be pointed at this library, and the issue's
curation was wrong to say otherwise. A `klt-pdk.json` descriptor at the root of
a plain tree maps `views.<lib>.{cell_lef, tech_lef}` and
`liberty.<lib>.<corner>` explicitly (klayout-tools #3782, #4087), and
`request.library` supplies `cts_buffer`, `power_pins`, `route_layers`,
`antenna_diode: null`, `tapcell` and `filler` for a library with no built-in
table (#4086, #4127, #4274). Checked here: a descriptor declaring `A7S_75t_R`
with this repo's LEF and structural Liberty resolves through
`klt pdk find --pdk asap7 --pdk-root <tree>` as `layout: "descriptor"`.
klayout-tools #4826 asked for exactly the capability the curation wanted filed
and was closed `NOT_PLANNED` because it already ships — **so no issue was filed
for that gap**, and this flow is not hand-written because klt cannot resolve
the library.

It is hand-written because of two gaps that *were* reproduced here, both now
filed generically with this repo's design detail kept out of them:

- **klayout-tools #5671** — `request.floorplan.tracks` accepts only one entry
  per layer, but a 7.5-track row's M2 grid is seven `make_tracks` calls on M2
  at the same pitch and different offsets. The shipped `tracks.tcl` cannot be
  expressed, and a one-entry approximation moves M2 tracks off the grid the
  PDK's own APR scripts assume. (This flow `source`s the pinned `tracks.tcl`
  directly and hashes it, so it has no such problem.)
- **klayout-tools #5672** — `request.constraints.clock_period_ns` is mandatory
  to reach `place` or beyond, and CTS cannot be opted out of. Against a Liberty
  with no arcs, a period is an arbitrary number that cannot be met, missed or
  checked, and this repo may not publish an unfounded timing figure at all.

The rejected alternatives, one line each: staging a synthetic PDK-shaped
overlay tree (an invented install layout the record would then depend on — the
`klt-pdk.json` descriptor is the supported form of this, and it is what was
tested above); and OpenROAD-flow-scripts (pulls in an unpinned platform config
and buries which inputs a result came from).

## One scope question, recorded and not acted on

Issue #109's Out of Scope says invoking the abutted-rows fallback "needs a
decision record", while `spec/stdcells.md` line 216 already states it as
ratified text ("The fallback is cells placed in abutted rows with items 3 and 4
only"). Either reading leaves it out of scope here, so nothing in this
directory invokes it and `spec/stdcells.md` is untouched. For the follow-up:
**this run would not land on that fallback.** The fallback is about accepting a
design that is placed but not routed because routing is not achievable; what
#122 describes is a library defect with a fix in `design/`, and the archived
`flowctl_par.txt` (`782f1e11`) shows this flow routing these cells clean once
the unreachable pins are avoided.
The question to settle is whether the fallback needs a decision record to
invoke, not whether this run invokes it.

## Scan counter (issue #411)

A second integration design, the counter8 with its eight `DFFHQNx1` registers
replaced by `SDFHQNx1` in one scan chain; the plain counter above is untouched.

- **How the registers were replaced.** `scan_replace.py` takes the Yosys-mapped
  counter8 netlist (the plain mapping of `sim/yosys_map_lib.sh`, cells 1-18,
  byte-identical to the plain counter's: sha256 `f4f29cfd...ac5f`) and replaces
  every `DFFHQNx1_A7S_75t_R` one for one by `SDFHQNx1_A7S_75t_R` with the same
  CLK, D and QN nets. It reads each register's bit index from the netlist (the
  inverter whose A is its QN and whose Y is `q[i]`) and wires the chain in bit
  order: stage k's SI is stage k-1's QN net (the chain inverts at every stage,
  Q being QN), stage 0's SI is the new input `si`, every SE is the new input
  `se`, and the new output `so` is stage 7's QN net. With SE = 0 the netlist is
  the plain counter. `run_scan_par.sh` builds it and places and routes it with
  `run_par.sh` through `A7S_NETLIST` / `A7S_EXTRA_CELLS=SDFHQNx1`: the flow is
  `par_counter8.tcl`, unchanged, and the cell-name assertion is widened by that
  one name and nothing else.
- **Netlist.** `sim/scan_shift.sh` (record `sim/scan_shift.txt`): at SE = 0 the
  scan netlist equals the RTL over the 1500-cycle `counter8_tb` stimulus; at
  SE = 1 the pattern `1010_0110` shifted in through `si` comes back from `so`
  (eight inversions cancel), checked every cycle against a reference chain; a
  copy with the chain cut at stage 4 (`--break-stage 4`) fails the shift.
- **Place and route.** `counter8_scan_par.txt`: 41 instances linked,
  `PAR_VERDICT routed-clean`, **zero unrouted nets and zero routing-DRC
  violations** (OpenROAD 26Q3-1510-g6cb3f2b704, the same inputs as the plain
  counter's run; CTS refuses as documented above and the clock is routed as a
  signal). DEF `counter8_scan_mapped_routed.def` (deterministic: the same
  sha256 on a re-run), `counter8_scan_mapped_route_drc.rpt` (empty).
- **Streamout, DRC, LVS.** `counter8_scan_drc_lvs.txt` (`run_drc_lvs.py` with
  `A7S_DEF` / `A7S_STEM`, klt 0.10.0 the CI pin, record
  `records/20261228T040956Z-klt0.10.0/`): the stream is byte-identical over two
  builds and reads back; `klt drc` **clean** (0 violations, 272 rule categories
  observed); `klt lvs` **match**, 382 devices, 182 nets, 15 pins, against the
  post-route reference composed from the DEF; the per-rail-VDD reference
  mismatches as in the plain counter's record, which shows the check is live;
  one isolated grid per supply reaching all 275 placed instances. 275 instances
  on 10 masters (8 `SDFHQNx1`). `SIGNOFF_VERDICT clean`, `SIGNOFF_EXIT 0`.

**Changed inputs.** Regenerating the LEF, the Liberty and the library stream
for the new cell changes the input hashes the plain counter's records cite
(`layout/A7S_75t_R.lef`, `layout/A7S_75t_R_structural.lib`,
`verification/library/A7S_75t_R_LIBRARY.cdl`). The plain counter's routed DEF
was not re-taken: its mapped netlist is byte-identical with the new Liberty
(sha256 `f4f29cfd...ac5f`), so the committed `counter8_routed.def` and the
`klt drc` / `klt lvs` envelopes of `records/20261220T035722Z-klt0.10.0/` stand
as the record of that run; `klt --check` on them exits 4 as it always does
outside the run (the streamed `.work` GDS and CDL they cite are derived and
never committed), and the LEF and library-CDL hashes they record are those of
the run, not of this tree. The scan counter's records cite the LEF as this cell's branch first wrote it
(`95d88a7f…`), before it was merged with the threshold variants of #410; the
merge added variant MACROs only, and the counter maps to none. The per-cell regression record
of the new cell is `verification/records/20261228T0410Z-klt0.10.15.dev36/`
(host klt 0.10.15.dev36, 272 rule categories, the same deck content hash
`82a03bff...dd9f` as the 0.10.0 records).
