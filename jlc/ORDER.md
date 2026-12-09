# JLC3DP 주문 가이드 (moNa2용 KLP Lame 키캡)

이 폴더의 STL은 JLC3DP에 그대로 올릴 수 있습니다. 파일마다 키캡 여러 개가 작은 연결대(러너)로 이어진 하나의 솔리드입니다.

## 지금 주문할 세트: `full_set_saddle_16.5x16.5/`

테스트 키트 결과(2026-11-14)를 반영한 세트입니다.
- 크기 16.5 mm: 상하좌우 간섭 없음.
- 스템 3번(원본 굵기): 두 재질 모두 딱 맞음. 그래서 다리는 바꾸지 않았습니다.
- 홈잉은 큰 점 3개(지름 1.0 mm, 높이 0.3 mm). 홈 줄에 맞춰 Saddle 캡 위에 올렸습니다.
- 홈 줄은 Saddle.

| 파일 | 내용 |
|---|---|
| `1_SaddleTiltedx9.stl` | Saddle Tilted 9개 |
| `2_SaddleTiltedx9.stl` | Saddle Tilted 9개 |
| `3_Saddlex9.stl` | Saddle 9개 |
| `4_Saddlex9.stl` | Saddle 9개 |
| `5_Thumbx9.stl` | Thumb 9개 |
| `6_SaddleTiltedx2_SaddleHomingDotsx2_SaddleHomingBarx2_SaddleHomingBarLowx2.stl` | Saddle Tilted 2개, Saddle 홈잉 3종 각 2개 (큰 점, 막대, 짧은 막대) |
| `7_Normalx9.stl` | Normal 9개 |

합계 62개: Saddle Tilted 20, Saddle 18, Saddle 홈잉 6, Thumb 9, Normal 9. 파일마다 수량 1개로 주문하세요.

- **Saddle 홈잉 3종:** 실물로 비교해 보고 F, J에 쓸 것을 고르세요. 모양은 `preview_homing_saddle.png`에서 볼 수 있습니다.
  - 큰 점: 지름 1.0 mm, 높이 0.3 mm 점 3개 (테스트 키트에서 고른 것).
  - 막대: 5.0 x 0.8 mm, 높이 0.5 mm, 캡 가운데.
  - 짧은 막대: 4.0 x 0.8 mm, 높이 0.5 mm, 가운데에서 3 mm 앞쪽. Saddle은 앞뒤가 같은 모양이라, 막대가 내 쪽으로 오게 돌려 끼우면 됩니다.

- **재질:** Imagine Black (JLC 공정 SLA). 열변형 온도가 46 ℃라서 한여름 차 안처럼 뜨거운 곳에는 두지 마세요.
- **표면 처리:** 테스트 키트와 같은 General Sanding.
- **Saddle Tilted:** 테스트 키트에 없던 모양이라 실물로 끼워 보지는 않았습니다. 3D 모델로는 스템, 스위치 간섭, 옆 키 간격 검사를 모두 통과했습니다. 높이는 9.6 mm로 Tilted(9.1 mm)보다 0.5 mm 높습니다.

### moNa2에 끼우는 위치 (예시)

| 위치 | 키캡 | 수량 |
|---|---|---|
| 윗줄 (Q–T, Y–P) | Saddle Tilted, 높은 쪽이 바깥(내 반대쪽) | 10 |
| 아랫줄 (Z–B, N–/) | Saddle Tilted, 180° 돌려서 높은 쪽이 내 쪽 | 10 |
| 홈 줄 (A S D G, H K L ') | Saddle | 8 |
| F, J | Saddle 홈잉 (3종 중 하나) | 2 |
| 안쪽 열 3개, 4번째 줄 4개 | Saddle 또는 Normal | 7 |
| 엄지 5개 | Thumb, 깎인 쪽이 내 쪽 | 5 |

이렇게 끼우면 여분이 Saddle 3개(또는 Normal), Thumb 4개, Normal 9개 남습니다. Saddle Tilted는 여분이 없고, 홈잉은 고르지 않은 4개가 남습니다.

## 테스트 키트와 이전 세트

아래는 테스트 전의 안내입니다. `full_set_16.5x16.5/`와 `full_set_16x16/`은 Saddle을 쓰기 전의 세트라 이제 주문하지 않아도 됩니다.

## 1단계: 테스트 키트 먼저 주문

`0_test_kit/` 폴더의 파일 2개를 함께 주문하세요. 재질을 비교하려면 두 파일을 재질마다 한 번씩 올리면 됩니다 (예: JLC Black 2줄, Imagine Black 2줄).

**`test_kit_v2_8caps.stl`**: 키캡 8개, 52.5 x 52.5 x 9.1 mm

| 들어 있는 키캡 | 알아보는 법 | 확인할 것 |
|---|---|---|
| Normal 16.5 mm | 기본형 | 스템이 스위치에 맞는지, 옆 키와 간격이 충분한지 |
| Normal 16.0 mm | 다른 캡보다 눈에 띄게 작음 | 16.5 mm가 비빌 때 대안 |
| Tilted 16.5 mm | 한쪽이 높게 기울어짐 | 윗줄·아랫줄 느낌 |
| Thumb 16.5 mm | 한쪽 가장자리만 깎임 | 엄지 키 느낌 |
| Saddle 16.5 mm | 앞뒤 두 가장자리가 깎임 | 홈 줄을 Normal 대신 Saddle로 할지 |
| Homing 원본 | 작은 점 3개 (지름 0.7 mm, 높이 0.1 mm) | 돌기가 출력되고 느껴지는지 |
| Homing 큰 점 | 큰 점 3개 (지름 1.0 mm, 높이 0.3 mm) | 원본보다 잘 느껴지는지 |
| Homing 막대 | 가로 막대 1개 (5.0 x 0.8 mm, 높이 0.5 mm) | 가장 진한 버전. 거슬리지 않는지 |

**`stem_fit_5.stl`**: 스템 공차 조각 5개, 45.0 x 17.5 x 6.3 mm

조각마다 Choc 다리 한 쌍이 붙어 있고, 윗면의 홈 개수가 번호입니다.

| 번호 (홈 개수) | 다리 굵기 변화 | 다리 단면 (가운데 높이) |
|---|---|---|
| 1 | -0.10 mm | 1.07 x 2.87 mm |
| 2 | -0.05 mm | 1.12 x 2.92 mm |
| 3 | 그대로 (키캡과 같음) | 1.17 x 2.97 mm |
| 4 | +0.05 mm | 1.22 x 3.02 mm |
| 5 | +0.10 mm | 1.27 x 3.07 mm |

받은 뒤에는 레진 치수가 자리 잡도록 2–3일 기다린 다음 끼워 보세요.

**스템 공차 시험하는 법**
1. 키캡 하나를 빼고, 3번 조각부터 끝까지 눌러 끼운 뒤 다시 뽑아 보세요. 3번은 키캡과 다리가 같습니다.
2. 1번에서 5번까지 차례로 해 보세요. 세게 눌러도 안 들어가면 멈추세요. 억지로 넣으면 다리가 부러지거나 스위치가 상할 수 있습니다.
3. 좋은 굵기: 손으로 눌러서 들어가고, 키보드를 뒤집어 흔들어도 빠지지 않고, 뽑을 때 지나치게 힘들지 않은 것.
4. 재질마다 가장 좋은 번호를 알려 주세요. 전체 세트를 그 굵기로 다시 만들 수 있습니다.

## 2단계: 전체 세트 주문

테스트 결과에 따라 폴더 하나를 고르세요.
- `full_set_16.5x16.5/`: 기본 추천.
- `full_set_16x16/`: 16.5 mm 캡끼리 비빌 때.

각 폴더에는 5개 파일이 있고, 키캡은 모두 45개입니다 (필요한 42개 + 여분 3개). 파일마다 수량 1개로 주문하면 됩니다.

| 파일 | 내용 |
|---|---|
| `1_Tiltedx9.stl` | Tilted 9개 |
| `2_Tiltedx9.stl` | Tilted 9개 |
| `3_Normalx9.stl` | Normal 9개 |
| `4_Tiltedx3_Normalx3_Homingx2_Thumbx1.stl` | Tilted 3, Normal 3, Homing 2, Thumb 1 |
| `5_Thumbx5_Tilted05upx4.stl` | Thumb 5, Tilted 0.5up 4 |

합계는 Tilted 21 (여분 1), Normal 12 (여분 1), Homing 2, Thumb 6 (여분 1), Tilted 0.5up 4입니다.

## moNa2에 끼우는 위치

| 위치 | 키캡 | 수량 | 방향 |
|---|---|---|---|
| 윗줄 (Q–T, Y–P) | Tilted | 10 | 높은 쪽이 바깥(내 반대쪽) |
| 홈 줄 (A S D G, H K L ') | Normal | 8 | – |
| F, J | Homing | 2 | – |
| 아랫줄 (Z–B, N–/) | Tilted | 10 | 180° 돌려서, 높은 쪽이 내 쪽 |
| 4번째 줄 (Ctrl, Win, Alt, Del) | Tilted 0.5up | 4 | 180° 돌려서, 높은 쪽이 내 쪽 |
| 안쪽 열 (`-`, `;`, COLON) | Normal | 3 | – |
| 엄지 5개 | Thumb | 5 | 깎인 쪽이 내 쪽 |

Choc v1 스템은 180° 돌려 끼울 수 있습니다. 90°는 안 됩니다.

## JLC3DP 주문 설정

- **공정:** SLA (Resin)
- **재질 (검은색):** JLC Black 추천 (단단하고 진한 검정, 열변형 온도 54–65 ℃). 가장 새까만 색은 Imagine Black이지만 열변형 온도가 46 ℃라 한여름 차 안에 두면 안 됩니다. Black Resin은 회색빛이 돕니다. 흰색이어도 되면 LEDO 6060 (레진 중 가장 덜 깨짐).
- **테스트 키트는 여러 재질로:** 같은 파일을 여러 번 올리고 줄마다 재질을 다르게 고르면 됩니다. 줄마다 최소 요금과 연결 부품 추가 요금이 따로 붙습니다.
- **수량:** 파일당 1
- **표면 처리:** 기본 (sanding + bead blasting)
- **비고(Remark) 칸에 붙여 넣을 문장:**

  > Keycaps joined by small runners at the bottom rim. Please keep supports off the top (finger) surfaces if possible; supports inside the caps are fine. Runners will be cut by me.

## 알아둘 점

- **추가 요금:** JLC 안내상 연결 부품(connected parts)은 개당 $0.1이 더 붙고, 제작이 1–2영업일 늦어질 수 있습니다. 실제 사례에서도 견적보다 조금 비싸게 청구되었습니다. 최종 금액은 주문 후 JLC가 검토해서 확정합니다.
- **홈 돌기:** 원본 설계의 돌기 3개는 지름 0.7 mm, 높이 0.1 mm입니다. JLC가 안내하는 SLA 최소 양각 크기(폭·높이 0.8 mm)보다 훨씬 작아서, 흐리게 나오거나 표면 처리 중에 지워질 수 있습니다. 테스트 키트의 Homing 캡 3종으로 먼저 확인하세요. 큰 점이나 막대가 낫다면 전체 세트의 Homing 2개를 그 버전으로 바꿔 드릴 수 있습니다.
- **얇은 부분:** Saddle과 Thumb의 깎인 가장자리 윗면은 0.54 mm, 스커트 아래 모서리는 0.63 mm로 JLC 권장 최소 두께(0.8 mm)보다 얇습니다. 원본 KLP Lame과 같은 두께이고, 크기 조절로 얇아진 곳은 없습니다.
- **파일 크기:** 세트 파일은 하나에 최대 53 MB입니다. JLC3DP 업로드 한도(100 MB) 안이지만 업로드에 시간이 조금 걸릴 수 있습니다.
- **연결대 파손:** 원래 JLC는 최소 크기(5 mm)보다 큰 부품을 이어 붙이는 걸 권하지 않고, 연결대가 부러지는 경우 클레임도 받지 않습니다. 다만 KLP Lame 제작자의 공식 Production 파일도 이 방식이고, 실제 주문 사례에서 문제없이 받았습니다.
- **연결대 모양:** 단면 3.0 x 1.5 mm로, JLC 가이드의 최소값을 맞췄습니다. 스커트 벽의 아랫면에만 0.13 mm 붙어 있고, 벽 안쪽(캡 내부)으로는 들어가지 않습니다.
- **떼어 내기:** 연결대는 스커트 테두리 아래로 1.4 mm 튀어나와 있습니다. 니퍼를 테두리 아랫면에 평평하게 대고 잘라 내세요. 옆면에서 세로로 자르면 테두리 밑에 덩어리가 남습니다. 남은 자국은 평평한 곳에 사포를 깔고 테두리를 문질러 없애세요. 테두리 바깥 모서리에 0.13 mm 높이의 작은 턱이 남을 수 있는데, 이것까지 없어질 때까지(0.15 mm 정도) 갈면 됩니다.
- **왜 평평하게 해야 하나:** 키를 끝까지 누르면 스커트 테두리와 스위치 바닥 사이 간격이 0.5 mm 정도뿐입니다. 0.3 mm 넘게 남은 자국은 스위치에 먼저 닿아 키가 끝까지 눌리지 않습니다. 잘린 자국은 스위치 쪽(아래)을 향하므로 끼우면 보이지 않습니다.

## 다시 만들기

```bash
.venv/bin/python keycaps/tools/make_test_variants.py
.venv/bin/python keycaps/tools/make_jlc_sets.py --test-kit
.venv/bin/python keycaps/tools/check_jlc_sets.py keycaps/jlc/full_set_saddle_16.5x16.5/*.stl keycaps/jlc/preview_saddle_16.5x16.5.png
```

키캡 모델은 braindefender의 "KLP Lame"이며 CC BY-SA 4.0 라이선스입니다. 공유할 때는 원작자를 표기하고 같은 라이선스를 유지하세요.
