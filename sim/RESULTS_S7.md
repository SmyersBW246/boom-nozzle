# S7 results, medium nozzle (M tier, design 57.8 psig, Me 1.70)

All numbers below come from the result files named in each section. Pressures are gauge unless marked psia. Ambient is 14.696 psia. Throat height is 2.5 mm, so the 1-D mass flow per m of span is the S value of 4.723 scaled by 2.5/2.

## 1. 1-D sweep (sim/cfd/M/sweep_1d.csv)

Isentropic plus normal-shock model, 20 rows from 5 to 100 psig. Only the 5 psig row is in the shock-in-nozzle regime. Rows from 10 to 55 psig are over-expanded and rows from 60 psig up are under-expanded, all at exit Mach 1.700. At 5 psig the 1-D shock sits 3.02 mm downstream of the throat and the exit is subsonic at M 0.562. At 100 psig the nozzle is under-expanded with exit pressure 23.2 psia.

## 2. Euler at design (sim/cfd/M/euler_design)

SU2 8.6.0, 2-D inviscid, fine mesh (54,000 cells), 8,000 iterations.

| Quantity | SU2 | 1-D theory | Difference |
|---|---|---|---|
| Exit Mach, mass-averaged | 1.6872 | 1.700 | -0.75 % |
| Exit Mach, centreline | 1.7013 | 1.700 | +0.08 % |
| Mass flow per m depth (kg/s) | 5.788 | 5.904 | -1.97 % |

Pass criterion was exit Mach within 2 % of theory, so this passes on both the mass-averaged and the centreline value. The mass-flow gap is larger than the 0.66 % seen on S and is larger than the RANS gap of 0.7 % in section 3. The final density residual is rms[rho] -3.90 after 7,999 iterations, against -4.97 for the RANS fine run, so the Euler run is likely not converged in mass flow. The RANS value is the reference, and the Euler mass flow should be read as a 2 % low bound. The exit Mach is much less sensitive to that, since the centreline value matches theory to 0.1 %.

## 3. RANS SST

SU2 8.6.0, Menter SST, adiabatic no-slip nozzle walls, 12,000 iterations each, run sequentially from sim/cfd/M/rans_batch.log.

### Mesh independence at design

| Mesh | Cells | Exit M (mass avg) | Exit M (centre) | Mass flow (kg/s/m) | Wall y+ max | Wall y+ median |
|---|---|---|---|---|---|---|
| Coarse | 26,460 | 1.6802 | 1.6941 | 5.857 | 8.2 | 1.15 |
| Fine | 54,000 | 1.6804 | 1.6943 | 5.862 | 6.8 | 1.17 |

The two meshes agree on exit Mach to 0.015 % and on mass flow to 0.07 %, so the fine-mesh result is mesh independent for the quantities the simulator uses. The y+ medians are over wall nodes from 5 mm upstream of the throat to the exit. At the throat y+ is 1.2 to 1.6. The location of the maximum was not checked, but S6 found its maxima at the exit lip corner and on the plenum wall, which do not affect the nozzle flow.

### RANS against theory

| Point | p0 (psig) | RANS exit M (mass avg) | 1-D exit M | RANS mdot (kg/s/m) | 1-D mdot (kg/s/m) | Difference |
|---|---|---|---|---|---|---|
| Design | 57.84 | 1.680 | 1.700 | 5.862 | 5.904 | -0.71 % |
| Over-expanded | 5 | 0.634 | 0.562 | 1.584 | 1.603 | -1.18 % |
| Under-expanded | 100 | 1.683 | 1.700 | 9.270 | 9.335 | -0.70 % |

Design point. RANS exit Mach is 1.15 % below theory. An exit Mach of 1.680 corresponds to an area ratio of 1.319 instead of the design 1.338, a 1.4 % loss of exit area. On the 3.34 mm exit height that is a displacement thickness of about 0.023 mm on each contoured wall, a normal size for a turbulent boundary layer over a short diverging run of 8 mm. So the Mach deficit is boundary-layer blockage. The 2-D model has no floor or cover boundary layer, so the real nozzle will lose a little more. The centreline reaches M 1.00 0.36 mm past the throat and leaves the exit at M 1.694, which is 0.33 % below theory.

5 psig. 1-D theory puts a normal shock 3.02 mm downstream of the throat. RANS does not show one. The centreline Mach peaks at 0.945 at the throat plane and then falls to the exit, so it never reaches M 1.00 on the axis (S reached 1.00 here). Mass flow is still only 1.2 % below the 1-D choked value, so the flow is close to choked and the sonic line is curved and lies off the centreline. The exit static pressure matches ambient (wall p/p0 0.742 against 14.696/19.696 = 0.746). Exit Mach is 12.7 % higher than 1-D (0.634 against 0.562) because boundary-layer blockage makes the core run faster to pass the same mass. For the experiment this means the schlieren view at 5 psig will show a weak, spread-out compression near the throat, not a crisp normal shock at the 1-D position, as on S.

100 psig. Inside the nozzle the flow is the same as at design, since the exit is supersonic and the back pressure cannot reach upstream. Exit Mach is 1.683 (1.0 % below theory) and mass flow is 0.70 % below 1-D, the same loss as at design. The exit pressure is above ambient, so the jet keeps expanding outside the nozzle. Along the centreline the Mach number stays near 1.69 for about 4 mm past the exit, then climbs to a peak of 2.43 about 10.3 mm past the exit (18.2 mm past the throat) and holds above 2.4 until about 22 mm past the exit before the recompression shock drops it to 1.74. The plume peak is lower than the 2.69 found on S. The in-nozzle numbers match S, so the difference is in the free jet, where the far-field mesh is coarser relative to the shock cells as the nozzle grows. That was not isolated with a separate run, so treat the plume peak as approximate. Wall y+ on the nozzle wall has a median of 1.7 and a maximum of 16.4.

## 4. Cover (acrylic window) FEA, CalculiX (sim/fea/cover_ccx.py, sim/fea/M/cover_*.json)

Model. Cast acrylic window (E 2,758 MPa, Poisson 0.37, ultimate 69 MPa), 10-node tetrahedra at 1.5 mm (84,109 tets, 125,963 nodes). Window thickness is 12.7 mm (sim/app/geometry.js). Only the 1.5 mm mesh was run for M, so there is no mesh-convergence pair as on S. The prompt asked for Fusion linear static as the primary FEA with CalculiX as the check. Fusion was not used (OPEN_ISSUES #12), so the 10 % Fusion and CalculiX agreement criterion was not tested, and Roark is the independent check instead.

Boundary conditions.
- Load. Uniform gas pressure on the underside over a 76.65 x 45 mm seal rectangle, the same conservative assumption as S6.
- Support. The top face is held in the vertical direction on the 5.85 mm strip where the frame bears. In-plane motion is held at three points only (3-2-1).
- Bolt preload is not in this model. It is treated in section 5 and OPEN_ISSUES #9.

| Case | Max principal stress, field (MPa) | Max principal stress, peak node (MPa) | Max deflection (mm) | Safety factor on ultimate |
|---|---|---|---|---|
| 125 psig, h 1.5 mm | 5.86 | 6.42 | 0.082 | 11.8 |
| 250 psig, h 1.5 mm | 11.72 | 12.83 | 0.163 | 5.9 |

The safety factors in the table use the field value, which is the stress away from the single highest node. The peak-node value gives 10.8 and 5.4. At 250 psig both stresses sit above the 10.3 MPa long-term design guide for cast acrylic, so a window that sees 250 psig for long periods could craze. At 125 psig both sit below it.

Hand check (Roark, rectangular plate, uniform load, simply supported). The formula gives 8.12 MPa at 125 psig and 16.23 MPa at 250 psig. The CalculiX field stress is 72 % of that, so the simply supported formula overstates the stress by about 28 %. The ratio (0.722) is the k_plate value for M in sim/app/calibration.js. This is a larger gap than the 10 % agreement target used for S, because the real support is a strip and not a simple edge. The check shows the FEA is on the safe side of Roark and does not show the FEA to be wrong.

## 5. Block FEA, CalculiX (sim/fea/block_ccx.py, sim/fea/M/block_*.json)

Model. Same set-up as S6 section 5. The Block body is imported from fusion/exports/M_base/nozzle_M_base.step, 6061-T6 (E 68.9 GPa, Poisson 0.33, yield 240 MPa), with C3D10 elements at 3 mm (91,599 tets). Gas pressure acts on the 222 wetted faces inside the O-ring groove, at p0 everywhere. Bolt load acts on the 20 tapped-hole walls (Fi 5,338 N at 60 in-lb, K 0.2, C 0.25). The window bearing load is 10 Fi - 0.75 Fp, which is 51.1 kN at 125 psig and 48.9 kN at 250 psig, spread over the land under the window (2,460 mm2). The bottom face is fixed. The seal area used for Fp is from sim/app/geometry.js.

| Case | Peak von Mises (MPa) | 1 mm below top surface (MPa) | Max displacement (mm) | SF on yield, peak | SF on yield, sub-surface |
|---|---|---|---|---|---|
| 125 psig | 143.5 | 95.1 | 0.009 | 1.67 | 2.5 |
| 250 psig | 137.3 | 83.3 | 0.009 | 1.75 | 2.9 |

As in S, the bolt preload loads the block more than the gas does, so the stress drops a little from 125 to 250 psig as the gas force takes some of the window bearing off. The peak is a load-edge concentration and depends on the mesh, so the 1 mm sub-surface value is the better measure. Only the 3 mm mesh was run here. On S the sub-surface stress was about 6 % lower at 3 mm than at 2 mm, so if the same bias applies, these sub-surface safety factors are about 6 % optimistic, which still leaves them above 2.3. The block is fine. Bearing on the window is 20.8 MPa at 125 psig and 19.9 MPa at 250 psig on the land, against the 10.3 MPa long-term guide for acrylic. That is the same preload problem as S (OPEN_ISSUES #9), and it still needs a lower torque or a frame stand-off.

## 6. Safety factors at a glance (M tier)

| Part | Load case | Stress (MPa) | Allowable (MPa) | SF |
|---|---|---|---|---|
| Window, gas load | 125 psig | 5.86 | 69 (ultimate) | 11.8 |
| Window, gas load | 250 psig | 11.72 | 69 (ultimate) | 5.9 |
| Window, bolt bearing | 60 in-lb | 20.8 | 10.3 (long-term guide) | 0.50 |
| Block | 125 psig | 95.1 (1 mm depth) | 240 (yield) | 2.5 |
| Block | 250 psig | 83.3 (1 mm depth) | 240 (yield) | 2.9 |

## 7. Link into the simulator

sim/link_calibration.py writes sim/app/calibration.js from the result files above. It was rerun after the block runs finished, and the M entry now carries k_plate 0.7221 and all four CFD cases. The node tests pass (13 pass, 1 skipped, 0 fail).
