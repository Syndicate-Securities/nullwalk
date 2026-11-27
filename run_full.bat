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
echo Building the score tables for all six indices. This takes several minutes.
%PY% scripts\build_tables.py
%PY% scripts\report_full.py
%PY% scripts\export_site.py
echo Results are in results\full\summary.md
echo.
pause
