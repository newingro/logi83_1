#!/bin/bash
cd /tmp/claude-0/s/824075182483/scratchpad/rp
PY=../bvenv/bin/python
# G already baked
$PY lm_bake.py -- LM_W 4096 128 bake/W 2>&1 | grep -E "^BK|Error|Traceback"
$PY lm_bake.py -- LM_E 4096 128 bake/E 2>&1 | grep -E "^BK|Error|Traceback"
echo BAKEDONE
