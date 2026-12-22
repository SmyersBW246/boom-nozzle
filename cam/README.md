# Mach 1.7 nozzle, machining package

There is one folder per size (S_nozzle, M_nozzle, L_nozzle). Each folder has everything needed to cut that size on the PDL Haas mill.

| Folder | What is in it |
|---|---|
| CAD | `<T>_0_Assembly.f3d` (block, frame and window together), `<T>_1_Block.f3d`, `<T>_2_Frame.f3d`, `<T>_3_Window.f3d`, plus a STEP copy of each. Double-click an .f3d to open it in Fusion, or use File > Open > Open from my computer. |
| CAM | `<T>_4_CAM_toolpaths.f3d` has the five setups with all toolpaths. Open it, go to the Manufacture workspace, select a setup and press Simulate. |
| NC_programs | Haas G-code, one program per setup, posted with the Fusion `haas.cps` post in inches. |
| Setup_sheets | Fusion setup sheets (HTML) with the stock size, WCS, tool list and every operation's feed and speed. |
| Drawings | `<T>_drawings.pdf`, one sheet each for the block, frame and window, with views, the hole table and notes. |

The air inlet is a tapered pipe thread drilled up from the bottom of the block into the middle of the plenum. It is 1/4 NPT on S, 3/8 NPT on M and 1/2 NPT on L. It is colored blue in the CAD. Its position is given in the drawing table under AIR INLET.

## Order of work for one size

| Program (S / M / L) | Part, setup | What it does |
|---|---|---|
| O1001 / O1011 / O1021 | Block, top up | Face, rough the outline and plenum, rest-rough the channel with the 3/16 and 1/8 end mills, finish the channel floor and walls and the O-ring groove, finish the outline, spot, drill and rigid-tap the ten 1/4-20 holes, drill the inlet tap drill through. |
| O1002 / O1012 / O1022 | Block, flipped | Face off the 0.30 in of grip stock to the 1.000 in thickness. Then hand-tap the NPT inlet from this face. |
| O1003 / O1013 / O1023 | Frame, underside up | Face, rough and finish the window pocket, view opening and outline, spot and drill the ten F clearance holes. |
| O1004 / O1014 / O1024 | Frame, flipped | Face off the 0.30 in grip stock. |
| O1005 / O1015 / O1025 | Window, acrylic | Cut the outline in two passes. Tape the sheet to a scrap plate and leave the protective film on. |

Stock for the block and frame is the part outline plus 0.25 in in X and Y, plus 0.05 in on top and 0.30 in under the part for the vise to hold. Clamp at most 0.25 in of the stock in the jaws so the outline cut, which goes 0.05 in below the part bottom, stays clear of them. The WCS is the top corner of the stock (Fusion "top 1" box point), as shown on each setup sheet.

## Tools (CAM Tutor format, shop bucknell_pdl)

| T | Tool | Source | Used for |
|---|---|---|---|
| 1 | LAB-TUT-FM3, 3 in face mill | PDL crib | Facing, all face-offs |
| 2 | LAB-TUT-EM1, 1 in flat | PDL crib | Block rough and finish outline |
| 3 | 3/8 in flat (EM3-8) | PDL crib | Frame rough and floor finish, window outline |
| 4 | LAB-TUT-EM3-16, 3/16 in flat | PDL crib | Channel and frame corner rest rough, frame walls |
| 5 | 1/8 in flat, 3/8 in flute | A2 default | Throat and diverger rest rough, channel floor and walls, O-ring groove |
| 6 | LAB-TUT-CD3, 1/4 in 90 deg spot drill | PDL crib | Spot all holes |
| 7 | #7 drill (0.201 in) | Catalog, TOOL-11 | 1/4-20 tap drill |
| 8 | 1/4-20 tap (TP-1420) | Catalog, TOOL-11 | Rigid tap, block |
| 9 | Inlet tap drill, 7/16 in (S), 37/64 in (M), 23/32 in (L) | Catalog, TOOL-11 | NPT tap drill |
| 10 | F drill (0.257 in) | Catalog, TOOL-11 | Frame clearance holes |

The planner's own plans in `cam/<T>/` sometimes pick a different tool for one feature (for example EM3-8 for the M block floor finish). I merged those into the ten tools above so each size uses the same tool numbers. Each folder also has `Tool_list_<T>.csv` with the same table.

CAM Tutor flags tools 7 to 10 with TOOL-11 because they are not in the known PDL crib. They are standard jobber drills and a standard tap, so check that the lab has them before cutting.

## Feeds and speeds

Speeds and feeds come from the CAM Tutor planner run with `CAMTUTOR_SHOP=bucknell_pdl`. The plans are in `cam/<T>/nozzle_<part>_<T>_plan.md`, with the rule that set each number.

| Operation | Tool | rpm | ipm | Source |
|---|---|---|---|---|
| Face | FM3 | 1019 | 35.7 | Planner |
| Rough outline and plenum | EM1 | 1146 | 37.0 | Planner |
| Finish outline | EM1 | 1146 | 48.1 | Planner |
| Rest rough channel, frame corners | EM3-16 | 6112 | 32.0 | Planner (frame plan) |
| Frame walls finish | EM3-16 | 6112 | 41.6 | Planner |
| Throat and diverger rest rough | 1/8 flat | 7500 | 17.3 | Planner rate for the channel slot |
| Channel floor finish | 1/8 flat | 7500 | 11.2 | Planner floor-finish rate |
| Channel walls finish | 1/8 flat | 7500 | 35.2 | Planner wall-finish rate |
| O-ring groove, two passes on its centre-line | 1/8 flat | 7500 | 17.3 | Same rate as the channel slot rough |
| Spot | CD3 | 4584 | 22.9 | Planner |
| #7 drill | DR-7 | 5701 | 22.9 | Planner, HSS at 300 SFM (PAR-01) |
| 1/4-20 rigid tap | TP-1420 | 600 | 30.0 | Planner, 600 rpm x 0.050 in pitch (PAR-10) |
| Inlet drill | 7/16, 37/64, 23/32 | 2619, 1981, 1594 | 22.9 | 300 SFM HSS, same rule as PAR-01 |
| F drill | DR-F | 4459 | 22.9 | Planner |
| Frame rough and floor | EM3-8 | 3000 | 22.5, 18.1 | 300 SFM HSS (PAR-01), see below |
| Window outline (acrylic) | EM3-8 | 3000 | 24.0 | Estimate, see below |

7500 rpm is the planner's spindle cap for the small end mills, so the 1/8 and 3/16 tools run at a chip load the planner reduced to fit.

## Where this package departs from CAM Tutor

1. The channel and O-ring groove are finished with the A2 default 1/8 in flat end mill. The planner picked a 3/32 and a 1/16 catalog end mill. The 1/8 tool fits because the groove was widened to 0.125 in (still inside Parker Design Chart 4-2 for the .103 cross-section gas gland), and its 1.59 mm radius is below 0.9 times the smallest concave radius in the channel (TOOL-02). A 3/32 tool would hold the groove width better if the lab has one (OPEN_ISSUES item 6).
2. The inlet is drilled from the top through the plenum floor in the first block setup. For M and L the planner milled it with an adaptive circle. A drilled tap drill gives the round, straight hole the NPT tap needs.
3. The frame is cut from its underside first because the pocket, view opening and holes all open to that side, so one setup reaches them all.
4. The frame roughing and the acrylic window use speeds I set by hand. The frame rough first ran at 4000 rpm, which is about 390 SFM on an HSS tool, so I dropped it to 3000 rpm to stay at the planner's 300 SFM HSS rule (PAR-01) and scaled the feed by the same ratio. The planner returned no tool for the window (DFM-01, no tool in its list reaches 0.5 in deep in acrylic), so the 3/8 flat runs at 3000 rpm and 24 ipm, about 0.004 in per tooth on a 2-flute tool, which is a common low-chip-load acrylic setting that avoids melting.
5. Each block and frame has a second face-off setup. The planner assumes stock that is already at thickness. Here the stock is left 0.30 in thick for the vise, so the outline can be cut full depth without hitting the jaws.

## Checks done and still to do

Every operation in all fifteen setups generated in Fusion with no errors or warnings. The Fusion API cannot run the stock simulation with collision checking, so open the CAM file and run Simulate with Collisions on for each setup once before cutting. The `haas.cps` post maps some rapid moves to G1 F500 (noted in each program header), which is its default safe setting.
