#!/usr/bin/env bash
# Codespace(또는 내 PC의 Dev Container)를 처음 만들 때 한 번 실행된다(devcontainer.json의 postCreateCommand).
#  1) 이 폴더를 Claude Code가 '신뢰한 폴더'로 미리 표시한다. 그래서 첫 실행에 폴더 신뢰 질문이 나오지 않는다.
#     공식 문서의 방법: ~/.claude.json 의 projects["<저장소 폴더>"].hasTrustDialogAccepted = true
#  2) 사용자 설정(~/.claude/settings.json)에도 모델 Sonnet, 시작 모드 accept edits, 허용·금지 규칙을 넣는다.
#     사용자 설정은 폴더 신뢰와 관계없이 적용되므로, 1)이 듣지 않아도 같은 규칙으로 시작한다.
#  3) OpenFOAM과 Claude Code가 준비되었는지 한 줄씩 보여 준다.
set -u
WS="$(pwd -P)"

python3 - "$WS" <<'PY'
import json, os, sys
ws = sys.argv[1]
path = os.path.expanduser("~/.claude.json")
data = {}
if os.path.exists(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        data = {}
data.setdefault("projects", {}).setdefault(ws, {})["hasTrustDialogAccepted"] = True
with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)
print("trusted folder:", ws)
PY

mkdir -p "$HOME/.claude"
if [ ! -f "$HOME/.claude/settings.json" ]; then
    cp "$WS/.claude/settings.json" "$HOME/.claude/settings.json"
    echo "user settings: ~/.claude/settings.json"
fi

if [ -f /usr/lib/openfoam/openfoam2512/etc/bashrc ]; then
    ( set +u; . /usr/lib/openfoam/openfoam2512/etc/bashrc > /dev/null 2>&1; echo "OpenFOAM: ${WM_PROJECT_VERSION:-not loaded}" )
else
    echo "OpenFOAM v2512 not found"
fi
command -v claude > /dev/null 2>&1 && echo "Claude Code: $(claude --version 2>/dev/null)" || echo "Claude Code not found"
exit 0
