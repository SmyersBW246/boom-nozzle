# Fusion model: boom-nozzle Mach 1.7 planar nozzle

## Files
- `build_nozzle/build_nozzle.py` builds one Fusion design per tier (block, acrylic window, 6061 clamp frame), checks it, exports it and closes it.
- `build_nozzle/request.json` says what to build: `{"tiers":["S","M","L"], "tag":"base", "overrides":{"S":{"throat_width":4.5,"depth":7}}}`. Add `"keep_open": true` to a tier's overrides to leave that design open.
- `param_edit_test/param_edit_test.py` builds S, edits `depth` in the open design, checks the timeline stays healthy and the floor moves, writes `exports/param_edit_test.json`.
- `exports/<tier>_<tag>/` holds `nozzle_<tier>_<tag>.f3d`, `nozzle_<tier>_<tag>.step` and `build_report.json` (layout, measured channel, checks, PASS).

## How to run
Fusion open, ClaudeRunner add-in running (see `FILEHUB/fusion-runner/README.md`). From the FILEHUB folder:
```
"%USERPROFILE%\.venvs\cad\Scripts\python.exe" fusion-runner\run_fusion_script.py "<abs path>\boom-nozzle\fusion\build_nozzle\build_nozzle.py"
```
The script first closes any design it built earlier, and closes each new design after it is saved.

## Geometry
Plenum 7 h_t wide by (5 h_t + 10) mm long, 30 deg converging wall tangent to a throat arc of radius 2 h_t. S uses an 8 deg wedge diverger; M and L use the MOC minimum-length wall in `design/moc_wall_<T>.csv`, scaled by throat_width / h_t(design) and drawn as a polyline through the characteristic points (a fitted spline overshot about 3 mm near the sharp-corner throat). The exit is the block's downstream face.

## User parameters (editable in Fusion: Modify > Change Parameters)
| Name | Meaning |
|---|---|
| throat_width | throat height h_t in the sketch plane (mm) |
| depth | channel depth d (mm) |
| area_ratio | A/A* for Mach 1.7 (1.3376) |
| conv_half, div_half | converging half-angle, wedge half-angle for S (deg) |
| plenum_fillet | plenum corner radius |
| seal_offset, groove_w, groove_depth, groove_corner_r | O-ring groove: offset from the plenum wall, Parker Design Chart 4-2 width and depth for a .103 cord in gas service, inside corner radius (>= 3 x cord) |
| window_t, window_recess, frame_over | acrylic window thickness, clearance between window and frame lip (frame lands on the block, not the window), frame thickness above the window |
| block_h | block height |
| bolt_tap_d, bolt_tap_depth, bolt_clear_d | 1/4-20: #7 tap drill and depth, F clearance drill in the frame |
| port_drill | NPT tap drill for the inlet |
| tap_d, tap_cb_d, tap_land | pressure taps (suppressed): floor hole, 1/16 in tube bore, land length |
| r_c | throat arc radius = 2 * throat_width |

Throat and depth edits regenerate the whole model (checked: S 4.5x7, M 5.5x9, and a live `depth` edit, all PASS).

## Results (2026-12-20)
| Tier | Throat (mm) | A/A* error | PASS |
|---|---|---|---|
| S | 4.000 x 6.000 | -0.026% | yes |
| M | 5.000 x 8.000 | -0.004% | yes |
| L | 7.000 x 9.000 | -0.005% | yes |
