#!/bin/bash
cd ~/shorts/echo1
for i in $(seq 1 40); do
  QS="captions=1" RESUME=1 BUDGET=560 node render.mjs frames "0-1938" >> render_0-1938.log 2>&1
  tail -1 render_0-1938.log | grep -q "done 0 frames" && break
done
echo ALLDONE >> render_0-1938.log
