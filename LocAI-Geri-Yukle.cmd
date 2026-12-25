@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set "PY=runtime\py\python.exe"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" (
  echo LocAI kurulumu gerekli.
  pause
  exit /b 1
)
"%PY%" -X utf8 control.py restore --test
pause
