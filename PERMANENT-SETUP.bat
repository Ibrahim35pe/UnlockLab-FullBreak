@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"
title UnlockLab - permanent activation
color 0E

set "HOSTS=%WINDIR%\System32\drivers\etc\hosts"

net session >nul 2>&1
if errorlevel 1 (
  echo.
  echo   This file needs administrator rights.
  echo   Right click -^> "Run as administrator".
  echo.
  pause
  exit /b 1
)

echo ============================================================
echo    Permanent activation setup
echo    (no need to run RUN.bat again for this app)
echo ============================================================
echo.

echo [1/4] installing the certificate for ALL users ...
certutil -addstore -f Root "certs\ca.crt" >nul 2>&1
if errorlevel 1 (echo       failed - continuing anyway) else (echo       ok)

echo [2/4] collecting the domains the app asked for ...
if exist "bin\x86\unlocklab_core.log" (
  powershell -NoProfile -Command "Select-String -Path 'bin\x86\unlocklab_core.log' -Pattern '\[dns\]\s+(\S+)' -AllMatches | ForEach-Object { $_.Matches } | ForEach-Object { $_.Groups[1].Value } | Where-Object { $_ -match '\.' } | Sort-Object -Unique | Set-Content -Encoding ASCII 'server\domains.txt'"
)
if not exist "server\domains.txt" goto :nodomains
for %%A in ("server\domains.txt") do if %%~zA LSS 3 goto :nodomains

echo [3/4] pointing them at 127.0.0.1 in the hosts file ...
for /f "usebackq delims=" %%D in ("server\domains.txt") do (
  set "D=%%D"
  findstr /i /c:"!D!" "%HOSTS%" >nul 2>&1
  if errorlevel 1 (
    echo 127.0.0.1 !D!>>"%HOSTS%"
    echo        + !D!
  ) else (
    echo        = !D! ^(already there^)
  )
)
goto :autostart

:nodomains
echo [3/4] no domains recorded yet - skipping hosts step
echo       run RUN.bat once against the app first, then run this file again
echo       so it learns the exact domain the app talks to.

:autostart
echo [4/4] making the license server start with Windows ...
copy /y "unlocklab.ini" "bin\x86\unlocklab.ini" >nul 2>&1
copy /y "unlocklab.ini" "bin\x64\unlocklab.ini" >nul 2>&1
schtasks /delete /tn "UnlockLabLicenseServer" /f >nul 2>&1
schtasks /create /tn "UnlockLabLicenseServer" /sc onlogon /rl highest /f ^
  /tr "\"%~dp0runtime\pythonw.exe\" \"%~dp0server\license_server.py\"" >nul 2>&1
if errorlevel 1 (
  echo       scheduled task failed - adding to the startup folder instead
  powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Startup')+'\UnlockLabLicenseServer.lnk'); $s.TargetPath='%~dp0runtime\pythonw.exe'; $s.Arguments='\"%~dp0server\license_server.py\"'; $s.WorkingDirectory='%~dp0'; $s.Save()" >nul 2>&1
) else (
  echo       ok
)

echo       starting it now ...
start "" /b "runtime\pythonw.exe" "server\license_server.py"
ping -n 3 127.0.0.1 >nul

echo.
echo ============================================================
echo   Done. Open the app normally - it should come up activated.
echo   Everything is logged in server\requests.log
echo   To undo all of this: REMOVE-PERMANENT.bat
echo ============================================================
echo.
pause
exit /b 0
