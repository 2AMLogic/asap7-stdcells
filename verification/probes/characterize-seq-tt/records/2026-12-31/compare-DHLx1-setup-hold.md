# DHLx1: setup and hold emitted by `klt characterize` 0.10.15 (ps)

D against the falling edge of CLK, TT 0.70 V 25 C, load 1.44 fF. Values are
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
| setup | rise | 4.883 | 5.0 | -0.117 | yes | 0.99 |
| setup | fall | 7.812 | 7.5 | +0.312 | yes | 15.39 |
| hold | rise | -3.906 | -2.5 | -1.406 | yes | 6.96 |
| hold | fall | -5.371 | -5.0 | -0.371 | yes | -7.26 |

## Every emitted index, with the shipped value where its index exists

Data slew is Liberty's `constrained_pin_transition`, clock slew its
`related_pin_transition`. The probe's slew indices are measured 20/80
and the shipped library's 10/90, so equal indices are not equal edges;
the 6 ps index (0.006 ns) has no shipped point.

| kind | data edge | data slew | clock slew | characterize | shipped |
|---|---|---|---|---|---|
| setup | rise | 6 | 6 | 4.883 | n/a |
| setup | rise | 6 | 10 | 4.883 | n/a |
| setup | rise | 6 | 20 | 4.883 | n/a |
| setup | rise | 6 | 40 | 7.812 | n/a |
| setup | rise | 10 | 6 | 6.348 | n/a |
| setup | rise | 10 | 10 | 6.348 | 0.99 |
| setup | rise | 10 | 20 | 6.348 | -1.70 |
| setup | rise | 10 | 40 | 7.812 | -6.84 |
| setup | rise | 20 | 6 | 9.277 | n/a |
| setup | rise | 20 | 10 | 7.812 | 3.94 |
| setup | rise | 20 | 20 | 7.812 | 1.25 |
| setup | rise | 20 | 40 | 10.742 | -7.89 |
| setup | rise | 40 | 6 | 13.672 | n/a |
| setup | rise | 40 | 10 | 12.207 | 9.45 |
| setup | rise | 40 | 20 | 12.207 | 2.77 |
| setup | rise | 40 | 40 | 13.672 | -0.38 |
| setup | fall | 6 | 6 | 7.812 | n/a |
| setup | fall | 6 | 10 | 9.277 | n/a |
| setup | fall | 6 | 20 | 13.672 | n/a |
| setup | fall | 6 | 40 | 22.461 | n/a |
| setup | fall | 10 | 6 | 9.277 | n/a |
| setup | fall | 10 | 10 | 10.742 | 15.39 |
| setup | fall | 10 | 20 | 15.137 | 13.87 |
| setup | fall | 10 | 40 | 25.391 | 11.14 |
| setup | fall | 20 | 6 | 12.207 | n/a |
| setup | fall | 20 | 10 | 13.672 | 17.04 |
| setup | fall | 20 | 20 | 18.066 | 15.53 |
| setup | fall | 20 | 40 | 29.785 | 12.79 |
| setup | fall | 40 | 6 | 15.137 | n/a |
| setup | fall | 40 | 10 | 16.602 | 20.21 |
| setup | fall | 40 | 20 | 20.996 | 18.69 |
| setup | fall | 40 | 40 | 34.180 | 17.15 |
| hold | rise | 6 | 6 | -3.906 | n/a |
| hold | rise | 6 | 10 | -2.441 | n/a |
| hold | rise | 6 | 20 | -2.441 | n/a |
| hold | rise | 6 | 40 | -3.906 | n/a |
| hold | rise | 10 | 6 | -5.371 | n/a |
| hold | rise | 10 | 10 | -3.906 | 6.96 |
| hold | rise | 10 | 20 | -3.906 | 10.64 |
| hold | rise | 10 | 40 | -3.906 | 13.57 |
| hold | rise | 20 | 6 | -8.301 | n/a |
| hold | rise | 20 | 10 | -6.836 | 5.00 |
| hold | rise | 20 | 20 | -6.836 | 8.68 |
| hold | rise | 20 | 40 | -6.836 | 11.61 |
| hold | rise | 40 | 6 | -12.695 | n/a |
| hold | rise | 40 | 10 | -11.230 | 1.28 |
| hold | rise | 40 | 20 | -9.766 | 4.96 |
| hold | rise | 40 | 40 | -9.766 | 9.06 |
| hold | fall | 6 | 6 | -5.371 | n/a |
| hold | fall | 6 | 10 | -6.836 | n/a |
| hold | fall | 6 | 20 | -8.301 | n/a |
| hold | fall | 6 | 40 | -9.766 | n/a |
| hold | fall | 10 | 6 | -6.836 | n/a |
| hold | fall | 10 | 10 | -8.301 | -7.26 |
| hold | fall | 10 | 20 | -11.230 | -6.38 |
| hold | fall | 10 | 40 | -12.695 | -4.68 |
| hold | fall | 20 | 6 | -9.766 | n/a |
| hold | fall | 20 | 10 | -11.230 | -9.53 |
| hold | fall | 20 | 20 | -14.160 | -8.64 |
| hold | fall | 20 | 40 | -17.090 | -6.94 |
| hold | fall | 40 | 6 | -14.160 | n/a |
| hold | fall | 40 | 10 | -14.160 | -13.77 |
| hold | fall | 40 | 20 | -18.555 | -8.89 |
| hold | fall | 40 | 40 | -24.414 | -10.00 |
