"""Shared helpers: dark palette, VTU reader (points, cells, point data), triangulation."""
import sys, re, struct, pathlib
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
IMG = ROOT / "portfolio/img"; IMG.mkdir(parents=True, exist_ok=True)
BG, FG, MUTED, ACCENT, GRID = "#0b0f17", "#e8edf5", "#8b95a7", "#ff9f43", "#222a38"
SIZE_COL = {"S": "#4cc9f0", "M": "#ffb703", "L": "#f72585"}

def style():
    import matplotlib as mpl
    mpl.rcParams.update({"figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
        "text.color": FG, "axes.labelcolor": FG, "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.edgecolor": GRID, "grid.color": GRID, "font.family": "DejaVu Sans", "font.size": 11,
        "axes.titleweight": "bold", "figure.dpi": 100})

def save(fig, name, dpi=200):
    p = IMG / name
    fig.savefig(p, dpi=dpi, facecolor=BG)
    print(name, round(p.stat().st_size / 1e6, 2), "MB")

def read_vtu(path):
    b = pathlib.Path(path).read_bytes(); i = b.index(b'<AppendedData encoding="raw">'); base = b.index(b"_", i) + 1
    hdr = b[:i].decode("latin1"); out = {}
    dt = {"Float32": "<f4", "Int32": "<i4", "UInt8": "u1", "Int64": "<i8"}
    for m in re.finditer(r'<DataArray type="(\w+)" Name="(\w*)" NumberOfComponents= "(\d+)" offset="(\d+)"', hdr):
        t, name, nc, off = m.group(1), m.group(2) or "Points", int(m.group(3)), int(m.group(4))
        n = struct.unpack_from("<Q", b, base + off)[0]
        a = np.frombuffer(b, dtype=dt[t], count=n // np.dtype(dt[t]).itemsize, offset=base + off + 8)
        out[name] = a.reshape(-1, nc) if nc > 1 else a
    return out

def load_field(case):
    V = read_vtu(case); P = V["Points"]
    x, y = P[:, 0].astype(float), P[:, 1].astype(float)
    off, con = V["offsets"], V["connectivity"]
    start = np.r_[0, off[:-1]]
    tris = []
    for s, e in zip(start, off):
        c = con[s:e]
        if len(c) == 4: tris += [[c[0], c[1], c[2]], [c[0], c[2], c[3]]]
        elif len(c) == 3: tris.append(list(c))
    return x, y, np.array(tris), V

def geo(tier):
    import json
    s = (ROOT / "sim/app/geometry.js").read_text(); s = s[s.index("{"): s.rindex("}") + 1]
    g = json.loads(s)[tier]
    return np.array(g["x_mm"]) * 1e-3, np.array(g["y_mm"]) * 1e-3

def full_grid(case, nx=900, ny=360, xlim=None, ymax=None):
    """Interpolate to a regular grid, mirrored about the symmetry axis. Returns X,Y,M,U,Vv (NaN in solid)."""
    import matplotlib.tri as mtri
    x, y, t, V = load_field(case)
    tr = mtri.Triangulation(x, y, t)
    xl = xlim or (x.min(), x.max()); ym = ymax or y.max()
    gx = np.linspace(xl[0], xl[1], nx); gy = np.linspace(0, ym, ny // 2)
    X, Y = np.meshgrid(gx, gy)
    def f(a):
        return np.ma.filled(mtri.LinearTriInterpolator(tr, a)(X, Y), np.nan)
    M, U, W = f(V["Mach"]), f(V["Velocity"][:, 0]), f(V["Velocity"][:, 1])
    Xf = np.vstack([X[::-1], X[1:]]); Yf = np.vstack([-Y[::-1], Y[1:]])
    Mf = np.vstack([M[::-1], M[1:]]); Uf = np.vstack([U[::-1], U[1:]]); Wf = np.vstack([-W[::-1], W[1:]])
    return Xf, Yf, Mf, Uf, Wf

def wall_patch(ax, tier, ymax, color="#3a4357", edge="#aab4c8"):
    from matplotlib.patches import Polygon
    xw, yw = geo(tier)
    for s in (1, -1):
        pts = list(zip(xw, s * yw)) + [(xw[-1], s * ymax), (xw[0], s * ymax)]
        ax.add_patch(Polygon(pts, closed=True, fc=color, ec="none", zorder=4))
        ax.plot(xw, s * yw, color=edge, lw=1.2, zorder=5)
