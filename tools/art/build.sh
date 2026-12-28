#!/bin/bash
# 렌더 결과(ART_OUT)를 게임 에셋으로 굽는다: ./build.sh   (임시 폴더는 $ART_OUT/px)
set -e; cd "$(dirname "$0")"; export ART_OUT=${ART_OUT:-$PWD/out}; A=../../assets; T=$ART_OUT/px; mkdir -p "$T"
python3 pixelize.py buildings $A/buildings & python3 pixelize.py monsters $A/monsters --palette own & python3 pixelize.py castles $A/worldmap & python3 pixelize.py units "$T/units" --palette units &
python3 pixelize.py icons24 "$T/i24" --palette icons --no-shadow & python3 pixelize.py icons16 "$T/i16" --palette icons --no-shadow & python3 city.py $A/board & wait
python3 ui.py "$T/i24" "$T/i16" "$T/units" $A
