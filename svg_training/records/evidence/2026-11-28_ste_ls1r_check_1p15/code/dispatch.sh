#!/bin/bash
# usage: dispatch.sh <jobs file> <parallel jobs>   (section 2 check of LS1R_BUILD_1P15_PLAN.md, scratch)
# each line: <log name> <script.py> [args...]; runs from svg_training/, 6 threads a job, logs in the run folder.
# Not launched by the builder: step 2 waits for the collection (and 4 x 6 only after the run 0 ceilings end), step 3 for step 2.
P4=$(dirname "$(readlink -f "$0")")
RUN=runs/2026-11-28_ste_ls1r_check_1p15
JOBS=$(readlink -f "$1"); PAR=${2:-2}
mkdir -p $RUN/logs
cd ~/AirStack-starling-max2-dev/svg_training
run1() { set -- $1; n=$1; shift; env -u PYTHONPATH CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=6 MKL_NUM_THREADS=6 \
  PYTHONPATH=source:$P4 ~/miniconda3/envs/env_isaaclab/bin/python -u $P4/"$@" > $RUN/logs/$n.log 2>&1
  echo "$(date +%H:%M) end $n $?" >> $RUN/logs/dispatch_$(basename $JOBS .txt).log; }
export -f run1; export P4 RUN JOBS
echo "$(date +%H:%M) start $JOBS x$PAR" >> $RUN/logs/dispatch_$(basename $JOBS .txt).log
xargs -P "$PAR" -I{} bash -c 'run1 "{}"' < "$JOBS"
echo "$(date +%H:%M) all done" >> $RUN/logs/dispatch_$(basename $JOBS .txt).log
