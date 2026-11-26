@echo off
rem Lanza arrancar.ps1 aunque Windows bloquee los scripts .ps1 (solo para este proceso)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0arrancar.ps1" %*
pause
