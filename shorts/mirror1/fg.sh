#!/bin/bash
cd ~/shorts/mirror1
QS="captions=1" RESUME=1 BUDGET=530 node render.mjs frames "0-1951" >> fg_a.log 2>&1 &
QS="captions=1" RESUME=1 BUDGET=530 node render.mjs frames "1952-3904" >> fg_b.log 2>&1 &
wait
ls frames | wc -l
