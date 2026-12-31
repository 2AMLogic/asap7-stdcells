# DFFHQNx1: setup and hold emitted by `klt characterize` 0.10.15 (ps)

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
| hold | fall | 0.488 | -2.5 | +2.988 | no | 11.55 |

## Every emitted index, with the shipped value where its index exists

Data slew is Liberty's `constrained_pin_transition`, clock slew its
`related_pin_transition`. The probe's slew indices are measured 20/80
and the shipped library's 10/90, so equal indices are not equal edges;
the 6 ps index (0.006 ns) has no shipped point.

| kind | data edge | data slew | clock slew | characterize | shipped |
|---|---|---|---|---|---|
| setup | rise | 6 | 6 | 7.812 | n/a |
| setup | rise | 6 | 10 | 9.277 | n/a |
| setup | rise | 6 | 20 | 10.742 | n/a |
| setup | rise | 6 | 40 | 13.672 | n/a |
| setup | rise | 10 | 6 | 9.277 | n/a |
| setup | rise | 10 | 10 | 10.742 | 10.15 |
| setup | rise | 10 | 20 | 12.207 | 8.35 |
| setup | rise | 10 | 40 | 15.137 | 5.00 |
| setup | rise | 20 | 6 | 13.672 | n/a |
| setup | rise | 20 | 10 | 13.672 | 11.79 |
| setup | rise | 20 | 20 | 16.602 | 9.99 |
| setup | rise | 20 | 40 | 20.996 | 10.64 |
| setup | rise | 40 | 6 | 18.066 | n/a |
| setup | rise | 40 | 10 | 19.531 | 18.88 |
| setup | rise | 40 | 20 | 22.461 | 13.08 |
| setup | rise | 40 | 40 | 28.320 | 10.86 |
| setup | fall | 6 | 6 | 4.883 | n/a |
| setup | fall | 6 | 10 | 4.883 | n/a |
| setup | fall | 6 | 20 | 3.418 | n/a |
| setup | fall | 6 | 40 | 1.953 | n/a |
| setup | fall | 10 | 6 | 6.348 | n/a |
| setup | fall | 10 | 10 | 6.348 | 3.28 |
| setup | fall | 10 | 20 | 3.418 | 0.52 |
| setup | fall | 10 | 40 | 3.418 | -8.69 |
| setup | fall | 20 | 6 | 10.742 | n/a |
| setup | fall | 20 | 10 | 9.277 | 5.89 |
| setup | fall | 20 | 20 | 7.812 | 3.14 |
| setup | fall | 20 | 40 | 6.348 | -6.08 |
| setup | fall | 40 | 6 | 15.137 | n/a |
| setup | fall | 40 | 10 | 15.137 | 10.82 |
| setup | fall | 40 | 20 | 12.207 | 4.07 |
| setup | fall | 40 | 40 | 9.277 | 0.00 |
| hold | rise | 6 | 6 | -3.906 | n/a |
| hold | rise | 6 | 10 | -5.371 | n/a |
| hold | rise | 6 | 20 | -6.836 | n/a |
| hold | rise | 6 | 40 | -6.836 | n/a |
| hold | rise | 10 | 6 | -3.906 | n/a |
| hold | rise | 10 | 10 | -6.836 | -2.59 |
| hold | rise | 10 | 20 | -8.301 | -1.44 |
| hold | rise | 10 | 40 | -9.766 | 0.71 |
| hold | rise | 20 | 6 | -5.371 | n/a |
| hold | rise | 20 | 10 | -6.836 | -4.69 |
| hold | rise | 20 | 20 | -11.230 | -3.54 |
| hold | rise | 20 | 40 | -12.695 | -1.39 |
| hold | rise | 40 | 6 | -5.371 | n/a |
| hold | rise | 40 | 10 | -8.301 | -8.58 |
| hold | rise | 40 | 20 | -11.230 | -7.43 |
| hold | rise | 40 | 40 | -15.625 | -3.98 |
| hold | fall | 6 | 6 | 0.488 | n/a |
| hold | fall | 6 | 10 | -0.977 | n/a |
| hold | fall | 6 | 20 | 0.488 | n/a |
| hold | fall | 6 | 40 | 0.488 | n/a |
| hold | fall | 10 | 6 | -0.977 | n/a |
| hold | fall | 10 | 10 | -0.977 | 11.55 |
| hold | fall | 10 | 20 | -0.977 | 14.45 |
| hold | fall | 10 | 40 | -0.977 | 19.93 |
| hold | fall | 20 | 6 | 0.488 | n/a |
| hold | fall | 20 | 10 | -0.977 | 9.56 |
| hold | fall | 20 | 20 | -0.977 | 12.47 |
| hold | fall | 20 | 40 | -2.441 | 17.94 |
| hold | fall | 40 | 6 | 1.953 | n/a |
| hold | fall | 40 | 10 | 0.488 | 9.86 |
| hold | fall | 40 | 20 | -0.977 | 12.76 |
| hold | fall | 40 | 40 | -2.441 | 15.62 |
