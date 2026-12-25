@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" control.py start
  if errorlevel 1 goto failed
  exit /b 0
)
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "%~dp0tools\Setup-LocAI.ps1"
if errorlevel 1 goto failed
"runtime\py\python.exe" control.py start
if errorlevel 1 goto failed
exit /b 0
:failed
pause
exit /b 1
