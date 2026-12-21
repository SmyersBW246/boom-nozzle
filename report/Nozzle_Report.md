# Mach 1.7 Planar C-D Nozzle
Brewster Smyers, 2026-12-20

## NZ-S v1.0 Small design
Sources fusion/exports/S_base, sim/RESULTS_S6.md, cam/S

![dims](fig/dims_S.png)

### Test summary
| p0 | Regime | What the CFD shows | Exit M RANS vs 1-D | mdot vs 1-D |
|---|---|---|---|---|
| 5 psig | shock in nozzle | 1-D shock 3.22 mm past throat. RANS centreline reaches M 1.00 0.4 mm past the throat then decelerates, no crisp shock | 0.638 vs 0.562 | -1.8% |
| 57.8 psig | design, matched | no shock in nozzle. Euler exit M 1.6974 (-0.15%) | 1.681 vs 1.700 | -0.76% |
| 100 psig | under-expanded | shock cells in the jet, plume peak M 2.69 at 9 mm past the exit | 1.683 vs 1.700 | -0.80% |

| Part and load | Stress MPa | Allowable MPa | SF |
|---|---|---|---|
| Acrylic 1/2 in, gas 125 psig | 4.38 | 69 ult. | 15.8 |
| Acrylic 1/2 in, gas 250 psig | 8.75 | 69 ult. | 7.9 |
| Acrylic, bolt clamp 60 in-lb, under frame strip | 36 | 10.3 long-term | 0.29 |
| Acrylic, bolt clamp 60 in-lb, land | 26.5 | 10.3 long-term | 0.39 |
| PC 1/2 in, gas 125 psig (Roark) | 5.79 | 62 yield | 10.7 |
| 6061 block, 125 psig | 93.8 | 240 yield | 2.6 |
| 6061 block, 250 psig | 86.5 | 240 yield | 2.8 |

### Relevant math
- $A_e/A^* = 1.338$ from the area-Mach relation at $M_e = 1.7$, CAD measured 1.3373 (-0.026%)
- $A^* = h_t d = 4 times 6 = 24$ mm², exit 5.35 x 6 mm
- $p_0/p_e = 4.936$, so $p_0 = 4.936 times 14.696 = 72.54$ psia = 57.84 psig
- $T_e = T_0/1.578 = 185.7$ K, $V_e = 464.3$ m/s
- $mdot = 0.0404 p_0 A^*/sqrt(T_0) = 28.3$ g/s = 49.9 scfm at design, 96.0 scfm at 125 psig
- $F = mdot V_e + (p_e - p_a) A_e = 13.1$ N at design, 22.6 N at 100 psig
- $sigma = beta q b^2/t^2 = 0.75 times 0.862 times 38^2/12.70^2 = 5.79$ MPa (125 psig, Roark), FEA 4.38 MPa, ratio 0.756
- Bolt load $F_p/10 = 256$ N vs proof 12.0 kN, SF 47

### Conclusion
- Buildable once OPEN_ISSUES #9 is fixed. CAM posted for 5 setups (cam/S/*.nc), 1 h 34 min estimated cycle time
- Cover is cast acrylic 1/2 in for schlieren optics. PC 1/2 in is the impact-tolerant backup (Roark SF 10.7)
- Air supply is dry air at 57.8 psig and 49.9 scfm, desiccant dryer at -40 C dew point or better, 3/8 in hose
- Run time from a 125 psig receiver, 30 gal receiver gives 16 to 20 s, any shop compressor works
- Main risk is bolt preload through the acrylic (36 MPa under the frame strip, 26.5 MPa on the land vs 10.3 MPa guide). Also highest clamp bearing of the three, worst case for OPEN_ISSUES #9
- RANS exit Mach is 1.681, 1.1% low from boundary-layer blockage, the 3-D part will read a little lower
- Next step is the exact-fit window sitting 0.05 to 0.1 mm below the pocket depth so the frame lands on aluminum, then rerun block FEA

## NZ-M v1.0 Medium design
Sources fusion/exports/M_base, sim/RESULTS_S7.md, cam/M

![dims](fig/dims_M.png)

### Test summary
| p0 | Regime | What the CFD shows | Exit M RANS vs 1-D | mdot vs 1-D |
|---|---|---|---|---|
| 5 psig | shock in nozzle | 1-D shock 3.02 mm past throat. RANS centreline peaks at M 0.945 at the throat, no shock on the axis | 0.634 vs 0.562 | -1.2% |
| 57.8 psig | design, matched | no shock in nozzle. Euler exit M 1.6872 (-0.75%) | 1.680 vs 1.700 | -0.72% |
| 100 psig | under-expanded | shock cells in the jet, plume peak M 2.43 at 10.3 mm past the exit, approximate | 1.683 vs 1.700 | -0.70% |

| Part and load | Stress MPa | Allowable MPa | SF |
|---|---|---|---|
| Acrylic 1/2 in, gas 125 psig | 5.86 | 69 ult. | 11.8 |
| Acrylic 1/2 in, gas 250 psig | 11.72 | 69 ult. | 5.9 |
| Acrylic, bolt clamp 60 in-lb, land | 20.8 | 10.3 long-term | 0.50 |
| PC 1/2 in, gas 125 psig (Roark) | 8.12 | 62 yield | 7.7 |
| 6061 block, 125 psig | 95.1 | 240 yield | 2.5 |
| 6061 block, 250 psig | 83.3 | 240 yield | 2.9 |

### Relevant math
- $A_e/A^* = 1.338$ from the area-Mach relation at $M_e = 1.7$, CAD measured 1.3376 (-0.004%)
- $A^* = h_t d = 5 times 8 = 40$ mm², exit 6.69 x 8 mm
- $p_0/p_e = 4.936$, so $p_0 = 4.936 times 14.696 = 72.54$ psia = 57.84 psig
- $T_e = T_0/1.578 = 185.7$ K, $V_e = 464.3$ m/s
- $mdot = 0.0404 p_0 A^*/sqrt(T_0) = 47.2$ g/s = 83.1 scfm at design, 160.1 scfm at 125 psig
- $F = mdot V_e + (p_e - p_a) A_e = 21.9$ N at design, 37.8 N at 100 psig
- $sigma = beta q b^2/t^2 = 0.75 times 0.862 times 45^2/12.70^2 = 8.12$ MPa (125 psig, Roark), FEA 5.86 MPa, ratio 0.722
- Bolt load $F_p/10 = 355$ N vs proof 12.0 kN, SF 34

### Conclusion
- Buildable once OPEN_ISSUES #9 is fixed. CAM posted for 5 setups (cam/M/*.nc), 1 h 56 min estimated cycle time
- Cover is cast acrylic 1/2 in for schlieren optics. PC 1/2 in is the impact-tolerant backup (Roark SF 7.7)
- Air supply is dry air at 57.8 psig and 83.1 scfm, desiccant dryer at -40 C dew point or better, 1/2 in hose
- Run time from a 125 psig receiver, 60 gal receiver gives 19 to 25 s, 30 gal only 9 to 12 s
- Main risk is bolt preload through the acrylic (20.8 MPa on the land vs 10.3 MPa guide). Also 250 psig window stress 11.7 MPa is above the 10.3 MPa guide (OPEN_ISSUES #13), keep proof holds short
- RANS exit Mach is 1.680, 1.2% low from boundary-layer blockage, the 3-D part will read a little lower
- Next step is the exact-fit window sitting 0.05 to 0.1 mm below the pocket depth so the frame lands on aluminum, then rerun block FEA

## NZ-L v1.0 Large design
Sources fusion/exports/L_base, sim/RESULTS_S8.md, cam/L

![dims](fig/dims_L.png)

### Test summary
| p0 | Regime | What the CFD shows | Exit M RANS vs 1-D | mdot vs 1-D |
|---|---|---|---|---|
| 5 psig | shock in nozzle | 1-D shock 4.23 mm past throat. RANS centreline peaks at M 0.942 at the throat, no shock on the axis | 0.634 vs 0.562 | -1.4% |
| 57.8 psig | design, matched | no shock in nozzle. Euler exit M 1.6865 (-0.80%) | 1.681 vs 1.700 | -0.69% |
| 100 psig | under-expanded | shock cells in the jet, plume peak M 2.41 at 14.4 mm past the exit, approximate | 1.684 vs 1.700 | -0.72% |

| Part and load | Stress MPa | Allowable MPa | SF |
|---|---|---|---|
| Acrylic 3/4 in, gas 125 psig | 5.14 | 69 ult. | 13.4 |
| Acrylic 3/4 in, gas 250 psig | 10.28 | 69 ult. | 6.7 |
| Acrylic, bolt clamp 60 in-lb, land | 13.4 | 10.3 long-term | 0.77 |
| PC 3/4 in, gas 125 psig (Roark) | 6.20 | 62 yield | 10.0 |
| 6061 block, 125 psig | 87.0 | 240 yield | 2.8 |
| 6061 block, 250 psig | 71.8 | 240 yield | 3.3 |

### Relevant math
- $A_e/A^* = 1.338$ from the area-Mach relation at $M_e = 1.7$, CAD measured 1.3375 (-0.005%)
- $A^* = h_t d = 7 times 9 = 63$ mm², exit 9.36 x 9 mm
- $p_0/p_e = 4.936$, so $p_0 = 4.936 times 14.696 = 72.54$ psia = 57.84 psig
- $T_e = T_0/1.578 = 185.7$ K, $V_e = 464.3$ m/s
- $mdot = 0.0404 p_0 A^*/sqrt(T_0) = 74.4$ g/s = 130.9 scfm at design, 252.1 scfm at 125 psig
- $F = mdot V_e + (p_e - p_a) A_e = 34.5$ N at design, 59.6 N at 100 psig
- $sigma = beta q b^2/t^2 = 0.75 times 0.862 times 59^2/19.05^2 = 6.20$ MPa (125 psig, Roark), FEA 5.14 MPa, ratio 0.829
- Bolt load $F_p/10 = 591$ N vs proof 12.0 kN, SF 20

### Conclusion
- Buildable once OPEN_ISSUES #9 is fixed. CAM posted for 5 setups (cam/L/*.nc), 2 h 54 min estimated cycle time
- Cover is cast acrylic 3/4 in for schlieren optics. PC 3/4 in is the impact-tolerant backup (Roark SF 10.0)
- Air supply is dry air at 57.8 psig and 130.9 scfm, desiccant dryer at -40 C dew point or better, 1/2 in hose
- Run time from a 125 psig receiver, 60 gal receiver gives only 12 to 16 s, lab supply preferred
- Main risk is bolt preload through the acrylic (13.4 MPa on the land vs 10.3 MPa guide). Also 250 psig window stress 10.28 MPa sits at the 10.3 MPa guide, no margin at 2x max
- RANS exit Mach is 1.681, 1.1% low from boundary-layer blockage, the 3-D part will read a little lower
- Next step is the exact-fit window sitting 0.05 to 0.1 mm below the pocket depth so the frame lands on aluminum, then rerun block FEA

## Design process
### Goal
- Mach 1.7 planar C-D nozzle on compressed air, milled in 6061 with an acrylic window
- Compare measured flow to 1-D isentropic and normal-shock theory across every regime
### Why three designs
- Department air supply is unknown (ASSUMPTIONS A1), so three sizes bracket the likely supplies
- S at 49.9 scfm fits a shop compressor with a 30 gal tank, M at 83.1 scfm needs a 60 gal receiver, L at 130.9 scfm needs a lab supply
- All three run at the same 57.8 psig design supply from a 125 psig receiver
- Throat area is the only scaling parameter, everything else follows from it
### Base equations
- Area-Mach $A/A^* = 1/M [2/(gamma+1) (1 + (gamma-1)/2 M^2)]^((gamma+1)/(2(gamma-1)))$ [T1]
- Isentropic $T_0/T = 1 + (gamma-1)/2 M^2$, $p_0/p = (T_0/T)^(gamma/(gamma-1))$ [T1]
- Choked flow $mdot = p_0 A^*/sqrt(T_0) dot sqrt(gamma/R) (2/(gamma+1))^((gamma+1)/(2(gamma-1))) = 0.0404 p_0 A^*/sqrt(T_0)$ [T1]
- Normal shock $p_2/p_1 = 1 + (2 gamma)/(gamma+1) (M_1^2 - 1)$, $M_2^2 = (1 + (gamma-1)/2 M_1^2)/(gamma M_1^2 - (gamma-1)/2)$ [T1]
- Thrust $F = mdot V_e + (p_e - p_a) A_e$ [T1]
- Plate stress $sigma = beta q b^2/t^2$, $beta = 0.75$ long plate, simply supported [T4, Table 11.4]
### Assumed values
| Item | Value | Status |
|---|---|---|
| gamma, R, T0 | 1.4, 287 J/kg K, 293 K | assumed (A8) |
| Ambient | 14.696 psia | confirmed (A6) |
| Design Mach, supply | 1.70, 57.84 psig, receiver 125 psig max | assumed |
| Cast acrylic | 69 MPa ult., 10.3 MPa long-term [R4] | assumed |
| Polycarbonate | 62 MPa tensile yield [R2] | assumed |
| 6061-T6 | 240 MPa yield, 290 MPa UTS [R5] | assumed |
| Haas VF-1 (2003) | 7,500 rpm cap, PDL tools | confirmed (A2) |
| Smallest end mill | 1/8 in flat, 3/8 in flute | assumed (A2) |
### Expected answers (S / M / L)
| Quantity | Hand calc | Also | Simulation |
|---|---|---|---|
| A/A* | 1.338 | 1.3373 / 1.3376 / 1.3375 CAD | 1.681 / 1.680 / 1.681 RANS exit M |
| Design supply | 57.84 psig |  | CFD run at 57.84 psig |
| Shock at exit | 7.94 psig | first critical 2.75 psig | 5 psig RANS shows smeared compression |
| Mass flow, g/s and scfm | 28.3 / 47.2 / 74.4 g/s | 49.9 / 83.1 / 130.9 scfm | RANS -0.76% / -0.72% / -0.69% |
| Exit temperature | 185.7 K | dry air required | condensation 2.8% heat if saturated |
| Cover SF, 125 psig | Roark 11.9 / 8.5 / 11.1 |  | FEA 15.8 / 11.8 / 13.4 |
### How it was checked
- Hand calcs in design/design_calc.py, then the 1-D harness in sim/app (13 node tests pass)
- 2-D Euler and RANS SST in SU2 8.6, coarse and fine meshes agree within 0.02% on exit Mach
- CalculiX FEA of window and block, Roark plate check. Fusion FEA dropped at Brewster's request (OPEN_ISSUES #12)
- Independent reviewer agent at every stage S1 to S8, all PASS (REVIEWS.md)
### Recommendation
- Build S first. Lowest air demand (49.9 scfm), runs 16 to 20 s on a 30 gal tank, simplest wedge contour, cheapest stock
- Same physics as M and L. RANS exit Mach within 0.001 across all three sizes
### What is needed to build S
- Air. Dry air (dew point -40 C or lower) regulated to 58 psig at 50 scfm or more for 20 s, 30 gal receiver or bigger at 125 psig, all parts rated 250 psi with a relief valve at 125 psig or lower
- Shop. About 1 h 34 min of PDL Haas VF-1 time for the S part set (CAM estimate) plus setup, 6061-T6 stock 3.625 x 3.513 x 1.05 in (block) and 3.625 x 3.513 x 0.79 in (frame), 1/2 in cast acrylic 3.02 x 2.31 in, ten 1/4-20 bolts, .103 in nitrile cord
- Safety review. Proof test at 87 psig behind a polycarbonate shield, hearing protection for 114 to 124 dB at 1 m, quick-acting ball valve within reach
- Later. Borrowed pressure transducers and a data logger for the 5 floor tap stations (plenum, converging, throat, diverging, exit)
- Faculty guidance on the window fit for OPEN_ISSUES #9 and on access to a schlieren setup
