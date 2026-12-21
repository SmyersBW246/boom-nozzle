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
    B = []
    abstract = (f"This report gives the design of a flat nozzle that narrows to a throat and then widens to accelerate dry compressed air "
                f"to Mach 1.7. Three sizes, called S, M and L, share one exit-to-throat area ratio of {r['A_Astar']:.3f} and "
                f"one design supply pressure of {pd:.1f} psig, and they differ only in throat area "
                f"({sml(lambda T: DC[T]['A_star_mm2'], 0)} mm²). Ideal one-dimensional flow theory, with no friction or heat loss, gives an exit "
                f"velocity of {r['Ve']:.1f} m/s for all three and a design thrust of {sml(lambda T: FL[T]['design']['thrust_N'])} N "
                f"from the smallest size to the largest. The S nozzle needs {FL['S']['design']['scfm']:.1f} scfm, which a shop compressor with a "
                f"30 gal receiver can hold for about {DC['S']['runtime_s']['30 gal']['adiabatic']:.0f} to "
                f"{DC['S']['runtime_s']['30 gal']['isothermal']:.0f} s, so it is the recommended first build.")
    index = "High-speed airflow, supersonic nozzle, Mach number, shock wave, thrust."

    B.append(("h", "Introduction"))
    B.append(("p", "The goal of this project is a Mach 1.7 nozzle that runs on compressed air. Its flat channel narrows to a "
                   "throat and then widens, which lets the air pass the speed of sound. The nozzle is milled from 6061-T6 aluminum and closed with a cast acrylic window so the flow can be "
                   "seen, and the test plan compares measured wall pressures with ideal one-dimensional flow theory, "
                   "including shock waves [1], over the full range of supply pressures."))
    B.append(("p", "The department air supply has not been measured yet, so three sizes bracket the likely supplies. All three "
                   "have the same area ratio and run at the same supply pressure, which means every Mach number and pressure "
                   "ratio in this report applies to all three. Only the mass flow and the thrust scale with the throat "
                   "area."))

    B.append(("h", "Nozzle Geometry"))
    geo_rows = [
        ["Throat width, h_t (mm)", *[f(G[T]["ht"], 1) for T in TIERS]],
        ["Channel depth, d (mm)", *[f(G[T]["d"], 1) for T in TIERS]],
        ["Throat area, A* (mm²)", *[f(DC[T]["A_star_mm2"], 0) for T in TIERS]],
        ["Exit width (mm)", *[f(G[T]["exw"], 2) for T in TIERS]],
        ["Exit area, A_e (mm²)", *[f(ae_mm2(T), 1) for T in TIERS]],
        [f"A_e / A*, CAD (design {r['A_Astar']:.4f})", *[f(G[T]["ARm"], 4) for T in TIERS]],
        ["Widening length (mm)", *[f(DC[T]["L_div_mm"], 2) for T in TIERS]],
        ["Widening wall shape", *[("8° straight" if DC[T]["contour"] == "wedge" else "Curved, MOC") for T in TIERS]],
        ["Exit-angle factor, λ", *[f(LAM[T], 3) for T in TIERS]],
        ["Supply port", *[DC[T]["port"] for T in TIERS]],
    ]
    B.append(("p", f"Table I lists the main dimensions, which come from the CAD models. The S nozzle uses a straight 8° "
                   f"wall in the widening section, which is simple to mill and loses {(1 - LAM['S']) * 100:.1f} % of "
                   f"thrust because the air leaves at a slight angle (exit-angle factor λ = {LAM['S']:.3f}). M and L use the "
                   f"shortest curved wall that still gives an even, straight exit flow, found with a standard supersonic "
                   f"design method (MOC) [1], [2]. Each throat has a start arc of radius 2h_t, and the inlet chamber is "
                   f"seven throat widths wide, which keeps the air there nearly still at Mach {DC['S']['plenum_M']:.3f}. Fig. 1 compares the three wall shapes."))
    B.append(("fig", "walls.png", "Upper wall of the flow channel for the three nozzles, measured from the throat. The "
                                  "inlet chamber is on the left and the exit plane is the short vertical line on the right. Each "
                                  "channel is symmetric about y = 0."))
    B.append(("tbl", "Nozzle dimensions", ["Quantity", "S", "M", "L"], geo_rows))

    B.append(("h", "Mach Number"))
    B.append(("p", "The exit Mach number sets the area ratio and the supply pressure. Equations (1) to (3) are the "
                   "standard relations for ideal air flowing with no friction or heat loss [1]."))
    B.append(("eq", "M = V / a, quad a = sqrt(gamma R T)", "M = V / a, a = sqrt(γ R T)"))
    B.append(("eq", "A / A^* = 1/M [2/(gamma+1) (1 + (gamma-1)/2 M^2)]^((gamma+1)/(2(gamma-1)))",
              "A/A* = (1/M) [ (2/(γ+1)) (1 + (γ−1)/2 M²) ]^((γ+1)/(2(γ−1)))"))
    B.append(("eq", "T_0 / T = 1 + (gamma-1)/2 M^2, quad p_0 / p = (T_0 / T)^(gamma/(gamma-1))",
              "T0/T = 1 + (γ−1)/2 M², p0/p = (T0/T)^(γ/(γ−1))"))
    tp = DC  # shorthand
    B.append(("bul", [
        f"Variables. {{M}} is the Mach number, {{V}} the local flow speed, {{a}} the speed of sound, γ = 1.4 the ratio of specific "
        f"heats of air, {{R}} = 287 J/(kg K) the gas constant, {{T}} the local air temperature, {{A}} the channel area at a station, A* "
        f"the throat area where {{M}} = 1, and T_0 and p_0 the temperature and pressure of the still air in the inlet chamber, with "
        f"T_0 = {T0:.0f} K.",
        f"Area ratio. Equation (2) with M_e = 1.70 gives A_e/A* = {r['A_Astar']:.3f}. The CAD exit areas give "
        f"{sml(lambda T: G[T]['ARm'], 4)} for S / M / L, within 0.03 % of the target.",
        f"Pressure and temperature ratios. Equation (3) at M_e = 1.70 gives T_0/T_e = {r['T0_over_Te']:.3f} and "
        f"p_0/p_e = {r['p0_over_pe']:.3f}.",
        f"Design supply pressure. The exit is matched when p_e equals ambient, {PA:.3f} psia, so "
        f"p_0 = {r['p0_over_pe']:.3f} × {PA:.3f} = {r['p0_design_psia']:.2f} psia, or {pd:.2f} psig.",
        f"Exit velocity. T_e = {T0:.0f} / {r['T0_over_Te']:.3f} = {r['Te_K']:.1f} K, so a_e = {A_E:.1f} m/s and "
        f"V_e = M_e a_e = {r['Ve']:.1f} m/s. These exit values are the same for all three sizes.",
        f"Below {r['p0_first_crit_psig']:.2f} psig the air never reaches the speed of sound, even at the throat.",
        f"From {r['p0_first_crit_psig']:.2f} to {r['p0_shock_exit_psig']:.2f} psig the air passes the speed of sound "
        f"after the throat, then a shock wave, a sudden jump in pressure that slows the air below sonic speed, "
        f"stands in the widening section. At 5 psig the shock sits "
        f"{sml(lambda T: float(SW5[T]['shock_x_mm']), 2)} mm past the throat for S / M / L, and the exit Mach number "
        f"drops to {float(SW5['S']['Me']):.3f}.",
        f"From {r['p0_shock_exit_psig']:.2f} to {pd:.2f} psig the exit Mach number is 1.70 and the jet is "
        f"over-expanded, meaning it leaves below room pressure, so angled shock waves form outside the exit. Below "
        f"about {r['p0_summerfield_psig']:.1f} psig the Summerfield rule predicts that the flow peels away from the "
        f"walls inside the nozzle [3].",
        f"Above {pd:.2f} psig the exit Mach number stays at 1.70 and the jet is under-expanded, meaning it leaves "
        f"above room pressure, so it keeps spreading and speeding up past the exit. At 100 psig the exit pressure is {FL['S']['100 psig']['pe_psia']:.2f} psia.",
    ]))

    B.append(("h", "Mass Flow and Thrust"))
    B.append(("p", "Once the air at the throat reaches the speed of sound (choked flow), the mass flow depends only on the supply conditions and the throat area, "
                   "and the thrust follows from a momentum balance on the nozzle [1]."))
    B.append(("eq", "dot(m) = C p_0 A^* / sqrt(T_0), quad C = sqrt(gamma / R) (2/(gamma+1))^((gamma+1)/(2(gamma-1)))",
              "ṁ = C p0 A* / sqrt(T0), C = sqrt(γ/R) (2/(γ+1))^((γ+1)/(2(γ−1)))"))
    B.append(("eq", "F = lambda dot(m) V_e + (p_e - p_a) A_e", "F = λ ṁ Ve + (pe − pa) Ae"))
    B.append(("bul", [
        f"Variables. ṁ is the mass flow, {{C}} = {r['C_mdot']:.4f} s K^½/m for air, {{F}} the thrust, λ the exit-angle factor "
        f"from Table I, V_e the exit velocity, p_e the exit pressure, p_a the ambient pressure ({PA:.3f} psia) "
        f"and A_e = {r['A_Astar']:.3f} A* the exit area.",
        "The first term of (5) is the momentum thrust and the second is the pressure thrust, which adds to the total "
        "when the jet leaves above room pressure and takes away from it when it leaves below.",
        f"At the design point p_e = p_a, so the pressure term is zero and {{F}} = λ ṁ V_e. For S this is "
        f"{LAM['S']:.3f} × {FL['S']['design']['mdot_gps'] / 1000:.4f} kg/s × {r['Ve']:.1f} m/s = "
        f"{FL['S']['design']['thrust_N']:.1f} N.",
        f"At 100 psig the mass flow rises in proportion to p_0. M_e and V_e do not change. The exit pressure is "
        f"{FL['S']['100 psig']['pe_psia'] - PA:.2f} psi above ambient, which adds "
        f"{sml(lambda T: f_pres(T, '100 psig'), 2)} N of pressure thrust for S / M / L.",
        f"At 5 psig the shock leaves a subsonic exit at M_e = {float(SW5['S']['Me']):.3f} with p_e = p_a and "
        f"V_e = {float(SW5['S']['Ve']):.1f} m/s, so {{F}} = ṁ V_e and the thrust is small.",
    ]))
    thr_rows = [
        ["Supply pressure, p_0 (psig)", "5", f"{pd:.1f}", "100"],
        ["Exit Mach number, M_e", f"{float(SW5['S']['Me']):.3f}", "1.700", "1.700"],
        ["Exit pressure, p_e (psia)", f"{float(SW5['S']['pe_psia']):.2f}", f"{FL['S']['design']['pe_psia']:.2f}",
         f"{FL['S']['100 psig']['pe_psia']:.2f}"],
        ["Exit velocity, V_e (m/s)", f"{float(SW5['S']['Ve']):.1f}", f"{r['Ve']:.1f}", f"{r['Ve']:.1f}"],
    ]
    for T in TIERS:
        thr_rows.append([f"Mass flow, {T} (g/s)", f(float(SW5[T]["mdot_gps"]), 1), f(FL[T]["design"]["mdot_gps"], 1),
                         f(FL[T]["100 psig"]["mdot_gps"], 1)])
    for T in TIERS:
        thr_rows.append([f"Thrust, {T} (N)", f(float(SW5[T]["thrust_N"]), 2), f(FL[T]["design"]["thrust_N"], 1),
                         f(FL[T]["100 psig"]["thrust_N"], 1)])
    B.append(("tbl", "Exit conditions, mass flow and thrust from one-dimensional theory",
              ["Quantity", "5 psig", f"{pd:.1f} psig (design)", "100 psig"], thr_rows, "none"))

    rS = CFD["S"]["rans_design_fine"]["exit_M_massavg"]
    B.append(("h", "Centreline Mach Number"))
    B.append(("p", f"Fig. 2 plots the computed Mach number along the centreline of the S nozzle at the three supply "
                   f"pressures of Table II, from a two-dimensional turbulent flow model [4], [5]. At the design pressure "
                   f"the Mach number passes 1.0 at the throat and reaches an average of {rS:.3f} at the exit, "
                   f"{abs((rS - 1.7) / 1.7 * 100):.1f} % below the 1-D value because the slow layer of air along the walls narrows the "
                   f"usable exit area. At 100 psig the flow inside the nozzle is the same, and past the exit the jet "
                   f"keeps expanding to a peak of M {SRC_MD['S']['plume_peak']:.2f} about 9 mm downstream. At 5 psig the "
                   f"flow reaches M 1.0 just past the throat and then slows, so the exit is subsonic as the 1-D model "
                   f"predicts, but the shock is a weak, spread-out compression near the throat instead of a sharp shock wave."))
    B.append(("fig", "centreline_S.png", "Centreline Mach number of the S nozzle against distance from the throat at "
                                         "three supply pressures. Dotted vertical lines mark the throat and the exit plane, "
                                         "and the dashed horizontal line is the 1-D design exit Mach number."))

    B.append(("h", "Air Supply"))
    rt = {T: DC[T]["runtime_s"] for T in TIERS}
    air_rows = [
        ["Design air demand (scfm)", *[f(FL[T]["design"]["scfm"], 1) for T in TIERS]],
        ["Run time, 30 gal receiver (s)", *[f"{rt[T]['30 gal']['adiabatic']:.0f} to {rt[T]['30 gal']['isothermal']:.0f}" for T in TIERS]],
        ["Run time, 60 gal receiver (s)", *[f"{rt[T]['60 gal']['adiabatic']:.0f} to {rt[T]['60 gal']['isothermal']:.0f}" for T in TIERS]],
    ]
    B.append(("p", f"Table III gives the air each size needs at the design point. Run times assume a receiver charged to "
                   f"125 psig that is drawn down to the regulated supply pressure plus a 5 psi regulator drop, with the "
                   f"short time if the tank air cools as it empties and the long time if it stays at room temperature. The exit temperature of "
                   f"{r['Te_K']:.1f} K is far below the dew point of shop air, so the air must be dried to a dew point of "
                   f"−40 °C or lower to keep water from condensing in the jet [6]."))
    B.append(("tbl", "Air demand and run time at the design point", ["Quantity", "S", "M", "L"], air_rows, "none"))

    B.append(("h", "Conclusion"))
    B.append(("p", f"The three nozzles share one exit Mach number of 1.70, one area ratio of {r['A_Astar']:.3f} and one "
                   f"design supply pressure of {pd:.1f} psig, and the CAD area ratios match the target within 0.03 %. "
                   f"Design thrust is {sml(lambda T: FL[T]['design']['thrust_N'])} N and grows to "
                   f"{sml(lambda T: FL[T]['100 psig']['thrust_N'])} N at 100 psig. The S nozzle is the recommended first "
                   f"build. It has the lowest air demand at {FL['S']['design']['scfm']:.1f} scfm, runs "
                   f"{rt['S']['30 gal']['adiabatic']:.0f} to {rt['S']['30 gal']['isothermal']:.0f} s on a 30 gal receiver, "
                   f"and has the simplest straight-walled shape, while M and L show the same Mach number behavior at higher flow."))

    refs = [
        "J. D. Anderson, _Modern Compressible Flow With Historical Perspective_, 3rd ed. McGraw-Hill, 2003.",
        "B. M. Argrow and G. Emanuel, \"Comparison of minimum length nozzles,\" _J. Fluids Eng._, vol. 110, no. 3, "
        "pp. 283–288, 1988.",
        "A. Hadjadj and M. Onofri, \"Nozzle flow separation,\" _Shock Waves_, vol. 19, no. 3, pp. 163–169, 2009.",
        "F. R. Menter, \"Two-equation eddy-viscosity turbulence models for engineering applications,\" _AIAA J._, "
        "vol. 32, no. 8, pp. 1598–1605, 1994.",
        "T. D. Economon, F. Palacios, S. R. Copeland, T. W. Lukaczyk, and J. J. Alonso, \"SU2: An open-source suite "
        "for multiphysics simulation and design,\" _AIAA J._, vol. 54, no. 3, pp. 828–846, 2016.",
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
    s += (f"#align(center)[#text(size: 20pt)[Design of a Mach 1.7 Supersonic Air Nozzle in Three Sizes]\n"
          f"#v(0.9em)\n#text(size: 12pt)[{AUTHOR}]\n#v(0.15em)\n"
          f"#text(size: 10.5pt, style: \"italic\")[Independent Design Project, December 2026]]\n#v(1.2em)\n")
    s += (f"#par(justify: true)[#text(weight: \"bold\", style: \"italic\")[Abstract] #h(0.5em) {typ_inline(abstract)}]\n"
          f"#par(justify: true)[#text(weight: \"bold\", style: \"italic\")[Index Terms] #h(0.5em) {typ_inline(index)}]\n")
    for kind, *a in B:
        if kind == "h":
            s += f"\n= {a[0]}\n"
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
    md = (f"# Design of a Mach 1.7 Supersonic Air Nozzle in Three Sizes\n\n{AUTHOR}\n\n"
          f"Independent Design Project, December 2026\n\n"
          f"Abstract. {md_inline(abstract)}\n\nIndex Terms. {index}\n\n")
    sec = 0; tno = 0; fno = 0; eno = 0
    roman = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"]
    for kind, *a in B:
        if kind == "h":
            md += f"## {roman[sec]}. {a[0]}\n\n"; sec += 1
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
