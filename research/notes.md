# S1 research notes: Mach 1.7 planar C-D nozzle on compressed air
Tags: [T#]/[P#]/[R#] = source in citations.md. **[abs]** = claim taken from the paper's abstract (full text not opened). **[calc]** = computed here (gamma 1.4, T0 293 K, pa 14.5 psia), reproducible with the snippet at the end.

## 1. Quasi-1D theory (the design backbone) [T1 Ch5, T3 Ch4]
- Area-Mach: A/A* = (1/M)[(2/(g+1))(1+(g-1)/2 M^2)]^((g+1)/(2(g-1)))
  - M = 1.7 -> A/A* = 1.3376 [calc]; exit width = 1.3376 x throat width (planar, constant depth)
- Isentropic: p0/p = (1+(g-1)/2 M^2)^(g/(g-1)) = 4.936; T0/T = 1.578 [calc]
  - Te = 185.7 K, Ve = 464 m/s at T0 = 293 K [calc]
- Choked mass flow: mdot = p0 A* sqrt(g/(R T0)) (2/(g+1))^((g+1)/(2(g-1))) = 0.0404 p0 A*/sqrt(T0) (SI) [T1 eq 5.21]
  - mdot depends only on p0, T0, A*: throat area is the single sizing knob
- Operating regimes vs supply pressure p0 (ambient 14.5 psia) [T1 Sec 5.6, calc]:
  - p0 < 17.21 psia (2.7 psig): fully subsonic, venturi
  - 2.7 psig: throat just choked, subsonic diverger (1st critical, subsonic root M = 0.501)
  - 2.7 to 7.8 psig: normal shock inside diverger, moving downstream with p0 (theory)
  - 7.8 psig (22.3 psia): normal shock at exit (p2/p1 = 3.205, M2 = 0.641)
  - 7.8 to 57.1 psig: over-expanded, oblique shocks at exit (in theory)
  - 57.1 psig (71.6 psia): design, pe = pa
  - > 57.1 psig: under-expanded, Prandtl-Meyer expansion fans at exit
- Normal-shock relations [T1 Ch3]: M2^2 = (1+(g-1)/2 M1^2)/(g M1^2-(g-1)/2); p2/p1 = 1+2g/(g+1)(M1^2-1); p02/p01 from standard relation
- Shock-in-nozzle position: solve pe/p02 with A_e/A2* = A_e/A* x p01/p02 (Anderson's method) [T1 Sec 5.6]
- Thrust: F = mdot Ve + (pe - pa) Ae [T1 Ch5]
- Rayleigh pitot (supersonic jet): p02/p1 = [((g+1)^2 M^2)/(4gM^2-2(g-1))]^(g/(g-1)) x (1-g+2gM^2)/(g+1) [T1 Ch8]

## 2. Wall-contour design: straight wedge vs MOC
- Prandtl-Meyer: nu(M) = sqrt((g+1)/(g-1)) atan sqrt((g-1)/(g+1)(M^2-1)) - atan sqrt(M^2-1); nu(1.7) = 17.81 deg [T1 Ch4, calc]
- Planar minimum-length nozzle (MLN, sharp throat corner): max wall angle theta_max = nu(Me)/2 = 8.9 deg [T1 Ch11]
  - so a 6-10 deg straight wedge is the same order as the MLN start angle; at M 1.7 the wave-cancellation benefit of a contour is modest
- MOC MLN: wall turns back to axial along the cancellation line; gives uniform parallel exit flow [T1 Ch11, T2]
  - Argrow & Emanuel: MLN variants differ in length and initial turn angle; straight-sonic-line MLN is shortest, has an inflection point [P11 abs] (axisymmetric study; planar principle same)
  - Foelsch: analytic (closed-form) contour as an alternative to numerical MOC [P10]
- Practical choice for a milled planar part:
  - sharp-corner MLN throat is not machinable (tool radius); use a finite throat radius rc >= 2 h_t (prompt), and blend into either a wedge or a MOC "gradual expansion" contour
  - wedge: non-uniform exit flow (divergence loss ~ (1+cos a)/2 for conical; for planar 2D factor (sin a)/a), weak waves; simple CAM
  - MOC contour: uniform exit; better for comparing to 1-D theory and schlieren later; CAM is a 2D profile, no extra cost on a 3-axis mill
- Divergence-loss factor, planar wedge half-angle a: lambda = sin(a)/a; a = 8 deg -> 0.9968 [T2, calc]

## 3. Boundary-layer displacement correction
- Real effective area shrinks by displacement thickness delta*: A_eff = (w - 2 delta*_side)(d - 2 delta*_floor/cover) [T2, P12]
- Standard practice: design inviscid core by MOC, then add delta*(x) to wall ordinate (Kogan: scaling a nozzle must rescale BL correction since delta*/h depends on Re) [P12]
- Small nozzles (3-6 mm throat, 3-10 mm deep) at Re_throat ~ 1e5-1e6: delta* is a few % of channel height near exit -> effective A/A* lower, exit Mach slightly below 1.7
- Estimate method for S2: turbulent flat plate from throat, delta*/x = 0.046 Re_x^-0.2 (1/7-power law, incompressible) with compressibility increase factor (delta* grows ~ with Te-weighted recovery, use (1 + 0.8 (g-1)/2 M^2) or Eckert reference temperature) [T3, T2]; flag as estimate
- Planar specific: floor and cover BLs also choke area; 2D CFD captures only the contoured side walls -> correct floor/cover analytically (prompt 4a)

## 4. Flow separation in over-expanded nozzles
- 1-D normal-shock picture is not what happens in real over-expanded nozzles: BL separates first [P3, P4, T1]
- Summerfield criterion: separation when wall pressure p_w ~ 0.4 pa [R3 via P3/P4]
  - for this nozzle: exit wall p = 0.4 x 14.5 = 5.8 psia -> separation inside the nozzle expected below about p0 = 28.6 psia (14.1 psig) [calc]; between 7.8 and ~14 psig the 1-D "shock at exit" picture is replaced by separated flow
  - Hunter: 2D C-D nozzle tests across NPR show separation with lambda shock and free-shock separation; criterion values vary (p_sep/pa ~ 0.25-0.4 range in literature) [P4, P3] - verify exact numbers in full text
- Free shock separation (FSS) vs restricted shock separation (RSS): RSS (reattaches) mainly in thrust-optimized contours; FSS typical for conical/wedge and low-AR nozzles [P6 title/known result, P3]
- Arens: separation criterion for contoured nozzles [P7]
- Planar small rigs (most relevant to us):
  - Papamoschou et al.: planar apparatus, many geometries, large optical access, wall + centerline taps; AR 1.0-1.6, NPR 1.2-1.8 [P1 abs]
  - low AR/NPR -> nearly straight shock; higher -> lambda feet, **asymmetric separation** (one lambda foot larger) [P1 abs]
  - shock oscillates piston-like, mostly low-frequency; no resonant tones [P1 abs]
  - Johnson & Papamoschou: plume instability from separation-shock motion + downstream wave pattern; planar facility, time-resolved wall pressures [P2 abs]
  - Zebiri et al.: over-expanded planar nozzle, shock-induced separation [P5] (full text needed for details)
- Implication for our design (AR 1.338 is inside Papamoschou's 1.0-1.6 range): expect asymmetric separation and an unsteady shock at low psig; RANS SST will predict a steady (possibly asymmetric) solution - flag RANS limitation

## 5. Condensation in supersonic air nozzles
- Static T at exit 186 K [calc]: far below the dew/frost point of undried shop air -> water vapour condenses as fog, heat release raises p and lowers M (condensation shock) [P8]
- Wegener & Mack: condensation onset is delayed by supersaturation in fast expansions; effect strength scales with specific humidity [P8]
- Requirement: dried air (desiccant/refrigerated dryer; target pressure dew point well below 0 C, e.g. -40 C) and note it in report
- Air (N2/O2) itself condenses only at much lower static T (hypersonic tunnels, M > ~5) [P9] -> not a concern at M 1.7

## 6. Small-scale test rigs (for later physical round; design for it now)
- Settling chamber upstream with screens; plenum Mach < 0.1 (prompt); inlet port sized so hose velocity stays modest
- Planar rigs use wall static taps along centreline of the side/floor and optical access through windows [P1, P2]
- Blow-down from receiver tank: p0 decays -> short runs sweep regimes automatically; record p0(t)

## 7. Pressure taps and pitot measurement
- Static-hole error: measured p > true p; error grows with hole size; scales with Re based on hole diameter and friction velocity [P13 abs]
  - use small holes (0.5-0.8 mm), square, burr-free edges, depth/diameter > ~2 [P13; T1]
- Place taps away from shocks/corners; in supersonic region tap disturbs flow little if small
- Pitot in supersonic jet reads p02 behind normal shock -> use Rayleigh pitot formula to back out M [T1]
- Virtual taps x1-x5 in harness match physical tap stations (prompt 5.3)

## 8. Plate stress in clear windows (cover plate)
- Rectangular plate under uniform pressure q, short side b, thickness t: sigma_max = beta q b^2/t^2, deflection w = alpha q b^4/(E t^3) [T4 Table 11.4, T5]
  - long plate (a/b > 2): beta ~ 0.75 (simply supported), ~ 0.50 (clamped, at edge) [T4]; bolted cover is between -> use SS for max centre stress, check edges by FEA
  - loaded width b = O-ring enclosed width (pressurised area), not channel width only
- Acrylic: crazes under sustained stress; Stachiw (10-yr test): long-term flexural design stress <= ~1000 psi (6.9 MPa) keeps SF 4; 2240 psi crazed and failed after 9 yr; 810 psi no crazing [R1 search summary]; consistent with ASME PVHO-1
  - crazing stress falls with temperature; avoid solvents (crazing agents) near acrylic
- Polycarbonate (Lexan 9034): yield 9,000 psi, flexural strength 13,500 psi, E = 345,000 psi [R2]; ductile, impact-tough, but solvent and notch sensitive
- Allowable for S2: SF >= 4 on short-term strength (prompt), plus the acrylic long-term 1000 psi cap -> acrylic sets the thickness
- Bolt holes: keep edge distance >= 2-3 d, use washers, no countersinks in plastic, torque low; stress concentration at holes ~ 3x for small holes in tension

## 9. Simulation notes (for S5-S8)
- SU2 compressible RANS with Menter SST [P14, P15]; mesh by Gmsh scripted, structured BL quads for y+ ~ 1 [P16]
- RANS predicts mean separation; unsteady shock motion [P1, P2] outside scope

## 10. Contradictions / flags
- Prompt says "normal shock reaches exit at about 8 psig": 1-D theory gives 7.8 psig [calc] - consistent. But real nozzle separates first (Summerfield), so measured flow between ~8 and ~14 psig will not show a clean normal shock at exit [P3, P4]
- Summerfield 1954 original not opened; criterion value taken from secondary sources
- Several paper details marked [abs]; full texts not read yet (paywalled). Reviewer should treat details beyond abstracts as unverified

## Reproduce [calc]
`python -c` snippet in HANDOFF usage log; to move into sim/ in S5.
