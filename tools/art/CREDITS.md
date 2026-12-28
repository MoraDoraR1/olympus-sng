# 3D 재료 출처

몬스터·인물은 아래 공개 모델을 재료로 자세를 잡고 조립해 렌더한 것이다. 모두 CC0(출처 표기 없이 상업 이용 가능)이며, 받은 원본은 저장소에 넣지 않는다.

| 재료 | 출처 | 쓰는 곳 |
|---|---|---|
| 사람 기본 메시·체형 모핑·뼈대, 피부 텍스처 | MakeHuman Community (MPFB2 에셋, makehuman_system_assets) | 사람 몸을 가진 모든 몬스터(미노타우로스·켄타우로스·고르곤·사티로스·하피·키클롭스·라미아·엠푸사·메두사·에키드나·티폰·크로노스·기간테스·우라노스) |
| bull_head | Poly Haven | 미노타우로스 머리 |
| wolf-1 | OpenGameArt | 케르베로스, 그리핀의 몸통 |
| rigged-horse | OpenGameArt | 켄타우로스 말 몸 |
| crab | OpenGameArt | 카르키노스의 몸통과 다리(집게는 직접 모델링) |

## 건물·지형·소품의 질감

`real.py`·`city.py`가 읽는 질감 사진은 전부 Poly Haven(CC0)의 1k 디퓨즈다. 저장소에는 넣지 않으며, `<이름>.jpg`로 한 폴더에 받아 `TEX` 환경 변수로 알려 준다.

| 쓰는 곳 | 이름 |
|---|---|
| 돌벽·석재·바위 | white_sandstone_blocks_02, old_stone_wall, rustic_stone_wall, rock_face_03 |
| 회벽·흙벽 | worn_plaster_wall, damaged_plaster, brown_mud_dry |
| 목재·이엉 | rough_wood, weathered_planks, bark_brown_02, thatch_roof_angled |
| 땅 | leafy_grass, sparse_grass, withered_grass, dirt_floor, farm_soil, cobblestone_floor_08 |

건물·나무·사람의 모양은 모두 스크립트로 직접 모델링했다.

## 화면 아이콘과 글꼴

- 자원·아이템·메뉴 아이콘: `items.py`에서 직접 모델링. 질감은 위 표와 Poly Haven(CC0) rough_linen, marble_01.
- 영웅 메뉴 아이콘: 게임의 제우스 일러스트에서 얼굴을 잘라 메달로 만든 것(`picked/hero_face.png`).
- 닫기·확대·잠금 등 기호: Phosphor Icons (MIT, https://github.com/phosphor-icons/core).
- 글꼴: Pretendard (SIL OFL 1.1, © 2021 Kil Hyung-jin). 라이선스 전문은 `assets/fonts/pretendard/LICENSE.txt`.

## 그 밖

뱀 몸·날개·머리카락·털·옷·무기와 히드라·카오스는 `monsters.py`에서 직접 모델링했다.

이용 조건이 분명하지 않은 자료(threedscans.com 등)와 CC-BY 팩은 쓰지 않는다.

`picked/`의 그림은 사용자가 고른 시안의 픽셀 원본이다. `pixelize.py --palette own`이 렌더 위에 그대로 덮어쓰므로 다시 구워도 바뀌지 않는다.
