# Routed counter8 DRC and LVS at klt 0.10.0

The stream-out interpreter and the klt CLI both used the KLayout 0.30.14
Python module. The DRC deck ran with the system KLayout 0.30.12 binary.
The GDS and both CDL references reproduced their previous SHA-256 digests.

| Predictive ASAP7 check | Recorded result |
|---|---|
| DRC | Two unwaived violations, `V1.M1.EN.1` and `M1.S.2`, at the via on net `_28_`. |
| Post-route LVS | 174 errors with seven layout VDD islands against one reference VDD. |
| Split-VDD diagnostic | Match across 302 devices and 146 nets. |

Both negative controls were caught. All 12 baseline and control envelopes
passed their respective `klt --check` calls. The rule analysis and upstream
references are in the [detailed findings](../20261220T000644Z-klt0.10.0/findings.md).
