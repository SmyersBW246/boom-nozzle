#set document(title: "Mach 1.7 Supersonic Air Nozzle", author: "Brewster Smyers")
#set page(paper: "us-letter", margin: (x: 0.95in, top: 0.75in, bottom: 0.8in),
  footer: context align(center, text(size: 10pt, counter(page).display("1"))))
#set text(font: "Times New Roman", size: 11pt, fill: black, lang: "en")
#set par(justify: true, leading: 0.6em, spacing: 0.75em)
#set heading(numbering: (..n) => if n.pos().len() == 1 { numbering("I.", ..n) } else { numbering("A.", n.pos().last()) })
#show heading.where(level: 1): it => block(above: 1.15em, below: 0.7em, width: 100%,
  align(center, text(size: 11pt, weight: "regular", tracking: 0.04em,
    [#if it.numbering != none [#counter(heading).display() #h(0.35em)]#upper(it.body)])))
#show heading.where(level: 2): it => block(above: 0.9em, below: 0.6em,
  text(size: 11pt, weight: "regular", style: "italic", [#counter(heading).display() #h(0.3em)#it.body]))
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
#align(center)[#text(size: 18pt)[Proposal to Build and Test a Mach 1.7 Supersonic Air Nozzle]
#v(0.9em)
#text(size: 12pt)[Brewster Smyers]
#v(0.15em)
#text(size: 10.5pt, style: "italic")[Independent Design Project Proposal, December 2026]]
#v(1.2em)
#par(justify: true)[#text(weight: "bold", style: "italic")[Abstract] #h(0.5em) I designed a flat air nozzle that narrows to a throat and then widens, so that dry shop air speeds up past the speed of sound and leaves at Mach 1.7. It comes in three sizes, S, M and L, which share one exit-to-throat area ratio of 1.338 and one design supply pressure of 57.8 psig. This proposal sums up the research behind the design, the design, CAD, machining and simulation work that is already done, what I concluded from it, and what I need to build and test the small size. The S nozzle gives 13.1 N of thrust at the design point and needs 49.9 scfm of air, which a 30 gal receiver can supply for about 16 to 20 s.]
#par(justify: true)[#text(weight: "bold", style: "italic")[Index Terms] #h(0.5em) High-speed airflow, supersonic nozzle, Mach number, shock wave, thrust.]

= Research

#h(1em)The goal is a nozzle that pushes compressed air to Mach 1.7 and has a clear acrylic window, so a light-and-mirror camera setup can show the shock waves inside and past the exit. I used the standard textbook relations for ideal air that flows with no friction or heat loss [1] to set the shape and the supply pressure, and then checked them against computer simulations (Section II).

== Mach number

#h(1em)The Mach number is the flow speed divided by the local speed of sound. Equations (1) to (3) link it to the channel area, the temperature and the pressure [1].

$ M = V / a, quad a = sqrt(gamma R T) $

$ A / A^* = 1/M [2/(gamma+1) (1 + (gamma-1)/2 M^2)]^((gamma+1)/(2(gamma-1))) $

$ T_0 / T = 1 + (gamma-1)/2 M^2, quad p_0 / p = (T_0 / T)^(gamma/(gamma-1)) $

- In these equations $M$ is the Mach number, $V$ the flow speed, $a$ the speed of sound, $gamma$ = 1.4 for air, $R$ = 287 J/(kg K), $T$ the air temperature, $A$ the channel area, $A^*$ the throat area where $M$ = 1, and $T_0$ and $p_0$ the temperature and pressure of the still air in the inlet chamber, with $T_0$ = 293 K.
- Equation (2) with $M_e$ = 1.70 gives an exit-to-throat area ratio of 1.338, so every size was drawn with that ratio. The CAD exit areas give 1.3373 / 1.3376 / 1.3375 for S / M / L, within 0.03 % of the target.
- Equation (3) at $M_e$ = 1.70 gives $T_0 slash T_e$ = 1.578 and $p_0 slash p_e$ = 4.936. The jet leaves cleanly when its exit pressure equals room pressure (14.696 psia), so the design supply pressure is $p_0$ = 4.936 × 14.696 = 72.54 psia, or 57.84 psig.
- At that point the exit air is at $T_e$ = 185.7 K, so the speed of sound there is $a_e$ = 273.1 #box[m/s] and the exit speed is $V_e$ = $M_e$ $a_e$ = 464.3 #box[m/s] for all three sizes.
- Below 2.75 psig the air never reaches the speed of sound, even at the throat, so the nozzle acts like a plain restriction.
- From 2.75 to 7.94 psig the air goes past the speed of sound after the throat and then hits a shock wave, a sudden jump in pressure that slows it back below sonic speed. At 5 psig the shock sits 3.22 / 3.02 / 4.23 mm past the throat for S / M / L, so the exit Mach number drops to 0.562.
- From 7.94 to 57.84 psig the exit Mach number is 1.70 but the jet leaves below room pressure, so angled shock waves form just outside the exit. Below about 14.3 psig a common rule of thumb for this case (the Summerfield rule [3]) predicts that the flow peels off the walls inside the nozzle.
- Above 57.84 psig the exit Mach number stays at 1.70 and the jet leaves above room pressure, so it keeps spreading and speeding up past the exit. At 100 psig the exit pressure is 23.24 psia.

== Thrust

#h(1em)Once the throat reaches the speed of sound the flow is choked, which means the mass flow depends only on the supply pressure, the supply temperature and the throat area. The thrust then follows from a momentum balance on the nozzle [1].

$ dot(m) = C p_0 A^* / sqrt(T_0), quad C = sqrt(gamma / R) (2/(gamma+1))^((gamma+1)/(2(gamma-1))) $

$ F = lambda dot(m) V_e + (p_e - p_a) A_e $

- In these equations $dot(m)$ is the mass flow, $C$ = 0.0404 s K#super[1/2]/m for air, $F$ the thrust, $p_a$ the room pressure, $A_e$ = 1.338 $A^*$ the exit area, and $lambda$ a factor below 1 that accounts for air leaving at a slight angle.
- The first term of (5) is the push from the moving air and the second is the push from pressure, which adds thrust when the jet leaves above room pressure and takes it away when the jet leaves below.
- At the design point the exit pressure equals room pressure, so the pressure term is zero and $F$ = $lambda$ $dot(m)$ $V_e$. For S this is 0.997 × 0.0283 #box[kg/s] × 464.3 #box[m/s] = 13.1 N.
- Raising the supply to 100 psig raises the mass flow in proportion to $p_0$ while $M_e$ and $V_e$ stay the same, so the thrust grows. The exit pressure is then 8.54 psi above room pressure, which adds 1.89 / 3.15 / 4.96 N of pressure thrust for S / M / L.
- At 5 psig the shock leaves the exit below sonic speed at $M_e$ = 0.562 and $V_e$ = 187.2 #box[m/s], so the thrust is small. Table I lists the full set.

#figure(kind: table, placement: auto, caption: [Exit conditions, mass flow and thrust from ideal flow theory],
  text(size: 10.5pt)[#table(columns: (1fr, auto, auto, auto), stroke: none, inset: (x: 6pt, y: 3.4pt), align: (x, y) => if x == 0 { left } else { center },
  table.hline(stroke: 0.9pt),
  [Supply pressure],[5 psig],[57.8 psig (design)],[100 psig],
  table.hline(stroke: 0.5pt),
  [Exit Mach number, $M_e$],[0.562],[1.700],[1.700],
  [Exit velocity, $V_e$ (#box[m/s])],[187.2],[464.3],[464.3],
  [Mass flow, S (#box[g/s])],[7.7],[28.3],[44.8],
  [Mass flow, M (#box[g/s])],[12.8],[47.2],[74.7],
  [Mass flow, L (#box[g/s])],[20.2],[74.4],[117.6],
  [Thrust, S (N)],[1.44],[13.1],[22.6],
  [Thrust, M (N)],[2.40],[21.9],[37.8],
  [Thrust, L (N)],[3.78],[34.5],[59.6],
  table.hline(stroke: 0.9pt),
)])

= Background Work

== Design

#h(1em)The department air supply has not been measured, so I designed three sizes that bracket the likely supply. They have throat areas of 24 / 40 / 63 mm#super[2] and the same area ratio and supply pressure, so the Mach number results apply to all three and only the mass flow and thrust change with size. The S nozzle has a straight 8° widening wall, which is simple to mill and loses 0.3 % of thrust. M and L use the shortest curved wall that still gives an even, straight exit flow, found with a standard graphical method for supersonic nozzles [1], [2]. Fig. 1 compares the three walls.

#figure(image("fig/walls.png", width: 100%), caption: [Upper wall of the air channel for the three nozzle sizes, measured from the throat. Air enters from the inlet chamber on the left and leaves at the short vertical line on the right. The channel is a mirror image below y = 0.])

== CAD and machining plan

#h(1em)Each size is three parts modeled in Fusion. The flow channel is milled into a 6061-T6 aluminum block, a 0.5 in cast acrylic window covers it, and an aluminum frame clamps the window down with ten 1/4-20 bolts that pass through the frame and the block but never through the acrylic. A nitrile O-ring cord in a groove around the channel seals the window, and air enters through a 1/4 NPT port. I wrote the CNC programs for the Haas VF-1 in the lab, five setups per size from facing to tapping. For S the setup sheets estimate about 95 min of cutting time.

== Flow and stress simulation

#h(1em)To check the hand calculations I ran a two-dimensional computer airflow simulation that includes wall friction and turbulence (SU2 [4], [5]). Fig. 2 plots the Mach number it gives along the centreline of the S nozzle at three supply pressures. At the design pressure the average exit Mach number is 1.681, 1.1 % below ideal theory, because a thin slow layer of air along each wall takes up part of the exit. The mass flow is within 0.8 % of theory. At 100 psig the jet keeps speeding up past the exit to M 2.69 about 9 mm downstream. At 5 psig the shock comes out as a weak, spread-out squeeze near the throat instead of the sharp wave the ideal theory predicts.

#figure(image("fig/centreline_S.png", width: 100%), caption: [Simulated Mach number along the centreline of the S nozzle at three supply pressures. Dotted vertical lines mark the throat and the exit, and the dashed line is the design exit Mach number of 1.70.])

#h(1em)I then ran a computer stress model, which splits each part into many small pieces and solves for the stress in every piece (CalculiX), at 125 psig, the most the shop receiver can deliver. The window reaches 4.4 MPa, so it has a safety factor of 15.8 on the strength of acrylic. The aluminum block has a safety factor of 2.6 on yield 1 mm below the surface. The bolts are the problem. At 60 in-lb each bolt pulls with about 5.3 kN, so the frame presses on the acrylic at 26 to 36 MPa, well above the 10.3 MPa that cast acrylic can carry over a long time [6].

= Conclusions

- All three sizes share one area ratio and one supply pressure, so they share the same Mach number behavior, and only the air demand and thrust grow with size.
- The airflow simulation lands within 1.1 % of ideal theory on exit Mach number, so the hand calculations are good enough to size the test and the air supply.
- The S nozzle needs the least air at 49.9 scfm and runs 16 to 20 s on a 30 gal receiver, or 32 to 41 s on 60 gal. Because of that, and its simple straight wall, it should be built first.
- The exit air is at 185.7 K, far below the dew point of shop air, so the supply has to be dried to −40 °C dew point or lower to keep fog out of the jet [7].
- The window easily holds the air pressure, but the bolt clamp over-stresses it, so the clamping has to be fixed before any metal is cut.

= Request

#h(1em)To move from design to a first test, I am asking for the following.

- Approval to build the S nozzle first. It has the lowest air demand and the simplest wall, so it is the simplest way to prove the design before M or L.
- Materials for S, which are 6061-T6 bar for the block (3.625 × 3.513 × 1.05 in) and the frame (3.625 × 3.513 × 0.79 in), 0.5 in cast acrylic for the window, nitrile O-ring cord, ten 1/4-20 grade 5 bolts, a 1/4 NPT fitting, and a polycarbonate shield for the first pressure test.
- Shop time on the Haas VF-1 for five setups, about 95 min of cutting plus setup, and a check that the lab has the small end mills (down to 1/8 in), the \#7 drill and the 1/4-20 tap the programs call for.
- Help with the air supply. I need the department supply measured, then access to a receiver charged to 125 psig that can deliver about 50 scfm at 57.8 psig through a dryer rated to −40 °C dew point. The first run would be a proof test at 87 psig behind the shield.
- Your advice on the window clamp. The two fixes I have are dropping the bolt torque to about 15 in-lb, which keeps the O-ring sealed and cuts the pressure on the acrylic to about 7 to 9 MPa, or cutting the window about 0.05 to 0.1 mm below the pocket depth so the frame lands on aluminum. I would like to settle this with you before I post the final programs.

#heading(numbering: none)[References]
#set text(size: 10pt)
#set par(justify: false)
#grid(columns: (2.2em, 1fr), row-gutter: 0.55em,
  [[1]], [J. D. Anderson, _Modern Compressible Flow With Historical Perspective_, 3rd ed. McGraw-Hill, 2003.],
  [[2]], [B. M. Argrow and G. Emanuel, "Comparison of minimum length nozzles," _J. Fluids Eng._, vol. 110, no. 3, pp. 283–288, 1988.],
  [[3]], [A. Hadjadj and M. Onofri, "Nozzle flow separation," _Shock Waves_, vol. 19, no. 3, pp. 163–169, 2009.],
  [[4]], [F. R. Menter, "Two-equation eddy-viscosity turbulence models for engineering applications," _AIAA J._, vol. 32, no. 8, pp. 1598–1605, 1994.],
  [[5]], [T. D. Economon, F. Palacios, S. R. Copeland, T. W. Lukaczyk, and J. J. Alonso, "SU2: An open-source suite for multiphysics simulation and design," _AIAA J._, vol. 54, no. 3, pp. 828–846, 2016.],
  [[6]], [Interstate Plastics, "Cast acrylic product information," data sheet. [Online]. Available: https://www.interstateplastics.com/materialspecs/cast-acrylic-product-info-062718.pdf],
  [[7]], [P. P. Wegener and L. M. Mack, "Condensation in supersonic and hypersonic wind tunnels," _Adv. Appl. Mech._, vol. 5, pp. 307–447, 1958.],
)
