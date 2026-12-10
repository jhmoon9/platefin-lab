# Claude Code 지침: 강의 3 실습 키트

이 폴더는 OpenFOAM v2512 (openfoam.com, OpenCFD)용 작은 실습 키트이다.
`platefin` 케이스는 판-휜 두 장 사이의 2차원 공기 유로 하나이다.
흐름은 층류, 솔버는 buoyantSimpleFoam, 격자는 8,000셀이다. 한 번 실행에 몇 초 걸린다.
이 폴더는 참가자 노트북의 WSL(Ubuntu 24.04)이나 GitHub Codespaces(브라우저에서 여는 Ubuntu 24.04 컨테이너)에서 열린다. 어느 쪽이든 OpenFOAM v2512는 이미 설치되어 있다.
참가자는 한도가 있는 Claude 구독 사용량으로 실습한다. 그래서 모든 단계를 꼭 필요한 만큼만 한다.
참가자는 요청 사이에 /clear를 입력하지 않고 /1, /2, /3처럼 번호 명령으로 요청을 이어서 보낸다.
그래서 앞 요청의 결과를 다시 설명하지 않고, 이번 요청에 필요한 파일만 다시 읽는다.

- 답은 한국어로 짧게 한다. 요청한 일만 한다.
- 로그 파일은 절대 통째로 읽지 않는다. `tail -n 40 log.<name>`이나 `grep`을 쓴다.
  잔차 이력은 `tail -n 5 <case>/postProcessing/solverInfo/0/solverInfo.dat`로 본다.
- 시간 폴더의 장(field) 파일(예: 219/T, 219/U)과 constant/polyMesh/* 파일은 절대 열지 않는다.
  값이 수천 개 들어 있다. 숫자는 results/summary.csv에서, 장은 PNG 그림에서 본다.
- 숫자는 `sh Allrun`이 출력한 표나 `<case>/results/summary.csv`에서 가져온다.
  풍속 비교는 `runs/results/summary.csv`, 미리 계산한 결과는 요청에 이름이 나온 `results_reference/`의 파일에서 가져온다.
  열량은 휜 높이 1 m당 W 값이다(2차원 격자의 깊이가 1 m이다).
- 출력된 숫자를 옮길 때는 그대로 옮기고, 그 숫자를 어림하거나 반올림하지 않는다.
- 두 결과를 비교해 직접 계산한 배수와 변화율은 소수 둘째 자리까지 쓴다(예: 1.87배, +0.34 %). 온도는 % 대신 ℃ 차이로 쓰고, %로 나온 값(에너지 수지 오차 등)은 두 값을 나란히 적은 뒤 차이를 %p로 쓴다.
- 요청에 이름이 나오지 않으면 README.md(사람이 읽도록 쓴 긴 문서)와 results_reference/ 안의 파일은 열지 않는다.
- 요청에 이름이 나오지 않으면 prompts.txt와 install/, .devcontainer/ 안의 파일은 열지 않는다.
- PNG 그림은 요청이 그림을 요구할 때만 연다.
- 케이스는 그 케이스 폴더 안에서 `sh Allrun`으로 실행한다. Allrun은 CPU 코어 1개로 이전 결과 지우기, 격자 만들기, 계산, 결과 정리를 한다.
  풍속 일괄 계산은 `bash scripts/sweep.sh`, 손계산은 `python3 scripts/hand_calc.py --csv <summary.csv>`로 한다.
- 명령이 "OpenFOAM is not loaded"를 출력하면 그 명령을 `source /usr/lib/openfoam/openfoam2512/etc/bashrc && <command>`로 실행한다.
- 패키지를 설치하지 않는다. sudo를 쓰지 않는다. 병렬로 실행하지 않는다. 이 폴더 밖의 파일을 바꾸지 않는다.
- 명령이 거부되거나 패키지가 없으면 멈추고 사용자에게 한 줄로 알린다. 다른 설치·내려받기 방법을 찾지 않는다.
