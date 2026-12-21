# S5a Simulation harness: build plan

Stage S5a deliverable (Nozzle_Agent_Prompt.md section 6). The app covers the theory and math. S6 to S8 calibrate it with CFD and FEA results.

## 1. Architecture

Everything lives in `sim/`. The app runs from a double-click, with no server, no install and no network.

| File | Role |
|---|---|
| `sim/app/index.html` | The app: inputs panel, SVG nozzle and flow diagram, profile plot (canvas), virtual tap table, performance, equations, structural cards, failure overlay |
| `sim/app/physics.js` | Pure functions, no DOM: gas dynamics, regime solver, profiles, performance, structural. Loaded by the page as a classic script that sets `window.Nozzle`, and as a CommonJS module by the tests |
| `sim/app/geometry.js` | Generated data: S, M and L channel half-width vs x, depth, throat, exit, tap stations x1 to x5, window, seal and bolt layout |
| `sim/app/calibration.js` | Factors S6 to S8 fill in: CFD Mach and p/p0 points per tier and pressure, FEA plate stress factor `k_plate` (1.0 until S8), RANS exit Mach |
| `sim/make_geometry.py` | Reads `fusion/exports/<T>_base/build_report.json` (the CAD as built, `debug_channel_profiles`, `pressure_taps`, `layout`) and writes `geometry.js` |
| `sim/tests/physics.test.js` | `node --test` unit tests (Node 26 is installed) |
| `sim/tests/test_cross.py` | Checks the JS results against `design/design_calc_out.json` for the same inputs |

The geometry comes from the CAD build report, not from design_calc, so the app matches the part that gets machined (OPEN_ISSUES #5, the CAD converging length).

Units: SI inside `physics.js`. The page shows psia, psig, K, C, m/s, g/s, scfm, N and MPa.

## 2. Inputs

- **Design selector:** S, M or L. The page lists the throat (width x depth), exit width, $A_e/A^*$, the converging and diverging lengths, the contour type, the port and the window.
- **Supply pressure $p_{0,g}$:** 0 to 150 psig, step 0.5. $p_0 = p_{0,g} + p_a$.
- **Supply temperature $T_0$:** default 293.15 K.
- **Ambient pressure $p_a$:** default 14.696 psia.
- **Cover material:** cast acrylic or polycarbonate (Lexan 9034).
- **Cover thickness:** 1/8 to 1 in. The default is the CAD window, 0.5 in for S and M and 0.75 in for L.

## 3. Equations, with sources

Air is a calorically perfect gas with $\gamma = 1.4$ and $R = 287.05$ J/(kg K). The equations are written as functions of $M$ and evaluated along $A(x) = 2\,y(x)\,d$.

### 3.1 Quasi-1D isentropic flow [T1 ch. 3 and 5]

$$\frac{T_0}{T} = 1 + \frac{\gamma-1}{2}M^2,\qquad \frac{p_0}{p} = \left(\frac{T_0}{T}\right)^{\gamma/(\gamma-1)}$$

$$\frac{A}{A^*} = \frac{1}{M}\left[\frac{2}{\gamma+1}\left(1+\frac{\gamma-1}{2}M^2\right)\right]^{(\gamma+1)/(2(\gamma-1))}$$

$M(A/A^*)$ is inverted by bisection on the subsonic or supersonic branch, with tolerance $10^{-12}$.

### 3.2 Normal shock [T1 ch. 3]

$$\frac{p_2}{p_1} = 1 + \frac{2\gamma}{\gamma+1}(M_1^2-1),\qquad M_2^2 = \frac{1+\frac{\gamma-1}{2}M_1^2}{\gamma M_1^2-\frac{\gamma-1}{2}}$$

$$\frac{p_{02}}{p_{01}} = \left[\frac{(\gamma+1)M_1^2}{(\gamma-1)M_1^2+2}\right]^{\gamma/(\gamma-1)}\left[\frac{\gamma+1}{2\gamma M_1^2-(\gamma-1)}\right]^{1/(\gamma-1)}$$

### 3.3 Regime solver [T1 sec. 5.4 to 5.6]

The receiver pressure is $p_a$ and $r = p_a/p_0$. Exit area ratio $\epsilon = A_e/A_t$ comes from the CAD. Three pressures bound the regimes:

- $r_1 = p/p_0$ at $M_{sub}(\epsilon)$. This is the first critical point, where the throat just chokes.
- $r_2 = r_3 \cdot p_2/p_1(M_e)$. Here a normal shock sits at the exit plane.
- $r_3 = p/p_0$ at $M_e = M_{sup}(\epsilon)$. This is the design point.

| Condition | Regime | Model |
|---|---|---|
| $p_0 \le p_a$ | No flow | Zero flow |
| $r > r_1$ | Subsonic, not choked | $p_e = p_a$, so $M_e$ from $p_0/p_a$, then $A^*_{virtual} = A_e / (A/A^*)(M_e)$, $\dot m$ from $M_e$ |
| $r_2 < r \le r_1$ | Normal shock inside the diverger | Exit match: $\frac{p_e}{p_{02}}\frac{A_e}{A_2^*}$ with $p_e = p_a$, $A_2^* = A_t\,p_0/p_{02}$. Both factors are functions of $M_e$ only, $p_e/p_{02} = (1+0.2M_e^2)^{-3.5}$ and $A_e/A_2^* = (A/A^*)(M_e)$, with $A_2^*/A_t = p_0/p_{02}$. Solve $\frac{p_a A_e}{p_0 A_t} = (1+0.2M_e^2)^{-3.5}\,(A/A^*)(M_e)$ for subsonic $M_e$ (closed form) [T1 ch. 5], then $p_{02}/p_0 \to M_1$ at the shock $\to A_s/A_t = (A/A^*)(M_1)$, which gives $x_s$ |
| $r_3 < r \le r_2$ | Over-expanded | Oblique shocks at the lip, with $p_2/p_1 = p_a/p_e$, so $M_{n1}$, $\beta = \sin^{-1}(M_{n1}/M_e)$ and $\tan\theta = 2\cot\beta\,\frac{M_e^2\sin^2\beta-1}{M_e^2(\gamma+\cos 2\beta)+2}$ [T1 ch. 4] |
| $r \approx r_3$ (within 1 %) | Design | Parallel exit jet |
| $r < r_3$ | Under-expanded | Prandtl-Meyer fan at the lip, turning $\nu(M_j) - \nu(M_e)$ with $\nu(M) = \sqrt{\frac{\gamma+1}{\gamma-1}}\tan^{-1}\sqrt{\frac{\gamma-1}{\gamma+1}(M^2-1)} - \tan^{-1}\sqrt{M^2-1}$ with $M_j$ from $p_0/p_a$ [T1 ch. 4] |

**Separation flag.** It applies in the over-expanded regime and when a shock sits in the nozzle. The Summerfield criterion is $p_{sep} \approx 0.4\,p_a$ [R3 via P3, P4]. Where the isentropic wall pressure drops below $0.4\,p_a$ before the exit, the app shows "separation likely" at that $x$ and labels it as an estimate. CFD in S6 to S8 checks this against P1 and P5.

### 3.4 Profiles and the animated diagram

- **Mach number and $p/p_0$ along $x$:**
  - On the isentropic branch, use the profiles from the CAD $A(x)$.
  - With a shock in the nozzle, use the supersonic branch up to $x_s$, then the subsonic branch with $A^*_2$ after it.
  - With $M < 1$ everywhere, use the subsonic branch with the virtual $A^*$.
- **CFD overlay:** CFD points from `calibration.js` are drawn as markers.
- **SVG diagram:**
  - It shows the nozzle outline.
  - The color fill is Mach number.
  - A moving line marks the shock at $x_s$.
  - The exit pattern changes with the regime: oblique shock pairs with a diamond train for over-expanded, expansion fans for under-expanded, a straight jet at design, and a subsonic plume.
  - The animation is a schematic, and the diagram says so.

### 3.5 Virtual taps x1 to x5 [T1; P13]

The tap stations come from `build_report.json` (plenum, just upstream of the throat, throat, mid-diverger and near the exit). At each tap, the app shows $p$ in psia and psig, $M$ and $T$ in K and C from the solved profile. A note says that a real tap reads slightly high because of hole size [P13 Shaw 1960].

### 3.6 Performance

- **Mass flow:** $\dot m = C\,p_0 A_t/\sqrt{T_0}$ with $C = \sqrt{\gamma/R}\,(2/(\gamma+1))^{(\gamma+1)/(2(\gamma-1))} = 0.0404$ SI, when choked [T1 ch. 5]. When not choked, $\dot m = \rho_e V_e A_e$ from the isentropic subsonic exit.
- **scfm:** $\dot m / \rho_{std}$, with $\rho_{std}$ at 20 C and 1 atm, matching design_calc.
- **Exit velocity:** $V_e = M_e\sqrt{\gamma R T_e}$.
- **Thrust:** $F = \dot m V_e + (p_e - p_a)A_e$, shown as a momentum part and a pressure part [T1 ch. 5; standard rocket thrust form]. With a shock in the nozzle, $p_e = p_a$, so the pressure part is 0.
- **Wall friction loss (ESTIMATE):** Momentum thickness from the turbulent flat-plate relation with an Eckert reference temperature [T8], already used in design_calc `dstar()`. The result is reported as the loss in $p_0$ and in thrust, and checked against a Fanno estimate with $\bar f = 0.003$ [T3 ch. 4 to 5, Fanno flow]. The app shows both and labels them as estimates.
- **Pitot in the exit jet:**
  - Supersonic jet: Rayleigh pitot formula [T1 ch. 3, Rayleigh pitot formula],
    $$\frac{p_{02}}{p_1} = \left[\frac{(\gamma+1)^2M_1^2}{4\gamma M_1^2-2(\gamma-1)}\right]^{\gamma/(\gamma-1)}\frac{1-\gamma+2\gamma M_1^2}{\gamma+1}$$
  - Subsonic jet: isentropic $p_0$.
- **Condensation warning [P8, P9, MK05]:**
  - Inputs: the exit static temperature and pressure, and the supply humidity (selector: saturated at 20 C, dryer -40 C or -70 C pressure dew point, as in design_calc).
  - It computes the vapor supersaturation at the exit over ice, using the Murphy and Koop $p_{ice}(T)$.
  - It shows a yellow warning when supersaturation is above 1, and red above the Wegener-Mack onset band.
  - It also flags air (N2/O2) condensation if $T_e$ falls below the Daum-Gyarmathy line, which needs much lower $T_e$, so it should never trigger here.

### 3.7 Equations panel

There is one card per equation in 3.1 to 3.6, with the symbolic form and the current numbers filled in, written out with KaTeX. KaTeX is loaded from cdn.jsdelivr.net, and if it fails to load the card shows a plain text version. The cards run in order from $p_0$ to regime, profile, taps, performance and structure, so a reader can follow how the input pressure leads to each output.

### 3.8 Structural, with each safety factor shaded green (2 or more), amber (1 to 2) or red (below 1)

The load is $q = p_{0,g}$, because the whole channel is pressurized at most to $p_0$, which is the conservative case.

- **Cover plate [T4 Table 11.4]:**
  - The cover is treated as a long rectangular plate over the seal width $b = 2 \times$ `groove_inner_half` (38, 45 and 59 mm).
  - Stress: $\sigma = \beta q b^2/t^2$, with $\beta = 0.75$ for simply supported edges (the conservative case) and 0.5 for clamped edges.
  - Deflection: $w = \alpha q b^4/(E t^3)$ with $\alpha = 0.1421$ (simply supported) and 0.0284 (clamped), $a/b \to \infty$.
  - $k_{plate}$ from FEA multiplies $\sigma$, from S8 onward.
  - SF is the short-term strength (acrylic 69 MPa [R4], PC 62.1 MPa [R2]) divided by $\sigma$. For acrylic, the app also checks the 10.3 MPa continuous cap [R4, R1].
- **Bolts [SAE J429 grade 5, ASME B1.1]:**
  - Pressure force: $F_p = q A_{seal}$, with $A_{seal}$ inside the O-ring from the CAD layout.
  - Load per bolt: $F_p/n$, with $n = 10$.
  - SF is the proof load (85 ksi times 0.0318 in^2) divided by the load per bolt.
- **Cover lift and leak:**
  - The joint opens once $F_p$ exceeds the total preload, $n F_i$. $F_i$ comes from a torque input (default 60 in-lb for a 1/4-20 into aluminum) with $T = K F_i d$, $K = 0.2$ [Shigley].
  - The flag is "joint separates, leaks".
- **O-ring extrusion [T7 Parker handbook, extrusion limits chart]:**
  - The gap at the seal is 0 while the joint is clamped. Once it separates, the gap is the plate lift at the groove line.
  - SF is the allowable gap for a 70 Shore A O-ring at $q$ (read from T7 in S5b and tabulated) divided by the gap.
  - The groove is a face seal with no backup ring.
- **Block (6061-T6):**
  - The weakest block feature is the 1/4-20 thread in aluminum. Stripping shear is $\tau = F_{bolt}/(0.5\pi d L_e)$ (internal thread strips near the bolt major diameter $d = 6.35$ mm), with $L_e$ = the tap depth of 15.2 mm, from the CAD [Shigley thread-strip area].
  - SF is $0.58 S_y / \tau$, with the minimum $S_y = 240$ MPa [R5].
  - The channel floor stress (a slot under pressure in a 1 in block) is negligible. The app shows it as a note.
- **Failure pressure:** Cover and bolt-after-separation modes are linear in $q$, but joint separation and O-ring extrusion are not (the gap stays 0 until the joint opens). So every $p_{fail}$ is found numerically by bisection on $SF(p) = 1$ from 0 to 2000 psig. The app lists every mode's failure pressure, and the lowest one is marked "first failure".

### 3.9 Failure animation

The animation runs when any SF falls below 1 at the current slider value. One SVG animation is drawn for each mode:

- **Cover:** it bows out, then cracks radiate from the bolt holes and fragments fly.
- **Bolts:** they stretch and the cover lifts.
- **O-ring:** it squeezes out of the groove at the gap.
- **Block thread:** a bolt pulls out.
- **Joint separation:** air streaks leak at the seal.

Each shows "FAILURE: <mode> at <p_fail> psig". The animations are schematic.

## 4. Validation plan (S5b tests)

Values are checked to 4 significant figures (gate asks 3) against Anderson [T1] Appendix A (isentropic) and Appendix B (normal shock), with $\gamma = 1.4$.

| $M$ | $p_0/p$ | $T_0/T$ | $A/A^*$ |
|---|---|---|---|
| 0.5 | 1.186 | 1.050 | 1.340 |
| 1.5 | 3.671 | 1.450 | 1.176 |
| 2.0 | 7.824 | 1.800 | 1.688 |
| 3.0 | 36.73 | 2.800 | 4.235 |

| $M_1$ | $p_2/p_1$ | $M_2$ | $p_{02}/p_{01}$ |
|---|---|---|---|
| 1.5 | 2.458 | 0.7011 | 0.9298 |
| 2.0 | 4.500 | 0.5774 | 0.7209 |
| 3.0 | 10.33 | 0.4752 | 0.3283 |

The tests also cover:

- **Inversion:** $M(A/A^*)$ round-trips on both branches to $10^{-9}$.
- **Rayleigh pitot:** $p_{02}/p_1$ at $M = 2$ is 5.640 [T1 Appendix B].
- **Regime boundaries (hand calculation):**
  - With the design_calc numbers for $M_e = 1.7$ and $A_e/A^* = 1.3376$ at $p_a = 14.696$ psia, the first critical point is 2.75 psig, a shock at the exit is 7.94 psig and the design point is 57.84 psig.
  - The tests also recompute these for each tier's CAD $\epsilon$.
  - The solver must report the expected regime 0.1 psig on each side of every boundary.
- **Shock position:** it moves monotonically from the throat to the exit as $p_0$ rises from $r_1$ to $r_2$.
- **Mass flow and thrust:** match `design_calc_out.json` at 40 psig, design and 100 psig, to 0.5 % (allowing for the CAD vs calc area difference, -0.03 %).
- **Structural:** cover $\sigma$ and the bolt SF match design_calc for the same $b$ and $t$.
- **Failure trigger:** for each mode, call the physics function at $p_{fail} \pm 0.5$ psig, including modes above the 150 psig slider (tested with a thin cover so they fall inside it). The failure state must be off below and on above. A DOM test in headless Chromium (Playwright) checks that the overlay appears.

## 5. CFD and FEA cases that feed the app (S6 to S8)

| Case | Tool | Feeds |
|---|---|---|
| Inviscid supersonic wedge tutorial | SU2 Euler | Solver check against the oblique-shock relation [T1 ch. 4] |
| Each tier, design $p_0$, Euler and RANS k-omega SST [P14] | SU2 + Gmsh [P15, P16] | CFD $M(x)$ and $p/p_0(x)$ overlay, RANS exit Mach, BL loss calibration |
| Each tier, shock-in-nozzle $p_0$ (between $r_1$ and $r_2$) and over-expanded $p_0$ (40 psig) | SU2 RANS | Shock position vs 1-D, separation point vs Summerfield [P1, P4, P5] |
| Cover plate, 125 psig | Fusion linear static, CalculiX cross-check [T6] | $k_{plate}$ |
| Cover plate near failure | CalculiX nonlinear | Deflection check of the failure animation pressure |

## 6. Coverage check against section 6 of the prompt

| Section 6 item | Plan section |
|---|---|
| Design selector with dimensions | 2 |
| Supply pressure 0 to 150 psig, supply temperature, ambient pressure | 2 |
| Cover material and thickness | 2, 3.8 |
| Flow regime with shock position | 3.3 |
| Mach number and p/p0 profiles, CFD overlay, animated diagram | 3.4 |
| Virtual taps 1 to 5 (psia, psig, Mach, T) | 3.5 |
| Mass flow, scfm, exit velocity, thrust split, friction estimate, pitot, condensation | 3.6 |
| Equations panel with values filled in | 3.7 |
| Cover stress, bolt load, O-ring extrusion, block stress, SF colors | 3.8 |
| Failure animation and the pressure at which each mode triggers | 3.8, 3.9 |

## 7. Sources

- T1, T3, T4, T7 and T8, plus P1, P3 to P5, P8, P9 and P13 to P16, as listed in `research/citations.md`.
- R1, R2, R4 and R5, as listed in `research/citations.md` and `research/sources_S2.md`.
- MK05: `design/design_basis.md`.
- Shigley: Budynas, R.G., Nisbett, J.K., *Shigley's Mechanical Engineering Design*, 10th ed., McGraw-Hill, 2015, ch. 8 (torque-preload $T = KF_id$, thread stripping area). Add it to citations.md in S5b.
- SAE J429 and ASME B1.1, as flagged in design_basis.md.
