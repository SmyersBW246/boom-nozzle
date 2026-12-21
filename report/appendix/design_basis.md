# S2 Design basis: Mach 1.7 planar C-D nozzle, tiers S / M / L

All numbers come from `design_calc.py` (output `design_calc_out.md`, `design_calc_out.json`, run 2026-12-20). Assumptions are listed in `../ASSUMPTIONS.md`: $\gamma = 1.4$, $R = 287$ J/kg K, $T_0 = 293$ K, and ambient pressure 14.696 psia. Source tags are listed at the end.

## 1. Reference gas dynamics (design point $M_e = 1.7$, perfectly expanded)
| Quantity | Value | Equation / source |
|---|---|---|
| $A_e/A^*$ | 1.338 | area-Mach relation [T1] |
| $p_0/p_e$ | 4.936 | isentropic [T1] |
| $T_e$ / $V_e$ | 185.7 K / 464.3 m/s | isentropic [T1] |
| Design supply $p_0$ | **57.84 psig** (72.54 psia) | $p_0 = 4.936\,p_a$ |
| Normal shock at the exit | 7.94 psig | $p_2/p_1 = 3.205$, $M_2 = 0.6405$, $p_{02}/p_{01} = 0.8557$ [T1] |
| First critical (choked, fully subsonic) | 2.75 psig | subsonic root of $A_e/A^*$ |
| Summerfield separation onset ($p_w = 0.4\,p_a$) | 14.32 psig | [R3, P3, P6] |
| Prandtl-Meyer $\nu_e$ / MLN max wall angle | 17.81 deg / 8.905 deg | [T1, P10] |
| MLN length (sharp corner) | 3.197 throat half-heights | MOC, 120 characteristics |
| MOC check: exit half-height / throat half-height | 1.338 (error -0.004 % vs isentropic) | self-check in script |

Operating map for the build: below about 2.8 psig the flow is subsonic. From 2.8 to 7.9 psig a normal shock sits in the diverging section. From 7.9 to about 14 psig the flow is overexpanded and the shock moves outside the exit. Above about 14 psig the wall boundary layer stays attached. At 57.8 psig the nozzle is design-matched, and above that it is underexpanded. Planar nozzles tend to separate asymmetrically in the overexpanded range [P1, P2], so schlieren images at 15 to 40 psig are expected to show one-sided separation.

## 2. Tiers
Throat width $h_t$ is in the contoured plane. Depth $d$ is the milled pocket depth, bounded by the 3/8 in flute length of the 1/8 in end mill (A2).

| | S | M | L |
|---|---|---|---|
| Throat $h_t \times d$ (mm) | 4 x 6 | 5 x 8 | 7 x 9 |
| $A^*$ (mm^2) | 24 | 40 | 63 |
| Exit width (mm) | 5.35 | 6.69 | 9.36 |
| Divergent contour | 8 deg wedge, $r_c = 2h_t$ | MOC minimum-length | MOC minimum-length |
| Divergent length (mm) | 5.36 | 7.99 | 11.19 |
| Divergence factor $\lambda$ | 0.9968 | 1 (ideal) | 1 (ideal) |
| Throat radius of curvature (mm) | 8 | 10 | 14 |
| Converging section, 30 deg half-angle, tangent to the r_c throat arc (mm) | 22.9 | 28.7 | 40.1 |
| Plenum W x L (mm), $M_{plenum}$ | 28 x 30, 0.083 | 35 x 35, 0.083 | 49 x 45, 0.083 |
| Inlet port, $A/A^*$, $M_{port}$ | 1/4 NPT, 2.80, 0.21 | 3/8 NPT, 3.07, 0.19 | 1/2 NPT, 3.11, 0.19 |
| Smallest tool needed | 1/8 in EM | 1/8 in EM | 1/4 in EM |

Contour choice: S is the shop-air tier. At this size a wedge with $\lambda = 0.997$ loses only 0.3 % of thrust, it is simple to mill, and it is easy to model in CAD. M and L use the MOC minimum-length wall (`moc_wall_M.csv`, `moc_wall_L.csv`), which gives a shock-free uniform exit for schlieren. A start arc of $r_c = 2h_t$ replaces the sharp corner in S3 [P10, P11]. The plenum Mach number stays below 0.1, so the inlet total pressure is measured within 0.5 % of static. Port Mach numbers of 0.19 to 0.21 keep the fitting loss small.

## 3. Mass flow, air demand, run time
$\dot m = 0.0404\, p_0 A^* / \sqrt{T_0}$ [T1], SI units ($p_0$ in Pa, $A^*$ in m^2, $T_0$ in K, result in kg/s). scfm is referenced to 20 C and 1 atm.

| Supply | S g/s (scfm) | M g/s (scfm) | L g/s (scfm) |
|---|---|---|---|
| 40 psig | 21.4 (37.6) | 35.6 (62.7) | 56.1 (98.7) |
| 57.8 psig (design) | 28.3 (49.9) | 47.2 (83.1) | 74.4 (130.9) |
| 100 psig | 44.8 (78.9) | 74.7 (131.4) | 117.6 (207.0) |
| 125 psig (max) | 54.6 (96.0) | 91.0 (160.1) | 143.3 (252.1) |

Design-point thrust: S 13.1 N, M 21.9 N, L 34.6 N.

Every tier draws more than a shop compressor's continuous output, so runs are receiver blowdowns. The receiver starts at 125 psig and is regulated down to the design pressure plus a 5 psi regulator drop. The isothermal and adiabatic limits are:

| Receiver | S | M | L |
|---|---|---|---|
| 60 gal | 32-41 s | 19-25 s | 12-16 s |
| 30 gal | 16-20 s | 9-12 s | 6-8 s |

Recommendation: build S first. It runs for more than 15 s on any 30 gal shop compressor, which is enough for schlieren and pressure-tap readings. M and L need a 60 gal receiver or a lab supply. Any line must carry the scfm values above without a large pressure drop, so use 3/8 in or larger hose for S and 1/2 in for M and L.

## 4. Boundary layer (ESTIMATE)
This is a turbulent flat-plate estimate measured from the start of the converging section, using the Eckert reference temperature [T8] with recovery factor 0.89. The shape factor $H$ is bracketed from 1.3 to 2.5 as a sensitivity check. The throat Reynolds number is about $7.5 \times 10^4$ per mm.

| | S | M | L |
|---|---|---|---|
| $\delta^*$ throat / exit (mm), $H = 1.3$ to 2.5 | 0.06-0.11 / 0.08-0.15 | 0.07-0.14 / 0.09-0.18 | 0.09-0.18 / 0.12-0.24 |
| Effective $A_e/A^*$ | 1.323-1.330 | 1.320-1.329 | 1.318-1.327 |
| Effective $M_e$ | 1.685-1.693 | 1.683-1.691 | 1.680-1.690 |

The boundary layer lowers the exit Mach number by about 0.01 to 0.02. That keeps the exit Mach number between 1.68 and 1.69, within 0.02 of the 1.7 target, so no area correction is applied in S3. The RANS runs in S7 will check this.

## 5. Cover plate (window) and bolting
The cover is treated as a long plate under uniform pressure: $\sigma = \beta q b^2/t^2$, $w = \alpha q b^4/(E t^3)$ [T4, Table 11.4]. The load case is 125 psig, the maximum the receiver can deliver. The loaded width $b$ is the plenum width plus a 5 mm seal offset on each side (38, 45 and 59 mm). Stresses use the simply-supported case ($\beta = 0.75$), which is conservative. The pass rule is a safety factor of at least 4 against short-term strength, and for acrylic, a stress at or below the 10.3 MPa (1,500 psi) continuous-load limit [R4].

| Plate | S $\sigma$ MPa, SF | M $\sigma$ MPa, SF | L $\sigma$ MPa, SF |
|---|---|---|---|
| Acrylic 3/8 in | 10.3, 6.7 PASS (at cap) | 14.4, 4.8 FAIL (cap) | 24.8, 2.8 FAIL |
| Acrylic 1/2 in | 5.8, 11.9 PASS | 8.1, 8.5 PASS | 14.0, 4.9 FAIL (cap) |
| Acrylic 3/4 in | 2.6, 26.8 PASS | 3.6, 19.1 PASS | 6.2, 11.1 PASS |
| PC 3/8 in | 10.3, 6.0 PASS | 14.4, 4.3 PASS | 24.8, 2.5 FAIL |
| PC 1/2 in | 5.8, 10.7 PASS | 8.1, 7.7 PASS | 14.0, 4.5 PASS |

1/4 in plates fail for every tier and material, with SF between 1.1 and 3.0.

**Selected:** cast acrylic, 1/2 in for S and M and 3/4 in for L. Acrylic is chosen for its schlieren optical quality. 1/2 in PC is the impact-tolerant alternative for every tier. Centre deflection at 125 psig for the selected plates is 0.045, 0.089 and 0.078 mm, which is at most 1.1 % of pocket depth.

**Flag (R4):** the acrylic datasheet says acrylic "should never be fastened with bolts" but installed in frames. The design therefore clamps the window under a 6061-T6 frame with an O-ring seal. Bolts pass through the frame and the body only, never through the acrylic, and the window sits in clearance pockets. This is to be confirmed in S3 and S8 FEA.

The pressure force on the area inside the seal at 125 psig is 2.49 kN for S, 3.45 kN for M and 5.72 kN for L. With ten 1/4-20 grade 5 bolts, each bolt carries 249, 345 or 572 N against a 12.0 kN proof load, a safety factor of 21 to 48. Bolt count is set by O-ring compression, not strength, and is finalized in S3. The 6061-T6 body uses minimum properties of 240 MPa yield and 290 MPa UTS [R5].

## 6. Condensation [P8, P9, MK05]
The exit static temperature is 186 K, so moisture in the supply always becomes supersaturated with respect to ice. What matters is how much latent heat it releases.

| Supply air | Specific humidity | Latent heat / $c_p T_0$ | Verdict |
|---|---|---|---|
| Saturated at 20 C, line pressure | 2.9e-3 | 2.8 % | visible fog; Mach and pressure shift; unacceptable |
| Desiccant dryer, PDP -40 C | 1.6e-5 | 0.015 % | negligible |
| PDP -70 C | 3.3e-7 | 0.0003 % | negligible |

Requirement: supply air must pass through a desiccant dryer rated for a pressure dew point of -40 C or lower, or come from bottled dry air or nitrogen. A refrigerated dryer at about +3 C PDP is not enough. Fog in schlieren images is the warning sign of wet air.

## 7. Noise (ESTIMATE, Lighthill acoustic efficiency $\eta$ = 1e-3 to 1e-2)
| | S | M | L |
|---|---|---|---|
| Jet mechanical power | 3.1 kW | 5.1 kW | 8.0 kW |
| SPL at 1 m | 114-124 dB | 116-126 dB | 118-128 dB |
| SPL at 3 m | 104-114 dB | 107-117 dB | 109-119 dB |

Everyone present needs hearing protection: double protection (plugs plus muffs) within 1 m, and at least plugs within 3 m. Runs last less than a minute, but peak levels are well above the 85 dBA action level.

## 8. Safety bullets
- Every hose, fitting, regulator and gauge downstream of the receiver must be rated for at least 250 psi (2x the 125 psig maximum), with a relief valve set at 125 psig or lower. The regulator is set to the design pressure of 57.8 psig.
- The exit jet reaches 464 m/s. Keep hands and loose items out of the jet axis and fit a downstream deflector or open-ended catch tube. Debris left from machining becomes a projectile, so blow out the part at low pressure first.
- The window must be shielded during the first pressurization. Proof-test the assembly at 1.5x the operating pressure (87 psig for design-point runs) behind a polycarbonate shield. Replace any acrylic window that shows crazing; crazing is the precursor to cracking under sustained load (R4 1,500 psi cap).
- Use only dry air (section 6). Cold flow at 186 K exit static temperature makes metal near the exit cold to the touch after long runs; this is minor.
- Wear hearing protection (section 7) and eye protection.
- Use a quick-acting ball valve upstream of the regulator for emergency shut-off, within reach of the operator.

## 9. Hand-off to S3
Parameters: $h_t$, $d$, contour type, $r_c = 2h_t$, 30 deg converging half-angle, plenum $7h_t \times (5h_t + 10)$ mm, port size, window thickness, frame and O-ring offset of 5 mm, and ten 1/4-20 bolts as a starting point. MOC walls: `moc_wall_M.csv`, `moc_wall_L.csv` (mm from the throat, half-width).

## Sources
- T1 Anderson, *Modern Compressible Flow*, 3rd ed. (isentropic, normal shock, MOC sec. 11.7)
- T8 White, F.M., *Viscous Fluid Flow*, 3rd ed., McGraw-Hill, 2006 (Eckert reference temperature, turbulent flat-plate $\theta$)
- T4 Young & Budynas, *Roark's Formulas for Stress and Strain*, 8th ed., Table 11.4
- P1-P16: `../research/citations.md` (DOIs verified in S1)
- R2 SABIC Lexan 9034 datasheet; R4 cast acrylic product information (Interstate Plastics, builditsolar copy); R5 6061-T6 minimums (Wikipedia "6061 aluminium alloy" citing ASTM B209, via search summary; not a primary source, flagged); see `../research/sources_S2.md`
- MK05 Murphy & Koop (2005), QJRMS 131, 1539-1565, doi:10.1256/qj.04.94 (resolved 2026-12-20)
- Bolt proof load: SAE J429 grade 5 (85 ksi) and ASME B1.1 tensile stress area 0.0318 in^2. These are standard textbook values, not opened in this session; flagged for confirmation in S3.
