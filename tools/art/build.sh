#!/bin/bash
# 렌더 결과(ART_OUT)를 게임 에셋으로 굽는다: ./build.sh   (임시 폴더는 $ART_OUT/px)
set -e; cd "$(dirname "$0")"; export ART_OUT=${ART_OUT:-$PWD/out}; A=../../assets; T=$ART_OUT/px; mkdir -p "$T"
python3 pixelize.py b2 $A/buildings --palette own --soft 1.6 --seat --no-shadow & python3 pixelize.py monsters $A/monsters --palette own & python3 pixelize.py units "$T/units" --palette units &
wait
python3 city.py $A/board data props ground; python3 city.py $A/board walls; python3 folk_sheet.py $A "$T/units"  # TEX=질감 사진 폴더(CREDITS.md) 필요. walls는 ground가 만든 나무 목록을 읽는다
python3 light_sheet.py $A  # 시간대별 그림자·저녁빛·불빛(light.py 렌더가 있어야 한다)
python3 items_sheet.py "$ART_OUT/items" $A/ui ${PH:+"$PH"}  # PH=@iconify-json/ph의 icons.json (기호 아이콘과 icons.css를 다시 만들 때만)
python3 worldmap.py $A/worldmap soil; python3 worldmap.py $A/worldmap sprites; python3 worldmap.py $A/worldmap scenes  # 정복 맵 땅·성·산(peaks.py 렌더)과 침략 도시 20장. sprites는 data/worldmap.js도 함께 쓴다
python3 slash.py $A/ui/slash.webp  # 전투 칼자국
python3 fall_sheet.py ../..  # 쓰러지는 동작 띠와 data/falls.js(fall.py 렌더가 있어야 한다)
