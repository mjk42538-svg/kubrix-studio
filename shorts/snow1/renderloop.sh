#!/bin/bash
cd ~/shorts/snow1
N=$(python3 -c "import json;print(json.load(open('work/timing_v2.json'))['frames']-1)")
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16; do
  QS="captions=1" RESUME=1 BUDGET=560 node render.mjs frames "0-$N" >> render.log 2>&1
  [ $(ls frames | wc -l) -gt $N ] && break
done
echo ALLDONE >> render.log
