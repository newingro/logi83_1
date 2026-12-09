#!/bin/bash
cd /tmp/claude-0/s/824075182483/scratchpad/rp
export META=meta_fine.json
../bvenv/bin/python render.py -- d $(cat ../vid/sched_d.txt) out_df 12 100 2>&1 | grep --line-buffered -E "FRAME|Error|Traceback"
../bvenv/bin/python render.py -- m $(cat ../vid/sched_m.txt) out_mf 12 100 2>&1 | grep --line-buffered -E "FRAME|Error|Traceback"
echo ALLDONE
