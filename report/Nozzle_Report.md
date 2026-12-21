# Design of a Mach 1.7 Supersonic Air Nozzle in Three Sizes

Brewster Smyers

Independent Design Project, December 2026

Abstract. This report gives the design of a flat nozzle that narrows to a throat and then widens to accelerate dry compressed air to Mach 1.7. Three sizes, called S, M and L, share one exit-to-throat area ratio of 1.338 and one design supply pressure of 57.8 psig, and they differ only in throat area (24 / 40 / 63 mm²). Ideal one-dimensional flow theory, with no friction or heat loss, gives an exit velocity of 464.3 m/s for all three and a design thrust of 13.1 / 21.9 / 34.5 N from the smallest size to the largest. The S nozzle needs 49.9 scfm, which a shop compressor with a 30 gal receiver can hold for about 16 to 20 s, so it is the recommended first build.

Index Terms. High-speed airflow, supersonic nozzle, Mach number, shock wave, thrust.

## I. Introduction

The goal of this project is a Mach 1.7 nozzle that runs on compressed air. Its flat channel narrows to a throat and then widens, which lets the air pass the speed of sound. The nozzle is milled from 6061-T6 aluminum and closed with a cast acrylic window so the flow can be seen, and the test plan compares measured wall pressures with ideal one-dimensional flow theory, including shock waves [1], over the full range of supply pressures.

The department air supply has not been measured yet, so three sizes bracket the likely supplies. All three have the same area ratio and run at the same supply pressure, which means every Mach number and pressure ratio in this report applies to all three. Only the mass flow and the thrust scale with the throat area.

## II. Nozzle Geometry

Table I lists the main dimensions, which come from the CAD models. The S nozzle uses a straight 8° wall in the widening section, which is simple to mill and loses 0.3 % of thrust because the air leaves at a slight angle (exit-angle factor λ = 0.997). M and L use the shortest curved wall that still gives an even, straight exit flow, found with a standard supersonic design method (MOC) [1], [2]. Each throat has a start arc of radius 2ht, and the inlet chamber is seven throat widths wide, which keeps the air there nearly still at Mach 0.083. Fig. 1 compares the three wall shapes.

![Fig. 1](fig/walls.png)

Fig. 1. Upper wall of the flow channel for the three nozzles, measured from the throat. The inlet chamber is on the left and the exit plane is the short vertical line on the right. Each channel is symmetric about y = 0.

Table I. Nozzle dimensions

| Quantity | S | M | L |
|---|---|---|---|
| Throat width, ht (mm) | 4.0 | 5.0 | 7.0 |
| Channel depth, d (mm) | 6.0 | 8.0 | 9.0 |
| Throat area, A* (mm²) | 24 | 40 | 63 |
| Exit width (mm) | 5.35 | 6.69 | 9.36 |
| Exit area, Ae (mm²) | 32.1 | 53.5 | 84.3 |
| Ae / A*, CAD (design 1.3376) | 1.3373 | 1.3376 | 1.3375 |
| Widening length (mm) | 5.36 | 7.99 | 11.19 |
| Widening wall shape | 8° straight | Curved, MOC | Curved, MOC |
| Exit-angle factor, λ | 0.997 | 1.000 | 1.000 |
| Supply port | 1/4 NPT | 3/8 NPT | 1/2 NPT |

## III. Mach Number

The exit Mach number sets the area ratio and the supply pressure. Equations (1) to (3) are the standard relations for ideal air flowing with no friction or heat loss [1].

    M = V / a, a = sqrt(γ R T)    (1)

    A/A* = (1/M) [ (2/(γ+1)) (1 + (γ−1)/2 M²) ]^((γ+1)/(2(γ−1)))    (2)

    T0/T = 1 + (γ−1)/2 M², p0/p = (T0/T)^(γ/(γ−1))    (3)

- Variables. M is the Mach number, V the local flow speed, a the speed of sound, γ = 1.4 the ratio of specific heats of air, R = 287 J/(kg K) the gas constant, T the local air temperature, A the channel area at a station, A* the throat area where M = 1, and T0 and p0 the temperature and pressure of the still air in the inlet chamber, with T0 = 293 K.
- Area ratio. Equation (2) with Me = 1.70 gives Ae/A* = 1.338. The CAD exit areas give 1.3373 / 1.3376 / 1.3375 for S / M / L, within 0.03 % of the target.
- Pressure and temperature ratios. Equation (3) at Me = 1.70 gives T0/Te = 1.578 and p0/pe = 4.936.
- Design supply pressure. The exit is matched when pe equals ambient, 14.696 psia, so p0 = 4.936 × 14.696 = 72.54 psia, or 57.84 psig.
- Exit velocity. Te = 293 / 1.578 = 185.7 K, so ae = 273.1 m/s and Ve = Me ae = 464.3 m/s. These exit values are the same for all three sizes.
- Below 2.75 psig the air never reaches the speed of sound, even at the throat.
- From 2.75 to 7.94 psig the air passes the speed of sound after the throat, then a shock wave, a sudden jump in pressure that slows the air below sonic speed, stands in the widening section. At 5 psig the shock sits 3.22 / 3.02 / 4.23 mm past the throat for S / M / L, and the exit Mach number drops to 0.562.
- From 7.94 to 57.84 psig the exit Mach number is 1.70 and the jet is over-expanded, meaning it leaves below room pressure, so angled shock waves form outside the exit. Below about 14.3 psig the Summerfield rule predicts that the flow peels away from the walls inside the nozzle [3].
- Above 57.84 psig the exit Mach number stays at 1.70 and the jet is under-expanded, meaning it leaves above room pressure, so it keeps spreading and speeding up past the exit. At 100 psig the exit pressure is 23.24 psia.

## IV. Mass Flow and Thrust

Once the air at the throat reaches the speed of sound (choked flow), the mass flow depends only on the supply conditions and the throat area, and the thrust follows from a momentum balance on the nozzle [1].

    ṁ = C p0 A* / sqrt(T0), C = sqrt(γ/R) (2/(γ+1))^((γ+1)/(2(γ−1)))    (4)

    F = λ ṁ Ve + (pe − pa) Ae    (5)

- Variables. ṁ is the mass flow, C = 0.0404 s K^½/m for air, F the thrust, λ the exit-angle factor from Table I, Ve the exit velocity, pe the exit pressure, pa the ambient pressure (14.696 psia) and Ae = 1.338 A* the exit area.
- The first term of (5) is the momentum thrust and the second is the pressure thrust, which adds to the total when the jet leaves above room pressure and takes away from it when it leaves below.
- At the design point pe = pa, so the pressure term is zero and F = λ ṁ Ve. For S this is 0.997 × 0.0283 kg/s × 464.3 m/s = 13.1 N.
- At 100 psig the mass flow rises in proportion to p0. Me and Ve do not change. The exit pressure is 8.54 psi above ambient, which adds 1.89 / 3.15 / 4.96 N of pressure thrust for S / M / L.
- At 5 psig the shock leaves a subsonic exit at Me = 0.562 with pe = pa and Ve = 187.2 m/s, so F = ṁ Ve and the thrust is small.

Table II. Exit conditions, mass flow and thrust from one-dimensional theory

| Quantity | 5 psig | 57.8 psig (design) | 100 psig |
|---|---|---|---|
| Supply pressure, p0 (psig) | 5 | 57.8 | 100 |
| Exit Mach number, Me | 0.562 | 1.700 | 1.700 |
| Exit pressure, pe (psia) | 14.70 | 14.70 | 23.24 |
| Exit velocity, Ve (m/s) | 187.2 | 464.3 | 464.3 |
| Mass flow, S (g/s) | 7.7 | 28.3 | 44.8 |
| Mass flow, M (g/s) | 12.8 | 47.2 | 74.7 |
| Mass flow, L (g/s) | 20.2 | 74.4 | 117.6 |
| Thrust, S (N) | 1.44 | 13.1 | 22.6 |
| Thrust, M (N) | 2.40 | 21.9 | 37.8 |
| Thrust, L (N) | 3.78 | 34.5 | 59.6 |

## V. Centreline Mach Number

Fig. 2 plots the computed Mach number along the centreline of the S nozzle at the three supply pressures of Table II, from a two-dimensional turbulent flow model [4], [5]. At the design pressure the Mach number passes 1.0 at the throat and reaches an average of 1.681 at the exit, 1.1 % below the 1-D value because the slow layer of air along the walls narrows the usable exit area. At 100 psig the flow inside the nozzle is the same, and past the exit the jet keeps expanding to a peak of M 2.69 about 9 mm downstream. At 5 psig the flow reaches M 1.0 just past the throat and then slows, so the exit is subsonic as the 1-D model predicts, but the shock is a weak, spread-out compression near the throat instead of a sharp shock wave.

![Fig. 2](fig/centreline_S.png)

Fig. 2. Centreline Mach number of the S nozzle against distance from the throat at three supply pressures. Dotted vertical lines mark the throat and the exit plane, and the dashed horizontal line is the 1-D design exit Mach number.

## VI. Air Supply

Table III gives the air each size needs at the design point. Run times assume a receiver charged to 125 psig that is drawn down to the regulated supply pressure plus a 5 psi regulator drop, with the short time if the tank air cools as it empties and the long time if it stays at room temperature. The exit temperature of 185.7 K is far below the dew point of shop air, so the air must be dried to a dew point of −40 °C or lower to keep water from condensing in the jet [6].

Table III. Air demand and run time at the design point

| Quantity | S | M | L |
|---|---|---|---|
| Design air demand (scfm) | 49.9 | 83.1 | 130.9 |
| Run time, 30 gal receiver (s) | 16 to 20 | 9 to 12 | 6 to 8 |
| Run time, 60 gal receiver (s) | 32 to 41 | 19 to 25 | 12 to 16 |

## VII. Conclusion

The three nozzles share one exit Mach number of 1.70, one area ratio of 1.338 and one design supply pressure of 57.8 psig, and the CAD area ratios match the target within 0.03 %. Design thrust is 13.1 / 21.9 / 34.5 N and grows to 22.6 / 37.8 / 59.6 N at 100 psig. The S nozzle is the recommended first build. It has the lowest air demand at 49.9 scfm, runs 16 to 20 s on a 30 gal receiver, and has the simplest straight-walled shape, while M and L show the same Mach number behavior at higher flow.

## References

[1] J. D. Anderson, Modern Compressible Flow With Historical Perspective, 3rd ed. McGraw-Hill, 2003.

[2] B. M. Argrow and G. Emanuel, "Comparison of minimum length nozzles," J. Fluids Eng., vol. 110, no. 3, pp. 283–288, 1988.

[3] A. Hadjadj and M. Onofri, "Nozzle flow separation," Shock Waves, vol. 19, no. 3, pp. 163–169, 2009.

[4] F. R. Menter, "Two-equation eddy-viscosity turbulence models for engineering applications," AIAA J., vol. 32, no. 8, pp. 1598–1605, 1994.

[5] T. D. Economon, F. Palacios, S. R. Copeland, T. W. Lukaczyk, and J. J. Alonso, "SU2: An open-source suite for multiphysics simulation and design," AIAA J., vol. 54, no. 3, pp. 828–846, 2016.

[6] P. P. Wegener and L. M. Mack, "Condensation in supersonic and hypersonic wind tunnels," Adv. Appl. Mech., vol. 5, pp. 307–447, 1958.

