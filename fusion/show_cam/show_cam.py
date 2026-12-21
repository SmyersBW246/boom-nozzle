"""Open nozzle_S_cam.f3d for viewing (left open on purpose), go to Manufacture, select Block top setup, try to start Simulate."""
import adsk.core, adsk.fusion, adsk.cam, json, os
F = r"C:/Users/digge/Brewster Files/Claude_Code_FILEHUB/boom-nozzle/fusion/exports/S_base/nozzle_S_cam.f3d"

def run(context):
    app = adsk.core.Application.get(); ui = app.userInterface; out = {}
    im = app.importManager
    doc = im.importToNewDocument(im.createFusionArchiveImportOptions(F))
    ui.workspaces.itemById("CAMEnvironment").activate()
    cam = adsk.cam.CAM.cast(doc.products.itemByProductType("CAMProductType"))
    out["setups"] = [s.name for s in cam.setups]
    s = cam.setups.item(0)
    ui.activeSelections.clear(); ui.activeSelections.add(s)
    try:
        ui.commandDefinitions.itemById("IronSimulation").execute(); out["sim"] = "started"
    except Exception as e:
        out["sim"] = f"not started: {e}"
    app.activeViewport.fit()
    print(json.dumps(out))
