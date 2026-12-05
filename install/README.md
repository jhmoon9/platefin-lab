# 내 노트북에 설치하기

강의 3 실습 환경(OpenFOAM v2512, Python, Claude Code, 실습 파일)을 내 노트북에 설치합니다.
Windows는 강의 전에 집에서 해 두면 좋고, 못 하셨으면 강의 날 15:00 휴식 시간에 시작합니다. 맥은 강의 때 브라우저 실습 컴퓨터를 쓰고, 맥 설치는 강의 뒤 선택입니다.
Claude 무료 계정의 경우 실습에서 실제 실행이 제한될 수 있습니다.

## Windows 10·11: WSL + VS Code

1. 시작 메뉴에서 **PowerShell**을 엽니다(관리자로 열지 않습니다).
2. 아래 한 줄을 붙여 넣고 Enter를 누릅니다.

   ```
   irm https://raw.githubusercontent.com/jhmoon9/platefin-lab/main/install/windows.ps1 | iex
   ```

3. 화면의 안내를 따릅니다.
   - 관리자 확인 창이 뜨면 **예**를 누릅니다. 아이디와 암호를 묻는 창이 뜨면 관리자 권한이 없는 PC이므로 **아니요**를 누르고, 브라우저 실습 컴퓨터(저장소 첫 화면의 Codespaces 단추)를 씁니다.
   - "PC를 다시 시작"이 나오면 다시 시작한 뒤 2번을 한 번 더 합니다. 끝난 단계는 건너뜁니다.
   - Ubuntu에서 쓸 영문 이름은 그냥 Enter를 눌러도 됩니다. 암호는 입력해도 화면에 보이지 않습니다.
4. 끝나면 VS Code가 실습 폴더를 엽니다. 왼쪽 아래에 `WSL: Ubuntu-24.04`가 보이면 설치가 끝난 것입니다.
5. **Claude Code 켜기**: 위쪽 메뉴 Terminal > New Terminal(한국어 화면은 터미널 > 새 터미널)을 누릅니다. 폴더를 믿는지 묻는 창(Do you trust the authors…)이 나오면 **Trust Folder & Continue**(또는 **Yes, I trust the authors**)를 누릅니다. 아래쪽 터미널에 `claude` → Enter → 처음 한 번은 Enter를 두 번 누르고 브라우저에서 로그인(Windows에서 로그인했어도 WSL에서 한 번 더) → 입력란이 보일 때까지 Enter → `/1` → Enter.

다음부터는 VS Code를 열면 보통 이 창이 다시 열립니다. 안 열리면 File > Open Recent에서 [WSL: Ubuntu-24.04]가 붙은 platefin-lab을 고릅니다.
같은 한 줄을 다시 실행하면 확인과 최신 실습 파일 받기만 하고 VS Code를 엽니다(강의 날 15:00에도 이렇게 합니다).
저장소를 ZIP으로 받았다면 압축을 푼 뒤 `install\windows.cmd`를 두 번 눌러도 같습니다.

## 맥: Docker Desktop + VS Code(강의 뒤 선택)

맥은 Windows보다 다소 복잡합니다. Docker Desktop(맥 안에 강의 때와 같은 리눅스 실습 컴퓨터를 만들어 주는 프로그램)을 먼저 직접 설치해야 하고, 처음 한 번은 실습 컴퓨터를 만드는 데 오래 걸립니다.

1. [Docker Desktop](https://docs.docker.com/desktop/setup/install/mac-install/)을 설치하고 한 번 실행합니다. 내 맥에 맞는 판(Apple silicon 또는 Intel chip)을 고릅니다. 칩 종류는 Apple 메뉴 > 이 Mac에 관하여에서 봅니다.
2. 터미널(응용 프로그램 > 유틸리티)에 아래 한 줄을 붙여 넣고 Enter를 누릅니다.

   ```
   curl -fsSL https://raw.githubusercontent.com/jhmoon9/platefin-lab/main/install/mac.sh | bash
   ```

3. VS Code가 열리면 오른쪽 아래 **Reopen in Container**를 누릅니다. 처음 한 번은 오래 걸립니다.
4. 아래쪽 터미널에 `claude` → 로그인 → `/1`.

Docker Desktop은 개인·교육용과 소규모 기업(직원 250명 미만이면서 연매출 1천만 달러 미만)에서 무료입니다.
그보다 큰 회사와 공공기관의 업무용은 유료 구독이 필요할 수 있습니다(2026년 12월 기준).

## 실습 폴더의 Claude Code 설정

- 실습 폴더(`~/platefin-lab`)에서는 브라우저 실습 컴퓨터와 같게, Claude Code가 명령을 묻지 않고 실행합니다. 프로그램 설치, 인터넷에서 내려받기, 폴더 통째 지우기는 막아 두었습니다.
- 이 설정은 실습 폴더에서 `claude`를 실행할 때만 적용됩니다. 회사 업무 폴더에서는 Claude Code가 평소처럼 명령마다 묻습니다.
- 강의 뒤에는 VS Code의 Claude Code 확장(채팅 창)을 써 볼 수도 있습니다(선택). WSL은 프로그램과 로그인을 Windows와 따로 저장하므로, Windows의 VS Code에 설치한 확장과 로그인은 WSL 창에서 쓰이지 않습니다.
  WSL 창에서 확장 보기(Ctrl+Shift+X)를 엽니다. Anthropic이 만든 Claude Code의 **Install in WSL: Ubuntu-24.04**(한국어 화면은 'WSL: Ubuntu-24.04에 설치')를 누릅니다. Windows에 확장을 설치한 적이 없으면 단추 이름이 **Install**입니다. 확장 파일은 약 200 MB입니다.
  채팅 창에 로그인 화면이 나오면 로그인을 다시 합니다. 채팅 창 아래 입력란에도 같은 번호(`/1` 등)를 넣을 수 있습니다. 채팅 창은 실습 폴더의 시작 설정을 따르지 않으므로, 실행해도 되는지 물으면 **Yes**를 누릅니다.

## 문제가 생기면

| 화면 | 할 일 |
|---|---|
| 관리자 아이디와 암호를 묻는 창 | 관리자 권한이 없는 PC입니다. **아니요**를 누르고 브라우저 실습 컴퓨터를 씁니다 |
| `0x80370102` | BIOS에서 가상화(Intel VT-x 또는 AMD-V)를 켜야 합니다. 회사 노트북이면 브라우저 실습 컴퓨터를 씁니다 |
| 스크립트 실행이 막힘 | 회사 보안 정책에 따라 실행이 제한될 수 있습니다. 브라우저 실습 컴퓨터를 씁니다 |
| OpenFOAM 설치 실패 | 회사망이 dl.openfoam.com, sourceforge.net을 막는지 확인합니다 |
| 로그인 창의 `localhost` 오류 | 터미널의 `Paste code here` 바로 위 주소로 다시 로그인합니다 |
| `Do you trust the authors…` | 실습 폴더를 믿는다는 뜻으로 **Trust Folder & Continue**(또는 **Yes, I trust the authors**)를 누릅니다 |
| WSL 창에 Claude Code 확장이 없음 | 실습에는 필요 없습니다(터미널로 합니다). Windows의 확장은 WSL 창에서 쓰이지 않으므로, 쓰려면 강의 뒤에 위 '실습 폴더의 Claude Code 설정'의 마지막 항목대로 설치합니다 |

빨간 `!!`로 시작하는 줄이 나오면 그 줄이 원인입니다. Windows 설치 기록은 바탕화면의 `platefin_install_log.txt`에 남습니다.
