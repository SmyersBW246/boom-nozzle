"""3-D toolpath plot from cam/<T>/*.nc (inch G-code). Cutting moves coloured by operation, rapids faint. Usage: toolpaths.py [S|M|L]"""
import sys, re, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Line3DCollection
style()
T = sys.argv[1] if len(sys.argv) > 1 else "L"
W = re.compile(r"([A-Z])(-?\d*\.?\d+)")
def parse(f):
    pos = np.zeros(3); mode = 0; plane = 17; seg = []; names = {}; cur = None; rapid = []
    for line in open(f):
        s = line.strip()
        m = re.match(r"\(T(\d+) D=([\d.]+).*- (.*)\)", s)
        if m: names[int(m.group(1))] = f"T{m.group(1)} {m.group(3)} D{m.group(2)}\""; continue
        s = re.sub(r"\(.*?\)", "", s); s = re.sub(r"^N\d+\s*", "", s)
        if not s or s[0] in "%O": continue
        w = {}
        gs = []
        for k, v in W.findall(s):
            if k == "G": gs.append(int(float(v)))
            else: w[k] = float(v)
        if "T" in w and "M" in w and w["M"] == 6: cur = int(w["T"])
        elif "T" in w and cur is None: cur = int(w["T"])
        for g in gs:
            if g in (0, 1, 2, 3): mode = g
            if g in (17, 18, 19): plane = g
            if g == 53: mode = -1
        if 53 in gs or not any(k in w for k in "XYZ"): continue
        new = pos.copy()
        for i, k in enumerate("XYZ"):
            if k in w: new[i] = w[k]
        if mode in (2, 3) and plane in (17, 18):
            a, b = (0, 1) if plane == 17 else (0, 2); ia, ib = ("I", "J") if plane == 17 else ("I", "K")
            c = np.array([pos[a] + w.get(ia, 0), pos[b] + w.get(ib, 0)]); r = np.hypot(*(np.array([pos[a], pos[b]]) - c))
            a0 = np.arctan2(pos[b] - c[1], pos[a] - c[0]); a1 = np.arctan2(new[b] - c[1], new[a] - c[0])
            d = a1 - a0
            if mode == 2 and d >= 0: d -= 2 * np.pi
            if mode == 3 and d <= 0: d += 2 * np.pi
            n = max(2, int(abs(d) * r / 0.03) + 2); t = np.linspace(0, 1, n)
            P = np.zeros((n, 3)); P[:, a] = c[0] + r * np.cos(a0 + d * t); P[:, b] = c[1] + r * np.sin(a0 + d * t)
            o = 3 - a - b; P[:, o] = pos[o] + (new[o] - pos[o]) * t
        else: P = np.array([pos, new])
        for p, q in zip(P[:-1], P[1:]): (rapid if mode == 0 else seg).append((p, q, cur))
        pos = new
    return seg, rapid, names
files = sorted((ROOT / f"cam/{T}").glob("*.nc"))
cuts, rap = [], []; names = {}
for f in files:
    s, r, n = parse(f); cuts += [(p, q, c, f.stem) for p, q, c in s]; rap += r; names.update(n)
print(T, len(cuts), "cut segs", len(rap), "rapids")
P = np.array([[c[0], c[1]] for c in cuts]); ops = [(c[3], c[2]) for c in cuts]
keys = sorted(set(ops)); pal = plt.get_cmap("turbo")(np.linspace(0.08, 0.95, len(keys)))
ci = {k: pal[i] for i, k in enumerate(keys)}
fig = plt.figure(figsize=(12, 8)); ax = fig.add_axes([0, -0.02, 1, 0.95], projection="3d"); ax.set_facecolor(BG)
RP = np.array([[r[0], r[1]] for r in rap if abs(r[1][2] - r[0][2]) > 0 or True])
RP = RP[np.random.RandomState(0).permutation(len(RP))[:6000]]
ax.add_collection3d(Line3DCollection(RP, colors=(0.55, 0.6, 0.7, 0.18), linewidths=0.4))
step = max(1, len(P) // 90000)
ax.add_collection3d(Line3DCollection(P[::step], colors=[ci[o] for o in ops[::step]], linewidths=0.35, alpha=0.9))
lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0)
# stock outline from block json
import json; st = json.load(open(ROOT / f"cam/{T}/nozzle_block_{T}.json"))["stock"]
x0, y0 = lo[0], lo[1]
bx = np.array([[0, 0], [st["x"], 0], [st["x"], st["y"]], [0, st["y"]], [0, 0]])
for z in (0, -st["z"]):
    ax.plot(bx[:, 0], bx[:, 1], z, color=ACCENT, lw=1.0, alpha=0.8)
for i in range(4): ax.plot([bx[i, 0]] * 2, [bx[i, 1]] * 2, [0, -st["z"]], color=ACCENT, lw=0.8, alpha=0.6)
mn = np.array([-0.3, -0.3, -st["z"]-0.2]); mx = np.array([st["x"]+0.3, st["y"]+0.3, 0.4]); c = (mn + mx) / 2; r = (mx - mn).max() / 2 * 0.9
ax.set_xlim(c[0]-r, c[0]+r); ax.set_ylim(c[1]-r, c[1]+r); ax.set_zlim(c[2]-r, c[2]+r); ax.set_box_aspect((1, 1, 1))
ax.view_init(elev=32, azim=-62); ax.set_axis_off()
labs = {}
for (prog, t) in keys: labs[(prog, t)] = f"{prog}  {names.get(t, 'T%s' % t)}"
from matplotlib.lines import Line2D
h = [Line2D([0], [0], color=ci[k], lw=2.5) for k in keys]
fig.legend(h, [labs[k] for k in keys], loc="lower left", frameon=False, fontsize=8, labelcolor=MUTED, ncol=2, bbox_to_anchor=(0.03, 0.02))
fig.text(0.04, 0.945, f"CNC toolpaths: nozzle {T}", fontsize=20, fontweight="bold")
fig.text(0.04, 0.905, f"{len(cuts):,} cutting moves from {len(files)} G-code programs, coloured by operation; rapids faint; orange = {st['x']} x {st['y']} x {st['z']} in stock (inches)", fontsize=10.5, color=MUTED)
save(fig, f"toolpaths_{T}.png", dpi=170)
