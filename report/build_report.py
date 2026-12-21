"""Report builder: report/Nozzle_Report.pdf (single-column IEEE style, black and white) and Nozzle_Report.md.

Run with tools/venv-cfd/Scripts/python.exe report/build_report.py from the project root
(or anywhere, paths are resolved from this file). Needs matplotlib and the typst CLI.

Every number comes from a project file. JSON values are read here. Values that exist
only in markdown result files are typed in once in SRC_MD below with the file named.
"""
import json, math, re, shutil, subprocess, csv, glob, os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon

ROOT = Path(__file__).resolve().parent.parent
REP = ROOT / "report"
FIG = REP / "fig"
APP = REP / "appendix"
FIG.mkdir(exist_ok=True)
APP.mkdir(exist_ok=True)

DATE = "2026-12-20"
AUTHOR = "Brewster Smyers"
TITLE = "Mach 1.7 Supersonic Air Nozzle"
TIERS = "SML"
VER = {T: f"NZ-{T} v1.0" for T in TIERS}
NAME = {"S": "Small", "M": "Medium", "L": "Large"}

IN = 25.4
PSI = 0.00689476  # MPa per psi


def jload(p):
    return json.load(open(ROOT / p, encoding="utf-8"))


# ---------------------------------------------------------------- data
DC = jload("design/design_calc_out.json")
REF = DC["reference"]
BR = {T: jload(f"fusion/exports/{T}_base/build_report.json") for T in TIERS}
CAMJ = {T: {k: jload(f"cam/{T}/nozzle_{k}_{T}.json") for k in ("block", "frame", "window")} for T in TIERS}
CFD = {T: {c: jload(f"sim/cfd/{T}/{c}/result.json")
           for c in ("euler_design", "rans_design_fine", "rans_design_coarse", "rans_p5_fine", "rans_p100_fine")}
       for T in TIERS}
FEA = {T: {c: jload(f"sim/fea/{T}/{c}.json") for c in ("cover_125", "cover_250", "block_125", "block_250")}
       for T in TIERS}
SWEEP = {}
for T in TIERS:
    with open(ROOT / f"sim/cfd/{T}/sweep_1d.csv") as f:
        SWEEP[T] = list(csv.DictReader(f))

# Values that live only in the S6/S7/S8 markdown result files (typed from those files).
SRC_MD = {
    "S": dict(file="sim/RESULTS_S6.md", mdot1d_design=4.723, mdot1d_p5=1.282, mdot1d_p100=7.468,
              p5_note="centreline reaches M 1.00 0.4 mm past the throat then decelerates, no crisp shock",
              plume_peak=2.69, plume_note="9 mm past the exit", bearing_strip=36.0),
    "M": dict(file="sim/RESULTS_S7.md", mdot1d_design=5.904, mdot1d_p5=1.603, mdot1d_p100=9.335,
              p5_note="centreline peaks at M 0.945 at the throat, no shock on the axis",
              plume_peak=2.43, plume_note="10.3 mm past the exit, approximate"),
    "L": dict(file="sim/RESULTS_S8.md", mdot1d_design=8.265, mdot1d_p5=2.243, mdot1d_p100=13.069,
              p5_note="centreline peaks at M 0.942 at the throat, no shock on the axis",
              plume_peak=2.41, plume_note="14.4 mm past the exit, approximate"),
}
ACR_ULT = 69.0      # MPa, RESULTS_S6 section 4
ACR_LT = 10.3       # MPa long-term guide, design_basis section 5 [R4]
AL_YIELD = 240.0    # MPa, design_basis section 5 [R5]


def cyc_times(T):
    """Estimated cycle times from the Fusion setup sheets, in seconds."""
    out = []
    for f in sorted(glob.glob(str(ROOT / f"cam/{T}/setup_sheets/*.html"))):
        s = open(f, encoding="utf-8", errors="ignore").read()
        key = 'Estimated Cycle Time: </div><div class="value" style="display: inline;">'
        v = s.split(key, 1)[1].split("<", 1)[0].strip()
        sec = 0
        for part in v.split(":"):
            n = int("".join(ch for ch in part if ch.isdigit()))
            sec += n * {"h": 3600, "m": 60, "s": 1}[part.strip()[-1]]
        out.append((Path(f).stem, sec))
    return out


CYC = {T: cyc_times(T) for T in TIERS}


def geo(T):
    b = BR[T]; p = b["params"]; L = b["layout"]; m = b["measured"]
    blk = L["block"]; win = L["window"]
    frame_t = float(CAMJ[T]["frame"]["stock"]["finished"].split("x")[-1]) * IN
    return dict(ht=p["throat_width"], d=p["depth"], contour=p["contour"], wt=p["window_t"], bh=p["block_h"],
                port=p["port"], AR=p["area_ratio"], ARm=m["A_Astar"], exw=m["exit_width"], xe=L["xe"], ye=L["ye"],
                x0=L["x0"], xc1=L["x_c1"], wp=L["wp"], lp=L["lp"], rc=L["rc"], yt=L["yt"], Lconv=L["L_conv"],
                bx=(blk[0], blk[1]), by=(blk[2], blk[3]), wx=(win[0], win[1]), wy=(win[2], win[3]),
                bolts=L["bolts"], gin=L["groove_inner_half"], gw=p["groove_w"], frame_t=frame_t,
                frame_over=p["frame_over"], wclear=p["window_clear"], fgap=p["frame_gap"],
                squeeze=b["checks"]["oring_squeeze_pct"], div_half=p.get("div_half"))


G = {T: geo(T) for T in TIERS}


def wall(T):
    """Upper wall of the channel, x from plenum start to exit (mm)."""
    g = G[T]
    pts = [(g["x0"], g["wp"] / 2), (g["xc1"], g["wp"] / 2)]
    a = math.radians(30)
    xt, yt_ = -g["rc"] * math.sin(a), g["yt"] + g["rc"] * (1 - math.cos(a))
    pts.append((xt, yt_))
    n = 30
    for i in range(1, n + 1):
        th = -a + a * i / n
        pts.append((g["rc"] * math.sin(th), g["yt"] + g["rc"] * (1 - math.cos(th))))
    if g["contour"] == "wedge":
        b = math.radians(g["div_half"])
        for i in range(1, n + 1):
            th = b * i / n
            pts.append((g["rc"] * math.sin(th), g["yt"] + g["rc"] * (1 - math.cos(th))))
        pts.append((g["xe"], g["ye"]))
    else:
        with open(ROOT / f"design/moc_wall_{T}.csv") as f:
            rows = list(csv.reader(f))[1:]
        pts += [(float(x), float(y)) for x, y in rows if float(x) > 0]
    return pts


# ---------------------------------------------------------------- figures (black and white)
plt.rcParams.update({"font.family": "Times New Roman", "mathtext.fontset": "stix", "font.size": 11,
                     "axes.edgecolor": "black", "axes.labelcolor": "black", "xtick.color": "black",
                     "ytick.color": "black", "axes.linewidth": 0.8, "savefig.dpi": 300,
                     "legend.edgecolor": "black", "legend.fancybox": False})
LS = {"S": ("-", 1.5), "M": ("--", 1.5), "L": ("-.", 1.5)}


def fig_walls():
    fig, ax = plt.subplots(figsize=(6.5, 2.35))
    for T in TIERS:
        w = wall(T)
        ax.plot([p[0] for p in w], [p[1] for p in w], color="black", ls=LS[T][0], lw=LS[T][1],
                label=f"NZ-{T}")
        xe, ye = w[-1]
        ax.plot([xe, xe], [0, ye], color="black", ls=LS[T][0], lw=0.8)
    ax.axhline(0, color="0.45", lw=0.8, ls=(0, (6, 3)))
    ax.axvline(0, color="0.45", lw=0.8, ls=":")
    ax.text(0.8, 26.5, "throat", fontsize=10, va="top")
    ax.text(-84, 0.8, "centreline (plane of symmetry)", fontsize=10, color="0.3")
    ax.set_xlabel("Distance from throat along the nozzle, x (mm)")
    ax.set_ylabel("Wall half-width, y (mm)")
    ax.set_xlim(-88, 16); ax.set_ylim(0, 27)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False, fontsize=10.5, handlelength=3.2)
    fig.tight_layout(pad=0.3)
    out = FIG / "walls.png"
    fig.savefig(out, facecolor="white", bbox_inches="tight"); plt.close(fig)
    return out


def fig_centreline():
    T = "S"; g = G[T]
    fig, ax = plt.subplots(figsize=(6.5, 3.0))
    sty = [("rans_p100_fine", "100 psig, above design", "--", "s"),
           ("rans_design_fine", f"{REF['p0_design_psig']:.1f} psig, design", "-", "o"),
           ("rans_p5_fine", "5 psig, shock wave inside nozzle", ":", "^")]
    for c, lab, ls, mk in sty:
        cl = [p for p in CFD[T][c]["centreline"] if -15 <= p["x_mm"] <= g["xe"] + 35]
        xs = [p["x_mm"] for p in cl]; ms = [p["M"] for p in cl]
        ax.plot(xs, ms, color="black", ls=ls, lw=1.5, marker=mk, ms=5, mfc="white", mew=1.0,
                markevery=max(1, len(xs) // 12), label=lab)
    ax.axhline(1.7, color="0.5", lw=0.9, ls=(0, (6, 3)))
    ax.text(-14.5, 1.74, "Design exit Mach, 1.70", fontsize=10, color="0.25", va="bottom")
    ax.axhline(1.0, color="0.75", lw=0.7)
    for x, lab in ((0, "throat"), (g["xe"], "exit")):
        ax.axvline(x, color="0.5", lw=0.8, ls=":")
        ax.text(x + 0.5, 0.06, lab, fontsize=10, color="0.25")
    ax.set_xlabel("Distance from throat along the nozzle, x (mm)")
    ax.set_ylabel("Centreline Mach number, M")
    ax.set_xlim(-15, g["xe"] + 35); ax.set_ylim(0, 3.6)
    ax.set_yticks([0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5])
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(loc="upper left", frameon=True, fontsize=10, title="Supply pressure $p_0$", title_fontsize=10,
              handlelength=3.2, framealpha=1.0)
    fig.tight_layout(pad=0.3)
    out = FIG / "centreline_S.png"
    fig.savefig(out, facecolor="white"); plt.close(fig)
    return out


# ---------------------------------------------------------------- numbers
def f(x, n=1):
    return f"{x:,.{n}f}"


def sml(fn, n=1):
    return " / ".join(f(fn(T), n) for T in TIERS)


PA = 14.696                      # psia, ambient (ASSUMPTIONS A6)
T0 = REF["Te_K"] * REF["T0_over_Te"]
A_E = math.sqrt(1.4 * 287 * REF["Te_K"])
LAM = {T: DC[T]["divergence_factor"] for T in TIERS}
FL = {T: DC[T]["flow"] for T in TIERS}
SW5 = {T: SWEEP[T][0] for T in TIERS}
assert all(float(SW5[T]["p0_psig"]) == 5 for T in TIERS)


def ae_mm2(T):
    return DC[T]["A_star_mm2"] * REF["A_Astar"]


def f_pres(T, case):
    return (FL[T][case]["pe_psia"] - PA) * PSI * ae_mm2(T)       # N (MPa x mm2)


def mmss(sec):
    return f"{sec:.0f}"


# ---------------------------------------------------------------- content
def content():
    r = REF
    pd = r["p0_design_psig"]
    rt = {T: DC[T]["runtime_s"] for T in TIERS}
    rS = CFD["S"]["rans_design_fine"]["exit_M_massavg"]
    mS = (CFD["S"]["rans_design_fine"]["mdot_per_m_full"] / SRC_MD["S"]["mdot1d_design"] - 1) * 100
    cS, bS = FEA["S"]["cover_125"], FEA["S"]["block_125"]
    blk_sf1 = AL_YIELD / bS["vm_max_below_top_1mm_MPa"]
    cyc_min = sum(t for _, t in CYC["S"]) / 60
    assert len(G["S"]["bolts"]) == 10
    st = {k: CAMJ["S"][k]["stock"] for k in ("block", "frame", "window")}
    wt_in = G["S"]["wt"] / IN
    B = []
    abstract = (f"I designed a flat air nozzle that narrows to a throat and then widens, so that dry shop air speeds up past "
                f"the speed of sound and leaves at Mach 1.7. It comes in three sizes, S, M and L, which share one exit-to-throat "
                f"area ratio of {r['A_Astar']:.3f} and one design supply pressure of {pd:.1f} psig. This proposal sums up the "
                f"research behind the design, the design, CAD, machining and simulation work that is already done, what I "
                f"concluded from it, and what I need to build and test the small size. The S nozzle gives "
                f"{FL['S']['design']['thrust_N']:.1f} N of thrust at the design point and needs {FL['S']['design']['scfm']:.1f} scfm "
                f"of air, which a 30 gal receiver can supply for about {rt['S']['30 gal']['adiabatic']:.0f} to "
                f"{rt['S']['30 gal']['isothermal']:.0f} s.")
    index = "High-speed airflow, supersonic nozzle, Mach number, shock wave, thrust."

    # ------------------------------------------------ I. Research
    B.append(("h", "Research"))
    B.append(("p", "The goal is a nozzle that pushes compressed air to Mach 1.7 and has a clear acrylic window, so a light-and-"
                   "mirror camera setup can show the shock waves inside and past the exit. I used the standard textbook "
                   "relations for ideal air that flows with no friction or heat loss [1] to set the shape and the supply "
                   "pressure, and then checked them against computer simulations (Section II)."))
    B.append(("h2", "Mach number"))
    B.append(("p", "The Mach number is the flow speed divided by the local speed of sound. Equations (1) to (3) link it to the "
                   "channel area, the temperature and the pressure [1]."))
    B.append(("eq", "M = V / a, quad a = sqrt(gamma R T)", "M = V / a, a = sqrt(γ R T)"))
    B.append(("eq", "A / A^* = 1/M [2/(gamma+1) (1 + (gamma-1)/2 M^2)]^((gamma+1)/(2(gamma-1)))",
              "A/A* = (1/M) [ (2/(γ+1)) (1 + (γ−1)/2 M²) ]^((γ+1)/(2(γ−1)))"))
    B.append(("eq", "T_0 / T = 1 + (gamma-1)/2 M^2, quad p_0 / p = (T_0 / T)^(gamma/(gamma-1))",
              "T0/T = 1 + (γ−1)/2 M², p0/p = (T0/T)^(γ/(γ−1))"))
    B.append(("bul", [
        f"In these equations {{M}} is the Mach number, {{V}} the flow speed, {{a}} the speed of sound, γ = 1.4 for air, "
        f"{{R}} = 287 J/(kg K), {{T}} the air temperature, {{A}} the channel area, A* the throat area where {{M}} = 1, and T_0 "
        f"and p_0 the temperature and pressure of the still air in the inlet chamber, with T_0 = {T0:.0f} K.",
        f"Equation (2) with M_e = 1.70 gives an exit-to-throat area ratio of {r['A_Astar']:.3f}, so every size was drawn "
        f"with that ratio. The CAD exit areas give {sml(lambda T: G[T]['ARm'], 4)} for S / M / L, within 0.03 % of the target.",
        f"Equation (3) at M_e = 1.70 gives T_0/T_e = {r['T0_over_Te']:.3f} and p_0/p_e = {r['p0_over_pe']:.3f}. The jet "
        f"leaves cleanly when its exit pressure equals room pressure ({PA:.3f} psia), so the design supply pressure is "
        f"p_0 = {r['p0_over_pe']:.3f} × {PA:.3f} = {r['p0_design_psia']:.2f} psia, or {pd:.2f} psig.",
        f"At that point the exit air is at T_e = {r['Te_K']:.1f} K, so the speed of sound there is a_e = {A_E:.1f} m/s and "
        f"the exit speed is V_e = M_e a_e = {r['Ve']:.1f} m/s for all three sizes.",
        f"Below {r['p0_first_crit_psig']:.2f} psig the air never reaches the speed of sound, even at the throat, so the "
        f"nozzle acts like a plain restriction.",
        f"From {r['p0_first_crit_psig']:.2f} to {r['p0_shock_exit_psig']:.2f} psig the air goes past the speed of sound "
        f"after the throat and then hits a shock wave, a sudden jump in pressure that slows it back below sonic speed. At "
        f"5 psig the shock sits {sml(lambda T: float(SW5[T]['shock_x_mm']), 2)} mm past the throat for S / M / L, so the "
        f"exit Mach number drops to {float(SW5['S']['Me']):.3f}.",
        f"From {r['p0_shock_exit_psig']:.2f} to {pd:.2f} psig the exit Mach number is 1.70 but the jet leaves below room "
        f"pressure, so angled shock waves form just outside the exit. Below about {r['p0_summerfield_psig']:.1f} psig a "
        f"common rule of thumb for this case (the Summerfield rule [3]) predicts that the flow peels off the walls inside "
        f"the nozzle.",
        f"Above {pd:.2f} psig the exit Mach number stays at 1.70 and the jet leaves above room pressure, so it keeps "
        f"spreading and speeding up past the exit. At 100 psig the exit pressure is {FL['S']['100 psig']['pe_psia']:.2f} psia.",
    ]))
    B.append(("h2", "Thrust"))
    B.append(("p", "Once the throat reaches the speed of sound the flow is choked, which means the mass flow depends only on "
                   "the supply pressure, the supply temperature and the throat area. The thrust then follows from a "
                   "momentum balance on the nozzle [1]."))
    B.append(("eq", "dot(m) = C p_0 A^* / sqrt(T_0), quad C = sqrt(gamma / R) (2/(gamma+1))^((gamma+1)/(2(gamma-1)))",
              "ṁ = C p0 A* / sqrt(T0), C = sqrt(γ/R) (2/(γ+1))^((γ+1)/(2(γ−1)))"))
    B.append(("eq", "F = lambda dot(m) V_e + (p_e - p_a) A_e", "F = λ ṁ Ve + (pe − pa) Ae"))
    B.append(("bul", [
        f"In these equations ṁ is the mass flow, {{C}} = {r['C_mdot']:.4f} s K^½/m for air, {{F}} the thrust, p_a the room "
        f"pressure, A_e = {r['A_Astar']:.3f} A* the exit area, and λ a factor below 1 that accounts for air leaving at a "
        f"slight angle.",
        "The first term of (5) is the push from the moving air and the second is the push from pressure, which adds thrust "
        "when the jet leaves above room pressure and takes it away when the jet leaves below.",
        f"At the design point the exit pressure equals room pressure, so the pressure term is zero and {{F}} = λ ṁ V_e. "
        f"For S this is {LAM['S']:.3f} × {FL['S']['design']['mdot_gps'] / 1000:.4f} kg/s × {r['Ve']:.1f} m/s = "
        f"{FL['S']['design']['thrust_N']:.1f} N.",
        f"Raising the supply to 100 psig raises the mass flow in proportion to p_0 while M_e and V_e stay the same, so the "
        f"thrust grows. The exit pressure is then {FL['S']['100 psig']['pe_psia'] - PA:.2f} psi above room pressure, which "
        f"adds {sml(lambda T: f_pres(T, '100 psig'), 2)} N of pressure thrust for S / M / L.",
        f"At 5 psig the shock leaves the exit below sonic speed at M_e = {float(SW5['S']['Me']):.3f} and "
        f"V_e = {float(SW5['S']['Ve']):.1f} m/s, so the thrust is small. Table I lists the full set.",
    ]))
    thr_rows = [
        ["Exit Mach number, M_e", f"{float(SW5['S']['Me']):.3f}", "1.700", "1.700"],
        ["Exit velocity, V_e (m/s)", f"{float(SW5['S']['Ve']):.1f}", f"{r['Ve']:.1f}", f"{r['Ve']:.1f}"],
    ]
    for T in TIERS:
        thr_rows.append([f"Mass flow, {T} (g/s)", f(float(SW5[T]["mdot_gps"]), 1), f(FL[T]["design"]["mdot_gps"], 1),
                         f(FL[T]["100 psig"]["mdot_gps"], 1)])
    for T in TIERS:
        thr_rows.append([f"Thrust, {T} (N)", f(float(SW5[T]["thrust_N"]), 2), f(FL[T]["design"]["thrust_N"], 1),
                         f(FL[T]["100 psig"]["thrust_N"], 1)])
    B.append(("tbl", "Exit conditions, mass flow and thrust from ideal flow theory",
              ["Supply pressure", "5 psig", f"{pd:.1f} psig (design)", "100 psig"], thr_rows, "auto"))

    # ------------------------------------------------ II. Background work
    B.append(("h", "Background Work"))
    B.append(("h2", "Design"))
    B.append(("p", f"The department air supply has not been measured, so I designed three sizes that bracket the likely "
                   f"supply. They have throat areas of {sml(lambda T: DC[T]['A_star_mm2'], 0)} mm² and the same area ratio "
                   f"and supply pressure, so the Mach number results apply to all three and only the mass flow and thrust "
                   f"change with size. The S nozzle has a straight 8° widening wall, which is simple to mill and loses "
                   f"{(1 - LAM['S']) * 100:.1f} % of thrust. M and L use the shortest curved wall that still gives an even, "
                   f"straight exit flow, found with a standard graphical method for supersonic nozzles [1], [2]. Fig. 1 "
                   f"compares the three walls."))
    B.append(("fig", "walls.png", "Upper wall of the air channel for the three nozzle sizes, measured from the throat. "
                                  "Air enters from the inlet chamber on the left and leaves at the short vertical line "
                                  "on the right. The channel is a mirror image below y = 0."))
    B.append(("h2", "CAD and machining plan"))
    B.append(("p", f"Each size is three parts modeled in Fusion. The flow channel is milled into a 6061-T6 aluminum block, "
                   f"a {wt_in:.1f} in cast acrylic window covers it, and an aluminum frame clamps the window down with ten "
                   f"1/4-20 bolts that pass through the frame and the block but never through the acrylic. A nitrile "
                   f"O-ring cord in a groove around the channel seals the window, and air enters through a "
                   f"{DC['S']['port']} port. I wrote the CNC programs for the Haas VF-1 in the lab, five setups per size "
                   f"from facing to tapping. For S the setup sheets estimate about {cyc_min:.0f} min of cutting time."))
    B.append(("h2", "Flow and stress simulation"))
    B.append(("p", f"To check the hand calculations I ran a two-dimensional computer airflow simulation that includes wall "
                   f"friction and turbulence (SU2 [4], [5]). Fig. 2 plots the Mach number it gives along the centreline of "
                   f"the S nozzle at three supply pressures. At the design pressure the average exit Mach number is "
                   f"{rS:.3f}, {abs((rS - 1.7) / 1.7 * 100):.1f} % below ideal theory, because a thin slow layer of air "
                   f"along each wall takes up part of the exit. The mass flow is within {abs(mS):.1f} % of theory. At "
                   f"100 psig the jet keeps speeding up past the exit to M {SRC_MD['S']['plume_peak']:.2f} about 9 mm "
                   f"downstream. At 5 psig the shock comes out as a weak, spread-out squeeze near the throat instead of "
                   f"the sharp wave the ideal theory predicts."))
    B.append(("fig", "centreline_S.png", "Simulated Mach number along the centreline of the S nozzle at three supply "
                                         "pressures. Dotted vertical lines mark the throat and the exit, and the dashed "
                                         "line is the design exit Mach number of 1.70."))
    B.append(("p", f"I then ran a computer stress model, which splits each part into many small pieces and solves for "
                   f"the stress in every piece (CalculiX), at 125 psig, the most the shop receiver can deliver. The "
                   f"window reaches {cS['sigma1_max_MPa']:.1f} MPa, so it has a safety factor of {cS['SF_ult']:.1f} on the "
                   f"strength of acrylic. The aluminum block has a safety factor of {blk_sf1:.1f} on yield 1 mm below the "
                   f"surface. The bolts are the problem. At 60 in-lb each bolt pulls with about {bS['Fi_N'] / 1000:.1f} kN, "
                   f"so the frame presses on the acrylic at {bS['bearing_stress_MPa']:.0f} to "
                   f"{SRC_MD['S']['bearing_strip']:.0f} MPa, well above the {ACR_LT} MPa that cast acrylic can carry "
                   f"over a long time [6]."))

    # ------------------------------------------------ III. Conclusions
    B.append(("h", "Conclusions"))
    B.append(("bul", [
        f"All three sizes share one area ratio and one supply pressure, so they share the same Mach number behavior, and "
        f"only the air demand and thrust grow with size.",
        f"The airflow simulation lands within {abs((rS - 1.7) / 1.7 * 100):.1f} % of ideal theory on exit Mach number, so "
        f"the hand calculations are good enough to size the test and the air supply.",
        f"The S nozzle needs the least air at {FL['S']['design']['scfm']:.1f} scfm and runs {rt['S']['30 gal']['adiabatic']:.0f} "
        f"to {rt['S']['30 gal']['isothermal']:.0f} s on a 30 gal receiver, or {rt['S']['60 gal']['adiabatic']:.0f} to "
        f"{rt['S']['60 gal']['isothermal']:.0f} s on 60 gal. Because of that, and its simple straight wall, it should be "
        f"built first.",
        f"The exit air is at {r['Te_K']:.1f} K, far below the dew point of shop air, so the supply has to be dried to "
        f"−40 °C dew point or lower to keep fog out of the jet [7].",
        "The window easily holds the air pressure, but the bolt clamp over-stresses it, so the clamping has to be fixed "
        "before any metal is cut.",
    ]))

    # ------------------------------------------------ IV. Request
    B.append(("h", "Request"))
    B.append(("p", "To move from design to a first test, I am asking for the following."))
    B.append(("bul", [
        "Approval to build the S nozzle first. It has the lowest air demand and the simplest wall, so it is the simplest "
        "way to prove the design before M or L.",
        f"Materials for S, which are 6061-T6 bar for the block ({st['block']['x']} × {st['block']['y']} × "
        f"{st['block']['z']} in) and the frame ({st['frame']['x']} × {st['frame']['y']} × {st['frame']['z']} in), "
        f"{st['window']['z']} in cast acrylic for the window, nitrile O-ring cord, ten 1/4-20 grade 5 bolts, a "
        f"{DC['S']['port']} fitting, and a polycarbonate shield for the first pressure test.",
        f"Shop time on the Haas VF-1 for five setups, about {cyc_min:.0f} min of cutting plus setup, and a check that the "
        "lab has the small end mills (down to 1/8 in), the #7 drill and the 1/4-20 tap the programs call for.",
        f"Help with the air supply. I need the department supply measured, then access to a receiver charged to 125 psig "
        f"that can deliver about {FL['S']['design']['scfm']:.0f} scfm at {pd:.1f} psig through a dryer rated to "
        f"−40 °C dew point. The first run would be a proof test at 87 psig behind the shield.",
        "Your advice on the window clamp. The two fixes I have are dropping the bolt torque to about 15 in-lb, which keeps "
        "the O-ring sealed and cuts the pressure on the acrylic to about 7 to 9 MPa, or cutting the window about 0.05 to "
        "0.1 mm below the pocket depth so the frame lands on aluminum. I would like to settle this with you before I "
        "post the final programs.",
    ]))

    refs = [
        "J. D. Anderson, _Modern Compressible Flow With Historical Perspective_, 3rd ed. McGraw-Hill, 2003.",
        "B. M. Argrow and G. Emanuel, \"Comparison of minimum length nozzles,\" _J. Fluids Eng._, vol. 110, no. 3, "
        "pp. 283–288, 1988.",
        "A. Hadjadj and M. Onofri, \"Nozzle flow separation,\" _Shock Waves_, vol. 19, no. 3, pp. 163–169, 2009.",
        "F. R. Menter, \"Two-equation eddy-viscosity turbulence models for engineering applications,\" _AIAA J._, "
        "vol. 32, no. 8, pp. 1598–1605, 1994.",
        "T. D. Economon, F. Palacios, S. R. Copeland, T. W. Lukaczyk, and J. J. Alonso, \"SU2: An open-source suite "
        "for multiphysics simulation and design,\" _AIAA J._, vol. 54, no. 3, pp. 828–846, 2016.",
        "Interstate Plastics, \"Cast acrylic product information,\" data sheet. [Online]. Available: "
        "https://www.interstateplastics.com/materialspecs/cast-acrylic-product-info-062718.pdf",
        "P. P. Wegener and L. M. Mack, \"Condensation in supersonic and hypersonic wind tunnels,\" _Adv. Appl. Mech._, "
        "vol. 5, pp. 307–447, 1958.",
    ]
    return abstract, index, B, refs


# ---------------------------------------------------------------- typst writer
SUBS = [("A_e/A*", "$A_e slash A^*$"), ("A_e / A*", "$A_e slash A^*$"), ("T_0/T_e", "$T_0 slash T_e$"),
        ("p_0/p_e", "$p_0 slash p_e$"), ("A*", "$A^*$"), ("h_t", "$h_t$"), ("T_0", "$T_0$"), ("p_0", "$p_0$"),
        ("p_e", "$p_e$"), ("p_a", "$p_a$"), ("V_e", "$V_e$"), ("M_e", "$M_e$"), ("A_e", "$A_e$"), ("a_e", "$a_e$"),
        ("T_e", "$T_e$"), ("ṁ", "$dot(m)$"), ("λ", "$lambda$"), ("γ", "$gamma$")]


def typ_inline(s):
    """Escape Typst markup and turn the plain symbol names into inline math."""
    for ch in "\\#@<>`$*":
        s = s.replace(ch, "\\" + ch)
    out, i = [], 0
    while i < len(s):
        for a, b in SUBS:
            if s.startswith(a.replace("*", "\\*"), i):
                out.append(b); i += len(a.replace("*", "\\*")); break
        else:
            out.append(s[i]); i += 1
    s = "".join(out).replace("K^½", "K#super[1/2]").replace("mm²", "mm#super[2]")
    s = re.sub(r"\b(kg|g|m)/s\b", r"#box[\1/s]", s)
    return re.sub(r"\{([A-Za-z])\}", r"$\1$", s)


def md_inline(s):
    s = re.sub(r"\{([A-Za-z])\}", r"\1", s)
    return s.replace("_e", "e").replace("_t", "t").replace("_0", "0").replace("_a", "a")


PRE = """#set document(title: "TITLE", author: "AUTHOR")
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
"""


def typ_table(i, cap, header, rows, place="auto"):
    n = len(header)
    cols = "(1fr, " + ", ".join(["auto"] * (n - 1)) + ")"
    s = f"#figure(kind: table, placement: {place}, caption: [{typ_inline(cap)}],\n  text(size: 10.5pt)[#table(columns: {cols}, stroke: none, " \
        f"inset: (x: 6pt, y: 3.4pt), align: (x, y) => if x == 0 {{ left }} else {{ center }},\n"
    s += "  table.hline(stroke: 0.9pt),\n  " + "".join(f"[{typ_inline(h)}]," for h in header) + "\n  table.hline(stroke: 0.5pt),\n"
    for r in rows:
        s += "  " + "".join(f"[{typ_inline(x)}]," for x in r) + "\n"
    return s + "  table.hline(stroke: 0.9pt),\n)])\n"


def render_typ(abstract, index, B, refs):
    s = PRE.replace("TITLE", TITLE).replace("AUTHOR", AUTHOR)
    s += (f"#align(center)[#text(size: 18pt)[Proposal to Build and Test a Mach 1.7 Supersonic Air Nozzle]\n"
          f"#v(0.9em)\n#text(size: 12pt)[{AUTHOR}]\n#v(0.15em)\n"
          f"#text(size: 10.5pt, style: \"italic\")[Independent Design Project Proposal, December 2026]]\n#v(1.2em)\n")
    s += (f"#par(justify: true)[#text(weight: \"bold\", style: \"italic\")[Abstract] #h(0.5em) {typ_inline(abstract)}]\n"
          f"#par(justify: true)[#text(weight: \"bold\", style: \"italic\")[Index Terms] #h(0.5em) {typ_inline(index)}]\n")
    for kind, *a in B:
        if kind == "h":
            s += f"\n= {a[0]}\n"
        elif kind == "h2":
            s += f"\n== {a[0]}\n"
        elif kind == "p":
            s += f"\n#h(1em){typ_inline(a[0])}\n"
        elif kind == "eq":
            s += f"\n$ {a[0]} $\n"
        elif kind == "bul":
            s += "\n" + "".join(f"- {typ_inline(x)}\n" for x in a[0])
        elif kind == "tbl":
            s += "\n" + typ_table(0, *a)
        elif kind == "fig":
            s += f'\n#figure(image("fig/{a[0]}", width: 100%), caption: [{typ_inline(a[1])}])\n'
    s += "\n#heading(numbering: none)[References]\n#set text(size: 10pt)\n#set par(justify: false)\n"
    s += "#grid(columns: (2.2em, 1fr), row-gutter: 0.55em,\n"
    for i, x in enumerate(refs, 1):
        body = x.replace("#", "\\#")
        s += f"  [[{i}]], [{body}],\n"
    return s + ")\n"


# ---------------------------------------------------------------- markdown writer
def md_tbl(header, rows):
    s = "| " + " | ".join(header) + " |\n|" + "---|" * len(header) + "\n"
    return s + "".join("| " + " | ".join(md_inline(c) for c in r) + " |\n" for r in rows)


def render_md(abstract, index, B, refs):
    md = (f"# Proposal to Build and Test a Mach 1.7 Supersonic Air Nozzle\n\n{AUTHOR}\n\n"
          f"Independent Design Project Proposal, December 2026\n\n"
          f"Abstract. {md_inline(abstract)}\n\nIndex Terms. {index}\n\n")
    sec = 0; sub = 0; tno = 0; fno = 0; eno = 0
    roman = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"]
    for kind, *a in B:
        if kind == "h":
            md += f"## {roman[sec]}. {a[0]}\n\n"; sec += 1; sub = 0
        elif kind == "h2":
            md += f"### {'ABCDEFGH'[sub]}. {a[0]}\n\n"; sub += 1
        elif kind == "p":
            md += md_inline(a[0]) + "\n\n"
        elif kind == "eq":
            eno += 1; md += f"    {a[1]}    ({eno})\n\n"
        elif kind == "bul":
            md += "".join(f"- {md_inline(x)}\n" for x in a[0]) + "\n"
        elif kind == "tbl":
            md += f"Table {roman[tno]}. {a[0]}\n\n" + md_tbl(a[1], a[2]) + "\n"; tno += 1
        elif kind == "fig":
            fno += 1; md += f"![Fig. {fno}](fig/{a[0]})\n\nFig. {fno}. {md_inline(a[1])}\n\n"
    md += "## References\n\n" + "".join(f"[{i}] {x.replace('_', '')}\n\n" for i, x in enumerate(refs, 1))
    return md


def build():
    fig_walls(); fig_centreline()
    abstract, index, B, refs = content()
    (REP / "Nozzle_Report.typ").write_text(render_typ(abstract, index, B, refs), encoding="utf-8")
    (REP / "Nozzle_Report.md").write_text(render_md(abstract, index, B, refs), encoding="utf-8")
    for old in REP.glob("check/page-*.png"):
        old.unlink()

    subprocess.run(["typst", "compile", "--root", str(REP), str(REP / "Nozzle_Report.typ"),
                    str(REP / "Nozzle_Report.pdf")], check=True)
    chk = REP / "check"; chk.mkdir(exist_ok=True)
    subprocess.run(["typst", "compile", "--root", str(REP), "--format", "png", "--ppi", "130",
                    str(REP / "Nozzle_Report.typ"), str(chk / "page-{p}.png")], check=True)

    # appendix
    for p in ("research/citations.md", "ASSUMPTIONS.md", "REVIEWS.md", "OPEN_ISSUES.md",
              "design/design_basis.md", "design/design_calc_out.json", "design/design_calc_out.md",
              "sim/RESULTS_S6.md", "sim/RESULTS_S7.md", "sim/RESULTS_S8.md"):
        shutil.copy2(ROOT / p, APP / Path(p).name)
    for T in TIERS:
        dst = APP / "cam" / T; dst.mkdir(parents=True, exist_ok=True)
        for fp in list((ROOT / f"cam/{T}").glob("*.nc")) + list((ROOT / f"cam/{T}").glob("*.json")) + \
                list((ROOT / f"cam/{T}").glob("*_plan.md")):
            shutil.copy2(fp, dst / fp.name)
        sd = dst / "setup_sheets"; sd.mkdir(exist_ok=True)
        for fp in (ROOT / f"cam/{T}/setup_sheets").glob("*.html"):
            shutil.copy2(fp, sd / fp.name)
        sim = APP / "sim" / T; sim.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / f"sim/cfd/{T}/sweep_1d.csv", sim / "sweep_1d.csv")
        for cname in CFD[T]:
            shutil.copy2(ROOT / f"sim/cfd/{T}/{cname}/result.json", sim / f"cfd_{cname}.json")
        for cname in FEA[T]:
            shutil.copy2(ROOT / f"sim/fea/{T}/{cname}.json", sim / f"fea_{cname}.json")
        shutil.copy2(ROOT / f"fusion/exports/{T}_base/build_report.json", sim / f"build_report_{T}.json")
    print("done")


if __name__ == "__main__":
    build()
