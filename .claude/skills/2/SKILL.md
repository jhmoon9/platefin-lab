---
description: 요청문 2: 기준 케이스 실행과 판정
disable-model-invocation: true
model: sonnet
effort: low
---

platefin 폴더에서 sh Allrun 을 실행해 줘. 끝나면 수렴 여부와 반복 수, 휜에서 공기로 간 열량 Q_wall, 에너지 수지 오차 EB_err(Q_wall과 공기가 실어 나간 열량의 차이를 Q_wall로 나눈 값), 입구면을 거슬러 나가는 전도 열량 Q_in, Q_in까지 더한 뒤 남는 차이 closure, 압력 강하, 출구 온도를 단위와 함께 표로 보고하고, 에너지 수지 오차가 2 % 미만인지 판정해 줘. 숫자는 Allrun 출력 표나 platefin/results/summary.csv 에서만 옮겨 줘.
