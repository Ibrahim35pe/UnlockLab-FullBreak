@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"
title UnlockLab FullBreak
color 0A

set "TARGET=%~1"
if not defined TARGET (
  for /f "usebackq tokens=1,* delims==" %%A in ("unlocklab.ini") do (
    if /i "%%A"=="target" if not "%%B"=="" set "TARGET=%%B"
  )
)
if not defined TARGET goto :ask
if not exist "%TARGET%" goto :ask

echo ============================================================
echo    UnlockLab FullBreak
echo    target : %TARGET%
echo ============================================================
echo.

echo [1/5] trusting the local certificate ...
certutil -user -addstore -f Root "certs\ca.crt" >nul 2>&1

echo [2/5] copying settings into both cores ...
copy /y "unlocklab.ini" "bin\x86\unlocklab.ini" >nul 2>&1
copy /y "unlocklab.ini" "bin\x64\unlocklab.ini" >nul 2>&1

echo [3/5] starting the license server (picks a free port if 8080 is busy) ...
start "" /b "runtime\pythonw.exe" "server\license_server.py"
call :wait 3

echo [4/5] reading the live ports ...
if exist "server\active_ports.ini" (
  for /f "usebackq tokens=1,* delims==" %%A in ("server\active_ports.ini") do (
    if /i "%%A"=="http"  set "HP=%%B"
    if /i "%%A"=="https" set "SP=%%B"
  )
)
if defined HP echo       http  = !HP!
if defined SP echo       https = !SP!

echo [5/5] launching the target with the hooks inside ...
"bin\x86\unlocklab_launch.exe" "%TARGET%"
if errorlevel 1 (
  echo       x86 injection failed - trying x64 ...
  "bin\x64\unlocklab_launch.exe" "%TARGET%"
)

echo.
echo    running. files to watch:
echo      app requests : server\requests.log
echo      hook log     : bin\x86\unlocklab_core.log
echo      found strings: bin\x86\strings_report.txt
echo      memory dump  : bin\x86\dump_*.bin   (needed for the permanent patch)
echo.
call :wait 4
exit /b

:wait
ping -n %1 127.0.0.1 >nul 2>&1
exit /b

:ask
echo.
echo    Drag the target .exe and drop it on RUN.bat
echo    or put its full path in unlocklab.ini after "target="
echo.
pause
exit /b
