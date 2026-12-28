# DFFHQNx1_ASAP7_75t_R: probe vs shipped asap7sc7p5t RVT TT (ps; slew in ps, load in fF)

Probe = `klt characterize` 0.10.0 on this repo's drawn cell (`-clock`
request: clock-to-output arcs only), TT 0.70 V 25 C, BSIM-CMG OSDI,
default 20/80 slew thresholds. Shipped = asap7sc7p5t RVT TT NLDM Liberty
(SEQ library), 10/90 thresholds. Index values coincide at 10/20/40 ps;
the 0.006 ps row is a 10 ps 0-to-100 % ramp and has no shipped point.
A probe, not a characterization of record.

Timing types emitted: `rising_edge`.

## CLK->out cell_fall (`rising_edge`)

| slew | load | probe | shipped | probe/shipped |
|---|---|---|---|---|
| 6 | 1.44 | 15.903 | n/a | n/a |
| 6 | 2.88 | 20.910 | n/a | n/a |
| 6 | 5.76 | 30.824 | n/a | n/a |
| 6 | 11.52 | 50.517 | n/a | n/a |
| 10 | 1.44 | 17.261 | 52.37 | 0.33 |
| 10 | 2.88 | 22.255 | 60.68 | 0.37 |
| 10 | 5.76 | 32.167 | 73.11 | 0.44 |
| 10 | 11.52 | 51.871 | 93.74 | 0.55 |
| 20 | 1.44 | 19.590 | 55.64 | 0.35 |
| 20 | 2.88 | 24.563 | 63.95 | 0.38 |
| 20 | 5.76 | 34.447 | 76.38 | 0.45 |
| 20 | 11.52 | 54.147 | 97.02 | 0.56 |
| 40 | 1.44 | 22.850 | 61.27 | 0.37 |
| 40 | 2.88 | 27.827 | 69.58 | 0.40 |
| 40 | 5.76 | 37.701 | 82.01 | 0.46 |
| 40 | 11.52 | 57.382 | 102.66 | 0.56 |

## CLK->out cell_rise (`rising_edge`)

| slew | load | probe | shipped | probe/shipped |
|---|---|---|---|---|
| 6 | 1.44 | 20.283 | n/a | n/a |
| 6 | 2.88 | 26.080 | n/a | n/a |
| 6 | 5.76 | 37.557 | n/a | n/a |
| 6 | 11.52 | 60.620 | n/a | n/a |
| 10 | 1.44 | 21.907 | 53.49 | 0.41 |
| 10 | 2.88 | 27.714 | 61.43 | 0.45 |
| 10 | 5.76 | 39.197 | 74.73 | 0.52 |
| 10 | 11.52 | 62.252 | 98.37 | 0.63 |
| 20 | 1.44 | 25.075 | 56.75 | 0.44 |
| 20 | 2.88 | 30.899 | 64.69 | 0.48 |
| 20 | 5.76 | 42.402 | 77.99 | 0.54 |
| 20 | 11.52 | 65.450 | 101.63 | 0.64 |
| 40 | 1.44 | 29.366 | 62.15 | 0.47 |
| 40 | 2.88 | 35.195 | 70.10 | 0.50 |
| 40 | 5.76 | 46.720 | 83.40 | 0.56 |
| 40 | 11.52 | 69.766 | 107.05 | 0.65 |

## CLK->out fall_transition (`rising_edge`)

| slew | load | probe | shipped | probe/shipped |
|---|---|---|---|---|
| 6 | 1.44 | 7.770 | n/a | n/a |
| 6 | 2.88 | 14.457 | n/a | n/a |
| 6 | 5.76 | 27.932 | n/a | n/a |
| 6 | 11.52 | 54.921 | n/a | n/a |
| 10 | 1.44 | 7.787 | 24.97 | 0.31 |
| 10 | 2.88 | 14.463 | 34.99 | 0.41 |
| 10 | 5.76 | 27.930 | 53.16 | 0.53 |
| 10 | 11.52 | 54.923 | 88.89 | 0.62 |
| 20 | 1.44 | 7.813 | 24.98 | 0.31 |
| 20 | 2.88 | 14.485 | 35.00 | 0.41 |
| 20 | 5.76 | 27.929 | 53.15 | 0.53 |
| 20 | 11.52 | 54.922 | 88.89 | 0.62 |
| 40 | 1.44 | 7.857 | 24.97 | 0.31 |
| 40 | 2.88 | 14.521 | 35.02 | 0.41 |
| 40 | 5.76 | 27.971 | 53.16 | 0.53 |
| 40 | 11.52 | 54.929 | 88.94 | 0.62 |

## CLK->out rise_transition (`rising_edge`)

| slew | load | probe | shipped | probe/shipped |
|---|---|---|---|---|
| 6 | 1.44 | 9.750 | n/a | n/a |
| 6 | 2.88 | 18.292 | n/a | n/a |
| 6 | 5.76 | 35.438 | n/a | n/a |
| 6 | 11.52 | 69.783 | n/a | n/a |
| 10 | 1.44 | 9.736 | 24.81 | 0.39 |
| 10 | 2.88 | 18.293 | 37.14 | 0.49 |
| 10 | 5.76 | 35.439 | 60.75 | 0.58 |
| 10 | 11.52 | 69.783 | 108.53 | 0.64 |
| 20 | 1.44 | 9.753 | 24.81 | 0.39 |
| 20 | 2.88 | 18.294 | 37.15 | 0.49 |
| 20 | 5.76 | 35.440 | 60.75 | 0.58 |
| 20 | 11.52 | 69.782 | 108.53 | 0.64 |
| 40 | 1.44 | 9.705 | 24.81 | 0.39 |
| 40 | 2.88 | 18.263 | 37.15 | 0.49 |
| 40 | 5.76 | 35.431 | 60.77 | 0.58 |
| 40 | 11.52 | 69.782 | 108.55 | 0.64 |

## Decision-0012 point: 6 ps 0-to-100 % ramp, 1.44 fF

`klt characterize` (this probe) against the decision-0012 `klt sim` sweep
(`verification/corners/records/seq-2026-11-08`, TT 0.70 V 25 C, ngspice-46,
OSDI 4e755d14) at the same netlist, cards, load and edges; delay is 50 % to
50 % in both. Tolerance stated in the record: 0.5 ps absolute. The shipped value at its 10 ps index is context,
not a party to the two-method comparison (different thresholds and driver).

| 0012 measurement | arc / table | characterize | klt sim | diff | within tol | shipped 10 ps / 1.44 fF |
|---|---|---|---|---|---|---|
| `tpd_cq_1` | CLK->cell_fall (`rising_edge`) | 15.903 | 15.906 | -0.004 | yes | 52.37 |
| `tpd_cq_2` | CLK->cell_rise (`rising_edge`) | 20.283 | 20.279 | +0.004 | yes | 53.49 |
## Setup and hold: klt's bisection by hand against the decision-0012 sweep

`klt characterize` emitted no setup or hold: its constraint bracket deck
fails on the recovered operating-point homotopy note (`DFFHQNx1-2slew` /
`DHLx1-2slew` records). The pinned package's own bisection, driven by hand
past that grading (`bisect_by_hand.py`, 2 slews x 2 slews, load 1.44 fF),
is put here beside the sweep's measured setup and hold (TT, 2.5 ps offset
grid; data edge r = rise, f = fall). Not the tool's verdict. Tolerance: 2.5 ps,
one step of the sweep's grid (the bisection's own step is 1.46 ps). The
definitions differ: the bisection passes a probe whose clock-to-output delay
is within 10 % of its reference, the sweep reads the captured level. The
shipped value at 10 ps / 10 ps is context only.

| kind | data edge | klt bisection by hand | 0012 sweep | diff | within tol | shipped |
|---|---|---|---|---|---|---|
| setup | rise | 7.812 | 7.5 | +0.312 | yes | 10.15 |
| hold | rise | -3.906 | -5.0 | +1.094 | yes | -2.59 |
| setup | fall | 4.883 | 5.0 | -0.117 | yes | 3.28 |
| hold | fall | -0.977 | -2.5 | +1.523 | yes | 11.55 |
