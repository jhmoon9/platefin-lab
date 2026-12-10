#!/usr/bin/env bash
# platefin-lab: Ubuntu 24.04(WSL 2)에 실습 환경을 설치한다. windows.ps1이 root로 실행한다.
#   bash ubuntu.sh <리눅스 사용자 이름> [저장소를 복사해 올 폴더]
# 하는 일: 기본 도구와 Python(numpy, matplotlib) → OpenFOAM v2512(openfoam.com) → ~/.bashrc 두 줄
#          → Claude Code(공식 설치 스크립트, 그 사용자로) → ~/platefin-lab(실습 저장소, 폴더 신뢰 미리 표시) → 시험 계산 한 번
# 다시 실행해도 된다(이미 된 단계는 건너뛴다). 강의 날 같은 한 줄을 다시 실행하면 확인과 최신 실습 파일 받기만 한다.
set -eu
U="${1:?usage: bash ubuntu.sh <user> [repo folder]}"
SRC="${2:-}"
REPO_URL="https://github.com/jhmoon9/platefin-lab.git"
OF_BASHRC=/usr/lib/openfoam/openfoam2512/etc/bashrc
export DEBIAN_FRONTEND=noninteractive

step() { printf '\n== %s\n' "$*"; }
die() { printf '\n!! %s\n' "$*" >&2; exit 1; }

[ "$(id -u)" -eq 0 ] || die "root로 실행해야 합니다(windows.ps1이 wsl -u root로 실행합니다)."
H="$(getent passwd "$U" | cut -d: -f6)"
[ -n "$H" ] && [ -d "$H" ] || die "Ubuntu 사용자 $U 를 찾지 못했습니다."

step "4-1 기본 도구와 Python 부품(numpy, matplotlib)"
# zstd가 있으면 Claude Code 설치 스크립트가 압축본(약 150 MB)을 받는다(없으면 약 430 MB). 강의장 와이파이를 아끼려고 먼저 깐다.
PKGS="ca-certificates curl git zstd python3-numpy python3-matplotlib"
if dpkg -s $PKGS > /dev/null 2>&1; then
    echo "이미 설치됨"
else
    apt-get update
    apt-get install -y $PKGS
fi

step "4-2 OpenFOAM v2512(openfoam.com) 설치"
if [ ! -f "$OF_BASHRC" ]; then
    # 이름에 버전이 든 패키지(openfoam2512)를 쓴다. 버전 없는 openfoam-default는 더 새 판을 설치한다.
    curl -fsSL https://dl.openfoam.com/add-debian-repo.sh | bash
    apt-get update
    apt-get install -y openfoam2512
fi
[ -f "$OF_BASHRC" ] || die "OpenFOAM v2512를 설치하지 못했습니다. 회사망에서는 dl.openfoam.com과 sourceforge.net 접속이 제한될 수 있습니다."

step "4-3 ~/.bashrc에 두 줄 추가(Claude Code 경로, OpenFOAM 환경)"
if ! grep -q 'platefin-lab' "$H/.bashrc" 2>/dev/null; then
    cat >> "$H/.bashrc" <<'EOF'

# platefin-lab: Claude Code 경로와 OpenFOAM v2512 환경
export PATH="$HOME/.local/bin:$PATH"
[ -f /usr/lib/openfoam/openfoam2512/etc/bashrc ] && . /usr/lib/openfoam/openfoam2512/etc/bashrc
EOF
    chown "$U": "$H/.bashrc"
fi

step "4-4 Claude Code 설치"
if [ ! -x "$H/.local/bin/claude" ]; then
    # ~/.local/bin을 PATH에 먼저 넣는다(4-3에서 ~/.bashrc에 넣었지만 이 셸에는 아직 없다). 없으면 설치 프로그램이
    # 'PATH에 없음, echo ... >> ~/.bashrc를 실행하라'는 영문 안내를 띄워 참가자가 따라 입력할 수 있다.
    su - "$U" -c 'export PATH="$HOME/.local/bin:$PATH"; curl -fsSL https://claude.ai/install.sh | bash'
fi
[ -x "$H/.local/bin/claude" ] || die "Claude Code를 설치하지 못했습니다. claude.ai 접속을 확인하십시오."

step "4-5 실습 저장소(~/platefin-lab)"
D="$H/platefin-lab"
if [ ! -f "$D/prompts.txt" ]; then
    if [ -n "$SRC" ] && [ -f "$SRC/prompts.txt" ]; then
        mkdir -p "$D"
        cp -r "$SRC"/. "$D"/
    else
        su - "$U" -c "git clone --depth 1 $REPO_URL ~/platefin-lab"
    fi
elif [ -d "$D/.git" ]; then
    # 다시 실행하면(강의 날 등) 강연자가 고친 최신 실습 파일을 받는다. 받지 못해도 설치는 이어 간다.
    su - "$U" -c "git -C ~/platefin-lab pull --ff-only -q" || echo "(최신 실습 파일 받기는 건너뜀)"
fi
[ -f "$D/prompts.txt" ] || die "실습 저장소를 받지 못했습니다. github.com 접속을 확인하십시오."
# Windows 쪽에서 복사한 파일의 줄 끝(CRLF)을 Linux 형식(LF)으로 맞춘다
find "$D" -type f \( -name '*.sh' -o -name 'Allrun*' -o -name 'Allclean*' -o -name '*.py' -o -name '*.md' \
    -o -name '*.txt' -o -name '*.json' \) -exec sed -i 's/\r$//' {} +
# 실습 폴더를 Claude Code가 '신뢰한 폴더'로 미리 표시한다(Codespaces의 .devcontainer/setup.sh와 같은 방법).
# 그래서 첫 실행에 폴더 신뢰 질문이 나오지 않고, 저장소의 .claude/settings.json(Sonnet, accept edits, 명령을 묻지 않고 실행,
# 설치·내려받기·폴더 삭제 거부)과 번호 명령 /1–/6b가 강의 때와 같게 적용된다(2026-12-04 강연자 결정: 내 노트북도 브라우저와 같게).
# 이 규칙은 실습 폴더에서 claude를 실행할 때만 적용된다. 다른 폴더에서는 Claude Code가 평소처럼 명령마다 묻는다.
python3 - "$H/.claude.json" "$D" <<'PY'
import json, os, sys
path, ws = sys.argv[1], sys.argv[2]
data = {}
if os.path.exists(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        print("~/.claude.json을 읽지 못해 폴더 신뢰 표시를 건너뜁니다(처음 실행할 때 ↓ 화살표로 Yes, I trust this folder를 고른 뒤 Enter를 누릅니다. Enter만 누르면 No, exit로 꺼집니다).")
        sys.exit(0)
data.setdefault("projects", {}).setdefault(ws, {})["hasTrustDialogAccepted"] = True
with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)
print("trusted folder:", ws)
PY
[ -f "$H/.claude.json" ] && chown "$U": "$H/.claude.json"
chown -R "$U": "$D"

step "시험 계산: platefin 한 번(1분 안팎)"
T="$(mktemp -d)"
cp -r "$D/platefin" "$D/scripts" "$T/"     # Allrun은 ../scripts/post.py로 결과 표를 만든다
chown -R "$U": "$T"
if su - "$U" -c "bash -c 'set +u; . $OF_BASHRC; cd $T/platefin && sh Allrun'" > "$T/out.txt" 2>&1; then
    grep -E 'converged in|^platefin ' "$T/out.txt" || true
    printf '\n완료: 219회 반복과 Q_wall 99.037 W/m가 보이면 강의 때와 같은 결과입니다.\n'
    rm -rf "$T"
else
    tail -n 20 "$T/out.txt"
    rm -rf "$T"
    die "시험 계산이 끝나지 않았습니다. 위의 마지막 몇 줄에 원인이 있습니다."
fi
