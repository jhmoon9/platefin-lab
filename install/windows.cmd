@echo off
rem platefin-lab Windows installer launcher (ASCII only, CRLF).
rem Runs install\windows.ps1 as UTF-8 text, so the execution policy does not block it.
setlocal
if not exist "%~dp0windows.ps1" (
  echo windows.ps1 was not found next to this file.
  echo Unzip the whole folder first, then double-click install\windows.cmd again.
  pause
  exit /b 1
)
set "PLATEFIN_LOCAL=%~dp0.."
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "iex ([IO.File]::ReadAllText('%~dp0windows.ps1', [Text.Encoding]::UTF8))"
pause
