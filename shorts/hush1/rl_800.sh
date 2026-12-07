#!/bin/bash
cd ~/shorts/hush1
for i in $(seq 1 20); do
  QS="captions=1" RESUME=1 BUDGET=560 node render.mjs frames "800-1600" >> render_800.log 2>&1
  grep -q "^done" <(tail -1 render_800.log) && tail -1 render_800.log | grep -q "done 0 frames" && break
done
echo ALLDONE >> render_800.log
