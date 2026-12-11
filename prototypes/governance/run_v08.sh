#!/bin/bash
# #291 batch plan: stub S1–S4, S11, S12 and coupled S13–S16 (spec-literal and the G-36 candidate), 4 at a time.
cd "$(dirname "$0")"; mkdir -p out
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
jobs=(
 "S14 --seed 14 --variant lit" "S14 --seed 14 --variant cand" "S16 --seed 16 --variant lit" "S16 --seed 16 --variant cand"
 "S15 --seed 15 --variant lit" "S15 --seed 15 --variant cand" "S13 --seed 13 --variant lit" "S13 --seed 13 --variant cand"
 "S1 --seed 1" "S4 --seed 4" "S2 --seed 2" "S11 --seed 11" "S12 --seed 12" "S3 --seed 3"
)
printf '%s\n' "${jobs[@]}" | xargs -P 4 -I{} sh -c 'python run_batch.py {} > "out/$(echo {} | tr " " "_").log" 2>&1'
