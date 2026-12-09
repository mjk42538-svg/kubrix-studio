#!/bin/bash
cd ~/shorts/mirror1
for i in $(seq 1 60); do
  QS="captions=1" RESUME=1 BUDGET=560 node render.mjs frames "1952-3904" >> render_1952-3904.log 2>&1
  tail -1 render_1952-3904.log | grep -q "done 0 frames" && break
done
echo ALLDONE >> render_1952-3904.log
