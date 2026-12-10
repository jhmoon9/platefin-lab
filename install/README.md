# 내 노트북에 설치하기

강의 3 실습 환경(OpenFOAM v2512, Python, Claude Code, 실습 파일)을 내 노트북에 설치합니다.
Windows는 되도록 강의 전에 집에서 해 두고, 강의 날 15:00 휴식 시간에는 모두 같은 한 줄을 실행합니다(집에서 끝낸 분은 확인과 최신 실습 파일 받기만 합니다). 맥은 강의 때 브라우저 실습 컴퓨터를 쓰고, 맥 설치는 강의 뒤 선택입니다.
Claude 무료 계정의 경우 실습에서 실제 실행이 제한될 수 있습니다.

## Windows 10·11: WSL + VS Code

1. 시작 메뉴에서 **PowerShell**을 엽니다(관리자로 열지 않습니다).
2. 아래 한 줄을 붙여 넣고 Enter를 누릅니다.

   ```
   irm https://raw.githubusercontent.com/jhmoon9/platefin-lab/main/install/windows.ps1 | iex
   ```

3. 화면의 안내를 따릅니다.
   - 관리자 확인 창이 뜨면 **예**를 누릅니다. 아이디와 암호를 묻는 창이 뜨면 관리자 권한이 없는 PC이므로 **아니요**를 누르고, 브라우저 실습 컴퓨터(저장소 첫 화면의 Codespaces 단추)를 씁니다.
   - "PC를 다시 시작"이 나오면 다시 시작한 뒤 1–2번을 한 번 더 합니다. 끝난 단계는 건너뜁니다.
   - Ubuntu에서 쓸 영문 이름은 그냥 Enter를 눌러도 됩니다. 암호는 입력해도 화면에 보이지 않습니다.
4. 끝나면 VS Code가 실습 폴더를 엽니다. 왼쪽 아래에 `WSL: Ubuntu-24.04`가 보이면 설치가 끝난 것입니다.
5. **Claude Code 확장(채팅 창) 다시 설치(처음 한 번)**: WSL은 Windows 안에 따로 만든 리눅스(가상 환경)라서, Windows에 설치한 Claude Code 확장과 로그인이 WSL 창으로 넘어오지 않습니다. 강의 날 강의장에서는 무선망이 느려지지 않도록 아래 첫 항목(새 터미널과 폴더 신뢰)만 하고, 확장 설치와 채팅 창 로그인은 강의 뒤에 합니다(실습에 쓰는 터미널 로그인은 6번에서 합니다).
   - 먼저 위쪽 메뉴 Terminal > New Terminal(한국어 화면은 터미널 > 새 터미널)을 누릅니다. 폴더를 믿는지 묻는 창(Do you trust the authors…)이 나오면 **Trust Folder & Continue**(한국어 화면은 '폴더 신뢰 및 계속', 또는 **Yes, I trust the authors**)를 누릅니다. 폴더를 믿기 전에는 확장이 꺼져 있고, Windows에 확장이 있던 분에게는 설치 단추도 보이지 않습니다. 이 창을 닫았거나 Cancel을 눌렀으면 Terminal > New Terminal을 한 번 더 누르면 같은 창이 다시 나옵니다.
   - 왼쪽 막대의 확장 단추(네모 네 개 모양)를 누르고, 위쪽 검색 칸에 Claude Code를 입력해 Anthropic이 만든 **Claude Code for VS Code**를 찾습니다. **Install in WSL: Ubuntu-24.04**(한국어 화면은 'WSL: Ubuntu-24.04에 설치')를 누릅니다. 이 단추가 없으면 **Install**(한국어 화면은 '설치')을 누릅니다. 확장 파일은 약 200 MB입니다. 믿는지 또 물으면 **Trust**(한국어 화면은 '신뢰')가 들어간 단추를 누릅니다.
   - 설치가 끝나면(영어 안내 화면 Get started with Claude Code가 열리면 닫아도 됩니다) 오른쪽 아래의 **Claude Code**를 눌러 채팅 창을 엽니다. 로그인 화면이 나오면 **Claude.ai Subscription**을 누릅니다. 외부 웹 사이트를 여는지 묻는 창(Do you want Code to open the external website?)이 나오면 **Open**(한국어 화면은 '열기')을 누르고, 브라우저에서 다시 로그인합니다. 채팅 창 아래에 입력란이 보이면 끝입니다. 로그인이 안 되면 6번으로 넘어가 터미널에서 로그인합니다.
6. **Claude Code 켜기**: 아래쪽 터미널(안 보이면 위쪽 메뉴 Terminal > New Terminal)에 `claude` → Enter → 처음 한 번은 입력란이 보일 때까지 Enter(로그인을 물으면 브라우저에서 로그인) → `/1` → Enter.

다음부터는 VS Code를 열면 보통 이 창이 다시 열립니다. 안 열리면 File > Open Recent에서 [WSL: Ubuntu-24.04]가 붙은 platefin-lab을 고릅니다.
같은 한 줄을 다시 실행하면 확인과 최신 실습 파일 받기만 하고 VS Code를 엽니다(강의 날 15:00에도 이렇게 합니다). 5번은 다시 하지 않아도 됩니다.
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

- 실습 폴더(`~/platefin-lab`)에서는 브라우저 실습 컴퓨터와 같게, Claude Code가 명령을 묻지 않고 실행합니다. 대표적인 설치, 내려받기, 지우기 명령은 막아 두었습니다.
- 이 설정은 실습 폴더에서 `claude`를 실행할 때만 적용됩니다. 회사 업무 폴더에서는 Claude Code가 평소처럼 명령마다 묻습니다.
- VS Code의 Claude Code 확장(채팅 창)은 위 Windows 5번대로 WSL 창에 한 번 더 설치하고 다시 로그인합니다. WSL은 Windows 안에 따로 만든 리눅스(가상 환경)라서, Windows의 VS Code에 설치한 Claude Code 확장과 로그인이 WSL 창으로 넘어오지 않습니다.
  채팅 창 아래 입력란에도 같은 번호(`/1` 등)를 넣을 수 있습니다. 채팅 창은 터미널과 달리 실행해도 되는지 물을 수 있으며, 그때는 **Yes**를 누릅니다. 강의 실습은 터미널로 합니다.

## 문제가 생기면

| 화면 | 할 일 |
|---|---|
| 관리자 아이디와 암호를 묻는 창 | 관리자 권한이 없는 PC입니다. **아니요**를 누르고 브라우저 실습 컴퓨터를 씁니다 |
| `0x80370102` | BIOS에서 가상화(Intel VT-x 또는 AMD-V)를 켜야 합니다. 회사 노트북이면 브라우저 실습 컴퓨터를 씁니다 |
| 스크립트 실행이 막힘 | 회사 보안 정책에 따라 실행이 제한될 수 있습니다. 브라우저 실습 컴퓨터를 씁니다 |
| OpenFOAM 설치 실패 | 회사망이 dl.openfoam.com, sourceforge.net을 막는지 확인합니다 |
| 로그인 창의 `localhost` 오류 | 터미널의 `Paste code here` 바로 위 주소로 다시 로그인합니다 |
| `Do you trust the authors…` | 실습 폴더를 믿는다는 뜻으로 **Trust**(한국어 화면은 '신뢰')가 들어간 단추를 누릅니다. 새 터미널을 열 때는 **Trust Folder & Continue**(또는 **Yes, I trust the authors**), 확장을 설치할 때는 **Trust Workspace & Install**입니다. 확장을 설치할 때 이 창에서 **Install**만 누르면 확장이 꺼진 채 설치됩니다 |
| WSL 창 오른쪽 아래에 Claude Code가 없음 | WSL은 Windows 안에 따로 만든 리눅스(가상 환경)라서 Windows에 설치한 Claude Code 확장이 WSL 창에서 쓰이지 않습니다. 위 Windows 5번대로 WSL 창에 다시 설치합니다. 설치 단추가 보이지 않거나, 확장 단추를 눌러 나온 목록에 설치되었다고 나오는데도 오른쪽 아래에 없으면 폴더를 아직 믿지 않은 것입니다(이때 왼쪽 아래 `WSL: Ubuntu-24.04` 옆에 Restricted Mode, 한국어 화면은 '제한 모드'가 보입니다). 새 터미널을 한 번 더 열고 **Trust Folder & Continue**를 누르면 설치 단추가 보이거나 이미 설치된 확장이 켜집니다 |
| `Do you want Code to open the external website?` | 채팅 창에서 로그인할 때 VS Code가 브라우저를 열어도 되는지 묻는 창입니다(한국어 화면은 'Code에서 외부 웹 사이트를 여시겠습니까?'). **Open**(한국어 화면은 '열기')을 누릅니다 |
| 채팅 창 로그인이 `Continue in browser`에서 멈춤 | 채팅 창에 나온 주소를 복사해 브라우저 주소창에 붙여 넣고 로그인합니다. 브라우저에 코드가 나오면 복사해 채팅 창의 코드 칸(Then paste the code it shows you)에 붙여 넣고 **Continue**를 누릅니다. 안 되면 위 6번대로 터미널의 `claude`에서 로그인합니다 |

빨간 `!!`로 시작하는 줄이 나오면 그 줄이 원인입니다. Windows 설치 기록은 바탕화면의 `platefin_install_log.txt`에 남습니다.
