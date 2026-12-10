# platefin-lab: Windows 설치 프로그램
# WSL 2 + Ubuntu 24.04 + OpenFOAM v2512(openfoam.com) + Python(numpy, matplotlib) + Claude Code + VS Code(WSL 확장)
#
# 실행 방법 1: PowerShell 창(관리자로 열지 않음)에 아래 한 줄을 붙여 넣고 Enter
#   irm https://raw.githubusercontent.com/jhmoon9/platefin-lab/main/install/windows.ps1 | iex
# 실행 방법 2: 저장소 ZIP을 풀고 install\windows.cmd를 두 번 클릭
#
# 같은 방법으로 다시 실행하면 이미 끝난 단계는 건너뛴다(PC를 다시 시작한 뒤에도 같다).
# 이 파일은 BOM 없는 UTF-8이다. 위 두 방법은 모두 파일을 UTF-8 글자로 읽어 실행한다(실행 정책과 관계없음).
# iex로 실행되므로 exit를 쓰지 않는다(창이 닫힘). 중간에 멈출 때는 return을 쓴다.

function Install-PlatefinLab {
    $Distro = 'Ubuntu-24.04'
    $Repo = 'jhmoon9/platefin-lab'
    $Raw = "https://raw.githubusercontent.com/$Repo/main/install"
    $env:WSL_UTF8 = '1'
    $NameRule = '^[a-z][a-z0-9_-]{0,30}$'

    function Say([string]$s) { Write-Host ''; Write-Host "== $s" -ForegroundColor Cyan }
    function Note([string]$s) { Write-Host "   $s" -ForegroundColor Yellow }
    function Stop-With([string]$s) {
        Write-Host ''
        Write-Host "!! $s" -ForegroundColor Red
        Write-Host '   설치가 어려우면 브라우저 실습 컴퓨터(github.com/jhmoon9/platefin-lab 의 Codespaces 단추)를 쓰거나,'
        Write-Host '   강의 날에는 옆자리 분과 함께 실습하시면 됩니다.'
        Write-Host '   바탕화면의 platefin_install_log.txt에 이 창의 기록이 남습니다.'
    }
    function Test-Distro { & wsl.exe -d $Distro -u root -- true *> $null; return ($LASTEXITCODE -eq 0) }
    function Test-RebootPending {
        return (Test-Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\RebootPending')
    }
    function ConvertTo-WslPath([string]$p) {
        $full = [IO.Path]::GetFullPath($p)
        return '/mnt/' + $full.Substring(0, 1).ToLower() + ($full.Substring(2) -replace '\\', '/')
    }
    function Find-Code {
        $c = @("$env:LOCALAPPDATA\Programs\Microsoft VS Code\bin\code.cmd", "$env:ProgramFiles\Microsoft VS Code\bin\code.cmd")
        return ($c | Where-Object { Test-Path $_ } | Select-Object -First 1)
    }

    Write-Host 'platefin-lab 설치: WSL 2, Ubuntu 24.04, OpenFOAM v2512, Claude Code, VS Code' -ForegroundColor Cyan
    Write-Host '인터넷 속도에 따라 수십 분 걸릴 수 있습니다. 창을 닫지 마십시오.'
    Write-Host '관리자 확인 창과 Ubuntu 영문 이름·암호를 물을 때까지는 자리를 지켜 주십시오.'
    Write-Host '노트북은 되도록 전원에 연결하고, 덮개를 닫지 마십시오(덮개를 닫으면 설치가 멈춥니다).'

    # 설치하는 동안 노트북이 저절로 절전 상태가 되지 않게 한다(화면은 꺼져도 된다). 끝나면 원래대로 돌린다.
    try {
        if (-not ('Platefin.Power' -as [type])) {
            Add-Type -Namespace Platefin -Name Power -ErrorAction Stop -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
        }
        [void][Platefin.Power]::SetThreadExecutionState([uint32]2147483649)    # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
    } catch { }

    # ── 0. 사전 점검 ────────────────────────────────────────────────────
    $build = [Environment]::OSVersion.Version.Build
    if ($build -lt 19044) {
        Stop-With "Windows 10 21H2(빌드 19044) 이상 또는 Windows 11이 필요합니다. 지금 빌드: $build. Windows 업데이트를 먼저 하십시오."
        return
    }
    $pol = Get-ItemProperty -Path 'HKLM:\SOFTWARE\Policies\WSL' -ErrorAction SilentlyContinue
    if ($pol -and ($pol.AllowWSL -eq 0)) {
        Stop-With '회사 보안 정책에 따라 이 PC에서는 WSL 실행이 제한될 수 있습니다.'
        return
    }
    try {
        $hv = (Get-CimInstance Win32_ComputerSystem).HypervisorPresent
        $vf = (Get-CimInstance Win32_Processor | Select-Object -First 1).VirtualizationFirmwareEnabled
        if (-not $hv -and -not $vf) {
            Note '가상화 기능이 꺼져 있을 수 있습니다. 설치가 0x80370102 오류로 멈추면 BIOS에서 Intel VT-x 또는 AMD-V를 켭니다.'
        }
    } catch { }

    # ── 1. WSL 켜기(관리자 확인 한 번) ────────────────────────────────────
    & wsl.exe --version *> $null
    if ($LASTEXITCODE -ne 0) {
        Say '1/5 WSL 켜기: 관리자 확인 창이 뜨면 바로 [예]를 누릅니다(2분쯤 두면 저절로 취소됩니다).'
        try {
            $p = Start-Process -FilePath 'wsl.exe' -ArgumentList '--install', '--no-distribution' -Verb RunAs -Wait -PassThru -ErrorAction Stop
            if ($p.ExitCode -ne 0) {
                # 오래된 Windows 10의 WSL은 --no-distribution을 모른다
                $p = Start-Process -FilePath 'wsl.exe' -ArgumentList '--install', '-d', $Distro, '--no-launch' -Verb RunAs -Wait -PassThru -ErrorAction Stop
            }
        } catch {
            # 관리자 확인 창에서 [아니요]를 눌렀거나, 창을 그냥 두어 저절로 취소되었거나(2026-12-09 리허설: 약 2분),
            # 관리자 아이디·암호를 묻는 창(관리자 권한이 없는 회사 노트북)을 닫은 경우
            Stop-With '관리자 확인 창이 취소되었습니다. 창을 놓쳤으면 같은 한 줄을 한 번 더 실행하고 [예]를 누르십시오. 관리자 권한이 없는 PC(회사 노트북 등)에서는 WSL을 켤 수 없습니다.'
            return
        }
        & wsl.exe --version *> $null
        if (($LASTEXITCODE -ne 0) -or (Test-RebootPending)) {
            Say 'PC를 다시 시작한 뒤, 같은 방법으로 한 번 더 실행하십시오. 끝난 단계는 건너뜁니다.'
            return
        }
    } else {
        Say '1/5 WSL: 이미 켜져 있음'
    }

    # ── 2. Ubuntu 24.04 ──────────────────────────────────────────────────
    if (-not (Test-Distro)) {
        Say "2/5 $Distro 설치(몇 분)"
        & wsl.exe --install -d $Distro --no-launch
        if (-not (Test-Distro)) {
            Note 'Microsoft Store 대신 인터넷에서 직접 받아 다시 시도합니다.'
            & wsl.exe --install -d $Distro --no-launch --web-download
        }
        if (-not (Test-Distro)) {
            if (Test-RebootPending) {
                Say 'PC를 다시 시작한 뒤, 같은 방법으로 한 번 더 실행하십시오. 끝난 단계는 건너뜁니다.'
            } else {
                Stop-With "$Distro 를 설치하지 못했습니다. 회사 PC는 보안 정책에 따라 설치가 제한될 수 있습니다."
            }
            return
        }
    } else {
        Say "2/5 ${Distro}: 이미 설치됨"
    }

    # ── 3. Ubuntu 사용자(영문 이름과 암호) ────────────────────────────────
    $u = (& wsl.exe -d $Distro -u root -- bash -c 'getent passwd 1000 | cut -d: -f1' | Out-String).Trim()
    if (-not $u) {
        Say '3/5 Ubuntu 사용자 만들기'
        $suggest = $env:USERNAME.ToLower()
        if ($suggest -cnotmatch $NameRule) { $suggest = 'user' }
        while ($true) {
            $u = (Read-Host "   Ubuntu에서 쓸 영문 이름(소문자, 그냥 Enter면 $suggest)").Trim()
            if (-not $u) { $u = $suggest }
            if ($u -cmatch $NameRule) { break }
            Note '영문 소문자로 시작하고, 소문자·숫자·밑줄·빼기표만 씁니다(예: hong).'
        }
        & wsl.exe -d $Distro -u root -- useradd -m -s /bin/bash -G sudo $u
        if ($LASTEXITCODE -ne 0) { Stop-With "Ubuntu 사용자 $u 를 만들지 못했습니다."; return }
        Write-Host '   Ubuntu 암호를 두 번 입력합니다. 입력한 글자는 화면에 보이지 않습니다.'
        for ($i = 0; $i -lt 3; $i++) {
            & wsl.exe -d $Distro -u root -- passwd $u
            if ($LASTEXITCODE -eq 0) { break }
        }
        & wsl.exe --manage $Distro --set-default-user $u *> $null
        if ($LASTEXITCODE -ne 0) {
            & wsl.exe -d $Distro -u root -- bash -c "printf '\n[user]\ndefault=$u\n' >> /etc/wsl.conf"
            & wsl.exe --terminate $Distro *> $null
        }
    } else {
        Say "3/5 Ubuntu 사용자: $u"
    }
    $linuxHome = (& wsl.exe -d $Distro -u $u -- bash -c 'echo $HOME' | Out-String).Trim()
    if (-not $linuxHome) { $linuxHome = "/home/$u" }

    # ── 4. Ubuntu 안: OpenFOAM v2512, Python, Claude Code, 실습 저장소 ─────
    Say '4/5 Ubuntu 안에 OpenFOAM v2512, Python, Claude Code, 실습 파일 설치'
    $local = $env:PLATEFIN_LOCAL
    if ($local -and (Test-Path (Join-Path $local 'install\ubuntu.sh'))) {
        $local = (Resolve-Path $local).Path
        $sh = Join-Path $local 'install\ubuntu.sh'
        $repoL = ConvertTo-WslPath $local
    } else {
        $sh = Join-Path $env:TEMP 'platefin_ubuntu.sh'
        try {
            Invoke-WebRequest -UseBasicParsing -Uri "$Raw/ubuntu.sh" -OutFile $sh
        } catch {
            Stop-With "설치 파일을 받지 못했습니다($Raw/ubuntu.sh). 인터넷 연결을 확인하십시오."
            return
        }
        $repoL = ''
    }
    $shL = ConvertTo-WslPath $sh
    if ($repoL) {
        & wsl.exe -d $Distro -u root -- bash $shL $u $repoL
    } else {
        & wsl.exe -d $Distro -u root -- bash $shL $u
    }
    if ($LASTEXITCODE -ne 0) {
        Stop-With 'Ubuntu 안의 설치가 끝나지 않았습니다. 위의 마지막 몇 줄에 원인이 있습니다. 같은 방법으로 다시 실행하면 이어서 합니다.'
        return
    }

    # ── 5. VS Code와 WSL 확장, 실습 폴더 열기 ─────────────────────────────
    $code = Find-Code
    if (-not $code) {
        Say '5/5 VS Code 설치'
        if (Get-Command winget.exe -ErrorAction SilentlyContinue) {
            & winget.exe install --id Microsoft.VisualStudioCode -e --scope user --silent --accept-package-agreements --accept-source-agreements
        }
        $code = Find-Code
        if (-not $code) {
            $os = 'win32-x64-user'
            if ($env:PROCESSOR_ARCHITECTURE -eq 'ARM64') { $os = 'win32-arm64-user' }
            $exe = Join-Path $env:TEMP 'VSCodeUserSetup.exe'
            try {
                Invoke-WebRequest -UseBasicParsing -Uri "https://update.code.visualstudio.com/latest/$os/stable" -OutFile $exe
                Start-Process -FilePath $exe -ArgumentList '/VERYSILENT', '/NORESTART', '/MERGETASKS=!runcode' -Wait
            } catch { }
            $code = Find-Code
        }
    } else {
        Say '5/5 VS Code: 이미 설치됨'
    }
    if (-not $code) {
        Stop-With 'VS Code를 설치하지 못했습니다. code.visualstudio.com에서 받아 설치한 뒤 다시 실행하십시오. OpenFOAM과 Claude Code는 이미 설치되어 있습니다.'
        return
    }
    $env:NODE_NO_WARNINGS = '1'    # VS Code 명령이 내는 영문 경고(DeprecationWarning) 줄을 숨긴다
    & $code --install-extension ms-vscode-remote.remote-wsl --force

    # VS Code가 Ubuntu 창을 처음 열 때 쓰는 서버(약 250 MB)를 미리 넣는다. VS Code가 직접 받다가 멈추면
    # '연결 중'만 보이고 이어 받지 못한다(2026-12-05 시험에서 11분 넘게 0바이트). 넣지 못해도 설치는 이어 간다.
    $commit = "$(& $code --version 2>$null | Select-Object -Index 1)".Trim()
    if ($commit -match '^[0-9a-f]{40}$') {
        Say 'VS Code 서버를 Ubuntu 안에 미리 넣기(처음 한 번, 약 250 MB)'
        & wsl.exe -d $Distro -u $u -- bash "$linuxHome/platefin-lab/install/vscode_server.sh" $commit
        if ($LASTEXITCODE -ne 0) {
            Note 'VS Code 서버를 미리 넣지 못했습니다. VS Code가 처음 열릴 때 직접 받습니다(몇 분 걸릴 수 있음).'
        }
    }

    Write-Host ''
    Write-Host '설치가 끝났습니다. VS Code가 실습 폴더(~/platefin-lab)를 엽니다.' -ForegroundColor Green
    Write-Host '  1) VS Code 왼쪽 아래에 WSL: Ubuntu-24.04가 보이는지 확인합니다.'
    Write-Host '  2) Claude Code 확장(채팅 창) 다시 설치(처음 한 번만. 강의장에서는 New Terminal과 폴더 신뢰만 하고 나머지는 강의 뒤에)'
    Write-Host '     WSL은 Windows 안에 따로 만든 리눅스(가상 환경)라서 Windows에 설치한 확장과 로그인이 넘어오지 않습니다.'
    Write-Host '     먼저 위쪽 메뉴 Terminal > New Terminal. 폴더를 믿는지 묻는 창(Do you trust the authors...)이 나오면'
    Write-Host '     Trust Folder & Continue(한국어 화면은 폴더 신뢰 및 계속). 폴더를 믿어야 Install in WSL 단추가 보입니다.'
    Write-Host '     왼쪽 막대의 확장 단추(네모 네 개) → Anthropic의 Claude Code for VS Code → Install in WSL: Ubuntu-24.04'
    Write-Host '     (한국어 화면은 WSL: Ubuntu-24.04에 설치. 이 단추가 없으면 Install, 한국어 화면은 설치. 약 200 MB)'
    Write-Host '     → 믿는지 또 물으면 Trust(한국어 화면은 신뢰)가 들어간 단추 → 설치가 끝나면 오른쪽 아래 Claude Code'
    Write-Host '     → 로그인 화면이 나오면 Claude.ai Subscription → 외부 웹 사이트 창이면 Open(열기) → 브라우저에서 다시 로그인'
    Write-Host '     → 채팅 창 아래에 입력란이 보이면 끝. 로그인이 안 되면 3)으로 넘어갑니다.'
    Write-Host '  3) Claude Code 켜기: 아래쪽 터미널(안 보이면 위쪽 메뉴 Terminal > New Terminal)에 claude 입력 → Enter'
    Write-Host '     → 입력란이 보일 때까지 Enter(로그인을 물으면 로그인)'
    Write-Host '  4) /1 입력 → Enter → 표가 나오면 준비 끝'
    Write-Host '다음부터는 VS Code를 열면 보통 이 창이 다시 열립니다.'
    Write-Host '  안 열리면 File > Open Recent에서 [WSL: Ubuntu-24.04]가 붙은 platefin-lab을 고릅니다.'
    & $code --remote "wsl+$Distro" "$linuxHome/platefin-lab"
}

$platefinLog = Join-Path ([Environment]::GetFolderPath('Desktop')) 'platefin_install_log.txt'
try { Start-Transcript -Path $platefinLog -Append | Out-Null } catch { }
try {
    Install-PlatefinLab
} finally {
    try { [void][Platefin.Power]::SetThreadExecutionState([uint32]2147483648) } catch { }    # ES_CONTINUOUS만: 절전 설정을 원래대로
    try { Stop-Transcript | Out-Null } catch { }
}
