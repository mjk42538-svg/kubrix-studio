#!/bin/bash
cd ~/shorts/swipe
N=1640
for i in $(seq 1 20); do
  QS="captions=1" RESUME=1 BUDGET=560 node render.mjs frames "0-$N" >> render.log 2>&1
  [ $(ls frames | wc -l) -gt $N ] && break
done
echo ALLDONE >> render.log
