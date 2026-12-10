# 강의 3 실습: 공조기 코일의 휜 사이 공기 흐름 계산

OpenFOAM v2512와 Claude Code로 하는 노트북 실습입니다(대한설비공학회 미래성장특별위원회 강습회, 2026-12-18).
Windows 노트북은 아래 한 줄로 실습 프로그램을 설치하고, 맥은 브라우저에서 실습 컴퓨터(GitHub Codespaces)를 엽니다.

## Windows: PowerShell에 한 줄(되도록 강의 전에 집에서, 강의 날 15:00에는 모두)

1. 시작 단추를 누르고 **PowerShell**을 입력한 뒤 Enter를 누릅니다(관리자로 열지 않습니다).
2. 아래 회색 상자 오른쪽 위의 복사 단추를 누르고, PowerShell 창에 붙여 넣은 뒤(Ctrl+V) Enter를 누릅니다.

   ```
   irm https://raw.githubusercontent.com/jhmoon9/platefin-lab/main/install/windows.ps1 | iex
   ```

3. 관리자 확인 창은 바로 **예**를 누릅니다(2분쯤 두면 저절로 취소됩니다). "PC를 다시 시작"이 나오면 다시 시작한 뒤 1–2번을 한 번 더 합니다. Ubuntu 영문 이름은 Enter, 암호는 두 번 넣습니다(화면에 보이지 않습니다).
4. VS Code가 열리고 왼쪽 아래에 `WSL: Ubuntu-24.04`가 보이면 설치가 끝난 것입니다.
5. **Claude Code 확장(채팅 창) 다시 설치(처음 한 번)**: WSL은 Windows 안에 따로 만든 리눅스(가상 환경)라서, Windows에 설치한 Claude Code 확장과 로그인이 WSL 창으로 넘어오지 않습니다. 강의 날 강의장에서는 무선망이 느려지지 않도록 아래 첫 항목(새 터미널과 폴더 신뢰)만 하고, 확장 설치와 채팅 창 로그인은 강의 뒤에 합니다(실습에 쓰는 터미널 로그인은 6번에서 합니다).
   - 먼저 위쪽 메뉴 Terminal > New Terminal(한국어 화면은 터미널 > 새 터미널)을 누릅니다. 폴더를 믿는지 묻는 창(Do you trust the authors…)이 나오면 **Trust Folder & Continue**(한국어 화면은 '폴더 신뢰 및 계속', 또는 **Yes, I trust the authors**)를 누릅니다. 폴더를 믿기 전에는 확장이 꺼져 있고, Windows에 확장이 있던 분에게는 설치 단추도 보이지 않습니다. 이 창을 닫았거나 Cancel을 눌렀으면 Terminal > New Terminal을 한 번 더 누르면 같은 창이 다시 나옵니다.
   - 왼쪽 막대의 확장 단추(네모 네 개 모양)를 누르고, 위쪽 검색 칸에 Claude Code를 입력해 Anthropic이 만든 **Claude Code for VS Code**를 찾습니다. **Install in WSL: Ubuntu-24.04**(한국어 화면은 'WSL: Ubuntu-24.04에 설치')를 누릅니다. 이 단추가 없으면 **Install**(한국어 화면은 '설치')을 누릅니다. 확장 파일은 약 200 MB입니다. 믿는지 또 물으면 **Trust**(한국어 화면은 '신뢰')가 들어간 단추를 누릅니다.
   - 설치가 끝나면(영어 안내 화면 Get started with Claude Code가 열리면 닫아도 됩니다) 오른쪽 아래의 **Claude Code**를 눌러 채팅 창을 엽니다. 로그인 화면이 나오면 **Claude.ai Subscription**을 누릅니다. 외부 웹 사이트를 여는지 묻는 창(Do you want Code to open the external website?)이 나오면 **Open**(한국어 화면은 '열기')을 누르고, 브라우저에서 다시 로그인합니다. 채팅 창 아래에 입력란이 보이면 끝입니다. 로그인이 안 되면 6번으로 넘어가 터미널에서 로그인합니다.
6. **Claude Code 켜기**: 아래쪽 터미널(안 보이면 위쪽 메뉴 Terminal > New Terminal)에 `claude` → Enter → 처음 한 번은 입력란이 보일 때까지 Enter(로그인을 물으면 브라우저에서 로그인) → `/1` → Enter.

집에서 설치를 끝낸 분도 강의 날 같은 한 줄을 실행하면, 확인과 최신 실습 파일 받기만 하고 VS Code를 엽니다(5번은 다시 하지 않아도 됩니다).
설치는 1교시 동안 이어지므로 창과 노트북 덮개를 닫지 않습니다. 관리자 확인 창과 Ubuntu 영문 이름·암호를 넣을 때까지는 화면을 지켜봅니다. 자세한 안내와 문제 해결은 [install 폴더](install/README.md)에 있습니다.

## 맥, 또는 Windows 설치가 안 될 때: 브라우저 실습 컴퓨터

[![GitHub Codespaces에서 열기](https://github.com/codespaces/badge.svg)](https://codespaces.new/jhmoon9/platefin-lab?quickstart=1) <!-- codespaces-link -->

1. 위 단추를 누르고 GitHub(무료 계정)에 로그인합니다. **Create codespace**를 누르고 1–2분 기다립니다(크롬 권장).
2. 화면 아래 창(터미널)에 `claude`를 입력하고 Enter를 누릅니다. 이어서 Enter를 두 번 누르면 Claude 로그인 창이 열립니다. 로그인한 뒤 화면의 코드를 복사해 터미널에 붙여 넣고 Enter를 누릅니다. 이어서 영어 안내 화면이 나오면 입력란이 보일 때까지 Enter를 누릅니다.
3. 아래쪽에 입력란이 보이면 준비가 끝났습니다. 브라우저 탭을 닫아도 됩니다(로그인은 남아 있습니다).

로그인 창이 `localhost` 오류로 끝나면 터미널에서 `Paste code here` 바로 위에 있는 주소를 Ctrl+클릭(맥은 ⌘+클릭)하고, 다시 로그인한 뒤 나온 코드 전체를 붙여 넣습니다.
강의 날에는 위 단추 → **Resume this codespace**를 누릅니다.

## 강의 날(2교시)

**Claude Code 켜기**: VS Code(맥은 브라우저 실습 컴퓨터)의 터미널에 `claude` → Enter. 입력란이 보이면 `/1`을 입력하고 Enter를 누릅니다. 다음 번호는 강의 화면에 맞추어 입력합니다.

| 입력 | 하는 일 | 이렇게 나오면 성공 |
|---|---|---|
| `/1` | 계산 조건 읽기 | 8,000칸(셀), buoyantSimpleFoam, 휜 50 °C, 입구 2 m/s |
| `/2` | 계산하고 합격 판정 | 219회 반복, 열량 99.04 W/m, 에너지 수지 오차 0.61 % (2 % 미만) |
| `/3` | 교과서 손계산과 비교 | 누셀트 수 +2.1 %, 압력 강하 +14.5 % |
| `/4` | 풍속 1, 2, 3 m/s 비교 | 열량 1.87배, 압력 강하 3.74배 |
| `/5` | 오류 케이스 고치기 | 고친 뒤 219회, 99.04 W/m |
| `/6a`, `/6b` | (선택) 칸 수 가로·세로 2배, 휜 간격 1.5 mm | |

- 값이 맞으면 다음 번호를 기다리고, 막히면 손을 듭니다.
- 결과 그림은 왼쪽 파일 목록에서 `platefin/results`의 PNG 파일을 누르면 보입니다.
- 번호를 넣으면 그 번호의 프롬프트(요청문: Claude에게 보내는 작업 지시)가 그대로 갑니다. 원문은 [`prompts.txt`](prompts.txt)에 있으며, 실습에서는 복사해 넣지 않고 번호만 입력합니다.
- 강의 뒤 Claude Code 확장(채팅 창, 설치는 위 Windows 5번)을 쓸 때도 채팅 창 아래 입력란에 같은 번호를 넣을 수 있습니다. 실행해도 되는지 물으면 **Yes**를 누릅니다. 강의 실습은 터미널로 합니다.
- Claude 무료 계정의 경우 실습에서 실제 실행이 제한될 수 있습니다. 이때는 아래 명령으로 같은 계산을 볼 수 있습니다.

## Claude 없이 계산만 해 보기

처음 열린 폴더(`platefin-lab`)의 터미널에 한 줄씩 입력합니다.

```
cd platefin && sh Allrun && cd ..                                  # /2의 계산: 219회, 99.04 W/m
python3 scripts/hand_calc.py --csv platefin/results/summary.csv    # /3의 손계산 비교
bash scripts/sweep.sh                                              # /4의 풍속 1, 2, 3 m/s
```

## 실습이 끝나면

- 브라우저 실습 컴퓨터를 쓴 분은 [github.com/codespaces](https://github.com/codespaces)에서 이 codespace를 지웁니다(무료 사용량 절약).
- 다른 PC나 맥에 설치해서 계속하려면 `install` 폴더의 [안내](install/README.md)를 봅니다.

## 오류 케이스의 힌트

`/5`(오류 케이스)에서 막혔을 때 보는 힌트입니다. 두 곳을 고치면 219회 반복에서 수렴하고, 결과가 `platefin`과 같아집니다.

- **힌트 1.** 첫 번째 오류 메시지는 어떤 경계(입구·출구·휜처럼 이름을 붙인 가장자리 면, OpenFOAM에서는 patch)의 설정을 찾지 못했다고 알려 줍니다. `system/blockMeshDict`의 `boundary`에 적힌 경계 이름과, 오류 메시지가 가리키는 파일의 `boundaryField`에 적힌 이름을 나란히 비교합니다.
- **힌트 2.** 두 번째 오류 메시지는 어떤 파일을 찾지 못했다고 알려 줍니다. 그 이름을 `constant` 폴더에 실제로 있는 파일 이름과 비교합니다. OpenFOAM에는 openfoam.com판(OpenCFD가 배포, 이 키트의 v2512)과 openfoam.org판(재단판) 두 갈래가 있으며, 두 갈래는 같은 내용의 파일을 서로 다른 이름으로 부르기도 합니다.

## 상표 고지

아래는 OpenFOAM 상표에 관한 영문 고지입니다.

OPENFOAM® is a registered trade mark of OpenCFD Limited, producer and distributor of the OpenFOAM software via www.openfoam.com.

This offering is not approved or endorsed by OpenCFD Limited, producer and distributor of the OpenFOAM software via www.openfoam.com, and owner of the OPENFOAM® and OpenCFD® trade marks.
