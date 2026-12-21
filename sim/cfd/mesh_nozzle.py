"""2D half-nozzle + plume structured quad mesh for SU2 (Gmsh API).
Usage: tools/venv-cfd/Scripts/python.exe sim/cfd/mesh_nozzle.py <tier> <scale> <out.su2>
scale = 1.0 base (fine) mesh, 0.7 coarse (cell counts x0.7 each way, same wall spacing).
Wall contour is the CAD wall from sim/app/geometry.js (half-width y(x), symmetric about y = 0).
Blocks: B1 inlet..throat, B2 throat..exit, B3 plume core (0..ye), B4 plume above the lip (ye..Ymax).
Markers: inlet, wall, lip (block exit face), sym, outlet (right), farfield (top).
"""
import sys, json, re, pathlib
import gmsh

ROOT = pathlib.Path(__file__).resolve().parents[2]


def load_geo(tier):
    s = (ROOT / "sim/app/geometry.js").read_text()
    s = s[s.index("{"): s.rindex("}") + 1]
    return json.loads(s)[tier]


def ratio(L, n_cells, h_first):
    """geometric ratio r so that n cells starting at h_first span length L"""
    lo, hi = 1.0 + 1e-9, 2.0
    for _ in range(200):
        r = 0.5 * (lo + hi)
        if h_first * (r ** n_cells - 1) / (r - 1) > L: hi = r
        else: lo = r
    return 0.5 * (lo + hi)


def build(tier, scale, out):
    G = load_geo(tier)
    x = [v * 1e-3 for v in G["x_mm"]]; y = [v * 1e-3 for v in G["y_mm"]]
    it = min(range(len(y)), key=lambda i: y[i])
    yt, ye, xe, x0, y0 = y[it], y[-1], x[-1], x[0], y[0]
    xt = x[it]
    Lp, Ymax = 60 * yt, 15 * yt           # plume length and height (S: 120 mm x 30 mm)
    hw, hl, hshear = 0.4e-6, 2e-6, 2e-6    # first cell: nozzle wall, lip face, shear-layer side
    Ny = max(20, round(80 * scale)); N1 = max(20, round(140 * scale)); N2 = max(20, round(110 * scale))
    N3 = max(20, round(200 * scale)); N4 = max(20, round(90 * scale))

    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add(f"nozzle_{tier}")
    geo = gmsh.model.geo
    P = lambda a, b: geo.addPoint(a, b, 0)
    # wall points
    wp = [P(x[i], y[i]) for i in range(len(x))]
    s_in, s_t, s_e, s_L = P(x0, 0), P(xt, 0), P(xe, 0), P(xe + Lp, 0)
    w_L, top_e, top_L = P(xe + Lp, ye), P(xe, Ymax), P(xe + Lp, Ymax)
    # curves (horizontal left->right, vertical bottom->top)
    wall1 = geo.addPolyline(wp[:it + 1]); wall2 = geo.addPolyline(wp[it:])
    sym1, sym2, sym3 = geo.addLine(s_in, s_t), geo.addLine(s_t, s_e), geo.addLine(s_e, s_L)
    inl, thr, ext, rgt = geo.addLine(s_in, wp[0]), geo.addLine(s_t, wp[it]), geo.addLine(s_e, wp[-1]), geo.addLine(s_L, w_L)
    shear, top = geo.addLine(wp[-1], w_L), geo.addLine(top_e, top_L)
    lip, rgt2 = geo.addLine(wp[-1], top_e), geo.addLine(w_L, top_L)
    loops = [[sym1, thr, -wall1, -inl], [sym2, ext, -wall2, -thr], [sym3, rgt, -shear, -ext], [shear, rgt2, -top, -lip]]
    surfs = [geo.addPlaneSurface([geo.addCurveLoop(l)]) for l in loops]
    geo.synchronize()
    T = gmsh.model.mesh.setTransfiniteCurve
    # wall-normal lines: shrink toward the wall (top end) -> Progression 1/r
    for c, L, h in [(inl, y0, 20 * hw), (thr, yt, hw), (ext, ye, hw), (rgt, ye, 10 * hshear)]:
        T(c, Ny + 1, "Progression", 1 / ratio(L, Ny, h))
    # streamwise: converger shrinks toward throat, diverger uniform, plume grows
    hd = (xe - xt) / N2
    r1 = ratio(xt - x0, N1, hd)
    for c in (sym1, wall1): T(c, N1 + 1, "Progression", 1 / r1)
    for c in (sym2, wall2): T(c, N2 + 1)
    r3 = ratio(Lp, N3, hd)
    for c in (sym3, shear, top): T(c, N3 + 1, "Progression", r3)
    r4 = ratio(Ymax - ye, N4, hl)
    for c in (lip, rgt2): T(c, N4 + 1, "Progression", r4)
    for s in surfs:
        gmsh.model.mesh.setTransfiniteSurface(s); gmsh.model.mesh.setRecombine(2, s)
    for name, cs in [("inlet", [inl]), ("wall", [wall1, wall2]), ("lip", [lip]), ("sym", [sym1, sym2, sym3]),
                     ("outlet", [rgt, rgt2]), ("farfield", [top])]:
        gmsh.model.setPhysicalName(1, gmsh.model.addPhysicalGroup(1, cs), name)
    gmsh.model.setPhysicalName(2, gmsh.model.addPhysicalGroup(2, surfs), "fluid")
    gmsh.model.mesh.generate(2)
    n_el = sum(len(t) for t in gmsh.model.mesh.getElements(2)[1])
    gmsh.write(str(out))
    gmsh.finalize()
    info = dict(tier=tier, scale=scale, cells=n_el, yt=yt, ye=ye, xe=xe, x0=x0, xt=xt, Lp=Lp, Ymax=Ymax, hw=hw)
    pathlib.Path(str(out) + ".json").write_text(json.dumps(info, indent=1))
    return info


if __name__ == "__main__":
    print(build(sys.argv[1], float(sys.argv[2]), pathlib.Path(sys.argv[3])))
