@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python launcher was not found. Install Python 3.10 or newer from https://www.python.org/downloads/windows/
  echo During setup, enable "Add python.exe to PATH".
  pause
  exit /b 1
)
py -3 -m venv .venv
if errorlevel 1 goto :error
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
if errorlevel 1 goto :error
pip install -r requirements-windows.txt
if errorlevel 1 goto :error
echo.
echo MINDORA Toon Studio is ready.
echo Next: edit examples\mindora-demo.json and run render_mindora.bat examples\mindora-demo.json
pause
exit /b 0
:error
echo Setup failed. Read the error above, then retry setup_windows.bat.
pause
exit /b 1
