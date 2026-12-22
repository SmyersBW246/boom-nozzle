"""Stock-removal check: play each posted program on a height map and compare the result with the CAD model.
Catches what Fusion's "ok" does not: wrong side up, floors left high, gouges, rapids through material.
Usage: <cad venv python> cam/check_cut_shape.py S [M L]
Limits: 3-axis height map (grid GRID in), no holders, clamps or tool deflection; drilled holes are masked, not checked."""
import re, sys, os, math, json
import numpy as np
from scipy import ndimage
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(HERE, "..", "fusion", "exports")
GRID, MARGIN, TOL = 0.01, 0.125, 0.004          # in

def load(path):
    """[(op, tool dia, is_drill, rapid, pts Nx3)]"""
    dia, op, tool, g, plane, canned, F = {}, None, None, 0, 17, False, 0
    pos, out, holes = np.array([0., 0., 9.]), [], []
    for line in open(path):
        m = re.match(r"\(T(\d+) D=([\d.]+)", line)
        if m: dia[int(m[1])] = float(m[2])
        m = re.match(r"\((\d+ .*)\)", line.strip())
        if m: op = m[1]
        c = re.sub(r"\(.*?\)", "", line)
        m = re.search(r"T(\d+) M0?6", c)
        if m: tool = int(m[1])
        if "G53" in c or "G28" in c:
            pos = np.array([pos[0], pos[1], 9.]); g = 0; continue
        for v in re.findall(r"G(\d+)", c):
            v = int(v)
            if v in (0, 1, 2, 3): g = v
            elif v in (17, 18, 19): plane = v
            elif v == 80: canned = False
            elif v in (73, 81, 82, 83, 84): canned = True
        w = {k: float(v) for k, v in re.findall(r"([XYZIJKF])(-?\d*\.?\d+)", c)}
        F = w.get("F", F)
        if not any(k in w for k in "XYZIJK"): continue
        if canned:
            pos = np.array([w.get("X", pos[0]), w.get("Y", pos[1]), pos[2]]); holes.append((pos[0], pos[1], dia[tool])); continue
        new = np.array([w.get(k, pos[i]) for i, k in enumerate("XYZ")])
        if g in (2, 3):
            a, b, h = {17: (0, 1, 2), 18: (2, 0, 1), 19: (1, 2, 0)}[plane]
            ce = pos + np.array([w.get(k, 0.) for k in "IJK"])
            r = math.hypot(pos[a] - ce[a], pos[b] - ce[b])
            t0 = math.atan2(pos[b] - ce[b], pos[a] - ce[a]); t1 = math.atan2(new[b] - ce[b], new[a] - ce[a])
            sw = (t1 - t0) % (2 * math.pi) if g == 3 else -((t0 - t1) % (2 * math.pi))
            if abs(sw) < 1e-6: sw = 2 * math.pi * (1 if g == 3 else -1)
            n = max(2, int(abs(sw) * r / GRID) + 2); t = np.linspace(0, 1, n)
            P = np.zeros((n, 3)); P[:, a] = ce[a] + r * np.cos(t0 + sw * t); P[:, b] = ce[b] + r * np.sin(t0 + sw * t)
            P[:, h] = pos[h] + (new[h] - pos[h]) * t; P[-1] = new
        else:
            n = max(2, int(np.linalg.norm((new - pos)[:2]) / GRID) + 2); P = pos + (new - pos) * np.linspace(0, 1, n)[:, None]
        out.append((op, dia[tool], any(k in op for k in ("drill", "spot", "tap ")), g == 0 or F >= 499, P)); pos = new
    return out, holes

def target(solid, up, thick_in):
    """Height of the model seen from the spindle on the program's XY grid, 0.05 in below stock top."""
    bb = solid.BoundingBox(); v, tri = solid.tessellate(0.01, 0.05)
    V = np.array([p.toTuple() for p in v])
    x = (V[:, 0] - bb.xmin) / 25.4 + MARGIN
    y = ((V[:, 1] - bb.ymin) if up else (bb.ymax - V[:, 1])) / 25.4 + MARGIN
    z = ((V[:, 2] - bb.zmax) if up else (bb.zmin - V[:, 2])) / 25.4
    nx, ny = (int(round(((d) / 25.4 + 2 * MARGIN) / GRID)) + 1 for d in (bb.xlen, bb.ylen))
    H = np.full((nx, ny), -9.0)
    for a, b, c in tri:
        X, Y, Z = x[[a, b, c]], y[[a, b, c]], z[[a, b, c]]
        D = (Y[1] - Y[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Y[0] - Y[2])
        if abs(D) < 1e-9: continue
        i0, i1 = max(0, math.ceil(X.min() / GRID)), min(nx - 1, int(X.max() / GRID)); j0, j1 = max(0, math.ceil(Y.min() / GRID)), min(ny - 1, int(Y.max() / GRID))
        if i1 < i0 or j1 < j0: continue
        gx, gy = np.meshgrid(np.arange(i0, i1 + 1) * GRID, np.arange(j0, j1 + 1) * GRID, indexing="ij")
        l0 = ((Y[1] - Y[2]) * (gx - X[2]) + (X[2] - X[1]) * (gy - Y[2])) / D; l1 = ((Y[2] - Y[0]) * (gx - X[2]) + (X[0] - X[2]) * (gy - Y[2])) / D
        q = (l0 >= -1e-6) & (l1 >= -1e-6) & (l0 + l1 <= 1 + 1e-6)
        S = H[i0:i1 + 1, j0:j1 + 1]; S[q] = np.maximum(S[q], (l0 * Z[0] + l1 * Z[1] + (1 - l0 - l1) * Z[2])[q])
    return H

def play(mv, shape):
    nx, ny = shape; H = np.zeros(shape); hits = {}
    disc = {}
    for op, d, drill, rapid, P in mv:
        if drill: continue
        R = d / 2; k = int(R / GRID) + 1
        for x, y, z in P:
            if z >= 0: continue
            i, j = int(round(x / GRID)), int(round(y / GRID))
            a0, a1, b0, b1 = max(0, i - k), min(nx, i + k + 1), max(0, j - k), min(ny, j + k + 1)
            if a0 >= a1 or b0 >= b1: continue
            gx = np.arange(a0, a1) * GRID - x; gy = np.arange(b0, b1) * GRID - y
            m = gx[:, None] ** 2 + gy[None] ** 2 <= (R - 1e-4) ** 2
            S = H[a0:a1, b0:b1]
            if rapid and (S[m] > z + 0.002).any():
                hits[op] = max(hits.get(op, 0), float((S[m] - z).max()))
            S[m] = np.minimum(S[m], z)
    return H, hits

def compare(name, H, T, holes, top, bottom):
    T = T + top; T = np.where(T < bottom, bottom, T); H = np.maximum(H, bottom)
    nx, ny = T.shape; gx, gy = np.meshgrid(np.arange(nx) * GRID, np.arange(ny) * GRID, indexing="ij")
    ok = np.ones_like(T, bool)
    for hx, hy, hd in holes: ok &= (gx - hx) ** 2 + (gy - hy) ** 2 > (hd / 2 + 0.03) ** 2
    # a wall cell can round either way: compare with the local min/max of the model one cell around
    hi, lo = ndimage.maximum_filter(T, 3), ndimage.minimum_filter(T, 3)
    left, cut = np.where(ok, H - hi, 0), np.where(ok, lo - H, 0)
    bad = 0
    for what, D in (("LEFT HIGH", left), ("GOUGE", cut)):
        lab, n = ndimage.label(D > TOL)
        for q, sl in enumerate(ndimage.find_objects(lab)):
            c = lab[sl] == q + 1
            if c.sum() < 6: continue
            bad += 1
            if bad <= 8: print(f"   {what}: {c.sum() * GRID ** 2:.3f} in2, up to {D[sl][c].max():.3f} in, X {sl[0].start * GRID:.2f}..{sl[0].stop * GRID:.2f} Y {sl[1].start * GRID:.2f}..{sl[1].stop * GRID:.2f}")
    return bad

if __name__ == "__main__":
    fails = 0
    exp = os.environ.get("CAM_DIR", HERE)
    for t in sys.argv[1:] or ["S"]:
        base = 1001 + 10 * "SML".index(t)
        sol = cq.importers.importStep(os.path.join(EXP, f"{t}_base", f"nozzle_{t}_base.step")).solids().vals()
        zc = lambda s: s.BoundingBox()
        blk = min(sol, key=lambda s: zc(s).zmin); rest = [s for s in sol if s is not blk and abs(zc(s).zmin) < 0.01 and zc(s).xlen > 40]
        frm, win = max(rest, key=lambda s: zc(s).zmax), min(rest, key=lambda s: zc(s).zmax)
        for name, s, up, prog, top in (("block top", blk, True, base, -0.05), ("frame underside", frm, False, base + 2, -0.05), ("window", win, True, base + 4, 0.0)):
            mv, holes = load(os.path.join(exp, t, f"{prog}.nc"))
            T = target(s, up, 0); H, hits = play(mv, T.shape)
            print(f"{t} {name} O{prog}: {sum(len(m[4]) for m in mv)} points, {len({h[:2] for h in holes})} hole positions")
            b = compare(name, H, T, holes, top, top - zc(s).zlen / 25.4)
            for op, d in hits.items(): print(f"   RAPID THROUGH MATERIAL in '{op}': {d:.3f} in deep")
            print("   " + ("matches the model" if not b and not hits else f"{b} bad areas, {len(hits)} ops with rapid contact")); fails += bool(b or hits)
    sys.exit(fails > 0)
