"""S6 block FEA in CalculiX.  Run: tools/venv-cfd python sim/fea/block_ccx.py S 125 [h_mm]
Geometry: Block body from fusion/exports/<T>_base/nozzle_<T>_base.step (6061-T6).
Loads (bolt preload + pressure, Shigley joint, K=0.2, C=0.25, 90 in-lb as in physics.js):
  1. gauge pressure p on every wetted face inside the O-ring (channel floor/walls, plenum, inlet port bore);
  2. each tapped hole wall: upward force Fb = Fi + C*Fp/n, spread by tributary area;
  3. frame foot bearing on the block top outside the window pocket: downward n*Fi - (1-C)*Fp, spread by tributary area.
Support: bottom face fixed in x, y, z (block clamped to its fixture plate).  Reaction reported as an equilibrium check.
Output sim/fea/<T>/block_<p>.json: max von Mises (all nodes, and away from re-entrant edges), SF vs 240 MPa yield."""
import sys, json, math, pathlib, subprocess
import gmsh, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
CCX = ROOT / "tools/FreeCAD/FreeCAD_26.3-Windows-x86_64/bin/ccx.exe"
T, pg = sys.argv[1], float(sys.argv[2]); h = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
rep = json.loads((ROOT / f"fusion/exports/{T}_base/build_report.json").read_text()); L, P = rep["layout"], rep["params"]
q = pg * 0.00689476; E, nu, Sy = 68900.0, 0.33, 240.0
gi = L["groove_inner_half"]; go = gi + P["groove_w"]; depth = P["depth"]
area_seal = {"S": 2405.0962430956806, "M": 3449.3424317029976, "L": 5977.464383525947}[T]  # sim/app/geometry.js seal_area_mm2
n_b = len(L["bolts"]); Fp = q * area_seal
Fi = 90 * 0.1129848 / (0.2 * 0.00635); C = 0.25
Fb = Fi + C * Fp / n_b; Fwin = n_b * Fi - (1 - C) * Fp
gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
gmsh.model.occ.importShapes(str(ROOT / f"fusion/exports/{T}_base/nozzle_{T}_base.step")); gmsh.model.occ.synchronize()
vols = gmsh.model.getEntities(3)
keep = [v for v in vols if "Block" in gmsh.model.getEntityName(*v)]
gmsh.model.occ.remove([v for v in vols if v not in keep], recursive=True); gmsh.model.occ.synchronize()
gmsh.option.setNumber("Mesh.MeshSizeMax", h); gmsh.option.setNumber("Mesh.MeshSizeMin", h / 4)
gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 12)
gmsh.option.setNumber("Mesh.ElementOrder", 2); gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)
gmsh.model.mesh.generate(3)
bx = gmsh.model.getBoundingBox(*keep[0]); zb, zt = bx[2], bx[5]
e = 1e-4
wet, holes, top, bot = [], [], [], []
for d, s in gmsh.model.getEntities(2):
    b = gmsh.model.getBoundingBox(d, s)
    if abs(b[2] - zb) < e and abs(b[5] - zb) < e: bot.append(s); continue
    if abs(b[2] - zt) < e and abs(b[5] - zt) < e: top.append(s); continue
    cx, cy = 0.5 * (b[0] + b[3]), 0.5 * (b[1] + b[4])
    if any(abs(cx - bx_) < 3.5 and abs(cy - by_) < 3.5 for bx_, by_ in L["bolts"]) and b[3] - b[0] < 7: holes.append(s); continue
    inside = b[1] > -gi - e and b[4] < gi + e and b[0] > bx[0] - e and b[3] < L["xe"] + e and b[2] > zt - 20
    in_groove = b[2] > zt - P["groove_depth"] - e and (b[4] > gi - 0.5 or b[1] < -gi + 0.5) and b[2] > -depth + 0.5
    if inside and not in_groove: wet.append(s)
nt, xyz, _ = gmsh.model.mesh.getNodes(); X = {int(n): np.array(xyz[3*i:3*i+3]) for i, n in enumerate(nt)}
def trib(ss):
    """tributary area and area-weighted normal per node for surfaces ss (6-node tris: corners carry 1/3 each)"""
    A, N = {}, {}
    for s in ss:
        ty, _, en = gmsh.model.mesh.getElements(2, s)
        for t_, nn in zip(ty, en):
            k = 6 if t_ == 9 else 3
            for i in range(0, len(nn), k):
                c = [int(nn[i + j]) for j in range(3)]
                nv = 0.5 * np.cross(X[c[1]] - X[c[0]], X[c[2]] - X[c[0]]); a = np.linalg.norm(nv)
                for m in c: A[m] = A.get(m, 0) + a / 3; N[m] = N.get(m, 0) + nv / 3
    return A, N
et, etags, enodes = gmsh.model.mesh.getElements(3); k = list(et).index(11)
tets = [list(map(int, enodes[k][10*i:10*i+10])) for i in range(len(etags[k]))]
cent = np.mean([X[n] for t in tets[:2000] for n in t[:4]], axis=0)
Aw, Nw = trib(wet)
A_h, _ = trib(holes)
At, _ = trib(top)
x1, x2, y1, y2 = L["window"]
def outside_seal(p): return not (abs(p[1]) < go and p[0] > bx[0] + 8 and p[0] < L["xe"] - 0.01)  # crude ring: window bears outside groove
cl = P["window_clear"]  # OPEN_ISSUES #9 fix: the frame foot (outside its window pocket) carries the clamp load, not the window land
win_nodes = {n: a for n, a in At.items() if not (X[n][0] >= x1 - cl and y1 - cl <= X[n][1] <= y2 + cl)}  # top face already excludes channel and groove
Ab, _ = trib(bot)
gmsh.finalize()
F = {}
def add(n, v): F[n] = F.get(n, np.zeros(3)) + v
# pressure: force = q * area-weighted normal, pointing out of the fluid into the metal (gmsh normals may be either way:
# orient each node normal away from the cavity by checking it points into the solid via the block centroid side test)
for n, nv in Nw.items():
    a = np.linalg.norm(nv)
    if a == 0: continue
    u = nv / a
    # into-metal direction: cavity is above the floor / inside channel; flip so that u points away from cavity centreline
    cav = np.array([X[n][0], 0.0, zt - depth / 2]) if X[n][0] > bx[0] + 8 else np.array([X[n][0], 0.0, X[n][2]])
    if np.dot(u, X[n] - cav) < 0: u = -u
    add(n, q * a * u)
for (bxb, byb) in L["bolts"]:
    hn = {n: a for n, a in A_h.items() if abs(X[n][0] - bxb) < 4 and abs(X[n][1] - byb) < 4}
    tot = sum(hn.values())
    for n, a in hn.items(): add(n, np.array([0, 0, Fb * a / tot]))
tw = sum(win_nodes.values())
for n, a in win_nodes.items(): add(n, np.array([0, 0, -Fwin * a / tw]))
Fnet = sum(F.values())
out_dir = ROOT / "sim/fea" / T; out_dir.mkdir(parents=True, exist_ok=True); job = out_dir / f"blockframe_{int(pg)}"  # block_<p> = old clamp through the window
bn = sorted(Ab)
nA = min(bn, key=lambda n: np.linalg.norm(X[n][:2] - np.array(bx[:2])))
nB = min(bn, key=lambda n: np.linalg.norm(X[n][:2] - np.array([bx[3], bx[1]])))
with open(f"{job}.inp", "w") as f:
    f.write("*NODE\n" + "".join(f"{n},{X[n][0]:.6f},{X[n][1]:.6f},{X[n][2]:.6f}\n" for n in sorted(X)))
    perm = [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]
    f.write("*ELEMENT,TYPE=C3D10,ELSET=EALL\n" + "".join(f"{i+1}," + ",".join(str(t[j]) for j in perm) + "\n" for i, t in enumerate(tets)))
    f.write("*NSET,NSET=BOT\n" + "".join(f"{n},\n" for n in bn))
    f.write(f"*MATERIAL,NAME=AL6061\n*ELASTIC\n{E},{nu}\n*SOLID SECTION,ELSET=EALL,MATERIAL=AL6061\n")
    f.write("*BOUNDARY\nBOT,1,3\n*STEP\n*STATIC\n*CLOAD\n")
    for n, v in F.items():
        for i in range(3):
            if abs(v[i]) > 0: f.write(f"{n},{i+1},{v[i]:.6e}\n")
    f.write("*NODE FILE\nU,RF\n*EL FILE\nS\n*END STEP\n")
r = subprocess.run([str(CCX), "-i", job.name], cwd=out_dir, capture_output=True, text=True)
frd = pathlib.Path(f"{job}.frd").read_text().splitlines(); blocks, cur = {}, None
for line in frd:
    if line.startswith(" -4"): cur = line.split()[1]; blocks[cur] = {}
    elif line.startswith(" -1") and cur:
        blocks[cur][int(line[3:13])] = [float(line[13+12*i:25+12*i]) for i in range((len(line) - 13) // 12)]
    elif line.startswith(" -3"): cur = None
S = blocks["STRESS"]; U = blocks["DISP"]
def vm(s): xx, yy, zz, xy, yz, zx = s; return math.sqrt(0.5*((xx-yy)**2+(yy-zz)**2+(zz-xx)**2)+3*(xy*xy+yz*yz+zx*zx))
V = {n: vm(s) for n, s in S.items()}
nmax = max(V, key=V.get)
# location classification of the peak
pk = X[nmax]
near_hole = any(math.hypot(pk[0] - a, pk[1] - b) < 4 for a, b in L["bolts"])
Zn = np.array([X[n][2] for n in S]); Vn = np.array([V[n] for n in S])
sub = {f"vm_max_below_top_{d}mm_MPa": float(Vn[Zn < zt - d].max()) for d in (1, 2)}
res = dict(bearing_area_mm2=tw, bearing_stress_MPa=Fwin / tw, **sub, tier=T, p_psig=pg, q_MPa=q, nodes=len(X), tets=len(tets), h_mm=h, n_wet_faces=len(wet), n_hole_faces=len(holes),
           Fp_N=Fp, Fi_N=Fi, Fb_N=Fb, F_window_bearing_N=Fwin, F_net_applied_N=list(map(float, Fnet)),
           vm_max_MPa=V[nmax], vm_max_at_mm=list(map(float, pk)), vm_max_near_bolt_hole=near_hole,
           vm_max_away_from_holes_MPa=max(v for n, v in V.items() if not any(math.hypot(X[n][0]-a, X[n][1]-b) < 5 for a, b in L["bolts"])),
           u_max_mm=max(math.sqrt(sum(c*c for c in u[:3])) for u in U.values()), SF_yield=Sy / V[nmax], ccx_rc=r.returncode)
pathlib.Path(f"{job}.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res))
