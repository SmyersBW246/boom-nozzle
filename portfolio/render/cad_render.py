"""Isometric shaded render of a STEP file, tessellated with gmsh/OCC. Usage: cad_render.py [S|M|L]"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *
import gmsh
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
style()
T = sys.argv[1] if len(sys.argv) > 1 else "L"
gmsh.initialize(["-v", "0"]); gmsh.model.add("n")
gmsh.model.occ.importShapes(str(ROOT / f"fusion/exports/{T}_base/nozzle_{T}_base.step")); gmsh.model.occ.synchronize()
bb = gmsh.model.getBoundingBox(-1, -1); print("bbox", bb)
gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 6); gmsh.option.setNumber("Mesh.MeshSizeMax", max(bb[3]-bb[0], bb[4]-bb[1]) / 12)
gmsh.model.mesh.generate(2)
nt, nc, _ = gmsh.model.mesh.getNodes(); nc = nc.reshape(-1, 3); idx = {int(t): i for i, t in enumerate(nt)}
et, _, en = gmsh.model.mesh.getElements(2); tris = []
for t, e in zip(et, en):
    if t == 2: tris.append(np.array([idx[int(i)] for i in e]).reshape(-1, 3))
tris = np.vstack(tris); gmsh.finalize()
V = nc[tris]; print("tris", len(tris))
ZC = float(sys.argv[2]) if len(sys.argv) > 2 else None   # cut: keep tris with centroid z <= lo + ZC*(hi-lo)
AX = sys.argv[3] if len(sys.argv) > 3 else "z"
ai = "xyz".index(AX)
if ZC is not None:
    cen = V.mean(1)[:, ai]; lo_, hi_ = nc[:, ai].min(), nc[:, ai].max(); keep = cen <= lo_ + ZC * (hi_ - lo_); V = V[keep]; print("kept", keep.sum())
# orient: longest dimension along x-ish handled by view; light shading
n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
L1 = np.array([0.5, -0.6, 0.65]); L1 /= np.linalg.norm(L1)
I = np.abs(n @ L1) ** 1.0 * 1.1 + 0.08
base = np.array([0.30, 0.65, 0.95]) if T == "S" else np.array([1.0, 0.72, 0.1]) if T == "M" else np.array([0.97, 0.15, 0.52])
base = base * 0.55 + 0.45 * np.array([0.8, 0.85, 0.95])
cols = np.clip(I[:, None] * base[None, :], 0, 1)
fig = plt.figure(figsize=(11, 7.5)); ax = fig.add_axes([0, 0, 1, 0.9], projection="3d"); ax.set_facecolor(BG)
pc = Poly3DCollection(V, facecolors=cols, edgecolors="none", linewidths=0); ax.add_collection3d(pc)
mn, mx = nc.min(0), nc.max(0); c = (mn + mx) / 2; r = (mx - mn).max() / 2 * 0.9
ax.set_xlim(c[0]-r, c[0]+r); ax.set_ylim(c[1]-r, c[1]+r); ax.set_zlim(c[2]-r, c[2]+r)
ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=32, azim=-50); ax.set_axis_off()
fig.text(0.04, 0.93, f"Nozzle {T}: CAD model", fontsize=20, fontweight="bold")
fig.text(0.04, 0.89, "Fusion 360 parametric model (STEP), shaded render" + (" (half-height cutaway, nozzle channel and plenum visible)" if ZC is not None else "") + "", fontsize=11.5, color=MUTED)
save(fig, f"cad_iso_{T}.png" if ZC is None else f"cad_cut_{T}_{AX}{int(ZC*100)}.png")
