"""Checks the six new-clamp block runs (blockframe_<p>): solver finished, results newer than the CAD,
bolt holes and wetted faces all found, support reaction balances the applied load, and where the peak stress sits.
Run: tools/venv-cfd python sim/fea/check_blockframe.py"""
import json, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
def reactions(frd):
    """sum of nodal forces on the fixed bottom face (lowest z)"""
    tot, cur, z, bot = [0.0, 0.0, 0.0], None, {}, None
    with open(frd) as f:
        for line in f:
            if line.startswith("    2C"): cur = "NODES"
            elif line.startswith(" -4"): cur = line.split()[1]
            elif line.startswith(" -3"): cur = None
            elif cur == "NODES" and line.startswith(" -1"): z[int(line[3:13])] = float(line[37:49])
            elif cur == "FORC" and line.startswith(" -1"):
                if bot is None: lo = min(z.values()); bot = {n for n, v in z.items() if v < lo + 1e-4}
                if int(line[3:13]) not in bot: continue
                for i in range(3): tot[i] += float(line[13+12*i:25+12*i])
    return tot
bad = 0
for T in "SML":
    step = ROOT / f"fusion/exports/{T}_base/nozzle_{T}_base.step"
    bolts = json.loads((ROOT / f"fusion/exports/{T}_base/build_report.json").read_text())["layout"]["bolts"]
    for p in (125, 250):
        j = ROOT / f"sim/fea/{T}/blockframe_{p}.json"; d = json.loads(j.read_text())
        # the support must push back with exactly minus the applied load
        R = reactions(j.with_suffix(".frd")); F = d["F_net_applied_N"]
        resid = math.dist(R, [-c for c in F]) / math.dist(F, (0, 0, 0))
        pk = d["vm_max_at_mm"]; hole = min(math.hypot(pk[0]-a, pk[1]-b) for a, b in bolts)
        ok = d["ccx_rc"] == 0 and j.stat().st_mtime > step.stat().st_mtime and d["n_hole_faces"] >= 10 and resid < 0.01
        bad += not ok
        print(f"{T} {p}: peak {d['vm_max_MPa']:.1f} MPa SF {d['SF_yield']:.2f} | 1 mm down {d['vm_max_below_top_1mm_MPa']:.1f} | "
              f"bearing {d['bearing_stress_MPa']:.1f} | peak at {[round(c, 1) for c in pk]}, {hole:.1f} mm from a bolt axis | "
              f"wet {d['n_wet_faces']} holes {d['n_hole_faces']} | applied {[round(c) for c in F]} support reaction {[round(c) for c in R]} | {'ok' if ok else 'CHECK'}")
print("all ok" if not bad else f"{bad} case(s) need a look")
