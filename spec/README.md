# spec

- [`stdcells.md`](stdcells.md) — the ratified specification: architecture,
  cell list, DRC and LVS acceptance, views, integration design.
- [`bringup.md`](bringup.md) — ASAP7 bring-up under `klt`: PDK pin, commands,
  smoke results, deck coverage gaps, upstream issues. Append-only evidence.
- [`decisions/`](decisions/) — decision records, one numbered file each:

  | Record | Subject |
  |---|---|
  | [`0001`](decisions/0001-pdk-pin.md) | pin ASAP7 to lambdapdk v0.2.17 |
  | [`0002`](decisions/0002-characterization-bsimcmg.md) | characterization: BSIM-CMG runs, Liberty is stretch |
  | [`0003`](decisions/0003-drawing-method.md) | drawing method: scripted geometry on the fin and gate grid |
  | [`0004`](decisions/0004-deck-drm-disagreement.md) | routing a deck-versus-DRM disagreement |
  | [`0005`](decisions/0005-filler-drc-classification.md) | classifying the FILLERxp5 DRC hits |
  | [`0006`](decisions/0006-cell-edge-treatment.md) | cell-edge treatment (dummy gate and gate cut at the boundaries) |
  | [`0007`](decisions/0007-filler-abutment-verdict.md) | the FILLERxp5 verdict is its abutment cases |
  | [`0008`](decisions/0008-tap-well-geometry-and-logic-cell-conventions.md) | well-tap geometry and the shared fallback logic-cell conventions |
  | [`0009`](decisions/0009-xor-latch-and-flop-layout-conventions.md) | layout conventions of the XOR, latch and flip-flop cells |
  | [`0010`](decisions/0010-filler1-without-implants.md) | FILLER1 is drawn without NSELECT and PSELECT |
  | [`0011`](decisions/0011-pvt-corner-set-and-margin-budget.md) | PVT corner set and the item-5 timing-margin budget |
  | [`0012`](decisions/0012-sequential-corner-sweep-and-setup-hold-budget.md) | sequential corner sweep and the setup/hold margin budget |
  | [`0013`](decisions/0013-drop-vendored-design-evidence-tiers.md) | drop the vendored design-evidence tiers checklist (operator ruling 2026-11-23) |
  | [`0014`](decisions/0014-v1-end-caps-on-m1-stripe-ends.md) | a stripe that carries a V1 at its end runs past the via (V1.M1.EN.1) |
  | [`0015`](decisions/0015-nand2x1-series-stack-drive-convention.md) | NAND2x1 keeps three fins on the series stack; drive difference from shipped recorded (operator ruling 2026-11-23) |
  | [`0016`](decisions/0016-lef-signal-pin-access-point.md) | every signal pin keeps an M2-row-track via crossing in the LEF (a pin's own-net M2 is port geometry, not obstruction) |
  | [`0017`](decisions/0017-per-cell-lvs-pin-anchoring.md) | anchor top-level pin names in per-cell LVS and check a swapped pair on every drawn CDL |
  | [`0018`](decisions/0018-scan-flip-flop-corner-sweep-and-budgets.md) | scan flip-flop corner sweep and per-pin budgets |
  | [`0019`](decisions/0019-x2-x4-drive-variants-folded-fingers.md) | sizing and placement of the x2/x4 drive cells |

Spec changes go through a new decision record; nothing here is relaxed to make
a result pass.
