#!/bin/bash
# 사용법: BL=<blender 경로> ./render.sh buildings.py [이름...]   — CPU 수만큼 나눠 병렬 렌더
cd "$(dirname "$0")"; script=$1; shift; n=$(nproc)
for i in $(seq 0 $((n-1))); do SHARD=$i/$n "$BL" -t 1 -b --python "$script" -- "$@" 2>&1 | grep -E "Error:|rror:|line [0-9]+|SHOT" | grep -v "Not freed" & done; wait
