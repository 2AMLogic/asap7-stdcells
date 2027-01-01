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
directed arcs, finite results, settled current, agreement between solves
at low current, correct output levels and energy consistent with the
integrated charge. They run even after `generate.py --pin`. Use that
option only after selecting a new dated record. Keep earlier runs
intact, refresh the item 8 citation and regenerate
`manifests/asap7-stdcells.signoff.json` with the pinned `klt signoff`.

## Replay the local power sweep

The [2027-01-01 records](records/2027-01-01/) used ngspice 47 with OSDI
0.4 support on Linux x86-64, klayout-tools 0.10.0 and KLayout 0.30.13.
Use a machine compatible with the timing run's Sapphire Rapids binary.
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
OSDI_PREBUILT="$work/bsimcmg.osdi" verification/characterization/run_power.sh "$work/power"
diff -r verification/characterization/records/2027-01-01 "$work/power/run/records"
```

The toolchain script fetches checksum-pinned VA-Models and OpenVAF-Reloaded.
The explicit compiler target avoids the host-dependent native default.
Keep the output name `bsimcmg.osdi` because OpenVAF embeds it in the binary.
If the timing module is already available, start at `OSDI_PREBUILT` with
its absolute path and a fresh scratch directory. [sim_env.sh](../sim_env.sh)
checks the binary hash and fetches the SHA-256-pinned lambdapdk 0.2.17
archive. The driver calls only local `ngspice -n -b`. It keeps every deck
and log under `$work/power/run`. No batch account is needed. Simulator
builds can differ in the last digits. The offline rebuild above must
always reproduce both files byte for byte.

The driver rejects a deck if ngspice reports source stepping or a
transient operating point, even if every measurement is present. Either
fallback can leave the internal nodes of a transistor stack at the wrong
voltages while two adjacent current averages agree.

All 982 decks completed without either fallback. The sweep included
903 primary runs and 79 low-current cross-checks (20 TT, 57 FF, 2 SS).
All 21 decks with a singular matrix warning converged by dynamic gmin
stepping, including both solves of NOR3x1 with all inputs high at TT
and FF.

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

The supply source points from VDD to ground, so delivered power is
`−VDD × I(Vsup)`. Input and clock driver energy is excluded. Both
transients use Gear integration with `reltol=1e-4`.

**Current tolerance.** The default 1 pA absolute tolerance in ngspice
is comparable to some leakage currents. The driver sets `abstol`
explicitly in amperes. A single setting of `1e-13` caused timestep
failures in some switching and leakage decks. With the settings below,
every deck converged. The generator requires each leakage current to
be at least ten times its `abstol`.

| Deck | Primary `abstol` (A) | Cross-check `abstol` (A) |
|---|---|---|
| Static ties | 1e-14 | 1e-15 |
| Three devices off in series (NOR3x1 at A=B=C=1 or NAND3x1 at A=B=C=0) | 1e-13 | 8e-14 |
| Other leakage states | 3e-13 | 2.5e-13 |
| Shunt control | 3e-13 | n/a |
| Switching | 5e-13 | n/a |

**Leakage (pW).** Hold each state through 2 µs. Average supply power over
1.5–2 µs and compare with 1–1.5 µs. The two positive values must agree
within 1%. Internal nodes can keep charging well after the output
stabilizes. The maximum timestep is 1 ns. For sequential initialization,
an isolated source adds breakpoints every 5 ps through the first
nanosecond. Check the output at 1.999 µs.

For each state drawing at most 50 pA, run the same deck again with the
tighter tolerance and store the second result under `crosscheck`. Both
runs must settle, drive the expected output and agree on the final
average within 1% of the larger value. The report and energy subtraction
use the primary value. For example, NOR3x1 at A=B=C=1 gave 1.854 and
1.839 pW at FF, and 7.083 and 7.087 pW at TT. The 50 pA threshold
also covers the opposite stack in NAND3x1 at FF, where all three NMOS
are off and the two runs both gave 29.41 pW.

**Dynamic energy (fJ).** Start the switching ramp at 500 ps for combinational
cells and 1250 ps for sequential cells, after 500 ps at the source vector.
This separates clock capture energy from data preparation and the falling
clock. Integrate `I(Vsup)` from ramp start through the next 250 ps at
0.5 ps maximum timestep. Check the output 10 ps before the edge and 240 ps
after it. All high and low checks use 0.90 and 0.10 of the corner VDD.
With signed charge in fC and settled power in pW, subtract leakage at
the source state up to the input midpoint and the destination thereafter.

```text
energy_fj = −VDD × charge_fc − 1e−9 × (5 × before_pw + 245 × after_pw)
```

The result includes energy drawn to charge the load. No load term is
added or removed. A negative result means net energy returned to the rail
after leakage subtraction. This supply integral does not estimate heat
dissipation or provide a Liberty internal-power table.

**Power fault.** Repeat INVx1 at A=0 with a 1 MΩ resistor from VDD to
ground. The 10,000 pW screen lies well below even the SS shunt contribution
of 396,900 pW. The nominal value must pass, the fault must exceed the
limit and their difference must agree with VDD²/R within 0.1%. Both runs
must settle and drive Y high. Each record's `control` contains the values
and verdict. Missing simulator measurements, simulator failure or bad
logic fail the run independently.
