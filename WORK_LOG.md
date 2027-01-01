# Work Log

Chronological record of merged PRs and closed issues, maintained by the Guide
triage role. Newest first.

## Entries

## Archives

- [2026-11](work_log/WORK_LOG_2026-11.md)
- [2026-10](work_log/WORK_LOG_2026-10.md)

### 2026-12-31

- **PR #443**: verification: rerun the sequential characterize probe on klt 0.10.15 (#442)
- **PR #441**: verification: share threshold-control input resolution between run and --verify
- **PR #439**: verification: share sequential measurement code between scan and ordinary generators
- **PR #440**: refactor: share Liberty setup and hold maxima across corner budgets
- **Issue #442** (closed): Re-run the sequential characterize probe on klt 0.10.15 or later now that the setup/hold homotopy fix is released
- **Issue #438** (closed): Share threshold-control input resolution between regression runs and --verify
- **Issue #430** (closed): Share sequential sweep measurement code between the scan and ordinary generators
- **Issue #432** (closed): Share setup and hold maxima extraction across the two Liberty budget scripts

### 2026-12-30

- **Issue #417** (closed): Retire integration/flowctl_par.sh and stop the README re-run block overwriting its archived record
- **PR #436**: integration: retire flowctl_par.sh and stop the README re-run block overwriting its record
- **Issue #428** (closed): verification self-tests fail when TMPDIR is a symlink (10 VerifyTest failures off-CI)
- **PR #433**: fix: resolve the checkout root in regression self-tests
- **Issue #426** (closed): Characterize the other combinational cells at the typical corner
- **PR #434**: Characterize the remaining 12 RVT x1 combinational cells at TT
- **Issue #425** (closed): Add failing test layouts for the well rules and the V4 to V6 and M5 to M7 rules
- **PR #431**: Add negative controls for the WELL, M5–M7 and V4–V6 rules

### 2026-12-29

- **Issue #424** (closed): Run the library and routed-counter LVS without flattening
- **PR #429**: Run the library and routed-counter LVS without flattening
- **Issue #409** (closed): Draw x2 and x4 versions of the inverter, buffer, NAND2 and NOR2
- **PR #416**: feat: x2/x4 drive variants of INV, BUF, NAND2 and NOR2 (issue #409)
- **PR #427**: chore(loom): resync installed Loom to v0.20.203
- **PR #423**: chore(loom): resync installed Loom to v0.20.200

### 2026-12-28

- **PR #422**: chore(loom): resync installed Loom to v0.20.199
- **PR #420**: chore(loom): resync installed Loom to v0.20.196
- **PR #418**: Draw a scan flip-flop (SDFHQNx1) and route the scan counter
- **PR #415**: Draw LVT and SLVT variants of five cells and add controls for their threshold rules
- **PR #419**: refactor(design): reuse frame for FILLER2 and FILLER4, forwarding rail label x
- **PR #414**: probe: pinned klt characterize on DFFHQNx1 and DHLx1 — clock-to-output yes, setup/hold no (#412)
- **Issue #411** (closed): Draw a scan flip-flop and use it in the routed counter
- **Issue #410** (closed): Draw LVT and SLVT versions of five cells and add controls for their threshold rules
- **Issue #413** (closed): Reuse frame for FILLER2 and FILLER4 while preserving rail label positions
- **Issue #412** (closed): Find out whether the pinned klt can characterize the flip-flop and the latch, and record the answer

### 2026-12-27

- **PR #408**: chore(loom): resync installed Loom to v0.20.192

### 2026-12-26

- **PR #406**: chore(loom): resync installed Loom to v0.20.187
- **PR #405**: chore(loom): resync installed Loom to v0.20.186

### 2026-12-25

- **PR #402**: verification: DRC controls for 30 unexercised LIG/LISD/select/SDT/V0 rules
- **PR #404**: chore(loom): resync installed Loom to v0.20.184
- **Issue #398** (closed): Add DRC controls for the 30 unexercised LIG, LISD, NSELECT, PSELECT, SDT and V0 rules
- **PR #380**: feat: cross-check fin and gate origins in DRC case 5
- **Issue #377** (closed): DRC case 5: run the deck opt-in FIN.GRID.1 and GATE.GRID.1 beside the scripted grid check, and add a fin control
- **Issue #138** (closed): [title redacted]
- **PR #400**: Re-take T1 item 7 post-layout records on the current layouts, in klt pex testbench mode
- **Issue #397** (closed): Re-take the T1 item 7 post-layout records: five of the 18 describe layouts that changed on 2026-12-05

### 2026-12-24

- **PR #394**: chore(loom): resync installed Loom to v0.20.176

### 2026-12-23

- **PR #379**: fix(lvs): anchor per-cell pin names and check pin swaps
- **Issue #376** (closed): LVS: a per-cell match does not check pin names; anchor top-level pins and add a pin-swap control

### 2026-12-22

- **PR #389**: chore(loom): resync installed Loom to v0.20.165
- **PR #387**: chore(loom): resync installed Loom to v0.20.164
- **PR #386**: refactor(verification): select shipped cells from the pinned GDS
- **Issue #381** (closed): Retire shipped per-cell scratch copies using klt 0.10.0 top selection
- **PR #383**: feat(verification): negative controls for 33 routing-layer rule ids
- **Issue #378** (closed): Negative controls for the 33 unexercised routing-layer rule ids the routed counter draws (M1 to M4, V1 to V3)

### 2026-12-21

- **PR #375**: docs: refresh the roadmap to 2026-12-21

### 2026-12-20

- **Issue #373** (closed): Use one exact klt requirement for CI and routed signoff
- **PR #374**: refactor: pin klt in one requirements file shared by CI and signoff
- **PR #371**: fix(integration): strap the counter8 PDN and guard pin-bar via ends
- **Issue #368** (closed): Routed counter8 fails spec items 3 and 4 on its own geometry: an open VDD grid and one V1 landing
- **PR #369**: feat(integration): stream out the routed counter8 and run klt drc/lvs
- **Issue #367** (closed): Merge routed counter8 GDS from OpenROAD DEF and run klt drc and klt lvs integration checks

### 2026-12-17

- **Issue #364** (closed): Share negative-control input construction between regression and replay
- **PR #365**: refactor: build negative-control inputs from one shared builder
- **PR #363**: Bump Repo Skills 0.26.1 -> 0.29.20

### 2026-12-16

- **PR #362**: chore(loom): resync installed Loom to v0.20.144
- **PR #359**: chore(loom): resync installed Loom to v0.20.136

### 2026-12-13

- **PR #357**: chore(loom): resync installed Loom to v0.20.125

### 2026-12-10

- **PR #356**: docs(integration): document flowctl_par.txt as archived at 782f1e11
- **PR #350**: fix(lef): claim a pin's whole own-net M1 as port geometry
- **Issue #177** (closed): integration/flowctl_par.txt records a par_counter8.tcl sha256 that no file in the tree has
- **Issue #167** (closed): write_lef: obs_m1 still emits a pin's own-net M1 as obstruction for 20 pins (the M1 half of #122)
- **PR #354**: test(lef): assign synthetic M2 to the declared port net
- **PR #349**: test(lef): isolate the neighbour-port access-point control
- **PR #352**: feat(verification): check LEF M2 port rects against extracted net identity
- **PR #351**: feat(integration): record routed DEF nets for five #122 pin-access terminals
- **Issue #353** (closed): Fix the neighbour-port LEF control failing signoff on main
- **Issue #164** (closed): check_lef access_point ignores other pins' M2 port shapes, so a via point that would short two nets counts as clear
- **Issue #166** (closed): check_lef: nothing verifies a pin's PORT M2 is actually that pin's net
- **Issue #238** (closed): integration: record routed DEF net names for five #122 pin-access terminals
- **PR #161**: fix(lef): emit a pin's own net M2 as port geometry, not obstruction
- **Issue #280** (closed): check_lef access_point: model the full 18 nm V1 cut, not just its centre
- **Issue #122** (closed): Library: several signal pins have no routable access point, so OpenROAD detailed routing cannot complete (DRT-0073)

### 2026-12-08

- **PR #346**: chore(loom): resync installed Loom to v0.20.112

### 2026-12-07

- **PR #345**: chore(loom): resync installed Loom to v0.20.108
- **PR #344**: ci: parallelize per-cell/control regression runs and add PR concurrency
- **PR #343**: chore(loom): resync installed Loom to v0.20.103
- **PR #342**: feat(evidence): re-take the DRC/LVS record under the CI-pinned klt 0.10.0
- **Issue #110** (closed): Re-take the full DRC/LVS regression record under the CI-pinned klt 0.9.0
- **PR #340**: chore(loom): resync installed Loom to v0.20.101
- **Issue #323** (closed): Share case reporting across the GDS, CDL and tier-floor negative controls

### 2026-12-06

- **PR #324**: refactor: report negative-control cases through one shared reporter
- **Issue #234** (closed): Widen the NAND2x1 series nMOS stack to the shipped x1 fall drive, or record the divergence
- **PR #253**: docs: record NAND2x1 three-fin series-stack convention (decision 0015)

### 2026-12-05

- **PR #334**: fix(layout): end-cap the 17 M1 stripe ends that carry a V1 flush (V1.M1.EN.1)
- **Issue #333** (closed): Five drawn cells fail V1.M1.EN.1 under the klt 0.10.0 deck: 17 V1 cuts land flush with the end of an 18 nm M1 stripe
- **PR #335**: chore(loom): resync installed Loom to v0.20.92

### 2026-12-04

- **PR #331**: chore(loom): resync installed Loom to v0.20.87
- **PR #327**: chore(loom): resync installed Loom to v0.20.86
- **PR #325**: chore(loom): resync installed Loom to v0.20.84

### 2026-12-03

- **PR #320**: fix: pin every GDS layout used for characterization area
- **Issue #319** (closed): Use one GDS input list for characterization area and hash pinning
- **PR #316**: refactor: build the abutment self row from one definition
- **Issue #315** (closed): Define the three-filler abutment row once for regression and replay
- **PR #312**: refactor: share the DRC request and verdict for negative controls
- **PR #313**: refactor: share the klayout_tools test double across generator suites
- **PR #306**: refactor: share corner-report reduction across both summarisers
- **Issue #309** (closed): Share the DRC negative-control verdict for injected and abutted layouts
- **Issue #310** (closed): Reuse the BSIM-CMG test double in the corner request tests
- **Issue #305** (closed): Share corner-report reduction and record-check helpers across summarize.py, summarize_seq.py, and test_corners.py
- **PR #291**: refactor: share one BSIM-CMG prep module across the SPICE generators
- **Issue #290** (closed): Consolidate duplicated BSIM-CMG netlist/model adaptation and .SUBCKT pin parsing across verification scripts

### 2026-12-02

- **PR #303**: refactor: drop pure-helper re-exports from run_regression
- **PR #297**: test: reuse mapping_children for jobs in merge-queue self-test
- **PR #299**: test: clean up regression scratch directories after each test
- **PR #301**: test: import characterization helpers once and clean up scratch dirs
- **Issue #298** (closed): Remove pure-helper compatibility re-exports left in run_regression.py by the #285 split
- **Issue #295** (closed): Reuse the workflow mapping reader so YAML comments cannot hide jobs from the merge-queue self-test
- **Issue #293** (closed): Consolidate regression test scratch setup and clean up the temporary trees
- **Issue #296** (closed): Remove importlib re-loaders and clean up leaked scratch trees in verification/characterization/test_characterization.py
- **PR #294**: refactor: remove dead duplicate q() shadowing regression_summary
- **Issue #288** (closed): run_regression.py keeps a dead duplicate of q() that shadows the regression_summary import
- **PR #287**: refactor: split run_regression.py into case, summary and verify modules
- **Issue #285** (closed): Split verification/run_regression.py into sibling modules and remove dead fired_by_controls

### 2026-11-30

- **PR #145**: fix: correct drifted decision-record enumeration and item-9 klt pin in attested evidence
- **PR #274**: chore(loom): resync installed Loom to v0.20.59
- **Issue #120** (closed): Docs: stale decision-record enumeration in spec/stdcells.md, and the declared 0.8.0 pin in t1-item9-inventory.json

### 2026-11-29

- **Issue #277** (closed): Guide docs tick hand-rendered WORK_PLAN's plan-body region and wrote free prose into the #14204 receipt slot (PR #276)

### 2026-11-28

- **PR #272**: chore: resync installed Loom surfaces

### 2026-11-26

- **PR #269**: test: cover non-square Liberty table decoding and lookup
- **Issue #268** (closed): Commit a regression test for the shared Liberty decode_table() and record the probe as a consumer
- **PR #266**: refactor: share Liberty timing-table decoding across the TT probe and budgets
- **Issue #264** (closed): Share Liberty timing-table decoding between the TT probe and corner budgets
- **PR #265**: refactor: share Yosys mapping and 18-cell check between sim smoke and PAR driver
- **Issue #262** (closed): Share the Yosys mapping and 18-cell check between simulation and place-and-route
- **PR #260**: refactor: retain only envelope input paths when indexing a record for --verify
- **Issue #259** (closed): Retain only input paths when indexing DRC/LVS envelopes for --verify

### 2026-11-25

- **PR #257**: test: replace exec(compile) harness and duplicate klayout.db stub with klt_helper.main
- **Issue #256** (closed): Remove pre-#151 exec(compile) workarounds and duplicate klayout.db stub in verification/test_run_regression.py

### 2026-11-23

- **PR #250**: docs: name item 6's added notes in decision 0013's signoff-diff account
- **Issue #246** (closed): decision 0013's Consequences overstates the signoff-record diff (omits item 6 notes)
- **PR #247**: refactor: source sim_env.sh in the characterize-tt probe driver
- **PR #244**: chore: drop vendored design-evidence tiers checklist; grade from the pinned wheel
- **PR #241**: refactor: promote shared sim-driver scaffolding into verification/sim_env.sh
- **PR #235**: test(probe): attribute the NAND2x1 cell_fall gap to the drawn n-stack sizing
- **Issue #245** (closed): Adopt verification/sim_env.sh in verification/probes/characterize-tt/run.sh
- **Issue #133** (closed): Drop the vendored design-evidence-tiers.md: a second, already-stale pin to klayout-tools that the pinned wheel already ships
- **Issue #240** (closed): Consolidate duplicated PDK-fetch and OSDI shell scaffolding across verification drivers
- **Issue #232** (closed): characterize-tt probe: find why NAND2x1 cell_fall is 1.11 to 1.82 times the shipped value while INVx1 is within about 10 percent

### 2026-11-18

- **PR #230**: ci: run the signoff workflow on merge_group
- **Issue #228** (closed): Merge queue: add the merge_group trigger and adapt the PR-metadata gates
- **PR #225**: ci: run full-regression when its gate job fails, not skip it
- **Issue #222** (closed): full-regression is skipped, not run, when its path-gate job itself fails
- **PR #224**: docs: list docs/ in README repo layout, refresh t1-item10 envelope
- **PR #220**: ci: path-gate full-regression on PRs to its actual inputs
- **Issue #223** (closed): README 'Repo layout' index omits the new top-level docs/ directory
- **Issue #200** (closed): full-regression is not in the required-status-checks ruleset, so the forge does not enforce it

### 2026-11-17

- **PR #218**: test(par): quote the first matched output line in negative-control PASS records
- **Issue #188** (closed): integration/negctl_par.txt records which pattern matched, not the line that matched
- **PR #216**: chore(loom): resync installed Loom to v0.19.1306
- **PR #212**: fix: pin Klt._helper subprocess cwd to the repo root
- **PR #215**: test: pin the selftest expect dict's coverage to every discovered non-klt suite
- **PR #214**: fix: count zero-check FAILs out of the selftest gate's suites-ran numerator
- **PR #211**: fix: return a 3-tuple from run_suite's OSError path so callers can unpack it
- **PR #208**: fix: anchor selftest-gate skip parse to the summary tail and count never-ran suites out of the numerator
- **PR #206**: fix: run_selftests resolves klt's interpreter via klt_interp.klt_python
- **PR #205**: fix: selftest gate reddens all-skipped suites and derives flags from docstrings
- **PR #204**: Consolidate three klt shebang resolvers into one shared module
- **PR #199**: ci: run the self-test gate in the signoff workflow
- **Issue #192** (closed): verify(): derived_plan passes one repo-relative lib path, so --verify only resolves it from the repo root
- **Issue #209** (closed): run_selftests self-test: assert the expect dict covers every discovered non-klt suite
- **Issue #213** (closed): run_selftests gate: a FAIL that executed zero checks still counts into the `N/M suites ran` numerator
- **Issue #210** (closed): run_selftests: run_suite()'s OSError path returns a bare 1 where callers unpack a 3-tuple
- **Issue #207** (closed): run_selftests gate: skip-count parse is unanchored and the suites-ran numerator counts a suite that never ran
- **Issue #203** (closed): Consolidate the fourth shebang resolver: run_selftests.py klt_interpreter()
- **Issue #169** (closed): run_selftests.py: a suite whose tests all unittest-skip is reported PASS, so a skipped negative control looks like a passing one
- **Issue #190** (closed): Consolidate three copies of the klt-interpreter shebang resolver into one
- **Issue #146** (closed): Wire the collapsed self-test gate into CI: signoff.yml invokes no test_*.py

### 2026-11-16

- **PR #196**: ci: run the full-library regression pass in a separate job
- **Issue #186** (closed): CI never runs run_merged, run_library or family_coverage either: three sibling gates still behind not args.only
- **PR #197**: fix: check_gds_fresh klt_python() returns None on non-UTF-8 klt shebang
- **PR #143**: build: run all six self-tests as one package.json gate
- **Issue #179** (closed): check_gds_fresh.py: klt_python() crashes with UnicodeDecodeError instead of returning None when klt's first line is not UTF-8
- **Issue #129** (closed): Collapse the package.json test/check alias chain onto one gate that runs all six self-test files
- **PR #193**: docs: keep the openroad mount check deliberately duplicated in both drivers
- **PR #191**: verify: regenerate derived inputs so --verify re-checks every envelope
- **PR #185**: refactor: route a7s_common's five literal V1 boxes through the v1 helper
- **PR #184**: fix(lef): run the library-wide LEF gate under --only
- **PR #183**: fix: widen COLUMNS for yosys children and fail fast on OpenROAD-unmountable input paths
- **PR #181**: test(par): prove the unrouted-net readout can fire; fix the M1 power-port count
- **PR #180**: chore: ignore pnpm entry-point artifacts (node_modules/, pnpm-lock.yaml)
- **PR #178**: fix: resolve a klayout-capable interpreter for the GDS-freshness redraws
- **PR #176**: fix: record post-read_inputs OpenROAD stage refusals as refused:<stage>, not invalid input
- **PR #173**: refactor: make klt_helper importable and unit-test place's geometry
- **PR #172**: docs: link ROADMAP.md from the README maturity ladder
- **PR #168**: fix: guard valueless --repo/--interpreter in normalize_paths CLI; exercise the relative-prefix guard in its test
- **Issue #187** (closed): The OpenROAD mount-set rule is duplicated in two scripts (and a third is coming) — decide its home before it drifts
- **Issue #182** (closed): integration/ and sim/: the yosys callers deadlock under the worker TMPDIR, and the OpenROAD mount rule is undocumented
- **Issue #175** (closed): check_gds_fresh.py hard-codes -I in the per-cell redraw subprocess, so the documented local command cannot run where klayout is user-site-only
- **Issue #174** (closed): a7s_common: route the five literal 18x18 V1 boxes through the v1() helper (gate_contact:173 + gate_link's four)
- **Issue #170** (closed): Running the documented gate (pnpm run check:ci) drops untracked node_modules/ and pnpm-lock.yaml into the tree; neither is gitignored
- **Issue #163** (closed): CI never runs the LEF gate: run_regression.py's lef_check is skipped under --only
- **Issue #156** (closed): `--verify` cannot re-check any committed record: 541 of 581 envelopes drift on nondeterministic and uncommitted derived inputs
- **Issue #154** (closed): normalize_paths CLI: the relative-prefix test is vacuous, and a trailing flag crashes instead of printing usage
- **Issue #151** (closed): klt_helper.py is not importable: module-level sys.argv indexing blocks unit-testing its pure parts
- **Issue #150** (closed): integration/: the zero-unrouted-nets readout has no negative control, and the write-up miscounts the M1 power rects
- **Issue #149** (closed): integration/run_par.sh records an early-stage OpenROAD refusal as invalid-input (exit 1), not as a recorded refusal (exit 3)
- **Issue #139** (closed): Docs: ROADMAP.md is on main but nothing links it

### 2026-11-15

- **PR #171**: ci: floor the signoff tier at T1/met>=10 and accept grader exit 0 only
- **PR #165**: fix: rename gate_contact's v1 parameter to with_v1
- **PR #159**: manifests: content-hash harness helpers in T1 item 9 attestation
- **PR #153**: evidence: pin six unpinned harness/design scripts into T1 item 1 and 10
- **Issue #160** (closed): item 10 inventory description no longer enumerates its own hygiene list (five design/ harness scripts)
- **Issue #155** (closed): signoff CI cannot catch a tier regression: exit 0-or-3 plus a record cmp passes a T1 -> null drop
- **Issue #144** (closed): Four harness/evidence scripts outside item 9 are unpinned, incl. item 2's own check command
- **Issue #142** (closed): Item 9 inventory does not content-hash klt_helper.py (nor check_lef.py / write_lef.py)
- **Issue #137** (closed): a7s_common: gate_contact's v1= parameter now shadows the module-level v1() helper
- **PR #158**: fix: cdl freshness --update no longer mints a null CDL hash; null recording is opt-in --device-less
- **PR #148**: feat(verification): report incidentally-exercised rule ids, pin four select/WELL ids
- **PR #123**: integration: record OpenROAD P&R of counter8 refusing at detailed_route
- **Issue #136** (closed): check_cdl_fresh.py --update can silently record a device-bearing cell as device-less
- **Issue #134** (closed): Four rule ids left the unexercised list as incidental fires, with no targeted control to keep them there
- **Issue #109** (closed): Integration design: place and route counter8 with OpenROAD and record the run
- **PR #152**: refactor: promote the klt record path-normalizer to a shared verification module
- **PR #141**: refactor(verification): extract the klt helper string into klt_helper.py
- **PR #132**: refactor: hoist gate_link and v1 into a7s_common, re-pair T1 item 1 evidence
- **Issue #119** (closed): Two copies of the klt record path-normalizer, one of them inside a concluded probe directory
- **Issue #117** (closed): Extract the 156-line HELPER string in run_regression.py into a sibling script file
- **Issue #114** (closed): Hoist the duplicated draw-script geometry helpers (gate_link, v1) into a7s_common.py
- **PR #135**: refactor: share one place-and-DRC body across the regression's case runners
- **PR #130**: feat: flag an unrecorded draw script in the CDL freshness check
- **PR #126**: refactor: one shared klt sim request builder for both corner-sweep halves
- **Issue #125** (closed): Hoist the duplicated klt sim corner-matrix request envelope into one shared builder
- **Issue #116** (closed): check_cdl_fresh.py promises to flag an unrecorded draw script and does not: drop the clause or implement it
- **Issue #115** (closed): Collapse the three duplicated place-and-DRC blocks in run_regression.py

### 2026-11-14

- **PR #118**: docs: correct stale README, spec and CLAUDE.md claims against the committed records
- **Issue #112** (closed): Docs: README, verification/README, spec/README and CLAUDE.md statements that no longer match the tree
- **PR #131**: feat(verification): negative controls for eleven unexercised FEOL rule ids
- **PR #128**: refactor: one Liberty expression parser, with a tested &/^ precedence
- **PR #127**: refactor: one definition of the AOI22/OAI22 blocks the XOR cells redraw
- **Issue #121** (closed): Remove the duplicated AOI22/OAI22 geometry blocks pasted into the XOR2x1 and XNOR2x1 draw scripts
- **Issue #113** (closed): Consolidate the two Liberty expression evaluators: they document different & / ^ precedence
- **Issue #111** (closed): Negative controls for the eleven unexercised ACTIVE, FIN, GATE and GCUT rule ids
- **PR #108**: docs: roadmap as of 2026-11-13

### 2026-11-13

- **Issue #3** (closed): Track the gap to T1 (klayout-tools design-evidence-tiers.md)

### 2026-11-12

- **PR #104**: Bump Repo Skills 0.25.10 -> 0.26.1

### 2026-11-09

- **PR #102**: refactor(gds): share one GDSII boundary reader between Liberty and characterization
- **Issue #101** (closed): Consolidate duplicated GDS boundary readers (liberty_common vs gds_bbox)
- **PR #100**: refactor(verification): share one logic table between SPICE-request generators
- **Issue #98** (closed): Consolidate duplicated cell boolean-function tables across 4 scripts
- **PR #97**: refactor: share corner-sweep driver and Liberty budget scaffolding
- **Issue #94** (closed): Dedup item-5 corner-sweep drivers and Liberty budget scripts

### 2026-11-08

- **PR #95**: feat(verification): characterization report generator and item 8 envelope
- **PR #93**: feat(verification): TT/FF/SS sweep of DFFHQNx1 and DHLx1, wire T1 item 5
- **PR #92**: test(corners): add INVx1_slow timing control that fires the tpd limit
- **Issue #90** (closed): verification: make the corner-matrix negative control fail on timing, not only on level
- **Issue #86** (closed): T1 item 5 (corner verification): sequential cells' clock-to-Q, setup and hold per corner, and manifest wiring
- **Issue #85** (closed): T1 item 8 (characterization report): aggregated per-corner report with generic evidence envelope
- **Issue #82** (closed): T1 items 5, 7 and 8 have no open work (8 of 11 met)
- **PR #88**: feat(verification): TT/FF/SS corner-matrix sweep of the combinational cells (decision 0011)
- **Issue #83** (closed): T1 item 5 (corner verification): TT/FF/SS corner-matrix sim of the combinational cells with per-corner timing margin

### 2026-11-07

- **PR #87**: feat(verification): klt pex per drawn cell at TT, cited for T1 item 7
- **Issue #84** (closed): T1 item 7 (post-layout): klt pex per drawn cell at TT with body-bias disclosure, bound into the manifest
- **PR #79**: Bump Repo Skills 0.25.1 -> 0.25.10

### 2026-11-06

- **PR #77**: feat: add klt characterize TT probe on drawn INVx1 and NAND2x1
- **Issue #76** (closed): Probe klt characterize at TT 0.70 V / 25 C on the drawn INVx1 and NAND2x1, vs shipped

### 2026-11-05

- **PR #74**: test: add negative control for the GDS redraw freshness check
- **Issue #73** (closed): Follow-on from PR #72: negative control for check_gds_fresh.py; file multi-stream --attest gap
- **PR #72**: feat(signoff): attest T1 item 2 over the 22-cell library under klt 0.9.0
- **Issue #50** (closed): T1 item 2 (layout): re-attest over the full target cell set
- **PR #70**: feat: generate and check LEF views for the 22 drawn cells
- **Issue #65** (closed): Generate and check LEF views for the 22 drawn cells (spec "Views": LEF is target)
- **PR #69**: feat: add structural Liberty view and Yosys counter mapping smoke
- **Issue #66** (closed): Write the structural Liberty view (pins, functions, areas, no timing) and prove Yosys maps to it
- **PR #68**: docs: point README status at the signoff record
- **Issue #67** (closed): README status and maturity position are stale: say all 22 cells are drawn and checked

