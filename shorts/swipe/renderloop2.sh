#!/bin/bash
cd ~/shorts/swipe
for i in $(seq 1 12); do
  QS="captions=1" RESUME=1 BUDGET=560 node render.mjs frames "820-1640" >> render2.log 2>&1
  [ $(ls frames | awk -F'[f.]' '$2>=820' | wc -l) -ge 821 ] && break
done
echo ALLDONE >> render2.log
