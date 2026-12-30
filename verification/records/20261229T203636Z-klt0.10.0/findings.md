# Library LVS without flattening, merged tree (2026-12-29, issue #424)

klt 0.10.0 (the CI pin). Predictive-PDK tool results only.

Re-take of `../20261229T192349Z-klt0.10.0/` after merging `main`, which added
the x2 and x4 drive cells (#409) to the library stream and CDL. It holds the
library LVS alone, taken through `run_regression.py`'s own `run_library`: no
per-cell, control, abutment, merged-stream or LEF result.

- `library/lvs.json`: `match`, 0 errors, 168 devices, with `flatten_layout` and
  `flatten_reference` both false. The 48 `device.finfet_bulk_tied` warnings are
  per master and polarity.
- `body_verification.status` is `unchecked` (klayout-tools#12083). The check
  was not made; this is not a pass.
