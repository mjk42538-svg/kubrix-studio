#!/bin/bash
cd ~/shorts/hush1
for i in $(seq 1 20); do
  QS="captions=1" RESUME=1 BUDGET=560 node render.mjs frames "0-799" >> render_0.log 2>&1
  grep -q "^done" <(tail -1 render_0.log) && tail -1 render_0.log | grep -q "done 0 frames" && break
done
echo ALLDONE >> render_0.log
