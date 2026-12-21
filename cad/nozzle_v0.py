r"""Mach 1.7 planar C-D nozzle, v0 PLACEHOLDER geometry (throat size not yet set by air supply).
Run: %USERPROFILE%\.venvs\cad\Scripts\python.exe nozzle_v0.py  -> STEP/STL + PNG renders.
Coordinates: x = flow direction, y = across the slot (the 'height' that varies), z = depth (milled into top face, z=0)."""
import math, numpy as np, cadquery as cq
from pathlib import Path
OUT = Path(__file__).parent

# ---------------- parameters (mm) ----------------
M_e, g = 1.7, 1.4
h_t   = 4.0          # throat width (slot)  <- set from air supply later
depth = 4.0          # channel depth        -> A* = h_t*depth
h_in  = 20.0         # plenum width
L_blk, W_blk, H_blk = 90.0, 50.0, 25.0
x_ch0, x_conv0, x_t, x_e = 5.0, 45.0, 75.0, 90.0   # channel start, converge start, throat, exit
blend = 4.0          # parabolic throat-to-wedge blend length
taps_x = [60.0, 75.0, 79.5, 84.0, 88.5]

def area_ratio(M):
    return (1/M)*((2/(g+1))*(1+(g-1)/2*M*M))**((g+1)/(2*(g-1)))
AR = area_ratio(M_e)
h_e = AR*h_t
# diverging wall: parabola over `blend`, then straight line to exit, slope t (per half-wall)
dh = (h_e-h_t)/2
t = dh/(blend/2 + (x_e-x_t-blend))
k = t/(2*blend)

def half(x):
    if x <= x_conv0: return h_in/2
    if x <= x_t:
        s = (x-x_conv0)/(x_t-x_conv0)
        return h_t/2 + (h_in-h_t)/2*(1+math.cos(math.pi*s))/2
    u = x-x_t
    if u <= blend: return h_t/2 + k*u*u
    return h_t/2 + k*blend*blend + t*(u-blend)

xs = np.concatenate([np.linspace(x_ch0, x_conv0, 3), np.linspace(x_conv0, x_t, 40)[1:], np.linspace(x_t, x_e, 30)[1:]])
upper = [(x, half(x)) for x in xs]
outline = upper + [(x, -y) for x, y in reversed(upper)]

# ---------------- solids ----------------
block = cq.Workplane("XY").box(L_blk, W_blk, H_blk, centered=(False, True, False)).translate((0, 0, -H_blk))
channel = cq.Workplane("XY").polyline(outline).close().extrude(-depth)
block = block.cut(channel)
# inlet port from bottom into plenum (1/4 NPT tap drill ~11.1)
block = block.cut(cq.Workplane("XY").workplane(offset=-H_blk).center(20, 0).circle(11.1/2).extrude(H_blk-depth))
# static taps: 1.0 mm through floor, 1.6 mm counterbore from bottom for hypodermic tubes
for xt in taps_x:
    block = block.cut(cq.Workplane("XY").workplane(offset=-H_blk).center(xt, 0).circle(0.5).extrude(H_blk))
    block = block.cut(cq.Workplane("XY").workplane(offset=-H_blk).center(xt, 0).circle(0.8).extrude(H_blk-depth-3))
bolts = [(x, y) for x in (10, 30, 50, 70, 86) for y in (-18, 18)]
for bx, by in bolts:   # M5 tap drill 4.2, 12 deep
    block = block.cut(cq.Workplane("XY").center(bx, by).circle(2.1).extrude(-12))
cover = cq.Workplane("XY").box(L_blk, W_blk, 10, centered=(False, True, False))
for bx, by in bolts:
    cover = cover.cut(cq.Workplane("XY").center(bx, by).circle(2.75).extrude(10))

cq.exporters.export(block, str(OUT/"nozzle_block_v0.step"))
cq.exporters.export(cover, str(OUT/"cover_plate_v0.step"))
cq.exporters.export(block, str(OUT/"nozzle_block_v0.stl"), tolerance=0.02)
np.savetxt(OUT/"upper_wall_v0.csv", np.array(upper), delimiter=",", header="x_mm,y_mm (upper wall; lower = mirror)", comments="")

# ---------------- 1-D numbers ----------------
def M_from_AR(ar, sup):
    lo, hi = (1.0, 5.0) if sup else (1e-4, 1.0)
    for _ in range(80):
        mid = (lo+hi)/2
        f = area_ratio(mid)-ar
        if (f > 0) == sup: hi = mid
        else: lo = mid
    return (lo+hi)/2
p_ratio = lambda M: (1+(g-1)/2*M*M)**(-g/(g-1))
p0_design = 101.325/p_ratio(M_e)                    # kPa abs for perfectly expanded exit
mdot = 0.0404*p0_design*1e3*(h_t*depth*1e-6)/math.sqrt(293)
scfm = mdot/1.204*60/0.0283168
print(f"A/A* = {AR:.3f}, exit width = {h_e:.2f} mm, wedge half-angle = {math.degrees(math.atan(t)):.2f} deg")
print(f"design p0 = {p0_design:.0f} kPa abs = {(p0_design-101.325)/6.895:.0f} psig, mdot = {mdot*1000:.1f} g/s = {scfm:.0f} SCFM")
for xt in taps_x:
    h = 2*half(xt); M = M_from_AR(h/h_t, xt > x_t) if xt != x_t else 1.0
    print(f"tap x={xt:5.1f}  width={h:5.2f}  M={M:.2f}  p/p0={p_ratio(M):.3f}")

# ---------------- renders ----------------
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, trimesh
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
def mesh_of(wp, path):
    cq.exporters.export(wp, str(path), tolerance=0.05); return trimesh.load(str(path))
mb = trimesh.load(str(OUT/"nozzle_block_v0.stl"))
mc = mesh_of(cover.translate((0, 0, 22)), OUT/"_cover_tmp.stl")
fig = plt.figure(figsize=(11, 7)); ax = fig.add_subplot(projection="3d")
light = np.array([0.4, -0.5, 0.8]); light /= np.linalg.norm(light)
for m, base, alpha in ((mb, np.array([0.72, 0.75, 0.80]), 1.0), (mc, np.array([0.55, 0.75, 0.95]), 0.25)):
    shade = 0.45+0.55*np.clip(m.face_normals@light, 0, 1)
    pc = Poly3DCollection(m.vertices[m.faces], facecolors=np.c_[base*shade[:, None], np.full(len(shade), alpha)], edgecolor="none")
    ax.add_collection3d(pc)
ax.set_xlim(0, 90); ax.set_ylim(-45, 45); ax.set_zlim(-35, 40); ax.set_box_aspect((90, 90, 75))
ax.view_init(elev=32, azim=-58); ax.set_axis_off()
ax.set_title("Mach 1.7 planar nozzle v0 (placeholder size): 6061 block + cover plate (exploded, shown clear)")
fig.tight_layout(); fig.savefig(OUT/"render_iso_v0.png", dpi=150); plt.close(fig)
(OUT/"_cover_tmp.stl").unlink()

fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 7), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
X = np.linspace(x_ch0, x_e, 400); Y = np.array([half(x) for x in X])
a1.fill_between(X, Y, -Y, color="#cfe3f7"); a1.plot(X, Y, "k", X, -Y, "k")
for xt in taps_x: a1.plot(xt, 0, "ro"); a1.annotate(f"{xt:g}", (xt, -half(xt)-1.8), ha="center", fontsize=8, color="r")
a1.axvline(x_t, ls="--", c="gray"); a1.text(x_t, 11, "throat 4.0 mm", ha="center")
a1.text(x_e, 11, f"exit {h_e:.2f} mm", ha="right"); a1.text(x_ch0+2, 11, "plenum 20 mm (inlet from below)")
a1.set_ylabel("y [mm]"); a1.set_aspect("equal"); a1.set_title("Top view of milled channel (4 mm deep), red = static taps")
Ms = [M_from_AR(2*half(x)/h_t, x > x_t) if x != x_t else 1.0 for x in X]
a2.plot(X, [p_ratio(M) for M in Ms], label="p/p0 (isentropic, design)")
a2.plot(X, Ms, label="Mach"); a2.legend(); a2.set_xlabel("x [mm]"); a2.grid(alpha=.3)
fig.tight_layout(); fig.savefig(OUT/"render_profile_v0.png", dpi=150)
