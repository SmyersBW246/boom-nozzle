"""Open fusion/exports/M_base/nozzle_M_base.f3d in a new Fusion document, Design workspace, timeline visible. Leaves it open."""
import adsk.core, adsk.fusion, os, json
def run(context):
    app = adsk.core.Application.get()
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "exports", "M_base", "nozzle_M_base.f3d")
    im = app.importManager
    doc = im.importToNewDocument(im.createFusionArchiveImportOptions(p))
    doc.activate()
    app.userInterface.workspaces.itemById("FusionSolidEnvironment").activate()
    d = adsk.fusion.Design.cast(app.activeProduct)
    tl = d.timeline
    info = dict(doc=doc.name, design_type=d.designType, timeline_count=tl.count,
                features=[tl.item(i).name for i in range(min(tl.count, 60))])
    app.activeViewport.fit()
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "result.json"), "w") as f: json.dump(info, f)
