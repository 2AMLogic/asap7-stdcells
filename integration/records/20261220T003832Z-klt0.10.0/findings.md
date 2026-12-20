# Routed counter8 DRC and LVS at klt 0.10.0

| Check | Result on the predictive ASAP7 model |
|---|---|
| DRC | Two violations, `V1.M1.EN.1` and `M1.S.2`, at the via landing on net `_28_`. |
| Post-route LVS | 174 errors. The layout contains seven VDD islands and the reference connects VDD as one net. |
| Split-VDD diagnostic | Match across 302 devices, 146 nets and 12 pins. |

The merged GDS and both CDL references have the same SHA-256 digests as the
previous record. Both negative controls were caught and all three guards held.
The deck hashes and unwaived findings reproduce the previous run. Its
rule-by-rule analysis, DRM citations and upstream issue references apply here.
[Detailed findings](../20261220T000644Z-klt0.10.0/findings.md)

The baseline and controls were each launched twice concurrently. In each pair,
one process acquired the checkout lock and wrote the evidence. Its peer
reported a busy workspace and exited 1. The completed baseline exited 3 for
the findings above, and the controls exited 0.
