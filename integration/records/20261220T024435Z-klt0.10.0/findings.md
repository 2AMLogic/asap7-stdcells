# Routed counter8 DRC and LVS at klt 0.10.0

First record on the strapped PDN of issue #368. The stream-out interpreter and
the klt CLI both used the KLayout 0.30.14 Python module; the DRC deck ran with
the system KLayout 0.30.12 binary. The DEF is `37ae4282…`, the merged GDS
`a9add237…`, and the route was `PAR_VERDICT routed-clean` (0 unrouted nets, 0
router DRC violations).

| Predictive ASAP7 check | Recorded result |
|---|---|
| DRC | `clean`: 0 violations of 272 rule categories. |
| Post-route LVS | `match` across 302 devices, 140 nets and 12 pins: spec item 4. |
| VDD-split-per-rail diagnostic | 174 errors: 19 nets merged, 13 split, where the rail-only route matched. |
| Supply metal (`SPECIALNETS` geometry) | VDD one island over 29 pieces, VSS one island over 33 pieces, both on M1, M2, M3, V1 and V2; no two pieces of different supplies touch. |

Nothing is waived. The two findings of `20261220T011200Z-klt0.10.0` — the
`V1.M1.EN.1` and `M1.S.2` via landing on net `_28_`, and the open VDD grid —
were removed from the geometry by the flow changes described in
`integration/README.md` ("What changed in the flow"), not excused:

- one 18 nm M3 strap per supply, with a via stack through M2 at each of the 15
  rails, closes each supply into one grid; its M1 landing is lengthened to
  54 x 18 nm so the router does not adopt the stack's via for pin access;
- a 2 nm M1 blockage at each end of the 30 horizontal 18 nm pin bars keeps
  vias off the ends where DRM Table 3.13.1 `V1.M1.EN.1` cannot be met.

The DEF also carries 1620 M1 routing blockages the detailed router writes at
the M1-track crossings of the rails; they draw nothing and are outside the
stream-out's inventory.

Both negative controls were caught against the post-route reference, and all
three guards held: the same swap is refused against the VDD-per-rail reference,
which the unmodified block already mismatches. The via-inboard diagnosis of the
earlier records is not applicable, since the baseline reports no `V1.M1.EN.1`.
All 9 baseline and control envelopes passed `klt --check`, and the record
linted clean. The rule analysis and upstream references for the earlier
findings are in the [detailed findings](../20261220T000644Z-klt0.10.0/findings.md).
