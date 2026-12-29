# Mach 1.7 supersonic air nozzle

![Large nozzle at 100 psig, simulated air speed](portfolio/img/hero_mach_L_p100.png)

A flat air nozzle that narrows and then widens to push shop air past the speed of sound, with a clear window so a light-and-mirror camera setup can show the shock waves. It comes in three sizes (S, M, L), designed for exit Mach 1.70, which is 1.7 times the speed of sound, at 57.8 psig supply. The project went from hand calculations of the airflow to Fusion CAD, CNC programs for a Haas VF-1, 2-D flow simulation (CFD) in SU2 and stress simulation (FEA) in CalculiX.

- **[Live project page and interactive simulator](https://smyersbw246.github.io/boom-nozzle/)**
- It has been designed, simulated and programmed for the mill, and nothing has been cut or tested yet
- Results: [S](sim/RESULTS_S6.md), [M](sim/RESULTS_S7.md), [L](sim/RESULTS_S8.md)
- Open issues: [OPEN_ISSUES.md](OPEN_ISSUES.md), which also lists what has to be checked before the first cut

## Why the G-code gets its own check

Fusion reported the first CNC programs as good, and they had two faults that would have scrapped the parts. The frame program never cleared the window pocket on its underside, and the block program skipped the O-ring groove. [`cam/check_cut_shape.py`](cam/check_cut_shape.py) plays each program on a height map of the stock and compares the result with the STEP model. It finds both faults in the old programs, and all nine corrected block, frame and window programs match the CAD. It does not check for holder or clamp collisions, so those still have to be simulated in Fusion before the first cut.

![CNC toolpaths for the large nozzle](portfolio/img/toolpaths_L.png)

## How AI was used

This is a personal project. I set the design goals and made the design calls that came up, such as how to stop the bolts from crushing the window. An AI coding assistant wrote the scripts. A second AI model reviewed each stage before the next one started, and its verdicts are in [REVIEWS.md](REVIEWS.md). The assumptions behind the numbers are in [ASSUMPTIONS.md](ASSUMPTIONS.md).

## Layout

| Folder | What is in it |
|---|---|
| `research/` | notes and the peer-reviewed sources used |
| `design/` | design basis and the 1-D calculator (`design_calc.py`) |
| `fusion/` | Fusion API build scripts and the build reports for each size |
| `cam/`, `deliverables/` | CAM plans, setup sheets and posted G-code for each size |
| `sim/cfd/` | SU2 cases, meshing (`mesh_nozzle.py`) and the runner (`run_case.py`) |
| `sim/fea/` | CalculiX window and block models (`cover_ccx.py`, `block_ccx.py`) |
| `sim/app/` | browser simulator (1-D physics calibrated to the CFD and FEA) |
| `site/` | portfolio page and the interactive nozzle lab |
| `portfolio/` | render scripts and images |

Large solver outputs (meshes, .vtu fields, .frd results) and CAD binaries are not in the repo. Rerun the scripts to regenerate them.

## Key results

| Size | Throat (mm) | Simulated exit Mach | Mass flow vs textbook value | Window SF at 125 psig | Block SF at 125 psig |
|---|---|---|---|---|---|
| S | 2.0 | 1.681 | -0.8 % | 15.8 | 2.2 |
| M | 2.5 | 1.680 | -0.7 % | 11.8 | 2.3 |
| L | 3.5 | 1.681 | -0.7 % | 13.4 | 2.6 |

Throat values are the 2-D half-heights used in the CFD. SF is the safety factor. The block values come from the 2026-12-22 stress runs on the rebuilt design, listed under item 9 in [OPEN_ISSUES.md](OPEN_ISSUES.md), and sections 5 and 6 of the results files still show the older bolt clamp. The other numbers and the simulation settings are in the results files.
