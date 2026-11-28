@echo off
rem Every quarter: test the 66 frozen rules on the days since 25 November 2026, then refresh the website data.
cd /d "%~dp0"
python scripts\update_live.py || goto :fail
python scripts\export_site_extended.py || goto :fail
echo.
echo Done. Commit and push this folder in GitHub Desktop to publish the new results.
pause
exit /b 0
:fail
echo.
echo Something went wrong; the message above says what.
pause
exit /b 1
