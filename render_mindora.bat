@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo First run setup_windows.bat to install the renderer.
  pause
  exit /b 1
)
.venv\Scripts\python.exe scripts\render_mindora.py %*
if errorlevel 1 pause
