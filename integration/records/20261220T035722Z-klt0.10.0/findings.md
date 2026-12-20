# Routed counter8 via-name resolution and signoff

The stream-out now resolves both bare and explicit via placements by their complete declared names. Duplicating the VDD stack's M1 via at (2797, 3780) with an extra `via` prefix in its name causes stream-out to exit 1 before writing GDS. Renaming the DEF via and every placement to `pg_v1` reproduces the original GDS byte for byte, and the independent LEF/DEF reader agrees with the renamed stream. Both regressions ran under klt 0.10.0.

The pinned signoff rerun reproduced the routed DEF digest (`37ae4282…`) and GDS digest (`a9add237…`). The packaged DRC deck reported zero violations across 272 rule categories, and ordinary LVS matched all 302 devices, 140 nets and 12 pins. Each supply's row rails form a connected island reaching all 226 placed instances, with zero VDD/VSS contacts. All read-back checks and the independent-reader comparison passed. [Baseline manifest](signoff.json)

Both negative controls were caught, including the spacing mutation (`M3.S.1` x1, LVS match) and swapped connections (9 LVS errors, GDS and DRC preserved). The three guards held, all nine baseline and control envelopes reverified, and envelope provenance lint passed. These are tool results against the predictive ASAP7 model. [Control summary](controls/summary.json)
