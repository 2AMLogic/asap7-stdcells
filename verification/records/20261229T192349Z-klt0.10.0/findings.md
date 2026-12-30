# Library LVS without flattening (2026-12-29, issue #424)

klt 0.10.0 (the CI pin), which contains the fix for klayout-tools#4514.
Predictive-PDK tool results only.

This record holds the library LVS alone, taken through `run_regression.py`'s
own `run_library`. It has no per-cell, control, abutment, merged-stream or LEF
result: neither flatten option ever reached those checks.

- `library/lvs.json`: `match`, 0 errors, with `flatten_layout` and
  `flatten_reference` both false. The 36 `device.finfet_bulk_tied` warnings are
  per master and polarity.
- `body_verification.status` is `unchecked`: klt inspects only the top circuit,
  which draws no device, so no `device.body_unverified` warning is emitted
  (klayout-tools#12083). The check was not made; this is not a pass.
