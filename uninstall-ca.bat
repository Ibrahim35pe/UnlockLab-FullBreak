@echo off
cd /d "%~dp0"
certutil -user -delstore Root "UnlockLab Local CA"
echo removed.
pause
