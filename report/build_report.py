"""S9 report builder: report/Nozzle_Report.pdf (4 pages) and Nozzle_Report.md.

Run with tools/venv-cfd/Scripts/python.exe report/build_report.py from the project root
(or anywhere, paths are resolved from this file). Needs matplotlib and the typst CLI.

Every number comes from a project file. JSON values are read here. Values that exist
only in markdown result files are typed in once in SRC_MD below with the file named.
"""
import json, math, shutil, subprocess, csv, glob, os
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
TITLE = "Mach 1.7 Planar C-D Nozzle"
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


# ---------------------------------------------------------------- figures
INK = "#1d2733"; BLUE = "#2f6fb3"; GREY = "#8a96a3"; AL = "#d9dee4"; ACR = "#cfe8f3"; FR = "#b9c2cc"
plt.rcParams.update({"font.family": "Calibri", "font.size": 8, "axes.edgecolor": INK, "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK, "savefig.dpi": 300})


def dim(ax, p1, p2, txt, off=(0, 0), ext=True, tpos=0.5, rot=None, fs=7.2, tofs=(0, 0), ha="center", va="center"):
    (x1, y1), (x2, y2) = p1, p2
    ox, oy = off
    a1, a2 = (x1 + ox, y1 + oy), (x2 + ox, y2 + oy)
    if ext and (ox or oy):
        for (x, y), (ex, ey) in ((p1, a1), (p2, a2)):
            ax.plot([x, ex + 0.08 * ox], [y, ey + 0.08 * oy], color=GREY, lw=0.5)
    ax.annotate("", xy=a1, xytext=a2, arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=0.6,
                                                         shrinkA=0, shrinkB=0, mutation_scale=5))
    tx = a1[0] + (a2[0] - a1[0]) * tpos + tofs[0]
    ty = a1[1] + (a2[1] - a1[1]) * tpos + tofs[1]
    if rot is None:
        rot = 90 if abs(x2 - x1) < 1e-9 else 0
    ax.text(tx, ty, txt, rotation=rot, ha=ha, va=va, fontsize=fs, color=INK,
            bbox=dict(fc="white", ec="none", pad=0.4))


def fig_dims(T):
    g = G[T]; w = wall(T)
    fig = plt.figure(figsize=(7.5, 2.75))
    axP = fig.add_axes([0.0, 0.02, 0.47, 0.88])
    axZ = fig.add_axes([0.475, 0.08, 0.20, 0.80])
    axS = fig.add_axes([0.69, 0.02, 0.31, 0.88])

    # --- plan view
    ax = axP
    bx, by, wx, wy = g["bx"], g["by"], g["wx"], g["wy"]
    ax.add_patch(Rectangle((bx[0], by[0]), bx[1] - bx[0], by[1] - by[0], fc=AL, ec=INK, lw=0.8))
    ax.add_patch(Rectangle((wx[0], wy[0]), wx[1] - wx[0], wy[1] - wy[0], fc="none", ec=BLUE, lw=0.8, ls="--"))
    gi, gw_ = g["gin"], g["gw"]
    gx0 = g["x0"] - 5.0
    for r, ls in ((gi, "-"), (gi + gw_, "-")):
        ax.plot([g["xe"], gx0 - (r - gi), gx0 - (r - gi), g["xe"]], [r, r, -r, -r], color=GREY, lw=0.5, ls=ls)
    up = w; lo = [(x, -y) for x, y in w[::-1]]
    ax.add_patch(Polygon(up + lo, closed=True, fc="white", ec=INK, lw=0.8))
    for bxy in g["bolts"]:
        ax.add_patch(Circle(bxy, 3.175, fc="white", ec=INK, lw=0.6))
    ax.set_aspect("equal"); ax.axis("off")
    pad = 15
    ax.set_xlim(bx[0] - pad, bx[1] + 10); ax.set_ylim(by[0] - 16, by[1] + 6)
    dim(ax, (bx[0], by[0]), (bx[1], by[0]), f"block {bx[1]-bx[0]:.1f}", off=(0, -7))
    dim(ax, (bx[0], by[0]), (bx[0], by[1]), f"block {by[1]-by[0]:.1f}", off=(-7, 0))
    dim(ax, (g["x0"], -g["wp"] / 2), (g["x0"], g["wp"] / 2), f"plenum {g['wp']:.1f}", off=(0, 0), ext=False,
        tofs=(4.5, 0))
    dim(ax, (g["x0"], g["wp"] / 2), (g["xc1"], g["wp"] / 2), f"{g['lp']:.1f}", off=(0, 0), ext=False,
        tofs=(0, -3.2), va="center")
    dim(ax, (g["xc1"], -g["wp"] / 2), (0, -g["wp"] / 2), f"conv {g['Lconv']:.2f}", off=(0, 0), ext=False,
        tofs=(0, 3.2))
    dim(ax, (wx[0], wy[1]), (wx[1], wy[1]), f"window {wx[1]-wx[0]:.2f} x {wy[1]-wy[0]:.2f}", off=(0, -3.5),
        ext=False, tofs=(0, -2.6))
    ax.text(bx[1] + 1.5, 0, "exit", fontsize=7, va="center", color=INK)
    ax.text(bx[0] - pad + 1, by[1] + 4, f"PLAN  {VER[T]}  (fusion/exports/{T}_base)  mm",
            fontsize=7.5, weight="bold", color=INK, va="center")
    ax.text(bx[0], by[0] - 13, f"10x 1/4-20  O-ring {g['squeeze']:.1f}% squeeze", fontsize=6.3, color=GREY)

    # --- throat zoom
    ax = axZ
    zx0 = -max(6.0, g["rc"] * 0.75)
    pts = [(x, y) for x, y in w if x >= zx0 - 3]
    ax.add_patch(Polygon(pts + [(x, -y) for x, y in pts[::-1]], closed=True, fc="white", ec=INK, lw=0.9))
    ym = g["wp"] / 2 if False else max(y for x, y in pts) + 2
    ax.fill_between([zx0 - 3, g["xe"]], [ym, ym], [-ym, -ym], color=AL, zorder=-1)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(zx0, g["xe"] + 3.2); ax.set_ylim(-ym - 2.2, ym + 1.0)
    dim(ax, (0, -g["ht"] / 2), (0, g["ht"] / 2), f"throat {g['ht']:.2f}", ext=False, fs=6.8, tofs=(0, 0))
    dim(ax, (g["xe"], -g["exw"] / 2), (g["xe"], g["exw"] / 2), f"exit {g['exw']:.2f}", off=(1.6, 0), fs=6.8)
    dim(ax, (0, -ym + 0.5), (g["xe"], -ym + 0.5), f"div {g['xe']:.2f}", off=(0, -1.0), fs=6.8)
    ax.text(zx0, ym + 0.6, f"THROAT ZOOM  A/A* {g['ARm']:.4f}", fontsize=7.2, weight="bold", color=INK)
    ax.text(zx0 + 0.2, -ym - 1.9,
            f"{'8 deg wedge' if g['contour']=='wedge' else 'MOC min-length wall'}, rc {g['rc']:.0f}",
            fontsize=6.3, color=GREY)

    # --- cross-section at the throat
    ax = axS
    hb = (by[1] - by[0]) / 2
    wh = (wy[1] - wy[0]) / 2
    ft, fg, wt = g["frame_t"], g["fgap"], g["wt"]
    ax.add_patch(Rectangle((-hb, -g["bh"]), 2 * hb, g["bh"], fc=AL, ec=INK, lw=0.8))
    ax.add_patch(Rectangle((-g["ht"] / 2, -g["d"]), g["ht"], g["d"], fc="white", ec=INK, lw=0.6))
    ax.add_patch(Rectangle((-hb, fg), 2 * hb, ft, fc=FR, ec=INK, lw=0.8))
    pk = wh + g["wclear"]
    ax.add_patch(Rectangle((-pk, fg - 0.01), 2 * pk, wt - fg + 0.01, fc="white", ec=INK, lw=0.5))
    op = pk - g["frame_over"]
    ax.add_patch(Rectangle((-op, wt - 0.01), 2 * op, fg + ft - wt + 0.5, fc="white", ec="none"))
    ax.plot([-op, -op], [wt, fg + ft], color=INK, lw=0.6); ax.plot([op, op], [wt, fg + ft], color=INK, lw=0.6)
    ax.add_patch(Rectangle((-wh, 0), 2 * wh, wt, fc=ACR, ec=BLUE, lw=0.8))
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-hb - 14, hb + 14); ax.set_ylim(-g["bh"] - 8, fg + ft + 13)
    dim(ax, (-hb, -g["bh"]), (-hb, 0), f"block {g['bh']:.2f}", off=(-5, 0), fs=6.8)
    dim(ax, (hb, fg), (hb, fg + ft), f"frame {ft:.2f}", off=(5, 0), fs=6.8)
    dim(ax, (0, 0), (0, wt), f"window {wt:.2f}", ext=False, fs=6.8, tofs=(0, 0))
    ax.annotate(f"channel {g['ht']:.1f} wide x {g['d']:.1f} deep\nA* {g['ht']*g['d']:.0f} mm²",
                xy=(-g["ht"] / 2, -g["d"] / 2), xytext=(-hb + 2, -g["bh"] + 5.5), fontsize=6.5, color=INK,
                arrowprops=dict(arrowstyle="-", color=GREY, lw=0.5))
    ax.text(-hb - 13, fg + ft + 9, "SECTION AT THROAT", fontsize=7.2, weight="bold", color=INK)
    ax.text(-hb, fg + ft + 1.2, "6061 frame", fontsize=6.3, color=INK, va="bottom")
    ax.text(op + 1.5, wt + 1.5, "acrylic", fontsize=6.3, color=BLUE)
    ax.text(hb - 2, -g["bh"] + 2, "6061-T6 block", fontsize=6.3, color=INK, ha="right")
    ax.text(-hb - 13, -g["bh"] - 6, f"frame gap {fg:.2f} (OPEN_ISSUES #2, #9)", fontsize=6.0, color=GREY)
    out = FIG / f"dims_{T}.png"
    fig.savefig(out, facecolor="white"); plt.close(fig)
    return out


def fig_centreline(T):
    g = G[T]
    fig, ax = plt.subplots(figsize=(3.55, 2.25))
    sty = [("rans_p5_fine", "5 psig", "#e08a1e"), ("rans_design_fine", "57.8 psig (design)", BLUE),
           ("rans_p100_fine", "100 psig", "#b23a48")]
    for c, lab, col in sty:
        cl = CFD[T][c]["centreline"]
        xs = [p["x_mm"] for p in cl if -15 <= p["x_mm"] <= g["xe"] + 35]
        ms = [p["M"] for p in cl if -15 <= p["x_mm"] <= g["xe"] + 35]
        ax.plot(xs, ms, color=col, lw=1.0, label=lab)
    ax.axhline(1.7, color=GREY, ls="--", lw=0.7)
    ax.text(-14, 1.64, "1-D design 1.70", ha="left", va="top", fontsize=6.5, color=GREY)
    ax.axvline(0, color=GREY, lw=0.5); ax.axvline(g["xe"], color=GREY, lw=0.5)
    ax.text(0.3, 0.08, "throat", fontsize=6.5, color=GREY); ax.text(g["xe"] + 0.3, 0.08, "exit", fontsize=6.5, color=GREY)
    ax.set_xlabel("x from throat (mm)", fontsize=7); ax.set_ylabel("centreline Mach", fontsize=7)
    ax.set_ylim(0, 3.0); ax.tick_params(labelsize=6.5)
    ax.legend(fontsize=6.3, frameon=False, loc="upper left", ncol=1)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_title(f"2-D RANS SST centreline, {VER[T]} (sim/cfd/{T}/rans_*_fine)", fontsize=7, loc="left")
    fig.tight_layout(pad=0.3)
    out = FIG / f"centreline_{T}.png"
    fig.savefig(out, facecolor="white"); plt.close(fig)
    return out


def fig_regimes():
    fig, ax = plt.subplots(figsize=(3.6, 1.05))
    q = math.sqrt
    b = [0, REF["p0_first_crit_psig"], REF["p0_shock_exit_psig"], REF["p0_summerfield_psig"],
         REF["p0_design_psig"], 125]
    labs = ["subsonic", "shock\nin nozzle", "sep.\nlikely", "over-expanded,\nattached", "under-\nexpanded"]
    cols = ["#e8edf2", "#f6d7a7", "#f3c1c6", "#cfe3f5", "#d6ecd2"]
    for i in range(5):
        ax.add_patch(Rectangle((q(b[i]), 0), q(b[i + 1]) - q(b[i]), 1, fc=cols[i], ec="white", lw=0.8))
        ax.text((q(b[i]) + q(b[i + 1])) / 2, 0.5, labs[i], ha="center", va="center", fontsize=5.8, color=INK)
    for v in b[1:]:
        ax.text(q(v), -0.12, f"{v:.2f}" if v < 100 else f"{v:.0f}", ha="center", va="top", fontsize=6.0, color=INK)
    for v in (5, REF["p0_design_psig"], 100):
        ax.plot([q(v)], [1.08], marker="v", ms=3.5, color=BLUE)
    ax.text(q(125), 1.3, "CFD runs at 5, 57.8, 100 psig (markers), FEA at 125, 250", fontsize=6.0, color=BLUE, ha="right")
    ax.set_xlim(0, q(126)); ax.set_ylim(-0.6, 1.6); ax.axis("off")
    ax.text(0, -0.55, "supply p0 (psig, square-root scale), limits from design/design_calc_out.json", fontsize=6.0, color=GREY)
    fig.tight_layout(pad=0.1)
    out = FIG / "regimes.png"
    fig.savefig(out, facecolor="white"); plt.close(fig)
    return out


# ---------------------------------------------------------------- helpers
def f(x, n=1):
    return f"{x:,.{n}f}"


def pct(a, b):
    return (a - b) / b * 100


def mmss(sec):
    h, r = divmod(sec, 3600); m, s = divmod(r, 60)
    return f"{h} h {m} min" if h else f"{m} min"


def cover_choice(T):
    return "1/2 in" if G[T]["wt"] < 15 else "3/4 in"


def calc_cov(T, mat, th):
    key = "acrylic (cast PMMA)" if mat == "acr" else "polycarbonate (Lexan 9034)"
    return DC[T]["cover"][f"{key} {th}"]


# ---------------------------------------------------------------- page content
def tier_page(T):
    g = G[T]; d = DC[T]; c = CFD[T]; fe = FEA[T]; md = SRC_MD[T]
    fl = d["flow"]
    th = "0.5 in" if g["wt"] < 15 else "0.75 in"
    thl = th.replace("0.5 in", "1/2 in").replace("0.75 in", "3/4 in")
    acr = calc_cov(T, "acr", th); pc_half = calc_cov(T, "pc", "0.5 in"); pc_same = calc_cov(T, "pc", th)
    rd, re_, r5, r100 = c["rans_design_fine"], c["euler_design"], c["rans_p5_fine"], c["rans_p100_fine"]
    sw5 = SWEEP[T][0]
    c125, c250, b125, b250 = fe["cover_125"], fe["cover_250"], fe["block_125"], fe["block_250"]
    brg = b125["bearing_stress_MPa"]
    tcyc = sum(s for _, s in CYC[T])
    rt = d["runtime_s"]
    q = c125["q_MPa"]; bseal = d["seal_width_b_mm"]
    sig_roark = 0.75 * q * bseal ** 2 / g["wt"] ** 2

    head = dict(ver=VER[T], name=NAME[T], src=f"fusion/exports/{T}_base, {md['file']}, cam/{T}")

    cfd_rows = [
        ["5 psig", "shock in nozzle", f"1-D shock {float(sw5['shock_x_mm']):.2f} mm past throat. RANS {md['p5_note']}",
         f"{r5['exit_M_massavg']:.3f} vs {float(sw5['Me']):.3f}", f"{pct(r5['mdot_per_m_full'], md['mdot1d_p5']):+.1f}%"],
        ["57.8 psig", "design, matched", f"no shock in nozzle. Euler exit M {re_['exit_M_massavg']:.4f} ({pct(re_['exit_M_massavg'],1.7):+.2f}%)",
         f"{rd['exit_M_massavg']:.3f} vs 1.700", f"{pct(rd['mdot_per_m_full'], md['mdot1d_design']):+.2f}%"],
        ["100 psig", "under-expanded", f"shock cells in the jet, plume peak M {md['plume_peak']:.2f} at {md['plume_note']}",
         f"{r100['exit_M_massavg']:.3f} vs 1.700", f"{pct(r100['mdot_per_m_full'], md['mdot1d_p100']):+.2f}%"],
    ]
    fea_rows = [
        [f"Acrylic {thl}, gas 125 psig", f"{c125['sigma1_field_MPa']:.2f}", f"{ACR_ULT:.0f} ult.", f"{ACR_ULT/c125['sigma1_field_MPa']:.1f}"],
        [f"Acrylic {thl}, gas 250 psig", f"{c250['sigma1_field_MPa']:.2f}", f"{ACR_ULT:.0f} ult.", f"{ACR_ULT/c250['sigma1_field_MPa']:.1f}"],
        *([[f"Acrylic, bolt clamp 60 in-lb, under frame strip", f"{md['bearing_strip']:.0f}", f"{ACR_LT} long-term", f"{ACR_LT/md['bearing_strip']:.2f}"],
           [f"Acrylic, bolt clamp 60 in-lb, land", f"{brg:.1f}", f"{ACR_LT} long-term", f"{ACR_LT/brg:.2f}"]]
          if "bearing_strip" in md else
          [[f"Acrylic, bolt clamp 60 in-lb, land", f"{brg:.1f}", f"{ACR_LT} long-term", f"{ACR_LT/brg:.2f}"]]),
        [f"PC {thl}, gas 125 psig (Roark)", f"{pc_same['sigma_SS_MPa']:.2f}", "62 yield", f"{pc_same['SF_vs_strength']:.1f}"],
        [f"6061 block, 125 psig", f"{b125['vm_max_below_top_1mm_MPa']:.1f}", f"{AL_YIELD:.0f} yield", f"{AL_YIELD/b125['vm_max_below_top_1mm_MPa']:.1f}"],
        [f"6061 block, 250 psig", f"{b250['vm_max_below_top_1mm_MPa']:.1f}", f"{AL_YIELD:.0f} yield", f"{AL_YIELD/b250['vm_max_below_top_1mm_MPa']:.1f}"],
    ]
    rM = rd["exit_M_massavg"]
    math_b = [
        f"$A_e slash A^* = 1.338$ from the area-Mach relation at $M_e = 1.7$, CAD measured {g['ARm']:.4f} ({BR[T]['checks']['A_Astar_err_pct']:+.3f}%)",
        f"$A^* = h_t d = {g['ht']:.0f} times {g['d']:.0f} = {d['A_star_mm2']:.0f}$ mm², exit {g['exw']:.2f} x {g['d']:.0f} mm",
        f"$p_0 slash p_e = {REF['p0_over_pe']:.3f}$, so $p_0 = {REF['p0_over_pe']:.3f} times 14.696 = {REF['p0_design_psia']:.2f}$ psia = {REF['p0_design_psig']:.2f} psig",
        f"$T_e = T_0 slash {REF['T0_over_Te']:.3f} = {REF['Te_K']:.1f}$ K, $V_e = {REF['Ve']:.1f}$ m/s",
        f"$dot(m) = 0.0404 thin p_0 A^* slash sqrt(T_0) = {fl['design']['mdot_gps']:.1f}$ g/s = {fl['design']['scfm']:.1f} scfm at design, {fl['125 psig (max)']['scfm']:.1f} scfm at 125 psig",
        f"$F = dot(m) V_e + (p_e - p_a) A_e = {fl['design']['thrust_N']:.1f}$ N at design, {fl['100 psig']['thrust_N']:.1f} N at 100 psig",
        f"$sigma = beta q b^2 slash t^2 = 0.75 times {q:.3f} times {bseal:.0f}^2 slash {g['wt']:.2f}^2 = {sig_roark:.2f}$ MPa (125 psig, Roark), FEA {c125['sigma1_field_MPa']:.2f} MPa, ratio {c125['k_plate']:.3f}",
        f"Bolt load $F_p slash 10 = {d['bolts']['load_per_bolt_N']:.0f}$ N vs proof {d['bolts']['proof_N']/1000:.1f} kN, SF {d['bolts']['SF_proof']:.0f}",
    ]
    risks = {
        "S": "highest clamp bearing of the three, worst case for OPEN_ISSUES #9",
        "M": f"250 psig window stress {c250['sigma1_field_MPa']:.1f} MPa is above the {ACR_LT} MPa guide (OPEN_ISSUES #13), keep proof holds short",
        "L": f"250 psig window stress {c250['sigma1_field_MPa']:.2f} MPa sits at the {ACR_LT} MPa guide, no margin at 2x max",
    }[T]
    air = {
        "S": f"30 gal receiver gives {rt['30 gal']['adiabatic']:.0f} to {rt['30 gal']['isothermal']:.0f} s, any shop compressor works",
        "M": f"60 gal receiver gives {rt['60 gal']['adiabatic']:.0f} to {rt['60 gal']['isothermal']:.0f} s, 30 gal only {rt['30 gal']['adiabatic']:.0f} to {rt['30 gal']['isothermal']:.0f} s",
        "L": f"60 gal receiver gives only {rt['60 gal']['adiabatic']:.0f} to {rt['60 gal']['isothermal']:.0f} s, lab supply preferred",
    }[T]
    hose = "3/8 in" if T == "S" else "1/2 in"
    concl = [
        f"Buildable once OPEN_ISSUES #9 is fixed. CAM posted for 5 setups (cam/{T}/*.nc), {mmss(tcyc)} estimated cycle time",
        f"Cover is cast acrylic {thl} for schlieren optics. {('PC 1/2 in' if T!='L' else 'PC 3/4 in')} is the impact-tolerant backup (Roark SF {(pc_half if T!='L' else pc_same)['SF_vs_strength']:.1f})",
        f"Air supply is dry air at {REF['p0_design_psig']:.1f} psig and {fl['design']['scfm']:.1f} scfm, desiccant dryer at -40 C dew point or better, {hose} hose",
        f"Run time from a 125 psig receiver, {air}",
        f"Main risk is bolt preload through the acrylic ({(str(round(md['bearing_strip']))+' MPa under the frame strip, '+format(brg,'.1f')+' MPa on the land') if 'bearing_strip' in md else format(brg,'.1f')+' MPa on the land'} vs {ACR_LT} MPa guide). Also {risks}",
        f"RANS exit Mach is {rM:.3f}, {abs(pct(rM,1.7)):.1f}% low from boundary-layer blockage, the 3-D part will read a little lower",
        f"Next step is the exact-fit window sitting 0.05 to 0.1 mm below the pocket depth so the frame lands on aluminum, then rerun block FEA",
    ]
    return dict(head=head, cfd=cfd_rows, fea=fea_rows, math=math_b, concl=concl, T=T)


def page4():
    d = DC
    r = REF
    rows_exp = [
        ["A/A*", f"{r['A_Astar']:.3f}", " / ".join(f"{G[T]['ARm']:.4f}" for T in TIERS) + " CAD",
         " / ".join(f"{CFD[T]['rans_design_fine']['exit_M_massavg']:.3f}" for T in TIERS) + " RANS exit M"],
        ["Design supply", f"{r['p0_design_psig']:.2f} psig", "", "CFD run at 57.84 psig"],
        ["Shock at exit", f"{r['p0_shock_exit_psig']:.2f} psig", f"first critical {r['p0_first_crit_psig']:.2f} psig", "5 psig RANS shows smeared compression"],
        ["Mass flow, g/s and scfm", " / ".join(f"{d[T]['flow']['design']['mdot_gps']:.1f}" for T in TIERS) + " g/s",
         " / ".join(f"{d[T]['flow']['design']['scfm']:.1f}" for T in TIERS) + " scfm",
         "RANS " + " / ".join(f"{pct(CFD[T]['rans_design_fine']['mdot_per_m_full'], SRC_MD[T]['mdot1d_design']):+.2f}%" for T in TIERS)],
        ["Exit temperature", f"{r['Te_K']:.1f} K", "dry air required", "condensation 2.8% heat if saturated"],
        ["Cover SF, 125 psig", "Roark " + " / ".join(f"{calc_cov(T,'acr','0.5 in' if G[T]['wt']<15 else '0.75 in')['SF_vs_strength']:.1f}" for T in TIERS),
         "", "FEA " + " / ".join(f"{ACR_ULT/FEA[T]['cover_125']['sigma1_field_MPa']:.1f}" for T in TIERS)],
    ]
    return rows_exp


# ---------------------------------------------------------------- typst writer
def esc(x):
    out = []
    for i, part in enumerate(x.split("$")):
        if i % 2 == 0:
            for ch in "\\*_#@<>`":
                part = part.replace(ch, "\\" + ch)
        out.append(part)
    return "$".join(out)


def tbl(cols, header, rows, size="7.6pt", align=None):
    al = align or "left"
    s = f"#text(size: {size})[#table(columns: {cols}, stroke: 0.4pt + rgb(\"#9aa5b1\"), inset: (x: 3pt, y: 2.2pt), align: {al}, fill: (x, y) => if y == 0 {{ rgb(\"#e9eef3\") }},\n"
    s += "".join(f"[*{esc(h)}*]," for h in header) + "\n"
    for r in rows:
        s += "".join(f"[{esc(x)}]," for x in r) + "\n"
    return s + ")]\n"


def bl(items):
    return "".join(f"- {esc(x)}\n" for x in items)


PRE = f"""#set page(paper: "us-letter", margin: (x: 0.5in, top: 0.62in, bottom: 0.45in),
  header: [#set text(size: 7.5pt, fill: rgb("#55606b")); {AUTHOR} #h(0.6em) | #h(0.6em) {TITLE} #h(0.6em) | #h(0.6em) {DATE} #h(1fr) MECH 313 project report #v(-4pt) #line(length: 100%, stroke: 0.4pt + rgb("#9aa5b1"))],
  footer: [#set text(size: 7pt, fill: rgb("#55606b")); Every number traces to a project file, see report/appendix #h(1fr) #context counter(page).display("1 of 1", both: true)])
#set text(font: "Calibri", size: 8.4pt, fill: rgb("#1d2733"))
#set par(leading: 0.42em)
#set list(indent: 0.3em, body-indent: 0.35em, spacing: 0.36em)
#show heading.where(level: 2): it => block(above: 0.55em, below: 0.35em, text(size: 9.2pt, weight: "bold", fill: rgb("#2f6fb3"), it.body))
#let title(v, n, src) = block(below: 0.8em)[#text(size: 14pt, weight: "bold")[#v] #h(0.5em) #if n != "" [#text(size: 11pt)[#n design]] #h(1fr) #text(size: 7pt, fill: rgb("#55606b"))[sources #src]]
"""


def tier_typ(P):
    T = P["T"]; h = P["head"]
    s = f'#title("{h["ver"]}", "{h["name"]}", "{h["src"]}")\n'
    s += f'#image("fig/dims_{T}.png", width: 100%)\n#v(-0.2em)\n'
    s += "#grid(columns: (1.08fr, 1fr), column-gutter: 0.22in,\n[\n"
    s += "== Test summary (simulated, 2-D SU2 CFD and CalculiX FEA)\n"
    s += tbl("(auto, auto, 1fr, auto, auto)", ["p0", "Regime", "What the CFD shows", "Exit M RANS vs 1-D", "mdot vs 1-D"], P["cfd"], size="7.3pt")
    s += "#v(0.25em)\n"
    s += tbl("(1fr, auto, auto, auto)", ["Part and load", "Stress MPa", "Allowable MPa", "SF"], P["fea"], size="7.3pt")
    s += f'#v(0.1em)\n#image("fig/centreline_{T}.png", width: 100%)\n'
    s += "],\n[\n== Relevant math (this design)\n" + bl(P["math"])
    s += "== Conclusion\n" + bl(P["concl"]) + "])\n#pagebreak()\n"
    return s


def p4_content():
    r = REF; d = DC
    goal = [f"Mach 1.7 planar C-D nozzle on compressed air, milled in 6061 with an acrylic window",
            "Compare measured flow to 1-D isentropic and normal-shock theory across every regime"]
    why = ["Department air supply is unknown (ASSUMPTIONS A1), so three sizes bracket the likely supplies",
           f"S at {d['S']['flow']['design']['scfm']:.1f} scfm fits a shop compressor with a 30 gal tank, M at {d['M']['flow']['design']['scfm']:.1f} scfm needs a 60 gal receiver, L at {d['L']['flow']['design']['scfm']:.1f} scfm needs a lab supply",
           f"All three run at the same {r['p0_design_psig']:.1f} psig design supply from a 125 psig receiver",
           "Throat area is the only scaling parameter, everything else follows from it"]
    eq = [
        r"Area-Mach $A slash A^* = 1/M [2/(gamma+1) (1 + (gamma-1)/2 M^2)]^((gamma+1)/(2(gamma-1)))$ [T1]",
        r"Isentropic $T_0 slash T = 1 + (gamma-1)/2 M^2$, $p_0 slash p = (T_0 slash T)^(gamma/(gamma-1))$ [T1]",
        r"Choked flow $dot(m) = p_0 A^* slash sqrt(T_0) dot sqrt(gamma slash R) (2/(gamma+1))^((gamma+1)/(2(gamma-1))) = 0.0404 thin p_0 A^* slash sqrt(T_0)$ [T1]",
        r"Normal shock $p_2 slash p_1 = 1 + (2 gamma)/(gamma+1) (M_1^2 - 1)$, $M_2^2 = (1 + (gamma-1)/2 M_1^2)/(gamma M_1^2 - (gamma-1)/2)$ [T1]",
        r"Thrust $F = dot(m) V_e + (p_e - p_a) A_e$ [T1]",
        r"Plate stress $sigma = beta q b^2 slash t^2$, $beta = 0.75$ long plate, simply supported [T4, Table 11.4]",
    ]
    assumed = [
        ["gamma, R, T0", "1.4, 287 J/kg K, 293 K", "assumed (A8)"],
        ["Ambient", "14.696 psia", "confirmed (A6)"],
        ["Design Mach, supply", f"1.70, {r['p0_design_psig']:.2f} psig, receiver 125 psig max", "assumed"],
        ["Cast acrylic", f"{ACR_ULT:.0f} MPa ult., {ACR_LT} MPa long-term [R4]", "assumed"],
        ["Polycarbonate", "62 MPa tensile yield [R2]", "assumed"],
        ["6061-T6", f"{AL_YIELD:.0f} MPa yield, 290 MPa UTS [R5]", "assumed"],
        ["Haas VF-1 (2003)", "7,500 rpm cap, PDL tools", "confirmed (A2)"],
        ["Smallest end mill", "1/8 in flat, 3/8 in flute", "assumed (A2)"],
    ]
    checked = [
        "Hand calcs in design/design_calc.py, then the 1-D harness in sim/app (13 node tests pass)",
        "2-D Euler and RANS SST in SU2 8.6, coarse and fine meshes agree within 0.02% on exit Mach",
        "CalculiX FEA of window and block, Roark plate check. Fusion FEA dropped at Brewster's request (OPEN_ISSUES #12)",
        "Independent reviewer agent at every stage S1 to S8, all PASS (REVIEWS.md)",
    ]
    s_air = d["S"]["flow"]["design"]["scfm"]
    rec = [f"Build S first. Lowest air demand ({s_air:.1f} scfm), runs {d['S']['runtime_s']['30 gal']['adiabatic']:.0f} to {d['S']['runtime_s']['30 gal']['isothermal']:.0f} s on a 30 gal tank, simplest wedge contour, cheapest stock",
           f"Same physics as M and L. RANS exit Mach within 0.001 across all three sizes"]
    tS = sum(s for _, s in CYC["S"])
    ask = [
        f"Air. Dry air (dew point -40 C or lower) regulated to {r['p0_design_psig']:.0f} psig at {s_air:.0f} scfm or more for 20 s, 30 gal receiver or bigger at 125 psig, all parts rated 250 psi with a relief valve at 125 psig or lower",
        f"Shop. About {mmss(tS)} of PDL Haas VF-1 time for the S part set (CAM estimate) plus setup, 6061-T6 stock 3.625 x 3.513 x 1.05 in (block) and 3.625 x 3.513 x 0.79 in (frame), 1/2 in cast acrylic 3.02 x 2.31 in, ten 1/4-20 bolts, .103 in nitrile cord",
        f"Safety review. Proof test at 87 psig behind a polycarbonate shield, hearing protection for {DC['noise']['S eta=0.001']['SPL_1m_dB']:.0f} to {DC['noise']['S eta=0.01']['SPL_1m_dB']:.0f} dB at 1 m, quick-acting ball valve within reach",
        "Later. Borrowed pressure transducers and a data logger for the 5 floor tap stations (plenum, converging, throat, diverging, exit)",
        "Faculty guidance on the window fit for OPEN_ISSUES #9 and on access to a schlieren setup",
    ]
    return dict(goal=goal, why=why, eq=eq, assumed=assumed, checked=checked, rec=rec, ask=ask)


def p4_typ(C, exp_rows):
    s = '#title("Design process", "", "design/, sim/, ASSUMPTIONS.md, REVIEWS.md")\n'
    s += "#grid(columns: (1fr, 1fr), column-gutter: 0.22in,\n[\n"
    s += "== 1. Goal\n" + bl(C["goal"])
    s += "== 2. Why three designs\n" + bl(C["why"])
    s += '#image("fig/regimes.png", width: 100%)\n'
    s += "== 3. Base equations\n" + bl(C["eq"])
    s += "== 4. Assumed values\n" + tbl("(auto, 1fr, auto)", ["Item", "Value", "Status"], C["assumed"], size="7.3pt")
    s += "],\n[\n"
    s += "== 5. Expected answers (hand calc vs simulation, S / M / L)\n"
    s += tbl("(auto, 0.8fr, 1fr, 1.25fr)", ["Quantity", "Hand calc", "Also", "Simulation"], exp_rows, size="7.2pt")
    s += "== 6. How it was checked\n" + bl(C["checked"])
    s += "== 7. Recommendation\n" + bl(C["rec"])
    s += "== 8. What is needed to build S\n" + bl(C["ask"])
    s += "== Sources\n#text(size: 6.8pt)[T1 Anderson, Modern Compressible Flow, 3rd ed. T4 Young and Budynas, Roark's Formulas, 8th ed. R2 SABIC Lexan 9034 datasheet. R4 cast acrylic product data. R5 6061-T6 minimums (ASTM B209 via secondary source). Full list in appendix/citations.md]\n"
    s += "])\n"
    return s


# ---------------------------------------------------------------- markdown writer
def md_tbl(header, rows):
    s = "| " + " | ".join(header) + " |\n|" + "---|" * len(header) + "\n"
    return s + "".join("| " + " | ".join(r) + " |\n" for r in rows)


def md_clean(x):
    return x.replace(" slash ", "/").replace("thin ", "").replace("dot(m)", "mdot")


def build():
    pages = [tier_page(T) for T in TIERS]
    for T in TIERS:
        fig_dims(T); fig_centreline(T)
    fig_regimes()
    C = p4_content(); exp_rows = page4()

    typ = PRE + "".join(tier_typ(P) for P in pages) + p4_typ(C, exp_rows)
    (REP / "Nozzle_Report.typ").write_text(typ, encoding="utf-8")

    md = f"# {TITLE}\n{AUTHOR}, {DATE}\n\n"
    for P in pages:
        h = P["head"]
        md += f"## {h['ver']} {h['name']} design\nSources {h['src']}\n\n![dims](fig/dims_{P['T']}.png)\n\n### Test summary\n"
        md += md_tbl(["p0", "Regime", "What the CFD shows", "Exit M RANS vs 1-D", "mdot vs 1-D"], P["cfd"]) + "\n"
        md += md_tbl(["Part and load", "Stress MPa", "Allowable MPa", "SF"], P["fea"]) + "\n"
        md += "### Relevant math\n" + "".join(f"- {md_clean(x)}\n" for x in P["math"])
        md += "\n### Conclusion\n" + "".join(f"- {x}\n" for x in P["concl"]) + "\n"
    md += "## Design process\n### Goal\n" + "".join(f"- {x}\n" for x in C["goal"])
    md += "### Why three designs\n" + "".join(f"- {x}\n" for x in C["why"])
    md += "### Base equations\n" + "".join(f"- {md_clean(x)}\n" for x in C["eq"])
    md += "### Assumed values\n" + md_tbl(["Item", "Value", "Status"], C["assumed"])
    md += "### Expected answers (S / M / L)\n" + md_tbl(["Quantity", "Hand calc", "Also", "Simulation"], exp_rows)
    md += "### How it was checked\n" + "".join(f"- {x}\n" for x in C["checked"])
    md += "### Recommendation\n" + "".join(f"- {x}\n" for x in C["rec"])
    md += "### What is needed to build S\n" + "".join(f"- {x}\n" for x in C["ask"])
    (REP / "Nozzle_Report.md").write_text(md, encoding="utf-8")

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
