# Mach 1.7 supersonic air nozzle

![Large nozzle at 100 psig, simulated air speed](portfolio/img/hero_mach_L_p100.png)

A flat air nozzle that narrows and then widens to push shop air past the speed of sound, with a clear window so a light-and-mirror camera setup can show the shock waves. It comes in three sizes (S, M, L), designed for exit Mach 1.70, which is 1.7 times the speed of sound, at 57.8 psig supply. The project went from hand calculations of the airflow to Fusion CAD, CNC programs for a Haas VF-1, 2-D flow simulation (CFD) in SU2 and stress simulation (FEA) in CalculiX.

- Live project page and interactive simulator, in the `site/` folder and published with GitHub Pages
- Report: [report/Nozzle_Report.pdf](report/Nozzle_Report.pdf), 4 pages
- Results: [S](sim/RESULTS_S6.md), [M](sim/RESULTS_S7.md), [L](sim/RESULTS_S8.md)
- Open issues: [OPEN_ISSUES.md](OPEN_ISSUES.md). The bolt clamping force over-stresses the acrylic window (#9), so fix that before the first build.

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
| `report/` | the 4-page report and its build script |

Large solver outputs (meshes, .vtu fields, .frd results) and CAD binaries are not in the repo. Rerun the scripts to regenerate them.

## Key results

| Size | Throat (mm) | Simulated exit Mach | Mass flow vs textbook value | Window SF at 125 psig | Block SF at 125 psig (1 mm depth) |
|---|---|---|---|---|---|
| S | 2.0 | 1.681 | -0.8 % | 15.8 | 2.6 |
| M | 2.5 | 1.680 | -0.7 % | 11.8 | 2.5 |
| L | 3.5 | 1.681 | -0.7 % | 13.4 | 2.8 |

Throat values are the 2-D half-heights used in the CFD. Full numbers and simulation settings are in the results files.
