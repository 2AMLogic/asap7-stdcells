# Predictive-model TT probe coverage

TT, 0.70 V, 25 °C. Both libraries measure delay at the 50% input and output crossings.
The drawn probe uses 20/80 slew thresholds and the shipped reference uses 10/90.
The comparison converts ns/pF to ps/fF and uses common indices without interpolation.
Ratios are diagnostic. Absolute timing carries the unquantified uncertainty of the
version-107 model cards adapted for BSIM-CMG 111.0.0 (`coremod`, `capmod` and
`nseg` are ignored). [Decision 0002](../../../../../spec/decisions/0002-characterization-bsimcmg.md)

Each pair has 64 expected values across four timing tables and 16 slew/load points.
Drawn cells carry the suffix `_A7S_75t_R`. The shipped cells carry `_ASAP7_75t_R`
in `asap7sc7p5t_<family>_RVT_TT_nldm.lib.gz`. Each selected `combinational` timing
group has the listed related pin, output and measured sense.
A matching `when` group takes precedence over an unconditioned group.

| Drawn pair | Measured side inputs | Measured sense | Unmeasured sense | Shipped cell (family) | Shipped when | Finite / 64 | Compared / 64 |
|---|---|---|---|---|---|---:|---:|
| BUFx1 A→Y | none | positive_unate | none | BUFx2 (INVBUF) | unconditioned | 64 | 48 |
| AND2x1 A→Y | B=1 | positive_unate | none | AND2x2 (SIMPLE) | unconditioned | 64 | 48 |
| AND2x1 B→Y | A=1 | positive_unate | none | AND2x2 (SIMPLE) | unconditioned | 64 | 48 |
| OR2x1 A→Y | B=0 | positive_unate | none | OR2x2 (SIMPLE) | unconditioned | 64 | 48 |
| OR2x1 B→Y | A=0 | positive_unate | none | OR2x2 (SIMPLE) | unconditioned | 64 | 48 |
| NOR2x1 A→Y | B=0 | negative_unate | none | NOR2x1 (SIMPLE) | unconditioned | 64 | 64 |
| NOR2x1 B→Y | A=0 | negative_unate | none | NOR2x1 (SIMPLE) | unconditioned | 64 | 64 |
| XOR2x1 A→Y | B=0 | positive_unate | negative_unate | XOR2x1 (SIMPLE) | `!B` | 64 | 64 |
| XOR2x1 B→Y | A=0 | positive_unate | negative_unate | XOR2x1 (SIMPLE) | `!A` | 64 | 64 |
| XNOR2x1 A→Y | B=0 | negative_unate | positive_unate | XNOR2x1 (SIMPLE) | `!B` | 64 | 64 |
| XNOR2x1 B→Y | A=0 | negative_unate | positive_unate | XNOR2x1 (SIMPLE) | `!A` | 64 | 64 |
| NAND3x1 A→Y | B=1, C=1 | negative_unate | none | NAND3x1 (SIMPLE) | unconditioned | 64 | 64 |
| NAND3x1 B→Y | A=1, C=1 | negative_unate | none | NAND3x1 (SIMPLE) | unconditioned | 64 | 64 |
| NAND3x1 C→Y | A=1, B=1 | negative_unate | none | NAND3x1 (SIMPLE) | unconditioned | 64 | 64 |
| NOR3x1 A→Y | B=0, C=0 | negative_unate | none | NOR3x1 (SIMPLE) | unconditioned | 64 | 64 |
| NOR3x1 B→Y | A=0, C=0 | negative_unate | none | NOR3x1 (SIMPLE) | unconditioned | 64 | 64 |
| NOR3x1 C→Y | A=0, B=0 | negative_unate | none | NOR3x1 (SIMPLE) | unconditioned | 64 | 64 |
| AOI21x1 A1→Y | A2=1, B=0 | negative_unate | none | AOI21x1 (AO) | unconditioned | 64 | 64 |
| AOI21x1 A2→Y | A1=1, B=0 | negative_unate | none | AOI21x1 (AO) | unconditioned | 64 | 64 |
| AOI21x1 B→Y | A1=0, A2=0 | negative_unate | none | AOI21x1 (AO) | `(!A1 * !A2)` | 64 | 64 |
| OAI21x1 A1→Y | A2=0, B=1 | negative_unate | none | OAI21x1 (OA) | unconditioned | 64 | 64 |
| OAI21x1 A2→Y | A1=0, B=1 | negative_unate | none | OAI21x1 (OA) | unconditioned | 64 | 64 |
| OAI21x1 B→Y | A1=1, A2=0 | negative_unate | none | OAI21x1 (OA) | `(A1 * !A2)` | 64 | 64 |
| AOI22x1 A1→Y | A2=1, B1=0, B2=0 | negative_unate | none | AOI22x1 (AO) | `(A2 * !B1 * !B2)` | 64 | 64 |
| AOI22x1 A2→Y | A1=1, B1=0, B2=0 | negative_unate | none | AOI22x1 (AO) | `(A1 * !B1 * !B2)` | 64 | 64 |
| AOI22x1 B1→Y | A1=0, A2=0, B2=1 | negative_unate | none | AOI22x1 (AO) | `(!A1 * !A2 * B2)` | 64 | 64 |
| AOI22x1 B2→Y | A1=0, A2=0, B1=1 | negative_unate | none | AOI22x1 (AO) | `(!A1 * !A2 * B1)` | 64 | 64 |
| OAI22x1 A1→Y | A2=0, B1=1, B2=0 | negative_unate | none | OAI22x1 (OA) | `(!A2 * B1 * !B2)` | 64 | 64 |
| OAI22x1 A2→Y | A1=0, B1=1, B2=0 | negative_unate | none | OAI22x1 (OA) | `(!A1 * B1 * !B2)` | 64 | 64 |
| OAI22x1 B1→Y | A1=1, A2=0, B2=0 | negative_unate | none | OAI22x1 (OA) | `(A1 * !A2 * !B2)` | 64 | 64 |
| OAI22x1 B2→Y | A1=1, A2=0, B1=0 | negative_unate | none | OAI22x1 (OA) | `(A1 * !A2 * !B1)` | 64 | 64 |

1984 finite probe values. 1904 common points compared.

See [pointwise values and differences](points.csv) for each coordinate and any gaps.
