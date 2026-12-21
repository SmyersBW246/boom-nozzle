import adsk.core, adsk.fusion, os, json
def run(context):
    import adsk.sim as s
    names = [n for n in dir(s) if not n.startswith("_")]
    out = {"classes": names}
    detail = {}
    for n in names:
        o = getattr(s, n)
        if isinstance(o, type): detail[n] = [m for m in dir(o) if not m.startswith("_") and m not in ("cast", "classType", "this", "thisown", "isValid", "objectType")]
    out["detail"] = detail
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "result.json"), "w") as f: json.dump(out, f)
