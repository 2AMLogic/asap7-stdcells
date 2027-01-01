# Characterization report (T1 item 8)

[REPORT.md](REPORT.md) covers the 25 device-bearing drawn RVT cells at TT
0.70 V / 25 °C, FF 0.77 V / 0 °C and SS 0.63 V / 100 °C. Filler and TAP
contribute area only. Threshold variants have separate verification.

ASAP7 is predictive. These simulations use the decision 0002 adaptation
of the version 107 cards to BSIM-CMG 111.0.0. The module ignores `coremod`,
`capmod` and `nseg`. The resulting uncertainty in absolute timing and
power is unquantified. There is no silicon or timing closure claim here.

## Offline rebuild

From the repository root, with just Python 3 and the committed records, run

```sh
python3 verification/characterization/generate.py
python3 verification/characterization/test_characterization.py
```

The generator writes the report and `manifests/t1-item8.envelope.json`.
[inputs.json](inputs.json) pins the GDS boundaries, [corner](../corners/)
summaries and per-cell timing reports, the PDK inventory, power records,
24 TT PEX `tied.json` records and counter8 mapping histogram. The envelope
binds both the report and the input list. The signoff manifest cites the
SHA-256 of the input list.

Missing pins, absent or changed records, failed rows and missed controls
fail the envelope. The power checks also require the exact states and
directed arcs, finite results, settled current, agreement across timesteps
for every state and transition, correct output levels and energy consistent
with the integrated charge. They run even after `generate.py --pin`. Use that
option only after selecting a new dated record. Keep earlier runs
intact, refresh the item 8 citation and regenerate
`manifests/asap7-stdcells.signoff.json` with the pinned `klt signoff`.

## Replay the local power sweep

The [2027-01-01 records](records/2027-01-01/) used ngspice 47 with OSDI
0.4 support on Linux x86-64, klayout-tools 0.10.0 and KLayout 0.30.13.
Use a machine compatible with the timing run's Sapphire Rapids binary.
Set `TMPDIR` to a directory with room for the unpacked PDK and permission
to execute the compiler and load the OSDI module.
From the repository root, with an active Python environment, run

```sh
set -eu
python3 -m pip install -r verification/requirements-klt.txt klayout==0.30.13
KLT_SRC=/path/to/klayout-tools  # 2AMLogic/klayout-tools v0.10.0
work="$(mktemp -d)"
KLT_ASAP7_SIM_STORE="$work/sim" OPENVAF_R_INSTALL_PREFIX="$work/compiler" \
  bash "$KLT_SRC/scripts/fetch-asap7-sim-toolchain.sh"
"$work/compiler/bin/openvaf-r" --target_cpu sapphirerapids \
  -o "$work/bsimcmg.osdi" "$work/sim/bsimcmg-va/bsimcmg.va"
KLT_PY="$(command -v python3)" OSDI_PREBUILT="$work/bsimcmg.osdi" \
  verification/characterization/run_power.sh "$work/power"
diff -r verification/characterization/records/2027-01-01 "$work/power/run/records"
```

The toolchain script fetches checksum-pinned VA-Models and OpenVAF-Reloaded.
The explicit compiler target avoids the host-dependent native default.
Keep the output name `bsimcmg.osdi` because OpenVAF embeds it in the binary.
If the timing module is already available, supply its absolute path as
`OSDI_PREBUILT` and use a fresh scratch directory. [sim_env.sh](../sim_env.sh)
checks the binary hash and fetches the SHA-256-pinned lambdapdk 0.2.17
archive. The driver calls only local `ngspice -n -b`. It keeps every deck
and log under `$work/power/run`. Set `POWER_JOBS` to the number of local
ngspice processes to run concurrently (default 1). No batch account is
needed. Simulator builds can differ in the last digits. The offline
rebuild above must always reproduce both files byte for byte.

The driver rejects a deck if ngspice reports source stepping or a
transient operating point, even if every measurement is present. Either
fallback can leave the internal nodes of a transistor stack at the wrong
voltages while two adjacent current averages agree.

Each corner runs 156 pairs of leakage decks, 144 pairs of switching decks
and one shunt control. All 1,803 decks completed without either fallback.
All 28 decks with a singular matrix warning converged by dynamic gmin
stepping. The largest difference between timesteps was 0.170% for the
468 leakage states (FF NAND3x1, A=1, B=C=0) and 0.0491% for the 432
switching events (TT XNOR2x1, `tpd_003`).

### Devices and coverage

[run_power.py](run_power.py) applies [bsimcmg_env.py](../bsimcmg_env.py)
to the [archived GDS extractions](../records/20261229T231219Z-klt0.10.0/).
It adapts the device cards, ties floating PMOS wells to VDD in place of
the TAP and restores the timing deck's anonymous node numbers for NAND2x2,
DHLx1 and DFFHQNx1. It uses the timing generator's model library builder.
For every cell the adapted file must match the timing report's included
device file in `environment.netlist_closure` by SHA-256. The adapted model
library and OSDI hashes must match too. Each power record preserves all
three identities. The simulations include only devices and a 1.44 fF
output load, without wire parasitics. All edges are linear 10 ps ramps.

Each corner has 156 leakage samples and 144 switching events.

- The 20 combinational cells cover all 108 input vectors and 132 directed,
  single-input changes that toggle the output. Each `tpd_*` key has the
  index of that edge in decision 0011's nominal walk. Each event gets its
  own transient starting from the source vector's operating point.
- TIEHIx1 and TIELOx1 each have one static state. Ramp VDD from zero to
  the corner voltage in the first 10 ps to initialize the ties from an
  unpowered state. Switching is n/a because they have no input and a
  constant output.
- The sequential states name every input, CLK, the stored bit and Q or QN.
  DHLx1 has four closed states and two transparent ones. DFFHQNx1 and
  SDFHQNx1 have 8 and 32 states respectively. QN is the inverse of the
  stored bit. Both directions of the functional timing arcs in decisions
  0012 and 0018 are covered. The latch switches on D with CLK high and
  on CLK rising with D prepared. Both flops switch on CLK rising.
- For sequential preparation, load the old bit on CLK rising at 250 ps.
  Lower CLK at 500 ps if the starting state needs CLK low. Establish the
  requested inputs at 750 ps. Scan D and SI use SE=0 and SE=1 respectively,
  with the unselected pin carrying the complement during capture preparation.
  For the SE arcs hold D=1 and SI=0 and switch SE to select the new bit.
  The prefix on the clock arc identifies which pin prepared the capture.

### Reduction and control

Delivered power is `−VDD × I(Vsup)`, where VDD is the positive rail
difference. Input and clock driver energy is excluded. Both transients
use Gear integration with `reltol=1e-4`.

**Leakage reference.** The pinned BSIM-CMG model clamps source and drain
resistances to at least 1 mΩ. At 0.77 V one double-precision voltage
increment across 1 mΩ corresponds to about 0.11 pA. That is large enough
to affect the FF TIEHIx1 result, even when two current tolerances give
the same answer. With VSS at 0 V its apparent leakage changed from
0.4002 to 0.2595 pW as the maximum step fell from 1 to 0.25 ns.

For leakage, put the zero-volt current probe `Vsup` between the cell's
VDD pin and node 0. `Vref` drives VSS to the negative corner voltage.
This keeps the sensed rail at 0 V and preserves the voltage across each
device. Reference the inputs, substrate and load to VSS. Add the corner
voltage to `v(out)` to report the output above VSS. The shunt uses the
same arrangement. Switching keeps VSS at 0 V with `Vsup` driving VDD.

**Current tolerance.** The default 1 pA absolute tolerance in ngspice
is comparable to some leakage currents. The driver sets `abstol`
explicitly in amperes and sets `gmin=1e-15` S for leakage. A single
setting of `1e-13` caused timestep failures in some switching and leakage
decks. In particular, with all three PMOS conducting in NOR3x1 at SS,
the transient stalled even at `5e-13`. The generator requires each
leakage current to be at least ten times its `abstol`.

| Deck | Primary `abstol` (A) | Cross-check `abstol` (A) |
|---|---|---|
| Static ties | 1e-14 | 1e-15 |
| Three devices off in series (NOR3x1 at A=B=C=1 or NAND3x1 at A=B=C=0) | 1e-13 | 8e-14 |
| Three devices on in series (NOR3x1 at A=B=C=0 or NAND3x1 at A=B=C=1) | 1e-12 | 8e-13 |
| Other leakage states | 3e-13 | 2.5e-13 |
| Shunt control | 3e-13 | n/a |
| Switching | 5e-13 | 5e-13 |

**Leakage (pW).** Hold each state through 2 µs and compare average
supply power over 1.5–2 µs with 1–1.5 µs. When two adjacent devices in
a three-device chain are off, their shared node can keep charging long
after the output stabilizes. This applies to NOR3x1 with A=B=1 or B=C=1,
and NAND3x1 with A=B=0 or B=C=0.
Start those decks unpowered, ramp the supply and any high inputs
together over 10 ps, then compare 5.5–6 µs with 5–5.5 µs. For sequential
initialization an isolated source adds breakpoints every 5 ps through
the first nanosecond. Check the output 1 ns before each run ends.

Run every state with a 1 ns maximum timestep, then repeat with a 0.25 ns
limit and the tighter tolerance. Each record stores the latter solve
under `crosscheck`. The generator verifies both timesteps, stop times,
tolerances and output levels. Both averages in each run must be positive
and agree within 1%. The two final averages must also agree within 1%
of the larger value. The report and energy subtraction use the primary
final average. For example, FF TIEHIx1 gave 0.364677 pW in both runs and
FF NOR3x1 at A=B=C=1 gave 1.9033 and 1.9037 pW.

**Dynamic energy (fJ).** Start the switching ramp at 500 ps for combinational
cells and 1250 ps for sequential cells, after 500 ps at the source vector.
This separates clock capture energy from data preparation and the falling
clock. Integrate `I(Vsup)` from ramp start through the next 250 ps.
Check the output 10 ps before the edge and 240 ps after it. All high
and low checks use 0.90 and 0.10 of the corner VDD.
With signed charge in fC and settled power in pW, subtract leakage at
the source state up to the input midpoint and the destination thereafter.

```text
energy_fj = −VDD × charge_fc − 1e−9 × (5 × before_pw + 245 × after_pw)
```

The result includes energy drawn to charge the load. No load term is
added or removed. A negative result means net energy returned to the rail
after leakage subtraction. This supply integral does not estimate heat
dissipation or provide a Liberty internal-power table.

Report the run with a 0.03125 ps maximum timestep and repeat every
transition at 0.0625 ps. Only the last argument of `.tran` changes.
Each arc stores the second solve under `crosscheck`. The generator
checks the step and both output levels for each solve and recomputes
each energy from its own charge and the same settled leakage values.
The signed energies must agree within 1% of the larger magnitude.

For XNOR2x1 `tpd_003` (A=0, B rising, Y falling), the rail supplies and
recovers nearly equal amounts of charge. A 0.5 ps maximum step skewed
the small difference at all three corners. To reproduce the comparison,
change the last argument of `.tran` in a copy of
`XNOR2x1-<corner>-tpd_003.cir` in the run directory, rerun with
`ngspice -n -b` and apply the formula above. The table gives signed fJ.

| Corner | 0.5 ps | 0.0625 ps check | 0.03125 ps reported | 0.0125 ps probe |
|---|---:|---:|---:|---:|
| TT | −0.018882 | −0.016568 | −0.016559 | −0.016559 |
| FF | −0.029771 | −0.030895 | −0.030893 | −0.030895 |
| SS | −0.008926 | −0.008437 | −0.008434 | −0.008436 |

**Power fault.** Apply the 10,000 pW screen to both windows of every
nominal leakage solve. This also catches nonphysical operating points
that repeat at both timesteps. For example, a powered start for FF
NOR3x1 at A=B=1, C=0 gave an internal voltage of −1.89 × 10¹³ V
with Y still low. The ramped start gave 3.657 pW.

Repeat INVx1 at A=0 with a 1 MΩ resistor from VDD to VSS.
The screen lies well below even the SS shunt contribution
of 396,900 pW. The nominal value must pass, the fault must exceed the
limit and their difference must agree with VDD²/R within 0.1%. Both runs
must settle and drive Y high. Each record's `control` contains the values
and verdict. Missing simulator measurements, simulator failure or bad
logic fail the run independently.
