#!/bin/bash
# L-tier CFD batch run in parallel with the M batch (8 SU2 threads). batch_ML.sh skips cases this one has done or is running.
cd "$(dirname "$0")/../.."
export SU2_THREADS=8
PY=tools/venv-cfd/Scripts/python.exe; T=L; LOG=sim/cfd/L/rans_batch.log
for c in "EULER 57.843 mesh_fine euler_design 8000" "RANS 57.843 mesh_fine rans_design_fine 12000" "RANS 57.843 mesh_coarse rans_design_coarse 12000" "RANS 5 mesh_fine rans_p5_fine 12000" "RANS 100 mesh_fine rans_p100_fine 12000"; do
  set -- $c; date >> $LOG
  $PY sim/cfd/run_case.py $T $1 $2 sim/cfd/$T/$3.su2 $4 $5 >> $LOG 2>&1
done
