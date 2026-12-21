# S4 CAM plan (written 2026-12-20 15:40 ET, before any toolpaths)

## Parts per tier (from fusion/exports/<T>_base/build_report.json)
- Block_<T> (6061): top setup = face, outside profile, channel pocket (plenum + converger + throat + diverger, open at exit face), O-ring groove, 10x 1/4-20 tapped holes (#7 drill, 0.6 in). Bottom setup = face to 1.000 in, inlet NPT tap drill (S 1/4 NPT 7/16 in, M 3/8 NPT 37/64 in, L 1/2 NPT 23/32 in) up into the plenum floor; NPT hand tap.
- Frame_<T> (6061): underside window pocket (depth window_t - frame_gap), view opening through (U, open at the exit end), 10 F clearance holes, outside profile.
- Window_<T> (acrylic): outside profile only (no holes).
- Pressure taps stay suppressed: no CAM.

## DFM findings that need a build_nozzle.py change BEFORE CAM (then rebuild S, M, L and re-check PASS)
1. Frame window pocket and view opening are sharp-cornered rectangles: no end mill can cut them. Add corner radius: window corners R 3.0 mm (convex, any tool), frame pocket and view opening corners R 3.5 mm. 3/16 flat (r 2.38 mm) passes TOOL-02 (r <= 0.9 x 3.5 = 3.15).
2. O-ring groove width 3.1115 mm (0.1225 in) is narrower than the smallest flat end mill (1/8 in = 3.175). Set groove_w = 0.125 in (Parker Design Chart 4-2 gas range .120-.125, upper limit, research/sources_S2.md R6) and cut it as a 1/8 in slot, depth 0.077 in in 2 step-downs. Flag in OPEN_ISSUES: a 3/32 in flat contour would hold the width better if the lab has one.

## Tools (PDL known 7 + A2 defaults; anything else is catalog, flag TOOL-11)
- Face: LAB-TUT-FM3 (3 in face mill) or LAB-TUT-EM1 (1 in flat) for small blocks.
- Rough outside profile, plenum: LAB-TUT-EM3-8 (3/8 flat, r 4.76 mm, cannot finish the 4 mm plenum fillets).
- Plenum fillets R 4 mm: TOOL-02 needs r <= 3.6 mm -> LAB-TUT-EM3-16 (3/16 flat) for S/M/L walls.
- Throat channel: width S 4.0, M 5.0, L 7.0 mm. 3/16 (4.76) only fits L. S and M need the A2 default 1/8 flat (3.175, 3/8 in flute; depths 6/8/9 mm fit under 9.5 mm flute). TOOL-03/10: no adaptive helix in the throat, use 2D contour with the 1/8.
- Groove: 1/8 flat slot (A2 default).
- Spot: LAB-TUT-CD3. Drills #7 and F, 7/16 in and 1/2 NPT tap drill (23/32 in), 1/4-20 tap: catalog (TOOL-11 flag), name them in the tool list.
- Acrylic window: 3/8 flat profile, low-chipload acrylic speeds (material 'acrylic' if in materials.json, else note).

## Method
- Feeds/speeds: build part JSONs (cam/<T>/<part>.json, CAM Tutor Feature schema in camtutor/models.py) and run the planner from Python with CAMTUTOR_SHOP=bucknell_pdl, writing the plan markdown to cam/<T>/ (do NOT run `python -m camtutor plan`: it writes into cam-tutor/reports, which is read-only for this project). Cite its ops/rules; explain departures.
- Fusion: fusion/cam_nozzle/cam_nozzle.py opens nozzle_<T>_base.f3d, creates setups/ops via adsk.cam (patterns in cam-tutor/fusion_addin/CAMTutor_Dev/fusion_build.py: _tool_json + Tool.createFromJson, setups.createInput, operations.createInput, generateToolpath; post with PostProcessInput like fusion_export.py, post haas.cps pre-NGC), simulates, posts cam/<T>/*.nc, saves nozzle_<T>_cam.f3d, closes docs.
