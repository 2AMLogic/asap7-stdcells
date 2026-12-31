# DFFHQNx1-2slew: setup and hold emitted by `klt characterize` 0.10.15 (ps)

D against the rising edge of CLK, TT 0.70 V 25 C, load 1.44 fF. Values are
the tool's own, from the request's report and `.lib`. A probe, not a
characterization of record.

## Decision-0012 point: 10 ps 0-to-100 % ramp on D and CLK, 1.44 fF

Index 0.006 ns at 20/80 on both axes. Compared with the decision-0012
`klt sim` sweep (`verification/corners/records/seq-2026-11-08`, 2.5 ps
offset grid). Stated absolute tolerance: 2.5 ps, one sweep step. The
definitions differ: `klt characterize` passes a probe whose clock-to-output
delay is within 10 % of its reference (bisection to 2 ps), the sweep reads
the captured level within 0.10/0.90 of VDD. The shipped value (asap7sc7p5t
RVT TT, 10/90 slew thresholds, the publisher's own driver and constraint
criterion) is context only.

| kind | data edge | characterize | 0012 sweep | delta | within tol | shipped 10/10 ps |
|---|---|---|---|---|---|---|
| setup | rise | 7.812 | 7.5 | +0.312 | yes | 10.15 |
| setup | fall | 4.883 | 5.0 | -0.117 | yes | 3.28 |
| hold | rise | -3.906 | -5.0 | +1.094 | yes | -2.59 |
| hold | fall | -0.977 | -2.5 | +1.523 | yes | 11.55 |

## Every emitted index, with the shipped value where its index exists

Data slew is Liberty's `constrained_pin_transition`, clock slew its
`related_pin_transition`. The probe's slew indices are measured 20/80
and the shipped library's 10/90, so equal indices are not equal edges;
the 6 ps index (0.006 ns) has no shipped point.

| kind | data edge | data slew | clock slew | characterize | shipped |
|---|---|---|---|---|---|
| setup | rise | 6 | 6 | 7.812 | n/a |
| setup | rise | 6 | 10 | 9.277 | n/a |
| setup | rise | 10 | 6 | 9.277 | n/a |
| setup | rise | 10 | 10 | 10.742 | 10.15 |
| setup | fall | 6 | 6 | 4.883 | n/a |
| setup | fall | 6 | 10 | 4.883 | n/a |
| setup | fall | 10 | 6 | 6.348 | n/a |
| setup | fall | 10 | 10 | 6.348 | 3.28 |
| hold | rise | 6 | 6 | -3.906 | n/a |
| hold | rise | 6 | 10 | -5.371 | n/a |
| hold | rise | 10 | 6 | -3.906 | n/a |
| hold | rise | 10 | 10 | -6.836 | -2.59 |
| hold | fall | 6 | 6 | -0.977 | n/a |
| hold | fall | 6 | 10 | -0.977 | n/a |
| hold | fall | 10 | 6 | -0.977 | n/a |
| hold | fall | 10 | 10 | -0.977 | 11.55 |
