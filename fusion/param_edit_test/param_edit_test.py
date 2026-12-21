"""Param-edit test: build S, change the `depth` user parameter in the open design, check the
timeline recomputes healthy and the channel floor moves. Writes fusion/exports/param_edit_test.json."""
import adsk.core, adsk.fusion, json, os, sys, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "build_nozzle"))
import build_nozzle as bn


def run(context):
    app = adsk.core.Application.get()
    out = {}
    try:
        bn.close_previous(app)
        rep = bn.build(app, "S", {"keep_open": True}, "paramtest")
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        d0 = bn.ray_hit(root, (0.0, 0.0, -0.01), (0, 0, -1)) + 0.01
        design.userParameters.itemByName("depth").expression = "7 mm"
        adsk.doEvents()
        d1 = bn.ray_hit(root, (0.0, 0.0, -0.01), (0, 0, -1)) + 0.01
        bad = [design.timeline.item(i).name for i in range(design.timeline.count)
               if not design.timeline.item(i).isSuppressed
               and design.timeline.item(i).healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState]
        out = dict(build_pass=rep["PASS"], depth_before=d0, depth_after=d1, unhealthy=bad,
                   PASS=rep["PASS"] and abs(d1 - 7.0) < 0.01 and not bad)
        app.activeDocument.close(False)
    except Exception:
        out["error"] = traceback.format_exc()
    with open(os.path.join(bn.EXPORTS, "param_edit_test.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out))
