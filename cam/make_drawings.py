"""Part drawings per tier: CadQuery hidden-line views from the exported STEP files, plus a feature/hole table and notes,
written as HTML and printed to PDF with headless Edge.  Output: deliverables/<T>_nozzle/Drawings/<T>_drawings.pdf
Run with the cad venv:  python cam/make_drawings.py [S M L]"""
import json, os, re, subprocess, sys, html
import cadquery as cq

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDGE = r"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
VIEWS = [("Top (looking down -Z)", (0, 0, 1)), ("Front (looking +Y)", (0, -1, 0)),
         ("Exit end (looking -X)", (1, 0, 0)), ("Isometric", (1, -1, 1))]


def svg(shape, d):
    s = cq.exporters.getSVG(shape, opts={"width": 300, "height": 300, "marginLeft": 30, "marginTop": 30,
                                         "projectionDir": d, "showAxes": False, "showHidden": True,
                                         "strokeWidth": -1.0, "hiddenColor": (150, 150, 150)})
    s = s[s.find("<svg"):]                       # without a viewBox the browser crops the view instead of scaling it
    w, h_ = (re.search(rf'{k}="([\d.]+)', s).group(1) for k in ("width", "height"))
    return s.replace("<svg", f'<svg viewBox="0 0 {w} {h_}"', 1)


def table(rows, head):
    h = "".join(f"<th>{html.escape(c)}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><tr>{h}</tr>{b}</table>"


def page(T, title, part_no, material, step, rows, notes):
    shape = cq.importers.importStep(step)
    bb = shape.val().BoundingBox()
    views = "".join(f"<div class=v><div class=cap>{n}</div>{svg(shape.val(), d)}</div>" for n, d in VIEWS)
    rows = [("Overall size X x Y x Z (mm)", f"{bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f}"),
            ("Overall size (in)", f"{bb.xlen/25.4:.3f} x {bb.ylen/25.4:.3f} x {bb.zlen/25.4:.3f}")] + rows
    return f"""<section><div class=tb><b>{title}</b> &nbsp; Part {part_no} &nbsp; Mach 1.7 planar nozzle, size {T} &nbsp; Material: {material}
 &nbsp; Units mm unless noted &nbsp; Tolerances: X.X &plusmn;0.2, X.XX &plusmn;0.05 (channel width/depth &plusmn;0.02) &nbsp; Break sharp edges 0.2 max</div>
<div class=views>{views}</div><div class=cols><div>{table(rows, ["Feature", "Value"])}</div>
<div><b>Notes</b><ol>{''.join(f'<li>{html.escape(n)}</li>' for n in notes)}</ol></div></div></section>"""


def tier(T):
    rep = json.load(open(f"{ROOT}/fusion/exports/{T}_base/build_report.json"))
    p, L, m = rep["params"], rep["layout"], rep["measured"]
    cad = f"{ROOT}/deliverables/{T}_nozzle/CAD"
    x0 = L["block"][0]; yt = L["block"][3]          # datum: block corner (-X, +Y), top face Z0
    inlet_x = L["x0"] + L["lp"] / 2
    bolt_rows = [("Bolt hole X, Y from datum (10x)", "; ".join(f"{bx - x0:.2f}, {yt - by:.2f}" for bx, by in L["bolts"]))]
    blk_rows = [("Datum", "corner at upstream (-X) end, +Y side, top face (Z0)"),
                ("Throat width x depth", f"{m['throat_width']:.3f} x {m['throat_depth']:.3f}"),
                ("Exit width x depth", f"{m['exit_width']:.3f} x {m['exit_depth']:.3f}"),
                ("Exit/throat area ratio A/A*", f"{m['A_Astar']:.4f}"),
                ("Throat location X from datum", f"{0 - x0:.2f}"),
                ("Plenum W x L, corner R", f"{L['wp']:.1f} x {L['lp']:.1f}, R{p['plenum_fillet']:.1f}"),
                ("Converging half-angle, throat arc rc", f"{p['conv_half']:.0f} deg, R{L['rc']:.2f}"),
                ("O-ring groove width x depth", f"{p['groove_w']:.3f} x {p['groove_depth']:.3f} (Parker 2-xxx .103 CS gland)"),
                ("AIR INLET", f"{p['port']} from BOTTOM, drill {p['port_drill']:.3f} ({p['port_drill']/25.4:.4f} in) thru to plenum; X {inlet_x - x0:.2f}, Y {yt:.2f} from datum"),
                ("Bolt holes", f"10x 1/4-20 UNC-2B, drill #7 x {p['bolt_tap_depth']:.2f} deep, thread full depth")] + bolt_rows
    blk_notes = ["Channel surfaces: finish with 1/8 in flat end mill, no burrs; deburr the throat edges by hand lightly only.",
                 f"Air inlet: hand tap {p['port']} from the bottom face after machining; seal fitting with PTFE tape. Inlet shown blue in CAD.",
                 "Channel is open at the exit (+X) face. Do not chamfer the throat or exit edges.",
                 "CAM: setups O1x01 (top) and O1x02 (bottom face-off of 0.30 in grip). See setup sheets."]
    frm_rows = [("Window pocket (underside) corner R", f"R{p['pocket_corner_r']:.1f}, depth = MEASURED window thickness + 0.05 to 0.10 ({p['window_t'] + p['window_recess']:.3f} nominal)"),
                ("View opening corner R", f"R{p['pocket_corner_r']:.1f}, through, open at exit end"),
                ("Bolt clearance", f"10x F drill ({p['bolt_clear_d']:.3f}) thru, same pattern as block")] + bolt_rows
    win_rows = [("Window corner R", f"R{p['window_corner_r']:.1f} (4 places)"), ("Thickness", f"{p['window_t']:.2f} ({'3/4' if p['window_t'] > 15 else '1/2'} in cast acrylic sheet, nominal; measure before cutting the frame pocket)")]
    pages = [page(T, f"BLOCK {T}", f"{T}-1", "6061-T6 aluminum", f"{cad}/{T}_1_Block.step", blk_rows, blk_notes),
             page(T, f"FRAME {T}", f"{T}-2", "6061-T6 aluminum", f"{cad}/{T}_2_Frame.step", frm_rows,
                  ["Machine from underside first (O1x03), then face top to thickness (O1x04).", "Frame must land on the BLOCK, not the window. Before bolting, check 0.05-0.10 mm window clearance. Torque 1/4-20 bolts to 90 in-lb in a cross pattern (30, 60, 90)."]),
             page(T, f"WINDOW {T}", f"{T}-3", "Cast acrylic (PMMA), clear", f"{cad}/{T}_3_Window.step", win_rows,
                  ["Profile only (O1x05). Tape sheet to a sacrificial plate; keep protective film on.", "No holes: the frame lip retains the window; bolt load must not pass through it."])]
    css = """body{font-family:Arial;font-size:10px;margin:0} section{page-break-after:always;padding:6mm} body{font-size:9px}
.tb{border:1px solid #000;padding:4px;margin-bottom:4px} .views{display:flex;flex-wrap:wrap} .v{width:25%} .cap{font-weight:bold}
.v svg{width:100%;height:auto} .cols{display:flex;gap:12px} .cols>div{flex:1} table{border-collapse:collapse;width:100%;font-size:9px}
td,th{border:1px solid #999;padding:1px 4px;text-align:left} @page{size:letter landscape;margin:0}"""
    out = f"{ROOT}/deliverables/{T}_nozzle/Drawings"; os.makedirs(out, exist_ok=True)
    h = f"{out}/{T}_drawings.html"
    open(h, "w", encoding="utf-8").write(f"<!DOCTYPE html><html><head><meta charset=utf-8><style>{css}</style></head><body>{''.join(pages)}</body></html>")
    pdf = f"{out}/{T}_drawings.pdf"
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", __import__("pathlib").Path(h).as_uri(), "--user-data-dir=" + os.path.join(os.environ.get("TEMP", "."), "edge_pdf_profile_" + T)],
                   check=False, timeout=120, capture_output=True)
    __import__("time").sleep(8)
    print(T, os.path.exists(pdf), os.path.getsize(pdf) if os.path.exists(pdf) else 0)


if __name__ == "__main__":
    for T in sys.argv[1:] or ["S", "M", "L"]:
        tier(T)
