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
%PY% scripts\run_v1.py
echo.
echo Results are in the results\v1 folder.
pause
