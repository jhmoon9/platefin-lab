# 강의 3 실습 컨테이너: Ubuntu 24.04 + OpenFOAM v2512(openfoam.com, OpenCFD) + python3(numpy, matplotlib) + Claude Code
# GitHub Codespaces와 VS Code Dev Containers(내 PC의 Docker, 맥은 install/mac.sh)가 같은 파일을 쓴다.
# amd64와 arm64(Apple silicon) 모두 에뮬레이션 없이 빌드된다(베이스 이미지와 OpenFOAM 패키지가 둘 다 제공).
# 참가자가 한꺼번에 열 때 빌드가 몰리지 않도록 저장소 설정에서 프리빌드(prebuild)를 켜 둔다.
#
# 베이스 태그: ubuntu24.04(하이픈 없음)는 계속 갱신된다. 하이픈이 든 옛 태그 ubuntu-24.04는 2025-10 빌드에서 멈췄다.
# 버전 없는 base:ubuntu는 이제 Ubuntu 26.04이므로 쓰지 않는다.
FROM mcr.microsoft.com/devcontainers/base:ubuntu24.04

# Claude Code 버전. 리허설에서 확인한 버전 번호(예: 2.1.336)로 바꾸어 고정한다. stable은 안정판 채널이다.
ARG CLAUDE_CODE_VERSION=stable

ENV DEBIAN_FRONTEND=noninteractive \
    LANG=C.UTF-8

# OpenFOAM v2512: 공식 저장소(dl.openfoam.com)에서 이름에 버전이 든 실행용 패키지(openfoam2512)로 설치한다.
# 버전 없는 openfoam-default는 더 새 판(2606 이상)을 설치하므로 쓰지 않는다. 컴파일러와 예제(-default, -dev)는 실습에 필요 없다.
# add-debian-repo.sh는 apt-get update 오류를 숨기므로, 그 뒤에 apt-get update를 한 번 더 보이게 실행한다.
# 대화형 bash(VS Code 터미널)는 /etc/bash.bashrc를 읽으므로, 터미널을 열면 OpenFOAM 환경이 켜져 있다.
# Claude Code의 Bash 도구는 명령마다 CLAUDE_ENV_FILE을 먼저 읽으므로, 같은 환경을 그 파일로도 건다.
RUN apt-get update \
 && apt-get install -y ca-certificates curl gnupg python3-numpy python3-matplotlib \
 && curl -fsSL https://dl.openfoam.com/add-debian-repo.sh | bash \
 && apt-get update \
 && apt-get install -y openfoam2512 \
 && rm -rf /var/lib/apt/lists/* \
 && test -f /usr/lib/openfoam/openfoam2512/etc/bashrc \
 && printf '\n# OpenFOAM v2512 (lecture 3 lab)\n[ -f /usr/lib/openfoam/openfoam2512/etc/bashrc ] && . /usr/lib/openfoam/openfoam2512/etc/bashrc\n' >> /etc/bash.bashrc \
 && mkdir -p /etc/platefin \
 && printf '# CLAUDE_ENV_FILE: OpenFOAM v2512 environment for every Claude Code Bash command\n[ -f /usr/lib/openfoam/openfoam2512/etc/bashrc ] && . /usr/lib/openfoam/openfoam2512/etc/bashrc > /dev/null 2>&1\ntrue\n' > /etc/platefin/claude-env.sh

# Claude Code: 공식 설치 스크립트(네이티브 판, Node.js 불필요)를 일반 사용자(vscode)로 실행한다.
# 실습 중에 버전이 바뀌지 않도록 자동 업데이트를 끈다.
USER vscode
RUN curl -fsSL https://claude.ai/install.sh | bash -s ${CLAUDE_CODE_VERSION} \
 && /home/vscode/.local/bin/claude --version
ENV PATH=/home/vscode/.local/bin:${PATH} \
    DISABLE_AUTOUPDATER=1 \
    CLAUDE_ENV_FILE=/etc/platefin/claude-env.sh
USER root
