"""Shaded render of an assembled nozzle from its STEP file, window see-through. Needs cadquery (which brings vtk).
Usage: assembly_render.py [S|M|L]  ->  portfolio/img/nozzle_assembly_<T>.png"""
import sys, pathlib
import cadquery as cq, vtk
ROOT = pathlib.Path(__file__).resolve().parents[2]
T = sys.argv[1] if len(sys.argv) > 1 else "L"
sol = cq.importers.importStep(str(ROOT / f"deliverables/{T}_nozzle/CAD/{T}_0_Assembly.step")).solids().vals()
assert len(sol) == 3, f"expected block, frame and window, got {len(sol)} solids"
sol.sort(key=lambda s: s.Center().z)
for s in sol:
    b = s.BoundingBox(); print(f"z {b.zmin:.3f} to {b.zmax:.3f}  size {b.xlen:.1f} x {b.ylen:.1f}  volume {s.Volume():.0f}")
block = sol[0]; window = min(sol[1:], key=lambda s: s.BoundingBox().xlen * s.BoundingBox().ylen); frame = next(s for s in sol[1:] if s is not window)
ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1); ren.SetUseDepthPeeling(1); ren.SetMaximumNumberOfPeels(8)
for s, col, op in ((block, (0.40, 0.44, 0.53), 1), (frame, (0.55, 0.77, 0.95), 1), (window, (0.60, 0.85, 0.95), 0.3)):
    vs, ts = s.tessellate(0.02, 0.1)
    # window drawn 0.05 mm high so its underside does not flicker against the block face
    pts = vtk.vtkPoints(); [pts.InsertNextPoint(v.x, v.y, v.z + (0.05 if s is window else 0)) for v in vs]
    ca = vtk.vtkCellArray()
    for t in ts:
        ca.InsertNextCell(3); [ca.InsertCellPoint(i) for i in t]
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(ca)
    m = vtk.vtkPolyDataMapper(); m.SetInputData(pd); a = vtk.vtkActor(); a.SetMapper(m)
    p = a.GetProperty(); p.SetColor(*col); p.SetOpacity(op); p.SetInterpolationToFlat(); p.SetAmbient(0.25); p.SetDiffuse(0.8); ren.AddActor(a)
    fe = vtk.vtkFeatureEdges(); fe.SetInputData(pd); fe.SetFeatureAngle(25); fe.BoundaryEdgesOff(); fe.ColoringOff()
    em = vtk.vtkPolyDataMapper(); em.SetInputConnection(fe.GetOutputPort()); em.ScalarVisibilityOff()
    ea = vtk.vtkActor(); ea.SetMapper(em); ea.GetProperty().SetColor(0.12, 0.16, 0.22); ea.GetProperty().SetLineWidth(1.5); ren.AddActor(ea)
win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetAlphaBitPlanes(1); win.SetMultiSamples(0); win.SetSize(1800, 1200); win.AddRenderer(ren)
ren.ResetCamera(); c = ren.GetActiveCamera(); f = c.GetFocalPoint()
c.SetPosition(f[0] + 200, f[1] - 150, f[2] + 170); c.SetViewUp(0, 0, 1); ren.ResetCamera(); c.Zoom(1.05); ren.ResetCameraClippingRange(); win.Render()
g = vtk.vtkWindowToImageFilter(); g.SetInput(win); g.ReadFrontBufferOff()
out = ROOT / f"portfolio/img/nozzle_assembly_{T}.png"
w = vtk.vtkPNGWriter(); w.SetFileName(str(out)); w.SetInputConnection(g.GetOutputPort()); w.Write(); print(out.name)
