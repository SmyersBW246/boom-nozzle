# Review verdicts
| Stage | Round | Reviewer model | Verdict | Notes |
|---|---|---|---|---|
| S1 research | 1 | Sonnet subagent | PASS | 14 DOIs re-fetched OK; numbers match. Minor: verify R1 Stachiw + R2 Lexan datasheet in S2 (search-summary only); R3 Summerfield not opened; add plenum sizing / supply capacity guidance in S2 |

## S2 design basis, round 1 (Sonnet reviewer, 2026-12-20 15:25 ET): PASS
- All 6 gate criteria hold; 40+ numbers spot-checked against design_calc_out.md, no mismatches; equations correct.
- Minor items applied: units for 0.0404 constant; target band stated for BL Mach drop; R5 source wording (Wikipedia citing ASTM B209).

## S3 Fusion model, round 1 (Sonnet reviewer, 2026-12-20 15:35 ET): PASS
- Round 1 flagged criterion 4: it read frame_gap as lifting the gland, which would give about 15.6% squeeze. Rebutted: the window sits directly on the block top (z=0), the groove is in the block top, and the frame gap is outside the seal stack. Reviewer confirmed gland 1.956 mm, squeeze 25.2%, Parker DC 4-2 OK. Final verdict: PASS on criteria 1-6.
- A/A* error: S -0.026%, M -0.004%, L -0.005%. Regen S 4.5x7 and M 5.5x9 PASS. Param edit 6 -> 7 mm healthy. Taps suppressed. Bolt to window pocket 3.50 mm, bolt to channel 16.8 mm.
- Minor: L_conv in build reports (S 22.93, L 40.12) differs from design_calc_out (S 20.78, L 36.37). The likely cause is throat arc tangency, and it is undocumented (OPEN_ISSUES #5).

## S4 CAM, round 1 (Sonnet reviewer, 2026-12-20 19:30 ET): PASS with one open check
- Tools PASS (TOOL-11 catalog tools named), finish radius PASS (1/8 flat r 0.0625 in, 3/16 for L, limit 0.9 x 0.1575 in), feeds PASS, citations/departures PASS. Collision: all 21 ops ok per tier, Simulate with Collisions still to be run by a person in Fusion.
- Fixed: frame rough 4000 -> 3000 rpm (300 SFM HSS, PAR-01), feeds scaled, CAM rerun S/M/L clean and deliverables refreshed; per-tier Tool_list_<T>.csv added; S4_plan.md M inlet corrected to 3/8 NPT; README notes tool consolidation.

## S5a plan, round 1 (Sonnet reviewer, 2026-12-20 ~20:10 ET): PASS
- Coverage PASS, sources PASS with caveats, table values PASS (all 9 entries to 4 s.f., boundaries 2.75/7.94/57.84 psig, C=0.0404, pitot 5.640).
- Fixed: equation numbers replaced by chapter refs (MCF numbering unverified), shock-matching equation written in M_e, PM and theta-beta-M written out, Roark alphas given, Sy min 240 MPa, thread-strip area at major dia, p_fail by bisection for all modes, failure tests via functions incl. above 150 psig, 4 s.f. tolerance.

## S5b round 1 (2026-12-20 ~23:50 ET), Sonnet reviewer
PASS. node --test sim/tests/: 13 pass, 1 skipped (Playwright DOM test; overlay hand-checked in browser: S, 0.125 in acrylic, p_fail 93.15 psig, off at 92.5, on at 94.0). test_cross.py: 2 pass. Spot checks correct: shock-in-nozzle closed form, joint separation and bolt load, Roark beta/alpha.
Findings: (1) K and C hard-coded, now shown in the equations panel with Shigley ref (fixed). (2) Friction does not feed back into Me, acceptable as ESTIMATE. (3) Install Playwright to run the DOM test automatically (open).

## S6 round 1 (2026-12-20 ~21:15 ET), Sonnet reviewer
PASS (conditional on doc fixes, all applied). Verified: Euler exit M -0.15 %, RANS coarse/fine within 0.02 % on M, 1-D mdot 4.7226 kg/s/m, AR 1.3376, Fi 5338 N, Roark long-plate 5.787 MPa, k_plate 0.7564, calibration.js has 4 S CFD cases, node tests 13 pass/1 skip, BCs and SFs documented, OPEN_ISSUES #9 reasoning sound.
Fixed: (1) block 125 psig row now the 2 mm run that matches block_125.json, 3 mm values noted as overwritten; (2) section 7 now says M k_plate 0.722, L 1; (3) Roark agreement stated as 2-6 %, frame-strip bearing area shown (1,437 mm2, 36 MPa), K scatter note added to #9. Fusion FEA replaced by Roark check per Brewster (OPEN_ISSUES #12).

## S7 (M) and S8 (L) round 1, 2026-12-20 ~23:20 ET: PASS (conditional on doc fixes, all applied)
- Reviewer, a fresh Sonnet agent, checked more than 25 numbers per file against result.json, cover and block json, and sweep_1d.csv.
- Fixes applied: S8 over-expanded -1.44 %, section 7 calibration text refreshed, Fusion not used noted (#12) plus the window thickness, block 3 mm mesh-bias caveat, and the plume peak difference from S explained as not isolated.

## S9 round 1, 2026-12-20: PASS
- Spot-checked 20+ numbers (RESULTS_S6/S7/S8, fea json, cfd result.json, design_calc_out.json, build_report.json): exit M, mdot deltas, cover and block stresses, SFs, A/A*, mdot g/s and scfm, thrust, bearing areas. All match.
- Fixed: S bolt-clamp row now shows 36 MPa under the frame strip (SF 0.29 vs 10.3) plus 26.5 MPa land (SF 0.39); S risk bullet states both. M and L rows labelled "land" (20.8, 13.4), since S7/S8 give land values only.
- Fixed: page 4 mass-flow row label (g/s and scfm), page 4 header wrap and heading spacing.
- PDF rebuilt, pages re-rendered to report/check/, all 4 viewed, no overlap or clipping.
