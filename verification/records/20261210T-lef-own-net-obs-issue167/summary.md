# LEF own-net M1 closure (issue #167), 2026-12-10

Writer change: `design/write_lef.py` `net_closure()` returns both halves of the
net fixpoint; `macro()` claims both (decision 0016, amendment). All figures are
tool results against the predictive ASAP7 PDK; no silicon, no measurement.

| Check | Result |
|---|---|
| own-net-in-OBS, before (`own_net_obs_before.txt`, HEAD writer) | 20 cases, all M1, 0 on VDD/VSS |
| own-net-in-OBS, after (`own_net_obs_after.txt`) | 0 cases |
| `check_lef.py`, 22 cells (`check_lef.txt`) | PASS |
| `test_check_lef.py` (`test_check_lef.txt`) | All 20 passed at `9384f157` after [#354](https://github.com/2AMLogic/asap7-stdcells/pull/354) corrected the neighbour-port fixture. The transcript includes the earlier 19-of-20 run on the `8564cd1a` base. |
| [OpenROAD LEF read](../../lef/openroad-read-lef.log) (tech LEF sha256 830a0328...) | PASS, 22 library cells |
| `integration/run_par.sh` | `PAR_VERDICT routed-clean` |
| `integration/pin_access.sh` | PASS, 56 pins across 18 masters |
| `negctl_par.sh`, `flowctl_par.sh` | PASS |
| two LEF regenerations | byte-identical |

LEF sha256 `a2ecfddb17d161880f531471467538c62644f46cbebc6117cbc72c1af82d2148`
(was `ffafce2e...`). `measure_own_net_obs.py` applies the writer's closure rules
to GDS geometry and intersects the result with the writer's OBS. The after
count is a consistency check, not independent verification: the writer now
subtracts that same closure when building M1 OBS. `check_lef.py` checks the
emitted LEF independently, and the OpenROAD runs verify routing.
Run the measurement with klt's interpreter:
`python -I measure_own_net_obs.py <dir with write_lef.py> <layout dir>`.
`flowctl_par.txt` was re-run (verdict unchanged) but not re-recorded.
