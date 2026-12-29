# layout

Generated GDS, one file per cell (`<CELL>.gds`), written by the matching
`design/draw_<CELL>.py`. Do not edit by hand: change the script, regenerate, and
run `python3 verification/run_regression.py` so a new record covers the change.
The harness checks that re-running the script gives the same bytes.

Cells so far: `INVx1`, `BUFx1`, `NAND2x1`, `NOR2x1`, `AND2x1`, `OR2x1`,
`AOI21x1`, `OAI21x1`, `FILLER1`, `FILLER2`, `FILLER4`, `TAP` (all
`_A7S_75t_R`), the 12-cell fallback set, plus `NAND3x1`, `NOR3x1`, `AOI22x1`,
`OAI22x1`, `TIEHIx1`, `TIELOx1`, `XOR2x1`, `XNOR2x1`, `DHLx1` and `DFFHQNx1` (#36, all 22 target cells), plus the scan flip-flop (#411), six RVT drive cells (#409, decision 0019) and ten
threshold variants of issue #410 (`INVx1`, `NAND2x1`, `NOR2x1`, `DFFHQNx1` and
`TAP` as `_A7S_75t_LVT` and `_A7S_75t_SLVT`: the RVT cell under an LVT 98/0 or
SLVT 97/0 marker, nothing else changed). Predictive-PDK layout only; never
fabricated.

## DRC record (T1 item 3)

All five acceptance cases of `spec/stdcells.md` run for every drawn cell:
`verification/records/20261207T125736Z-klt0.10.0/`
(klt `0.10.0`, the released build CI pins, KLayout module 0.30.14, deck
`sha256:82a03bffe81e6335038cf687333983dde090d4c262f72bc64d4dde7345dddd9f`,
272 rule categories). Predictive-PDK tool results only.

- Cases 1, 2 (all 484 ordered pairs), 3, 4 and 5 are clean for all 22 cells.
- The case 4 finding on `FILLER1_A7S_75t_R` (`NSELECT.W.1` / `PSELECT.W.1`, three
  hits each, in `TAP | FILLER1 | TAP`, `TAP | FILLER1` and `FILLER1 | TAP`) is
  resolved by decision 0010: `FILLER1` is drawn without NSELECT and PSELECT
  (operator ruling, option (a)). `TAP`, the other cells and `spec/stdcells.md`
  are unchanged and no waiver was issued. The record that showed the finding,
  `verification/records/20261028T181104Z-klt0.8.1.dev604_g4f345a577997/`, is kept
  and listed in `verification/records/SUPERSEDED.txt`.
- **Record currency (2026-12-07, #110).** The record is taken under the
  released, CI-pinned klt `0.10.0` on the committed bytes of every cell,
  including the five decision 0014 changed (`AOI21x1`, `OAI21x1`, `NOR2x1`,
  `DHLx1`, `DFFHQNx1`: 17 M1 stripe ends with a 2 nm end-cap for `V1.M1.EN.1`).
  That deck checks `V1.M1.EN.1` for the first time: the five cells and every
  case of theirs are clean, and the control `drawn-v1-m1-enclosure` is `CAUGHT`.
  No cell, case or control has a verdict different from the 2026-11-16 record.
  The two records items 3, 4 and 11 cited before are listed in
  `verification/records/SUPERSEDED.txt`.
- **Record of 2026-12-28 (#409, the x2/x4 drive cells).**
  `verification/records/20261228T031754Z-klt0.10.0/` is taken under the same klt
  `0.10.0` and deck on the 28 drawn cells: the 22 of the core set and the six
  drive variants `INVx2`, `INVx4`, `BUFx2`, `BUFx4`, `NAND2x2`, `NOR2x2`
  (decision 0019). All five cases are clean for every cell, 28 x 28 = 784 ordered
  pairs; the merged stream holds 1344 cases in 3136 rows and is `clean` with
  272 of 272 rule categories observed (stream sha256
  `de2f2cdd62cebefac5d4cebc3eb719902b35a0ebe338f6f1061ca9f54e6ecd57`); the library LVS
  is `match` over 140 devices and 116 nets. Every new cell: DRC clean, LVS `match` with its signal
  pins anchored, `klt extract` fin counts equal to its CDL, the four
  `lvs_each_drawn` controls CAUGHT, and one geometry-breaking control
  (`drawn-<cell>-m1-width`, `M1.W.1`) that fires only on the broken copy. Rule ids
  fired by controls: 139 against 137 in the 2026-12-25 record; the two additions
  are `FIN.GRID.1` and `GATE.GRID.1`, fired by the deck-opt-in grid controls that
  #377 added after that record was taken, deliberately and not by the new cells
  (whose controls fire `M1.W.1` and incidentally `M1.S.4`/`M1.S.5`, all already
  fired). 135 rule ids remain unexercised, the same set. 210 controls, all CAUGHT.
  This run records the drive cells before integration with the scan and
  threshold variants. The earlier run reused verdicts after an interruption and is listed in `verification/records/SUPERSEDED.txt`.
- **Combined RVT library (2026-12-28).** Items 3, 4 and 11 cite the
  [merged DRC](../verification/records/20261228T1915Z-combined-klt0.10.0/merged/drc.json)
  and [library LVS](../verification/records/20261228T1915Z-combined-klt0.10.0/library/lvs.json).
  All 841 ordered pairs of the 29 RVT cells are represented in the 1,421
  merged cases (3,306 rows). DRC reports zero violations. LVS matches 168
  devices, 132 nets and two pins.
- In the 2026-12-07 record, the library-wide envelope `merged/drc.json` (one `klt drc` request on one stream
  with cases 1-4 of every cell, 924 cases) has `status: clean`, `violation_count`
  0, `coverage_assertion` 272 expected and 272 observed. Its input stream is the scratch `verification/.work/LIBRARY_CASES.gds`
  (not committed), then pinned by content hash
  `sha256:20f279594b19723952aa9b58544fa473959d3fb04375756612cc32a8342f6b2b`.
- Coverage fields of that envelope, quoted: `coverage.layers_in_stream_without_rules`
  `[]`, `coverage.rules_skipped` `[]`, `coverage.deck_scope` `[]`. The envelope also
  reports 62 `unmodeled_rules` (DRM rules the deck does not implement) and 5
  `isolation_only_rules` (`FIN.W.2`, `GATE.S.3`, `NSELECT.W.1`, `PSELECT.W.1`,
  `WELL.W.1`), as it states them. A clean result says nothing about those.
- Negative controls: every family the spec lists (`WELL`, `FIN`, `GATE`, `ACTIVE`,
  `GCUT`, `NSELECT`/`PSELECT`/`SLVT`/`LVT`, `SDT`, `LISD`, `LIG`, `V0`, `M1`-`M3`,
  `V1`-`V3`) has at least one CAUGHT control. 199 deck rules still have none that
  fires them in the 2026-12-07 record and are listed in its `summary.md`.
- `klt signoff` (pinned `klayout-tools==0.10.0`) grades item 3 `met` on that
  envelope. Item 2 is attested with `klt signoff --attest 2` on the committed library
  stream `verification/library/A7S_75t_R_LIBRARY.gds` (all 29 RVT cells), plus the
  inventory check `design/check_gds_fresh.py`, which redraws every `layout/<CELL>.gds`
  from its script and compares bytes. The check needs an interpreter that can
  `import klayout.db` under `-I`: it resolves one before the redraw loop
  (`sys.executable` when it qualifies, else the interpreter on klt's shebang)
  and spawns each redraw with `-I`, so `PYTHONPATH` and the user site directory
  never reach a redraw. If klayout is installed only with `pip install --user`,
  bare `python3 -I` cannot see it and the klt fallback carries the redraws; if
  no qualifying interpreter exists at all, the check prints one error naming
  the remedy (run it from a venv that has klayout:
  `python3 -m venv /tmp/v && /tmp/v/bin/pip install klayout && PATH=/tmp/v/bin:$PATH python3 -I design/check_gds_fresh.py`)
  instead of a `DRAWFAIL` per cell. `--attest 2` takes one stream, so it attests the
  library stream, not each cell. The grader reports item 2 `met`.

## LVS and the `finfet_bulk` warnings

Per-cell LVS (record `verification/records/20261028T210000Z-klt0.8.1.dev604_g4f345a577997`) compares each drawn cell with its CDL
through `klt lvs` with `layout.deck: asap7` and `options.finfet_bulk:
{nmos: VSS, pmos: VDD}`. The option is needed because the cells draw no taps
(`spec/stdcells.md`, "LVS acceptance"), so the extracted bulk nets are
floating (`vsubs` on the NMOS side, an anonymous net on the PMOS side). klt
joins them to `VSS` and `VDD` before comparing and says so with a
`device.finfet_bulk_tied` warning, one per polarity. The bulk connection is a
caller assertion, not geometry read from the layout. These warnings are
recorded, not suppressed; the status of every cell below is `match`, with
`power_connectivity.status: unchecked` (klt only runs that check for a
gate-level-verilog reference).

| Cell | NMOS tied to `VSS` | PMOS tied to `VDD` |
|---|---|---|
| AND2x1_A7S_75t_R | 3 | 3 |
| AOI21x1_A7S_75t_R | 3 | 3 |
| AOI22x1_A7S_75t_R | 4 | 4 |
| BUFx1_A7S_75t_R | 2 | 2 |
| DFFHQNx1_A7S_75t_R | 9 | 9 |
| DHLx1_A7S_75t_R | 5 | 5 |
| INVx1_A7S_75t_R | 1 | 1 |
| NAND2x1_A7S_75t_R | 2 | 2 |
| NAND3x1_A7S_75t_R | 3 | 3 |
| NOR2x1_A7S_75t_R | 2 | 2 |
| NOR3x1_A7S_75t_R | 3 | 3 |
| OAI21x1_A7S_75t_R | 3 | 3 |
| OAI22x1_A7S_75t_R | 4 | 4 |
| OR2x1_A7S_75t_R | 3 | 3 |
| TIEHIx1_A7S_75t_R | 0 | 1 |
| TIELOx1_A7S_75t_R | 1 | 0 |
| XNOR2x1_A7S_75t_R | 6 | 6 |
| XOR2x1_A7S_75t_R | 6 | 6 |

In the 22-cell core record, the library stream held one row against
`A7S_75t_R_LIBRARY.cdl`. Its `library/lvs.json` matched 120 devices and 98 nets, with the same two
`finfet_bulk` warnings (60 devices per polarity) and two `topology.flattened`
warnings (both sides are flattened, see `verification/README.md`).
Predictive-PDK tool results only.
