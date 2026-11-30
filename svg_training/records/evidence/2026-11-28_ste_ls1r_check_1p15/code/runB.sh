#!/bin/bash
P4=$(dirname "$(readlink -f "$0")")
$P4/dispatch_gpu.sh $P4/jobs6.txt 6 && $P4/dispatch.sh $P4/jobs7.txt 4
