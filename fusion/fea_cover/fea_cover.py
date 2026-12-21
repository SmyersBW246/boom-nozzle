"""S6 Fusion cross-check of the CalculiX cover model: same plate, same split faces, same load and support."""
import adsk.core, adsk.fusion, os, json, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
def log(d):
    with open(os.path.join(HERE, "result.json"), "w") as f: json.dump(d, f, indent=1)
def run(context):
    out = {"steps": []}
    try:
        cfg = json.load(open(os.path.join(HERE, "request.json")))
        app = adsk.core.Application.get()
        for i in range(app.documents.count - 1, -1, -1):   # close leftovers of earlier runs of this script only
            dd = app.documents.item(i)
            try:
                dz = adsk.fusion.Design.cast(dd.products.itemByProductType("DesignProductType"))
                if dz and [b.name for b in dz.rootComponent.bRepBodies] == ["Window_S"] and dz.rootComponent.sketches.count == 3: dd.close(False)
            except Exception: pass
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
        cm = 0.1  # mm -> cm
        x1, x2, y1, y2, t = cfg["x1"], cfg["x2"], cfg["y1"], cfg["y2"], cfg["t"]
        sk = root.sketches.add(root.xYConstructionPlane)
        sk.sketchCurves.sketchLines.addTwoPointRectangle(adsk.core.Point3D.create(x1*cm, y1*cm, 0), adsk.core.Point3D.create(x2*cm, y2*cm, 0))
        ext = root.features.extrudeFeatures.addSimple(sk.profiles.item(0), adsk.core.ValueInput.createByReal(t*cm), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        body = ext.bodies.item(0); body.name = "Window_S"
        def face_at(z):
            return [f for f in body.faces if abs(f.boundingBox.minPoint.z - z*cm) < 1e-6 and abs(f.boundingBox.maxPoint.z - z*cm) < 1e-6]
        # split bottom face by the load rectangle, top face by the frame-strip boundary
        def split(z, a, b, c, d):
            s = root.sketches.add(root.xYConstructionPlane)
            s.sketchCurves.sketchLines.addTwoPointRectangle(adsk.core.Point3D.create(a*cm, b*cm, z*cm), adsk.core.Point3D.create(c*cm, d*cm, z*cm))
            col = adsk.core.ObjectCollection.create(); [col.add(f) for f in face_at(z)]
            tools = adsk.core.ObjectCollection.create(); [tools.add(l) for l in s.sketchCurves.sketchLines]
            si = root.features.splitFaceFeatures.createInput(col, tools, True)
            root.features.splitFaceFeatures.add(si)
        split(0, cfg["lx1"], -cfg["ws"]/2, cfg["lx2"], cfg["ws"]/2)
        st = cfg["strip"]; split(t, x1+st, y1+st, x2-st, y2-st)
        out["steps"].append("geometry, faces=%d" % body.faces.count)
        # material
        lib = app.materialLibraries.itemByName("Fusion Material Library")
        mat = None
        for i in range(lib.materials.count):
            m = lib.materials.item(i)
            if "Acrylic" in m.name: mat = m; break
        body.material = mat; out["material"] = mat.name if mat else None
        if mat:
            props = {}
            for i in range(mat.materialProperties.count):
                p = mat.materialProperties.item(i)
                try: props[p.name] = p.value
                except: pass
            out["mat_props"] = {k: props[k] for k in ("Young's Modulus", "Poisson's Ratio", "Tensile Strength") if k in props}
        # simulation
        app.userInterface.workspaces.itemById("SimulationEnvironment").activate()
        import adsk.sim as sim
        import time
        for _ in range(50):
            adsk.doEvents(); time.sleep(0.1)
        out["active_product"] = app.activeProduct.productType if app.activeProduct else None
        out["active_ws"] = app.userInterface.activeWorkspace.id
        out["products"] = [doc.products.item(i).productType for i in range(doc.products.count)]
        log(out)
        prod = sim.Simulations.cast(app.activeProduct)
        if prod is None: prod = sim.Simulations.cast(doc.products.itemByProductType("SimulationProductType"))
        out["steps"].append("product " + str(prod.productType if prod else None))
        out["studies_add_doc"] = sim.Studies.add.__doc__
        log(out)
        model = prod.simulationModels.item(0)
        study = model.studies.add(sim.StudyTypes.LinearStaticStressStudyType)
        out["steps"].append("study " + study.name)
        lc = study.loadCases.item(0)
        bot = [f for f in face_at(0) if f.boundingBox.maxPoint.x - f.boundingBox.minPoint.x < (x2-x1)*cm - 1e-4]
        sup = [f for f in face_at(t) if f.boundingBox.maxPoint.x - f.boundingBox.minPoint.x > (x2-x1)*cm - 1e-4]
        out["n_load_faces"], out["n_sup_faces"] = len(bot), len(sup)
        def coll(fs):
            c = adsk.core.ObjectCollection.create(); [c.add(f) for f in fs]; return c
        ci = lc.constraints.createFrictionlessConstraintInput(coll(sup)); lc.constraints.add(ci)
        li = lc.loads.createPressureLoadInput(coll(bot))
        li.value = cfg["q_MPa"] * 1e6  # internal units guess: Pa? recorded below
        lc.loads.add(li)
        study.settings.generalSettings.removeRigidBodyModes = True
        ms = study.settings.meshSettings
        try:
            ms.elementSizeDeterminationType = sim.ElementSizeDeterminationTypes.AbsoluteElementSizeDeterminationType
            ms.absoluteElementSize = cfg["h"] * cm; ms.elementOrderType = sim.ElementOrderTypes.ParabolicElementOrderType
        except Exception as e: out["mesh_set_err"] = str(e)
        study.settings.applyChanges() if hasattr(study.settings, "applyChanges") else None
        ld = lc.loads.item(0)
        out["pressure_readback"] = getattr(ld, "pressure", None)
        out["precheck"] = [m.message for m in study.precheckMessages] if study.precheckMessages else []
        out["solve_doc"] = sim.Study.solve.__doc__
        out["steps"].append("set up")
        log(out)
    except Exception:
        out["error"] = traceback.format_exc(); log(out)
