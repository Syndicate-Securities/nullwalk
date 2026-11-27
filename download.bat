@echo off
setlocal
cd /d "%~dp0"

rem Find Python: try "python" first, then the "py" launcher.
set "PY="
python --version >nul 2>nul && set "PY=python"
if not defined PY (
    py --version >nul 2>nul && set "PY=py"
)
if not defined PY (
    echo Python was not found.
    echo Install it from python.org and tick "Add python.exe to PATH" on the first screen,
    echo then double-click this file again.
    echo.
    pause
    exit /b 1
)

echo Using:
%PY% --version
echo.
echo Step 1 of 2: installing the required packages (first time only takes a minute)...
%PY% -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 (
    echo.
    echo Package installation failed. Take a screenshot of this window and send it to Claude.
    pause
    exit /b 1
)

echo.
echo Step 2 of 2: downloading the price data...
echo.
%PY% scripts\download.py
echo.
echo Finished. Take a screenshot of this window and send it to Claude.
pause
