@echo off
setlocal
cd /d "%~dp0" || exit /b 1
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
title Yuanhai Research Relay 1.1
if not exist "yh_relay.py" goto missing
if exist "START.html" start "" "%~dp0START.html"
python -B yh_relay.py doctor
if errorlevel 1 goto error
:menu
echo.
echo   1  Status             2  Export report
echo   3  Pause tickets      4  Resume tickets
echo   5  Open guide         6  Read source index
echo   7  Save candidate .py files (review before use)
echo   0  Exit this menu
choice /c 12345670 /n /m "Select [1-7,0] "
if errorlevel 8 goto end
if errorlevel 7 goto candidates
if errorlevel 6 goto terms
if errorlevel 5 goto guide
if errorlevel 4 goto resume
if errorlevel 3 goto hold
if errorlevel 2 goto export
if errorlevel 1 goto status
goto end
:candidates
python -B yh_relay.py candidates
goto menu
:terms
python -B yh_relay.py terms | more
goto menu
:guide
start "" "%~dp0START.html"
goto menu
:resume
python -B yh_relay.py resume
goto menu
:hold
python -B yh_relay.py pause
goto menu
:export
python -B yh_relay.py report
goto menu
:status
python -B yh_relay.py status
goto menu
:missing
echo Extract all three files to the ganzhi root beside the yuanhai folder.
pause
exit /b 1
:error
echo Check START.html for setup. Need Git, Python 3.7+ and ganzhi main at R7 or later.
pause
exit /b 1
:end
endlocal
