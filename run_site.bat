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
echo NullBench is running at http://localhost:8000
echo Close this window to stop it.
start "" cmd /c "timeout /t 2 /nobreak >nul & start http://localhost:8000"
%PY% -m http.server 8000 --directory docs
