# Superseded drive-cell regression

This run reused verdicts after an interruption. The two runs agree on all DRC
and LVS verdicts. Layout hashes differ in 25 pair-case reports and 15 control
reports. [Uninterrupted replacement run](../20261228T031754Z-klt0.10.0/summary.md)

The [summary](summary.md), [run manifest](manifest.json), [merged DRC](merged/drc.json)
and [library LVS](library/lvs.json) are directly readable. The archive holds
all 1,784 files from the 34 cell directories and the controls directory at
their original paths. Their bytes match the files at commit `d51c0c32`.
[Archive](raw-reports.tar.gz) · [Per-file SHA-256 checksums](raw-reports.sha256)

To inspect the raw reports, run from the repository root. The last command
checks every extracted file.

```sh
record="$PWD/verification/records/20261228T004715Z-klt0.10.0"
reports=$(mktemp -d)
tar -xzf "$record/raw-reports.tar.gz" -C "$reports"
(cd "$reports" && sha256sum --check --quiet "$record/raw-reports.sha256")
```

To replay the 726 DRC and 127 LVS envelopes against the checkout's inputs,
run `python3 verification/run_regression.py --verify "$record"` from the
repository root. The verifier checks the archive before replay. Inputs that
have changed since this superseded run can report drift.
