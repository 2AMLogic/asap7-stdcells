# DHLx1_ASAP7_75t_R: probe vs shipped asap7sc7p5t RVT TT (ps; slew in ps, load in fF)

Probe = `klt characterize` 0.10.0 on this repo's drawn cell (`-clock`
request: clock-to-output arcs only), TT 0.70 V 25 C, BSIM-CMG OSDI,
default 20/80 slew thresholds. Shipped = asap7sc7p5t RVT TT NLDM Liberty
(SEQ library), 10/90 thresholds. Index values coincide at 10/20/40 ps;
the 0.006 ps row is a 10 ps 0-to-100 % ramp and has no shipped point.
A probe, not a characterization of record.

Timing types emitted: `combinational`, `rising_edge`.

## CLK->out cell_fall (`rising_edge`)

| slew | load | probe | shipped | probe/shipped |
|---|---|---|---|---|
| 6 | 1.44 | 14.362 | n/a | n/a |
| 6 | 2.88 | 19.369 | n/a | n/a |
| 6 | 5.76 | 29.282 | n/a | n/a |
| 6 | 11.52 | 48.970 | n/a | n/a |
| 10 | 1.44 | 15.563 | 37.79 | 0.41 |
| 10 | 2.88 | 20.550 | 43.60 | 0.47 |
| 10 | 5.76 | 30.459 | 53.76 | 0.57 |
| 10 | 11.52 | 50.159 | 72.72 | 0.69 |
| 20 | 1.44 | 17.636 | 40.96 | 0.43 |
| 20 | 2.88 | 22.597 | 46.79 | 0.48 |
| 20 | 5.76 | 32.482 | 56.94 | 0.57 |
| 20 | 11.52 | 52.183 | 75.91 | 0.69 |
| 40 | 1.44 | 20.450 | 46.25 | 0.44 |
| 40 | 2.88 | 25.405 | 52.08 | 0.49 |
| 40 | 5.76 | 35.281 | 62.24 | 0.57 |
| 40 | 11.52 | 54.960 | 81.21 | 0.68 |

## CLK->out cell_rise (`rising_edge`)

| slew | load | probe | shipped | probe/shipped |
|---|---|---|---|---|
| 6 | 1.44 | 17.299 | n/a | n/a |
| 6 | 2.88 | 23.080 | n/a | n/a |
| 6 | 5.76 | 34.590 | n/a | n/a |
| 6 | 11.52 | 57.711 | n/a | n/a |
| 10 | 1.44 | 18.766 | 40.71 | 0.46 |
| 10 | 2.88 | 24.568 | 47.16 | 0.52 |
| 10 | 5.76 | 36.097 | 58.96 | 0.61 |
| 10 | 11.52 | 59.220 | 81.83 | 0.72 |
| 20 | 1.44 | 21.243 | 43.98 | 0.48 |
| 20 | 2.88 | 27.070 | 50.42 | 0.54 |
| 20 | 5.76 | 38.626 | 62.22 | 0.62 |
| 20 | 11.52 | 61.754 | 85.10 | 0.73 |
| 40 | 1.44 | 24.530 | 49.16 | 0.50 |
| 40 | 2.88 | 30.347 | 55.60 | 0.55 |
| 40 | 5.76 | 41.908 | 67.40 | 0.62 |
| 40 | 11.52 | 65.037 | 90.27 | 0.72 |

## CLK->out fall_transition (`rising_edge`)

| slew | load | probe | shipped | probe/shipped |
|---|---|---|---|---|
| 6 | 1.44 | 7.737 | n/a | n/a |
| 6 | 2.88 | 14.431 | n/a | n/a |
| 6 | 5.76 | 27.919 | n/a | n/a |
| 6 | 11.52 | 54.922 | n/a | n/a |
| 10 | 1.44 | 7.716 | 16.30 | 0.47 |
| 10 | 2.88 | 14.429 | 25.48 | 0.57 |
| 10 | 5.76 | 27.924 | 43.70 | 0.64 |
| 10 | 11.52 | 54.921 | 80.78 | 0.68 |
| 20 | 1.44 | 7.766 | 16.31 | 0.48 |
| 20 | 2.88 | 14.450 | 25.48 | 0.57 |
| 20 | 5.76 | 27.923 | 43.70 | 0.64 |
| 20 | 11.52 | 54.921 | 80.80 | 0.68 |
| 40 | 1.44 | 7.806 | 16.37 | 0.48 |
| 40 | 2.88 | 14.498 | 25.53 | 0.57 |
| 40 | 5.76 | 27.959 | 43.72 | 0.64 |
| 40 | 11.52 | 54.934 | 80.81 | 0.68 |

## CLK->out rise_transition (`rising_edge`)

| slew | load | probe | shipped | probe/shipped |
|---|---|---|---|---|
| 6 | 1.44 | 9.699 | n/a | n/a |
| 6 | 2.88 | 18.259 | n/a | n/a |
| 6 | 5.76 | 35.427 | n/a | n/a |
| 6 | 11.52 | 69.782 | n/a | n/a |
| 10 | 1.44 | 9.685 | 18.46 | 0.52 |
| 10 | 2.88 | 18.262 | 30.51 | 0.60 |
| 10 | 5.76 | 35.425 | 54.84 | 0.65 |
| 10 | 11.52 | 69.782 | 104.23 | 0.67 |
| 20 | 1.44 | 9.699 | 18.46 | 0.53 |
| 20 | 2.88 | 18.262 | 30.50 | 0.60 |
| 20 | 5.76 | 35.429 | 54.85 | 0.65 |
| 20 | 11.52 | 69.783 | 104.23 | 0.67 |
| 40 | 1.44 | 9.652 | 18.46 | 0.52 |
| 40 | 2.88 | 18.206 | 30.50 | 0.60 |
| 40 | 5.76 | 35.403 | 54.84 | 0.65 |
| 40 | 11.52 | 69.782 | 104.23 | 0.67 |

## D->out cell_fall (`combinational`)

| slew | load | probe | shipped | probe/shipped |
|---|---|---|---|---|
| 6 | 1.44 | 13.404 | n/a | n/a |
| 6 | 2.88 | 18.344 | n/a | n/a |
| 6 | 5.76 | 28.160 | n/a | n/a |
| 6 | 11.52 | 47.763 | n/a | n/a |
| 10 | 1.44 | 14.912 | 29.77 | 0.50 |
| 10 | 2.88 | 19.861 | 35.68 | 0.56 |
| 10 | 5.76 | 29.686 | 45.78 | 0.65 |
| 10 | 11.52 | 49.292 | 64.73 | 0.76 |
| 20 | 1.44 | 17.890 | 32.27 | 0.55 |
| 20 | 2.88 | 22.869 | 38.15 | 0.60 |
| 20 | 5.76 | 32.697 | 48.25 | 0.68 |
| 20 | 11.52 | 52.307 | 67.21 | 0.78 |
| 40 | 1.44 | 21.824 | 36.79 | 0.59 |
| 40 | 2.88 | 26.853 | 42.71 | 0.63 |
| 40 | 5.76 | 36.768 | 52.85 | 0.70 |
| 40 | 11.52 | 56.374 | 71.81 | 0.79 |

## D->out cell_rise (`combinational`)

| slew | load | probe | shipped | probe/shipped |
|---|---|---|---|---|
| 6 | 1.44 | 14.458 | n/a | n/a |
| 6 | 2.88 | 20.320 | n/a | n/a |
| 6 | 5.76 | 31.974 | n/a | n/a |
| 6 | 11.52 | 55.247 | n/a | n/a |
| 10 | 1.44 | 15.839 | 26.30 | 0.60 |
| 10 | 2.88 | 21.717 | 32.78 | 0.66 |
| 10 | 5.76 | 33.381 | 44.57 | 0.75 |
| 10 | 11.52 | 56.660 | 67.44 | 0.84 |
| 20 | 1.44 | 18.587 | 28.53 | 0.65 |
| 20 | 2.88 | 24.479 | 35.00 | 0.70 |
| 20 | 5.76 | 36.153 | 46.77 | 0.77 |
| 20 | 11.52 | 59.443 | 69.62 | 0.85 |
| 40 | 1.44 | 22.183 | 32.41 | 0.68 |
| 40 | 2.88 | 28.110 | 38.95 | 0.72 |
| 40 | 5.76 | 39.846 | 50.78 | 0.78 |
| 40 | 11.52 | 63.139 | 73.67 | 0.86 |

## D->out fall_transition (`combinational`)

| slew | load | probe | shipped | probe/shipped |
|---|---|---|---|---|
| 6 | 1.44 | 7.739 | n/a | n/a |
| 6 | 2.88 | 14.436 | n/a | n/a |
| 6 | 5.76 | 27.921 | n/a | n/a |
| 6 | 11.52 | 54.921 | n/a | n/a |
| 10 | 1.44 | 7.750 | 16.36 | 0.47 |
| 10 | 2.88 | 14.440 | 25.48 | 0.57 |
| 10 | 5.76 | 27.923 | 43.69 | 0.64 |
| 10 | 11.52 | 54.920 | 80.75 | 0.68 |
| 20 | 1.44 | 7.887 | 16.36 | 0.48 |
| 20 | 2.88 | 14.507 | 25.50 | 0.57 |
| 20 | 5.76 | 27.923 | 43.69 | 0.64 |
| 20 | 11.52 | 54.922 | 80.77 | 0.68 |
| 40 | 1.44 | 8.118 | 16.73 | 0.49 |
| 40 | 2.88 | 14.698 | 25.78 | 0.57 |
| 40 | 5.76 | 28.078 | 43.85 | 0.64 |
| 40 | 11.52 | 54.962 | 80.84 | 0.68 |

## D->out rise_transition (`combinational`)

| slew | load | probe | shipped | probe/shipped |
|---|---|---|---|---|
| 6 | 1.44 | 9.692 | n/a | n/a |
| 6 | 2.88 | 18.253 | n/a | n/a |
| 6 | 5.76 | 35.430 | n/a | n/a |
| 6 | 11.52 | 69.782 | n/a | n/a |
| 10 | 1.44 | 9.710 | 18.45 | 0.53 |
| 10 | 2.88 | 18.261 | 30.47 | 0.60 |
| 10 | 5.76 | 35.429 | 54.82 | 0.65 |
| 10 | 11.52 | 69.780 | 104.20 | 0.67 |
| 20 | 1.44 | 9.794 | 18.52 | 0.53 |
| 20 | 2.88 | 18.306 | 30.53 | 0.60 |
| 20 | 5.76 | 35.429 | 54.85 | 0.65 |
| 20 | 11.52 | 69.781 | 104.21 | 0.67 |
| 40 | 1.44 | 9.924 | 18.86 | 0.53 |
| 40 | 2.88 | 18.433 | 30.80 | 0.60 |
| 40 | 5.76 | 35.534 | 55.01 | 0.65 |
| 40 | 11.52 | 69.802 | 104.27 | 0.67 |

## Decision-0012 point: 6 ps 0-to-100 % ramp, 1.44 fF

`klt characterize` (this probe) against the decision-0012 `klt sim` sweep
(`verification/corners/records/seq-2026-11-08`, TT 0.70 V 25 C, ngspice-46,
OSDI 4e755d14) at the same netlist, cards, load and edges; delay is 50 % to
50 % in both. Tolerance stated in the record: 0.5 ps absolute. The shipped value at its 10 ps index is context,
not a party to the two-method comparison (different thresholds and driver).

| 0012 measurement | arc / table | characterize | klt sim | diff | within tol | shipped 10 ps / 1.44 fF |
|---|---|---|---|---|---|---|
| `tpd_cq_3` | CLK->cell_rise (`rising_edge`) | 17.299 | 17.304 | -0.005 | yes | 40.71 |
| `tpd_cq_4` | CLK->cell_fall (`rising_edge`) | 14.362 | 14.360 | +0.002 | yes | 37.79 |
| `tpd_dq_1` | D->cell_rise (`combinational`) | 14.458 | 14.466 | -0.008 | yes | 26.30 |
| `tpd_dq_2` | D->cell_fall (`combinational`) | 13.404 | 13.400 | +0.004 | yes | 29.77 |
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
| setup | rise | 4.883 | 5.0 | -0.117 | yes | 0.99 |
| hold | rise | -3.906 | -2.5 | -1.406 | yes | 6.96 |
| setup | fall | 7.812 | 7.5 | +0.312 | yes | 15.39 |
| hold | fall | -5.371 | -5.0 | -0.371 | yes | -7.26 |
