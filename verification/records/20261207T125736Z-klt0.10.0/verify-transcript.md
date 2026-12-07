# `--verify` transcript (issue #110)

Every claim below is a tool run against the record in this directory, under the
released klt `0.10.0` that took it (`--klt <klt 0.10.0>`, never the host klt;
`KLT_PYTHON` set to that install's interpreter). This record is the first whose
DRC envelopes carry the deck and the klayout binary as tags instead of host
paths (`<klt-install>/klayout_tools/decks/asap7.drc`, `<klayout-bin>/klayout`;
`run_regression.record_paths`), so the question these runs answer is whether a
tagged envelope still re-checks, and whether that re-check can fail.

## Positive: every envelope re-checks `ok`, exit 0

`verification/.work` was removed first, so every derived input was regenerated
from committed sources rather than left over from the run.

```
$ python3 verification/run_regression.py --verify verification/records/20261207T125736Z-klt0.10.0 --klt <klt 0.10.0>
...
$ echo $?
0
```

Full output: `verify-positive.log`: **586 `ok` lines, 0 `DRIFT`, 545 `regen`
lines, exit 0** (6 min 50 s). Every envelope whose input is derived carries a
`[regen <path>]` annotation naming what `verify()` rebuilt for it; the
committed inputs (`layout/*.gds`, `design/*.cdl`) are never rewritten, and
`git status` stays clean for them afterwards.

A direct `klt drc --check` on one envelope names the two checks that pass:

```
$ klt drc --check verification/records/20261207T125736Z-klt0.10.0/INVx1_A7S_75t_R/drc.json
report: verification/records/20261207T125736Z-klt0.10.0/INVx1_A7S_75t_R/drc.json
status: match
  [OK] provenance.input.content_hash
  [OK] provenance.deck.content_hash
```

The deck check passes although the recorded `deck` is a tag: klt resolves the
deck by `provenance.deck.name` (`asap7.drc`, its own packaged script) and
compares that file's content hash with the recorded
`sha256:82a03bffe81e6335038cf687333983dde090d4c262f72bc64d4dde7345dddd9f`.
The same `klt drc --check` also reports `status: match` under a different
install of klt on the worker (its host klt, a `0.10.1.dev` build under another
install prefix, whose packaged `asap7.drc` hashes to the same `82a03bff...`).

## Negative control 1: a changed input hash must fail

One hex digit of `provenance.input.content_hash` was flipped in a scratch copy
of `INVx1_A7S_75t_R/drc.json` (its input is the committed
`layout/INVx1_A7S_75t_R.gds`, which nothing regenerates):

```
$ python3 verification/run_regression.py --verify verification/.work/negctl-input-hash --klt <klt 0.10.0>
DRIFT verification/.work/negctl-input-hash/drc.json
$ echo $?
1
```

Full output: `verify-negctl-input-hash.log`.

## Negative control 2: a changed deck hash must fail

One hex digit of `provenance.deck.content_hash` was flipped in a second scratch
copy of the same envelope. This is the control for the tag: if `--check` had
stopped looking at the deck because its recorded path no longer exists on the
host, this copy would pass.

```
$ python3 verification/run_regression.py --verify verification/.work/negctl-deck-hash --klt <klt 0.10.0>
DRIFT verification/.work/negctl-deck-hash/drc.json
$ echo $?
1

$ klt drc --check verification/.work/negctl-deck-hash/drc.json
report: verification/.work/negctl-deck-hash/drc.json
status: drifted
  [OK] provenance.input.content_hash
  [DRIFTED] provenance.deck.content_hash
      expected: sha256:02a03bffe81e6335038cf687333983dde090d4c262f72bc64d4dde7345dddd9f
      actual:   sha256:82a03bffe81e6335038cf687333983dde090d4c262f72bc64d4dde7345dddd9f
$ echo $?
3
```

Full output: `verify-negctl-deck-hash.log`. The input check still passes and
only the deck check drifts, naming the hash it expected against the packaged
deck's actual hash. Both scratch copies lived under `verification/.work/` and
were removed afterwards; nothing in the record was edited.

Tool results against the predictive ASAP7 PDK only; nothing fabricated, nothing
measured.
