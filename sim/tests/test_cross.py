"""Cross-check physics.js against an independent Python implementation and design_calc_out.json.
Run: python -m pytest sim/tests/test_cross.py   (or python sim/tests/test_cross.py)
"""
import json, math, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
g = 1.4

def AR(M):
    return 1 / M * (2 / (g + 1) * (1 + (g - 1) / 2 * M * M)) ** ((g + 1) / (2 * (g - 1)))

def M_sup(eps):
    a, b = 1.0000001, 5.0
    for _ in range(200):
        m = (a + b) / 2
        a, b = (m, b) if AR(m) < eps else (a, m)
    return (a + b) / 2

def js(tier, p0):
    code = ("const N=require('./sim/app/physics.js'),G=require('./sim/app/geometry.js');"
            f"const R=N.solve(G['{tier}'],{{p0_psig:{p0},T0:293.15,pa_psia:14.696,material:'acrylic'}});"
            "console.log(JSON.stringify({Me:R.perf.Me,mdot:R.perf.mdot_gps,F:R.perf.thrust,reg:R.regime}))")
    return json.loads(subprocess.check_output(["node", "-e", code], cwd=ROOT, text=True))

def test_against_design_calc():
    d = json.loads((ROOT / "design" / "design_calc_out.json").read_text())
    for tier in "SML":
        for op in d[tier]["flow"].values():
            r = js(tier, op["p0_psig"])
            if "mdot_gps" in op:
                assert abs(r["mdot"] / op["mdot_gps"] - 1) < 0.005, (tier, op)
            if "thrust_N" in op:
                assert abs(r["F"] / op["thrust_N"] - 1) < 0.005, (tier, op)

def test_design_point_independent():
    geo = json.loads(subprocess.check_output(["node", "-e",
        "const G=require('./sim/app/geometry.js');console.log(JSON.stringify({S:G.S.A_ratio_cad,M:G.M.A_ratio_cad,L:G.L.A_ratio_cad}))"], cwd=ROOT, text=True))
    for tier, eps in geo.items():
        Me = M_sup(eps)
        p0 = 14.696 * (1 + 0.2 * Me * Me) ** 3.5 - 14.696
        r = js(tier, p0)
        assert r["reg"] == "design"
        # the sim takes eps from the sampled wall (exit width / throat width); for S that is 1.33760 vs
        # the CAD report A_ratio 1.33726, so agreement is held to 3 s.f. on Me (S5b criterion)
        assert abs(r["Me"] - Me) < 5e-4

if __name__ == "__main__":
    test_against_design_calc(); test_design_point_independent(); print("test_cross: 2 passed")
