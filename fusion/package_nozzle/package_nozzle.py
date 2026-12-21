"""Write per-part .f3d files (block, frame, window) from nozzle_<T>_base.f3d into deliverables/<T>/, and report document naming."""
import adsk.core, adsk.fusion, json, os
ROOT = r"C:/Users/digge/Brewster Files/Claude_Code_FILEHUB/boom-nozzle"
EXP = ROOT + "/fusion/exports"

def run(context):
    app = adsk.core.Application.get(); im = app.importManager; res = {}
    for T in ("S", "M", "L"):
        out = f"{ROOT}/deliverables/{T}_nozzle/CAD"; os.makedirs(out, exist_ok=True)
        doc = im.importToNewDocument(im.createFusionArchiveImportOptions(f"{EXP}/{T}_base/nozzle_{T}_base.f3d"))
        try:
            d = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
            r = {"doc_name": doc.name}
            try:
                d.rootComponent.name = f"Nozzle_{T}_assembly"
            except Exception as e:
                r["root_rename"] = str(e)
            em = d.exportManager
            files = {}
            for occ in d.rootComponent.occurrences:
                c = occ.component; key = c.name.split("_")[0].lower()
                if key in ("block", "frame", "window"):
                    f = f"{out}/{T}_{ {'block':'1_Block','frame':'2_Frame','window':'3_Window'}[key] }.f3d"
                    em.execute(em.createFusionArchiveExportOptions(f, c)); files[c.name] = f
                    st = f[:-4] + ".step"
                    em.execute(em.createSTEPExportOptions(st, c))
            em.execute(em.createFusionArchiveExportOptions(f"{out}/{T}_0_Assembly.f3d"))
            em.execute(em.createSTEPExportOptions(f"{out}/{T}_0_Assembly.step"))
            r["parts"] = files; res[T] = r
        finally:
            doc.close(False)
    # naming test: open an exported part file the way a double-click would
    doc = im.importToNewDocument(im.createFusionArchiveImportOptions(f"{ROOT}/deliverables/S_nozzle/CAD/S_1_Block.f3d"))
    res["reopen_name"] = doc.name
    doc.close(False)
    print(json.dumps(res))
