@echo off
setlocal
cd /d "%~dp0"
set "PY="
python --version >nul 2>nul && set "PY=python"
if not defined PY (
    py --version >nul 2>nul && set "PY=py"
)
if not defined PY (
    echo Python was not found.
    pause
    exit /b 1
)
%PY% -m pip install --disable-pip-version-check -q -r requirements.txt
echo Running the calibration checks. This can take 10 to 30 minutes.
%PY% scripts\calibrate.py
echo Results are in results\calibration\calibration.md
echo.
pause
