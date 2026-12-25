@echo off
set "PY=.venv\Scripts\python.exe"
if exist "%~dp0runtime\py\python.exe" set "PY=runtime\py\python.exe"
cd /d "%~dp0"
chcp 65001 >nul
"%PY%" -X utf8 tools\field_test.py
pause
