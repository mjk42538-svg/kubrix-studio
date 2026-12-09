#!/bin/bash
cd ~/shorts/mirror1
for i in $(seq 1 60); do
  QS="captions=1" RESUME=1 BUDGET=560 node render.mjs frames "0-1951" >> render_0-1951.log 2>&1
  tail -1 render_0-1951.log | grep -q "done 0 frames" && break
done
echo ALLDONE >> render_0-1951.log
