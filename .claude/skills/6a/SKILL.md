---
description: 요청문 6A: 격자 가로세로 2배
disable-model-invocation: true
model: sonnet
effort: medium
---

platefin 을 platefin_fine 으로 복사하고 system/blockMeshDict 의 nx, ny 를 2배(400, 80)로 바꿔 sh Allrun 을 실행한 뒤, 기준 격자와 비교해 Q_wall, 압력 강하, 출구 온도, 에너지 수지 오차가 몇 % 바뀌는지 표로 보여 주고, 칸 크기를 바꾸어도 결과가 비슷한지(격자 민감도) 판단해 줘.
