@echo off
rem Runs the whole extended study on this computer (several hours; uses every CPU core).
rem Finished tables are kept, so it can be stopped and started again.
cd /d "%~dp0"
python -m pytest -q || goto :fail
python scripts\crosscheck.py > nul || goto :fail
python scripts\run_extended.py all || goto :fail
python scripts\calibrate_extended.py || goto :fail
python scripts\posthoc_sti.py > nul || goto :fail
python scripts\report_extended.py || goto :fail
python scripts\export_site_extended.py || goto :fail
python scripts\fingerprint.py --check
echo.
echo Done. Results: results\extended\summary.md   Website data: docs\x
pause
exit /b 0
:fail
echo.
echo Something went wrong; the message above says what.
pause
exit /b 1
