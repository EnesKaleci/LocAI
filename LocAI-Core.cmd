@echo off
set "PY=.venv\Scripts\python.exe"
if exist "%~dp0runtime\py\python.exe" set "PY=runtime\py\python.exe"
cd /d "%~dp0"
"%PY%" control.py start
if errorlevel 1 pause
