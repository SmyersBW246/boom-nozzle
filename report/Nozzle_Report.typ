#set document(title: "Mach 1.7 Supersonic Air Nozzle", author: "Brewster Smyers")
#set page(paper: "us-letter", margin: (x: 0.95in, top: 0.75in, bottom: 0.8in),
  footer: context align(center, text(size: 10pt, counter(page).display("1"))))
#set text(font: "Times New Roman", size: 11pt, fill: black, lang: "en")
#set par(justify: true, leading: 0.6em, spacing: 0.75em)
#set heading(numbering: "I.")
#show heading.where(level: 1): it => block(above: 1.15em, below: 0.7em, width: 100%,
  align(center, text(size: 11pt, weight: "regular", tracking: 0.04em,
    [#if it.numbering != none [#counter(heading).display("I.") #h(0.35em)]#upper(it.body)])))
#set list(indent: 0.6em, body-indent: 0.5em, spacing: 0.6em, marker: [•])
#set math.equation(numbering: "(1)")
#show math.equation: set text(size: 11pt)
#set figure(gap: 0.6em, placement: auto)
#set place(clearance: 1.2em)
#set figure.caption(separator: [. ])
#show figure.caption: set text(size: 10.5pt)
#show figure.caption: it => block(width: 100%, align(left, it))
#show figure.where(kind: table): set figure.caption(position: top)
#show figure.where(kind: table): set figure(supplement: [TABLE], numbering: "I")
#show figure.where(kind: image): set figure(supplement: [Fig.])
#show figure.where(kind: table): set block(breakable: false)
#align(center)[#text(size: 20pt)[Design of a Mach 1.7 Supersonic Air Nozzle in Three Sizes]
#v(0.9em)
#text(size: 12pt)[Brewster Smyers]
#v(0.15em)
#text(size: 10.5pt, style: "italic")[Independent Design Project, December 2026]]
#v(1.2em)
#par(justify: true)[#text(weight: "bold", style: "italic")[Abstract] #h(0.5em) This report gives the design of a flat nozzle that narrows to a throat and then widens to accelerate dry compressed air to Mach 1.7. Three sizes, called S, M and L, share one exit-to-throat area ratio of 1.338 and one design supply pressure of 57.8 psig, and they differ only in throat area (24 / 40 / 63 mm#super[2]). Ideal one-dimensional flow theory, with no friction or heat loss, gives an exit velocity of 464.3 #box[m/s] for all three and a design thrust of 13.1 / 21.9 / 34.5 N from the smallest size to the largest. The S nozzle needs 49.9 scfm, which a shop compressor with a 30 gal receiver can hold for about 16 to 20 s, so it is the recommended first build.]
#par(justify: true)[#text(weight: "bold", style: "italic")[Index Terms] #h(0.5em) High-speed airflow, supersonic nozzle, Mach number, shock wave, thrust.]

= Introduction

#h(1em)The goal of this project is a Mach 1.7 nozzle that runs on compressed air. Its flat channel narrows to a throat and then widens, which lets the air pass the speed of sound. The nozzle is milled from 6061-T6 aluminum and closed with a cast acrylic window so the flow can be seen, and the test plan compares measured wall pressures with ideal one-dimensional flow theory, including shock waves [1], over the full range of supply pressures.

#h(1em)The department air supply has not been measured yet, so three sizes bracket the likely supplies. All three have the same area ratio and run at the same supply pressure, which means every Mach number and pressure ratio in this report applies to all three. Only the mass flow and the thrust scale with the throat area.

= Nozzle Geometry

#h(1em)Table I lists the main dimensions, which come from the CAD models. The S nozzle uses a straight 8° wall in the widening section, which is simple to mill and loses 0.3 % of thrust because the air leaves at a slight angle (exit-angle factor $lambda$ = 0.997). M and L use the shortest curved wall that still gives an even, straight exit flow, found with a standard supersonic design method (MOC) [1], [2]. Each throat has a start arc of radius 2$h_t$, and the inlet chamber is seven throat widths wide, which keeps the air there nearly still at Mach 0.083. Fig. 1 compares the three wall shapes.

#figure(image("fig/walls.png", width: 100%), caption: [Upper wall of the flow channel for the three nozzles, measured from the throat. The inlet chamber is on the left and the exit plane is the short vertical line on the right. Each channel is symmetric about y = 0.])

#figure(kind: table, placement: auto, caption: [Nozzle dimensions],
  text(size: 10.5pt)[#table(columns: (1fr, auto, auto, auto), stroke: none, inset: (x: 6pt, y: 3.4pt), align: (x, y) => if x == 0 { left } else { center },
  table.hline(stroke: 0.9pt),
  [Quantity],[S],[M],[L],
  table.hline(stroke: 0.5pt),
  [Throat width, $h_t$ (mm)],[4.0],[5.0],[7.0],
  [Channel depth, d (mm)],[6.0],[8.0],[9.0],
  [Throat area, $A^*$ (mm#super[2])],[24],[40],[63],
  [Exit width (mm)],[5.35],[6.69],[9.36],
  [Exit area, $A_e$ (mm#super[2])],[32.1],[53.5],[84.3],
  [$A_e slash A^*$, CAD (design 1.3376)],[1.3373],[1.3376],[1.3375],
  [Widening length (mm)],[5.36],[7.99],[11.19],
  [Widening wall shape],[8° straight],[Curved, MOC],[Curved, MOC],
  [Exit-angle factor, $lambda$],[0.997],[1.000],[1.000],
  [Supply port],[1/4 NPT],[3/8 NPT],[1/2 NPT],
  table.hline(stroke: 0.9pt),
)])

= Mach Number

#h(1em)The exit Mach number sets the area ratio and the supply pressure. Equations (1) to (3) are the standard relations for ideal air flowing with no friction or heat loss [1].

$ M = V / a, quad a = sqrt(gamma R T) $

$ A / A^* = 1/M [2/(gamma+1) (1 + (gamma-1)/2 M^2)]^((gamma+1)/(2(gamma-1))) $

$ T_0 / T = 1 + (gamma-1)/2 M^2, quad p_0 / p = (T_0 / T)^(gamma/(gamma-1)) $

- Variables. $M$ is the Mach number, $V$ the local flow speed, $a$ the speed of sound, $gamma$ = 1.4 the ratio of specific heats of air, $R$ = 287 J/(kg K) the gas constant, $T$ the local air temperature, $A$ the channel area at a station, $A^*$ the throat area where $M$ = 1, and $T_0$ and $p_0$ the temperature and pressure of the still air in the inlet chamber, with $T_0$ = 293 K.
- Area ratio. Equation (2) with $M_e$ = 1.70 gives $A_e slash A^*$ = 1.338. The CAD exit areas give 1.3373 / 1.3376 / 1.3375 for S / M / L, within 0.03 % of the target.
- Pressure and temperature ratios. Equation (3) at $M_e$ = 1.70 gives $T_0 slash T_e$ = 1.578 and $p_0 slash p_e$ = 4.936.
- Design supply pressure. The exit is matched when $p_e$ equals ambient, 14.696 psia, so $p_0$ = 4.936 × 14.696 = 72.54 psia, or 57.84 psig.
- Exit velocity. $T_e$ = 293 / 1.578 = 185.7 K, so $a_e$ = 273.1 #box[m/s] and $V_e$ = $M_e$ $a_e$ = 464.3 #box[m/s]. These exit values are the same for all three sizes.
- Below 2.75 psig the air never reaches the speed of sound, even at the throat.
- From 2.75 to 7.94 psig the air passes the speed of sound after the throat, then a shock wave, a sudden jump in pressure that slows the air below sonic speed, stands in the widening section. At 5 psig the shock sits 3.22 / 3.02 / 4.23 mm past the throat for S / M / L, and the exit Mach number drops to 0.562.
- From 7.94 to 57.84 psig the exit Mach number is 1.70 and the jet is over-expanded, meaning it leaves below room pressure, so angled shock waves form outside the exit. Below about 14.3 psig the Summerfield rule predicts that the flow peels away from the walls inside the nozzle [3].
- Above 57.84 psig the exit Mach number stays at 1.70 and the jet is under-expanded, meaning it leaves above room pressure, so it keeps spreading and speeding up past the exit. At 100 psig the exit pressure is 23.24 psia.

= Mass Flow and Thrust

#h(1em)Once the air at the throat reaches the speed of sound (choked flow), the mass flow depends only on the supply conditions and the throat area, and the thrust follows from a momentum balance on the nozzle [1].

$ dot(m) = C p_0 A^* / sqrt(T_0), quad C = sqrt(gamma / R) (2/(gamma+1))^((gamma+1)/(2(gamma-1))) $

$ F = lambda dot(m) V_e + (p_e - p_a) A_e $

- Variables. $dot(m)$ is the mass flow, $C$ = 0.0404 s K#super[1/2]/m for air, $F$ the thrust, $lambda$ the exit-angle factor from Table I, $V_e$ the exit velocity, $p_e$ the exit pressure, $p_a$ the ambient pressure (14.696 psia) and $A_e$ = 1.338 $A^*$ the exit area.
- The first term of (5) is the momentum thrust and the second is the pressure thrust, which adds to the total when the jet leaves above room pressure and takes away from it when it leaves below.
- At the design point $p_e$ = $p_a$, so the pressure term is zero and $F$ = $lambda$ $dot(m)$ $V_e$. For S this is 0.997 × 0.0283 #box[kg/s] × 464.3 #box[m/s] = 13.1 N.
- At 100 psig the mass flow rises in proportion to $p_0$. $M_e$ and $V_e$ do not change. The exit pressure is 8.54 psi above ambient, which adds 1.89 / 3.15 / 4.96 N of pressure thrust for S / M / L.
- At 5 psig the shock leaves a subsonic exit at $M_e$ = 0.562 with $p_e$ = $p_a$ and $V_e$ = 187.2 #box[m/s], so $F$ = $dot(m)$ $V_e$ and the thrust is small.

#figure(kind: table, placement: none, caption: [Exit conditions, mass flow and thrust from one-dimensional theory],
  text(size: 10.5pt)[#table(columns: (1fr, auto, auto, auto), stroke: none, inset: (x: 6pt, y: 3.4pt), align: (x, y) => if x == 0 { left } else { center },
  table.hline(stroke: 0.9pt),
  [Quantity],[5 psig],[57.8 psig (design)],[100 psig],
  table.hline(stroke: 0.5pt),
  [Supply pressure, $p_0$ (psig)],[5],[57.8],[100],
  [Exit Mach number, $M_e$],[0.562],[1.700],[1.700],
  [Exit pressure, $p_e$ (psia)],[14.70],[14.70],[23.24],
  [Exit velocity, $V_e$ (#box[m/s])],[187.2],[464.3],[464.3],
  [Mass flow, S (#box[g/s])],[7.7],[28.3],[44.8],
  [Mass flow, M (#box[g/s])],[12.8],[47.2],[74.7],
  [Mass flow, L (#box[g/s])],[20.2],[74.4],[117.6],
  [Thrust, S (N)],[1.44],[13.1],[22.6],
  [Thrust, M (N)],[2.40],[21.9],[37.8],
  [Thrust, L (N)],[3.78],[34.5],[59.6],
  table.hline(stroke: 0.9pt),
)])

= Centreline Mach Number

#h(1em)Fig. 2 plots the computed Mach number along the centreline of the S nozzle at the three supply pressures of Table II, from a two-dimensional turbulent flow model [4], [5]. At the design pressure the Mach number passes 1.0 at the throat and reaches an average of 1.681 at the exit, 1.1 % below the 1-D value because the slow layer of air along the walls narrows the usable exit area. At 100 psig the flow inside the nozzle is the same, and past the exit the jet keeps expanding to a peak of M 2.69 about 9 mm downstream. At 5 psig the flow reaches M 1.0 just past the throat and then slows, so the exit is subsonic as the 1-D model predicts, but the shock is a weak, spread-out compression near the throat instead of a sharp shock wave.

#figure(image("fig/centreline_S.png", width: 100%), caption: [Centreline Mach number of the S nozzle against distance from the throat at three supply pressures. Dotted vertical lines mark the throat and the exit plane, and the dashed horizontal line is the 1-D design exit Mach number.])

= Air Supply

#h(1em)Table III gives the air each size needs at the design point. Run times assume a receiver charged to 125 psig that is drawn down to the regulated supply pressure plus a 5 psi regulator drop, with the short time if the tank air cools as it empties and the long time if it stays at room temperature. The exit temperature of 185.7 K is far below the dew point of shop air, so the air must be dried to a dew point of −40 °C or lower to keep water from condensing in the jet [6].

#figure(kind: table, placement: none, caption: [Air demand and run time at the design point],
  text(size: 10.5pt)[#table(columns: (1fr, auto, auto, auto), stroke: none, inset: (x: 6pt, y: 3.4pt), align: (x, y) => if x == 0 { left } else { center },
  table.hline(stroke: 0.9pt),
  [Quantity],[S],[M],[L],
  table.hline(stroke: 0.5pt),
  [Design air demand (scfm)],[49.9],[83.1],[130.9],
  [Run time, 30 gal receiver (s)],[16 to 20],[9 to 12],[6 to 8],
  [Run time, 60 gal receiver (s)],[32 to 41],[19 to 25],[12 to 16],
  table.hline(stroke: 0.9pt),
)])

= Conclusion

#h(1em)The three nozzles share one exit Mach number of 1.70, one area ratio of 1.338 and one design supply pressure of 57.8 psig, and the CAD area ratios match the target within 0.03 %. Design thrust is 13.1 / 21.9 / 34.5 N and grows to 22.6 / 37.8 / 59.6 N at 100 psig. The S nozzle is the recommended first build. It has the lowest air demand at 49.9 scfm, runs 16 to 20 s on a 30 gal receiver, and has the simplest straight-walled shape, while M and L show the same Mach number behavior at higher flow.

#heading(numbering: none)[References]
#set text(size: 10pt)
#set par(justify: false)
#grid(columns: (2.2em, 1fr), row-gutter: 0.55em,
  [[1]], [J. D. Anderson, _Modern Compressible Flow With Historical Perspective_, 3rd ed. McGraw-Hill, 2003.],
  [[2]], [B. M. Argrow and G. Emanuel, "Comparison of minimum length nozzles," _J. Fluids Eng._, vol. 110, no. 3, pp. 283–288, 1988.],
  [[3]], [A. Hadjadj and M. Onofri, "Nozzle flow separation," _Shock Waves_, vol. 19, no. 3, pp. 163–169, 2009.],
  [[4]], [F. R. Menter, "Two-equation eddy-viscosity turbulence models for engineering applications," _AIAA J._, vol. 32, no. 8, pp. 1598–1605, 1994.],
  [[5]], [T. D. Economon, F. Palacios, S. R. Copeland, T. W. Lukaczyk, and J. J. Alonso, "SU2: An open-source suite for multiphysics simulation and design," _AIAA J._, vol. 54, no. 3, pp. 828–846, 2016.],
  [[6]], [P. P. Wegener and L. M. Mack, "Condensation in supersonic and hypersonic wind tunnels," _Adv. Appl. Mech._, vol. 5, pp. 307–447, 1958.],
)
