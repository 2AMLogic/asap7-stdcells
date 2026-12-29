# Combined RVT library signoff

The [full-run manifest](full-regression/manifest.json) and [summary](full-regression/summary.md)
are the outputs of one uninterrupted run of the pinned regression on 45 cells
(39 drawn and six shipped). All 260 negative controls were caught. The run
included the mixed-threshold row, 841 ordered RVT neighbour pairs and the LEF
reproduction check. Reproduce the full set of raw reports from the repository
root with `python3 verification/run_regression.py --fetch-pdk`.

The full run used a scratch copy of the sources. KLayout Tools classified
its input paths as external. The two signoff requests were also run in the
Git worktree so their envelopes carry repository-relative paths for replay.
Their input hashes and verdicts agree with the full-run manifest. The
[merged DRC](merged/drc.json) reports zero violations in 1,421 cases on
3,306 rows. The [library LVS](library/lvs.json) matches all 168 devices,
132 nets and two supply pins.

This directory retains the two signoff requests and their replayable envelopes,
plus the full-run manifest and summary. To recheck the signoff inputs:

```sh
python3 verification/run_regression.py --verify verification/records/20261228T1915Z-combined-klt0.10.0
```
