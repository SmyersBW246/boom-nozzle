"""S4: write CAM Tutor part JSONs per tier from build_report.json and run the planner (shop bucknell_pdl).
Plans go to cam/<T>/<part>_plan.md (cam-tutor/ is read-only for this project). Run: python cam/make_parts.py"""
import json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent / "fusion" / "exports"
CT = HERE.parent.parent / "cam-tutor"
os.environ["CAMTUTOR_SHOP"] = "bucknell_pdl"
sys.path.insert(0, str(CT))
from camtutor.library import Library, load_part          # noqa: E402
from camtutor.planner import Planner                      # noqa: E402
from camtutor.explain import plan_markdown                # noqa: E402

IN = 25.4
r3 = lambda mm: round(mm / IN, 4)
NPT = {"1/4 NPT": 7 / 16, "3/8 NPT": 37 / 64, "1/2 NPT": 23 / 32}


def parts_for(tier):
    rep = json.load(open(EXP / f"{tier}_base" / "build_report.json"))
    L, p = rep["layout"], rep["params"]
    bx0, bx1, by0, by1 = L["block"]
    bx, by, bz = r3(bx1 - bx0), r3(by1 - by0), r3(p["block_h"])
    stock = lambda x, y, z, s=0.125, t=0.05: {"x": round(x + 2 * s, 3), "y": round(y + 2 * s, 3), "z": round(z + t, 3),
                                              "finished": f"{x} x {y} x {z}"}
    chan_len = L["xe"] - L["x0"]
    block = dict(id=f"nozzle_block_{tier}", name=f"Nozzle block {tier} (6061)", material_id="6061-T6",
                 stock=stock(bx, by, bz),
                 provenance="boom-nozzle S3 build_report.json; features entered by hand for the planner (S4).",
                 features=[
                     dict(id="F1", type="face", depth=0.025),
                     dict(id="PR1", type="profile", depth=bz, side_stock=0.125, note="outside of the block"),
                     dict(id="CH1", type="pocket", depth=r3(p["depth"]), width=r3(p["throat_width"]),
                          length=r3(chan_len), min_corner_radius=r3(p["plenum_fillet"]),
                          narrow_gap=r3(p["throat_width"]), gaps=[r3(p["throat_width"]), r3(L["wp"])],
                          note=f"nozzle channel open at the exit face; plenum {L['wp']} mm wide, throat {p['throat_width']} mm"),
                     dict(id="GR1", type="slot", depth=r3(p["groove_depth"]), width=r3(p["groove_w"]),
                          min_corner_radius=r3(p["groove_corner_r"]), note="O-ring face groove, U open at the exit face"),
                     dict(id="H1", type="hole", count=len(L["bolts"]), diameter=0.25, depth=r3(p["bolt_tap_depth"]),
                          hole_kind="tapped", thread="1/4-20", thread_depth=0.5, note="frame bolts"),
                     dict(id="H2", type="hole", count=1, diameter=round(NPT[p["port"]], 4),
                          depth=r3(p["block_h"] - p["depth"]), through=True, hole_kind="clearance",
                          note=f"{p['port']} tap drill from the BOTTOM into the plenum (second setup); NPT hand tap"),
                 ])
    fx, fz = bx, r3(p["window_t"] + p["window_recess"] + p["frame_over"])
    frame = dict(id=f"nozzle_frame_{tier}", name=f"Window frame {tier} (6061)", material_id="6061-T6",
                 stock=stock(fx, by, fz), provenance=block["provenance"],
                 features=[
                     dict(id="F1", type="face", depth=0.025),
                     dict(id="PR1", type="profile", depth=fz, side_stock=0.125),
                     dict(id="P1", type="pocket", depth=r3(p["window_t"] + p["window_recess"]),
                          width=r3(L["window"][3] - L["window"][2] + 2 * p["window_clear"]),
                          length=r3(L["window"][1] - L["window"][0] + p["window_clear"]),
                          min_corner_radius=r3(p["pocket_corner_r"]), note="window pocket from the underside, open at the exit end; depth = MEASURED window thickness + 0.05 to 0.10 mm"),
                     dict(id="P2", type="pocket", depth=fz, width=r3(L["wp"] + 2 * p["view_margin"]),
                          length=r3(chan_len + p["view_margin"]), min_corner_radius=r3(p["pocket_corner_r"]),
                          note="view opening through"),
                     dict(id="H1", type="hole", count=len(L["bolts"]), diameter=0.257, depth=fz, through=True,
                          hole_kind="clearance", note="1/4-20 clearance, F drill"),
                 ])
    wx, wy = r3(L["window"][1] - L["window"][0]), r3(L["window"][3] - L["window"][2])
    window = dict(id=f"nozzle_window_{tier}", name=f"Window {tier} (acrylic)", material_id="acrylic",
                  stock=stock(wx, wy, r3(p["window_t"]), 0.125, 0.0), provenance=block["provenance"],
                  features=[dict(id="PR1", type="profile", depth=r3(p["window_t"]), side_stock=0.125,
                                 note="outside profile; sheet thickness used as is (no facing, keeps the cast surface clear)")])
    return [block, frame, window]


if __name__ == "__main__":
    lib = Library()
    planner = Planner(lib, lib.machines[lib.shop["machine_id"]])
    for tier in (sys.argv[1:] or ["S", "M", "L"]):
        out = HERE / tier
        out.mkdir(exist_ok=True)
        for part in parts_for(tier):
            f = out / f"{part['id']}.json"
            f.write_text(json.dumps(part, indent=1))
            plan = planner.plan(load_part(f))
            try:
                md = plan_markdown(plan, quiz=False)
            except Exception as e:                          # explain.py KeyError on some ops; keep our own table
                md = f"# {part['name']}\n\n(plan_markdown failed: {e!r}; table from the Plan object)\n\n" + "\n".join(
                    f"- {o.kind} {o.feature_id}: {o.tool.id if o.tool else '-'} {o.rpm:.0f} rpm {o.feed_ipm:.1f} ipm, {o.title}; "
                    + "; ".join(f"[{w.rule_id}] {w.text}" for w in (getattr(o, 'why', None) or [])) for o in plan.operations
                ) + "\n\n## Flags\n" + "\n".join(f"- [{w.rule_id}] {w.text}" for w in plan.part_warnings)
            (out / f"{part['id']}_plan.md").write_text(md, encoding="utf-8")
            print(f"{part['id']}: {len(plan.operations)} ops, {len(plan.part_warnings)} flags")
            for o in plan.operations:
                print(f"   {o.kind:<12} {o.feature_id:<4} {(o.tool.id if o.tool else '-'):<16} {o.rpm:>7.0f} rpm {o.feed_ipm:>6.1f} ipm  {o.title[:40]}")
            for w in plan.part_warnings:
                print(f"   ! [{w.rule_id}] {w.text[:160]}")
