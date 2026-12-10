#!/bin/bash
# Full 3D rebuild after model changes: prep, bake (ground, west, east), post, export, textures.
cd /tmp/claude-0/s/824075182483/scratchpad/rp
PY=../bvenv/bin/python
T0=$(date +%s); t(){ echo "STEP $1 $(( $(date +%s) - T0 ))s"; }
$PY lm_prep.py > lm_prep2.log 2>&1; grep -E "^LM|Error|Traceback" lm_prep2.log | tail -25; t prep
$PY lm_bake.py -- LM_G 2048 128 bake/G 2>&1 | grep -E "^BK|Error|Traceback"; t G
$PY lm_bake.py -- LM_W 4096 128 bake/W 2>&1 | grep -E "^BK|Error|Traceback"; t W
$PY lm_bake.py -- LM_E 4096 128 bake/E 2>&1 | grep -E "^BK|Error|Traceback"; t E
python3 lm_post.py bake/G G 2048 1024 2>&1 | tail -3; python3 lm_post.py bake/W W 4096 2048 2>&1 | tail -3; python3 lm_post.py bake/E E 4096 2048 2>&1 | tail -3; t post
$PY lm_export.py 2>&1 | grep -E "^EX hero|Error|Traceback|EX.*total|written" | tail -8; t export
python3 tex_conv.py 2>&1 | tail -3; t tex
echo REBUILD_DONE
