"""List open Fusion documents; close every one (no save: build outputs are already exported). Prints names."""
import adsk.core, json, traceback
def run(context):
    app = adsk.core.Application.get()
    out = {"open_before": [], "closed": [], "kept": []}
    try:
        docs = [app.documents.item(i) for i in range(app.documents.count)]
        for d in docs:
            out["open_before"].append({"name": d.name, "modified": d.isModified, "saved": d.isSaved})
        for d in docs:
            n = d.name
            # keep docs Brewster may be editing: modified ones not created by our scripts
            if d.isModified and not n.startswith(("nozzle_", "Untitled")):
                out["kept"].append(n); continue
            d.close(False); out["closed"].append(n)
    except Exception:
        out["error"] = traceback.format_exc()
    print(json.dumps(out))
