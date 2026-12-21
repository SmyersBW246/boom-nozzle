# Proposal to Build and Test a Mach 1.7 Supersonic Air Nozzle

Brewster Smyers

Independent Design Project Proposal, December 2026

Abstract. I designed a flat air nozzle that narrows to a throat and then widens, so that dry shop air speeds up past the speed of sound and leaves at Mach 1.7. It comes in three sizes, S, M and L, which share one exit-to-throat area ratio of 1.338 and one design supply pressure of 57.8 psig. This proposal sums up the research behind the design, the design, CAD, machining and simulation work that is already done, what I concluded from it, and what I need to build and test the small size. The S nozzle gives 13.1 N of thrust at the design point and needs 49.9 scfm of air, which a 30 gal receiver can supply for about 16 to 20 s.

Index Terms. High-speed airflow, supersonic nozzle, Mach number, shock wave, thrust.

## I. Research

The goal is a nozzle that pushes compressed air to Mach 1.7 and has a clear acrylic window, so a light-and-mirror camera setup can show the shock waves inside and past the exit. I used the standard textbook relations for ideal air that flows with no friction or heat loss [1] to set the shape and the supply pressure, and then checked them against computer simulations (Section II).

### A. Mach number

The Mach number is the flow speed divided by the local speed of sound. Equations (1) to (3) link it to the channel area, the temperature and the pressure [1].

    M = V / a, a = sqrt(γ R T)    (1)

    A/A* = (1/M) [ (2/(γ+1)) (1 + (γ−1)/2 M²) ]^((γ+1)/(2(γ−1)))    (2)

    T0/T = 1 + (γ−1)/2 M², p0/p = (T0/T)^(γ/(γ−1))    (3)

- In these equations M is the Mach number, V the flow speed, a the speed of sound, γ = 1.4 for air, R = 287 J/(kg K), T the air temperature, A the channel area, A* the throat area where M = 1, and T0 and p0 the temperature and pressure of the still air in the inlet chamber, with T0 = 293 K.
- Equation (2) with Me = 1.70 gives an exit-to-throat area ratio of 1.338, so every size was drawn with that ratio. The CAD exit areas give 1.3373 / 1.3376 / 1.3375 for S / M / L, within 0.03 % of the target.
- Equation (3) at Me = 1.70 gives T0/Te = 1.578 and p0/pe = 4.936. The jet leaves cleanly when its exit pressure equals room pressure (14.696 psia), so the design supply pressure is p0 = 4.936 × 14.696 = 72.54 psia, or 57.84 psig.
- At that point the exit air is at Te = 185.7 K, so the speed of sound there is ae = 273.1 m/s and the exit speed is Ve = Me ae = 464.3 m/s for all three sizes.
- Below 2.75 psig the air never reaches the speed of sound, even at the throat, so the nozzle acts like a plain restriction.
- From 2.75 to 7.94 psig the air goes past the speed of sound after the throat and then hits a shock wave, a sudden jump in pressure that slows it back below sonic speed. At 5 psig the shock sits 3.22 / 3.02 / 4.23 mm past the throat for S / M / L, so the exit Mach number drops to 0.562.
- From 7.94 to 57.84 psig the exit Mach number is 1.70 but the jet leaves below room pressure, so angled shock waves form just outside the exit. Below about 14.3 psig a common rule of thumb for this case (the Summerfield rule [3]) predicts that the flow peels off the walls inside the nozzle.
- Above 57.84 psig the exit Mach number stays at 1.70 and the jet leaves above room pressure, so it keeps spreading and speeding up past the exit. At 100 psig the exit pressure is 23.24 psia.

### B. Thrust

Once the throat reaches the speed of sound the flow is choked, which means the mass flow depends only on the supply pressure, the supply temperature and the throat area. The thrust then follows from a momentum balance on the nozzle [1].

    ṁ = C p0 A* / sqrt(T0), C = sqrt(γ/R) (2/(γ+1))^((γ+1)/(2(γ−1)))    (4)

    F = λ ṁ Ve + (pe − pa) Ae    (5)

- In these equations ṁ is the mass flow, C = 0.0404 s K^½/m for air, F the thrust, pa the room pressure, Ae = 1.338 A* the exit area, and λ a factor below 1 that accounts for air leaving at a slight angle.
- The first term of (5) is the push from the moving air and the second is the push from pressure, which adds thrust when the jet leaves above room pressure and takes it away when the jet leaves below.
- At the design point the exit pressure equals room pressure, so the pressure term is zero and F = λ ṁ Ve. For S this is 0.997 × 0.0283 kg/s × 464.3 m/s = 13.1 N.
- Raising the supply to 100 psig raises the mass flow in proportion to p0 while Me and Ve stay the same, so the thrust grows. The exit pressure is then 8.54 psi above room pressure, which adds 1.89 / 3.15 / 4.96 N of pressure thrust for S / M / L.
- At 5 psig the shock leaves the exit below sonic speed at Me = 0.562 and Ve = 187.2 m/s, so the thrust is small. Table I lists the full set.

Table I. Exit conditions, mass flow and thrust from ideal flow theory

| Supply pressure | 5 psig | 57.8 psig (design) | 100 psig |
|---|---|---|---|
| Exit Mach number, Me | 0.562 | 1.700 | 1.700 |
| Exit velocity, Ve (m/s) | 187.2 | 464.3 | 464.3 |
| Mass flow, S (g/s) | 7.7 | 28.3 | 44.8 |
| Mass flow, M (g/s) | 12.8 | 47.2 | 74.7 |
| Mass flow, L (g/s) | 20.2 | 74.4 | 117.6 |
| Thrust, S (N) | 1.44 | 13.1 | 22.6 |
| Thrust, M (N) | 2.40 | 21.9 | 37.8 |
| Thrust, L (N) | 3.78 | 34.5 | 59.6 |

## II. Background Work

### A. Design

The department air supply has not been measured, so I designed three sizes that bracket the likely supply. They have throat areas of 24 / 40 / 63 mm² and the same area ratio and supply pressure, so the Mach number results apply to all three and only the mass flow and thrust change with size. The S nozzle has a straight 8° widening wall, which is simple to mill and loses 0.3 % of thrust. M and L use the shortest curved wall that still gives an even, straight exit flow, found with a standard graphical method for supersonic nozzles [1], [2]. Fig. 1 compares the three walls.

![Fig. 1](fig/walls.png)

Fig. 1. Upper wall of the air channel for the three nozzle sizes, measured from the throat. Air enters from the inlet chamber on the left and leaves at the short vertical line on the right. The channel is a mirror image below y = 0.

### B. CAD and machining plan

Each size is three parts modeled in Fusion. The flow channel is milled into a 6061-T6 aluminum block, a 0.5 in cast acrylic window covers it, and an aluminum frame clamps the window down with ten 1/4-20 bolts that pass through the frame and the block but never through the acrylic. A nitrile O-ring cord in a groove around the channel seals the window, and air enters through a 1/4 NPT port. I wrote the CNC programs for the Haas VF-1 in the lab, five setups per size from facing to tapping. For S the setup sheets estimate about 95 min of cutting time.

### C. Flow and stress simulation

To check the hand calculations I ran a two-dimensional computer airflow simulation that includes wall friction and turbulence (SU2 [4], [5]). Fig. 2 plots the Mach number it gives along the centreline of the S nozzle at three supply pressures. At the design pressure the average exit Mach number is 1.681, 1.1 % below ideal theory, because a thin slow layer of air along each wall takes up part of the exit. The mass flow is within 0.8 % of theory. At 100 psig the jet keeps speeding up past the exit to M 2.69 about 9 mm downstream. At 5 psig the shock comes out as a weak, spread-out squeeze near the throat instead of the sharp wave the ideal theory predicts.

![Fig. 2](fig/centreline_S.png)

Fig. 2. Simulated Mach number along the centreline of the S nozzle at three supply pressures. Dotted vertical lines mark the throat and the exit, and the dashed line is the design exit Mach number of 1.70.

I then ran a computer stress model, which splits each part into many small pieces and solves for the stress in every piece (CalculiX), at 125 psig, the most the shop receiver can deliver. The window reaches 4.4 MPa, so it has a safety factor of 15.8 on the strength of acrylic. The aluminum block has a safety factor of 2.6 on yield 1 mm below the surface. The bolts are the problem. At 60 in-lb each bolt pulls with about 5.3 kN, so the frame presses on the acrylic at 26 to 36 MPa, well above the 10.3 MPa that cast acrylic can carry over a long time [6].

## III. Conclusions

- All three sizes share one area ratio and one supply pressure, so they share the same Mach number behavior, and only the air demand and thrust grow with size.
- The airflow simulation lands within 1.1 % of ideal theory on exit Mach number, so the hand calculations are good enough to size the test and the air supply.
- The S nozzle needs the least air at 49.9 scfm and runs 16 to 20 s on a 30 gal receiver, or 32 to 41 s on 60 gal. Because of that, and its simple straight wall, it should be built first.
- The exit air is at 185.7 K, far below the dew point of shop air, so the supply has to be dried to −40 °C dew point or lower to keep fog out of the jet [7].
- The window easily holds the air pressure, but the bolt clamp over-stresses it, so the clamping has to be fixed before any metal is cut.

## IV. Request

To move from design to a first test, I am asking for the following.

- Approval to build the S nozzle first. It has the lowest air demand and the simplest wall, so it is the simplest way to prove the design before M or L.
- Materials for S, which are 6061-T6 bar for the block (3.625 × 3.513 × 1.05 in) and the frame (3.625 × 3.513 × 0.79 in), 0.5 in cast acrylic for the window, nitrile O-ring cord, ten 1/4-20 grade 5 bolts, a 1/4 NPT fitting, and a polycarbonate shield for the first pressure test.
- Shop time on the Haas VF-1 for five setups, about 95 min of cutting plus setup, and a check that the lab has the small end mills (down to 1/8 in), the #7 drill and the 1/4-20 tap the programs call for.
- Help with the air supply. I need the department supply measured, then access to a receiver charged to 125 psig that can deliver about 50 scfm at 57.8 psig through a dryer rated to −40 °C dew point. The first run would be a proof test at 87 psig behind the shield.
- Your advice on the window clamp. The two fixes I have are dropping the bolt torque to about 15 in-lb, which keeps the O-ring sealed and cuts the pressure on the acrylic to about 7 to 9 MPa, or cutting the window about 0.05 to 0.1 mm below the pocket depth so the frame lands on aluminum. I would like to settle this with you before I post the final programs.

## References

[1] J. D. Anderson, Modern Compressible Flow With Historical Perspective, 3rd ed. McGraw-Hill, 2003.

[2] B. M. Argrow and G. Emanuel, "Comparison of minimum length nozzles," J. Fluids Eng., vol. 110, no. 3, pp. 283–288, 1988.

[3] A. Hadjadj and M. Onofri, "Nozzle flow separation," Shock Waves, vol. 19, no. 3, pp. 163–169, 2009.

[4] F. R. Menter, "Two-equation eddy-viscosity turbulence models for engineering applications," AIAA J., vol. 32, no. 8, pp. 1598–1605, 1994.

[5] T. D. Economon, F. Palacios, S. R. Copeland, T. W. Lukaczyk, and J. J. Alonso, "SU2: An open-source suite for multiphysics simulation and design," AIAA J., vol. 54, no. 3, pp. 828–846, 2016.

[6] Interstate Plastics, "Cast acrylic product information," data sheet. [Online]. Available: https://www.interstateplastics.com/materialspecs/cast-acrylic-product-info-062718.pdf

[7] P. P. Wegener and L. M. Mack, "Condensation in supersonic and hypersonic wind tunnels," Adv. Appl. Mech., vol. 5, pp. 307–447, 1958.

