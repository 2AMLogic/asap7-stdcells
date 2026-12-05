# layout

Generated GDS, one file per cell (`<CELL>.gds`), written by the matching
`design/draw_<CELL>.py`. Do not edit by hand: change the script, regenerate, and
run `python3 verification/run_regression.py` so a new record covers the change.
The harness checks that re-running the script gives the same bytes.

Cells so far: `INVx1`, `BUFx1`, `NAND2x1`, `NOR2x1`, `AND2x1`, `OR2x1`,
`AOI21x1`, `OAI21x1`, `FILLER1`, `FILLER2`, `FILLER4`, `TAP` (all
`_A7S_75t_R`), the 12-cell fallback set, plus `NAND3x1`, `NOR3x1`, `AOI22x1`,
`OAI22x1`, `TIEHIx1`, `TIELOx1`, `XOR2x1`, `XNOR2x1`, `DHLx1` and `DFFHQNx1` (#36, all 22 target cells). Predictive-PDK layout only; never
fabricated.

## DRC record (T1 item 3)

All five acceptance cases of `spec/stdcells.md` run for every drawn cell:
`verification/records/20261029T012553Z-klt0.8.1.dev670_g680c6f4a7518/`
(klt `0.8.1.dev670+g680c6f4a7518`, KLayout 0.30.12, deck
`sha256:14f146f02cd731de3e0b59452eadfdab9c2c947724a219a1002a31b5e0f12d13`,
267 rule categories). Predictive-PDK tool results only.

- Cases 1, 2 (all 484 ordered pairs), 3, 4 and 5 are clean for all 22 cells.
- The case 4 finding on `FILLER1_A7S_75t_R` (`NSELECT.W.1` / `PSELECT.W.1`, three
  hits each, in `TAP | FILLER1 | TAP`, `TAP | FILLER1` and `FILLER1 | TAP`) is
  resolved by decision 0010: `FILLER1` is drawn without NSELECT and PSELECT
  (operator ruling, option (a)). `TAP`, the other cells and `spec/stdcells.md`
  are unchanged and no waiver was issued. The record that showed the finding,
  `verification/records/20261028T181104Z-klt0.8.1.dev604_g4f345a577997/`, is kept
  and listed in `verification/records/SUPERSEDED.txt`.
- **Record currency (2026-12-05, #333, decision 0014).** `AOI21x1`, `OAI21x1`,
  `NOR2x1`, `DHLx1` and `DFFHQNx1` changed: 17 M1 stripe ends gained a 2 nm
  end-cap for `V1.M1.EN.1`, a rule the deck first checks in klt `0.10.0`. No
  record under `verification/records/` covers their committed bytes: a record
  taken under klt `0.10.0` does not pass CI's evidence lint from this fleet's
  install paths, the question issue #110 holds open. Items 3 and 4 therefore
  still cite records taken on the earlier bytes of these five cells. Measured
  under klt `0.10.0` (deck `sha256:82a03bff...`, 272 rule categories), run in the
  #333 worktree and not committed: the five cells and every case of theirs are
  clean, `case2-pairs` is clean for all 22 cells, the merged stream is
  `status: clean`, and library LVS is `match`.
- The library-wide envelope `merged/drc.json` (one `klt drc` request on one stream
  with cases 1-4 of every cell, 924 cases) has `status: clean`, `violation_count`
  0, `coverage_assertion` 267 expected and 267 observed. It is the item 3
  evidence. Its input stream is the scratch `verification/.work/LIBRARY_CASES.gds`
  (not committed); the manifest pins it by content hash
  `sha256:54ed8000e771ea0d3e49bfe256eb4655b9410a1a002b33d88db17aa1974ee133`.
- Coverage fields of that envelope, quoted: `coverage.layers_in_stream_without_rules`
  `[]`, `coverage.rules_skipped` `[]`, `coverage.deck_scope` `[]`. The envelope also
  reports 67 `unmodeled_rules` (DRM rules the deck does not implement) and 5
  `isolation_only_rules` (`FIN.W.2`, `GATE.S.3`, `NSELECT.W.1`, `PSELECT.W.1`,
  `WELL.W.1`), as it states them. A clean result says nothing about those.
- Negative controls: every family the spec lists (`WELL`, `FIN`, `GATE`, `ACTIVE`,
  `GCUT`, `NSELECT`/`PSELECT`/`SLVT`/`LVT`, `SDT`, `LISD`, `LIG`, `V0`, `M1`-`M3`,
  `V1`-`V3`) has at least one CAUGHT control. 210 deck rules still have none that
  fires them and are listed as unexercised in the record's `summary.md`.
- `klt signoff` (pinned `klayout-tools==0.9.0`) grades item 3 `met` on that
  envelope. Item 2 is attested with `klt signoff --attest 2` on the committed library
  stream `verification/library/A7S_75t_R_LIBRARY.gds` (all 22 drawn cells), plus the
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
- Item 4 now cites the library `lvs.json` of the new record, whose layout stream
  is the regenerated library GDS.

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

Library form (T1 item 4): `verification/library/A7S_75t_R_LIBRARY.gds` holds
all 22 cells in one row against `A7S_75t_R_LIBRARY.cdl`; `library/lvs.json` in
the same record is `match` over 120 devices and 98 nets, with the same two
`finfet_bulk` warnings (60 devices per polarity) and two `topology.flattened`
warnings (both sides are flattened, see `verification/README.md`).
Predictive-PDK tool results only.
