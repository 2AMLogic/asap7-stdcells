# Routed counter8 supply coverage and signoff

The pinned ASAP7 run reproduced the routed DEF (`37ae4282…`) and merged GDS (`a9add237…`) from the first strapped route. OpenROAD reported zero unrouted nets and zero routing violations. The packaged DRC deck reported zero violations across 272 rule categories. Ordinary LVS matched all 302 devices, 140 nets and 12 pins. [Baseline manifest](signoff.json)

The geometric check located both VDD and VSS rails at all 226 placed instances, including fillers and taps. All seven VDD rails belong to one island, all eight VSS rails belong to another, and the two islands have no shared metal. Within each via the cut overlaps its adjoining pads. The read-back checks passed and the independent LEF/DEF reader found zero unexplained differences. [Signoff transcript](../../counter8_drc_lvs.txt)

Removing the VSS rail at y = 810 nm and its three stack entries from a scratch copy left seven VSS rails in one island. DRC still reported clean and ordinary LVS still matched under the declared `finfet_bulk` policy. The geometric check identified the missing VSS rail at `FILLER_1_2`, reported `SIGNOFF_GRID open`, and exited 3.

Both recorded negative controls were caught. The spacing mutation produced one `M3.S.1` violation and retained the LVS match. Swapping the two D connections produced nine LVS errors and preserved GDS and DRC. All three guards held, all nine baseline and control envelopes reverified, and provenance lint passed. These results use the predictive ASAP7 model. [Control transcript](../../negctl_drc_lvs.txt)
