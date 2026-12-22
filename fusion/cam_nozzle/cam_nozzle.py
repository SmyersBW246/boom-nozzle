"""S4 CAM: open fusion/exports/<T>_base/nozzle_<T>_base.f3d, build CAM setups + toolpaths for the block, frame and window,
generate, post with haas.cps (pre-NGC), save nozzle_<T>_cam.f3d, close. Driven by request.json {"tiers": ["S"]}.
Feeds/speeds come from the CAM Tutor plans in cam/<T>/*_plan.md (bucknell_pdl shop); departures are listed in cam/README.md.
Patterns follow cam-tutor/fusion_addin/CAMTutor_Dev/fusion_build.py (read-only)."""
import adsk.core, adsk.fusion, adsk.cam, json, math, os, glob, time, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
EXP = os.path.join(ROOT, "fusion", "exports")
CAMDIR = os.path.join(ROOT, "cam")
LOG = []

# ---- tools: id, type, dia in, flutes, flute len in, oal in, material, number
TOOLS = {
    "FM3":   ("LAB-TUT-FM3", "face mill", 3.0, 5, 0.25, 2.0, "carbide", 1),
    "EM1":   ("LAB-TUT-EM1", "flat end mill", 1.0, 3, 1.5, 4.0, "hss", 2),
    "EM38":  ("LAB-TUT-EM3-8", "flat end mill", 0.375, 2, 0.875, 2.5, "hss", 3),
    "EM316": ("LAB-TUT-EM3-16", "flat end mill", 0.1875, 2, 0.5, 2.0, "hss", 4),
    "EM18":  ("A2-EM-1-8 (default)", "flat end mill", 0.125, 2, 0.375, 1.5, "carbide", 5),
    "CD":    ("LAB-TUT-CD3", "spot drill", 0.25, 2, 0.25, 2.0, "hss", 6),
    "DR7":   ("DR-7 (catalog)", "drill", 0.201, 2, 1.25, 2.5, "hss", 7),
    "TAP":   ("TP-1420 (catalog)", "tap right hand", 0.25, 4, 0.75, 2.5, "hss", 8),
    "DRP":   ("DR-NPT tap drill (catalog)", "drill", None, 2, 2.0, 4.0, "hss", 9),
    "DRF":   ("DR-F (catalog)", "drill", 0.257, 2, 1.5, 3.0, "hss", 10),
}


def log(kind, text):
    LOG.append(f"{kind}: {text}")


def setp(P, name, expr, where, quiet=False):
    try:
        p = P.itemByName(name)
        if p is None:
            if not quiet:
                log("miss", f"{where}: no parameter {name}")
            return False
        p.expression = expr
        return True
    except Exception as e:
        log("miss", f"{where}: {name}={expr} refused ({e})")
        return False


def make_tool(key, rpm, feed, dia=None):
    tid, typ, d, nf, lcf, oal, mat, n = TOOLS[key]
    d = dia or d
    geo = {"DC": d, "LCF": lcf, "OAL": oal, "LB": max(oal - 1.0, lcf), "NOF": nf, "SFDM": d, "shoulder-length": lcf}
    if typ in ("drill", "spot drill"):
        geo["SIG"] = 90 if typ == "spot drill" else 118
    if typ.startswith("tap"):
        geo["TP"] = 0.05
    body = {"type": typ, "unit": "inches", "description": tid, "product-id": tid, "vendor": "boom-nozzle S4",
            "BMC": mat, "geometry": geo,
            "post-process": {"number": n, "length-offset": n, "diameter-offset": n, "comment": tid},
            "start-values": {"presets": [{"name": "S4", "n": rpm, "v_f": feed}]}}
    return adsk.cam.Tool.createFromJson(json.dumps(body))


def add_op(setup, strategy, name, key, rpm, feed, plunge=None, params=None, dia=None, faces=None):
    inp = setup.operations.createInput(strategy)
    inp.tool = make_tool(key, rpm, feed, dia)
    inp.displayName = name
    P = inp.parameters
    setp(P, "tool_spindleSpeed", f"{rpm} rpm", name)
    setp(P, "tool_feedCutting", f"{feed} in/min", name)
    setp(P, "tool_feedPlunge", f"{plunge or feed / 2:.1f} in/min", name)
    for k in ("tool_feedEntry", "tool_feedExit", "tool_feedTransition"):
        setp(P, k, f"{feed} in/min", name, quiet=True)
    setp(P, "tool_feedRamp", f"{plunge or feed / 2:.1f} in/min", name, quiet=True)
    setp(P, "tool_rampSpindleSpeed", f"{rpm} rpm", name, quiet=True)
    for k, v in (params or {}).items():
        setp(P, k.lstrip("?"), v, name, quiet=k.startswith("?"))
    if faces is not None:
        try:
            P.itemByName("holeFaces").value.value = faces
        except Exception as e:
            log("miss", f"{name}: hole faces ({e})")
    return setup.operations.add(inp)


def status(op):
    g = lambda a: getattr(op, a, None)
    try:
        if g("hasError"):
            return "error: " + str(g("error"))
        if g("hasWarning"):
            return "warning: " + str(g("warning"))
        return "ok" if g("hasToolpath") else "no toolpath"
    except Exception as e:
        return f"status? {e}"


def cyl_faces(body, r_cm, tol=0.003, zmin=None):
    out = []
    for f in body.faces:
        g = f.geometry
        if isinstance(g, adsk.core.Cylinder) and abs(g.radius - r_cm) < tol:
            if zmin is None or f.boundingBox.maxPoint.z > zmin:
                out.append(f)
    return out


def setup_for(cam, body, name, stock_xyz_in, top_stock_in, flip=False, z_face=None, want_z=1):
    """want_z: model Z direction the spindle side must face (+1 top, -1 underside). Checked, never assumed."""
    sinp = cam.setups.createInput(adsk.cam.OperationTypes.MillingOperation)
    sinp.models = [body]
    s = cam.setups.add(sinp)
    s.name = name
    SP = s.parameters
    s.stockMode = adsk.cam.SetupStockModes.FixedBoxStock
    for ax, v in zip("XYZ", stock_xyz_in):
        setp(SP, f"job_stockFixed{ax}", f"{v} in", name)
    setp(SP, "job_stockFixedXMode", "'center'", name)
    setp(SP, "job_stockFixedYMode", "'center'", name)
    setp(SP, "job_stockFixedZMode", "'top'", name)
    setp(SP, "job_stockFixedZOffset", f"{top_stock_in} in", name)
    if flip and z_face is not None:                    # frame: machined from its underside (tool axis = model -Z)
        try:
            setp(SP, "wcs_orientation_mode", "'axesZX'", name)
            SP.itemByName("wcs_orientation_axisZ").value.value = [z_face]
            setp(SP, "wcs_orientation_flipZ", "false", name)
        except Exception as e:
            log("miss", f"{name}: flip ({e})")
    try:
        SP.itemByName("wcs_origin_boxPoint").value.value = "top 1"
    except Exception as e:
        log("miss", f"{name}: origin ({e})")
    axis_z = lambda: s.workCoordinateSystem.getAsCoordinateSystem()[3].z
    if axis_z() * want_z < 0.99 and flip:              # a face's stored normal can point either way
        setp(SP, "wcs_orientation_flipZ", "true", name)
    if axis_z() * want_z < 0.99:
        raise RuntimeError(f"{name}: work Z axis is model Z {axis_z():+.2f}, wanted {want_z:+d}. Wrong side up.")
    return s


GRIP = 0.30   # in: extra stock under the part for the vise; faced off in the second setup


def flat_face(body, up):
    """Largest flat face at the very top / bottom of the body. By position: Plane.normal is not always the outward normal."""
    bb = body.boundingBox
    z0 = bb.maxPoint.z if up else bb.minPoint.z
    fs = [f for f in body.faces if isinstance(f.geometry, adsk.core.Plane) and abs(f.geometry.normal.z) > 0.99
          and abs(f.boundingBox.maxPoint.z - z0) < 1e-4 and abs(f.boundingBox.minPoint.z - z0) < 1e-4]
    if not fs:
        raise RuntimeError(f"{body.name}: no flat {'top' if up else 'bottom'} face found")
    return max(fs, key=lambda f: f.area)


def face_off(cam, body, name, sx, sy, part_z, flip_face, want_z, key="FM3"):
    s = setup_for(cam, body, name, (round(sx, 3), round(sy, 3), round(part_z + GRIP, 3)), GRIP, flip=True, z_face=flip_face, want_z=want_z)
    add_op(s, "face", f"1 face off {GRIP:.2f} in grip to size", key, 1019, 35.7,
           params={"stepover": "2 in", "?doMultipleDepths": "true", "?maximumStepdown": "0.1 in", "?stockOffset": "0.2 in"})
    return s


def groove_centreline(blk, p, L):
    """Sketch the U-shaped groove centre-line at the groove floor, running 3 mm past the open exit face at both ends."""
    c = blk.parentComponent
    pin = c.constructionPlanes.createInput()
    pin.setByOffset(c.xYConstructionPlane, adsk.core.ValueInput.createByReal(-p["groove_depth"] / 10))
    sk = c.sketches.add(c.constructionPlanes.add(pin))
    sk.name = "groove_centreline"
    P = lambda x, y: adsk.core.Point3D.create(x / 10, y / 10, 0)
    w = p["groove_w"]
    x1, xb, y = L["xe"] + 3.0, L["x0"] - p["seal_offset"] - w / 2, L["groove_inner_half"] + w / 2
    r, k = p["groove_corner_r"] + w / 2, math.sqrt(0.5)
    ln, ar = sk.sketchCurves.sketchLines, sk.sketchCurves.sketchArcs
    ln.addByTwoPoints(P(x1, y), P(xb + r, y))
    ar.addByThreePoints(P(xb + r, y), P(xb + r - r * k, y - r + r * k), P(xb, y - r))
    ln.addByTwoPoints(P(xb, y - r), P(xb, r - y))
    ar.addByThreePoints(P(xb, r - y), P(xb + r - r * k, r - y - r * k), P(xb + r, -y))
    ln.addByTwoPoints(P(xb + r, -y), P(x1, -y))
    return sk


def select_sketch(op, sk):
    val = op.parameters.itemByName("curves").value
    sels = val.getCurveSelections()
    sels.clear()
    sels.createNewSketchSelection().inputGeometry = [sk]
    val.applyCurveSelections(sels)


def plan_ops(cam, design, tier, rep):
    p, L = rep["params"], rep["layout"]
    IN = 2.54
    root = design.rootComponent
    bodies = {b.name: b for occ in root.allOccurrences for b in occ.bRepBodies}
    blk, frm, win = bodies[f"Block_{tier}"], bodies[f"Frame_{tier}_6061"], bodies[f"Window_{tier}_acrylic"]
    d_in = p["depth"] / 25.4
    # ---------------- block: one setup from the top (inlet tap drill goes down through the plenum floor)
    bb = blk.boundingBox
    sx, sy, sz = ((bb.maxPoint.x - bb.minPoint.x) / IN + 0.25, (bb.maxPoint.y - bb.minPoint.y) / IN + 0.25,
                  (bb.maxPoint.z - bb.minPoint.z) / IN + 0.05 + GRIP)
    s1 = setup_for(cam, blk, f"Block_{tier} top", (round(sx, 3), round(sy, 3), round(sz, 3)), 0.05)
    shallow = {"bottomHeight_mode": "'from stock top'", "bottomHeight_offset": f"-{d_in + 0.05 + 0.04:.4f} in"}
    add_op(s1, "face", "1 face top", "FM3", 1019, 35.7, params={"stepover": "2 in"})
    add_op(s1, "adaptive", "2 rough outside + plenum (1 in)", "EM1", 1146, 37.0,
           params={"optimalLoad": "0.1 in", "maximumStepdown": "0.5 in", "stockToLeave": "0.01 in", "verticalStockToLeave": "0.005 in"})
    add_op(s1, "adaptive", "3 rest rough channel (3/16)", "EM316", 6112, 32.0,
           params=dict(shallow, optimalLoad="0.02 in", maximumStepdown=f"{d_in:.4f} in", stockToLeave="0.005 in",
                       verticalStockToLeave="0.003 in", defineStockBy="'rest'", restMaterialSource="'previousOperations'"))
    add_op(s1, "adaptive", "4 rest rough throat + diverger (1/8)", "EM18", 7500, 17.3,
           params=dict(shallow, optimalLoad="0.012 in", maximumStepdown=f"{d_in / 2:.4f} in", stockToLeave="0.004 in",
                       verticalStockToLeave="0.003 in", defineStockBy="'rest'", restMaterialSource="'previousOperations'"))
    add_op(s1, "horizontal", "5 finish channel floor (1/8)", "EM18", 7500, 11.2,
           params=dict(shallow, **{"?rampType": "'plunge'", "?helicalRampDiameter": "0.05 in", "?minimumRampDiameter": "0.01 in"}))
    add_op(s1, "contour_new", "6 finish channel walls (1/8)", "EM18", 7500, 35.2,
           params=dict(shallow, maximumStepdown="0.04 in", useStockToLeave="false"))
    # the groove is exactly one 1/8 in tool wide, so no wall or clearing strategy will enter it: trace its centre-line
    grv = add_op(s1, "trace", "7 cut O-ring groove (1/8)", "EM18", 7500, 17.3,
                 params={"doMultipleDepths": "true", "maximumStepdown": "0.04 in", "?compensation": "'center'",
                         "?useStockToLeave": "false"})
    select_sketch(grv, groove_centreline(blk, p, L))
    add_op(s1, "contour_new", "8 finish outside profile (1 in)", "EM1", 1146, 48.1,
           params={"maximumStepdown": "0.5 in", "useStockToLeave": "false", "boundaryContainment": "'outside'", "boundaryOffset": "0.02 in"})
    taps = cyl_faces(blk, p["bolt_tap_d"] / 20)
    inlet = cyl_faces(blk, p["port_drill"] / 20, tol=0.12)   # NPT thread feature resizes the hole a little
    add_op(s1, "drill", "9 spot bolt holes", "CD", 4584, 22.9, faces=taps,
           params={"cycleType": "'drilling'", "bottomHeight_mode": "'from hole top'", "bottomHeight_offset": "-0.08 in"})
    add_op(s1, "drill", "10 drill #7 bolt holes", "DR7", 5701, 22.9, faces=taps, params={"cycleType": "'chip-breaking'"})
    add_op(s1, "drill", "11 rigid tap 1/4-20", "TAP", 600, 30.0, faces=taps, params={"cycleType": "'tapping'"})
    add_op(s1, "drill", f"12 drill inlet {p['port']} tap drill", "DRP", round(300 * 3.82 / (p["port_drill"] / 25.4)), 22.9, dia=p["port_drill"] / 25.4, faces=inlet,
           params={"cycleType": "'chip-breaking'", "drillTipThroughBottom": "true", "breakThroughDepth": "0.05 in"})
    s1b = face_off(cam, blk, f"Block_{tier} bottom", sx, sy, (bb.maxPoint.z - bb.minPoint.z) / IN, flat_face(blk, False), -1)
    # ---------------- frame: from the underside (pocket, view opening, clearance holes are all open to it)
    fb = frm.boundingBox
    fx, fy, fz = ((fb.maxPoint.x - fb.minPoint.x) / IN + 0.25, (fb.maxPoint.y - fb.minPoint.y) / IN + 0.25,
                  (fb.maxPoint.z - fb.minPoint.z) / IN + 0.05 + GRIP)
    s2 = setup_for(cam, frm, f"Frame_{tier} underside", (round(fx, 3), round(fy, 3), round(fz, 3)), 0.05,
                   flip=True, z_face=flat_face(frm, False), want_z=-1)
    add_op(s2, "face", "1 face underside", "FM3", 1019, 35.7, params={"stepover": "2 in"})
    add_op(s2, "adaptive", "2 rough pocket + opening + outside (3/8)", "EM38", 3000, 22.5,
           params={"optimalLoad": "0.04 in", "maximumStepdown": "0.5 in", "stockToLeave": "0.01 in", "verticalStockToLeave": "0.005 in"})
    pk_in = (p["window_t"] + p["window_recess"]) / 25.4
    add_op(s2, "adaptive", "3 rest corners R3.5 (3/16)", "EM316", 6112, 32.0,
           params={"optimalLoad": "0.02 in", "maximumStepdown": "0.25 in", "stockToLeave": "0.004 in", "verticalStockToLeave": "0.003 in",
                   "defineStockBy": "'rest'", "restMaterialSource": "'previousOperations'"})
    add_op(s2, "horizontal", "4 finish pocket floor (3/8)", "EM38", 3000, 18.1,
           params={"bottomHeight_mode": "'from stock top'", "bottomHeight_offset": f"-{pk_in + 0.05 + 0.01:.4f} in",
                   "?rampType": "'plunge'", "?helicalRampDiameter": "0.05 in", "?minimumRampDiameter": "0.01 in"})
    add_op(s2, "contour_new", "5 finish walls (3/16)", "EM316", 6112, 41.6, params={"maximumStepdown": "0.1 in", "useStockToLeave": "false",
                                                                                "boundaryContainment": "'outside'", "boundaryOffset": "0.02 in"})
    clr = cyl_faces(frm, p["bolt_clear_d"] / 20)
    add_op(s2, "drill", "6 spot clearance holes", "CD", 4584, 23.6, faces=clr,
           params={"cycleType": "'drilling'", "bottomHeight_mode": "'from hole top'", "bottomHeight_offset": "-0.08 in"})
    add_op(s2, "drill", "7 drill F clearance", "DRF", 4459, 22.9, faces=clr,
           params={"cycleType": "'chip-breaking'", "drillTipThroughBottom": "true", "breakThroughDepth": "0.05 in"})
    s2b = face_off(cam, frm, f"Frame_{tier} top", fx, fy, (fb.maxPoint.z - fb.minPoint.z) / IN, flat_face(frm, True), 1)
    # ---------------- window: acrylic profile only (sheet faces kept)
    wb = win.boundingBox
    wx, wy, wz = ((wb.maxPoint.x - wb.minPoint.x) / IN + 0.25, (wb.maxPoint.y - wb.minPoint.y) / IN + 0.25,
                  (wb.maxPoint.z - wb.minPoint.z) / IN)
    s3 = setup_for(cam, win, f"Window_{tier} acrylic", (round(wx, 3), round(wy, 3), round(wz, 3)), 0.0)
    add_op(s3, "contour_new", "1 profile acrylic window (3/8, 2 passes)", "EM38", 3000, 24.0,
           params={"maximumStepdown": "0.25 in", "useStockToLeave": "false", "boundaryContainment": "'outside'", "boundaryOffset": "0.02 in"})
    return [s1, s1b, s2, s2b, s3]


def post_file(cam, cps="haas.cps"):
    for attr in ("genericPostFolder", "personalPostFolder"):
        try:
            for f in glob.glob(os.path.join(getattr(cam, attr), "**", cps), recursive=True):
                return f
        except Exception:
            pass
    api = os.path.dirname(adsk.core.__file__)
    for f in glob.glob(os.path.join(api, "..", "..", "..", "..", "Applications", "CAM360", "Data", "Posts", "**", cps), recursive=True):
        return f
    raise RuntimeError(f"{cps} not found")


def run_tier(app, tier):
    rep = json.load(open(os.path.join(EXP, f"{tier}_base", "build_report.json")))
    f3d = os.path.join(EXP, f"{tier}_base", f"nozzle_{tier}_base.f3d")
    im = app.importManager
    doc = im.importToNewDocument(im.createFusionArchiveImportOptions(f3d))
    doc = app.activeDocument
    design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    ws = app.userInterface.workspaces.itemById("CAMEnvironment")
    ws.activate()
    cam = adsk.cam.CAM.cast(doc.products.itemByProductType("CAMProductType"))
    try:
        return _cam_tier(app, doc, design, cam, tier, rep)
    finally:
        try:
            doc.close(False)
        except Exception:
            pass


def _cam_tier(app, doc, design, cam, tier, rep):
    setups = plan_ops(cam, design, tier, rep)
    fut = cam.generateAllToolpaths(False)
    t0 = time.time()
    while not fut.isGenerationCompleted and time.time() - t0 < 900:
        adsk.doEvents()
        time.sleep(0.2)
    res = dict(tier=tier, gen_s=round(time.time() - t0, 1), setups=[], log=LOG)
    out = os.path.join(CAMDIR, tier)
    os.makedirs(out, exist_ok=True)
    post = post_file(cam)
    for i, s in enumerate(setups):
        ops = [dict(name=s.operations.item(k).name, status=status(s.operations.item(k)))
               for k in range(s.operations.count)]
        pin = adsk.cam.PostProcessInput.create(f"{tier}{i + 1}", post, out, adsk.cam.PostOutputUnitOptions.InchesOutput)
        pin.isOpenInEditor = False
        pin.programName = str(1000 + 10 * "SML".index(tier) + i + 1)
        posted = None
        try:
            posted = bool(cam.postProcess(s, pin))
        except Exception as e:
            log("miss", f"post {s.name}: {e}")
        res["setups"].append(dict(name=s.name, ops=ops, posted=posted))
    sheet_post = post_file(cam, "setup-sheet.cps")
    d = os.path.join(out, "setup_sheets")
    os.makedirs(d, exist_ok=True)
    for i, s in enumerate(setups):
        try:
            pin = adsk.cam.PostProcessInput.create(f"{1000 + 10 * 'SML'.index(tier) + i + 1}_{s.name.replace(' ', '_')}",
                                                   sheet_post, d, adsk.cam.PostOutputUnitOptions.InchesOutput)
            pin.isOpenInEditor = False
            cam.postProcess(s, pin)
        except Exception as e:
            log("miss", f"setup sheet {s.name}: {e}")
    em = design.exportManager
    em.execute(em.createFusionArchiveExportOptions(os.path.join(EXP, f"{tier}_base", f"nozzle_{tier}_cam.f3d")))
    res["post"] = post
    json.dump(res, open(os.path.join(out, "cam_report.json"), "w"), indent=1)
    return res


def run(context):
    app = adsk.core.Application.get()
    req = json.load(open(os.path.join(HERE, "request.json")))
    for t in req.get("tiers", ["S"]):
        LOG.clear()
        try:
            r = run_tier(app, t)
            print(json.dumps(r, indent=1)[:6000])
        except Exception:
            print(f"{t}: FAILED\n{traceback.format_exc()}\nlog: {LOG}")
