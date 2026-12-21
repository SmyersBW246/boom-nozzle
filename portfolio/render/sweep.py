import sys, pathlib, csv; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
style()
D = {}
for t in "SML":
    r = list(csv.DictReader(open(ROOT / f"sim/cfd/{t}/sweep_1d.csv")))
    D[t] = {k: np.array([float(x) if x else np.nan for x in (a[k] for a in r)]) for k in r[0] if k not in ("regime", "first_failure")}
    D[t]["regime"] = [a["regime"] for a in r]
panels = [("Me", "Exit Mach number"), ("mdot_gps", "Mass flow (g/s)"), ("thrust_N", "Thrust (N)"), ("pitot_psig", "Pitot pressure (psig)")]
fig, axs = plt.subplots(2, 2, figsize=(11, 7.4), sharex=True); fig.subplots_adjust(top=0.84, hspace=0.18, wspace=0.22, left=0.08, right=0.97, bottom=0.09)
for ax, (k, lab) in zip(axs.flat, panels):
    for t in "SML":
        ax.plot(D[t]["p0_psig"], D[t][k], "-o", ms=3.5, lw=2, color=SIZE_COL[t], label=f"size {t}")
    ax.set_ylabel(lab); ax.grid(True, lw=0.6)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
axs[0, 0].axhline(1.7, color=MUTED, ls="--", lw=1); axs[0, 0].text(D["S"]["p0_psig"][-1], 1.72, "design 1.7", color=MUTED, ha="right", fontsize=9)
axs[0, 0].legend(frameon=False, loc="lower right"); axs[1, 0].set_xlabel("Supply pressure p0 (psig)"); axs[1, 1].set_xlabel("Supply pressure p0 (psig)")
fig.text(0.08, 0.93, "1-D isentropic sweep vs supply pressure", fontsize=20, fontweight="bold")
fig.text(0.08, 0.89, "Normal shock sits in the nozzle at 5 psig; the nozzle runs fully supersonic (Me = 1.70) from 10 psig up", fontsize=11, color=MUTED)
save(fig, "sweep_1d.png")
