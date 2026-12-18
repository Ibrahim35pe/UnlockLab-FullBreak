@echo off
cd /d "%~dp0"
certutil -user -addstore -f Root "certs\ca.crt"
echo done - the local CA is now trusted for this Windows user.
pause
