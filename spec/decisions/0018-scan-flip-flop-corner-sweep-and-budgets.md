# 0018 — Scan flip-flop corner sweep and its per-pin budgets

Status: accepted (issue #411). Date: 2026-12-28.

## Context

Decision 0012 fixes the corner set, the stimulus and the setup/hold budgets for
the two drawn sequential cells, `DFFHQNx1` and `DHLx1`, and says nothing about a
scan cell. Issue #411 adds `SDFHQNx1_A7S_75t_R`, a positive-edge scan flip-flop
drawn from `DFFHQNx1_A7S_75t_R` with one AOI22 mux (`mxn = !((D & SEb) | (SE &
SI))`) ahead of the master latch. It has three data-class inputs, `D`, `SI` and
`SE`, where the plain flop has one. A mux in the data path lengthens setup, so
the plain flop's 45 ps / 35 ps cannot be reused, and a select input needs its
own setup and hold. This record fixes them from the shipped library before the
first sweep is run, so that they cannot be tuned to pass. Decision 0012 is not
edited, and nothing it ratified is relaxed.

## Decision

1. **Corner set, load, slew, clock, read time.** Exactly decision 0012 items 1,
   4 and 5: TT 0.70 V 25 C, FF 0.77 V 0 C, SS 0.63 V 100 C; load 1.44 fF; every
   edge 10 ps; clock period 300 ps, 150 ps high; the flop captures on the CLK
   rising edge; the captured bit is read 200 ps after it.
2. **Clock-to-QN budget: 165 ps**, derived by decision 0011 item 5's rule from
   the shipped analogue `SDFHx1_ASAP7_75t_R` (same five pins): twice its worst
   SS `cell_rise`/`cell_fall` at slew 10 ps and load 1.44 fF, 82.10 ps, rounded
   up to 5 ps. Margin is `165 ps - worst measured CLK-rise to QN delay`.
3. **Setup and hold budgets, one pair per pin**, derived by decision 0012 item
   3's rule from the shipped `SDFHx1` SS Liberty at data and clock transition
   both 10 ps (positive constraint values only; twice the worst of the pin's
   setup and of its hold groups, rounded up to 5 ps):

   | pin | shipped SS setup | shipped SS hold | setup budget | hold budget |
   |---|---|---|---|---|
   | `D` | 36.36 ps | 2.69 ps | **75 ps** | **10 ps** |
   | `SI` | 28.73 ps | 7.37 ps | **60 ps** | **15 ps** |
   | `SE` | 61.31 ps | 10.25 ps | **125 ps** | **25 ps** |

   `verification/corners/reference_scan_budget.py` derives them and its printout
   is committed with the record. They derive from the shipped library, not from
   this repo's simulation, and were committed before the first sweep run.
   Nothing here may lower or raise them after a result is seen; a change is a
   new decision.
4. **Three requests, one per pin.** Each is decision 0012 item 5's prologue and
   offset sweep, with the pin under test as the swept input and the other two
   held so that a wrong selection cannot pass:
   - `D`: `SE` = 0, `SI` = the complement of `D` at all times. The prologue
     captures 0, 1, 0 from `D`; the sweep is `D` at -100..+50 ps in 2.5 ps steps.
   - `SI`: `SE` = 1, `D` = the complement of `SI`. The prologue captures 0, 1, 0
     from `SI`; the sweep is `SI` over the same offsets.
   - `SE`: `D` = 1 and `SI` = 0 throughout, so every change of `SE` changes the
     selected value. The prologue captures 0 (from `SI`, `SE` = 1 at start), 1
     (from `D`), 0 (from `SI`) with `SE` moving 100 ps before the edge, then one
     return cycle to `SE` = 0; the sweep is the `SE` edge at -130..+30 ps in 5 ps
     steps, a 0 to 1 and a 1 to 0 trial at each offset.
   The ranges are wider than decision 0012's -50..+50 ps because the setup
   budgets of item 3 (75, 60 and 125 ps) must be swept offsets: the generator
   asserts that every request carries its two setup and two hold budget trials.
5. **Verdicts, by klt limits**, as decision 0012 item 6 with each request's own
   budgets: every prologue capture level within 0.10/0.90 of VDD; the trials at
   `-setup_budget` capture the newly selected value; the trials at
   `+hold_budget` keep the old one; CLK-to-QN under item 2's budget. The other
   offsets carry no limit and are reduced to the measured setup and hold
   (0012 item 7).
6. **Negative control, one per data input.** A copy of the cell with the devices
   whose gate is the input under test tied off (nmos gate to VSS, pmos gate to
   VDD), so that input never reaches the mux: `SDFHQNx1_negctl` (the `D` devices,
   run with the `D` request) and `SDFHQNx1_si_negctl` (the `SI` devices, run with
   the `SI` request). The sweep must report at least one prologue capture check
   as fail at every corner, for both. A control that passes at any corner is a
   finding, not a result. The `SE` request has no control: with `SE` the only
   moving input there is no capture to tie off, and its budget trials are graded
   against the two data requests' controls.
7. **Model caveat.** As 0012 item 9: cards `version = 107` against the compiled
   module 111.0.0, `coremod`, `capmod`, `nseg` ignored (decision 0002).
8. **Item 5 wiring.** The scan record is a separate `summary.json`
   (`asap7-stdcells.corners-seq/1`) under `verification/corners/records/`; the
   item-5 envelope of decision 0012 is unchanged and still covers the two cells
   of 0012 only.

## Limits

- Pre-layout parasitics only (devices, no wire capacitance), one load, one input
  transition, one drive strength; setup and hold at the sweep's resolution.
- Predictive PDK, predictive models; every figure is a tool result and nothing
  here is a measured part. No Liberty is produced.
