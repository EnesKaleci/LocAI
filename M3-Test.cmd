@echo off
set "PY=.venv\Scripts\python.exe"
if exist "%~dp0runtime\py\python.exe" set "PY=runtime\py\python.exe"
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "%~dp0tools\Test-M3.ps1"
if errorlevel 1 echo Test tamamlanamadi.
pause
