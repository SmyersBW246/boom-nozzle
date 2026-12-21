# S6 results, small nozzle (S tier, design 57.8 psig, Me 1.70)

All numbers below come from the result files named in each section. Pressures are gauge unless marked psia. Ambient is 14.696 psia.

## 1. 1-D sweep (sim/cfd/S/sweep_1d.csv)

Isentropic plus normal-shock model from 5 to 100 psig in 5 psig steps, with the design point and 125 psig added. Regime limits for S are 2.75 psig (choked, shock at the throat), 7.94 psig (shock at the exit plane) and 57.84 psig (design). At 5 psig the 1-D shock sits 3.22 mm downstream of the throat and the exit is subsonic at M 0.562. At 100 psig the nozzle is under-expanded with exit pressure 23.2 psia.

## 2. Euler at design (sim/cfd/S/euler_design)

SU2 8.6.0, 2-D inviscid, fine mesh (54,000 cells), 8,000 iterations.

| Quantity | SU2 | 1-D theory | Difference |
|---|---|---|---|
| Exit Mach, mass-averaged | 1.6974 | 1.700 | -0.15 % |
| Exit Mach, centreline | 1.6852 | 1.700 | -0.9 % |
| Mass flow per m depth (kg/s) | 4.692 | 4.723 | -0.66 % |

Pass criterion was exit Mach within 2 % of theory, so this passes. The centreline value is lower because the contour is a short method-of-characteristics-style bell, and the 2-D flow still carries a small non-uniformity at the exit plane. The mass-flow gap is the 2-D sonic line, which is curved at a throat whose wall radius is twice the throat half-height, so the discharge coefficient is below one by a fraction of a percent, as expected.

## 3. RANS SST

SU2 8.6.0, Menter SST, adiabatic no-slip nozzle walls, 12,000 iterations each, run sequentially from sim/cfd/S/rans_batch.log.

### Mesh independence at design

| Mesh | Cells | Exit M (mass avg) | Exit M (centre) | Mass flow (kg/s/m) | Wall y+ max | Wall y+ median |
|---|---|---|---|---|---|---|
| Coarse | 26,460 | 1.6812 | 1.6733 | 4.678 | 11.2 | 0.99 |
| Fine | 54,000 | 1.6808 | 1.6749 | 4.687 | 9.3 | 1.11 |

The two meshes agree on exit Mach to 0.02 % and on mass flow to 0.2 %, so the fine-mesh result is mesh independent for the quantities the simulator uses. On the nozzle wall from the converging section to the exit, y+ is 0.8 to 1.3 (1.23 at the throat). The higher maximum values sit at the sharp exit lip corner and on the plenum wall upstream, and neither affects the nozzle flow.

### RANS against theory

| Point | p0 (psig) | RANS exit M (mass avg) | 1-D exit M | RANS mdot (kg/s/m) | 1-D mdot (kg/s/m) |
|---|---|---|---|---|---|
| Design | 57.84 | 1.681 | 1.700 | 4.687 | 4.723 |
| Over-expanded | 5 | 0.638 | 0.562 | 1.260 | 1.282 |
| Under-expanded | 100 | 1.683 | 1.700 | 7.408 | 7.468 |

Design point. RANS exit Mach is 1.1 % below theory. An exit Mach of 1.681 corresponds to an area ratio of 1.320 instead of the design 1.338, a 1.3 % loss of exit area. On the 2.675 mm exit half-height that is a displacement thickness of about 0.036 mm on each contoured wall, which is a normal size for a turbulent boundary layer over a 5 mm diverging run at this Reynolds number. So the whole Mach deficit is boundary-layer blockage. The 2-D model has no floor or cover boundary layer, so the real nozzle will lose a little more (the S5 simulator estimate is Me_eff 1.66 to 1.67 for the 3-D channel).

5 psig. 1-D theory puts a normal shock 3.22 mm downstream of the throat. RANS reaches M 1.00 on the centreline 0.4 mm past the throat, then decelerates subsonically all the way to the exit, so there is no distinct supersonic run and no clean shock at 3.2 mm. At this pressure the 1-D pre-shock Mach is only about 1.2, and a shock that weak sitting on a boundary layer turns into a smeared compression that moves upstream toward the throat. The exit static pressure still matches ambient (wall p/p0 0.749 against 14.696/19.696 = 0.746). Exit Mach is higher than 1-D (0.638 against 0.562) because the separated-side boundary layer blocks part of the exit, so the core runs faster to pass the same mass. Mass flow is 1.8 % below 1-D, about the same loss as at design. For the experiment this means the schlieren view at 5 psig will show a weak, spread-out compression near the throat, not a crisp normal shock at the 1-D position. The simulator's shock-position readout should be read as the 1-D estimate with that caveat.

100 psig. Inside the nozzle the flow is the same as at design, since the exit is supersonic and the back pressure cannot reach upstream. Exit Mach is 1.683 (1.0 % below theory, the same boundary-layer loss as at design) and mass flow is 0.8 % below 1-D, which scales with p0 as it should. The exit pressure is above ambient, so the jet keeps expanding outside the nozzle. Along the centreline the Mach number climbs to 2.69 about 14.5 mm past the throat (9 mm past the exit), then drops through a recompression shock and starts the first shock-diamond cell. This is the under-expanded jet structure the schlieren system should show at high supply pressure. Wall y+ on the nozzle wall has a median of 1.3. The maximum of 18 sits on the single node at the exit lip corner, where the flow turns around a sharp edge, and does not affect the nozzle results.

## 4. Cover (acrylic window) FEA, CalculiX (sim/fea/cover_ccx.py, sim/fea/S/cover_*.json)

Model. The window is a 70.47 x 52.35 x 12.7 mm cast acrylic block (E 2,758 MPa, Poisson 0.37, ultimate 69 MPa), meshed with 10-node tetrahedra (C3D10). Two mesh sizes were run, 2.5 mm (15,000 tets) and 1.5 mm (63,600 tets).

Boundary conditions.
- Load. Uniform gas pressure on the underside, applied over the seal rectangle (63.3 x 38 mm, the area inside the O-ring groove centreline). Pressure outside the O-ring is ambient, so it carries no load. Using the full receiver pressure on the whole seal area is conservative, because only the plenum sees p0 and the pressure falls through the nozzle.
- Support. The top face is held in the vertical direction on the 5.85 mm strip where the frame bears (frame overlap minus window clearance). In-plane motion is held at three points only (3-2-1), so the plate can slide and bend freely in its plane.
- Bolt preload is not in this model. It is treated in section 5 and OPEN_ISSUES #9.

| Case | Max principal stress (MPa) | Max deflection (mm) | Safety factor on ultimate |
|---|---|---|---|
| 125 psig, h 2.5 mm | 4.34 | 0.048 | 15.9 |
| 125 psig, h 1.5 mm | 4.38 | 0.049 | 15.8 |
| 250 psig, h 1.5 mm | 8.76 | 0.097 | 7.9 |

The two meshes differ by under 1 %. Von Mises peaks at the inner edge of the support strip are a contact-edge singularity that grows with mesh refinement, so the reported value is the first principal stress, which is what governs acrylic fracture. Both stresses sit below the 10.3 MPa long-term design guide for cast acrylic, so the window will not craze at 2 x max.

Hand check (Roark, rectangular plate, uniform load, simply supported). With the long-plate coefficient 0.75 the plate formula gives 5.79 MPa at 125 psig. For the actual aspect ratio of about 1.67 the coefficient is about 0.53 to 0.56, which gives 4.1 to 4.3 MPa, 2 to 6 % below the CalculiX 4.38 MPa and well inside the 10 % agreement target. The ratio of FEA stress to the long-plate formula (0.756) is the k_plate value written to sim/app/calibration.js.

The prompt asked for Fusion linear static as the primary FEA with CalculiX as the check. Fusion was not used, see OPEN_ISSUES #12. Roark is the independent check instead.

## 5. Block FEA, CalculiX (sim/fea/block_ccx.py, sim/fea/S/block_*.json)

Model. The Block body imported from fusion/exports/S_base/nozzle_S_base.step, 6061-T6 (E 68.9 GPa, Poisson 0.33, yield 240 MPa), C3D10 elements at 3 mm (about 80,000 tets), with a 2 mm check at 125 psig.

Boundary conditions.
- Gas pressure on the 16 wetted faces inside the O-ring groove (plenum, converging section, throat, diverging section), at p0 everywhere, which is conservative downstream of the throat.
- Bolt load on the 20 tapped-hole wall faces, each bolt pulling up with Fi + C Fp / n, where Fi = 5,338 N (60 in-lb, K 0.2, 1/4-20) and C = 0.25 (joint stiffness factor from physics.js).
- Window bearing on the block land, 10 Fi - 0.75 Fp = 51.8 kN downward, spread over all top-face nodes under the window footprint (1,900 mm2).
- Bottom face fixed (the block sits on the bench plate).

| Case | Peak von Mises (MPa) | 1 mm below top surface (MPa) | Max displacement (mm) | SF on yield, peak | SF on yield, sub-surface |
|---|---|---|---|---|---|
| 125 psig (2 mm mesh) | 128.5 | 93.8 | 0.012 | 1.87 | 2.6 |
| 250 psig (3 mm mesh) | 137 | 86.5 | 0.013 | 1.75 | 2.8 |

The peak sits on the outer edge of the O-ring groove at the exit end, where the bearing load ends at a sharp edge. That is a load-edge stress concentration, and its value depends on the mesh, so the 1 mm sub-surface value is the better measure of real stress. The stress barely changes between 125 and 250 psig because the bolt preload, not the gas, loads the block, and higher gas pressure relieves some of the window bearing. The 125 psig row is the 2 mm mesh (152,000 tets, sim/fea/S/block_125.json). An earlier 3 mm run at 125 psig, whose json was overwritten by the 2 mm run, gave 141 MPa peak and 88.1 MPa at 1 mm depth, so the sub-surface value moves about 6 % between meshes.

The block itself is fine. The finding from this model is about the window. A 60 in-lb preload pushes about 52 kN through the acrylic, which is 27 MPa on the block land (1,900 mm2) and about 36 MPa under the frame strip (2 x (70.47 + 52.35) x 5.85 = 1,437 mm2), both well above the 10.3 MPa long-term guide for acrylic. The torque needs to come down, or the frame needs a stand-off, before machining (OPEN_ISSUES #9).

## 6. Safety factors at a glance (S tier)

| Part | Load case | Stress (MPa) | Allowable (MPa) | SF |
|---|---|---|---|---|
| Window, gas load | 125 psig | 4.38 | 69 (ultimate) | 15.8 |
| Window, gas load | 250 psig | 8.76 | 69 (ultimate) | 7.9 |
| Window, bolt bearing | 60 in-lb | about 36 | 10.3 (long-term guide) | 0.28 |
| Block | 125 psig | 94 (sub-surface, 2 mm mesh) | 240 (yield) | 2.6 |
| Block | 250 psig | 87 (sub-surface) | 240 (yield) | 2.8 |

## 7. Link into the simulator

sim/link_calibration.py writes sim/app/calibration.js from the result files above. For S it carries k_plate 0.756, the Euler and RANS centreline Mach and wall pressure profiles at design, 5 psig and 100 psig, and the FEA summaries. M already has k_plate 0.722 from its S7 cover run. L keeps 1 until S8 adds its run. The node tests pass (13 pass, 1 DOM test skipped).
