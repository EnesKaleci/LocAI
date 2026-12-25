@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" control.py stop
  if errorlevel 1 goto failed
  exit /b 0
)
if not exist "runtime\py\python.exe" exit /b 0
"runtime\py\python.exe" control.py stop
if errorlevel 1 goto failed
exit /b 0
:failed
pause
exit /b 1
