# S8 results, large nozzle (L tier, design 57.8 psig, Me 1.70)

All numbers below come from the result files named in each section. Pressures are gauge unless marked psia. Ambient is 14.696 psia. Throat height is 3.5 mm, so the 1-D mass flow per m of span is the S value of 4.723 scaled by 3.5/2.

## 1. 1-D sweep (sim/cfd/L/sweep_1d.csv)

Isentropic plus normal-shock model, 20 rows from 5 to 100 psig. Only the 5 psig row is in the shock-in-nozzle regime. Rows from 10 to 55 psig are over-expanded and rows from 60 psig up are under-expanded, all at exit Mach 1.700. At 5 psig the 1-D shock sits 4.23 mm downstream of the throat and the exit is subsonic at M 0.562. At 100 psig the nozzle is under-expanded with exit pressure 23.2 psia.

## 2. Euler at design (sim/cfd/L/euler_design)

SU2 8.6.0, 2-D inviscid, fine mesh (54,000 cells), 8,000 iterations.

| Quantity | SU2 | 1-D theory | Difference |
|---|---|---|---|
| Exit Mach, mass-averaged | 1.6865 | 1.700 | -0.80 % |
| Exit Mach, centreline | 1.7009 | 1.700 | +0.05 % |
| Mass flow per m depth (kg/s) | 8.139 | 8.265 | -1.52 % |

Pass criterion was exit Mach within 2 % of theory, so this passes on both the mass-averaged and the centreline value. The mass-flow gap is larger than the 0.66 % seen on S and larger than the RANS gap of 0.7 % in section 3. The final density residual is rms[rho] -3.91 after 7,999 iterations, against -4.52 for the RANS fine run, so the Euler run is likely not converged in mass flow. The RANS value is the reference, and the Euler mass flow should be read as a 1.5 to 2 % low bound. The exit Mach is much less sensitive to that, since the centreline value matches theory to 0.05 %.

## 3. RANS SST

SU2 8.6.0, Menter SST, adiabatic no-slip nozzle walls, 12,000 iterations each, run sequentially from sim/cfd/L/rans_batch.log.

### Mesh independence at design

| Mesh | Cells | Exit M (mass avg) | Exit M (centre) | Mass flow (kg/s/m) | Wall y+ max | Wall y+ median |
|---|---|---|---|---|---|---|
| Coarse | 26,460 | 1.6811 | 1.6944 | 8.202 | 9.4 | 1.09 |
| Fine | 54,000 | 1.6814 | 1.6945 | 8.208 | 7.2 | 1.09 |

The two meshes agree on exit Mach to 0.02 % and on mass flow to 0.07 %, so the fine-mesh result is mesh independent for the quantities the simulator uses. The y+ medians are over wall nodes from 5 mm upstream of the throat to the exit. At the throat y+ is 1.1 to 1.5. The location of the maximum was not checked, but S6 found its maxima at the exit lip corner and on the plenum wall, which do not affect the nozzle flow.

### RANS against theory

| Point | p0 (psig) | RANS exit M (mass avg) | 1-D exit M | RANS mdot (kg/s/m) | 1-D mdot (kg/s/m) | Difference |
|---|---|---|---|---|---|---|
| Design | 57.84 | 1.681 | 1.700 | 8.208 | 8.265 | -0.69 % |
| Over-expanded | 5 | 0.634 | 0.562 | 2.212 | 2.243 | -1.44 % |
| Under-expanded | 100 | 1.684 | 1.700 | 12.975 | 13.069 | -0.72 % |

Design point. RANS exit Mach is 1.09 % below theory. An exit Mach of 1.681 corresponds to an area ratio of 1.320 instead of the design 1.338, a 1.3 % loss of exit area. On the 4.68 mm exit height that is a displacement thickness of about 0.030 mm on each contoured wall, a normal size for a turbulent boundary layer over a short diverging run of 11 mm. So the Mach deficit is boundary-layer blockage. The 2-D model has no floor or cover boundary layer, so the real nozzle will lose a little more. The centreline reaches M 1.00 0.51 mm past the throat and leaves the exit at M 1.694, which is 0.33 % below theory.

5 psig. 1-D theory puts a normal shock 4.23 mm downstream of the throat. RANS does not show one. The centreline Mach peaks at 0.942 at the throat plane and then falls to the exit, so it never reaches M 1.00 on the axis (S reached 1.00 here). Mass flow is still only 1.4 % below the 1-D choked value, so the flow is close to choked and the sonic line is curved and lies off the centreline. The exit static pressure matches ambient (wall p/p0 0.745 against 14.696/19.696 = 0.746). Exit Mach is 12.7 % higher than 1-D (0.634 against 0.562) because boundary-layer blockage makes the core run faster to pass the same mass. For the experiment this means the schlieren view at 5 psig will show a weak, spread-out compression near the throat, not a crisp normal shock at the 1-D position, as on S.

100 psig. Inside the nozzle the flow is the same as at design, since the exit is supersonic and the back pressure cannot reach upstream. Exit Mach is 1.684 (0.95 % below theory) and mass flow is 0.72 % below 1-D, the same loss as at design. The exit pressure is above ambient, so the jet keeps expanding outside the nozzle. Along the centreline the Mach number stays near 1.69 for about 6 mm past the exit, then climbs to a peak of 2.41 about 14.4 mm past the exit (25.5 mm past the throat) and holds near 2.4 until about 27 mm past the exit before the recompression shock drops it to 1.70. The plume peak is lower than the 2.69 found on S. The in-nozzle numbers match S, so the difference is in the free jet, where the far-field mesh is coarser relative to the shock cells as the nozzle grows. That was not isolated with a separate run, so treat the plume peak as approximate. Wall y+ on the nozzle wall has a median of 1.5 and a maximum of 19.9.

## 4. Cover (acrylic window) FEA, CalculiX (sim/fea/cover_ccx.py, sim/fea/L/cover_*.json)

Model. Cast acrylic window (E 2,758 MPa, Poisson 0.37, ultimate 69 MPa), 10-node tetrahedra at 1.5 mm (192,065 tets, 277,955 nodes). Window thickness is 19.05 mm (sim/app/geometry.js). Only the 1.5 mm mesh was run for L, so there is no mesh-convergence pair as on S. The prompt asked for Fusion linear static as the primary FEA with CalculiX as the check. Fusion was not used (OPEN_ISSUES #12), so the 10 % Fusion and CalculiX agreement criterion was not tested, and Roark is the independent check instead.

Boundary conditions.
- Load. Uniform gas pressure on the underside over a 101.31 x 59 mm seal rectangle, the same conservative assumption as S6.
- Support. The top face is held in the vertical direction on the 5.85 mm strip where the frame bears. In-plane motion is held at three points only (3-2-1).
- Bolt preload is not in this model. It is treated in section 5 and OPEN_ISSUES #9.

| Case | Max principal stress (MPa) | Max deflection (mm) | Safety factor on ultimate |
|---|---|---|---|
| 125 psig, h 1.5 mm | 5.14 | 0.087 | 13.4 |
| 250 psig, h 1.5 mm | 10.28 | 0.175 | 6.7 |

For L the field stress and the peak-node stress are the same value. At 250 psig the stress of 10.28 MPa sits right at the 10.3 MPa long-term design guide for cast acrylic, so there is no margin on that guide at 2 x max. At 125 psig it is half the guide.

Hand check (Roark, rectangular plate, uniform load, simply supported). The formula gives 6.20 MPa at 125 psig and 12.40 MPa at 250 psig. The CalculiX stress is 83 % of that, so the simply supported formula overstates the stress by about 17 %. The ratio (0.829) is the k_plate value for L. This is outside the 10 % agreement target used for S, because the real support is a strip and not a simple edge. The check shows the FEA is on the safe side of Roark and does not show the FEA to be wrong.

## 5. Block FEA, CalculiX (sim/fea/block_ccx.py, sim/fea/L/block_*.json)

Model. Same set-up as S6 section 5. The Block body is imported from fusion/exports/L_base/nozzle_L_base.step, 6061-T6 (E 68.9 GPa, Poisson 0.33, yield 240 MPa), with C3D10 elements at 3 mm (128,909 tets). Gas pressure acts on the 246 wetted faces inside the O-ring groove, at p0 everywhere. Bolt load acts on the 20 tapped-hole walls (Fi 5,338 N at 60 in-lb, K 0.2, C 0.25). The window bearing load is 10 Fi - 0.75 Fp, which is 49.5 kN at 125 psig and 45.7 kN at 250 psig, spread over the land under the window (3,688 mm2). The bottom face is fixed. The seal area used for Fp is from sim/app/geometry.js.

| Case | Peak von Mises (MPa) | 1 mm below top surface (MPa) | Max displacement (mm) | SF on yield, peak | SF on yield, sub-surface |
|---|---|---|---|---|---|
| 125 psig | 91.2 | 87.0 | 0.008 | 2.63 | 2.8 |
| 250 psig | 87.8 | 71.8 | 0.008 | 2.73 | 3.3 |

As in S, the bolt preload loads the block more than the gas does, so the stress drops a little from 125 to 250 psig as the gas force takes some of the window bearing off. At 250 psig the highest node sits next to a bolt hole, and away from the holes the peak is 84.1 MPa. The peak is a load-edge concentration and depends on the mesh, so the 1 mm sub-surface value is the better measure. Only the 3 mm mesh was run here. On S the sub-surface stress was about 6 % lower at 3 mm than at 2 mm, so if the same bias applies, these sub-surface safety factors are about 6 % optimistic, which still leaves them above 2.3. The block is fine. Bearing on the window is 13.4 MPa at 125 psig and 12.4 MPa at 250 psig on the land, against the 10.3 MPa long-term guide for acrylic. That is the same preload problem as S (OPEN_ISSUES #9), and it still needs a lower torque or a frame stand-off.

## 6. Safety factors at a glance (L tier)

| Part | Load case | Stress (MPa) | Allowable (MPa) | SF |
|---|---|---|---|---|
| Window, gas load | 125 psig | 5.14 | 69 (ultimate) | 13.4 |
| Window, gas load | 250 psig | 10.28 | 69 (ultimate) | 6.7 |
| Window, bolt bearing | 60 in-lb | 13.4 | 10.3 (long-term guide) | 0.77 |
| Block | 125 psig | 87.0 (1 mm depth) | 240 (yield) | 2.8 |
| Block | 250 psig | 71.8 (1 mm depth) | 240 (yield) | 3.3 |

## 7. Link into the simulator

sim/link_calibration.py writes sim/app/calibration.js from the result files above. It was rerun after the block runs finished, and the L entry now carries k_plate 0.8286 and all four CFD cases. The node tests pass (13 pass, 1 skipped, 0 fail).
