import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
style()
YM = {"S": 0.02, "M": 0.026, "L": 0.032}
fig, axs = plt.subplots(3, 1, figsize=(11, 8.6)); fig.subplots_adjust(left=0.03, right=0.88, top=0.86, bottom=0.03, hspace=0.12)
for ax, t in zip(axs, "SML"):
    X, Y, M, U, W = full_grid(ROOT / "sim/cfd" / t / "rans_design_fine/flow.vtu", 1200, 260, ymax=YM[t])
    im = ax.imshow(M, extent=(X.min(), X.max(), Y.min(), Y.max()), origin="lower", cmap="inferno", norm=Normalize(0, 2.2), aspect="equal")
    wall_patch(ax, t, YM[t]); ax.set_xlim(X.min(), X.max()); ax.set_ylim(Y.min(), Y.max()); ax.axis("off")
    xw, yw = geo(t)
    ax.text(X.min() + 0.55*(X.max()-X.min()), Y.max() * 0.85, f"{t}   throat {2e3*yw.min():.1f} mm", color=SIZE_COL[t], fontsize=14, fontweight="bold", va="top", zorder=9)
cax = fig.add_axes([0.9, 0.1, 0.018, 0.7]); cb = fig.colorbar(im, cax=cax); cb.set_label("Mach number", color=FG)
cb.outline.set_edgecolor(GRID); cb.ax.tick_params(colors=MUTED)
fig.text(0.04, 0.945, "Design-point Mach field: S, M, L", fontsize=20, fontweight="bold")
fig.text(0.04, 0.905, "2-D RANS (SU2), each size at its Mach 1.7 design supply pressure, same colour scale", fontsize=11.5, color=MUTED)
save(fig, "mach_threeup_SML.png")
