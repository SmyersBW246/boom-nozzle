"""Animated GIF: tracer particles advected through the steady Mach field (L, 100 psig)."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image, ImageDraw
tier, case = "L", "rans_p100_fine"; YM = 0.032
X, Y, M, U, W = full_grid(ROOT / "sim/cfd" / tier / case / "flow.vtu", 800, 240, ymax=YM)
gx, gy = X[0], Y[:, 0]; nx, ny = len(gx), len(gy)
Mn = np.nan_to_num(M, nan=0.0)
rgb = (plt.get_cmap("inferno")(np.clip(Mn / 2.4, 0, 1))[::-1, :, :3] * 255).astype(np.uint8)  # flip: row0 = top
bg = Image.fromarray(rgb).resize((nx, ny))
# solid wall shading
d = ImageDraw.Draw(bg); xw, yw = geo(tier)
sx = lambda x: (x - gx[0]) / (gx[-1] - gx[0]) * (nx - 1); sy = lambda y: (YM - y) / (2 * YM) * (ny - 1)
for s in (1, -1):
    pts = [(sx(a), sy(s * b)) for a, b in zip(xw, yw)] + [(sx(xw[-1]), sy(s * YM)), (sx(xw[0]), sy(s * YM))]
    d.polygon(pts, fill=(58, 67, 87))
bg = bg.convert("RGB"); base = bg.copy()
Ui = lambda x, y: np.nan_to_num(np.interp(x, gx, U[np.abs(gy - y).argmin()]), nan=0.0), None
def vel(px, py):
    ix = np.clip(((px - gx[0]) / (gx[-1] - gx[0]) * (nx - 1)).astype(int), 0, nx - 1)
    iy = np.clip(((py + YM) / (2 * YM) * (ny - 1)).astype(int), 0, ny - 1)
    u, v = np.nan_to_num(U[iy, ix]), np.nan_to_num(W[iy, ix]); sp = np.hypot(u, v) + 1e-6
    k = (sp / 500.0) ** 0.4 * 500.0 / sp   # visual speed compression so slow plenum flow is visible
    return u * k, v * k
rng = np.random.RandomState(1); N = 320
px = rng.uniform(gx[0], gx[0] + 0.15, N); py = rng.uniform(-0.8 * yw[0], 0.8 * yw[0], N)
T = 0.0; frames = []; dt = 1.0e-5
for f in range(70):
    for _ in range(6):
        u, v = vel(px, py); px += u * dt / 6 * 1.0; py += v * dt / 6 * 1.0
        ix_ = np.clip(((px - gx[0]) / (gx[-1] - gx[0]) * (nx - 1)).astype(int), 0, nx - 1); iy_ = np.clip(((py + YM) / (2 * YM) * (ny - 1)).astype(int), 0, ny - 1)
        dead = (px > gx[-1]) | (np.abs(py) > YM * 0.98) | np.isnan(M[iy_, ix_])
        k = dead.sum()
        if k: px[dead] = gx[0] + rng.uniform(0, 2e-3, k); py[dead] = rng.uniform(-0.8 * yw[0], 0.8 * yw[0], k)
    if f < 0: continue
    im = base.copy(); dr = ImageDraw.Draw(im)
    for a, b in zip(px, py):
        x, y = sx(a), sy(b); dr.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill=(190, 235, 255))
    frames.append(im.convert("P", palette=Image.ADAPTIVE, colors=96))
frames[0].save(IMG / "jet_particles_L.gif", save_all=True, append_images=frames[1:], duration=60, loop=0, optimize=True)
print("gif", round((IMG / "jet_particles_L.gif").stat().st_size / 1e6, 2), "MB")
