#!/bin/bash
# platefin-lab: 맥 설치 프로그램(Docker Desktop + VS Code + Dev Containers 확장 + 실습 저장소)
# 실행: 터미널에 아래 한 줄을 붙여 넣고 Enter
#   curl -fsSL https://raw.githubusercontent.com/jhmoon9/platefin-lab/main/install/mac.sh | bash
# VS Code가 저장소의 .devcontainer(Codespaces와 같은 설정)로 실습 컴퓨터를 만든다:
# Ubuntu 24.04 + OpenFOAM v2512 + Python(numpy, matplotlib) + Claude Code. Apple silicon과 Intel 맥 모두 같다.
# 맥 기본 bash(3.2)에서 돌도록 bash 4 문법을 쓰지 않는다. 다시 실행해도 된다.
set -u
REPO="jhmoon9/platefin-lab"
D="$HOME/platefin-lab"

say() { printf '\n== %s\n' "$*"; }
stop() { printf '\n!! %s\n' "$*"; exit 1; }

say "1/4 Docker Desktop 확인"
if [ ! -d "/Applications/Docker.app" ] && ! command -v docker > /dev/null 2>&1; then
    echo "Docker Desktop이 없습니다. 열리는 페이지에서 내 맥에 맞는 판(Apple silicon 또는 Intel chip)을 받아"
    echo "설치하고 한 번 실행한 뒤, 이 한 줄을 다시 실행하십시오."
    open "https://docs.docker.com/desktop/setup/install/mac-install/"
    exit 0
fi
docker info > /dev/null 2>&1 || open -a Docker 2> /dev/null || true

say "2/4 VS Code 확인"
APP=""
for a in "/Applications/Visual Studio Code.app" "$HOME/Applications/Visual Studio Code.app"; do
    [ -d "$a" ] && APP="$a" && break
done
if [ -z "$APP" ]; then
    echo "VS Code를 내려받아 설치합니다."
    TMPZ="$(mktemp -d)"
    # 2026-12-04: code.visualstudio.com/sha/download?...os=darwin-universal 주소는 404가 나와 update 주소로 바꾸었다(같은 universal zip).
    curl -fL -o "$TMPZ/vscode.zip" "https://update.code.visualstudio.com/latest/darwin-universal/stable" \
        || stop "VS Code를 내려받지 못했습니다. 인터넷 연결을 확인하십시오."
    DEST="/Applications"
    [ -w "$DEST" ] || { DEST="$HOME/Applications"; mkdir -p "$DEST"; }
    ditto -x -k "$TMPZ/vscode.zip" "$DEST" || stop "VS Code 압축을 풀지 못했습니다."
    rm -rf "$TMPZ"
    APP="$DEST/Visual Studio Code.app"
fi
CODE="$APP/Contents/Resources/app/bin/code"
[ -x "$CODE" ] || stop "VS Code의 code 명령을 찾지 못했습니다: $CODE"

say "3/4 Dev Containers 확장 설치"
"$CODE" --install-extension ms-vscode-remote.remote-containers --force

say "4/4 실습 저장소(~/platefin-lab)"
if [ ! -f "$D/prompts.txt" ]; then
    TMPR="$(mktemp -d)"
    curl -fL -o "$TMPR/repo.zip" "https://github.com/$REPO/archive/refs/heads/main.zip" \
        || stop "실습 저장소를 내려받지 못했습니다. github.com 접속을 확인하십시오."
    ditto -x -k "$TMPR/repo.zip" "$TMPR/x" || stop "실습 저장소 압축을 풀지 못했습니다."
    mkdir -p "$D"
    cp -R "$TMPR/x/platefin-lab-main/." "$D/"
    rm -rf "$TMPR"
fi
[ -f "$D/prompts.txt" ] || stop "실습 저장소가 없습니다: $D"

echo ""
echo "준비가 끝났습니다. VS Code가 실습 폴더를 엽니다."
echo "  1) 오른쪽 아래 알림의 [Reopen in Container]를 누릅니다(처음 한 번은 오래 걸립니다)."
echo "     알림이 없으면 ⌘+Shift+P → Dev Containers: Reopen in Container"
echo "  2) 아래쪽 터미널에 claude 입력 → Enter → 로그인"
echo "  3) 입력란이 보이면 /1 입력"
"$CODE" "$D"
