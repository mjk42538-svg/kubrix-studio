#!/bin/bash
cd ~/shorts/promo1
QS="captions=1" RESUME=1 BUDGET=540 node render.mjs frames "1261-1465,2613-2930" >> fg_a.log 2>&1 &
QS="captions=1" RESUME=1 BUDGET=540 node render.mjs frames "1466-2612" >> fg_b.log 2>&1 &
wait
ls frames | wc -l
