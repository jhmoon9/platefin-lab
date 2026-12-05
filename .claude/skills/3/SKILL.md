---
description: 요청문 3: 손계산 비교
disable-model-invocation: true
model: sonnet
effort: low
---

python3 scripts/hand_calc.py --csv platefin/results/summary.csv 를 실행해(platefin/results/summary.csv 가 없으면 results_reference/summary_sweep.csv 를 대신 써 줘) CFD와 손계산(Nu = 7.54, Edwards 식, Shah and London 압력 강하)의 차이를 표로 정리하고, 차이가 생기는 이유를 설비 엔지니어에게 설명하듯 세 문장으로 써 줘.
