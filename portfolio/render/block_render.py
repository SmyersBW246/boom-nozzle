"""Shaded render of a STEP file, one colour per solid. Usage: block_render.py <step> <out.png> <elev> <azim> [light|dark]
Block alone: deliverables/<T>_nozzle/CAD/<T>_1_Block.step. Assembly: <T>_0_Assembly.step."""
import sys, pathlib, numpy as np
import gmsh
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
step, out, elev, azim = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
PAL = [(0.55, 0.62, 0.72), (0.65, 0.85, 0.95), (0.55, 0.78, 0.95), (0.9, 0.55, 0.2), (0.4, 0.4, 0.45)]
gmsh.initialize(["-v", "0"]); gmsh.model.add("n")
gmsh.model.occ.importShapes(step); gmsh.model.occ.synchronize()
bb = gmsh.model.getBoundingBox(-1, -1); size = max(bb[3]-bb[0], bb[4]-bb[1], bb[5]-bb[2])
gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 6); gmsh.option.setNumber("Mesh.MeshSizeMax", size / 14)
gmsh.model.mesh.generate(2)
allV, allC = [], []
L = np.array([0.4, -0.5, 0.75]); L /= np.linalg.norm(L)
for k, (dim, tag) in enumerate(gmsh.model.getEntities(3)):
    tris = []
    for _, st in gmsh.model.getBoundary([(3, tag)], oriented=False):
        nt, nc, _ = gmsh.model.mesh.getNodes(2, abs(st), True); nc = nc.reshape(-1, 3); idx = {int(t): i for i, t in enumerate(nt)}
        et, _, en = gmsh.model.mesh.getElements(2, abs(st))
        for t, e in zip(et, en):
            if t == 2: tris.append(nc[np.array([idx[int(i)] for i in e]).reshape(-1)].reshape(-1, 3, 3))
    if not tris: continue
    V = np.vstack(tris); n = np.cross(V[:, 1]-V[:, 0], V[:, 2]-V[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    I = 0.18 + 0.95 * np.abs(n @ L) ** 1.3; base = np.array(PAL[k % len(PAL)])
    a = 0.3 if k == 1 and len(gmsh.model.getEntities(3)) > 1 else 1.0
    allV.append(V); allC.append(np.c_[np.clip(I[:, None] * base[None, :] * 1.15, 0, 1), np.full(len(V), a)]); print("solid", k, len(V))
gmsh.finalize()
V = np.vstack(allV); C = np.vstack(allC)
fig = plt.figure(figsize=(12, 8), dpi=150); ax = fig.add_axes([0, 0, 1, 1], projection="3d")
ax.add_collection3d(Poly3DCollection(V, facecolors=C, edgecolors="none"))
pts = V.reshape(-1, 3); mn, mx = pts.min(0), pts.max(0); c = (mn+mx)/2; r = (mx-mn).max()/2*0.78
ax.set_xlim(c[0]-r, c[0]+r); ax.set_ylim(c[1]-r, c[1]+r); ax.set_zlim(c[2]-r, c[2]+r)
ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=elev, azim=azim); ax.set_axis_off()
fig.savefig(out, facecolor="white"); print("saved", out, "extent", mx-mn)
