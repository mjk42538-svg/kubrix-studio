#!/bin/bash
cd ~/shorts/hush2
for i in $(seq 1 30); do
  QS="captions=1" RESUME=1 BUDGET=560 node render.mjs frames "1875-3749" >> render_1875.log 2>&1
  tail -1 render_1875.log | grep -q "done 0 frames" && break
done
echo ALLDONE >> render_1875.log
