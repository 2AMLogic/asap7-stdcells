# verification

Per-cell DRC and LVS regression harness. Every cell this library draws goes
through it, and the records it writes are the evidence behind any DRC or LVS
claim. ASAP7 is a predictive PDK: everything here is a tool result against a
model. Nothing is fabricated, measured or manufacturable.

The harness is proven on a handful of shipped `asap7sc7p5t` RVT cells (the
reference and comparison set; their geometry is not copied into this repo) plus
deliberately broken negative controls. Cells drawn in this repo (`source:
drawn`) get more: abutment cases, scripted grid checks and a reproducibility
check (see "Drawn cells").

## Cold start

Needs Python 3.9+ and `klt` (klayout-tools) on `PATH`. From a fresh clone:

```
python3 verification/run_regression.py --fetch-pdk
```

`--fetch-pdk` downloads the pinned lambdapdk tarball, refuses it unless its
SHA-256 matches `cells.json`, and copies out only the two pinned files into
`verification/.pdk/` (gitignored). Later runs need no flag:

```
python3 verification/run_regression.py
```

The run exits 0 only if every cell passes (or is a documented known gap) and every
negative control is caught (or is a documented deck gap, `KNOWN-GAP`, see "Control
kinds"). Exit 1 is a cell or control failure; exit 2 is
a setup problem (no `klt`, PDK missing or off its pin, record dir exists).
Each run writes a new `verification/records/<record-id>/` and never overwrites
one. Re-check a committed record with
`python3 verification/run_regression.py --verify verification/records/<record-id>`:
it re-checks every `drc`/`lvs` envelope with `klt --check` (exit 0 only when all
match; see "Re-checking a record"). Self-check of the harness itself, no `klt`
or PDK needed: `python3 verification/test_run_regression.py`. All self-tests
(`verification/**/test_*.py`) run as one gate: `python3
verification/run_selftests.py` (`pnpm run check:ci`) — it uses klt's
interpreter for the GDS-reading suites, stays red if `klt` is absent, reports
every unittest-skipped check in its summary, and goes red when a suite's
checks all skip (a skipped check is not a run one).

## LEF view

`layout/A7S_75t_R.lef` (all 22 macros) is generated from the committed GDS by
`design/write_lef.py` (run under klt's interpreter with `-I`, byte-reproducible;
sha256 recorded in `verification/lef/openroad-read-lef.log`). The SITE
`asap7sc7p5t` is defined in the LEF because the pinned tech LEF has none.
`verification/check_lef.py` parses the LEF itself and checks, per cell, SIZE
against the GDS boundary, the 54 nm width and 270 nm height, the pin set against
the GDS labels, pin M1 (and M2) against the drawn GDS, the 36 nm track grid, an
M2-row-track V1 crossing per signal pin clear of the M2 obstruction (decision
0016), and the power rails; `verification/test_check_lef.py` holds one negative
control per check. `run_regression.py` regenerates the LEF and runs the checker on every
full run, so a boundary change fails until the LEF is regenerated. OpenROAD read
check: `verification/lef/read_lef.sh <asap7_tech.lef>` (tech LEF from the pinned
lambdapdk v0.2.17, sha256 `830a0328...b021d2`); the committed log records the
OpenROAD version and no errors. Tool results against a predictive PDK only.

## What a run does

- For each shipped cell, the pinned klt 0.10.0 selects the named `top` from
  the multi-top GDS for DRC. Where the cell has a CDL entry, `klt lvs` selects that name
  in both the same GDS and the pinned CDL. The standalone envelopes record the
  hash of the shipped GDS. The filler abutment cases also place their named
  cells directly from that stream.
- Per-cell DRC uses klt's packaged ASAP7 deck with `--expect-rule-categories`
  set to the deck's declared count. LVS uses `layout.deck: asap7`.
- LVS passes `options.finfet_bulk = {nmos: VSS, pmos: VDD}`. The shipped cells
  draw no taps, so this is a disclosed comparison-side assumption; klt echoes it
  as `device.finfet_bulk_tied` warnings, which the summary quotes under "LVS
  category_counts".
- Per-cell LVS adds `options.anchor_top_level_pins = true` on clean references
  and controls. Each clean match must report anchoring enabled and a positive
  anchored-pin count. For a drawn cell the harness checks that the reported
  anchor list contains every CDL port except the supply pins `VDD` and `VSS`.
- Negative controls (`cells.json` `controls`), both made at run time:
  - `drc-m1-spacing`: an M1 bar 1 nm from an existing stripe on a copy of INVx1.
    Must report `violations` with `M1.S.2` among `rule_counts`.
  - `lvs-wrong-nfin`: INVx1 against a CDL copy with the NMOS fin count +1. Must
    report `mismatch`.
  A control that is not flagged fails the run, unless it carries a `known_drc_gap`
  that applies to this deck (see "Control kinds").
- A record names a host location by reference, never by path. Before a klt
  payload is saved, the harness rewrites the host paths it carries
  (`record_paths`): klt's own `env_provenance.scrub_payload`, run under klt's
  interpreter, replaces the directory klt is installed in (the deck's) with
  `<klt-install>` and the directory of the recorded `environment.klayout_binary`
  with `<klayout-bin>` (operator ruling on issue #110, 2026-12-06); then any
  string under the checkout becomes a repo-relative path. No other field is
  touched. The tags are the lint's own template placeholders, so a record taken
  under any install passes the signoff evidence lint, whose two `--allow-prefix`
  entries (the tool venv, `/opt/pdk`) stay for the older records and never
  cover the checkout prefix. A tagged deck still re-verifies: `klt drc --check`
  resolves it by `provenance.deck.name` and content hash when the recorded path
  does not exist, and reports drift under any other deck.
- Records replaced by a later run are listed in `records/SUPERSEDED.txt`. They
  stay byte-for-byte in the tree and are skipped only by the evidence lint.
- Writes the klt request and JSON envelope for each step, `manifest.json` and
  `summary.md`. The summary quotes `power_connectivity.status` and the DRC
  `coverage` fields `layers_in_stream_without_rules`, `rules_skipped` and
  `deck_scope` verbatim from the envelopes. It does not paraphrase them.

## Drawn cells

A `cells.json` entry with `"source": "drawn"` names repo-relative `gds`, `cdl`
and `script` paths (the script is `design/draw_<CELL>.py`). A device-free drawn
cell (fill, tap) sets `"cdl": null` with an `lvs_na` reason, as the shipped ones
do; it gets no CDL hash and its LVS reads `n/a`. A drawn cell may also carry the
`abutment_verdict` of decision 0007 (`FILLER1_A7S_75t_R`, one pitch wide), in
which case its abutment cases run once, with the neighbour named there. For each
one the run:

- checks the committed GDS in place (no copy) with `klt drc` and `klt lvs`;
- re-runs the script to a scratch file and compares `sha256` with the committed
  GDS (`reproducible`); a mismatch fails the run;
- records the `sha256` of GDS, CDL and script in the manifest;
- runs the abutment cases of `spec/stdcells.md` "DRC acceptance" that need only
  this cell and its own `INVx1` as neighbour, each with its own klt envelope under
  `<record>/<cell>/cases/<case-id>/drc.json`: `case1-row` (cell between two
  `INVx1`), and `case3-<R0|MX|MY|R180>-<inv|self>-<above|below>`, two stacked
  rows sharing a rail with the cell in each orientation, the other row holding
  `INVx1` in the mirrored orientation (`inv`) or the same cell mirrored
  (`self`), above or below;
- runs case 2 (`case2-pairs`): the cell as the left cell A of every ordered pair
  (A, B) for all 29 RVT library cells B, as one row per B, `INVx1 | A | B | INVx1`, rows set
  off by an empty row, in one stream and one `klt drc` request per A. The 29
  streams together are the 841 ordered pairs; a violation is attributed to its
  pair from the marker box (`observed.violating_rows`). Case 4 (`case4-ends`):
  rows `TAP | cell | TAP`, `TAP | cell` and `cell | TAP` in one stream;
- runs the scripted grid and boundary checks (case 5, `case5-grid/checks.json`):
  boundary is one rectangle at the origin, 270 nm tall, width a multiple of
  54 nm; fins 7 nm tall with centres on y = 13.5 + 27k; gates 20 nm wide with
  centres on x = 27 + 54k; labelled M1 pins 18 nm wide on the 36 nm track grid,
  rails 18 nm centred on a cell edge. On the same GDS, `case5-grid/drc.json`
  records a separate deck run with `fin_y_origin_nm=10` (lower fin edge) and
  `gate_x_origin_nm=17` (left gate edge). At the 0.10.0 pin this request
  expects 274 categories. Case 5 passes when the scripted checks pass and
  neither `FIN.GRID.1` nor `GATE.GRID.1` fires. The per-cell acceptance
  request uses the 272 default categories.

After the cells, a run with no `--only` builds one top cell `LIBRARY_CASES` that
holds cases 1-4 of every RVT library cell, each case set off by an empty row, and runs one `klt drc` request on it: `<record>/merged/drc.json`,
the library-wide envelope for T1 item 3. `klt drc` has no grid or batch mode, so
the merged result comes from one request. The manifest and summary
carry its `coverage.layers_in_stream_without_rules`, `coverage.rules_skipped` and
`coverage.deck_scope` verbatim, and the rows of any violation.

LVS controls and library LVS (T1 item 4). For every drawn cell that has a CDL,
the `lvs_each_drawn` control expands to four `lvs_fault` controls, each a CDL
copy derived from the cell's own CDL (never hand-edited), compared against the
committed GDS:

- `nfin+1`, `nfin-1`: the fin count of the first NMOS card (first PMOS card in
  `TIEHIx1`, which has no NMOS) changed by one. Caught only if klt reports a
  `device.property` error on `nfin`; the layout and reference values are
  recorded.
- `netswap` exchanges gate and source on the first MOS card where they differ.
  Any error-severity mismatch catches this wiring fault.
- `pinswap` exchanges the first two signal pins in declaration order on every
  MOS card. For a one-device tie cell it exchanges drain and gate. The
  `.SUBCKT` line keeps the original ports. Only a `mismatch` with a
  `hints.rejected` error naming one of the exchanged pins in
  `details.anchored_top_level_pin` counts as CAUGHT.
  The record lists the rejected pins. See
  [decision 0017](../spec/decisions/0017-per-cell-lvs-pin-anchoring.md).

A control that matches fails the run. Beside them, per drawn cell with a CDL the
run keeps the `klt extract --deck asap7` netlist (`<cell>/extract.spice`,
`extract.json`) and compares its per-device `nfin` with the CDL exactly (the
`nfin-reconcile` result). Fill and tap cells (`structure` in `cells.json`) get
a structural check: zero extracted devices and the expected layer set.
`verification/nfin-reconciliation.md` holds the by-hand reading of the first
cell of each kind.

A full run also builds `verification/library/A7S_75t_R_LIBRARY.gds` (every drawn
cell in one row, `VDD`/`VSS` labelled on the top cell) and
`A7S_75t_R_LIBRARY.cdl` (each cell's `.SUBCKT` plus a top that instantiates each
once) and runs `klt lvs` on them as `<record>/library/lvs.json`. The compare is
hierarchical: each cell's extracted circuit against its `.SUBCKT`, with
`finfet_bulk` applied per circuit (2AMLogic/klayout-tools#4514, in the pinned
klt). Neither side is flattened. A library LVS envelope is the evidence cited
for item 4; the manifest names which record's. In a hierarchical compare klt's
`body_verification` inspects only the top circuit, which draws no device, so it
reads `unchecked` and no `device.body_unverified` warning is emitted
(2AMLogic/klayout-tools#12083). That is a check not made, not a pass.
The two files are derived and regenerated on every full run; a diff there means
a cell changed. The GDS is written with `gds2_write_timestamps = False`
(the same deterministic options as the cell draw scripts), so its bytes are
stable across runs and KLayout's write timestamp cannot manufacture a diff:
the file is committed, and `--verify` re-checks it like any committed input.

## Threshold variants (issue #410)

A drawn cell with `threshold` (`LVT` or `SLVT`) and `variant_of` is a threshold
twin of another drawn cell: the same geometry with the PDK's threshold marker
(LVT 98/0, SLVT 97/0) over the boundary rectangle (`design/a7s_common.py`,
`vt_marker`). Ten are drawn: `INVx1`, `NAND2x1`, `NOR2x1`, `DFFHQNx1` and `TAP`
as `_A7S_75t_LVT` and `_A7S_75t_SLVT`. The run treats one like any drawn cell
for everything per-cell (redraw, DRC, LVS with pin anchoring, the abutment
cases 1 and 3 beside the RVT `INVx1`, case 5) and keeps it out of the library's
pair cases, merged stream and library streams: no synthesis maps to a variant,
so the 22-cell library evidence is unchanged. Two things are specific to it:

- `nfin-reconcile` also requires the extracted device classes to be exactly
  `nmos_<vt>`/`pmos_<vt>`: the marker is what klt's extractor reads
  (`FinFETFlavour`), so a variant that extracts as RVT fails the run.
- `lvs_each_drawn` expands over the variants too, under ids that carry the
  threshold (`lvs-nfin+1-INVx1_LVT`).

`threshold_rows` in `cells.json` are rows mixing thresholds that must be clean.
One `klt drc` per row is recorded under `<record>/threshold-rows/<id>/` with
the marker geometry beside it (`klt_helper.py vt`): `observed.markers.markers`, the
merged marker polygons of each VT layer, so a same-threshold seam shows as one
polygon spanning both cells; `observed.markers.least_enclosure`, how those merged
boundaries meet the deck's enclosure rules, measured on the placed stream by the
deck's own enclosing metric (`projection`, Table 3.7.1): the least enclosure of
every ACTIVE the marker covers, sideways (`<VT>.ACTIVE.EN.1`, 46 nm) and at the
ends (`.EN.2`, 27 nm), and the least extension past every gate it passes
(`<VT>.GATE.EX.1`/`.2`, 7 nm); and `observed.markers.overlaps`, the area each pair of VT
layers shares, which `VT.AUX.2` forbids. `mixed-threshold-row` is RVT `INVx1` |
LVT `TAP` | LVT `INVx1` | LVT `INVx1` | SLVT `INVx1` | SLVT `TAP` | RVT `INVx1`:
same-threshold seams at x 270, 432 and 756 nm, different-threshold boundaries at
x 162, 594 and 864 nm; its LVT polygon spans x 162..594 and its SLVT polygon
x 594..864 nm, each at 46 nm and 27 nm of its ACTIVE (the clean cell is drawn on
both limits) and 17 and 18 nm past its outermost gates, sharing 0 nm^2.
`verification/test_threshold_variants.py` (klt's interpreter) checks the same
figures from the committed GDS. `--only` runs a row when any of its cells was
selected.

Control kinds for the threshold rules (`cells.json` `controls`):

- `drc_cut_box`: like `drc_inject_box`, but `cut_box_dbu` is removed from
  `layer` on a copy of `base_cell`. A threshold rule's clean case is a marker
  that must enclose ACTIVE (46 nm sideways, 27 nm vertically) or pass a gate
  (7 nm), and the broken case is that marker trimmed, which no added shape
  makes without tripping other layers' rules. Each of `LVT` and `SLVT` has
  `active-side-enclosure` (8 nm off the right edge),
  `active-end-enclosure` (8 nm off the top), `gate-side-extension` and
  `gate-end-extension` (the `drawn-nselect-gate-*` boxes on the twin) and
  `height` (a 40 nm island, `drc_inject_box`); `vt-overlap` draws an SLVT
  marker over the LVT inverter. With `drawn-lvt-width` and `drawn-slvt-width`
  that is every `LVT.*`, `SLVT.*` and `VT.AUX.2` rule of the deck.
- `lvs_threshold`: `base_cell`'s layout against the CDL of `reference_cell`,
  the same cell at another threshold. Caught only by a `mismatch` with an
  error-severity `device.class` entry; the classes on both sides are recorded.
- `drc_row_cut_box`: a copy of `base_cell` with `cut_box_dbu` removed from
  `layer` is extracted under the name `<base_cell>_CUT` and placed at
  `position` of the threshold row `row` in place of the intact cell. Caught
  when `expect_rule` fires there and is absent from the recorded clean row.

## Re-checking a record

`--verify` walks a committed record's `drc.json`/`lvs.json` envelopes and runs
`klt drc|lvs --check` on each: klt re-hashes the input files each envelope
names and compares them with what was recorded. Every derived input an
envelope names is regenerated first, from the committed sources, with the same
constructors that produced the record — the `.work/` streams (`place`, cell
extraction, control injections, the fault-CDL copies) and the library GDS and
CDL — so their bytes reproduce exactly and the recorded hashes match again.
The pinned `.pdk/` members are re-fetched from the tarball pin when missing or
off their sha256. A committed input (a `layout/*.gds`, a `design/*.cdl`) is
never rewritten: its drift is the signal the re-check exists to catch. Each
output line names the envelopes whose inputs were regenerated
(`[regen ...]`), so a pass is never silent about what was rebuilt.

Records from before the switch to named DRC tops still refer to per-cell GDS
copies under `.work/`. For those records, `--verify` regenerates the copies
and uses the extracted filler to rebuild its abutment inputs.

The [superseded drive-cell record](records/20261228T004715Z-klt0.10.0/README.md)
stores its per-cell and control reports in a checksummed archive. Pass the
record directory to `--verify` as usual. It expands the reports in scratch
and checks each member against the checksum manifest before replaying them.

Exit 0 means every envelope in the record re-checked `ok`. Exit 1 means at
least one drifted — a changed cell, a moved deck, a mutated reference — and is
the expected result on records committed before the deterministic library GDS
(their recorded hashes embed KLayout write timestamps); records are
append-only, so they are stated drifted rather than rewritten. Exit 2 is a
setup problem (an envelope names a derived path this harness cannot
regenerate). Regenerating the derived inputs roughly doubles the runtime of
the check loop: a full record is ~10-15 minutes sequential, and that is the
documented cost of a re-check that covers every envelope rather than 7% of
one. The negative controls for the re-check itself are in
`verification/test_run_regression.py` (a mutated committed GDS and a
re-derived-from-changed-source reference must both fail it) and were run
against a real record; the transcript is committed beside it
(`verify-transcript.md`).

Control kinds: `drc_inject_box` (a box added on a layer; the named
`expect_rule` must fire and must not fire on the clean cell), `lvs_nfin` (CDL
copy with the NMOS fin count changed), `grid_offset` (every shape of one layer
moved in a scratch GDS). The gate and fin controls shift the respective layer
by 1 nm. Each requires its scripted check (`GATE.X` or `FIN.Y`) and matching
deck rule (`GATE.GRID.1` or `FIN.GRID.1`) to flag that same stream.
A `drc_inject_box` control names
its boxes as `box_dbu` (one), `boxes_dbu` (several on `layer`) or `shapes_dbu`
(several `{"layer", "boxes"}` groups, for a rule that needs two layers at
once: a via and the metal that encloses it, which no drawn cell has above
M1). `cells.json` `spec_rule_families`
lists the rule-id families `spec/stdcells.md` requires a control for; a family
in which no CAUGHT control fires any rule fails the run, and the summary table
"Negative-control coverage per rule family" names it. `expect_rule` is the only
rule id a control pins; any other id in a CAUGHT control's `rule_counts` still
counts as exercised but is reported separately as incidentally exercised
(`drawn_rules_exercised_incidentally`: fired by a CAUGHT control on a drawn
cell but pinned by no CAUGHT control's `expect_rule` on any cell), since
nothing keeps such a rule covered.
A DRC box control (`drc_inject_box`, `drc_abutted`) may carry `known_drc_gap`
`{rule, since_klt, issue}`: the control stays in the set before the deck
implements its rule. It is recorded `KNOWN-GAP`, and the run does not fail on
it, only when the entry's `rule` is the control's own `expect_rule`, `issue`
names the tracker, the running klt is older than `since_klt` (the first
release whose deck declares the rule; a `.devN` pre-release of that release
counts as older) and the deck's declared rule list lacks the rule. The
control still runs and its envelope is kept: the deck's silence is recorded,
not assumed. `KNOWN-GAP` is not a catch, and it exercises nothing. A deck
that declares the rule must flag the control; a klt at or past `since_klt`
whose deck still lacks the rule, a tool error, a rule that fires on the clean
cell, or an entry without its issue all leave the control `MISSED`, so a
renamed or dropped rule cannot hide behind the entry.
`drawn-v1-m1-enclosure` (`V1.M1.EN.1`, since klt `0.10.0`) is the first such
control: under klt `0.9.0` the rule was a declared gap of the deck
(2AMLogic/klayout-tools#3147) and the control read `KNOWN-GAP`; under the CI
pin `0.10.0` the deck declares it and the control is `CAUGHT`.
The summary lists every deck rule id
no control on a drawn cell fires as **unexercised**: a clean result says nothing
about those.

Re-draw a cell by hand: `"$(head -1 "$(command -v klt)" | cut -c3-)" -I
design/draw_INVx1_A7S_75t_R.py`.

## ERC supply structure (T1 item 11)

`erc/build_erc_structure.py` reads the same `library_cells()` entries in
`cells.json` as the item 2 library stream. The checked top `ERC_STRUCTURE`
instantiates all 29 drawn RVT members from their current `layout/` GDS files,
including DHLx1, DFFHQNx1, SDFHQNx1, all six x2/x4 cells, fillers and TAP.
The ten threshold variants and six shipped references are outside this roster.

The builder places each non-tap once, widest first in the shorter row, breaking
width ties in library order. A TAP at each end brings each row to 132 sites.
The upper row is mirrored (MX) so the rows share VDD and form one n-well.
An M2 strap over the left taps connects the outer VSS rails through two V1s.
This exercises both substrate regions of the two-row structure. Item 4's
library LVS still uses its own single row and pairs VDD and VSS in
`net_correspondence`. Item 11 cites both reports with their respective GDS hashes.

Run from the repository root with the `klt` version pinned in
`verification/requirements-klt.txt` on PATH.

```sh
python3 verification/erc/run_erc.py --check  # verify without rewriting evidence
python3 verification/erc/run_erc.py          # regenerate all four inputs and reports
```

`--check` rebuilds each GDS in scratch, compares the bytes and runs
`klt erc --check --rerun` on its report. Both modes grade the supply checks
and controls. CI runs `erc/test_erc.py` through `verification/run_selftests.py`.
It checks the two tops' instance rosters, runs `--check` and proves that
shortening the scan flop's M1 rail by one DBU in a copy fails verification
even with the saved GDS and report intact. After a layout change, update
the ERC citation in `manifests/asap7-stdcells.json` using
`provenance.input.content_hash` from the new report, refresh affected attestations
and [regenerate signoff](../README.md#how-to-reproduce).

Under klt 0.10.0, `erc/erc.json` reports `erc_status: clean` with one matched
island each for VDD and VSS. The tool checked both ties and looked for shorts
through metal and substrate. It skipped no ERC checks. Antenna
`status: not_checked` (exit 4 on the clean structure) is separate.
ASAP7 has no antenna limit table here, so
`--omit-antenna-tables` drops the ungraded per-gate tables. Each control
fires only the indicated rule.

| Control | Defect | Finding |
|---|---|---|
| `control-no-tap` | Replace every TAP with FILLER2 | `erc.missing_tie` for one n-well and two substrate regions |
| `control-rail-short` | Bridge VSS and VDD on M1 | `erc.supply_short` via metal |
| `control-vss-cut` | Remove the upper V1 of the strap | `erc.unconnected_net` on VSS (two islands) |

### Substrate model and limits

- [Decision 0008](../spec/decisions/0008-tap-well-geometry-and-logic-cell-conventions.md) connects each TAP's
  NSELECT-marked ACTIVE inside WELL to VDD and PSELECT-marked ACTIVE outside
  WELL to VSS. `erc_spec.json` derives the substrate tie regions as the layout
  extent minus WELL (`checked_by_well_assertion`). It checks each region for a
  drawn tap connected through LISD.
- The structure draws no substrate isolation and uses one VSS domain.
  `cells.json` assigns all NMOS bulks to VSS and PMOS bulks to VDD in
  `lvs_options.finfet_bulk`. On that basis `common_native_substrate: true`
  models a shared native body for the substrate short check. The pinned ASAP7
  deck cannot identify isolation islands. Signoff reports continuity checked
  **by assertion**. In the no-tap control alone, that check is inapplicable
  because there are no tap sites to join.
- The supply path covers LIG/LISD, V0, M1, V1 and M2. GATE contacts LIG
  by direct overlap, modeled as a via on LIG. With `provenance.deck: null`,
  `layers_in_stream_without_declaration` lists FIN (2/0), GCUT (10/0),
  SDT (88/0) and BOUNDARY (100/0).
- M1 also carries signals, so the supplies do not own entire conductor roles.
  The island counts cover labelled conductors. `supply_unlabelled_islands: {}`
  means unlabelled fragments were unmeasured. This predictive-PDK result
  covers this placement only and makes no IR-drop or electromigration claim.

## Pins

| What | Value |
|---|---|
| PDK | lambdapdk v0.2.17 (`siliconcompiler/lambdapdk`), carrying ASAP7 PDK Release 1p7, DRM `asap7_drm_201207a.pdf`; BSD-3-Clause, Arizona State University |
| Tarball SHA-256 | `ac7e950c4d0394a829658b6e219fea4a4b0c61a998183d5520f8b9e38c6efff2` |
| Library GDS | `asap7sc7p5t_28_R.gds.gz`, `75a7f40e6fa06fcb3d38c4e4a14db2ab715dc6bf382c58e9252ed5f4526777a6` |
| Reference CDL | `asap7sc7p5t_28_R.cdl`, `3e3e2548fb8f571c2e373dcbf565ecb0288e6433e803fbf06561cb16b70caf53` |
| `klt` | the version each record states (`manifest.json`, `klt_version`); the committed record was run with `0.7.1.dev1765+gb61f753d0369`, KLayout (pip) `0.30.12` |
| DRC deck | klt's packaged `asap7.drc`; its content hash is in each DRC envelope (`provenance.deck.content_hash`) |

The pin is ratified by `spec/decisions/0001-pdk-pin.md` (issue #2). It is the
pin klayout-tools gates its ASAP7 deck and LVS corpus on. Older records keep
the pin they were run with.

## Adding a cell

1. Add an entry to `cells.json` `cells`: `name` (the GDS and CDL cell name),
   `source` (`shipped` or `drawn`), `gds` and `cdl` (keys under `pdk.files` for
   a shipped cell; repo-relative paths for a drawn cell, plus its `script`).
2. A cell with no devices or no CDL entry sets `"cdl": null` and `lvs_na` with
   the reason.
3. Run the harness. A new cell that fails is a failure, not something to wave
   through. Only a klt error that is tracked as a tool gap may be listed under
   `known_drc_gap` (with the issue); if that cell later produces a verdict, the
   run fails with `UNEXPECTED-*` so the entry gets removed.
4. Commit the new `records/<record-id>/` directory.

## Known gaps in klayout-tools

Filed or found by this harness (tool gaps, not design findings):

- 2AMLogic/klayout-tools#3811: the ASAP7 deck aborts (KLayout assertion or
  SIGSEGV) on a layout with LIG shapes but no gate/active geometry. TAPCELL
  therefore had no DRC verdict and was recorded `KNOWN-GAP`; on klt
  0.8.1.dev604 it produces one, so the `known_drc_gap` entry is gone and the
  harness reports TAPCELL's own verdict. The issue is closed, and FILLERxp5 no longer aborts on current klt: it reports five
  width and gate-spacing rules when checked standalone, and is clean when
  abutted (`spec/decisions/0005-filler-drc-classification.md`;
  2AMLogic/klayout-tools#4029). Its harness verdict is its abutment cases,
  with the standalone result kept beside it
  (`spec/decisions/0007-filler-abutment-verdict.md`).
- 2AMLogic/klayout-tools#3812: the DRC `coverage` block is empty
  (`unchecked_rules`, `rules_skipped`, `deck_scope` are `[]`) although the deck
  documents unimplemented rules, so a clean cell reads as full coverage. The
  summary quotes the empty fields as they are; do not read them as complete
  coverage.
- 2AMLogic/klayout-tools#3789 (existing): no CLI way to locate the packaged
  deck; the runner asks klt's own interpreter for `DECK_PATH`.

A clean DRC or LVS result on shipped cells is evidence, not proof the deck is
right. The controls show two rules can fire; they do not show the others can.
