#!/bin/bash
# S7/S8 CFD batch: waits for the S 100 psig run, then runs M and L cases one at a time.
cd "$(dirname "$0")/../.."
PY=tools/venv-cfd/Scripts/python.exe
until [ -f sim/cfd/S/rans_p100_fine/result.json ]; do sleep 30; done
for T in M L; do
  LOG=sim/cfd/$T/rans_batch.log
  for c in "EULER 57.843 mesh_fine euler_design 8000" "RANS 57.843 mesh_fine rans_design_fine 12000" "RANS 57.843 mesh_coarse rans_design_coarse 12000" "RANS 5 mesh_fine rans_p5_fine 12000" "RANS 100 mesh_fine rans_p100_fine 12000"; do
    set -- $c
    date >> $LOG
    $PY sim/cfd/run_case.py $T $1 $2 sim/cfd/$T/$3.su2 $4 $5 >> $LOG 2>&1
  done
done
date >> sim/cfd/L/rans_batch.log; echo ALLDONE >> sim/cfd/L/rans_batch.log
