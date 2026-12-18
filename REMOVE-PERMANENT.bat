@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"
title UnlockLab - remove permanent activation
color 0C

net session >nul 2>&1
if errorlevel 1 (
  echo   Run as administrator.
  pause
  exit /b 1
)

echo [1/4] stopping the server ...
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*license_server.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }" >nul 2>&1

echo [2/4] removing the auto-start ...
schtasks /delete /tn "UnlockLabLicenseServer" /f >nul 2>&1
powershell -NoProfile -Command "Remove-Item ([Environment]::GetFolderPath('Startup')+'\UnlockLabLicenseServer.lnk') -ErrorAction SilentlyContinue" >nul 2>&1

echo [3/4] removing the certificate ...
certutil -delstore Root "UnlockLab Local CA" >nul 2>&1
certutil -user -delstore Root "UnlockLab Local CA" >nul 2>&1

echo [4/4] cleaning the hosts entries ...
if exist "server\domains.txt" (
  set "HOSTS=%WINDIR%\System32\drivers\etc\hosts"
  copy /y "%HOSTS%" "%TEMP%\hosts.bak" >nul 2>&1
  for /f "usebackq delims=" %%D in ("server\domains.txt") do (
    findstr /v /i /c:"%%D" "%HOSTS%" > "%TEMP%\hosts.new"
    copy /y "%TEMP%\hosts.new" "%HOSTS%" >nul 2>&1
  )
  del "%TEMP%\hosts.new" >nul 2>&1
  echo       done ^(backup: %TEMP%\hosts.bak^)
)

echo.
echo   Everything is back to normal.
pause
