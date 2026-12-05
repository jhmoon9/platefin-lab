#!/usr/bin/env bash
# platefin-lab: VS Code 서버를 ~/.vscode-server/bin/<커밋>에 미리 넣는다. windows.ps1이 실습 사용자로 실행한다.
#   bash vscode_server.sh <VS Code 커밋(40자)>
# VS Code가 Ubuntu 창을 처음 열 때 이 서버(약 250 MB)를 직접 받으면, 내려받기가 멈춰도 '연결 중'만 보이고 이어 받지 못한다
# (2026-12-05 시험에서 11분 넘게 0바이트). 여기서는 curl로 받아, 느려지거나 끊기면 이어 받기로 다섯 번까지 다시 시도한다.
set -eu
C="${1:?usage: bash vscode_server.sh <commit>}"
case "$C" in *[!0-9a-f]*|"") echo "!! 커밋 값이 올바르지 않습니다: $C" >&2; exit 2 ;; esac
case "$(uname -m)" in aarch64|arm64) P=server-linux-arm64 ;; *) P=server-linux-x64 ;; esac
B="$HOME/.vscode-server/bin"
D="$B/$C"
if [ -x "$D/bin/code-server" ]; then echo "VS Code 서버: 이미 있음"; exit 0; fi
mkdir -p "$B"
T="$B/$C.download.tar.gz"
if ! gzip -t "$T" 2> /dev/null; then
    for i in 1 2 3 4 5; do
        if curl -fL --progress-bar -C - --connect-timeout 20 --speed-limit 20000 --speed-time 30 \
            -o "$T" "https://update.code.visualstudio.com/commit:$C/$P/stable"; then
            break
        fi
        echo "(내려받기가 느리거나 끊겨 이어 받습니다: $i/5)"
        sleep 3
    done
fi
if ! gzip -t "$T" 2> /dev/null; then
    rm -f "$T"
    echo "!! VS Code 서버를 받지 못했습니다(update.code.visualstudio.com 접속을 확인하십시오)." >&2
    exit 1
fi
rm -rf "$D.tmp"
mkdir -p "$D.tmp"
tar -xzf "$T" -C "$D.tmp" --strip-components 1
rm -rf "$D"
mv "$D.tmp" "$D"
rm -f "$T"
echo "VS Code 서버: 준비됨($C)"
