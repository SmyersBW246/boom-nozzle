"""S6 cover-plate FEA in CalculiX (ccx 2.23).  Run: tools/venv-cfd python sim/fea/cover_ccx.py S 125 [h_mm]
Model: cast acrylic window (block) from build_report layout.
Load: uniform gauge pressure on the bottom face inside the O-ring (equivalent rectangle: seal width x seal_area/seal width,
centred on the channel/plenum footprint).  Support: frame overlap strip on the top face, u_z = 0 (frictionless, no
uplift modelled), plus minimal in-plane constraints (3-2-1).  C3D10 tets.  Output: max principal / von Mises stress,
centre deflection, written to sim/fea/<T>/cover_<p>.json."""
import sys, json, math, pathlib, subprocess
import gmsh
ROOT = pathlib.Path(__file__).resolve().parents[2]
CCX = ROOT / "tools/FreeCAD/FreeCAD_26.3-Windows-x86_64/bin/ccx.exe"
T, pg = sys.argv[1], float(sys.argv[2]); h = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5
rep = json.loads((ROOT / f"fusion/exports/{T}_base/build_report.json").read_text())
L, P = rep["layout"], rep["params"]
geo = json.loads((ROOT / "design/design_calc_out.json").read_text()) if False else None
x1, x2, y1, y2 = L["window"]; t = P["window_t"]
strip = P["frame_over"] - P["window_clear"]            # frame lip bearing on window top, mm
ws = 2 * L["groove_inner_half"]                          # seal width (y), mm
area = {"S": 2405.0962430956806}.get(T)
if area is None: area = json.loads((ROOT / "sim/app/geometry.js").read_text().split("=", 1)[1].split(";\nif")[0])[T]["seal_area_mm2"]
ls = area / ws                                           # equivalent seal length (x), mm
xc = 0.5 * (x1 + x2)
lx1, lx2 = xc - ls / 2, xc + ls / 2
E, nu, S_ult = 2758.0, 0.37, 69.0                        # MPa (R4); nu typical PMMA
q = pg * 0.00689476                                      # MPa

gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
o = gmsh.model.occ
box = o.addBox(x1, y1, 0, x2 - x1, y2 - y1, t)
ld = o.addRectangle(lx1, -ws / 2, 0, ls, ws)
top = o.addRectangle(x1 + strip, y1 + strip, t, x2 - x1 - 2 * strip, y2 - y1 - 2 * strip)
o.fragment([(3, box)], [(2, ld), (2, top)]); o.synchronize()
gmsh.option.setNumber("Mesh.MeshSizeMax", h); gmsh.option.setNumber("Mesh.ElementOrder", 2)
gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)
gmsh.model.mesh.generate(3)
eps = 1e-6
def surfs(cond):
    out = []
    for d, s in gmsh.model.getEntities(2):
        bb = gmsh.model.getBoundingBox(d, s)
        if cond(bb): out.append(s)
    return out
load_s = surfs(lambda b: abs(b[2]) < eps and abs(b[5]) < eps and b[0] > lx1 - eps and b[3] < lx2 + eps and b[1] > -ws/2 - eps and b[4] < ws/2 + eps)
top_all = surfs(lambda b: abs(b[2] - t) < eps and abs(b[5] - t) < eps)
inner_top = surfs(lambda b: abs(b[2] - t) < eps and abs(b[5] - t) < eps and b[0] > x1 + strip - eps and b[3] < x2 - strip + eps and b[1] > y1 + strip - eps and b[4] < y2 - strip + eps)
sup_s = [s for s in top_all if s not in inner_top]
nt, xyz, _ = gmsh.model.mesh.getNodes(); X = {int(n): xyz[3*i:3*i+3] for i, n in enumerate(nt)}
et, etags, enodes = gmsh.model.mesh.getElements(3)
k = list(et).index(11)                                   # 10-node tet
tets = [list(map(int, enodes[k][10*i:10*i+10])) for i in range(len(etags[k]))]
def surf_nodes(ss):
    out = set()
    for s in ss:
        n, _, _ = gmsh.model.mesh.getNodes(2, s, includeBoundary=True); out |= set(map(int, n))
    return out
LN, SN = surf_nodes(load_s), surf_nodes(sup_s)
gmsh.finalize()
# ccx C3D10 face definitions (corner nodes): F1 1-2-3, F2 1-4-2, F3 2-4-3, F4 3-4-1
FACES = [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)]
dl = [(e + 1, f + 1) for e, tt in enumerate(tets) for f, c in enumerate(FACES) if all(tt[i] in LN for i in c)]
out_dir = ROOT / "sim/fea" / T; out_dir.mkdir(parents=True, exist_ok=True)
job = out_dir / f"cover_{int(pg)}"
# 3-2-1: node nearest (x1,y1,t) fix x,y; nearest (x2,y1,t) fix y
def near(p): return min(SN, key=lambda n: sum((X[n][i] - p[i]) ** 2 for i in range(3)))
nA, nB = near((x1, y1, t)), near((x2, y1, t))
nC = min(X, key=lambda n: (X[n][0] - xc) ** 2 + X[n][1] ** 2 + X[n][2] ** 2)   # bottom centre
with open(f"{job}.inp", "w") as f:
    f.write("*NODE\n" + "".join(f"{n},{X[n][0]:.6f},{X[n][1]:.6f},{X[n][2]:.6f}\n" for n in sorted(X)))
    f.write("*ELEMENT,TYPE=C3D10,ELSET=EALL\n")
    perm = [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]                # gmsh -> ccx edge-node order
    f.write("".join(f"{i+1}," + ",".join(str(tt[j]) for j in perm) + "\n" for i, tt in enumerate(tets)))
    f.write("*NSET,NSET=SUP\n" + "".join(f"{n},\n" for n in sorted(SN)))
    f.write(f"*NSET,NSET=NC\n{nC},\n")
    f.write("*MATERIAL,NAME=PMMA\n*ELASTIC\n%g,%g\n*SOLID SECTION,ELSET=EALL,MATERIAL=PMMA\n" % (E, nu))
    f.write(f"*BOUNDARY\nSUP,3,3\n{nA},1,2\n{nB},2,2\n*STEP\n*STATIC\n*DLOAD\n")
    f.write("".join(f"{e},P{fc},{q:.6f}\n" for e, fc in dl))
    f.write("*NODE FILE\nU\n*EL FILE\nS\n*NODE PRINT,NSET=NC\nU\n*END STEP\n")
r = subprocess.run([str(CCX), "-i", job.name], cwd=out_dir, capture_output=True, text=True)
# parse .frd nodal stresses (extrapolated) and displacement
frd = pathlib.Path(f"{job}.frd").read_text().splitlines()
blocks, cur = {}, None
for line in frd:
    if line.startswith(" -4"): cur = line.split()[1]; blocks[cur] = {}
    elif line.startswith(" -1") and cur:
        n = int(line[3:13]); v = [float(line[13+12*i:25+12*i]) for i in range((len(line) - 13) // 12)]
        blocks[cur][n] = v
    elif line.startswith(" -3"): cur = None
S, U = blocks["STRESS"], blocks["DISP"]
def vm(s): xx, yy, zz, xy, yz, zx = s; return math.sqrt(0.5*((xx-yy)**2+(yy-zz)**2+(zz-xx)**2)+3*(xy*xy+yz*yz+zx*zx))
def p1(s):
    import numpy as np
    xx, yy, zz, xy, yz, zx = s; return max(np.linalg.eigvalsh([[xx, xy, zx], [xy, yy, yz], [zx, yz, zz]]))
smax = max(p1(s) for s in S.values()); vmax = max(vm(s) for s in S.values())
# bulk stress (excluding nodes on the support-strip edge, where the u_z=0 edge gives a local singularity)
inner = [n for n in S if x1 + strip + 2 < X[n][0] < x2 - strip - 2 and y1 + strip + 2 < X[n][1] < y2 - strip - 2]
s_in = max(p1(S[n]) for n in inner)
wc = max(abs(U[n][2]) for n in U if abs(X[n][2]) < 1e-9 and abs(X[n][0]-xc) < 3 and abs(X[n][1]) < 3)
b = ws; roark = 0.75 * q * b * b / t / t
res = dict(tier=T, p_psig=pg, q_MPa=q, nodes=len(X), tets=len(tets), h_mm=h, loaded_faces=len(dl),
           load_rect_mm=[ls, ws], support_strip_mm=strip, E_MPa=E, nu=nu,
           sigma1_max_MPa=smax, sigma1_field_MPa=s_in, vm_max_MPa=vmax, w_centre_mm=wc,
           roark_SS_MPa=roark, k_plate=s_in / roark, SF_ult=S_ult / s_in, ccx_rc=r.returncode,
           check_load_N=sum(1 for _ in dl) and q * area)
pathlib.Path(f"{job}.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res))
