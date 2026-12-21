"""Hero Mach field + streamlines. Usage: python hero_mach.py [tier] [case] [outname]"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
style()
tier = sys.argv[1] if len(sys.argv) > 1 else "L"; case = sys.argv[2] if len(sys.argv) > 2 else "rans_p100_fine"
out = sys.argv[3] if len(sys.argv) > 3 else "hero_mach_L_p100.png"
YM = {"L": 0.032, "M": 0.026, "S": 0.02}[tier]
X, Y, M, U, W = full_grid(ROOT / "sim/cfd" / tier / case / "flow.vtu", 1400, 300, ymax=YM)
xw, yw = geo(tier); ym = np.nanmax(Y)
fig = plt.figure(figsize=(13, 4.6)); ax = fig.add_axes([0.03, 0.06, 0.84, 0.68])
vmax = float(np.nanmax(M))
im = ax.imshow(M, extent=(X.min(), X.max(), Y.min(), Y.max()), origin="lower", cmap="inferno",
               norm=Normalize(0, vmax), interpolation="bilinear", aspect="equal", zorder=1)
Ms = np.ma.masked_invalid(M); Um = np.ma.masked_invalid(U); Wm = np.ma.masked_invalid(W)
gx, gy = X[0], Y[:, 0]
seeds = np.array([[X.min() + 1e-4, v] for v in np.linspace(-0.85 * yw[0], 0.85 * yw[0], 17)])
ax.streamplot(gx, gy, Um, Wm, color=(1, 1, 1, 0.55), linewidth=0.7, arrowsize=0, start_points=seeds,
              integration_direction="forward", density=3, zorder=3, broken_streamlines=False)
wall_patch(ax, tier, ym)
ax.set_xlim(X.min(), X.max()); ax.set_ylim(Y.min(), Y.max()); ax.axis("off")
cax = fig.add_axes([0.89, 0.12, 0.016, 0.55]); cb = fig.colorbar(im, cax=cax)
cb.set_label("Mach number", color=FG); cb.outline.set_edgecolor(GRID); cb.ax.tick_params(colors=MUTED)
p0 = {"rans_p100_fine": "100 psig", "rans_design_fine": "design point", "rans_p5_fine": "5 psig"}.get(case, case)
fig.text(0.04, 0.90, f"Mach 1.7 supersonic nozzle  |  size {tier}", fontsize=20, fontweight="bold", color=FG)
fig.text(0.04, 0.835, f"2-D RANS (SU2, k-omega SST), {p0} supply, shock diamonds in the exhaust jet  |  peak Mach {vmax:.2f}",
         fontsize=11.5, color=MUTED)
save(fig, out)
